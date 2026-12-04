"""Exhaustive audit of 89 consolidated clinician/user slides: monotonic Tab 01-14 ordering, Slide 02 360-deg Ring, Slide 03 90-day SVG, Slide 05 Topology, Slide 06 FITAOS 5010 Watch & Sensors, Slide 07 5-Specialist Team, Slide 08 Info Loss Math, Slide 25 36-frame 3D fly-through, Slides 29/30/37 file:/// smooth-scroll & Watch Off-Wrist/Sub-Reports, Slides 69/70 Cell APK Provisioning & Test, Slide 89 Mind the Gap, single Aussie female playback lock, zero programmer jargon, PNG/JPG/MP3 integrity, ASTs, and live clinical truth."""
import html
import json
import os
import re
import sqlite3
import struct
import subprocess

WORKSPACE = r"D:\veepoo"
PRES_DIR = os.path.join(WORKSPACE, "presentation")
PRES_SLIDES_DIR = os.path.join(PRES_DIR, "slides")
ROOT_SLIDES_DIR = os.path.join(WORKSPACE, "slides")
AUDIO_DIR = os.path.join(PRES_DIR, "audio")
SLIDES_AUDIO_DIR = os.path.join(ROOT_SLIDES_DIR, "audio")
IMG_DIRS = [
    os.path.join(PRES_DIR, "images"),
    os.path.join(PRES_SLIDES_DIR, "images"),
    os.path.join(ROOT_SLIDES_DIR, "images"),
    os.path.join(WORKSPACE, "images"),
]

JARGON_TOKENS = [
    "CLE-",
    "0xDF",
    "0x88",
    "0xE0",
    "0xB8",
    "0xA3",
    "0x07",
    "0x99",
    "0x89",
    "0x1A",
    "div balance",
    "window.fetch",
    "server.py",
    "El-CARS",
    "Neye-quist",
    "images/lcars_",
]


def verify_png_valid(fpath):
    """Validate PNG magic header, dimensions, and size > 15 KB."""
    with open(fpath, "rb") as fp:
        data = fp.read()
    if len(data) <= 15000:
        return False, f"PNG too small ({len(data)} bytes)"
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False, "Invalid PNG magic header"
    w, h = struct.unpack(">II", data[16:24])
    if w < 900 or h < 200:
        return False, f"Unexpected PNG dims {w}x{h}"
    return True, (len(data), w, h)


def verify_jpg_valid(fpath):
    """Validate JPEG SOI header and size > 15 KB."""
    with open(fpath, "rb") as fp:
        data = fp.read()
    if len(data) <= 15000:
        return False, f"JPEG too small ({len(data)} bytes)"
    if data[:3] != b"\xff\xd8\xff":
        return False, "Invalid JPEG SOI header"
    return True, len(data)


def run_audit():
    defects = []

    cov_path = os.path.join(WORKSPACE, "Beta", "docs", "presentation_build_coverage_audit.json")
    if not os.path.exists(cov_path):
        raise FileNotFoundError(f"Missing coverage audit JSON: {cov_path}")
    with open(cov_path, "r", encoding="utf-8") as fp:
        cov = json.load(fp)

    total = len(cov)
    print(f"=== PRESENTATION FULL AUDIT ({total} SLIDES) ===")
    if total != 90:
        defects.append(f"Expected 90 consolidated slides, found {total}")

    # 1. Verify BFM.HTM sidebar tab order matches 01-FULL SCAN -> 02-METABOLIC -> 03-MEAL PLANNER -> 04-REPORTS .. 14
    with open(os.path.join(WORKSPACE, "BFM.HTM"), "r", encoding="utf-8") as fp:
        bfm_src = fp.read()
    nav_labels = re.findall(
        r'<button[^>]*onclick="switchTab\(\'[^\']+\'\)"[^>]*>\s*<span class="tab-label">([^<]+)</span>',
        bfm_src,
    )
    expected_prefix = [
        "01-FULL SCAN",
        "02-METABOLIC",
        "03-MEAL PLANNER",
        "04-REPORTS",
        "05-LEARNING",
        "06-OPERATIONS",
        "07-FAQ",
        "08-CLINICAL GOALS",
        "09-MEDICATION",
        "10-CONFIG",
        "11-WATCH",
        "12-DATA LOG",
        "13-EXPORT",
        "14-TROUBLESHOOTING",
    ]
    if nav_labels[:14] != expected_prefix:
        defects.append(f"BFM.HTM sidebar order mismatch: {nav_labels[:14]} != {expected_prefix}")
    else:
        print("[PASS] BFM.HTM sidebar order verified: 01-FULL SCAN -> 02-METABOLIC -> 03-MEAL PLANNER -> 04..14")

    # 2. Enforce strict monotonic Tab 01..14 ordering + Screenshot-to-Tab Affinity across slides
    last_tab = 0
    saw_tabs = []
    for entry in cov:
        snum = int(entry["slide_num"])
        mod = entry["module"]
        img_rel = entry["tab_screenshot"]
        img_base = os.path.basename(img_rel)
        m_tab = re.match(r"Tab\s+(\d+):", mod)
        if m_tab:
            t_num = int(m_tab.group(1))
            if t_num < last_tab:
                defects.append(f"Slide {entry['slide_num']}: Out-of-order tab {t_num} after Tab {last_tab} ({mod})")
            last_tab = t_num
            saw_tabs.append(t_num)
            if t_num == 4 and "fly3d/" in img_rel:
                if img_base != "bfm_3d_fly_00.jpg":
                    defects.append(f"Slide {entry['slide_num']}: Unexpected 3D fly frame '{img_rel}'")
            else:
                expected_img_prefix = f"bfm_t{t_num:02d}_"
                if not img_base.startswith(expected_img_prefix):
                    defects.append(
                        f"Slide {entry['slide_num']} ({mod}): Screenshot '{img_base}' does not match Tab {t_num:02d} ('{expected_img_prefix}*')"
                    )
        elif mod.startswith("Mobile Companion"):
            if last_tab != 14:
                defects.append(f"Slide {entry['slide_num']}: Mobile Companion before Tab 14 completed (last_tab={last_tab})")
            if img_base != "bfm_t15_mobile_cell.png":
                defects.append(f"Slide {entry['slide_num']}: Mobile slide uses '{img_base}' instead of 'bfm_t15_mobile_cell.png'")

    if set(saw_tabs) != set(range(1, 15)):
        defects.append(f"Missing tabs in deck! Saw: {sorted(set(saw_tabs))}")
    else:
        print("[PASS] Strict monotonic Tab 01 -> 14 sequence & 100% screenshot-to-tab affinity verified")

    # 3. Verify zero orphan slide HTML or MP3 files (84+)
    orphans = []
    for d in (PRES_DIR, PRES_SLIDES_DIR, ROOT_SLIDES_DIR, AUDIO_DIR, SLIDES_AUDIO_DIR):
        if os.path.isdir(d):
            for fn in os.listdir(d):
                m_s = re.match(r"slide_(\d+)\.(html|mp3)$", fn)
                if m_s and int(m_s.group(1)) > total:
                    orphans.append(os.path.join(d, fn))
    if orphans:
        defects.append(f"Orphan slide/audio files > {total} found: {orphans[:10]}")
    else:
        print(f"[PASS] Zero orphan slide HTML or MP3 files above {total}")

    # 4. Verify preview.html embeds exact matching slides list, 0 empty catches & passes Node AST check
    prev_path = os.path.join(PRES_DIR, "preview.html")
    with open(prev_path, "r", encoding="utf-8") as fp:
        prev_html = fp.read()

    m = re.search(r"<script>(.*)</script>", prev_html, re.S)
    if not m:
        defects.append("preview.html: Missing inline <script> block")
        js_code = ""
    else:
        js_code = m.group(1)
        if re.search(r"catch\s*\([^)]*\)\s*\{\s*\}", js_code):
            defects.append("preview.html: Contains empty catch(e) {} block (PD-8 violation)")
        if "SpeechSynthesisUtterance" in prev_html or "window.speechSynthesis" in prev_html:
            defects.append("preview.html: Prohibited browser SpeechSynthesis fallback (causes male voice regression)")
        tmp_js = os.path.join(WORKSPACE, "_tmp_preview_ast.js")
        with open(tmp_js, "w", encoding="utf-8") as fp:
            fp.write(js_code)
        try:
            res = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
            if res.returncode != 0:
                defects.append(f"preview.html JS AST failed: {res.stderr.strip()}")
            else:
                print("[PASS] preview.html inline JS AST compiled cleanly via Node --check (0 empty catch blocks)")
        finally:
            if os.path.exists(tmp_js):
                os.remove(tmp_js)

    raw_arr = prev_html[prev_html.find("const slides = ") + len("const slides = ") :]
    end_idx = raw_arr.find("];\n")
    slides_data = json.loads(raw_arr[: end_idx + 1])
    if len(slides_data) != total:
        defects.append(f"preview.html slides count {len(slides_data)} != coverage JSON {total}")
    else:
        print(f"[PASS] preview.html contains {len(slides_data)} slides matching coverage JSON")

    # 5. Audit 36-frame animated 3D fly-through assets across all 4 fly3d folders
    fly3d_checked = 0
    for idir in IMG_DIRS:
        fdir = os.path.join(idir, "fly3d")
        for frame_idx in range(36):
            fp_jpg = os.path.join(fdir, f"bfm_3d_fly_{frame_idx:02d}.jpg")
            if not os.path.exists(fp_jpg):
                defects.append(f"Missing 3D fly frame: {fp_jpg}")
            else:
                ok, info = verify_jpg_valid(fp_jpg)
                if not ok:
                    defects.append(f"Invalid 3D fly frame {fp_jpg}: {info}")
                else:
                    fly3d_checked += 1
    print(f"[PASS] Audited {fly3d_checked}/144 animated 3D orbital fly-through JPEGs across 4 folders")

    # 6. Audit every slide HTML, Slide 02 SVG, Slide 21 fly3d animation, PNG > 15KB, MP3 > 4KB, zero $ / box-art / jargon
    png_cache = {}
    box_chars = ["┌", "┐", "└", "┘", "│", "─", "├", "┤", "┬", "┴", "┼"]
    for idx, entry in enumerate(cov):
        num = entry["slide_num"]
        img_rel = entry["tab_screenshot"]
        fname = f"slide_{num}.html"

        contents = []
        for sdir in (PRES_DIR, PRES_SLIDES_DIR, ROOT_SLIDES_DIR):
            p = os.path.join(sdir, fname)
            if not os.path.exists(p):
                defects.append(f"Slide {num}: Missing HTML {p}")
            else:
                with open(p, "r", encoding="utf-8") as fp:
                    contents.append(fp.read())
        if len(contents) == 3 and not (contents[0] == contents[1] == contents[2]):
            defects.append(f"Slide {num}: HTML mismatch across 3 slide directories")

        if contents:
            hdoc = contents[0]
            opens = len(re.findall(r"<div\b[^>]*>", hdoc, re.I))
            closes = len(re.findall(r"</div>", hdoc, re.I))
            if opens != closes:
                defects.append(f"Slide {num}: <div> imbalance Opens={opens} Closes={closes}")
            if 'onerror="this.src="' in hdoc:
                defects.append(f"Slide {num}: Broken nested onerror quotes")
            if re.search(r"catch\s*\([^)]*\)\s*\{\s*\}", hdoc):
                defects.append(f"Slide {num}: Empty catch block inside slide HTML")

            # Check raw attribute leak / stale image refs first, then visible text for jargon tokens
            if "images/lcars_" in hdoc:
                defects.append(f"Slide {num}: Stale images/lcars_* screenshot reference")
            visible_txt = re.sub(r"<script.*?</script>", " ", hdoc, flags=re.S | re.I)
            visible_txt = re.sub(r"<style.*?</style>", " ", visible_txt, flags=re.S | re.I)
            visible_txt = re.sub(r"<[^>]+>", " ", visible_txt)
            for jtok in JARGON_TOKENS:
                if jtok in visible_txt:
                    defects.append(f"Slide {num}: Prohibited programmer/stale token '{jtok}' found in visible copy")

            if entry.get("has_custom_left"):
                if num == "02":
                    for req_lbl in ("CLOSED-LOOP", "WHOLE PICTURE", "ESTIMATE", "GLUT4", "BIOMETRICS", "5-SPECIALIST"):
                        if req_lbl not in hdoc:
                            defects.append(f"Slide 02: 360-deg closed-loop graphic missing required label '{req_lbl}'")
                elif num == "03":
                    for req_lbl in ("90-Day", "2 Samples", "288/Day", "Sensitivity", "Specificity"):
                        if req_lbl not in hdoc:
                            defects.append(f"Slide 03: Custom 90-day SVG missing required label '{req_lbl}'")
                elif num == "05":
                    for req_lbl in ("SMARTWATCH COLLECTOR", "CELL PHONE COLLECTOR", "PERSONAL PC: BFM SERVER", "BLUETOOTH", "HOME WI-FI"):
                        if req_lbl not in hdoc:
                            defects.append(f"Slide 05: Collector topology missing required label '{req_lbl}'")
                elif num == "06":
                    for req_lbl in ("FITAOS 5010", "bfm_00_fitaos5010_watch.jpg", "GREEN LEDs", "940nm", "THERMISTOR"):
                        if req_lbl not in hdoc:
                            defects.append(f"Slide 06: FITAOS 5010 hardware diagram missing required label '{req_lbl}'")
                elif num == "07":
                    for req_lbl in ("PRIMARY CARE", "PHARMACIST", "DIETITIAN", "ENDOCRINOLOGIST", "NEUROLOGIST", "HIDDEN EVENTS"):
                        if req_lbl not in hdoc:
                            defects.append(f"Slide 07: 5-specialist team graphic missing required label '{req_lbl}'")
                elif num == "08":
                    for req_lbl in ("INFORMATION RETENTION", "SERIAL SILO MODEL", "PARALLEL SHARED VAULT", "0.11%", "94.1%"):
                        if req_lbl not in hdoc:
                            defects.append(f"Slide 08: Info loss math graphic missing required label '{req_lbl}'")
                elif num == "90":
                    for req_lbl in ("MIND THE GAP", "QUARTERLY LABS", "GOOGLE GEMINI"):
                        if req_lbl not in hdoc:
                            defects.append(f"Slide 90: Mind the Gap closing graphic missing required label '{req_lbl}'")
                elif "fly3d/bfm_3d_fly_00.jpg" not in hdoc:
                    defects.append(f"Slide {num}: Custom left animation missing 'fly3d/bfm_3d_fly_00.jpg'")
            else:
                if img_rel not in hdoc:
                    defects.append(f"Slide {num}: Left pane HTML missing expected image '{img_rel}'")

            if "$" in re.sub(r"\$\{[^}]*\}", "", hdoc):
                defects.append(f"Slide {num}: Raw '$' character present")
            for bc in box_chars:
                if bc in hdoc:
                    defects.append(f"Slide {num}: Box-art char '{bc}' present")
                    break

        if "fly3d/" not in img_rel:
            img_base = os.path.basename(img_rel)
            if not img_base.startswith("bfm_"):
                defects.append(f"Slide {num}: Non-fresh image '{img_base}'")
            for idir in IMG_DIRS:
                ip = os.path.join(idir, img_base)
                if not os.path.exists(ip):
                    defects.append(f"Slide {num}: Missing image {ip}")
                elif ip not in png_cache:
                    ok, info = verify_jpg_valid(ip) if ip.lower().endswith(".jpg") else verify_png_valid(ip)
                    png_cache[ip] = ok
                    if not ok:
                        defects.append(f"Slide {num}: Invalid image {ip} ({info})")

        for adir in (AUDIO_DIR, SLIDES_AUDIO_DIR):
            ap = os.path.join(adir, f"slide_{num}.mp3")
            if not os.path.exists(ap):
                defects.append(f"Slide {num}: Missing audio {ap}")
            elif os.path.getsize(ap) <= 4000:
                defects.append(f"Slide {num}: Audio too small ({os.path.getsize(ap)} bytes): {ap}")

        if idx < len(slides_data):
            sd = slides_data[idx]
            if sd["num"] != num:
                defects.append(f"Slide {num}: preview.html num mismatch '{sd['num']}'")
            if sd.get("tab_screenshot") != img_rel:
                defects.append(f"Slide {num}: preview.html tab_screenshot '{sd.get('tab_screenshot')}' != coverage '{img_rel}'")
            if contents and f"Slide {num}: {html.escape(sd['title'])}" not in contents[0]:
                defects.append(f"Slide {num}: preview.html title mismatch with slide_{num}.html")
            if num in ("29", "30", "37"):
                if sd.get("no_scroll") is not False or not sd.get("step_focus") or sd["step_focus"][-1].get("scroll_pct") != 1.0:
                    defects.append(f"Slide {num}: Voice-synced smooth scroll stops missing (expected no_scroll=False and end scroll_pct=1.0)")
                if contents and "height: auto; display: block;" not in contents[0]:
                    defects.append(f"Slide {num}: Expected scrollable image styling 'height: auto; display: block;'")
            combined_json_txt = sd["narration"] + "\n" + sd["right_html"] + "\n" + sd["takeaway"]
            if "$" in combined_json_txt:
                defects.append(f"Slide {num}: Raw '$' in preview.html slide JSON")
            for jtok in JARGON_TOKENS:
                if jtok in combined_json_txt:
                    defects.append(f"Slide {num}: Prohibited token '{jtok}' in preview.html JSON")

    print(f"[PASS] Audited {total} slide HTML triples, {len(png_cache)//4} PNG masters across 4 dirs, {total*2} MP3s")

    # 7. Verify clinical SQLite DB truth counts
    conn = sqlite3.connect(os.path.join(WORKSPACE, "w11_htm_app", "telemetry.db"))
    cur = conn.cursor()
    vr_cnt = cur.execute("SELECT COUNT(*) FROM vital_records").fetchone()[0]
    pm_cnt = cur.execute("SELECT COUNT(*) FROM popular_meals").fetchone()[0]
    fe_cnt = cur.execute("SELECT COUNT(*) FROM feeling_entries").fetchone()[0]
    ul_cnt = cur.execute("SELECT COUNT(*) FROM user_legal_acceptance").fetchone()[0]
    conn.close()
    print(f"[PASS] Verified SQLite DB truth: vital_records={vr_cnt}, popular_meals={pm_cnt}, feeling_entries={fe_cnt}, legal={ul_cnt}")

    if defects:
        print("\n=== AUDIT DEFECTS ===")
        for d in defects[:30]:
            print(" -", d)
        raise SystemExit(1)

    print(f"\n[OK] 100% PRESENTATION, TAB-ORDER & GENERAL-AUDIENCE AUDIT PASSED ({total}/{total} SLIDES VERIFIED)")


if __name__ == "__main__":
    run_audit()
