"""Standalone read-only JieLi RCSP /KONE dumper and Blood Glucose .sty analyzer.

Strictly READ-ONLY against watch flash and isolated inside D:\\veepoo\\Charlie\\research\\standalone_glucose\\.
Zero writes/erases/dial uploads; zero disturbance to Beta (:8899) or Charlie (:8999).

Usage:
  D:\\veepoo\\tools\\python\\python.exe dump_kone_readonly.py [MAC]
  D:\\veepoo\\tools\\python\\python.exe dump_kone_readonly.py --analyze-only
"""

import asyncio
import json
import os
import pathlib
import re
import struct
import sys
import time
import urllib.request

DEFAULT_MAC = "8B:DE:40:83:F6:16"
CHARLIE_W11 = pathlib.Path(r"D:\veepoo\Charlie\w11_htm_app")
BASE_DIR = pathlib.Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "ota_5010" / "watch_kone_live"
KONE_PATH = OUT_DIR / "KONE.bin"
AUDIT_PATH = BASE_DIR / "kone_live_00161600_audit.json"
CORPUS_PATH = BASE_DIR / "sty_datasource_corpus.json"

sys.path.insert(0, str(CHARLIE_W11))
import jieli_dial_engine as jde  # noqa: E402


# ---------------------------------------------------------------------------
# Offline KONE.bin PackResFormat + .sty / .str / Blood Glucose Analyzer
# ---------------------------------------------------------------------------
def unpack_packres(blob: bytes):
    """Unpack JieLi PackResFormat entries (e.g. KONE.bin, WATCH*.watch, SIDEBAR.bin)."""
    entries = []
    if len(blob) < 0x40:
        return entries
    pos = 0x20
    while pos + 32 <= len(blob):
        crc16_val, _, off, sz, flags = struct.unpack_from("<HHIII", blob, pos)
        raw_name = blob[pos + 16:pos + 32]
        if b"\x00" not in raw_name and not all(32 <= b < 127 for b in raw_name):
            break
        name = raw_name.split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        if not name or not re.match(r"^[A-Za-z0-9_.\-/]{1,15}$", name):
            break
        if off + sz > len(blob):
            break
        entries.append({
            "name": name,
            "offset": off,
            "size": sz,
            "flags": hex(flags),
            "crc16": hex(crc16_val),
            "data": blob[off:off + sz],
        })
        pos += 32
        if pos + 4 <= len(blob) and blob[pos:pos + 4] == b"TIDX":
            break
    return entries


def extract_ascii_tokens(blob: bytes):
    """Extract ordered unique printable identifiers >= 2 chars from a .sty or PackRes blob."""
    seen = {}
    for m in re.finditer(rb"([A-Za-z_][A-Za-z0-9_.\-]{1,31})", blob):
        tok = m.group(1).decode("ascii", errors="ignore")
        if tok not in seen:
            seen[tok] = m.start()
    return [{"token": k, "first_offset": v} for k, v in seen.items()]


def analyze_kone_blob(data: bytes, flash_meta: dict | None = None) -> dict:
    """Analyze live KONE.bin structure, every .sty page, and Blood Glucose bindings."""
    known_watch_tokens = set()
    if CORPUS_PATH.exists():
        try:
            corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
            known_watch_tokens = set(corpus.get("all_sty_tokens_union", []))
        except Exception as exc:
            print(f"[MIL-SPEC HANDLED FAULT] Could not load sty_datasource_corpus.json: {exc}")

    calc_crc = jde.jl_crc16(data)
    entries = unpack_packres(data)

    # Also check whether KONE has nested sub-packs or nested PackRes tables if top-level is small
    sty_files = []
    str_files = []
    other_entries = []
    kone_all_tokens = set()
    glucose_candidates = []

    for ent in entries:
        nm_low = ent["name"].lower()
        info = {
            "name": ent["name"],
            "offset": ent["offset"],
            "size": ent["size"],
            "flags": ent["flags"],
        }
        if nm_low.endswith(".sty"):
            toks = extract_ascii_tokens(ent["data"])
            tok_names = [t["token"] for t in toks]
            kone_all_tokens.update(tok_names)
            info["token_count"] = len(tok_names)
            info["tokens"] = tok_names
            sty_files.append(info)
            # Check for explicit glucose / bg / sugar tokens
            hits = [
                t for t in tok_names
                if any(k in t.lower() for k in ("glu", "bg", "sugar", "mg", "mmol", "blood", "ket", "uric"))
            ]
            if hits:
                glucose_candidates.append({"entry": ent["name"], "matched_tokens": hits})
        elif nm_low.endswith(".str") or nm_low.endswith(".tab"):
            strs = [m.group(0).decode("utf-8", errors="ignore") for m in re.finditer(rb"[ -~]{2,64}", ent["data"])]
            info["strings_sample"] = strs[:100]
            info["glucose_strings"] = [
                s for s in strs
                if any(k in s.lower() for k in ("gluc", "sugar", "mg/dl", "mmol", "blood"))
            ]
            str_files.append(info)
        else:
            other_entries.append(info)

    # Whole-blob fallback scan for any null-terminated lowercase identifiers resembling data_source keys
    raw_null_tokens = sorted(set(
        m.group(1).decode("ascii", errors="ignore")
        for m in re.finditer(rb"\x00([a-z][a-z0-9_]{1,20})\x00", data)
    ))
    glucose_null_tokens = [
        t for t in raw_null_tokens
        if any(k in t for k in ("glu", "bg", "sugar", "mg", "mmol", "blood", "uric", "lipid", "ket", "fat"))
    ]

    # Collect UTF-8/ASCII user-facing glucose labels anywhere in KONE
    ui_glucose_labels = sorted(set(
        m.group(0).decode("ascii", errors="ignore")
        for m in re.finditer(rb"[ -~]{0,16}(?:mg/dL|mmol/L|Blood\s*Gluc|Glucose|blood_glu|btn_bg)[ -~]{0,16}", data, re.I)
    ))[:80]

    new_vs_watch_corpus = sorted(kone_all_tokens - known_watch_tokens)
    new_null_vs_watch = sorted(set(raw_null_tokens) - known_watch_tokens)

    audit = {
        "bytes": len(data),
        "jl_crc16_hex": f"0x{calc_crc:04X}",
        "head_hex": data[:64].hex(),
        "flash_meta": flash_meta or {},
        "packres_entry_count": len(entries),
        "sty_files_count": len(sty_files),
        "str_tab_files_count": len(str_files),
        "other_entries": other_entries[:60],
        "sty_files": sty_files,
        "str_files": str_files,
        "kone_sty_tokens_union": sorted(kone_all_tokens),
        "new_sty_tokens_not_in_11_watch_dials": new_vs_watch_corpus,
        "raw_null_terminated_lowercase_tokens_count": len(raw_null_tokens),
        "raw_null_terminated_lowercase_tokens_sample": raw_null_tokens[:250],
        "new_null_tokens_not_in_11_watch_dials": new_null_vs_watch[:250],
        "glucose_matched_sty_entries": glucose_candidates,
        "glucose_matched_null_tokens": glucose_null_tokens,
        "ui_glucose_labels_sample": ui_glucose_labels,
    }
    AUDIT_PATH.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"[OK] Saved KONE audit -> {AUDIT_PATH}")
    print(f"     Size={len(data)} B CRC16=0x{calc_crc:04X} PackResEntries={len(entries)} STY={len(sty_files)}")
    print(f"     Null-term lowercase tokens={len(raw_null_tokens)} | Glucose-matched={glucose_null_tokens}")
    print(f"     Glucose UI labels={ui_glucose_labels[:12]}")
    return audit


# ---------------------------------------------------------------------------
# Read-Only Bleak RCSP 0x24 Capture Client
# ---------------------------------------------------------------------------
class ReadOnlyRcspDumper:
    """Strictly read-only JieLi RCSP client (SAFER+ Auth + 0xD6 + 0x0C + 0x1A info + 0x24 Read)."""

    def __init__(self, target_mac: str):
        self.target_mac = target_mac.upper().strip()
        self.sn = 0
        self.authed = False
        self.stream_buf = bytearray()
        self.auth_q = asyncio.Queue()
        self.frame_q = asyncio.Queue()
        self.data_q = asyncio.Queue()

    def _next_sn(self) -> int:
        self.sn = (self.sn + 1) & 0xFF
        if self.sn == 0:
            self.sn = 1
        return self.sn

    def _on_ae02(self, _sender, data: bytearray):
        chunk = bytes(data)
        if not self.authed:
            self.auth_q.put_nowait(chunk)
            return
        self.stream_buf.extend(chunk)
        while len(self.stream_buf) >= 8:
            idx = self.stream_buf.find(b"\xFE\xDC\xBA")
            if idx == -1:
                if len(self.stream_buf) > 2:
                    del self.stream_buf[:-2]
                break
            if idx > 0:
                del self.stream_buf[:idx]
            if len(self.stream_buf) < 8:
                break
            flags = self.stream_buf[3]
            op = self.stream_buf[4]
            plen = struct.unpack_from(">H", self.stream_buf, 5)[0]
            total_len = 8 + plen
            if len(self.stream_buf) < total_len:
                break
            if self.stream_buf[total_len - 1] == 0xEF:
                pl = bytes(self.stream_buf[7:total_len - 1])
                del self.stream_buf[:total_len]
                if (flags & 0x80) != 0 and op == 0x01:
                    self.data_q.put_nowait(pl)
                else:
                    self.frame_q.put_nowait((flags, op, pl))
            else:
                del self.stream_buf[:3]

    async def _write_ae01(self, client, payload: bytes):
        for off in range(0, len(payload), 180):
            await client.write_gatt_char(jde.JL_TX_UUID, payload[off:off + 180], response=False)
            if off + 180 < len(payload):
                await asyncio.sleep(0.005)

    async def _rcsp_cmd(self, client, opcode: int, payload: bytes = b"", timeout: float = 5.0):
        sn = self._next_sn()
        pkt = jde.pack_rcsp_packet(opcode, payload, sn=sn, is_cmd=True, has_resp=True)
        await self._write_ae01(client, pkt)
        deadline = time.time() + timeout
        while time.time() < deadline:
            rem = max(0.05, deadline - time.time())
            try:
                flags, op, pl = await asyncio.wait_for(self.frame_q.get(), timeout=rem)
            except asyncio.TimeoutError:
                break
            if (flags & 0x80) == 0 and op == (opcode & 0xFF) and len(pl) >= 2 and pl[1] == sn:
                return pl[0], pl[2:]
            if (flags & 0x80) != 0 and op == 0x24:
                req_sn = pl[0] if len(pl) > 0 else 0
                sub_op = pl[1] if len(pl) > 1 else 0x80
                await self._write_ae01(client, jde.pack_rcsp_response(0x24, 0, req_sn, bytes([sub_op])))
        raise TimeoutError(f"RCSP 0x{opcode:02X} sn={sn} timed out")

    async def authenticate(self, client) -> bool:
        self.authed = False
        self.stream_buf.clear()
        while not self.auth_q.empty():
            self.auth_q.get_nowait()
        while not self.frame_q.empty():
            self.frame_q.get_nowait()
        while not self.data_q.empty():
            self.data_q.get_nowait()

        await self._write_ae01(client, bytes.fromhex("FEDCBAC00600020001EF"))
        await asyncio.sleep(0.45)
        my_rand = b"\x00" + os.urandom(16)
        expected = jde.jl_rcsp_encrypt_auth(my_rand)
        await self._write_ae01(client, my_rand)

        deadline = time.time() + 8.0
        while time.time() < deadline:
            try:
                pkt = await asyncio.wait_for(self.auth_q.get(), timeout=max(0.1, deadline - time.time()))
            except asyncio.TimeoutError:
                break
            if len(pkt) == 17 and pkt[0] == 0x01:
                if pkt != expected:
                    raise RuntimeError("RcspAuth challenge mismatch")
                await self._write_ae01(client, b"\x02pass")
            elif len(pkt) == 17 and pkt[0] == 0x00:
                await self._write_ae01(client, jde.jl_rcsp_encrypt_auth(pkt))
            elif pkt == b"\x02pass":
                self.authed = True
                print("[RCSP] SAFER+ Auth PASSED")
                return True
        return False

    async def browse_directory(self, client) -> list[dict]:
        entries = []
        seen = set()
        start_idx = 1
        while len(entries) < 120:
            while not self.data_q.empty():
                self.data_q.get_nowait()
            # Exact index.html layout: [0, 20, start_hi, start_lo, 0,0,0,3, 0,4, 0,0,0,0]
            p0c = bytes([0, 20, (start_idx >> 8) & 0xFF, start_idx & 0xFF, 0, 0, 0, 3, 0, 4, 0, 0, 0, 0])
            await self._rcsp_cmd(client, 0x0C, p0c, timeout=5.0)
            await asyncio.sleep(0.5)
            batch = 0
            while not self.data_q.empty():
                dp = self.data_q.get_nowait()
                if len(dp) < 2 or dp[1] != 0x0C:
                    continue
                pos = 2
                while pos + 8 <= len(dp):
                    ftype = dp[pos]
                    cluster, file_num, nlen = struct.unpack_from(">IHB", dp, pos + 1)
                    pos += 8
                    if pos + nlen > len(dp):
                        break
                    raw_nm = dp[pos:pos + nlen]
                    pos += nlen
                    if raw_nm.startswith(b"\\U"):
                        nm = raw_nm[2:].decode("utf-16le", errors="ignore").rstrip("\x00")
                    else:
                        nm = raw_nm.decode("ascii", errors="ignore").rstrip("\x00")
                    batch += 1
                    if nm and nm not in seen:
                        seen.add(nm)
                        entries.append({"type": ftype, "cluster": cluster, "index": file_num, "name": nm})
            if batch == 0:
                break
            start_idx += batch
        return entries

    async def read_kone(self, client, kone_entry: dict, expected_size: int, expected_crc: int) -> bytes:
        out_buf = bytearray(expected_size) if expected_size > 0 else bytearray()
        rx_end = 0
        stop_acked = False
        start_ts = time.time()
        last_pct = -1
        cluster = kone_entry.get("cluster", 2)
        name_bytes = b"KONE"

        for attempt in range(4):
            while not self.data_q.empty():
                self.data_q.get_nowait()
            while not self.frame_q.empty():
                self.frame_q.get_nowait()

            if attempt == 0 or attempt % 2 == 1:
                r_cmd = struct.pack(">BIIB", 2, 3, rx_end, len(name_bytes)) + name_bytes
                st, pl = await self._rcsp_cmd(client, 0x24, r_cmd, timeout=6.0)
            else:
                st, pl = 1, b""

            if st != 0:
                print(f"[RCSP] 0x24 op=2 failed (st={st}); trying 0x24 op=1 cluster={cluster}...")
                c_cmd = struct.pack(">BIII", 1, 3, rx_end, cluster)
                st, pl = await self._rcsp_cmd(client, 0x24, c_cmd, timeout=6.0)

            if st != 0:
                raise RuntimeError(f"0x24 read start rejected for KONE (status={st})")

            rep_sz = struct.unpack_from(">I", pl, 1)[0] if len(pl) >= 5 else 0
            if expected_size == 0:
                expected_size = (rx_end + rep_sz) or rep_sz
                out_buf.extend(bytes(max(0, expected_size - len(out_buf))))

            base_off = None
            logged_first = False
            while rx_end < expected_size:
                while not self.frame_q.empty():
                    flags, op, fpl = self.frame_q.get_nowait()
                    if (flags & 0x80) != 0 and op == 0x24:
                        req_sn = fpl[0] if fpl else 0
                        sub_op = fpl[1] if len(fpl) > 1 else 0x80
                        await self._write_ae01(client, jde.pack_rcsp_response(0x24, 0, req_sn, bytes([sub_op])))
                        if sub_op in (0x80, 0x81):
                            stop_acked = True
                try:
                    dp = await asyncio.wait_for(self.data_q.get(), timeout=12.0)
                except asyncio.TimeoutError:
                    break
                if len(dp) < 8 or dp[1] != 0x24:
                    continue
                pkt_off = struct.unpack_from(">I", dp, 2)[0]
                chunk = dp[8:]
                if not logged_first:
                    logged_first = True
                    base_off = rx_end if (rx_end > 0 and pkt_off == 0) else 0
                abs_off = base_off + pkt_off
                end_off = min(expected_size, abs_off + len(chunk))
                if abs_off < expected_size:
                    out_buf[abs_off:end_off] = chunk[:end_off - abs_off]
                    if end_off > rx_end:
                        rx_end = end_off
                pct = int((rx_end * 100) / max(1, expected_size))
                if pct >= last_pct + 10 or pct == 100:
                    last_pct = pct
                    kbps = (rx_end / 1024.0) / max(0.1, time.time() - start_ts)
                    print(f"[KONE] {pct:3d}% ({rx_end}/{expected_size} B, {kbps:.1f} KB/s)")

            if rx_end >= expected_size > 0:
                break
            print(f"[KONE] Stream paused at {rx_end}/{expected_size} B; resuming (attempt {attempt + 1}/4)...")
            try:
                await self._rcsp_cmd(client, 0x24, b"\x81\x00", timeout=2.5)
            except Exception as exc:
                print(f"[MIL-SPEC HANDLED FAULT] 0x24 resume stop notice: {exc}")
            await asyncio.sleep(0.4)

        # Drain trailing 0x24 Stop frame
        stop_deadline = time.time() + 4.0
        while time.time() < stop_deadline and not stop_acked:
            while not self.frame_q.empty():
                flags, op, fpl = self.frame_q.get_nowait()
                if (flags & 0x80) != 0 and op == 0x24:
                    req_sn = fpl[0] if fpl else 0
                    sub_op = fpl[1] if len(fpl) > 1 else 0x80
                    await self._write_ae01(client, jde.pack_rcsp_response(0x24, 0, req_sn, bytes([sub_op])))
                    if sub_op in (0x80, 0x81):
                        stop_acked = True
            if not stop_acked:
                await asyncio.sleep(0.1)

        final = bytes(out_buf[:rx_end])
        calc_crc = jde.jl_crc16(final)
        print(f"[KONE DONE] {rx_end}/{expected_size} B crc=0x{calc_crc:04X} expected=0x{expected_crc:04X}")
        return final


def _post_browser_active():
    """Keep Beta (:8899) and Charlie (:8999) background BLE Auto-Sync yielded via sanctioned endpoint."""
    for url in (
        "http://127.0.0.1:8899/api/browser_active",
        "http://127.0.0.1:8999/api/browser_active",
    ):
        req = urllib.request.Request(
            url,
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                _ = resp.read()
        except Exception as exc:
            print(f"[MIL-SPEC HANDLED FAULT] yield ping failed for {url}: {exc}")


async def _ble_yield_heartbeat(stop_evt: asyncio.Event):
    """Periodically signal /api/browser_active to prevent background proximity BLE contention."""
    while not stop_evt.is_set():
        await asyncio.to_thread(_post_browser_active)
        try:
            await asyncio.wait_for(stop_evt.wait(), timeout=3.5)
        except asyncio.TimeoutError:
            continue


async def run_live_capture(mac: str) -> int:
    try:
        from bleak import BleakClient, BleakScanner
    except Exception as exc:
        print(f"[MIL-SPEC HANDLED FAULT] bleak import failed: {exc}")
        return 1

    stop_evt = asyncio.Event()
    yield_task = asyncio.create_task(_ble_yield_heartbeat(stop_evt))
    try:
        # Give any in-progress daemon proximity sync a moment to notice /api/browser_active
        await asyncio.sleep(1.5)
        target_dev = None
        seen = []
        for scan_round in range(1, 7):
            print(f"[SCAN {scan_round}/6] Scanning BLE (8s) for {mac} while yielding :8899/:8999...")
            devices = await BleakScanner.discover(timeout=8.0, return_adv=True)
            seen = []
            for dev, _adv in devices.values():
                dmac = (dev.address or "").upper()
                dname = dev.name or ""
                seen.append(f"{dname or 'Unknown'} ({dmac})")
                if dmac == mac.upper():
                    target_dev = dev
                    break
            if target_dev:
                break
            await asyncio.sleep(2.0)

        if not target_dev:
            print(f"[BLOCKED] Watch {mac} is NOT advertising after 6 rounds (~48s) with :8899/:8999 yielded.")
            print(f"          Discovered devices ({len(seen)}): {seen[:8]}")
            print("          Ensure phone H Band app is closed/disconnected, then re-run.")
            return 2

        dumper = ReadOnlyRcspDumper(mac)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        try:
            async with BleakClient(target_dev.address, timeout=20.0) as client:
                await client.start_notify(jde.JL_RX_UUID, dumper._on_ae02)
                if not await dumper.authenticate(client):
                    raise RuntimeError("RCSP SAFER+ auth failed")
                st6, pl6 = await dumper._rcsp_cmd(client, 0xD6, b"", timeout=5.0)
                print(f"[0xD6] status={st6} payload_len={len(pl6)}")

                directory = await dumper.browse_directory(client)
                print(f"[0x0C] Directory entries ({len(directory)}): {[d['name'] for d in directory]}")
                kone_ent = next((d for d in directory if d["name"].upper() == "KONE"), {"name": "KONE", "cluster": 2})

                await asyncio.sleep(0.35)
                while not dumper.frame_q.empty():
                    dumper.frame_q.get_nowait()

                # Query 0x1A [0x0B, 0x00, "/KONE"] with retry + fallback (matches index.html L30840)
                rep_size, rep_crc = 4058592, 0x1BEA
                for meta_try in range(2):
                    try:
                        st_m, pl_m = await dumper._rcsp_cmd(client, 0x1A, b"\x0b\x00/KONE", timeout=4.0)
                        if st_m == 0 and len(pl_m) >= 7 and pl_m[0] == 0:
                            rep_size, rep_crc = struct.unpack_from(">IH", pl_m, 1)
                        break
                    except Exception as meta_exc:
                        print(f"[MIL-SPEC HANDLED FAULT] 0x1A meta try {meta_try + 1}/2: {meta_exc}")
                        await asyncio.sleep(0.25)
                print(f"[META] /KONE size={rep_size} B expected_crc=0x{rep_crc:04X} cluster={kone_ent.get('cluster')}")

                if KONE_PATH.exists():
                    cached = KONE_PATH.read_bytes()
                    if len(cached) == rep_size and (rep_crc == 0 or jde.jl_crc16(cached) == rep_crc):
                        print(f"[CACHE HIT] {KONE_PATH} already matches live size={rep_size} & CRC=0x{rep_crc:04X}")
                        analyze_kone_blob(cached, {"size": rep_size, "crc16": hex(rep_crc), "source": "cache_verified"})
                        return 0

                data = await dumper.read_kone(client, kone_ent, rep_size, rep_crc)
                KONE_PATH.write_bytes(data)
                calc_crc = jde.jl_crc16(data)
                analyze_kone_blob(data, {"size": rep_size, "expected_crc16": hex(rep_crc), "actual_crc16": hex(calc_crc)})
                if rep_crc and calc_crc != rep_crc:
                    print(f"[WARN] CRC mismatch: got 0x{calc_crc:04X}, expected 0x{rep_crc:04X}")
                    return 3
                return 0
        except Exception as exc:
            print(f"[MIL-SPEC HANDLED FAULT] Live /KONE read failed: {exc}")
            return 1
    finally:
        stop_evt.set()
        try:
            await yield_task
        except Exception as exc:
            print(f"[MIL-SPEC HANDLED FAULT] yield task cleanup: {exc}")


def main() -> int:
    if "--analyze-only" in sys.argv:
        if not KONE_PATH.exists():
            print(f"[ERR] {KONE_PATH} not found.")
            return 1
        analyze_kone_blob(KONE_PATH.read_bytes(), {"source": "offline_kone_bin"})
        return 0
    target = next((a for a in sys.argv[1:] if not a.startswith("-")), DEFAULT_MAC)
    return asyncio.run(run_live_capture(target))


if __name__ == "__main__":
    raise SystemExit(main())
