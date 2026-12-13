"""Build Delta Slides 95-96 (HTML + preview.html + TRANSCRIPT.md + NARRATION_QA.md + en-AU-NatashaNeural MP3)."""

import asyncio
import json
import pathlib
import re
import sys

import edge_tts

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_charlie_presentation as base  # noqa: E402

DELTA_DIR = pathlib.Path(r"D:\JVEEPOO\Delta")
PRES_DIR = DELTA_DIR / "presentation"
SLIDES_DIR = PRES_DIR / "slides"
AUDIO_DIR = PRES_DIR / "audio"
VOICE = "en-AU-NatashaNeural"

SLIDES_DEF = [
    {
        "id": 95,
        "num": "95",
        "module": "Delta Current Release • delta.00.01.0005",
        "title": "BFM Delta Release: 12-Tab Consolidation, Meals/Exercise Separation & Config CRUD",
        "desc": "~~14 tabs with split meal logs & unwanted BT popups~~ [[BLUE:consolidated into 12 usage-ordered tabs replacing Alpha, Beta, and Charlie.]]",
        "narration": (
            "Welcome to Slide 95 covering the BFM Delta Release, which replaces Alpha, Beta, and Charlie as our unified current release. "
            "Delta reorders navigation into twelve tabs prioritized by daily clinical workflow: Full Scan, Meals, Medication, Exercise, and Reports first, followed by Config and Data Log. "
            "All meal planning, consumed intake totals, fluid tracking, and chronological journals now live exclusively inside Tab 02 Meals, while Tab 04 Exercise focuses purely on physical exertion and workout sessions. "
            "Inside Tab 10 Config, Watch parameters and Family management are unified with working Select, Edit, and Delete controls, and a passive BLE guard eliminates unwanted Windows 11 Bluetooth pairing popups when switching to Config."
        ),
        "card_title": "DELTA UI & WORKFLOW CONSOLIDATION",
        "bullets": [
            [
                "12 Usage-Ordered Tabs & Unified Meals / Exercise",
                "[[BLUE:Moved all consumed meal records, 24-hr hydration, and food journal from Tab 04 into 02-MEALS and renamed Tab 04 to 04-EXERCISE (keeping Exercise Log & 0xD3/0xD4 sessions together).]]"
            ],
            [
                "Unified 10-CONFIG, Family CRUD & Passive BLE Guard",
                "[[BLUE:Consolidated Watch controls, Cell roster, Backup, and EHR sequentially (01-18); added SELECT/EDIT/DELETE on family profiles and suppressed spurious W11 BT pairing dialogs.]]"
            ],
            [
                "Unified 11-DATA LOG & Clean Sequential Numbering",
                "[[BLUE:Combined Exports (01), SQLite Telemetry Archive (02), and BLE Packet Log (03) into 11-DATA LOG while auditing sequential section numbers across every tab.]]"
            ]
        ],
        "takeaway": "BFM Delta unifies daily patient workflows, full Household CRUD, and sequential clarity across all 12 tabs on http://127.0.0.1:8999/.",
        "right_header": "CHARLIE TO DELTA CHANGE MATRIX",
        "right_badge": "DELTA • PORT 8999",
        "right_badge_col": "#0284c7",
        "right_html": (
            "<table style='width:100%;border-collapse:collapse;font-size:0.70rem;'>"
            "<thead><tr style='background:#0f172a;color:#f8fafc;text-align:left;'>"
            "<th style='padding:4px 6px;'>Area</th><th style='padding:4px 6px;'>Charlie</th><th style='padding:4px 6px;'>Delta (:8999)</th></tr></thead>"
            "<tbody>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Navigation</td><td style='padding:4px 6px;'><del>14 tabs</del></td><td style='padding:4px 6px;color:#0284c7;font-weight:700;'>12 usage-ordered tabs</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Meals &amp; Exercise</td><td style='padding:4px 6px;'><del>Split logs</del></td><td style='padding:4px 6px;color:#0284c7;font-weight:700;'>02-MEALS / 04-EXERCISE</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Family &amp; BLE</td><td style='padding:4px 6px;'><del>Select only + BT popup</del></td><td style='padding:4px 6px;color:#0284c7;font-weight:700;'>SELECT/EDIT/DELETE + Quiet Config</td></tr>"
            "<tr><td style='padding:4px 6px;'>Exports &amp; Logs</td><td style='padding:4px 6px;'><del>2 tabs</del></td><td style='padding:4px 6px;color:#0284c7;font-weight:700;'>11-DATA LOG (01-03)</td></tr>"
            "</tbody></table>"
        ),
        "tab_screenshot": "images/delta_10_config.png",
        "tab_title": "DELTA 10-CONFIG • FAMILY EDIT/DELETE CRUD & SEQUENTIAL CONFIG",
        "footer_right": "DELTA CURRENT RELEASE • Supersedes Alpha, Beta & Charlie",
    },
    {
        "id": 96,
        "num": "96",
        "module": "Delta Deployment • Single-Click W11 Installer",
        "title": "1-Click Delta Installer, Clean Desktop/Start Icons & http://127.0.0.1:8999/",
        "desc": "~~file:///C:/... HTML launch & 5 cluttered Start Menu shortcuts~~ [[BLUE:one-click BFM_Installer.exe setup opening http://127.0.0.1:8999/ directly.]]",
        "narration": (
            "On Slide 96, deploying or upgrading BFM Delta on any Windows 11 workstation takes a single click. "
            "Downloading and double-clicking BFM Installer from GitHub automatically provisions an independent Python 3.11 and SQLite3 runtime inside Local App Data BFM Delta, safely backs up and migrates existing telemetry databases across upgrades, purges all legacy Alpha, Beta, and Charlie Start Menu and Desktop shortcuts so only one clean Delta icon remains, registers boot persistence, and launches Chrome directly to HTTP 127.0.0.1 port 8999."
        ),
        "card_title": "STANDALONE DELTA INSTALLER WORKFLOW",
        "bullets": [
            [
                "1-Click Download & Zero-Dependency Setup",
                "[[BLUE:README links directly to raw/main/BFM_Installer.exe; installs embedded Python 3.11, SQLite3, Bleak, and QR libraries without manual dependencies.]]"
            ],
            [
                "Clean Legacy Shortcut Purge & Data Migration",
                "[[BLUE:Removes all old BFM folders and shortcuts from Start Menu, Desktop, and Startup on install or upgrade, leaving 1 Delta icon plus BFM_Delta_Server.lnk while migrating telemetry.db.]]"
            ],
            [
                "Always Launches http://127.0.0.1:8999/",
                "[[BLUE:BFM_Launcher.exe verifies the local Python telemetry daemon is listening on TCP 8999 and opens the live workstation URL cleanly—eliminating stale file:/// paths.]]"
            ]
        ],
        "takeaway": "Download BFM_Installer.exe from github.com/jbirdlebough1/JVEEPOO main/delta, double-click to install or upgrade cleanly, and work live at http://127.0.0.1:8999/.",
        "right_header": "DELTA INSTALLER & RELEASE VERIFICATION",
        "right_badge": "DELTA.00.01.0005 • MAIN",
        "right_badge_col": "#15803d",
        "right_html": (
            "<table style='width:100%;border-collapse:collapse;font-size:0.70rem;'>"
            "<thead><tr style='background:#0f172a;color:#f8fafc;text-align:left;'>"
            "<th style='padding:4px 6px;'>Component</th><th style='padding:4px 6px;'>Delta Target</th><th style='padding:4px 6px;'>Status</th></tr></thead>"
            "<tbody>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Install Directory</td><td style='padding:4px 6px;'><code>%LOCALAPPDATA%\\BFM_Delta</code></td><td style='padding:4px 6px;color:#15803d;font-weight:700;'>DB Preserved</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Start / Desktop</td><td style='padding:4px 6px;'>Single Delta <code>.lnk</code></td><td style='padding:4px 6px;color:#15803d;font-weight:700;'>Legacy Purged</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Browser URL</td><td style='padding:4px 6px;'><code>http://127.0.0.1:8999/</code></td><td style='padding:4px 6px;color:#15803d;font-weight:700;'>Auto-Launch</td></tr>"
            "<tr><td style='padding:4px 6px;'>GitHub Default</td><td style='padding:4px 6px;'><code>main</code> + <code>delta</code></td><td style='padding:4px 6px;color:#15803d;font-weight:700;'>13 PDFs • 96 Slides</td></tr>"
            "</tbody></table>"
        ),
        "tab_screenshot": "images/delta_01_fullscan.png",
        "tab_title": "DELTA 01-FULL SCAN • http://127.0.0.1:8999/ LIVE ON BOOT",
        "footer_right": "THE AUTHOR & GOOGLE GEMINI AI • delta.00.01.0005",
    },
]


def _render_delta_slide(s: dict, img_prefix: str, total_slides: int) -> str:
    h = base.render_standalone_slide(s, img_prefix, total_slides)
    h = h.replace("PORT 8999 &bull; CHARLIE.00.01.0021", "PORT 8999 &bull; DELTA.00.01.0005")
    h = h.replace("CHARLIE R&amp;D &bull; POWERED BY GOOGLE GEMINI AI", "DELTA CURRENT RELEASE &bull; POWERED BY GOOGLE GEMINI AI")
    return h


def update_preview_html():
    p = PRES_DIR / "preview.html"
    txt = p.read_text(encoding="utf-8")
    txt = re.sub(
        r"<title>.*?</title>",
        "<title>BFM Biometric Function Monitor - 96-Slide User & Physician Overview (Delta)</title>",
        txt,
        count=1,
    )
    txt = re.sub(
        r'<span style="color:#0066cc;">[^<]*</span>',
        '<span style="color:#0066cc;">96-SLIDE (DELTA)</span>',
        txt,
        count=1,
    )
    txt = re.sub(r">01 / \d+<", ">01 / 96<", txt, count=1)

    m = re.search(r"const slides = (\[.*?\]);\s*\n", txt, re.S)
    if not m:
        raise RuntimeError("Could not locate const slides = [...] in preview.html")
    arr = json.loads(m.group(1))
    base_rows = [row for row in arr if int(row["id"]) <= 94]
    for s in SLIDES_DEF:
        base_rows.append({
            "id": s["id"],
            "num": s["num"],
            "module": s["module"],
            "title": s["title"],
            "desc": s["desc"],
            "narration": s["narration"],
            "card_title": s["card_title"],
            "bullets": s["bullets"],
            "takeaway": s["takeaway"],
            "right_header": s["right_header"],
            "right_badge": s["right_badge"],
            "right_badge_col": s["right_badge_col"],
            "right_html": s["right_html"],
            "tab_screenshot": s["tab_screenshot"],
            "tab_title": s["tab_title"],
            "no_scroll": True,
            "scroll_stops": [0.0, 0.0, 0.0],
            "step_focus": [
                {"bullet": i, "focus_desc": b[0], "scroll_pct": 0.0}
                for i, b in enumerate(s["bullets"])
            ],
        })
    assert len(base_rows) == 96, f"Expected 96 slides, got {len(base_rows)}"
    new_json = json.dumps(base_rows, indent=2, ensure_ascii=False)
    txt = txt[:m.start(1)] + new_json + txt[m.end(1):]
    if base.BOX_CHARS_RE.search(txt):
        raise ValueError("Forbidden box-art detected in preview.html")
    p.write_text(txt, encoding="utf-8")
    print(f"[OK] Updated preview.html -> {len(base_rows)} slides")


def update_transcript_and_qa():
    tp = PRES_DIR / "TRANSCRIPT.md"
    t_txt = tp.read_text(encoding="utf-8")
    idx95 = t_txt.find("## Slide 95:")
    if idx95 >= 0:
        t_txt = t_txt[:idx95].rstrip()
    t_txt = re.sub(r"Slides:\*\*\s*\d+\s*slides", "Slides:** 96 slides", t_txt)
    t_chunks = [t_txt, ""]
    for s in SLIDES_DEF:
        t_chunks.append(f"## Slide {s['num']}: {s['title']}\n")
        t_chunks.append(f"- **Section:** {s['module']}")
        t_chunks.append(f"- **Visual:** `{s['tab_screenshot']}` (`{s['tab_title']}`)")
        t_chunks.append(f"- **Key Takeaway:** {s['takeaway']}\n")
        t_chunks.append(f"> {s['narration']}\n")
    t_out = "\n".join(t_chunks)
    if base.BOX_CHARS_RE.search(t_out):
        raise ValueError("Forbidden box-art in TRANSCRIPT.md")
    tp.write_text(t_out, encoding="utf-8")

    qp = PRES_DIR / "NARRATION_QA.md"
    q_txt = qp.read_text(encoding="utf-8")
    idx95q = q_txt.find("### Slide 95 ")
    if idx95q >= 0:
        q_txt = q_txt[:idx95q].rstrip()
    q_chunks = [q_txt, ""]
    for s in SLIDES_DEF:
        q_chunks.append(f"### Slide {s['num']} — {s['module']} | {s['title']}\n")
        q_chunks.append(s["narration"] + "\n")
    q_out = "\n".join(q_chunks)
    if base.BOX_CHARS_RE.search(q_out):
        raise ValueError("Forbidden box-art in NARRATION_QA.md")
    qp.write_text(q_out, encoding="utf-8")
    print("[OK] Updated TRANSCRIPT.md and NARRATION_QA.md -> 96 slides")


async def synth_audio():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    for s in SLIDES_DEF:
        out_mp3 = AUDIO_DIR / f"slide_{s['num']}.mp3"
        comm = edge_tts.Communicate(s["narration"], VOICE)
        await comm.save(str(out_mp3))
        sz = out_mp3.stat().st_size
        assert sz > 10000, f"MP3 too small: {out_mp3}"
        print(f"[AUDIO OK] {out_mp3.name} ({sz:,} B)")


def main():
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    for s in SLIDES_DEF:
        iframe_html = _render_delta_slide(s, "../images/", 96)
        (SLIDES_DIR / f"slide_{s['num']}.html").write_text(iframe_html, encoding="utf-8")
        top_html = _render_delta_slide(s, "images/", 96)
        (PRES_DIR / f"slide_{s['num']}.html").write_text(top_html, encoding="utf-8")
        print(f"[SLIDE OK] slide_{s['num']}.html + slides/slide_{s['num']}.html")

    update_preview_html()
    update_transcript_and_qa()
    asyncio.run(synth_audio())


if __name__ == "__main__":
    main()
