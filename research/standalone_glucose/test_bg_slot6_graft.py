"""Build and upload Test 1 reversible Slot 6 (/WATCH129) Blood Glucose widget-ID graft.

Keeps watch337.sty layout intact with step (0x04003C01) as live control, while
grafting KONE.sty Page 0x18 (mg/dL Blood Sugar Chart) UI_NUMBER IDs into the other
3 dial pods:
  - Heart pod   (0x01C8): 0x00303C00 (RheartH, %03d)
  - Steps pod   (0x022C): 0x04003C01 (step, %05d — UNTOUCHED CONTROL)
  - Cal pod     (0x0290): 0x00303C01 (RheartH, %03d)
  - Weather pod (0x02F4): 0x00303C02 (none, %03d)

Uploads strictly to Slot 6 (/WATCH129) on 8B:DE:40:83:F6:16 while yielding
:8899 and :8999 via /api/browser_active, then disconnects BLE so watch runs
100% standalone. Zero modifications to Charlie/Beta or system dials WATCH000..337.
"""

import asyncio
import pathlib
import struct
import sys

DEFAULT_MAC = "8B:DE:40:83:F6:16"
BASE_DIR = pathlib.Path(__file__).resolve().parent
CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
CHARLIE_W11 = CHARLIE_DIR / "w11_htm_app"
W337_PATH = CHARLIE_DIR / "dials_library" / "vee_rom_dump" / "WATCH337.watch"
W129_PATH = CHARLIE_DIR / "dials_library" / "cloud_shape50" / "240X284JL129.watch"
OUT_WATCH_PATH = BASE_DIR / "test_bg_slot6_watch129.watch"

sys.path.insert(0, str(CHARLIE_W11))
sys.path.insert(0, str(BASE_DIR))
import jieli_dial_engine as jde  # noqa: E402
import dump_kone_readonly as dkr  # noqa: E402


def build_test1_watch129() -> bytes:
    """Clone WATCH337 and graft KONE Page 0x18 mg/dL widget IDs into 3 pods."""
    if not W337_PATH.exists() or not W129_PATH.exists():
        raise FileNotFoundError(f"Missing template watch files: {W337_PATH} / {W129_PATH}")

    w337_entries = jde._extract_res_container_entries(W337_PATH.read_bytes())
    w129_entries = jde._extract_res_container_entries(W129_PATH.read_bytes())

    index_idx = w129_entries["index.idx"]
    sty = bytearray(w337_entries["watch337.sty"])
    res_b = w337_entries["watch337.res"]
    str_b = w337_entries["watch337.str"]
    view_b = w337_entries["watch337.view"]

    def _patch_ui_number(offset: int, expected_old_wid: int, expected_ds: bytes, new_wid: int, new_ds: bytes, new_fmt: bytes):
        if sty[offset : offset + 4] != b"\x0f\x00\x01\x64":
            raise ValueError(f"Unexpected UI_NUMBER header at 0x{offset:04X}: {sty[offset:offset+4].hex()}")
        old_wid = struct.unpack_from("<I", sty, offset + 8)[0]
        if old_wid != expected_old_wid:
            raise ValueError(f"Expected wid 0x{expected_old_wid:08X} at 0x{offset:04X}, got 0x{old_wid:08X}")
        cur_ds = sty[offset + 16 : offset + 24].split(b"\x00", 1)[0]
        if cur_ds != expected_ds:
            raise ValueError(f"Expected ds {expected_ds!r} at 0x{offset:04X}, got {cur_ds!r}")
        if len(new_ds) > 7 or len(new_fmt) > 7:
            raise ValueError("data_source / fmt must fit within 8-byte null-padded slot")
        struct.pack_into("<I", sty, offset + 8, new_wid)
        sty[offset + 16 : offset + 24] = new_ds.ljust(8, b"\x00")
        sty[offset + 24 : offset + 32] = new_fmt.ljust(8, b"\x00")

    # Control: leave 0x022C (step, 0x04003C01, %05d) completely untouched!
    if struct.unpack_from("<I", sty, 0x022C + 8)[0] != 0x04003C01:
        raise ValueError("WATCH337 control step widget mismatch at 0x022C")

    # Graft Page 0x18 (mg/dL Blood Glucose) widget IDs into heart, cal, weather pods:
    _patch_ui_number(0x01C8, 0x04003C00, b"heart",   0x00303C00, b"RheartH", b"%03d")
    _patch_ui_number(0x0290, 0x04003C02, b"cal",     0x00303C01, b"RheartH", b"%03d")
    _patch_ui_number(0x02F4, 0x04003C03, b"weather", 0x00303C02, b"none",    b"%03d")

    json_b = b'{\r\n    "prj_uuid": "22222222-2222-2222-2222-222222222222",\r\n    "version_id": "W002"\r\n}\r\n'
    subfiles = [
        ("index.idx", index_idx, 0x0000FF02),
        ("watch129.sty", bytes(sty), 0x0000FF02),
        ("watch129.res", res_b, 0x0000FF02),
        ("watch129.str", str_b, 0x0000FF02),
        ("watch129.view", view_b, 0x0000FF02),
        ("watch129.json", json_b, 0x0001FF02),
    ]
    cursor = 0xE0
    body = bytearray()
    dir_entries = [b""] * 7
    for idx, (nm, data, flags) in enumerate(subfiles, start=1):
        dir_entries[idx] = jde._pack_res_container_entry(cursor, data, flags, nm)
        body.extend(data)
        cursor += len(data)
        pad_len = (-cursor) & 0x0F
        if pad_len:
            body.extend(b"\xFF" * pad_len)
            cursor += pad_len

    sub_table = b"".join(dir_entries[1:])
    res_body_for_crc = sub_table + bytes(body)
    tail0 = bytearray(30)
    struct.pack_into("<HIII", tail0, 0, jde.jl_crc16(res_body_for_crc), 0x20, 0xE0 + len(body), 0x0000FF03)
    tail0[14:17] = b"res"
    dir_entries[0] = struct.pack("<H", jde.jl_crc16(bytes(tail0))) + bytes(tail0)
    watch_bytes = dir_entries[0] + res_body_for_crc
    OUT_WATCH_PATH.write_bytes(watch_bytes)
    print(f"[BUILD] Wrote Test 1 Slot 6 dial -> {OUT_WATCH_PATH} ({len(watch_bytes)} B, crc=0x{jde.jl_crc16(watch_bytes):04X})")
    return watch_bytes


async def upload_slot6_watch129(mac: str, watch_bytes: bytes) -> int:
    try:
        from bleak import BleakClient, BleakScanner
    except Exception as exc:
        print(f"[MIL-SPEC HANDLED FAULT] bleak import failed: {exc}")
        return 1

    stop_evt = asyncio.Event()
    yield_task = asyncio.create_task(dkr._ble_yield_heartbeat(stop_evt))
    try:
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
            print(f"[BLOCKED] Watch {mac} is NOT advertising after 6 rounds (~48s). Seen: {seen[:8]}")
            return 2

        uploader = jde.JieLiBleDialUploader(target_mac=mac)
        try:
            async with BleakClient(target_dev.address, timeout=20.0) as client:
                svc_uuids = {s.uuid.lower() for s in client.services}
                has_ae00 = jde.JL_SVC_UUID in svc_uuids
                has_f008 = jde.VEEPOO_SVC_UUID in svc_uuids
                if not has_ae00:
                    raise RuntimeError("Watch lacks JieLi 0000AE00 RCSP service")

                def on_ae_rx(_sender, data):
                    chunk = bytes(data)
                    if not uploader._rcsp_authed:
                        uploader._auth_q.put_nowait(chunk)
                        return
                    uploader._stream_buf.extend(chunk)
                    while len(uploader._stream_buf) >= 8:
                        idx = uploader._stream_buf.find(b"\xFE\xDC\xBA")
                        if idx == -1:
                            if len(uploader._stream_buf) > 2:
                                del uploader._stream_buf[:-2]
                            break
                        if idx > 0:
                            del uploader._stream_buf[:idx]
                        if len(uploader._stream_buf) < 8:
                            break
                        flags = uploader._stream_buf[3]
                        op = uploader._stream_buf[4]
                        plen = struct.unpack_from(">H", uploader._stream_buf, 5)[0]
                        total_len = 8 + plen
                        if len(uploader._stream_buf) < total_len:
                            break
                        if uploader._stream_buf[total_len - 1] == 0xEF:
                            pl = bytes(uploader._stream_buf[7 : total_len - 1])
                            uploader._frame_q.put_nowait((flags, op, pl))
                            del uploader._stream_buf[:total_len]
                        else:
                            del uploader._stream_buf[:3]

                await client.start_notify(jde.JL_RX_UUID, on_ae_rx)
                if not await uploader._perform_rcsp_auth(client):
                    raise RuntimeError("RCSP SAFER+ auth failed")

                st_d6, _ = await uploader._rcsp_cmd(client, 0xD6)
                if st_d6 != 0:
                    raise RuntimeError(f"0xD6 FlashInfo failed st={st_d6}")

                await uploader._rcsp_transfer_file(client, "WATCH129", watch_bytes)
                await asyncio.sleep(0.2)
                st_act, pl_act = await uploader._rcsp_cmd(client, 0x1A, b"\x03\x01/WATCH129")
                _, cur_pl = await uploader._rcsp_cmd(client, 0x1A, b"\x03\x00")
                cur_watch = cur_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(cur_pl) > 1 else ""
                print(f"[ACTIVATE] /WATCH129 st={st_act} data={pl_act.hex(' ')} cur_watch={cur_watch!r}")

                if has_f008:
                    c7_set = bytes([0xC7, 0x01, 0x06, 0x01]) + bytes(16)
                    await client.write_gatt_char(jde.VEEPOO_TX_UUID, c7_set, response=False)
                    print(f"[F008] Sent 0xC7 settingScreenStyle(SERVER slot=6): {c7_set.hex(' ')}")
                    await asyncio.sleep(0.25)

                if cur_watch.upper() != "/WATCH129":
                    print(f"[WARN] cur_watch={cur_watch!r} did not report '/WATCH129'")
                    return 3
                return 0
        except Exception as exc:
            print(f"[MIL-SPEC HANDLED FAULT] Slot 6 upload failed: {exc}")
            return 1
    finally:
        stop_evt.set()
        try:
            await yield_task
        except Exception as exc:
            print(f"[MIL-SPEC HANDLED FAULT] yield task cleanup: {exc}")


def main() -> int:
    watch_bytes = build_test1_watch129()
    if "--build-only" in sys.argv:
        return 0
    target = next((a for a in sys.argv[1:] if not a.startswith("-")), DEFAULT_MAC)
    return asyncio.run(upload_slot6_watch129(target, watch_bytes))


if __name__ == "__main__":
    raise SystemExit(main())
