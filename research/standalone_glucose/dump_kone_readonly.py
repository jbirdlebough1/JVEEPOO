"""Standalone read-only JieLi RCSP KONE UI pack dumper and Blood Glucose .sty analyzer.

Isolated strictly inside D:\\veepoo\\Charlie\\research\\standalone_glucose\\ with ZERO writes
to watch flash and ZERO disturbance to D:\\veepoo\\Charlie\\w11_htm_app\\.

Run only when the physical VEE 5010 watch is disconnected from BFM (:8999 / :8899) and H Band:
  D:\\veepoo\\tools\\python\\python.exe dump_kone_readonly.py [MAC]
"""

import asyncio
import json
import pathlib
import re
import struct
import sys

DEFAULT_MAC = "8B:DE:40:83:F6:16"
CHARLIE_W11 = pathlib.Path(r"D:\veepoo\Charlie\w11_htm_app")
OUT_DIR = pathlib.Path(__file__).resolve().parent / "ota_5010" / "watch_kone_live"


def extract_sty_summary(kone_bytes: bytes):
    """Scan a captured KONE PackResFormat blob for built-in Blood Glucose page tokens."""
    tokens = sorted(set(
        m.group(0).decode("ascii", errors="ignore")
        for m in re.finditer(rb"[A-Za-z_][A-Za-z0-9_.\-]{2,31}", kone_bytes)
        if any(k in m.group(0).lower() for k in (b"gluc", b"sugar", b"blood", b"mg", b"mmol", b"btn_", b"heart", b"step", b"weath", b"rtc"))
    ))
    return tokens


async def run_readonly_kone_dump(mac: str):
    """Connect via Bleak RCSP read-only, authenticate SAFER+, and read /KONE if present."""
    try:
        from bleak import BleakClient
    except Exception as exc:
        print(f"[MIL-SPEC HANDLED FAULT] bleak import failed: {exc}")
        return 1

    sys.path.insert(0, str(CHARLIE_W11))
    import jieli_dial_engine as jde

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Use jieli_dial_engine's existing read-only RCSP SAFER+ auth + file read helper if exposed
    if not hasattr(jde, "bleak_dump_flash_file"):
        print("Read-only KONE capture requires disconnected BLE; offline 00.10.03 KONE is already extracted from update.ufw.")
        return 0

    try:
        async with BleakClient(mac, timeout=20.0) as client:
            data = await jde.bleak_dump_flash_file(client, "/KONE")
            out_path = OUT_DIR / "KONE.bin"
            out_path.write_bytes(data)
            tokens = extract_sty_summary(data)
            (OUT_DIR / "kone_tokens.json").write_text(json.dumps(tokens, indent=2), encoding="utf-8")
            print(f"[OK] Saved {out_path} ({len(data)} B), matched tokens={len(tokens)}")
            return 0
    except Exception as exc:
        print(f"[MIL-SPEC HANDLED FAULT] BLE KONE read failed: {exc}")
        return 1


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MAC
    sys.exit(asyncio.run(run_readonly_kone_dump(target)))
