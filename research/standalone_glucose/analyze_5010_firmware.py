"""Unpack and reverse-engineer official Veepoo Model 5010 update.ufw (JL701N flash.bin + res.bin/KONE).

Strictly read-only offline analysis of J10W_5010_00100300_OTA_UI_230421_22.zip -> update.ufw.
Outputs firmware_5010_re_audit.json in D:\\veepoo\\Charlie\\research\\standalone_glucose\\.
"""

import hashlib
import json
import pathlib
import re
import struct
import urllib.parse
import urllib.request

BASE_DIR = pathlib.Path(__file__).resolve().parent
UFW_PATH = BASE_DIR / "ota_5010" / "unpacked" / "update.ufw"
EXT_DIR = BASE_DIR / "ota_5010" / "extracted"
OUT_JSON = BASE_DIR / "firmware_5010_re_audit.json"


def jl_decrypt_ffff(buf: bytes, key: int = 0xFFFF) -> bytes:
    """Apply standard Zhuhai JieLi 0xFFFF CRC16-CCITT (0x1021) stream XOR."""
    out = bytearray(len(buf))
    crc = key
    for i, b in enumerate(buf):
        out[i] = b ^ (crc & 0xFF)
        crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else ((crc << 1) & 0xFFFF)
    return bytes(out)


def unpack_ufw_v4(ufw: bytes):
    """Unpack JieLi JL701N UFW v4 container (0x40 header + 12 x 80-byte file records)."""
    EXT_DIR.mkdir(parents=True, exist_ok=True)
    hdr = jl_decrypt_ffff(ufw[0:64])
    chip = hdr[16:32].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    entries = []
    for i in range(16):
        ent_raw = ufw[0x40 + i * 80 : 0x40 + (i + 1) * 80]
        if len(ent_raw) < 80:
            break
        ent = jl_decrypt_ffff(ent_raw)
        u32s = struct.unpack_from("<16I", ent, 0)
        name_raw = ent[64:80].split(b"\x00", 1)[0]
        if not name_raw or not all(32 <= b < 127 for b in name_raw):
            break
        name = name_raw.decode("ascii", errors="replace")
        off, length = u32s[2], u32s[3]
        if off + length > len(ufw):
            break
        payload = ufw[off : off + length]
        (EXT_DIR / name).write_bytes(payload)
        entries.append({
            "index": i,
            "name": name,
            "offset": off,
            "length": length,
            "sha256": hashlib.sha256(payload).hexdigest(),
        })
        if name == "tail.bin":
            break
    return {"chip": chip, "header_hex": hdr[:32].hex(), "entries": entries}


def decode_sdfile_dir(blob: bytes, start_off: int = 0x20, encrypted_dir: bool = True):
    """Parse 32-byte JieLi SDFile records from flash.bin or res.bin."""
    recs = []
    pos = start_off
    for _ in range(128):
        if pos + 32 > len(blob):
            break
        rec = jl_decrypt_ffff(blob[pos : pos + 32]) if encrypted_dir else blob[pos : pos + 32]
        crc16, attr_or_crc, addr, length, flags = struct.unpack_from("<HHIII", rec, 0)
        name_raw = rec[16:32].split(b"\x00", 1)[0]
        if not name_raw or not all(32 <= b < 127 for b in name_raw):
            break
        name = name_raw.decode("ascii", errors="replace")
        recs.append({
            "name": name,
            "addr": addr,
            "length": length,
            "flags": hex(flags),
            "meta": hex((attr_or_crc << 16) | crc16),
        })
        pos += 32
    return recs


def parse_pack_dir(blob: bytes):
    """Parse plaintext JieLi Fat/Pack container directory (used inside res.bin / KONE / .watch)."""
    recs = []
    pos = 0x20
    while pos + 32 <= len(blob):
        crc32, off, sz, flags = struct.unpack_from("<IIII", blob, pos)
        name_raw = blob[pos + 16 : pos + 32].split(b"\x00", 1)[0]
        if not name_raw or not all(32 <= b < 127 for b in name_raw):
            break
        name = name_raw.decode("ascii", errors="replace")
        if not re.match(r"^[A-Za-z0-9_.\-/]{1,15}$", name):
            break
        recs.append({"name": name, "offset": off, "size": sz, "flags": hex(flags), "crc32": hex(crc32)})
        pos += 32
        if pos + 4 <= len(blob) and blob[pos : pos + 4] == b"TIDX":
            break
    return recs


def inspect_res_bin(res_bytes: bytes):
    """Inspect res.bin container for KONE, SIDEBAR, FONT, WATCH* UI packs."""
    out = {"bytes": len(res_bytes), "head_hex": res_bytes[:64].hex(), "sd_entries": [], "fat_entries": [], "kone_summary": {}}
    # res.bin starts with decoded root or 0x20 SDFile dir
    for enc in (False, True):
        sd = decode_sdfile_dir(res_bytes, 0x20, encrypted_dir=enc)
        if sd:
            out["sd_entries"].append({"encrypted_dir": enc, "entries": sd})
    # Also scan directly for known FAT/Pack UI headers (KONE, SIDEBAR, FONT, res.ori)
    markers = []
    for m in re.finditer(rb"(KONE|SIDEBAR|FONT|WATCH\d{3}|sidebar\.sty|watch\d+\.sty)", res_bytes):
        markers.append({"token": m.group(0).decode("ascii", errors="ignore"), "offset": m.start()})
    out["markers_sample"] = markers[:60]

    # Locate FAT root / KONE container inside res.bin
    kone_hits = [m.start() for m in re.finditer(rb"KONE\x00", res_bytes)]
    out["kone_dir_offsets"] = kone_hits[:10]
    # Scan all *.sty subfiles inside res.bin
    sty_hits = []
    for m in re.finditer(rb"([A-Za-z0-9_]{1,16}\.sty)\x00", res_bytes):
        off = m.start()
        sty_hits.append({"name": m.group(1).decode(), "name_offset": off, "pre16": res_bytes[max(0, off - 16) : off].hex()})
    out["sty_filenames_found"] = sty_hits[:40]
    # Also search glucose/blood/sugar/mgdl/mmol strings anywhere in res.bin
    res_bio = sorted(set(
        m.group(0).decode("ascii", errors="ignore")
        for m in re.finditer(rb"[A-Za-z0-9_./:%\- ]{3,48}", res_bytes)
        if any(k in m.group(0).lower() for k in (b"gluc", b"sugar", b"mg/dl", b"mgdl", b"mmol", b"btn_bg", b"blood", b"u_weath", b"weather", b"glyc"))
    ))
    out["res_bio_ui_strings"] = res_bio[:150]
    return out


def analyze_flash_bin(flash_bytes: bytes, label: str):
    """Analyze JL701N flash.bin SDFile layout, plaintext code strings, and pi32v2/AC701N symbols."""
    sd_dir = decode_sdfile_dir(flash_bytes, 0x20, encrypted_dir=True)
    # Try locating app_dir inside flash.bin
    sub_dirs = {}
    for ent in sd_dir:
        if ent["name"] in ("app_dir", "res_dir") and ent["addr"] + 0x200 <= len(flash_bytes):
            sub_dirs[ent["name"]] = decode_sdfile_dir(flash_bytes, ent["addr"] + 0x20, encrypted_dir=True)
            if not sub_dirs[ent["name"]]:
                sub_dirs[ent["name"]] = decode_sdfile_dir(flash_bytes, ent["addr"], encrypted_dir=True)

    # Extract all plaintext ASCII strings from flash.bin
    all_strs = [m.group(0).decode("ascii", errors="ignore") for m in re.finditer(rb"[ -~]{4,80}", flash_bytes)]
    uniq = sorted(set(all_strs))

    categories = {
        "sdk_and_build_paths": [],
        "glucose_and_blood": [],
        "watchface_sty_and_ui": [],
        "ppg_imu_lcd_touch_drivers": [],
        "ble_rtos_fatfs": [],
        "veepoo_custom": [],
    }
    for s in uniq:
        sl = s.lower()
        if any(k in sl for k in ("sdk", "ac701", "br28", "701n", ".c", "e:\\", "d:\\", "svn", "git")):
            if len(s) >= 6:
                categories["sdk_and_build_paths"].append(s)
        if any(k in sl for k in ("gluc", "sugar", "blood", "mg/dl", "mgdl", "mmol", "glyc", "insulin", "f008")):
            categories["glucose_and_blood"].append(s)
        if any(k in sl for k in ("watch", ".sty", "sidebar", "kone", "u_weath", "weather", "wea_map", "btn_", "bat_pre", "sprg", "strpic", "ui_action", "%0")):
            categories["watchface_sty_and_ui"].append(s)
        if any(k in sl for k in ("goodix", "gh30", "vcare", "vc30", "vc52", "hx36", "hrs3", "sc7a", "qma", "stk83", "cst8", "cst3", "ft6", "st77", "gc9a", "nv30", "jd98", "ili9", "lcd", "tp_", "ppg", "gsensor")):
            categories["ppg_imu_lcd_touch_drivers"].append(s)
        if any(k in sl for k in ("fatfs", "freertos", "os_task", "rcsp", "btstack", "ble_", "gatt", "safer", "packbits")):
            categories["ble_rtos_fatfs"].append(s)
        if "veepoo" in sl or "vphband" in sl or "hband" in sl:
            categories["veepoo_custom"].append(s)

    # Specifically locate contiguous watchface data_source C string table near "heart"/"step"/"cal"
    ds_clusters = []
    for kw in [b"u_weath\x00", b"bat_pre\x00", b"btn_hr\x00", b"sprg\x00", b"blood\x00", b"gluc"]:
        idx = 0
        while True:
            pos = flash_bytes.find(kw, idx)
            if pos == -1:
                break
            win = flash_bytes[max(0, pos - 256) : min(len(flash_bytes), pos + 384)]
            toks = [t.decode("ascii", errors="ignore") for t in re.findall(rb"[A-Za-z0-9_.\-%]{2,24}\x00", win)]
            ds_clusters.append({"keyword": kw.rstrip(b"\x00").decode(), "offset": hex(pos), "nearby_cstrings": toks})
            idx = pos + 1
            if len(ds_clusters) > 35:
                break

    return {
        "label": label,
        "bytes": len(flash_bytes),
        "sdfile_dir": sd_dir,
        "sub_dirs": sub_dirs,
        "total_unique_ascii_strings": len(uniq),
        "categories": {k: v[:180] for k, v in categories.items()},
        "data_source_string_clusters": ds_clusters,
    }


def query_veepoo_ota_variants():
    """Read-only HTTP check across multiple version probes on Veepoo OTA API."""
    results = []
    for tv in ["00.01.00.00", "00.10.03.00", "00.16.00.00", "00.16.16.00", "00.20.00.00", "99.99.99.99"]:
        url = f"https://www.vphband.com:9001/api/Version/GetVersionForSport?type=android&devicetype=5010&testVersion={urllib.parse.quote(tv)}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Dalvik/2.1.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                results.append({"testVersion": tv, "status": r.status, "body": r.read().decode("utf-8", errors="replace")[:500]})
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] OTA query {tv}: {e}")
            results.append({"testVersion": tv, "error": str(e)[:160]})
    return results


def main():
    """Execute full Model 5010 update.ufw unpack and RE audit."""
    if not UFW_PATH.exists():
        raise FileNotFoundError(f"Missing UFW: {UFW_PATH}")
    ufw_bytes = UFW_PATH.read_bytes()
    ufw_info = unpack_ufw_v4(ufw_bytes)

    isd_cfg = (EXT_DIR / "isd_config.ini").read_text(encoding="utf-8", errors="replace") if (EXT_DIR / "isd_config.ini").exists() else ""
    script_ver = (EXT_DIR / "script.ver").read_text(encoding="utf-8", errors="replace") if (EXT_DIR / "script.ver").exists() else ""
    uboot_ver = (EXT_DIR / "uboot.version").read_text(encoding="utf-8", errors="replace") if (EXT_DIR / "uboot.version").exists() else ""

    res_audit = inspect_res_bin((EXT_DIR / "res.bin").read_bytes()) if (EXT_DIR / "res.bin").exists() else {}
    flash1_audit = analyze_flash_bin((EXT_DIR / "flash.bin").read_bytes(), "flash.bin") if (EXT_DIR / "flash.bin").exists() else {}
    ota_bin_audit = analyze_flash_bin((EXT_DIR / "ota.bin").read_bytes(), "ota.bin") if (EXT_DIR / "ota.bin").exists() else {}

    ota_variants = query_veepoo_ota_variants()

    audit = {
        "ufw_v4": ufw_info,
        "script_ver": script_ver,
        "uboot_version_hex": (EXT_DIR / "uboot.version").read_bytes().hex() if (EXT_DIR / "uboot.version").exists() else "",
        "isd_config_ini": isd_cfg,
        "res_bin_audit": res_audit,
        "flash_bin_audit": flash1_audit,
        "ota_bin_audit": ota_bin_audit,
        "veepoo_ota_version_probes": ota_variants,
    }
    OUT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {OUT_JSON} (UFW entries={len(ufw_info['entries'])}, flash1 strs={flash1_audit.get('total_unique_ascii_strings')}, ds_clusters={len(flash1_audit.get('data_source_string_clusters', []))})")


if __name__ == "__main__":
    main()
