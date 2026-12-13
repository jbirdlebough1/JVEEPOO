"""BFM Biometric Function Monitor — Charlie Core Extension Engine.

Isolated to D:\\veepoo\\Charlie\\w11_htm_app\\ (zero writes to Beta).
Implements:
  - Workstream 1: Cloud Shape-50 & Unlimited Custom Dial Library API + Cell OEM Bridge queue
  - Workstream 2: Universal Veepoo/H8 (Model 5115) 0xA7 capability decoder, Analyze Watch API,
                  Watch-Only / Phone-Only (Fitness Non-Diabetic) / Triad modes, & Multi-User Family DB
  - Workstream 3: Exercise / Walk Mode 0xD3/0xD4 (60 samples/hr) SportModel parser & storage
"""

import asyncio
import base64
import datetime
import json
import os
import sqlite3
import struct
import time

try:
    from bleak import BleakClient, BleakScanner
    BLEAK_OK = True
except Exception:
    BLEAK_OK = False

import jieli_dial_engine as jde

W11_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(W11_DIR, "telemetry.db")
WATCH_DB_PATH = DB_PATH


def set_active_watch_db(db_path: str):
    """Switch active watch telemetry SQLite DB (used for workouts/vitals isolation)."""
    global WATCH_DB_PATH
    if db_path:
        WATCH_DB_PATH = db_path

ESPORT_TYPE_NAMES = {
    0: "None", 1: "Outdoor Running", 2: "Outdoor Walk", 3: "Indoor Running",
    4: "Indoor Walk", 5: "Hike", 6: "Treadmill", 7: "Outdoor Cycling",
    8: "Indoor Cycling", 9: "Elliptical", 10: "Rowing Machine", 11: "Mountaineering",
    12: "Swimming", 14: "Skiing", 15: "Jump Rope", 16: "Yoga",
    62: "Strong Walk", 63: "Treadmill", 64: "Trail Running", 65: "Race Walking",
}


def init_charlie_schema(db_path, db_lock):
    """Idempotently migrate Charlie SQLite DB for multi-user family isolation, watches, and workouts."""
    with db_lock:
        conn = sqlite3.connect(db_path, timeout=30.0)
        cur = conn.cursor()

        # 1. Extend user_profiles with profile_mode, hardware_mode, macro/fluid targets
        existing_up_cols = {r[1] for r in cur.execute("PRAGMA table_info(user_profiles)").fetchall()}
        for col, ddl in [
            ("profile_mode", "TEXT DEFAULT 'CLINICAL_DIABETIC'"),
            ("hardware_mode", "TEXT DEFAULT 'TRIAD'"),
            ("calorie_budget", "INTEGER DEFAULT 2000"),
            ("carb_budget", "INTEGER DEFAULT 135"),
            ("protein_target", "INTEGER DEFAULT 75"),
            ("fluid_target_oz", "REAL DEFAULT 64.0"),
        ]:
            if col not in existing_up_cols:
                cur.execute(f"ALTER TABLE user_profiles ADD COLUMN {col} {ddl}")

        # Ensure primary clinical profile USR-9482-01 exists cleanly
        now_iso = datetime.datetime.now().isoformat()
        cur.execute("""
            INSERT OR IGNORE INTO user_profiles
            (user_uid, user_callsign, assigned_registry, baseline_a1c, eag_target_low, eag_target_high,
             database_filename, created_at, status, profile_mode, hardware_mode, calorie_budget, carb_budget, protein_target, fluid_target_oz)
            VALUES ('USR-9482-01', 'John (Primary • 5010)', 'BFM-5010-01', 6.5, 70.0, 140.0,
                    'telemetry.db', ?, 'ACTIVE', 'CLINICAL_DIABETIC', 'TRIAD', 2000, 135, 75, 64.0)
        """, (now_iso,))

        # 2. Create registered_watches table (Multi-Watch Family Support)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS registered_watches (
                watch_id TEXT PRIMARY KEY,
                watch_mac TEXT UNIQUE,
                ble_name TEXT DEFAULT '',
                model_number INTEGER DEFAULT 0,
                firmware_version TEXT DEFAULT '',
                soc_platform TEXT DEFAULT '',
                dial_shape INTEGER DEFAULT 0,
                max_dial_bytes INTEGER DEFAULT 0,
                assigned_user_uid TEXT DEFAULT 'USR-9482-01',
                capabilities_json TEXT DEFAULT '{}',
                compatibility_tier TEXT DEFAULT 'UNKNOWN',
                last_analyzed_at TEXT,
                status TEXT DEFAULT 'ACTIVE'
            )
        """)
        cur.execute("""
            INSERT OR IGNORE INTO registered_watches
            (watch_id, watch_mac, ble_name, model_number, firmware_version, soc_platform, dial_shape,
             max_dial_bytes, assigned_user_uid, capabilities_json, compatibility_tier, last_analyzed_at, status)
            VALUES ('VEE_5010', '8B:DE:40:83:F6:16', 'VEE', 5010, '00.16.16.00', 'JieLi (cpuType=1)', 50,
                    600960, 'USR-9482-01',
                    '{"watchDataDay":3,"sportModelDay":3,"originProtocolVersion":5,"bloodGlucoseTag":4,"ecgType":6,"tempType":4,"sleepTag":1,"sportModelType":3,"bloodComp":1,"bodyComp":1}',
                    'TIER 1 FULL CLINICAL', ?, 'ACTIVE')
        """, (now_iso,))

        # 3. Rebuild registered_cells if linked_watch_mac still has UNIQUE NOT NULL (blocks Phone-Only users)
        row_sql = cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='registered_cells'").fetchone()
        if row_sql and row_sql[0] and "UNIQUE NOT NULL" in row_sql[0] and "linked_watch_mac" in row_sql[0]:
            cur.execute("ALTER TABLE registered_cells RENAME TO _registered_cells_old")
            cur.execute("""
                CREATE TABLE registered_cells (
                    cell_id TEXT PRIMARY KEY,
                    registry_number TEXT NOT NULL,
                    user_uid TEXT NOT NULL,
                    user_callsign TEXT NOT NULL,
                    linked_watch_mac TEXT DEFAULT '',
                    phone_name TEXT NOT NULL,
                    phone_esn TEXT UNIQUE NOT NULL,
                    pairing_token TEXT NOT NULL,
                    registered_at TEXT NOT NULL,
                    last_docked_at TEXT,
                    status TEXT DEFAULT 'ACTIVE',
                    FOREIGN KEY(user_uid) REFERENCES user_profiles(user_uid)
                )
            """)
            cur.execute("""
                INSERT INTO registered_cells
                (cell_id, registry_number, user_uid, user_callsign, linked_watch_mac, phone_name, phone_esn, pairing_token, registered_at, last_docked_at, status)
                SELECT cell_id, registry_number, user_uid, user_callsign, COALESCE(linked_watch_mac, ''), phone_name, phone_esn, pairing_token, registered_at, last_docked_at, status
                FROM _registered_cells_old
            """)
            cur.execute("DROP TABLE _registered_cells_old")

        # 4. Add user_uid scoping to feeling_entries, daily_med_adherence, user_medications_store
        for tbl in ("feeling_entries", "daily_med_adherence", "user_medications_store"):
            cols = {r[1] for r in cur.execute(f"PRAGMA table_info({tbl})").fetchall()}
            if "user_uid" not in cols:
                cur.execute(f"ALTER TABLE {tbl} ADD COLUMN user_uid TEXT DEFAULT 'USR-9482-01'")

        dma_sql = cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='daily_med_adherence'").fetchone()
        if dma_sql and dma_sql[0] and "PRIMARY KEY (user_uid, date_key)" not in dma_sql[0]:
            cur.execute("ALTER TABLE daily_med_adherence RENAME TO _daily_med_adherence_old")
            cur.execute("""
                CREATE TABLE daily_med_adherence (
                    date_key TEXT NOT NULL,
                    user_uid TEXT NOT NULL DEFAULT 'USR-9482-01',
                    state INTEGER DEFAULT 0,
                    morning_taken_at TEXT DEFAULT '',
                    dinner_taken_at TEXT DEFAULT '',
                    source TEXT DEFAULT 'BFM_DESKTOP',
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (user_uid, date_key)
                )
            """)
            cur.execute("""
                INSERT OR IGNORE INTO daily_med_adherence
                (date_key, user_uid, state, morning_taken_at, dinner_taken_at, source, updated_at)
                SELECT date_key, COALESCE(user_uid, 'USR-9482-01'), state, morning_taken_at, dinner_taken_at, source, updated_at
                FROM _daily_med_adherence_old
            """)
            cur.execute("DROP TABLE _daily_med_adherence_old")

        ums_sql = cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='user_medications_store'").fetchone()
        if ums_sql and ums_sql[0] and "CHECK (id = 1)" in ums_sql[0]:
            cur.execute("ALTER TABLE user_medications_store RENAME TO _user_medications_store_old")
            cur.execute("""
                CREATE TABLE user_medications_store (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_uid TEXT UNIQUE DEFAULT 'USR-9482-01',
                    medications_json TEXT NOT NULL DEFAULT '[]',
                    changes_json TEXT NOT NULL DEFAULT '[]',
                    updated_at TEXT NOT NULL DEFAULT ''
                )
            """)
            cur.execute("""
                INSERT OR IGNORE INTO user_medications_store
                (id, user_uid, medications_json, changes_json, updated_at)
                SELECT id, COALESCE(user_uid, 'USR-9482-01'), medications_json, changes_json, updated_at
                FROM _user_medications_store_old
            """)
            cur.execute("DROP TABLE _user_medications_store_old")

        # Ensure vital_records includes user_uid in unique constraint so different family members never collide
        vr_sql = cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='vital_records'").fetchone()
        cur.execute("DROP INDEX IF EXISTS idx_vital_dedup")
        if vr_sql and vr_sql[0] and "UNIQUE(user_uid, device_id, timestamp, metric, mode)" not in vr_sql[0]:
            cur.execute("ALTER TABLE vital_records RENAME TO _vital_records_old")
            cur.execute("""
                CREATE TABLE vital_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    metric TEXT NOT NULL,
                    value1 REAL,
                    value2 REAL,
                    unit TEXT,
                    progress INTEGER,
                    status TEXT,
                    mode TEXT,
                    raw_hex TEXT,
                    user_uid TEXT DEFAULT 'USR-9482-01',
                    device_id TEXT DEFAULT 'VEE_5010',
                    UNIQUE(user_uid, device_id, timestamp, metric, mode)
                )
            """)
            cur.execute("""
                INSERT OR IGNORE INTO vital_records
                (id, timestamp, metric, value1, value2, unit, progress, status, mode, raw_hex, user_uid, device_id)
                SELECT id, timestamp, metric, value1, value2, unit, progress, status, mode, raw_hex,
                       COALESCE(user_uid, 'USR-9482-01'), COALESCE(device_id, 'VEE_5010')
                FROM _vital_records_old
            """)
            cur.execute("DROP TABLE _vital_records_old")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_vital_ts ON vital_records(timestamp)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_vital_metric ON vital_records(metric)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_vital_user_dev ON vital_records(user_uid, device_id, timestamp)")

        # 5. Workstream 3: SportModel / Walk Mode tables (0xD3/0xD4, 1 sample/min = 60/hr)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS workout_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_uid TEXT DEFAULT 'USR-9482-01',
                device_id TEXT DEFAULT 'VEE_5010',
                crc INTEGER DEFAULT 0,
                sport_type INTEGER DEFAULT 2,
                sport_name TEXT DEFAULT 'Outdoor Walk',
                start_time TEXT NOT NULL,
                stop_time TEXT NOT NULL,
                duration_sec INTEGER DEFAULT 0,
                steps INTEGER DEFAULT 0,
                distance_km REAL DEFAULT 0.0,
                kcals REAL DEFAULT 0.0,
                avg_hr INTEGER DEFAULT 0,
                pace_sec_km INTEGER DEFAULT 0,
                aerobic_sec INTEGER DEFAULT 0,
                pause_count INTEGER DEFAULT 0,
                pause_sec INTEGER DEFAULT 0,
                record_count INTEGER DEFAULT 0,
                raw_hex TEXT DEFAULT '',
                created_at TEXT DEFAULT '',
                UNIQUE(user_uid, device_id, start_time, crc)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS workout_samples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                user_uid TEXT DEFAULT 'USR-9482-01',
                device_id TEXT DEFAULT 'VEE_5010',
                timestamp TEXT NOT NULL,
                minute_idx INTEGER NOT NULL,
                hr_bpm INTEGER DEFAULT 0,
                steps_min INTEGER DEFAULT 0,
                distance_m INTEGER DEFAULT 0,
                kcal_min REAL DEFAULT 0.0,
                sport_load INTEGER DEFAULT 0,
                is_paused INTEGER DEFAULT 0,
                UNIQUE(session_id, minute_idx)
            )
        """)

        # 6. BFM Server Dial Upload Audit Log
        cur.execute("""
            CREATE TABLE IF NOT EXISTS dial_upload_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transport TEXT NOT NULL,
                dial_kind TEXT NOT NULL,
                dial_id TEXT NOT NULL,
                watch_mac TEXT DEFAULT '',
                status TEXT DEFAULT 'QUEUED',
                result_json TEXT DEFAULT '{}',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        conn.commit()
        conn.close()
        print("[CHARLIE DB] Multi-User Family, Registered Watches, & SportMode 0xD4 schema initialized cleanly.")


# ---------------------------------------------------------------------------
# Workstream 2: 0xA7 Packages 1-5 Parser & Universal Watch Analyzer
# ---------------------------------------------------------------------------
def _hex_to_bytes(hx):
    if isinstance(hx, (bytes, bytearray)):
        return bytes(hx)
    clean = "".join(c for c in str(hx or "") if c in "0123456789abcdefABCDEF")
    if len(clean) % 2:
        clean = clean[:-1]
    return bytes.fromhex(clean)


def parse_0xa7_capabilities(a1_hex=None, a7_hex_list=None, c7_hex=None, p50_hex_list=None, cal_hex=None, sport_crc_hex=None, services=None):
    """Decode Veepoo 0xA1 + 0xA7 Pkgs 1-5 + 0x50 + 0xC7 into structured hardware report (matches vp_aa.java)."""
    caps = {
        "model_number": 0,
        "firmware_version": "",
        "watch_data_day": 3,
        "sport_model_day": 0,
        "origin_protocol_version": 0,
        "blood_glucose_tag": 0,
        "cpu_type": 0,
        "soc_platform": "Unknown / Nordic",
        "dial_server_slots": 0,
        "dial_custom_slots": 0,
        "dial_builtin_styles": 0,
        "ecg_type": 0,
        "temp_type": 0,
        "spo2_type": 0,
        "hrv_type": 0,
        "precision_sleep": False,
        "sport_model_type": 0,
        "blood_comp": False,
        "body_comp": False,
        "met_support": False,
        "stress_support": False,
        "dial_shape": 0,
        "max_dial_bytes": 0,
        "flash_addr": 0,
        "active_dial_slot": 0,
        "glucose_cal_mode": 0,
        "sport_crc_count": 0,
        "has_ae00_jieli": False,
        "has_f003_nordic": False,
        "has_f008_veepoo": False,
        "services": services or [],
    }

    if services:
        sl = [s.lower() for s in services]
        caps["has_ae00_jieli"] = any("ae00" in s for s in sl)
        caps["has_f003_nordic"] = any("f003" in s for s in sl)
        caps["has_f008_veepoo"] = any("f008" in s for s in sl)

    b_a1 = _hex_to_bytes(a1_hex)
    if len(b_a1) >= 10 and b_a1[0] == 0xA1:
        caps["model_number"] = (b_a1[4] << 8) | b_a1[5]
        caps["firmware_version"] = f"{b_a1[6]:02d}.{b_a1[7]:02d}.{b_a1[8]:02d}.{b_a1[9]:02d}"

    for hx in (a7_hex_list or []):
        b = _hex_to_bytes(hx)
        if len(b) < 20 or b[0] != 0xA7:
            continue
        pkg = b[19]
        if pkg == 1:
            caps["bp_support"] = b[1] != 0
            caps["hr_continuous"] = b[18] != 1
        elif pkg == 2:
            if b[2] != 0:
                caps["watch_data_day"] = b[2]
            caps["sport_model_day"] = b[5]
            caps["dial_builtin_styles"] = b[6]
            caps["breath_support"] = b[7] != 0
            caps["hrv_type"] = b[8]
            caps["origin_protocol_version"] = b[10]
            caps["precision_sleep"] = b[13] != 0
            caps["ecg_type"] = b[15]
            caps["sport_model_type"] = b[16]
        elif pkg == 3:
            caps["big_data_tran_type"] = b[1]
            caps["dial_server_slots"] = (b[2] >> 4) & 0x0F
            caps["dial_custom_slots"] = b[2] & 0x0F
            caps["temp_type"] = b[7]
            caps["spo2_type"] = b[12] if len(b) > 12 else 0
            caps["blood_glucose_tag"] = b[15]
            caps["cpu_type"] = b[16]
            caps["met_support"] = b[17] in (2, 3)
            caps["stress_support"] = b[18] in (2, 3)
            if b[16] == 1 or caps["has_ae00_jieli"]:
                caps["soc_platform"] = "JieLi (cpuType=1, RCSP AE00)"
            elif caps["has_f003_nordic"]:
                caps["soc_platform"] = "Nordic nRF (DOOG F003)"
            else:
                caps["soc_platform"] = f"Veepoo SoC (cpuType={b[16]})"
        elif pkg == 4:
            caps["blood_comp"] = b[1] != 0
            caps["body_comp"] = b[2] != 0
            caps["mini_checkup"] = b[17] != 0

    for hx in (p50_hex_list or []):
        b = _hex_to_bytes(hx)
        if len(b) >= 16 and b[0] == 0x50 and b[1] == 0x02 and b[3] == 0x01:
            addr = struct.unpack_from("<I", b, 4)[0]
            mlen = struct.unpack_from("<I", b, 8)[0]
            shape = struct.unpack_from("<H", b, 14)[0]
            if mlen > caps["max_dial_bytes"]:
                caps["max_dial_bytes"] = mlen
            if shape > 0:
                caps["dial_shape"] = shape
            if addr > 0:
                caps["flash_addr"] = addr

    b_c7 = _hex_to_bytes(c7_hex)
    if len(b_c7) >= 4 and b_c7[0] == 0xC7:
        caps["active_dial_slot"] = b_c7[2]

    b_cal = _hex_to_bytes(cal_hex)
    if len(b_cal) >= 4 and b_cal[0] == 0x89:
        caps["glucose_cal_mode"] = b_cal[3]

    b_sc = _hex_to_bytes(sport_crc_hex)
    if len(b_sc) >= 4 and b_sc[0] == 0xD3 and b_sc[1] not in (0, 2):
        caps["sport_crc_count"] = max(0, sum(1 for k in range(2, 18, 2) if (b_sc[k] | b_sc[k + 1]) != 0))

    # Compatibility Tier Scoring
    if not caps["has_f008_veepoo"] and caps["model_number"] == 0:
        tier = "INCOMPATIBLE (NO VEEPOO F008 SERVICE)"
    elif caps["origin_protocol_version"] >= 5 and caps["blood_glucose_tag"] > 0:
        tier = "TIER 1 FULL CLINICAL (0xDF + Optical Glucose + Sleep)"
    elif caps["origin_protocol_version"] >= 5:
        tier = "TIER 2 VITALS / FITNESS (0xDF 5-Min, No Optical Glucose)"
    else:
        tier = f"TIER 3 LEGACY (OriginV{caps['origin_protocol_version']} 0xD1/0xD2 30-Min)"
    caps["compatibility_tier"] = tier
    return caps


async def analyze_watch_bleak_async(target_mac=None, target_name=None):
    """Connect to any Veepoo/FITAOS watch via Bleak and execute full read-only Analyze Watch audit."""
    if not BLEAK_OK:
        return {"ok": False, "error": "Bleak BLE library not available on server"}

    tmac = (target_mac or "").strip().upper()
    tname = (target_name or "").strip().lower()
    devices = await BleakScanner.discover(timeout=5.0, return_adv=True)
    chosen = None
    for dev, adv in devices.values():
        dmac = (dev.address or "").upper()
        dname = (dev.name or "").lower()
        uuids = [u.lower() for u in (adv.service_uuids or [])]
        mfg = adv.manufacturer_data or {}
        if tmac and dmac == tmac:
            chosen = dev
            break
        if tname and tname in dname:
            chosen = dev
            break
        if any("f0080001" in u or "fee7" in u for u in uuids) or (63736 in mfg) or any(k in dname for k in ("vee", "fitaos", "h8", "vx01", "vx001")):
            chosen = dev
            break

    if not chosen:
        return {"ok": False, "error": "No Veepoo / H8 / FITAOS watch found during BLE discovery"}

    rx_pkts = []
    async with BleakClient(chosen.address, timeout=14.0) as client:
        svc_uuids = [s.uuid.lower() for s in client.services]
        has_f008 = jde.VEEPOO_SVC_UUID in svc_uuids

        def on_rx(_s, data):
            rx_pkts.append(bytes(data))

        if has_f008:
            await client.start_notify(jde.VEEPOO_RX_UUID, on_rx)
            now = time.localtime()
            a1 = bytearray(20)
            a1[0] = 0xA1
            a1[4], a1[5] = (now.tm_year >> 8) & 0xFF, now.tm_year & 0xFF
            a1[6], a1[7], a1[8], a1[9], a1[10] = now.tm_mon, now.tm_mday, now.tm_hour, now.tm_min, now.tm_sec
            a1[12] = 0x01
            a1[13] = 0xE0
            await client.write_gatt_char(jde.VEEPOO_TX_UUID, bytes(a1), response=False)
            await asyncio.sleep(0.7)
            for cmd in (
                bytes([0x50, 0x02, 0x01] + [0] * 17),
                bytes([0x50, 0x02, 0x02] + [0] * 17),
                bytes([0xC7, 0x02] + [0] * 18),
                bytes([0x89, 0x02, 0x02] + [0] * 17),
                bytes([0xD3, 0x01] + [0] * 18),
            ):
                await client.write_gatt_char(jde.VEEPOO_TX_UUID, cmd, response=False)
                await asyncio.sleep(0.35)

    a1_hex = next((p.hex(" ") for p in rx_pkts if p and p[0] == 0xA1), "")
    a7_list = [p.hex(" ") for p in rx_pkts if p and p[0] == 0xA7]
    p50_list = [p.hex(" ") for p in rx_pkts if p and p[0] == 0x50]
    c7_hex = next((p.hex(" ") for p in rx_pkts if p and p[0] == 0xC7), "")
    cal_hex = next((p.hex(" ") for p in rx_pkts if p and p[0] == 0x89), "")
    d3_hex = next((p.hex(" ") for p in rx_pkts if p and p[0] == 0xD3), "")
    caps = parse_0xa7_capabilities(a1_hex, a7_list, c7_hex, p50_list, cal_hex, d3_hex, services=svc_uuids)
    caps["watch_mac"] = chosen.address
    caps["ble_name"] = chosen.name or ""
    caps["rx_count"] = len(rx_pkts)
    return {"ok": True, "analysis": caps}


# ---------------------------------------------------------------------------
# Workstream 3: SportModel 0xD3 / 0xD4 Binary Parser (60 samples/hr)
# ---------------------------------------------------------------------------
def parse_sport_model_0xd4(frames_hex, crc_hint=0):
    """Parse Veepoo 0xD4 SportModel frames matching vp_cs.java (42-byte Head + 16-byte/min items)."""
    pkts = [_hex_to_bytes(f) for f in (frames_hex or []) if len(_hex_to_bytes(f)) >= 16]
    if len(pkts) < 3:
        return None

    head = bytearray(42)
    for i in range(3):
        chunk = pkts[i][6:20]
        head[i * 14:i * 14 + len(chunk)] = chunk

    s_yr = struct.unpack_from("<H", head, 1)[0]
    s_mo, s_dy, s_hh, s_mi, s_sc = head[3], head[4], head[5], head[6], head[7]
    e_yr = struct.unpack_from("<H", head, 8)[0]
    e_mo, e_dy, e_hh, e_mi, e_sc = head[10], head[11], head[12], head[13], head[14]

    steps = struct.unpack_from("<I", head, 15)[0]
    dist_km = round(struct.unpack_from("<I", head, 19)[0] / 1000.0, 4)
    kcals = round(struct.unpack_from("<I", head, 23)[0] / 10.0, 1)
    sport_load = struct.unpack_from("<I", head, 27)[0]
    rec_count = struct.unpack_from("<H", head, 31)[0]
    pause_cnt = head[33]
    pause_sec = struct.unpack_from("<H", head, 34)[0]
    crc_val = struct.unpack_from("<H", head, 36)[0] or int(crc_hint or 0)
    sport_type = head[38]

    start_dt = datetime.datetime(max(2020, s_yr), max(1, min(12, s_mo)), max(1, min(31, s_dy)), s_hh % 24, s_mi % 60, s_sc % 60)
    stop_dt = datetime.datetime(max(2020, e_yr), max(1, min(12, e_mo)), max(1, min(31, e_dy)), e_hh % 24, e_mi % 60, e_sc % 60)
    duration_sec = max(0, int((stop_dt - start_dt).total_seconds()))
    active_sec = max(0, duration_sec - pause_sec)
    pace_sec_km = int(active_sec / dist_km) if dist_km > 0.01 else 0

    samples = []
    valid_hrs = []
    aerobic_mins = 0
    for idx in range(3, len(pkts)):
        p = pkts[idx]
        if len(p) < 16:
            continue
        minute_idx = max(0, struct.unpack_from("<H", p, 1)[0] - 3)
        hr_bpm = p[6]
        s_load = struct.unpack_from("<H", p, 7)[0]
        s_steps = struct.unpack_from("<H", p, 9)[0]
        s_kcal = round(struct.unpack_from("<H", p, 11)[0] / 10.0, 2)
        s_dist_m = struct.unpack_from("<H", p, 13)[0]
        is_paused = 1 if p[15] != 0 else 0
        sample_ts = (start_dt + datetime.timedelta(minutes=minute_idx)).isoformat(timespec="seconds")
        if 30 <= hr_bpm <= 220:
            valid_hrs.append(hr_bpm)
        if 0 < hr_bpm <= 120:
            aerobic_mins += 1
        samples.append({
            "minute_idx": minute_idx,
            "timestamp": sample_ts,
            "hr_bpm": hr_bpm,
            "steps_min": s_steps,
            "distance_m": s_dist_m,
            "kcal_min": s_kcal,
            "sport_load": s_load,
            "is_paused": is_paused,
        })

    avg_hr = round(sum(valid_hrs) / len(valid_hrs)) if valid_hrs else 0
    return {
        "crc": crc_val,
        "sport_type": sport_type,
        "sport_name": ESPORT_TYPE_NAMES.get(sport_type, f"Sport #{sport_type}"),
        "start_time": start_dt.isoformat(timespec="seconds"),
        "stop_time": stop_dt.isoformat(timespec="seconds"),
        "duration_sec": duration_sec,
        "steps": steps,
        "distance_km": dist_km,
        "kcals": kcals,
        "sport_load": sport_load,
        "avg_hr": avg_hr,
        "pace_sec_km": pace_sec_km,
        "aerobic_sec": min(duration_sec, aerobic_mins * 60),
        "pause_count": pause_cnt,
        "pause_sec": pause_sec,
        "record_count": rec_count or len(samples),
        "samples": samples,
    }


def save_workout_session(db_path, db_lock, session, user_uid="USR-9482-01", device_id="VEE_5010", raw_hex=""):
    """Persist parsed SportModel session + 1-min samples into Charlie SQLite cleanly."""
    with db_lock:
        conn = sqlite3.connect(db_path, timeout=20.0)
        cur = conn.cursor()
        now_iso = datetime.datetime.now().isoformat()
        cur.execute("""
            INSERT INTO workout_sessions
            (user_uid, device_id, crc, sport_type, sport_name, start_time, stop_time, duration_sec,
             steps, distance_km, kcals, avg_hr, pace_sec_km, aerobic_sec, pause_count, pause_sec,
             record_count, raw_hex, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_uid, device_id, start_time, crc) DO UPDATE SET
                stop_time=excluded.stop_time, duration_sec=excluded.duration_sec,
                steps=excluded.steps, distance_km=excluded.distance_km, kcals=excluded.kcals,
                avg_hr=excluded.avg_hr, pace_sec_km=excluded.pace_sec_km,
                aerobic_sec=excluded.aerobic_sec, record_count=excluded.record_count
        """, (
            user_uid, device_id, int(session.get("crc", 0)), int(session.get("sport_type", 2)), str(session.get("sport_name", "Outdoor Walk")),
            session["start_time"], session.get("stop_time", session["start_time"]), int(session.get("duration_sec", 0)), int(session.get("steps", 0)),
            float(session.get("distance_km", 0.0)), float(session.get("kcals", 0.0)), int(session.get("avg_hr", 0)), int(session.get("pace_sec_km", 0)),
            int(session.get("aerobic_sec", 0)), int(session.get("pause_count", 0)), int(session.get("pause_sec", 0)),
            int(session.get("record_count", len(session.get("samples", [])))), raw_hex[:1200], now_iso,
        ))
        cur.execute(
            "SELECT id FROM workout_sessions WHERE user_uid=? AND device_id=? AND start_time=? AND crc=?",
            (user_uid, device_id, session["start_time"], session["crc"]),
        )
        sid = cur.fetchone()[0]
        for s in session.get("samples", []):
            cur.execute("""
                INSERT OR REPLACE INTO workout_samples
                (session_id, user_uid, device_id, timestamp, minute_idx, hr_bpm, steps_min, distance_m, kcal_min, sport_load, is_paused)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                sid, user_uid, device_id, s["timestamp"], s["minute_idx"],
                s["hr_bpm"], s["steps_min"], s["distance_m"], s["kcal_min"], s["sport_load"], s["is_paused"],
            ))
        conn.commit()
        conn.close()
        return sid


# ---------------------------------------------------------------------------
# HTTP GET / POST Extensions for Charlie Server
# ---------------------------------------------------------------------------
def handle_charlie_get(handler, clean_path, qs, db_lock):
    """Handle Charlie-exclusive GET endpoints. Returns True if handled, False otherwise."""
    if clean_path == "/api/dials/library":
        handler.send_json_response(jde.get_full_library())
        return True

    if clean_path.startswith("/api/dials/file/"):
        parts = clean_path[len("/api/dials/file/"):].split("/", 1)
        if len(parts) == 2:
            kind, fname = parts[0], os.path.basename(parts[1])
            dir_map = {
                "cloud": jde.CLOUD_DIR,
                "custom": jde.CUSTOM_DIR,
                "thumb": jde.THUMB_DIR,
                "rgb565": jde.JL_OUT_DIR,
            }
            target_dir = dir_map.get(kind)
            if target_dir:
                fp = os.path.join(target_dir, fname)
                if os.path.exists(fp) and os.path.isfile(fp):
                    ctype = "image/png" if fname.endswith(".png") else ("image/bmp" if fname.endswith(".bmp") else "application/octet-stream")
                    data = open(fp, "rb").read()
                    handler.send_response(200)
                    handler.send_header("Content-Type", ctype)
                    handler.send_header("Access-Control-Allow-Origin", "*")
                    handler.send_header("Content-Length", str(len(data)))
                    handler.end_headers()
                    handler.wfile.write(data)
                    return True
        handler.send_json_response({"error": "Dial file not found"}, 404)
        return True

    if clean_path == "/api/dials/rom_dump_status":
        dump_dir = os.path.join(jde.DIALS_ROOT, "vee_rom_dump")
        report_path = os.path.join(dump_dir, "comparison_report.json")
        if os.path.exists(report_path):
            try:
                handler.send_json_response(json.load(open(report_path, "r", encoding="utf-8")))
            except Exception as e:
                print(f"[MIL-SPEC HANDLED FAULT] rom_dump_status: {e}")
                handler.send_json_response({"ok": False, "dials": [], "error": str(e)})
        else:
            handler.send_json_response({"ok": True, "dials": []})
        return True

    if clean_path == "/api/family/profiles":
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            profs = [dict(r) for r in conn.execute("SELECT * FROM user_profiles ORDER BY user_uid").fetchall()]
            watches = [dict(r) for r in conn.execute("SELECT * FROM registered_watches ORDER BY watch_id").fetchall()]
            cells = [dict(r) for r in conn.execute("SELECT cell_id, user_uid, user_callsign, linked_watch_mac, phone_name, status, last_docked_at FROM registered_cells ORDER BY cell_id").fetchall()]
            conn.close()
        handler.send_json_response({"profiles": profs, "watches": watches, "cells": cells})
        return True

    if clean_path == "/api/watches":
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            watches = [dict(r) for r in conn.execute("SELECT * FROM registered_watches ORDER BY watch_id").fetchall()]
            conn.close()
        handler.send_json_response({"watches": watches})
        return True

    if clean_path == "/api/workouts":
        uid = qs.get("user_uid", [None])[0]
        with db_lock:
            conn = sqlite3.connect(WATCH_DB_PATH)
            conn.row_factory = sqlite3.Row
            if uid:
                sess = [dict(r) for r in conn.execute("SELECT * FROM workout_sessions WHERE user_uid=? ORDER BY start_time DESC LIMIT 30", (uid,)).fetchall()]
            else:
                sess = [dict(r) for r in conn.execute("SELECT * FROM workout_sessions ORDER BY start_time DESC LIMIT 30").fetchall()]
            for s in sess:
                s["samples"] = [dict(x) for x in conn.execute("SELECT * FROM workout_samples WHERE session_id=? ORDER BY minute_idx ASC", (s["id"],)).fetchall()]
            conn.close()
        handler.send_json_response({"sessions": sess})
        return True

    return False


def handle_charlie_post(handler, clean_path, payload, db_lock):
    """Handle Charlie-exclusive POST endpoints. Returns True if handled, False otherwise."""
    if clean_path == "/api/dials/cloud/sync":
        res = jde.sync_cloud_catalog(
            dial_shape=int(payload.get("dial_shape", 50)),
            bin_protocol=int(payload.get("bin_protocol", 2)),
            max_length=int(payload.get("max_length", 600960)),
            device_number=str(payload.get("device_number", "5010")),
            device_version=str(payload.get("device_version", "00.16.16")),
        )
        handler.send_json_response(res)
        return True

    if clean_path == "/api/dials/custom/save":
        try:
            entry = jde.save_custom_dial(
                title=payload.get("title") or payload.get("name") or "Custom Dial",
                big_png_b64=payload.get("big_png_base64", ""),
                thumb_png_b64=payload.get("thumb_png_base64"),
                widget_cfg=payload.get("widget_cfg"),
                glucose_mgdl=payload.get("glucose_mgdl"),
                user_uid=payload.get("user_uid", "USR-9482-01"),
                collection_code=payload.get("collection_code"),
                layout_mode=payload.get("layout_mode", "bfm1_digital"),
                theme=payload.get("theme", "clinical_dark"),
                slot_target=payload.get("slot_target", "slot6"),
                upsert_id=payload.get("upsert_id"),
            )
            handler.send_json_response({"ok": True, "dial": entry})
        except Exception as e:
            handler.send_json_response({"ok": False, "error": str(e)}, 400)
        return True

    if clean_path == "/api/dials/custom/delete":
        dial_id = payload.get("id", "")
        ok = jde.delete_custom_dial(dial_id)
        handler.send_json_response({"ok": ok, "deleted_id": dial_id})
        return True

    if clean_path == "/api/dials/upload":
        transport = payload.get("transport", "pc_rcsp")
        dial_kind = payload.get("dial_kind", "custom")
        dial_id = payload.get("dial_id", "")
        watch_mac = payload.get("watch_mac", "8B:DE:40:83:F6:16")
        widget_cfg = payload.get("widget_cfg") or {}

        if transport != "pc_rcsp":
            handler.send_json_response({"ok": False, "error": "BFM Server direct BLE (pc_rcsp) only; Cell watch-face upload is disabled."}, 400)
            return True

        if dial_kind == "cloud" and dial_id:
            try:
                jde.ensure_cloud_dial_downloaded(dial_id)
            except Exception as e:
                handler.send_json_response({"ok": False, "error": f"Cloud dial download error: {e}"}, 400)
                return True
        uploader = jde.JieLiBleDialUploader(target_mac=watch_mac)
        upload_mode = "upload_cloud" if dial_kind == "cloud" else ("upload_custom_watch" if dial_kind == "custom_watch" else "upload_custom")
        res = asyncio.run(uploader.probe_and_test_upload(
            mode=upload_mode,
            dial_name=dial_id,
            widget_cfg=widget_cfg,
        ))
        now_iso = datetime.datetime.now().isoformat()
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                INSERT INTO dial_upload_tasks (transport, dial_kind, dial_id, watch_mac, status, result_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, ("pc_rcsp", dial_kind, dial_id, watch_mac, "FLASHED" if res.get("ok") else "FAILED", json.dumps(res), now_iso, now_iso))
            conn.commit()
            conn.close()
        handler.send_json_response(res)
        return True

    if clean_path == "/api/dials/rcsp_auth_encrypt":
        raw_hex = (payload.get("rand17_hex") or "").strip()
        try:
            raw = bytes.fromhex(raw_hex)
            if len(raw) != 17 or raw[0] != 0x00:
                raise ValueError(f"Expected 17-byte 0x00+rand16 hex, got len={len(raw)}")
            enc = jde.jl_rcsp_encrypt_auth(raw)
            handler.send_json_response({"ok": True, "enc17_hex": enc.hex()})
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] /api/dials/rcsp_auth_encrypt: {e}")
            handler.send_json_response({"ok": False, "error": str(e)}, status=400)
        return True

    if clean_path == "/api/dials/prepare_payload":
        dial_kind = (payload.get("dial_kind") or "cloud").strip()
        dial_id = (payload.get("dial_id") or "").strip()
        screen_w = max(64, int(payload.get("screen_w") or jde.BIG_W))
        screen_h = max(64, int(payload.get("screen_h") or jde.BIG_H))
        try:
            files = []
            widget_cfg = None
            if dial_kind in ("custom", "custom_watch"):
                manifest = jde._load_manifest()
                entry = next((d for d in manifest if d.get("id") == dial_id), None)
                eff_layout = (payload.get("layout_mode") or (entry.get("layout_mode") if entry else None) or "bfm1_digital")
                widget_cfg = (entry.get("widget_cfg") if entry else None) or {
                    "time_pos": 1,
                    "up_widget": 0,
                    "down_widget": 0,
                    "color_rgb888": 0xFFFFFF,
                }
                big_path = os.path.join(jde.CUSTOM_DIR, entry["big_file"]) if (entry and entry.get("big_file")) else os.path.join(jde.CUSTOM_DIR, f"{dial_id}_bgp_w001.png")
                if not os.path.exists(big_path):
                    raise FileNotFoundError(f"Custom dial PNG not found: {dial_id}")
                with open(big_path, "rb") as f:
                    png_bytes = f.read()
                sw, sh, srgba = jde.decode_png_rgba(png_bytes)
                rgba_big = jde.resize_rgba(sw, sh, srgba, screen_w, screen_h)
                tw, th = (jde.THUMB_W, jde.THUMB_H) if (screen_w, screen_h) == (jde.BIG_W, jde.BIG_H) else (max(64, int(screen_w * 0.70) & ~1), max(64, int(screen_h * 0.70) & ~1))
                rgba_thumb = jde.resize_rgba(screen_w, screen_h, rgba_big, tw, th)
                if dial_kind == "custom_watch":
                    watch_bytes = jde.build_bfm_watch_binary(rgba_big, rgba_thumb, screen_w, screen_h, layout_mode=eff_layout)
                    files.append({
                        "name": "WATCH129",
                        "b64": base64.b64encode(watch_bytes).decode("ascii"),
                        "size": len(watch_bytes),
                        "crc16": jde.jl_crc16(watch_bytes),
                    })
                    activate_name = "/WATCH129"
                    activate_flag = 1
                else:
                    eff_layout = "slot5_photo"
                    big_res = jde.encode_br28_bmp_to_res(rgba_big, screen_w, screen_h)
                    thumb_res = jde.encode_br28_bmp_to_res(rgba_thumb, tw, th)
                    files.append({
                        "name": "BGP_W000",
                        "b64": base64.b64encode(thumb_res).decode("ascii"),
                        "size": len(thumb_res),
                        "crc16": jde.jl_crc16(thumb_res),
                        "enable_cmd": "/BGP_W000",
                    })
                    files.append({
                        "name": "BGP_W001",
                        "b64": base64.b64encode(big_res).decode("ascii"),
                        "size": len(big_res),
                        "crc16": jde.jl_crc16(big_res),
                        "enable_cmd": "/BGP_W001",
                    })
                    activate_name = "/BGP_W001"
                    activate_flag = 4
            else:
                eff_layout = "cloud_watch"
                watch_path = os.path.join(jde.CLOUD_DIR, f"{dial_id}.watch")
                if not os.path.exists(watch_path):
                    dl_info = jde.ensure_cloud_dial_downloaded(dial_id)
                    watch_path = dl_info.get("watch_path") if isinstance(dl_info, dict) else dl_info
                if not watch_path or not os.path.exists(watch_path):
                    raise FileNotFoundError(f"Cloud dial not found: {dial_id}")
                with open(watch_path, "rb") as f:
                    dial_bytes = f.read()
                canonical_name = jde.extract_watch_container_stem(dial_bytes, fallback="WATCH009")
                files.append({
                    "name": canonical_name,
                    "b64": base64.b64encode(dial_bytes).decode("ascii"),
                    "size": len(dial_bytes),
                    "crc16": jde.jl_crc16(dial_bytes),
                })
                activate_name = f"/{canonical_name}"
                activate_flag = 1
            handler.send_json_response({
                "ok": True,
                "dial_kind": dial_kind,
                "dial_id": dial_id,
                "slot_target": "slot5" if dial_kind == "custom" else "slot6",
                "layout_mode": eff_layout,
                "screen_w": screen_w,
                "screen_h": screen_h,
                "files": files,
                "widget_cfg": widget_cfg,
                "activate_name": activate_name,
                "activate_flag": activate_flag,
            })
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] /api/dials/prepare_payload: {e}")
            handler.send_json_response({"ok": False, "error": str(e)}, status=400)
        return True

    if clean_path == "/api/dials/log_result":
        dial_kind = (payload.get("dial_kind") or "cloud").strip()
        dial_id = (payload.get("dial_id") or "").strip()
        watch_mac = (payload.get("watch_mac") or "WEBBLE_ACTIVE").strip()
        transport = (payload.get("transport") or "webble_rcsp").strip()
        ok_flag = bool(payload.get("ok"))
        now_iso = datetime.datetime.now().isoformat()
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                INSERT INTO dial_upload_tasks (transport, dial_kind, dial_id, watch_mac, status, result_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (transport, dial_kind, dial_id, watch_mac, "FLASHED" if ok_flag else "FAILED", json.dumps(payload), now_iso, now_iso))
            conn.commit()
            conn.close()
        handler.send_json_response({"ok": True})
        return True

    if clean_path == "/api/dials/rom_dump_log":
        dump_dir = os.path.join(jde.DIALS_ROOT, "vee_rom_dump")
        os.makedirs(dump_dir, exist_ok=True)
        log_path = os.path.join(dump_dir, "rom_dump_log.txt")
        mode = "w" if payload.get("reset") else "a"
        txt = payload.get("text")
        if txt is None:
            txt = payload.get("line") or ""
        with open(log_path, mode, encoding="utf-8") as fp:
            if txt:
                fp.write(txt.rstrip("\n") + "\n")
        handler.send_json_response({"ok": True, "log_path": log_path})
        return True

    if clean_path == "/api/dials/save_rom_dump":
        import re as _re
        dump_dir = os.path.join(jde.DIALS_ROOT, "vee_rom_dump")
        os.makedirs(dump_dir, exist_ok=True)
        watch_name = (payload.get("watch_name") or "Vee").strip()
        watch_mac = (payload.get("watch_mac") or "").strip()
        flash_info = payload.get("flash_info") or {}
        directory = payload.get("directory") or []
        in_files = payload.get("files") or []

        def _parse_container_summary(raw_bytes):
            entries = []
            if len(raw_bytes) >= 16 and raw_bytes[12:16] == b"\x03\xff\x00\x00":
                for off in range(0x20, min(len(raw_bytes) - 32, 0x400), 32):
                    _, f_off, f_sz, flags, _ = struct.unpack_from("<IIIHH", raw_bytes, off)
                    raw_nm = raw_bytes[off + 16:off + 32]
                    if all(b == 0xFF for b in raw_nm) or flags == 0xFFFF:
                        break
                    nm = raw_nm.split(b"\x00", 1)[0].split(b"\xff", 1)[0].decode("ascii", errors="replace")
                    if nm and all(0x20 <= ord(c) < 0x7F for c in nm):
                        entries.append({"name": nm, "offset": f_off, "size": f_sz, "flags": hex(flags)})
            ru30_list = []
            for m in _re.finditer(b"RU30", raw_bytes):
                o = m.start()
                if o + 0x50 <= len(raw_bytes):
                    hdr = raw_bytes[o:o + 0x50]
                    w, h = struct.unpack_from("<HH", hdr, 0x44)
                    ru30_list.append({"offset": o, "width": w, "height": h, "hdr_hex": hdr.hex(" ")})
                if len(ru30_list) >= 3:
                    break
            return entries, ru30_list

        dials_report = []
        saved_count = 0
        for item in in_files:
            raw_name = (item.get("name") or "").strip()
            safe_name = "".join(c for c in raw_name if c.isalnum() or c in ("_", "-")) or "UNKNOWN"
            b64_data = item.get("b64") or ""
            raw = base64.b64decode(b64_data) if b64_data else b""
            if len(raw) == 0:
                continue
            ext = ".watch" if safe_name.upper().startswith("WATCH") else ".bin"
            out_path = os.path.join(dump_dir, f"{safe_name}{ext}")
            with open(out_path, "wb") as fp:
                fp.write(raw)
            saved_count += 1
            reported_size = int(item.get("size") or len(raw))
            reported_crc = int(item.get("crc16") or 0)
            calc_crc = jde.jl_crc16(raw)
            crc_ok = (reported_crc == 0 or calc_crc == reported_crc)
            entries, ru30_list = _parse_container_summary(raw)
            dials_report.append({
                "name": safe_name,
                "saved_path": out_path,
                "size": len(raw),
                "reported_size": reported_size,
                "crc16": f"0x{reported_crc:04X}",
                "calc_crc16": f"0x{calc_crc:04X}",
                "crc_match": (calc_crc == reported_crc),
                "is_complete": (len(raw) > 0 and len(raw) == reported_size and crc_ok),
                "ver": item.get("ver") or "",
                "bg": item.get("bg") or "",
                "entries": entries,
                "ru30": ru30_list,
            })

        cloud_ref = None
        try:
            ref_path = os.path.join(jde.CLOUD_DIR, "240X284JL129.watch")
            if os.path.exists(ref_path):
                c_raw = open(ref_path, "rb").read()
                c_entries, c_ru30 = _parse_container_summary(c_raw)
                cloud_ref = {"name": "240X284JL129.watch", "size": len(c_raw), "entries": c_entries, "ru30": c_ru30[:1]}
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] save_rom_dump cloud_ref: {e}")

        custom_ref = None
        try:
            pngs = [f for f in sorted(os.listdir(jde.CUSTOM_DIR)) if f.lower().endswith(".png")] if os.path.exists(jde.CUSTOM_DIR) else []
            if pngs:
                p_bytes = open(os.path.join(jde.CUSTOM_DIR, pngs[0]), "rb").read()
                sw, sh, srgba = jde.decode_png_rgba(p_bytes)
                bw = int(flash_info.get("screen_w") or jde.BIG_W)
                bh = int(flash_info.get("screen_h") or jde.BIG_H)
                rgba_big = jde.resize_rgba(sw, sh, srgba, bw, bh)
                res_big = jde.encode_br28_bmp_to_res(rgba_big, bw, bh)
                _, r_ru30 = _parse_container_summary(res_big)
                custom_ref = {"source_png": pngs[0], "screen": f"{bw}x{bh}", "ru30_bytes": len(res_big), "ru30": r_ru30[:1]}
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] save_rom_dump custom_ref: {e}")

        report_path = os.path.join(dump_dir, "comparison_report.json")
        merged_dials = dials_report
        merged_dir = directory
        if payload.get("merge") and os.path.exists(report_path):
            try:
                prev = json.load(open(report_path, "r", encoding="utf-8"))
                by_name = {d["name"]: d for d in prev.get("dials", []) if d.get("name")}
                for d in dials_report:
                    by_name[d["name"]] = d
                merged_dials = list(by_name.values())
                if not merged_dir:
                    merged_dir = prev.get("directory") or []
            except Exception as e:
                print(f"[MIL-SPEC HANDLED FAULT] save_rom_dump merge: {e}")

        report = {
            "ok": True,
            "watch_name": watch_name,
            "watch_mac": watch_mac,
            "flash_info": flash_info,
            "dump_dir": dump_dir,
            "saved_count": len(merged_dials),
            "directory": merged_dir,
            "dials": merged_dials,
            "cloud_ref": cloud_ref,
            "custom_ref": custom_ref,
            "saved_at": datetime.datetime.now().isoformat(),
        }
        with open(report_path, "w", encoding="utf-8") as fp:
            json.dump(report, fp, indent=2)
        handler.send_json_response(report)
        return True

    if clean_path == "/api/watches/analyze":
        # Either decode client WebBLE packets OR run live Bleak Analyze Watch probe
        if payload.get("a1_hex") or payload.get("a7_hex_list"):
            caps = parse_0xa7_capabilities(
                a1_hex=payload.get("a1_hex"),
                a7_hex_list=payload.get("a7_hex_list"),
                c7_hex=payload.get("c7_hex"),
                p50_hex_list=payload.get("p50_hex_list"),
                cal_hex=payload.get("cal_hex"),
                sport_crc_hex=payload.get("sport_crc_hex"),
                services=payload.get("services"),
            )
            caps["watch_mac"] = payload.get("watch_mac", "")
            caps["ble_name"] = payload.get("ble_name", "")
            res = {"ok": True, "analysis": caps}
        else:
            res = asyncio.run(analyze_watch_bleak_async(payload.get("watch_mac"), payload.get("ble_name")))

        if res.get("ok") and res.get("analysis"):
            a = res["analysis"]
            mnum = int(a.get("model_number") or 0)
            wmac = (a.get("watch_mac") or payload.get("watch_mac") or "").upper()
            wid = payload.get("watch_id") or (f"VEE_{mnum}" if mnum else (wmac.replace(":", "") or "WATCH_UNKNOWN"))
            uid = payload.get("user_uid") or "USR-9482-01"
            now_iso = datetime.datetime.now().isoformat()
            with db_lock:
                conn = sqlite3.connect(DB_PATH)
                conn.execute("""
                    INSERT INTO registered_watches
                    (watch_id, watch_mac, ble_name, model_number, firmware_version, soc_platform, dial_shape,
                     max_dial_bytes, assigned_user_uid, capabilities_json, compatibility_tier, last_analyzed_at, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ACTIVE')
                    ON CONFLICT(watch_id) DO UPDATE SET
                        watch_mac=CASE WHEN excluded.watch_mac!='' THEN excluded.watch_mac ELSE watch_mac END,
                        ble_name=CASE WHEN excluded.ble_name!='' THEN excluded.ble_name ELSE ble_name END,
                        model_number=excluded.model_number,
                        firmware_version=excluded.firmware_version,
                        soc_platform=excluded.soc_platform,
                        dial_shape=excluded.dial_shape,
                        max_dial_bytes=excluded.max_dial_bytes,
                        capabilities_json=excluded.capabilities_json,
                        compatibility_tier=excluded.compatibility_tier,
                        last_analyzed_at=excluded.last_analyzed_at
                """, (
                    wid, wmac or f"UNADDRESSED_{wid}", a.get("ble_name", ""), mnum, a.get("firmware_version", ""),
                    a.get("soc_platform", ""), int(a.get("dial_shape") or 0), int(a.get("max_dial_bytes") or 0),
                    uid, json.dumps(a), a.get("compatibility_tier", ""), now_iso,
                ))
                conn.commit()
                conn.close()
            res["watch_id"] = wid
        handler.send_json_response(res)
        return True

    if clean_path == "/api/watches/assign":
        wid = payload.get("watch_id", "")
        uid = payload.get("user_uid", "USR-9482-01")
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("UPDATE registered_watches SET assigned_user_uid=? WHERE watch_id=?", (uid, wid))
            updated = cur.rowcount
            conn.commit()
            conn.close()
        handler.send_json_response({"ok": updated > 0, "watch_id": wid, "user_uid": uid})
        return True

    if clean_path == "/api/family/profiles":
        uid = (payload.get("user_uid") or f"USR-FAM-{int(time.time())}").strip()
        callsign = (payload.get("user_callsign") or "Family Member").strip()
        pmode = payload.get("profile_mode", "CLINICAL_DIABETIC")
        hmode = payload.get("hardware_mode", "TRIAD")
        a1c = float(payload.get("baseline_a1c", 6.5 if pmode == "CLINICAL_DIABETIC" else 5.4))
        cal_b = int(payload.get("calorie_budget", 2000))
        carb_b = int(payload.get("carb_budget", 135 if pmode == "CLINICAL_DIABETIC" else 225))
        pro_t = int(payload.get("protein_target", 75))
        fl_t = float(payload.get("fluid_target_oz", 64.0))
        reg = payload.get("assigned_registry") or f"BFM-{uid[-4:]}"
        now_iso = datetime.datetime.now().isoformat()
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                INSERT INTO user_profiles
                (user_uid, user_callsign, assigned_registry, baseline_a1c, database_filename, created_at, status,
                 profile_mode, hardware_mode, calorie_budget, carb_budget, protein_target, fluid_target_oz)
                VALUES (?, ?, ?, ?, 'telemetry.db', ?, 'ACTIVE', ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_uid) DO UPDATE SET
                    user_callsign=excluded.user_callsign,
                    profile_mode=excluded.profile_mode,
                    hardware_mode=excluded.hardware_mode,
                    baseline_a1c=excluded.baseline_a1c,
                    calorie_budget=excluded.calorie_budget,
                    carb_budget=excluded.carb_budget,
                    protein_target=excluded.protein_target,
                    fluid_target_oz=excluded.fluid_target_oz
            """, (uid, callsign, reg, a1c, now_iso, pmode, hmode, cal_b, carb_b, pro_t, fl_t))
            conn.commit()
            conn.close()
        handler.send_json_response({"ok": True, "user_uid": uid, "user_callsign": callsign, "profile_mode": pmode, "hardware_mode": hmode})
        return True

    if clean_path == "/api/family/profiles/delete":
        uid = (payload.get("user_uid") or "").strip()
        if not uid:
            handler.send_json_response({"ok": False, "error": "Missing user_uid"}, 400)
            return True
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            cnt = conn.execute("SELECT COUNT(*) FROM user_profiles").fetchone()[0]
            if cnt <= 1:
                conn.close()
                handler.send_json_response({"ok": False, "error": "Cannot delete the last remaining family profile."}, 400)
                return True
            cur = conn.execute("DELETE FROM user_profiles WHERE user_uid = ?", (uid,))
            deleted = cur.rowcount
            for stmt in (
                "UPDATE watch_devices SET assigned_user_uid = NULL WHERE assigned_user_uid = ?",
                "UPDATE registered_cells SET user_uid = '' WHERE user_uid = ?",
            ):
                try:
                    conn.execute(stmt, (uid,))
                except Exception as ex:
                    print(f"[MIL-SPEC HANDLED FAULT] family delete cleanup: {ex}")
            conn.commit()
            conn.close()
        if deleted == 0:
            handler.send_json_response({"ok": False, "error": f"Profile {uid} not found"}, 404)
            return True
        handler.send_json_response({"ok": True, "deleted_user_uid": uid, "rows_affected": deleted})
        return True

    if clean_path == "/api/workouts/ingest":
        uid = payload.get("user_uid") or "USR-9482-01"
        dev_id = payload.get("device_id") or "VEE_5010"
        if payload.get("frames_hex"):
            sess = parse_sport_model_0xd4(payload.get("frames_hex"), crc_hint=payload.get("crc", 0))
            if not sess:
                handler.send_json_response({"ok": False, "error": "Invalid/short 0xD4 frame sequence"}, 400)
                return True
            raw_hex = " | ".join(str(x) for x in payload["frames_hex"][:4])
        elif payload.get("session"):
            sess = payload["session"]
            raw_hex = ""
        else:
            handler.send_json_response({"ok": False, "error": "Missing frames_hex or session"}, 400)
            return True
        sid = save_workout_session(WATCH_DB_PATH, db_lock, sess, user_uid=uid, device_id=dev_id, raw_hex=raw_hex)
        handler.send_json_response({"ok": True, "session_id": sid, "session": sess})
        return True

    return False
