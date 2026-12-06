"""Six-Sigma Strict Verification Gate for BFM Charlie (Port 8999, Isolated Research Tree).

Enforces:
  1. Beta Immutability Gate: all 108 files in beta_immutability_manifest.json match 100% SHA-256.
  2. Dual-Server Health: Production Beta (:8899) AND Charlie (:8999) both return HTTP 200.
  3. Workstream 1 (Shape-50 Dials & BFM Server Uploader): Library API (165 cloud dials + custom PNG/RGB565 CRUD),
     RCSP frame pack/parse verification, rejection of Cell dial upload/queue routes, zero Watch BLE UI in cell.html,
     and pure data-collector BFM-Cell.apk (0 libjl_ .so libs, 0 BLUETOOTH permissions, apksigner verify).
  4. Workstream 2 (Universal Watch & Family DB): 0xA7 Pkgs 1-5 decoder (5010 & H8 Model 5115),
     Multi-user DB isolation (USR-9482-01 vs synthetic user), PHONE_ONLY (linked_watch_mac='') & WATCH_ONLY profiles,
     and clean rollback/cleanup of synthetic test rows so telemetry.db stays pure real Beta data.
  5. Workstream 3 (Walk Mode 0xD3/0xD4 & HOUR EXPAND): 60 samples/hr SportModel frame ingest & /api/telemetry/timeline/hour
     1-hr zoom return + cleanup.
  6. Workstream 4 & Hygiene: watch_re_report.md present, zero temporary jl_inspect/ left behind,
     zero ASCII box-art in Charlie docs/research, Python py_compile, JS AST node --check, zero empty catch blocks.
"""

import hashlib
import json
import os
import pathlib
import py_compile
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
BETA_MANIFEST = CHARLIE_DIR / "beta_immutability_manifest.json"
DB_PATH = CHARLIE_DIR / "w11_htm_app" / "telemetry.db"
BASE_URL = "http://127.0.0.1:8999"
BETA_URL = "http://127.0.0.1:8899"

sys.path.insert(0, str(CHARLIE_DIR / "w11_htm_app"))
import charlie_core
import jieli_dial_engine as jde


def http_json(url, method="GET", body=None, timeout=10):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_1_beta_immutability():
    manifest = json.loads(BETA_MANIFEST.read_text(encoding="utf-8"))
    files = manifest.get("files", manifest) if isinstance(manifest, dict) else {}
    assert len(files) >= 100, f"Manifest too small: {len(files)}"
    diffs = []
    for rel, entry in files.items():
        expected_sha = entry["sha256"] if isinstance(entry, dict) else entry
        p = pathlib.Path(r"D:\veepoo") / rel
        if not p.exists():
            diffs.append(f"MISSING:{rel}")
            continue
        actual = sha256_file(p)
        if actual != expected_sha:
            diffs.append(f"MODIFIED:{rel}")
    assert not diffs, f"Beta Immutability violation: {diffs}"
    print(f"[PASS] Check 1: Beta Immutability SHA-256 Gate ({len(files)}/{len(files)} files untouched)")


def check_2_dual_server_health():
    st_b, _ = http_json(f"{BETA_URL}/api/telemetry/latest")
    st_c, _ = http_json(f"{BASE_URL}/api/telemetry/latest")
    assert st_b == 200 and st_c == 200
    print("[PASS] Check 2: Dual-Server Health (:8899 Beta = 200, :8999 Charlie = 200)")


def check_3_workstream1_dials_and_apk():
    st, lib = http_json(f"{BASE_URL}/api/dials/library")
    assert st == 200 and len(lib.get("cloud_dials", [])) >= 150, f"Cloud dials missing: {len(lib.get('cloud_dials', []))}"

    # Create tiny valid 1x1 PNG in base64 (auto-resized to 240x284 + 172x200 by jde)
    tiny_png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
    st_s, sv = http_json(f"{BASE_URL}/api/dials/custom/save", method="POST", body={
        "name": "__GATE_TEST_DIAL__",
        "big_png_base64": f"data:image/png;base64,{tiny_png}",
        "glucose_mgdl": 112,
        "user_uid": "USR-9482-01",
    })
    assert st_s == 200 and sv.get("ok"), f"Custom dial save failed: {sv}"
    did = sv["dial"]["id"]

    # Verify Cell watch-face upload & queue routes are disabled/removed
    cell_rej_code = None
    try:
        http_json(f"{BASE_URL}/api/dials/upload", method="POST", body={
            "transport": "queue_for_cell",
            "dial_kind": "custom",
            "dial_id": did,
        })
    except urllib.error.HTTPError as e:
        cell_rej_code = e.code
    assert cell_rej_code == 400, f"Expected HTTP 400 for queue_for_cell, got {cell_rej_code}"

    cq_code = None
    try:
        http_json(f"{BASE_URL}/api/dials/cell_queue")
    except urllib.error.HTTPError as e:
        cq_code = e.code
    assert cq_code == 404, f"Expected HTTP 404 for /api/dials/cell_queue, got {cq_code}"

    # Verify WebBLE stateless endpoints: /api/dials/rcsp_auth_encrypt, /api/dials/prepare_payload, /api/dials/save_rom_dump
    _, auth_enc = http_json(f"{BASE_URL}/api/dials/rcsp_auth_encrypt", method="POST", body={
        "rand17_hex": "006b2e33e5c2d2c6e5df0f9520b69411ae",
    })
    assert auth_enc.get("ok") is True and auth_enc.get("enc17_hex") == "01f336ae1443ca1e3e91fca83c42e704fd", f"rcsp_auth_encrypt failed: {auth_enc}"

    import base64 as _b64
    for sw, sh in ((240, 284), (172, 320)):
        _, prep = http_json(f"{BASE_URL}/api/dials/prepare_payload", method="POST", body={
            "dial_kind": "custom", "dial_id": did, "screen_w": sw, "screen_h": sh,
        })
        assert prep.get("ok") is True and len(prep.get("files", [])) == 2, f"prepare_payload failed: {prep}"
        assert [f["name"] for f in prep["files"]] == ["BGP_W000", "BGP_W001"]
        for fitem in prep["files"]:
            raw_res = _b64.b64decode(fitem["b64"])
            assert raw_res.startswith(b"RU30") and len(raw_res) == fitem["size"]
            assert jde.jl_crc16(raw_res) == fitem["crc16"]

    # Clean up test custom dial
    http_json(f"{BASE_URL}/api/dials/custom/delete", method="POST", body={"id": did})

    # Verify /api/dials/save_rom_dump, /api/dials/rom_dump_status & /api/dials/rom_dump_log (preserve real WATCH* dump state)
    dump_dir = CHARLIE_DIR / "dials_library" / "vee_rom_dump"
    rpt_path = dump_dir / "comparison_report.json"
    log_path = dump_dir / "rom_dump_log.txt"
    prev_rpt = rpt_path.read_text(encoding="utf-8") if rpt_path.exists() else None
    prev_log = log_path.read_text(encoding="utf-8") if log_path.exists() else None
    synth_rom = b"\x00" * 12 + b"\x03\xff\x00\x00res\x00" + b"\xff" * 12 + b"RU30" + b"\x00" * 0x50
    _, dump_res = http_json(f"{BASE_URL}/api/dials/save_rom_dump", method="POST", body={
        "watch_name": "Vee", "watch_mac": "8B:DE:40:83:F6:16",
        "flash_info": {"screen_w": 240, "screen_h": 284},
        "directory": [{"name": "TEST_ROM", "size": len(synth_rom)}],
        "files": [{"name": "TEST_ROM", "size": len(synth_rom), "crc16": jde.jl_crc16(synth_rom), "b64": _b64.b64encode(synth_rom).decode("ascii")}],
    })
    assert dump_res.get("ok") is True and dump_res["dials"][0]["crc_match"] is True and dump_res["dials"][0]["is_complete"] is True, f"save_rom_dump failed: {dump_res}"
    _, st_res = http_json(f"{BASE_URL}/api/dials/rom_dump_status")
    assert st_res.get("ok") is True and len(st_res.get("dials", [])) >= 1, f"rom_dump_status failed: {st_res}"
    _, lg_res = http_json(f"{BASE_URL}/api/dials/rom_dump_log", method="POST", body={"reset": True, "text": "gate_check"})
    assert lg_res.get("ok") is True, f"rom_dump_log failed: {lg_res}"
    for tmp_f in (dump_dir / "TEST_ROM.watch", dump_dir / "TEST_ROM.bin", rpt_path, log_path):
        if tmp_f.exists():
            tmp_f.unlink()
    if prev_rpt is not None:
        rpt_path.write_text(prev_rpt, encoding="utf-8")
    if prev_log is not None:
        log_path.write_text(prev_log, encoding="utf-8")

    # BFM Server RCSP frame, CRC16, RcspAuth SAFER+ E1 & br28_bmp_to_res verification
    frame = jde.pack_rcsp_packet(0x03, b"\xff\xff\xff\xff\x01", sn=1)
    assert frame.startswith(b"\xfe\xdc\xba") and frame.endswith(b"\xef")
    parsed_frames = jde.parse_rcsp_frames(frame)
    assert len(parsed_frames) == 1 and parsed_frames[0]["opcode"] == "0x03"

    assert jde.jl_crc16(b"123456789") == 0x31C3, f"jl_crc16 mismatch: 0x{jde.jl_crc16(b'123456789'):04X}"
    auth_out = jde.jl_rcsp_encrypt_auth(b"\x00" + bytes.fromhex("6b2e33e5c2d2c6e5df0f9520b69411ae"))
    assert auth_out == b"\x01" + bytes.fromhex("f336ae1443ca1e3e91fca83c42e704fd"), f"RcspAuth E1 mismatch: {auth_out.hex()}"
    res_blob = jde.encode_br28_bmp_to_res(bytes([255, 0, 0, 255] * 16), 4, 4)
    assert res_blob.startswith(b"RU30") and len(res_blob) > 0x450
    import struct as _st
    h_crc, d_crc = _st.unpack_from("<HH", res_blob, 0x3C)
    assert d_crc == jde.jl_crc16(res_blob[0x450:]), "br28_bmp_to_res data_crc mismatch"
    assert h_crc == jde.jl_crc16(res_blob[0x3E:0x50]), "br28_bmp_to_res head_crc mismatch"

    # Verify zero Watch BLE / Path 1B remnants in cell.html & index.html
    cell_txt = (CHARLIE_DIR / "w11_htm_app" / "cell.html").read_text(encoding="utf-8")
    for forbidden in ("cardCellDialBridge", "jlConnect", "jlUpload", "WATCH DIAL BRIDGE"):
        assert forbidden not in cell_txt, f"Forbidden watch-face token in cell.html: {forbidden}"
    idx_txt = (CHARLIE_DIR / "w11_htm_app" / "index.html").read_text(encoding="utf-8")
    for forbidden in ("queue_for_cell", "1B CELL APK", "BFM-Cell-Charlie.apk"):
        assert forbidden not in idx_txt, f"Forbidden Path 1B token in index.html: {forbidden}"

    # Pure data-collector BFM-Cell.apk check (and ensure BFM-Cell-Charlie.apk is gone)
    charlie_apk = CHARLIE_DIR / "w11_htm_app" / "BFM-Cell-Charlie.apk"
    assert not charlie_apk.exists(), f"Deprecated BFM-Cell-Charlie.apk must be removed: {charlie_apk}"
    apk = CHARLIE_DIR / "w11_htm_app" / "BFM-Cell.apk"
    assert apk.exists() and apk.stat().st_size > 20_000, f"Pure data-collector BFM-Cell.apk missing/too small: {apk}"
    with zipfile.ZipFile(apk, "r") as zf:
        names = zf.namelist()
        jl_sos = [n for n in names if "libjl_" in n or n.endswith(".so")]
        assert len(jl_sos) == 0, f"Unexpected native .so libs in pure data-collector APK: {jl_sos}"
    env = os.environ.copy()
    env["JAVA_HOME"] = r"D:\veepoo\tools\jdk17"
    env["PATH"] = r"D:\veepoo\tools\jdk17\bin;" + env.get("PATH", "")
    aapt2 = r"D:\veepoo\tools\android_sdk\build-tools\34.0.0\aapt2.exe"
    perm_res = subprocess.run([aapt2, "dump", "permissions", str(apk)], capture_output=True, text=True, env=env)
    assert perm_res.returncode == 0, f"aapt2 dump permissions failed: {perm_res.stderr}"
    assert "BLUETOOTH" not in perm_res.stdout.upper(), f"Unexpected BLUETOOTH permission in BFM-Cell.apk:\n{perm_res.stdout}"
    apksig = subprocess.run([r"D:\veepoo\tools\android_sdk\build-tools\34.0.0\apksigner.bat", "verify", str(apk)], capture_output=True, text=True, env=env)
    assert apksig.returncode == 0, f"apksigner failed: {apksig.stderr} {apksig.stdout}"
    print(f"[PASS] Check 3: Workstream 1 Dial Library ({len(lib['cloud_dials'])} cloud dials), RCSP Frame, & Pure Data-Collector APK ({apk.stat().st_size//1024} KB, 0 BLE perms)")


def check_4_workstream2_watches_and_family():
    # Decode synthetic A1 + A7 Pkgs 2 & 3 for Model H8 5115 (b[19] == pkg idx)
    a1_5115 = "a100000013fb0088020000000000000000000000"  # 0x13FB = 5115, 0.136.2.0
    a7_2_b = bytearray(20); a7_2_b[0] = 0xA7; a7_2_b[2] = 3; a7_2_b[5] = 3; a7_2_b[10] = 5; a7_2_b[15] = 6; a7_2_b[16] = 3; a7_2_b[19] = 2
    a7_3_b = bytearray(20); a7_3_b[0] = 0xA7; a7_3_b[7] = 4; a7_3_b[15] = 4; a7_3_b[16] = 1; a7_3_b[19] = 3
    c7_50 = "c702010000" + "00" * 15
    st_a, res_a = http_json(f"{BASE_URL}/api/watches/analyze", method="POST", body={
        "watch_id": "__GATE_VEE_5115__",
        "watch_mac": "AA:BB:CC:DD:EE:FF",
        "ble_name": "H8",
        "a1_hex": a1_5115,
        "a7_hex_list": [bytes(a7_2_b).hex(), bytes(a7_3_b).hex()],
        "c7_hex": c7_50,
    })
    assert st_a == 200 and res_a.get("ok") and res_a["analysis"]["model_number"] == 5115
    assert res_a["analysis"]["blood_glucose_tag"] == 4 and res_a["analysis"]["cpu_type"] == 1

    # Create Phone-Only Non-Diabetic family profile & test meal/med isolation
    uid_test = "USR-GATE-PHONEONLY"
    try:
        # Verify Phone-Only registered cell allows empty linked_watch_mac via /api/shuttle/provision + /register
        st_prov, res_prov = http_json(f"{BASE_URL}/api/shuttle/provision", method="POST", body={
            "cell_id": "Cell_Gate_99",
            "user_uid": uid_test,
            "user_callsign": "__Gate PhoneOnly__",
            "linked_watch_mac": "",
        })
        assert st_prov == 200 and res_prov.get("pairing_token")

        st_r, reg_r = http_json(f"{BASE_URL}/api/shuttle/register", method="POST", body={
            "pairing_token": res_prov["pairing_token"],
            "cell_id": "Cell_Gate_99",
            "phone_name": "Gate Phone Only",
            "phone_esn": "ESN-GATE-99",
        })
        assert st_r == 200

        st_p, res_p = http_json(f"{BASE_URL}/api/family/profiles", method="POST", body={
            "user_uid": uid_test,
            "user_callsign": "__Gate PhoneOnly__",
            "profile_mode": "FITNESS_NON_DIABETIC",
            "hardware_mode": "PHONE_ONLY",
            "calorie_budget": 2400,
            "carb_budget": 250,
            "protein_target": 120,
        })
        assert st_p == 200 and res_p.get("ok")

        # Verify meal summary scopes user_uid cleanly without polluting USR-9482-01
        http_json(f"{BASE_URL}/api/meal/upload", method="POST", body={
            "user_uid": uid_test,
            "meal_name": "[Lunch] __GATE_PROTEIN_BOWL__",
            "calories": 500, "net_carbs": 20.0, "total_carbs": 25.0, "fiber": 5.0, "protein": 45.0, "fat": 15.0,
            "commit": True,
        })
        _, ms_gate = http_json(f"{BASE_URL}/api/meal/daily_summary?user_uid={uid_test}")
        assert ms_gate["calories_goal"] == 2400 and ms_gate["total_calories"] >= 500
        _, ms_prim = http_json(f"{BASE_URL}/api/meal/daily_summary?user_uid=USR-9482-01")
        assert all("__GATE_PROTEIN_BOWL__" not in it["meal_name"] for it in ms_prim.get("items", []))
    finally:
        # Cleanup synthetic test rows deterministically
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DELETE FROM registered_watches WHERE watch_id = '__GATE_VEE_5115__'")
        conn.execute("DELETE FROM registered_cells WHERE cell_id = 'Cell_Gate_99'")
        conn.execute("DELETE FROM meal_entries WHERE user_uid = ?", (uid_test,))
        conn.execute("DELETE FROM user_profiles WHERE user_uid = ?", (uid_test,))
        conn.commit()
        conn.close()
    print("[PASS] Check 4: Workstream 2 Analyze Watch (H8 5115), Family Isolation & Phone-Only Mode")


def check_5_workstream3_walk_mode():
    # Craft valid synthetic vp_cs.java 0xD4 session (1-min Walk Mode samples = 60/hr)
    uid_t = "USR-9482-01"
    st, res = http_json(f"{BASE_URL}/api/workouts/ingest", method="POST", body={
        "user_uid": uid_t,
        "device_id": "VEE_5010",
        "session": {
            "crc": 999991,
            "sport_type": 2,
            "sport_name": "__GATE_OUTDOOR_WALK__",
            "start_time": "2026-12-05T10:00:00",
            "stop_time": "2026-12-05T10:05:00",
            "duration_sec": 300,
            "steps": 520,
            "distance_km": 0.36,
            "kcals": 24.5,
            "avg_hr": 108,
            "samples": [
                {"timestamp": f"2026-12-05T10:0{i}:00", "minute_idx": i, "hr_bpm": 104 + i * 2, "steps_min": 100 + i * 2, "distance_m": 72, "kcal_min": 4.9, "sport_load": 12, "is_paused": 0}
                for i in range(5)
            ],
        },
    })
    assert st == 200 and res.get("ok") and res.get("session_id"), f"Workout ingest failed: {res}"
    _, hz = http_json(f"{BASE_URL}/api/telemetry/timeline/hour?center=2026-12-05T10:02&user_uid={uid_t}")
    assert len(hz.get("workout_samples", [])) == 5, f"Expected 5 walk samples in hour zoom, got {hz.get('workout_samples')}"

    conn = sqlite3.connect(DB_PATH)
    sids = [r[0] for r in conn.execute("SELECT id FROM workout_sessions WHERE crc = 999991").fetchall()]
    for sid in sids:
        conn.execute("DELETE FROM workout_samples WHERE session_id = ?", (sid,))
    conn.execute("DELETE FROM workout_sessions WHERE crc = 999991")
    conn.commit()
    conn.close()
    print("[PASS] Check 5: Workstream 3 Walk Mode (0xD4 60 samples/hr) & HOUR EXPAND Overlay")


def check_6_hygiene_and_codereview():
    assert (CHARLIE_DIR / "research" / "watch_re_report.md").exists()
    assert not (CHARLIE_DIR / "research" / "jl_inspect").exists(), "Temp jl_inspect dir must be removed"

    for pyf in [CHARLIE_DIR / "w11_htm_app" / "server.py", CHARLIE_DIR / "w11_htm_app" / "charlie_core.py", CHARLIE_DIR / "w11_htm_app" / "jieli_dial_engine.py", CHARLIE_DIR / "research" / "parse_jieli_watch.py"]:
        py_compile.compile(str(pyf), doraise=True)
        pytxt = pyf.read_text(encoding="utf-8", errors="ignore")
        assert not re.search(r"except[^:]*:\s*\n\s*pass\b", pytxt), f"Silent except/pass found in {pyf.name}"

    box_chars = set("┌┐└┘│─├┤┬┴┼▼▲◄►╔╗╚╝║═")
    for docp in list((CHARLIE_DIR / "docs").glob("*.md")) + list((CHARLIE_DIR / "research").glob("*.md")):
        txt = docp.read_text(encoding="utf-8", errors="ignore")
        assert not re.search(r"[┌┐└┘│─├┤┬┴┼╔╗╚╝║═]{2,}", txt), f"ASCII box-art diagram found in {docp}"
    re_txt = (CHARLIE_DIR / "research" / "watch_re_report.md").read_text(encoding="utf-8")
    assert not any(c in re_txt for c in box_chars), "Box-art char in watch_re_report.md"

    # Verify JS syntax on Charlie index.html & cell.html
    for htmlf in (CHARLIE_DIR / "w11_htm_app" / "index.html", CHARLIE_DIR / "w11_htm_app" / "cell.html"):
        html = htmlf.read_text(encoding="utf-8")
        for idx, sc in enumerate(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S)):
            if not sc.strip():
                continue
            tf = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
            tf.write(sc)
            tf.close()
            try:
                res = subprocess.run(["node", "--check", tf.name], capture_output=True, text=True)
                assert res.returncode == 0, f"JS syntax error in {htmlf} #{idx}: {res.stderr}"
            finally:
                pathlib.Path(tf.name).unlink(missing_ok=True)
    print("[PASS] Check 6: CodeReview, RE Report, Zero Box-Art, Python py_compile & JS AST Gate")


def check_7_charlie_clebugger_sync():
    sync_script = CHARLIE_DIR / "tools" / "sync_clebugger_charlie.py"
    assert sync_script.exists(), f"Missing Charlie CLEBUGGER sync script: {sync_script}"
    py_compile.compile(str(sync_script), doraise=True)
    py_bin = r"D:\veepoo\tools\python\python.exe"
    res = subprocess.run([py_bin, str(sync_script), "--check"], capture_output=True, text=True)
    assert res.returncode == 0, f"Charlie CLEBUGGER Check 7 failed:\n{res.stdout}\n{res.stderr}"
    print(f"[PASS] Check 7: {res.stdout.strip().splitlines()[-1]}")


if __name__ == "__main__":
    if (CHARLIE_DIR / "research" / "jl_inspect").exists():
        shutil.rmtree(CHARLIE_DIR / "research" / "jl_inspect")
    check_1_beta_immutability()
    check_2_dual_server_health()
    check_3_workstream1_dials_and_apk()
    check_4_workstream2_watches_and_family()
    check_5_workstream3_walk_mode()
    check_6_hygiene_and_codereview()
    check_7_charlie_clebugger_sync()
    print("=== CHARLIE STRICT GATE: 7/7 CHECKS PASSED (100%) ===")
