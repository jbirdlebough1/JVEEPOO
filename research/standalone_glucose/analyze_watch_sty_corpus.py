"""Exhaustive JieLi PackResFormat / .sty / SIDEBAR.bin / FONT.bin / Shape-50 corpus analyzer.

Unpacks every entry (index.idx, *.sty, *.str, *.tab, *.view, *.json, *.res) inside all .watch
files and SIDEBAR.bin in D:\\veepoo\\Charlie\\dials_library\\ and extracts all widget tables and
data_source bindings into sty_datasource_corpus.json.
"""

import json
import pathlib
import re
import struct

CHARLIE_ROOT = pathlib.Path(r"D:\veepoo\Charlie")
OUT_JSON = pathlib.Path(__file__).resolve().parent / "sty_datasource_corpus.json"


def unpack_jl_container(blob: bytes):
    """Extract directory entries from a JieLi PackResFormat (.watch / SIDEBAR.bin) container."""
    entries = []
    if len(blob) < 0x40:
        return entries
    # First 32-byte entry is container header itself at 0x00, file records start at 0x20.
    # Each 32-byte record: [crc32:4][offset:4][size:4][flags:4][name:16]
    pos = 0x20
    while pos + 32 <= len(blob):
        crc32, off, sz, flags = struct.unpack_from("<IIII", blob, pos)
        raw_name = blob[pos + 16:pos + 32]
        if b"\x00" not in raw_name and not all(32 <= b < 127 for b in raw_name):
            break
        name = raw_name.split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        if not name or not re.match(r"^[A-Za-z0-9_.\-/]{2,15}$", name):
            break
        if off + sz > len(blob):
            break
        entries.append({
            "name": name,
            "offset": off,
            "size": sz,
            "flags": hex(flags),
            "crc32": hex(crc32),
            "data": blob[off:off + sz],
        })
        if name == "index.idx":
            pass
        pos += 32
        # Stop cleanly when we hit the TIDX magic or non-directory bytes
        if pos + 4 <= len(blob) and blob[pos:pos + 4] == b"TIDX":
            break
    return entries


def parse_sty_identifiers(sty_bytes: bytes):
    """Extract all null-terminated & ASCII widget/data_source strings inside a .sty binary."""
    # .sty stores widget class/data_source strings; extract all printable [a-zA-Z0-9_.-]{2,32}
    tokens = []
    seen = set()
    for m in re.finditer(rb"([A-Za-z_][A-Za-z0-9_.\-]{1,31})", sty_bytes):
        tok = m.group(1).decode("ascii", errors="ignore")
        if tok not in seen:
            seen.add(tok)
            tokens.append({"offset": m.start(), "token": tok})
    return tokens


def parse_str_strings(str_bytes: bytes):
    """Extract readable ASCII/UTF-8 string fragments from a .str string table."""
    if len(str_bytes) < 4:
        return []
    return [m.group(0).decode("utf-8", errors="ignore") for m in re.finditer(rb"[ -~]{2,64}", str_bytes)][:80]


def main():
    """Analyze every .watch, SIDEBAR.bin, FONT.bin, and shape50_catalog.json."""
    report = {
        "watch_files": {},
        "sidebar_bin": {},
        "font_bin": {},
        "all_sty_tokens_union": [],
        "all_json_metadata": {},
        "shape50_catalog_summary": {},
    }
    token_union = set()

    def inspect_container(path: pathlib.Path, label: str):
        raw = path.read_bytes()
        entries = unpack_jl_container(raw)
        rec = {
            "bytes": len(raw),
            "entries": [{"name": e["name"], "offset": e["offset"], "size": e["size"], "flags": e["flags"]} for e in entries],
            "sty_tokens": [],
            "json_payloads": [],
            "str_samples": [],
            "view_head_ascii": [],
        }
        for e in entries:
            nm = e["name"].lower()
            if nm.endswith(".sty"):
                toks = parse_sty_identifiers(e["data"])
                rec["sty_tokens"] = toks
                for t in toks:
                    token_union.add(t["token"])
            elif nm.endswith(".json"):
                jtxt = e["data"].decode("utf-8", errors="replace")
                rec["json_payloads"].append(jtxt)
                report["all_json_metadata"][label] = jtxt
            elif nm.endswith(".str"):
                rec["str_samples"] = parse_str_strings(e["data"])
            elif nm.endswith(".view"):
                rec["view_head_ascii"] = [m.group(0).decode("ascii", errors="ignore") for m in re.finditer(rb"[ -~]{4,40}", e["data"][:2048])][:25]
        return rec

    for wf in sorted((CHARLIE_ROOT / "dials_library").rglob("*.watch")):
        rel = wf.relative_to(CHARLIE_ROOT).as_posix()
        report["watch_files"][rel] = inspect_container(wf, rel)

    sidebar = CHARLIE_ROOT / "dials_library" / "vee_rom_dump" / "SIDEBAR.bin"
    if sidebar.exists():
        report["sidebar_bin"] = inspect_container(sidebar, "SIDEBAR.bin")

    font_p = CHARLIE_ROOT / "dials_library" / "vee_rom_dump" / "FONT.bin"
    if font_p.exists():
        fraw = font_p.read_bytes()
        report["font_bin"] = {
            "bytes": len(fraw),
            "head_hex": fraw[:64].hex(),
            "ascii_head": [m.group(0).decode("ascii", errors="ignore") for m in re.finditer(rb"[ -~]{4,40}", fraw[:4096])][:40],
        }

    for cat_path in [
        CHARLIE_ROOT / "w11_htm_app" / "shape50_catalog.json",
        CHARLIE_ROOT / "dials_library" / "manifest.json",
    ]:
        if cat_path.exists():
            txt = cat_path.read_text(encoding="utf-8", errors="ignore")
            obj = json.loads(txt)
            glu_hits = [ln.strip() for ln in txt.splitlines() if any(k in ln.lower() for k in ("glu", "sugar", "blood", "cgm", "weath"))]
            report["shape50_catalog_summary"][cat_path.name] = {
                "size_bytes": len(txt),
                "top_keys": list(obj.keys())[:10] if isinstance(obj, dict) else f"list[{len(obj)}]",
                "keyword_lines_count": len(glu_hits),
                "keyword_lines_sample": glu_hits[:30],
            }

    report["all_sty_tokens_union"] = sorted(token_union)
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {OUT_JSON} (watch_files={len(report['watch_files'])}, unique_sty_tokens={len(report['all_sty_tokens_union'])})")
    print("UNION STY TOKENS:", report["all_sty_tokens_union"])


if __name__ == "__main__":
    main()
