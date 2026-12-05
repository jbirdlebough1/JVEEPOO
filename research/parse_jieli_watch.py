"""Read-only inspector for Veepoo/JieLi Shape-50 .watch dial binaries and public OTA metadata.

Strictly read-only (zero watch writes, zero firmware flashing, zero temporary extraction dirs).
"""

import json
import pathlib
import re
import struct
import urllib.parse
import urllib.request
import zipfile

CLOUD_DIR = pathlib.Path(r"D:\veepoo\Charlie\dials_library\cloud_shape50")
OUT_JSON = pathlib.Path(r"D:\veepoo\Charlie\research\watch_re_facts.json")


def parse_jieli_index(data: bytes):
    """Parse initial JieLi container header / index strings if present."""
    entries = []
    # Check 32-byte records starting near offset 0 or after magic
    for m in re.finditer(rb"(index\.idx|watch\d+\.(?:sty|res|str|view|json))", data):
        nm = m.group(1).decode("ascii")
        off = m.start()
        ctx_hex = data[max(0, off - 8):min(len(data), off + 40)].hex()
        entries.append({"name": nm, "name_offset": off, "context_hex": ctx_hex})
    return entries


def extract_json_snippets(data: bytes):
    out = []
    for m in re.finditer(rb"\{[A-Za-z0-9_\"':,\.\[\]\-\s]{10,400}\}", data):
        try:
            txt = m.group(0).decode("ascii", errors="ignore")
            out.append({"offset": m.start(), "snippet": txt})
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] snippet decode: {e}")
    return out[:10]


def inspect_watch_file(path: pathlib.Path):
    data = path.read_bytes()
    strs = re.findall(rb"[A-Za-z0-9_.\-/]{3,40}", data)
    uniq = []
    seen = set()
    for s in strs:
        ds = s.decode("ascii", errors="ignore")
        if ds not in seen:
            seen.add(ds)
            uniq.append(ds)
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if (crc & 1) else (crc >> 1)
    widget_tokens = [s for s in uniq if any(k in s.lower() for k in ("step", "heart", "hr", "kcal", "cal", "dist", "sleep", "gluc", "spo2", "bp", "bat", "week", "wea", "time", "date", "dial", "watch", "view", "sty", "res", "json"))]
    return {
        "file": path.name,
        "size_bytes": len(data),
        "is_zip": zipfile.is_zipfile(path),
        "head_hex": data[:64].hex(),
        "magic_u32_le": [hex(struct.unpack_from("<I", data, o)[0]) for o in range(0, min(32, len(data) - 3), 4)],
        "index_entries": parse_jieli_index(data),
        "json_snippets": extract_json_snippets(data),
        "widget_tokens": widget_tokens[:40],
        "crc16_modbus": crc,
    }


def query_ota_readonly(device_num: int, version: str):
    urls = [
        f"http://api.utech.com/app/firmware/checkVersionAndFile?deviceNumber={device_num}&version={urllib.parse.quote(version)}",
        f"https://www.vphband.com:9001/api/firmware/checkVersionAndFile?deviceNumber={device_num}&version={urllib.parse.quote(version)}",
    ]
    out = {"device_number": device_num, "current_version": version, "attempts": []}
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "VeepooBFM-ReadOnlyAudit/1.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                out["attempts"].append({"url": u, "status": r.status, "body": r.read().decode("utf-8", errors="replace")[:600]})
        except Exception as e:
            out["attempts"].append({"url": u, "error": str(e)[:240]})
    return out


def main():
    CLOUD_DIR.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    watches = [inspect_watch_file(p) for p in sorted(CLOUD_DIR.glob("*.watch"))]
    ota = [query_ota_readonly(5010, "00.16.16.00"), query_ota_readonly(5115, "00.136.2.0")]
    res = {"watch_containers": watches, "ota_readonly_checks": ota}
    OUT_JSON.write_text(json.dumps(res, indent=2), encoding="utf-8")
    for w in watches:
        print(f"WATCH {w['file']} ({w['size_bytes']} B) magic={w['magic_u32_le'][:4]}")
        print(f"  index_entries={[(e['name'], hex(e['name_offset'])) for e in w['index_entries']]}")
        print(f"  widget_tokens={w['widget_tokens']}")
        print(f"  json_snippets={w['json_snippets']}")
    print("OTA checks complete:", len(ota))


if __name__ == "__main__":
    main()
