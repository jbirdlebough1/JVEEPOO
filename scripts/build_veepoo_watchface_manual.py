"""Build modular Markdown, consolidated Markdown, and print-ready HTML for the 100+ page VEEPOO Watchface Development Manual."""

import html
import json
import pathlib
import re
import sqlite3
import struct
import sys

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
SCRIPTS_DIR = CHARLIE_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(CHARLIE_DIR / "w11_htm_app"))

import jieli_dial_engine as jde
from manual_parts.part1_front_and_protocol import build_front_matter
from manual_parts.part2_containers_and_design import build_part2
from manual_parts.part3_collection_and_ops import build_part3
from manual_parts.part4_appendices_and_svgs import build_appendices, get_svg_diagrams

OUT_DIR = CHARLIE_DIR / "docs" / "VEEPOO_Watchface_Development_Manual"
CHAPTERS_DIR = OUT_DIR / "chapters"
BOX_CHARS_RE = re.compile(r"[┌┐└┘│─├┤┬┴┼▼▲◄►╔╗╚╝║═]")


def _extract_live_context() -> dict:
    rom_dir = CHARLIE_DIR / "dials_library" / "vee_rom_dump"
    dial_rows = []
    dir_sections = []
    all_sty_sections = []
    all_res_sections = []

    for wf in sorted(rom_dir.glob("WATCH*.watch")):
        raw = wf.read_bytes()
        entries = jde._extract_res_container_entries(raw)
        sty_k = next((k for k in entries if k.endswith(".sty")), None)
        res_k = next((k for k in entries if k.endswith(".res")), None)
        json_k = next((k for k in entries if k.endswith(".json")), None)
        sty_b = entries.get(sty_k, b"")
        res_b = entries.get(res_k, b"")
        img_cnt = struct.unpack_from("<H", res_b, 0x28)[0] if len(res_b) >= 0x2A else 0
        uuid_str = ""
        ver_str = ""
        if json_k:
            try:
                jobj = json.loads(entries[json_k].decode("utf-8", errors="ignore"))
                uuid_str = jobj.get("prj_uuid", "")
                ver_str = jobj.get("version_id", "")
            except Exception as e:
                print(f"[MIL-SPEC HANDLED FAULT] parse {wf.name} json: {e}")
        dial_rows.append(
            f"| `{wf.stem}` | `{len(raw):,}` B | `0x{jde.jl_crc16(raw):04X}` | `{len(sty_b):,}` B | "
            f"`{len(res_b):,}` B (`{img_cnt}` imgs) | `{ver_str}` | `{uuid_str[:18]}...` |"
        )
        # Outer 7 directory records
        d_lines = [
            f"#### Container Directory: `{wf.name}` (`{len(raw):,} B`, CRC-16 `0x{jde.jl_crc16(raw):04X}`)",
            "",
            "| Idx | Entry | Flags | Offset | Length | Header CRC | Data CRC | Raw 32-Byte Record (Hex) |",
            "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
        ]
        for idx in range(7):
            off = idx * 32
            rec = raw[off:off + 32]
            hcrc, dcrc, doff, dlen, flags = struct.unpack_from("<HHIII", rec, 0)
            nm = rec[16:32].split(b"\x00", 1)[0].decode("ascii", errors="ignore")
            d_lines.append(
                f"| `{idx}` | `{nm}` | `0x{flags:08X}` | `0x{doff:06X}` | `{dlen:,}` | `0x{hcrc:04X}` | `0x{dcrc:04X}` | `{rec.hex()}` |"
            )
        dir_sections.append("\n".join(d_lines))

        # Per-ROM .res image table (all sprites for all 6 ROM dials)
        if len(res_b) >= 0x3C + img_cnt * 20:
            r_lines = [
                f"#### Sprite Resource Table: `{res_k}` ({img_cnt} Images, {len(res_b):,} B)",
                "",
                "| Idx | ID Hex | Format | Dim (`W x H`) | Offset | Length (B) | Header CRC | Data CRC | Classification |",
                "| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |",
            ]
            for k in range(img_cnt):
                eoff = 0x3C + k * 20
                hcrc, dcrc, fmt, w, h, plen, doff = struct.unpack_from("<HHIHHII", res_b, eoff)
                fmt_kind = "RGB565 (0x24)" if ((fmt >> 24) == 0x24) else ("ARGB8565 Alpha (0x30)" if ((fmt >> 24) == 0x30) else f"0x{fmt:08X}")
                r_lines.append(
                    f"| `{k}` | `0x{k+1:02X}` | `0x{fmt:08X}` | `{w} x {h}` | `0x{doff:06X}` | `{plen:,}` | `0x{hcrc:04X}` | `0x{dcrc:04X}` | {fmt_kind} |"
                )
            all_res_sections.append("\n".join(r_lines))

        # Per-ROM .sty top container header & CSS summary
        if len(sty_b) >= 0xA8:
            child_cnt = sty_b[0x85]
            s_lines = [
                f"#### Style Tree Summary: `{sty_k}` (`{len(sty_b):,} B`, Root Children = `{child_cnt}`)",
                "",
                "| Child # | Offset | Type | Size (B) | Widget ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | ASCII Signature |",
                "| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |",
            ]
            ptr = 0x00A8
            for ci in range(min(child_cnt, 32)):
                if ptr + 16 > len(sty_b):
                    break
                wt = sty_b[ptr]
                wsz = sty_b[ptr + 3]
                if wsz < 16 or ptr + wsz > len(sty_b):
                    break
                wid = struct.unpack_from("<I", sty_b, ptr + 8)[0]
                crel = struct.unpack_from("<I", sty_b, ptr + 12)[0]
                coff = (crel & 0xFFFF) + 0x2C
                if coff + 20 <= len(sty_b):
                    _, cx, cy, cw, ch = struct.unpack_from("<iiiii", sty_b, coff)
                    px = (round(cx * 240 / 10000), round(cy * 284 / 10000), round(cw * 240 / 10000), round(ch * 284 / 10000))
                else:
                    cx = cy = cw = ch = 0
                    px = (0, 0, 0, 0)
                asc = "".join(chr(b) if 32 <= b < 127 else "." for b in sty_b[ptr + 16:min(ptr + wsz, ptr + 44)])
                s_lines.append(
                    f"| `{ci}` | `0x{ptr:04X}` | `0x{wt:02X}` | `{wsz}` | `0x{wid:08X}` | `0x{coff:04X}` | "
                    f"`({cx},{cy},{cw},{ch})` | `({px[0]},{px[1]},{px[2]},{px[3]})` | `{asc}` |"
                )
                ptr += wsz
            all_sty_sections.append("\n".join(s_lines))

    rom_dial_summary_md = "\n".join([
        "| Dial Stem | Total Size | File CRC-16 | `.sty` Size | `.res` Size & Sprites | Version | UUID Prefix |",
        "| :--- | ---: | :---: | ---: | :--- | :---: | :--- |",
    ] + dial_rows)

    # Full 14 WATCH337.sty detailed hex + decode
    w337_entries = jde._extract_res_container_entries((rom_dir / "WATCH337.watch").read_bytes())
    sty = w337_entries["watch337.sty"]
    res = w337_entries["watch337.res"]

    sty_blocks = [
        "| Widget | Offset | Type | Len | ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | Label / Format |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |",
    ]
    p = 0x00A8
    hex_blocks = []
    for i in range(14):
        wtype = sty[p]
        wsize = sty[p + 3]
        wid = struct.unpack_from("<I", sty, p + 8)[0]
        css_rel = struct.unpack_from("<I", sty, p + 12)[0]
        css_off = (css_rel & 0xFFFF) + 0x2C
        _, cx, cy, cw, ch = struct.unpack_from("<iiiii", sty, css_off)
        px = (round(cx * 240 / 10000), round(cy * 284 / 10000), round(cw * 240 / 10000), round(ch * 284 / 10000))
        rec = sty[p:p + wsize]
        css_raw = sty[css_off:css_off + 20]
        lbl = "".join(chr(b) if 32 <= b < 127 else "." for b in rec[16:40])
        sty_blocks.append(
            f"| `{i}` | `0x{p:04X}` | `0x{wtype:02X}` | `{wsize}` B | `0x{wid:08X}` | `0x{css_off:04X}` | "
            f"`({cx},{cy},{cw},{ch})` | `({px[0]},{px[1]},{px[2]},{px[3]})` | `{lbl}` |"
        )
        hex_lines = "\n".join(f"  +0x{r:02X}: {rec[r:r+16].hex(' ')}" for r in range(0, len(rec), 16))
        css_hex = f"  css@0x{css_off:04X}: {css_raw.hex(' ')}"
        hex_blocks.append(f"**Widget `[{i}]` @ `0x{p:04X}` (`type=0x{wtype:02X}`, `{wsize} B`, `css=0x{css_off:04X}`):**\n```text\n{hex_lines}\n{css_hex}\n```")
        p += wsize
    sty_widgets_md = (
        "\n".join(sty_blocks)
        + "\n\n#### Complete `WATCH337.sty` Per-Widget & CSS Binary Hex Dump\n\n"
        + "\n\n".join(hex_blocks)
        + "\n\n#### Cross-Dial `.sty` Scene Graph Comparison (`WATCH000`, `WATCH012`, `WATCH187`, `WATCH189`, `WATCH308`, `WATCH337`)\n\n"
        + "\n\n".join(all_sty_sections)
    )

    img_cnt = struct.unpack_from("<H", res, 0x28)[0]
    res_rows = [
        "| Img Index | ID Hex | Format | Dim (`W x H`) | Payload Offset | Length (B) | Header CRC | Data CRC | Role / Group |",
        "| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |",
    ]
    for k in range(img_cnt):
        eoff = 0x3C + k * 20
        hcrc, dcrc, fmt, w, h, plen, doff = struct.unpack_from("<HHIHHII", res, eoff)
        if k == 0:
            role = "Full-Screen Dial Background (`img[0]`, Swapped per Design)"
        elif k == 1:
            role = "28x37 White Colon Glyph `:`"
        elif 2 <= k <= 11:
            role = f"28x37 White Numeral `'{k - 2}'` (`BFM1` `HH:MM:SS`)"
        elif 12 <= k <= 21:
            role = f"12x18 Medium White Numeral `'{k - 12}'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`)"
        elif 22 <= k <= 31:
            role = f"11x17 Small Day-of-Month Numeral `'{k - 22}'`"
        elif 34 <= k <= 43:
            role = f"7x10 Micro Kcal/Temp Numeral `'{k - 34}'`"
        elif 75 <= k <= 81:
            role = f"83x82 Weekday Dial Graphic `#{k - 75}`"
        elif k == 82:
            role = "16x104 Rotating Hour Analog Hand (`0x19`)"
        elif k == 83:
            role = "16x136 Rotating Minute Analog Hand (`0x1A`)"
        elif k == 84:
            role = "24x152 Rotating Second Analog Hand (`0x1B`)"
        else:
            role = f"UI Glyph / Icon Sprite (`{w}x{h}`)"
        res_rows.append(
            f"| `{k}` | `0x{k+1:02X}` | `0x{fmt:08X}` | `{w} x {h}` | `0x{doff:06X}` | `{plen:,}` | `0x{hcrc:04X}` | `0x{dcrc:04X}` | {role} |"
        )
    res_images_md = "\n".join(res_rows) + "\n\n#### Complete `.res` Sprite Atlases Across All 6 `VEE` ROM Dials\n\n" + "\n\n".join(all_res_sections)

    # Collection manifest table
    man_rows = [
        "| Code | ID | Layout Mode | Theme | Slot Target | Big PNG Size | Thumb PNG Size |",
        "| :---: | :--- | :--- | :--- | :---: | ---: | ---: |",
    ]
    for it in jde._load_manifest():
        man_rows.append(
            f"| **`{it.get('collection_code', 'CUSTOM')}`** | `{it.get('id')}` | `{it.get('layout_mode', 'bfm1_digital')}` | "
            f"`{it.get('theme', '')}` | `{it.get('slot_target', 'slot6')}` | `{it.get('big_size', 0):,}` B | `{it.get('thumb_size', 0):,}` B |"
        )
    collection_manifest_md = "\n".join(man_rows)

    # Row 33 wire trace from telemetry.db
    trace_lines = []
    db_path = CHARLIE_DIR / "w11_htm_app" / "telemetry.db"
    if db_path.exists():
        conn = sqlite3.connect(db_path)
        for row_id in (33, 32, 31, 30):
            row = conn.execute("SELECT id, created_at, watch_mac, dial_kind, dial_id, status, result_json FROM dial_upload_tasks WHERE id = ?", (row_id,)).fetchone()
            if row:
                rjson = json.loads(row[6])
                trace_lines.append(f"#### DB Row `{row[0]}` (`{row[1]}`) | MAC `{row[2]}` | Kind `{row[3]}` | Dial `{row[4]}` | Status **`{row[5]}`**")
                trace_lines.append("")
                trace_lines.append("```text")
                for t in rjson.get("trace", []):
                    trace_lines.append(t)
                trace_lines.append("```")
                trace_lines.append("")
        conn.close()
    row33_trace_md = "\n".join(trace_lines) if trace_lines else "_No upload traces found._"

    # Full production reference source: complete jieli_dial_engine.py + charlie_core.py /api/dials routes + WebBLE RCSP engine
    jde_lines = (CHARLIE_DIR / "w11_htm_app" / "jieli_dial_engine.py").read_text(encoding="utf-8").splitlines()
    cc_lines = (CHARLIE_DIR / "w11_htm_app" / "charlie_core.py").read_text(encoding="utf-8").splitlines()
    idx_lines = (CHARLIE_DIR / "w11_htm_app" / "index.html").read_text(encoding="utf-8").splitlines()

    src_blocks = [
        f"#### Complete Python Dialect & RCSP Engine (`D:\\veepoo\\Charlie\\w11_htm_app\\jieli_dial_engine.py`, {len(jde_lines)} Lines)\n\n```python\n" + "\n".join(jde_lines) + "\n```",
        f"#### Complete Server API Dial Routes (`D:\\veepoo\\Charlie\\w11_htm_app\\charlie_core.py` L610–L950)\n\n```python\n" + "\n".join(cc_lines[609:950]) + "\n```",
        f"#### Complete WebBLE RCSP Flasher, ROM Dumper & Chronometer JS Engine (`D:\\veepoo\\Charlie\\w11_htm_app\\index.html` L29950–L31180)\n\n```javascript\n" + "\n".join(idx_lines[29950:31180]) + "\n```",
    ]
    source_code_md = "\n\n".join(src_blocks)

    return {
        "rom_dial_summary_md": rom_dial_summary_md,
        "rom_directories_md": "\n\n".join(dir_sections),
        "sty_widgets_md": sty_widgets_md,
        "res_images_md": res_images_md,
        "collection_manifest_md": collection_manifest_md,
        "row33_trace_md": row33_trace_md,
        "source_code_md": source_code_md,
    }


def _clean_html_math(txt: str) -> str:
    txt = txt.replace(r"\cdot", "·").replace(r"\implies", "=>").replace(r"\operatorname{round}", "round").replace(r"\operatorname{clamp}", "clamp")
    txt = txt.replace(r"\qquad", "    ").replace(r"\;", " ").replace(r"\_", "_").replace(r"^\circ", "°")
    txt = re.sub(r"\\text\{([^}]*)\}", r"\1", txt)
    txt = re.sub(r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1) / (\2)", txt)
    txt = txt.replace(r"\left(", "(").replace(r"\right)", ")").replace("_{screen}", "_screen").replace("_{\\text{screen}}", "_screen")
    return txt


def _md_inline(text: str) -> str:
    text = re.sub(r"\$([^$]+)\$", lambda m: f"\x01{_clean_html_math(m.group(1))}\x02", text)
    esc = html.escape(text, quote=False)
    esc = esc.replace("\x01", "<code>").replace("\x02", "</code>")
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc)
    return esc


def _md_to_html_fragment(md: str, svgs: dict) -> str:
    lines = md.splitlines()
    out = []
    i = 0
    in_code = False
    code_lang = ""
    code_buf = []
    in_ul = False
    in_ol = False

    def _close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if in_code:
            if stripped.startswith("```"):
                if code_lang == "mermaid":
                    out.append(f"<div class='mermaid-note'><strong>Mermaid Flow Spec:</strong><pre><code>{html.escape(chr(10).join(code_buf))}</code></pre></div>")
                else:
                    out.append(f"<pre class='code-block'><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                in_code = False
                code_buf = []
            else:
                code_buf.append(line)
            i += 1
            continue

        if stripped.startswith("```"):
            _close_lists()
            in_code = True
            code_lang = stripped[3:].strip().lower()
            code_buf = []
            i += 1
            continue

        svg_m = re.match(r"^\{\{SVG:([A-Za-z0-9_]+)\}\}$", stripped)
        if svg_m:
            _close_lists()
            key = svg_m.group(1)
            out.append(svgs.get(key, f"<p><em>[Missing SVG: {html.escape(key)}]</em></p>"))
            i += 1
            continue

        if stripped == "---":
            _close_lists()
            out.append("<hr/>")
            i += 1
            continue

        if stripped.startswith("$$"):
            _close_lists()
            eq = [stripped]
            while not eq[-1].endswith("$$") or len(eq) == 1:
                i += 1
                if i >= len(lines):
                    break
                eq.append(lines[i].strip())
                if lines[i].strip() == "$$":
                    break
            eq_clean = _clean_html_math(" ".join(s.strip("$") for s in eq).strip())
            out.append(f"<div class='math-block'>{html.escape(eq_clean)}</div>")
            i += 1
            continue

        if stripped.startswith("# "):
            _close_lists()
            out.append(f"<h1 class='doc-title'>{_md_inline(stripped[2:])}</h1>")
            i += 1
            continue
        if stripped.startswith("## "):
            _close_lists()
            title = stripped[3:]
            cls = " class='chapter-break'" if (title.startswith("Chapter ") or title.startswith("Appendix ")) else ""
            out.append(f"<h2{cls}>{_md_inline(title)}</h2>")
            i += 1
            continue
        if stripped.startswith("### "):
            _close_lists()
            out.append(f"<h3>{_md_inline(stripped[4:])}</h3>")
            i += 1
            continue
        if stripped.startswith("#### "):
            _close_lists()
            out.append(f"<h4>{_md_inline(stripped[5:])}</h4>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            _close_lists()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            tbl = ["<table><thead><tr>" + "".join(f"<th>{_md_inline(h)}</th>" for h in headers) + "</tr></thead><tbody>"]
            for r in rows:
                tbl.append("<tr>" + "".join(f"<td>{_md_inline(c)}</td>" for c in r) + "</tr>")
            tbl.append("</tbody></table>")
            out.append("\n".join(tbl))
            continue

        if stripped.startswith("> "):
            _close_lists()
            out.append(f"<blockquote>{_md_inline(stripped[2:])}</blockquote>")
            i += 1
            continue

        if re.match(r"^[-*]\s+", stripped):
            if not in_ul:
                _close_lists()
                out.append("<ul>")
                in_ul = True
            item_txt = re.sub(r"^[-*]\s+", "", stripped)
            out.append(f"<li>{_md_inline(item_txt)}</li>")
            i += 1
            continue

        if re.match(r"^\d+\.\s+", stripped):
            if not in_ol:
                _close_lists()
                out.append("<ol>")
                in_ol = True
            item_txt = re.sub(r"^\d+\.\s+", "", stripped)
            out.append(f"<li>{_md_inline(item_txt)}</li>")
            i += 1
            continue

        if not stripped:
            _close_lists()
            i += 1
            continue

        _close_lists()
        out.append(f"<p>{_md_inline(stripped)}</p>")
        i += 1

    _close_lists()
    return "\n".join(out)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
    ctx = _extract_live_context()
    svgs = get_svg_diagrams()

    sec_front = build_front_matter(ctx)
    sec_part2 = build_part2(ctx)
    sec_part3 = build_part3(ctx)
    sec_apps = build_appendices(ctx)

    files_md = {
        "00_front_and_ch01_04.md": sec_front,
        "01_ch05_10_containers_and_pipelines.md": sec_part2,
        "02_ch11_14_collection_and_verification.md": sec_part3,
        "03_appendices_A_to_D.md": sec_apps,
    }
    for fname, content in files_md.items():
        clean_md = re.sub(r"\{\{SVG:([A-Za-z0-9_]+)\}\}", r"*[Vector Diagram rendered in HTML/PDF edition: `\1`]*", content)
        if BOX_CHARS_RE.search(clean_md):
            raise ValueError(f"Forbidden ASCII box-art detected in {fname}")
        (CHAPTERS_DIR / fname).write_text(clean_md, encoding="utf-8")

    master_raw = "\n\n---\n\n".join([sec_front, sec_part2, sec_part3, sec_apps])
    master_md = re.sub(r"\{\{SVG:([A-Za-z0-9_]+)\}\}", r"*[Vector Diagram rendered in HTML/PDF edition: `\1`]*", master_raw)
    if BOX_CHARS_RE.search(master_md):
        raise ValueError("Forbidden ASCII box-art detected in master Markdown")
    (OUT_DIR / "VEEPOO_Watchface_Development_Manual.md").write_text(master_md, encoding="utf-8")

    body_html = _md_to_html_fragment(master_raw, svgs)
    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>VEEPOO Watchface Development Manual — BFM Biometric Function Monitor</title>
  <style>
    @page {{
      size: Letter;
      margin: 0.68in 0.6in 0.72in 0.6in;
    }}
    body {{
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 9.6pt;
      line-height: 1.44;
      color: #0f172a;
      background: #ffffff;
      margin: 0;
    }}
    h1.doc-title {{
      font-size: 23pt;
      color: #0f172a;
      border-bottom: 4px solid #0284c7;
      padding-bottom: 8px;
      margin-top: 8px;
    }}
    h2 {{
      font-size: 14.5pt;
      color: #0369a1;
      border-bottom: 2px solid #bae6fd;
      padding-bottom: 4px;
      margin-top: 18px;
      page-break-after: avoid;
    }}
    h2.chapter-break {{
      page-break-before: always;
    }}
    h3 {{
      font-size: 11.2pt;
      color: #1e293b;
      margin-top: 12px;
      page-break-after: avoid;
    }}
    h4 {{
      font-size: 10pt;
      color: #334155;
      margin-top: 10px;
      page-break-after: avoid;
    }}
    p, li {{
      margin-bottom: 5px;
    }}
    code {{
      font-family: Consolas, "Courier New", monospace;
      font-size: 8.6pt;
      background: #f1f5f9;
      padding: 1px 4px;
      border-radius: 3px;
      color: #0f172a;
    }}
    pre.code-block {{
      background: #0f172a;
      color: #e2e8f0;
      padding: 8px 10px;
      border-radius: 5px;
      font-family: Consolas, "Courier New", monospace;
      font-size: 7.4pt;
      line-height: 1.32;
      white-space: pre-wrap;
      word-break: break-all;
      margin: 8px 0;
    }}
    pre.code-block code {{
      background: transparent;
      color: #e2e8f0;
      padding: 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 8px 0 12px 0;
      font-size: 7.8pt;
    }}
    th, td {{
      border: 1px solid #cbd5e1;
      padding: 4px 6px;
      text-align: left;
      vertical-align: top;
      word-break: break-word;
    }}
    th {{
      background: #0f172a;
      color: #f8fafc;
      font-weight: 700;
    }}
    tr:nth-child(even) td {{
      background: #f8fafc;
    }}
    blockquote {{
      border-left: 4px solid #0284c7;
      background: #f0f9ff;
      padding: 6px 10px;
      margin: 8px 0;
      color: #0c4a6e;
    }}
    figure.svg-figure {{
      margin: 10px 0 14px 0;
      text-align: center;
      page-break-inside: avoid;
    }}
    figcaption {{
      font-size: 8.2pt;
      color: #475569;
      font-weight: 700;
      margin-top: 3px;
    }}
    div.math-block {{
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      padding: 6px 10px;
      margin: 6px 0;
      font-family: Consolas, monospace;
      font-size: 8.6pt;
    }}
    div.mermaid-note {{
      background: #f8fafc;
      border: 1px dashed #94a3b8;
      padding: 6px 8px;
      margin: 8px 0;
      font-size: 7.8pt;
    }}
  </style>
</head>
<body>
{body_html}
</body>
</html>
"""
    if BOX_CHARS_RE.search(full_html):
        raise ValueError("Forbidden ASCII box-art detected in generated HTML")
    html_path = OUT_DIR / "VEEPOO_Watchface_Development_Manual.html"
    html_path.write_text(full_html, encoding="utf-8")
    print(f"Generated MD ({len(master_md):,} chars) and HTML ({len(full_html):,} chars) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
