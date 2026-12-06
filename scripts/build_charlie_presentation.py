"""Build Charlie Slides 91-94 (HTML + preview.html + TRANSCRIPT.md + NARRATION_QA.md + en-AU-NatashaNeural MP3)."""

import asyncio
import html
import json
import pathlib
import re
import sys

import edge_tts

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
PRES_DIR = CHARLIE_DIR / "presentation"
SLIDES_DIR = PRES_DIR / "slides"
AUDIO_DIR = PRES_DIR / "audio"
VOICE = "en-AU-NatashaNeural"

BOX_CHARS_RE = re.compile(
    r"[\u250c\u2510\u2514\u2518\u2502\u2500\u251c\u2524\u252c\u2534\u253c"
    r"\u25bc\u25b2\u25c4\u25ba\u2554\u2557\u255a\u255d\u2551\u2550]"
)


SLIDES_DEF = [
    {
        "id": 91,
        "num": "91",
        "module": "Charlie R&D Track • charlie.00.01.0021",
        "title": "BFM Charlie: Shape-50 Dial Engine, H8 (5115), Family Modes & 0xD4 Walk Telemetry",
        "desc": "~~Single-watch Model 5010 hidden faces & single-user LAN assumptions~~ [[BLUE:upgraded in isolated Charlie (:8999) without touching immutable Beta (:8899).]]",
        "narration": (
            "Welcome to the BFM Charlie R and D briefing inside Tab 11 on isolated Port 8999. "
            "While production Beta stays completely immutable on Port 8899, Charlie unlocks unlimited 240 by 284 Shape-50 watch faces, "
            "live 0xA7 hardware capability auditing for Veepoo 5010 and H8 Model 5115 watches with strict 0xA1 RX verification, "
            "multi-user household profiles separating Triad, Watch-Only, and Phone-Only fitness members, "
            "and 60-sample-per-hour Walk Mode workout blocks streamed straight into Hour Expand."
        ),
        "card_title": "CHARLIE WORKSTREAMS 1-4 ARCHITECTURE",
        "bullets": [
            [
                "WS-1 Shape-50 Dial Library & Server RCSP",
                "[[BLUE:Stores custom 240x284 bgp_w001 and 172x200 bgp_w000 dials plus 165 Shape-50 cloud themes; driven strictly from BFM Server WebBLE (0000AE00) and PC Bleak fallback with zero Watch BLE on Cell.]]"
            ],
            [
                "WS-2 Universal Veepoo/H8 (5115) & Family Modes",
                "[[BLUE:Decodes 0xA7 Pkgs 1-5 via Analyze Watch, enforces strict 0xA1 RX ACK checks, and isolates multi-user family TRIAD, WATCH_ONLY, and PHONE_ONLY (FITNESS_NON_DIABETIC) data.]]"
            ],
            [
                "WS-3 & WS-4 0xD4 Walk Mode (60/hr) + ROM Reverse Engineering",
                "[[BLUE:Parses 0xD4 1-minute workout blocks into 04-REPORTS HOUR EXPAND and extracts complete NOR flash ROM telemetry over RCSP to verify Shape-50 binary layouts.]]"
            ]
        ],
        "takeaway": "Production Beta (:8899, main/beta-1.0) remains 100% immutable (108/108 SHA-256) while Charlie advances hardware R&D on branch charlie.",
        "right_header": "CHARLIE EMPIRICAL DELTA VS. BETA 0.1.90",
        "right_badge": "CHARLIE • PORT 8999",
        "right_badge_col": "#0066cc",
        "right_html": (
            "<table style='width:100%;border-collapse:collapse;font-size:0.72rem;'>"
            "<thead><tr style='background:#0f172a;color:#f8fafc;text-align:left;'>"
            "<th style='padding:4px 6px;'>Capability</th><th style='padding:4px 6px;'>Production Beta</th><th style='padding:4px 6px;'>Charlie R&amp;D (:8999)</th></tr></thead>"
            "<tbody>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Dial Transport</td><td style='padding:4px 6px;'><del>Shape 4 DOOG only</del></td><td style='padding:4px 6px;color:#0284c7;font-weight:700;'>Shape-50 RCSP (Zero Cell BLE)</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:4px 6px;'>Watch Support</td><td style='padding:4px 6px;'><del>5010 / silent H8 fail</del></td><td style='padding:4px 6px;color:#0284c7;font-weight:700;'>0xA7 Matrix + 0xA1 RX Gate</td></tr>"
            "<tr><td style='padding:4px 6px;'>Users &amp; Walk</td><td style='padding:4px 6px;'><del>Single-user / 12 per hr</del></td><td style='padding:4px 6px;color:#0284c7;font-weight:700;'>Family Modes + 60/hr 0xD4</td></tr>"
            "</tbody></table>"
        ),
        "tab_screenshot": "images/charlie_11watch_dials.png",
        "tab_title": "CHARLIE 11-WATCH • 0xA7 ANALYZE WATCH + 12 HARDWARE CHANNELS",
        "left_visual_html_rel_prefix": None,
        "footer_right": "ISOLATED TREE (PORT 8999) • LOCAL GIT + GITHUB CHARLIE",
    },
    {
        "id": 92,
        "num": "92",
        "module": "Charlie R&D • NOR Flash ROM Dump & Dial Architecture",
        "title": "9-File VEE ROM Dump, Slot 5 vs. Slot 6 & Real-Time Glucose Binding Proof",
        "desc": "Extracted all 9 NOR flash files over active WebBLE RCSP and decoded all 6 stock [[BLUE:.sty]] scene graphs to prove why custom [[BLUE:/WATCH129]] re-bakes live glucose safely.",
        "narration": (
            "Slide 92 details our complete hardware reverse engineering of the VEE Model 5010 JieLi AC701N watch. "
            "Using RCSP opcodes over WebBLE, Charlie dumped all nine flash files including KONE, FONT, SIDEBAR, and six factory watch dials with one hundred percent CRC-16 verification. "
            "Crucially, Charlie strictly separates Slot 5 photo overlays under slash WATCH000 from Slot 6 standalone custom watch binaries under slash WATCH129. "
            "And by decoding every single widget inside all six ROM style trees, we proved that the closed Veepoo firmware only exposes seventeen native variables such as time, heart rate, steps, and battery—never native glucose—meaning BFM re-baking and flashing over RCSP is the exact deterministic engineering solution."
        ),
        "card_title": "ROM EXTRACTION, SLOT ISOLATION & RTOS BINDING MATRIX",
        "bullets": [
            [
                "Complete 9-File NOR Flash Dump (100% CRC-16 Match)",
                "[[BLUE:Read KONE (4.06 MB), FONT (2.09 MB), SIDEBAR (250 KB), and 6 stock dials (WATCH000, WATCH012, WATCH187, WATCH189, WATCH308, WATCH337) over 0000AE00 RCSP.]]"
            ],
            [
                "Slot 5 (/WATCH000 Photo) vs. Slot 6 (/WATCH129 Custom .watch)",
                "[[BLUE:Slot 5 updates photo wallpaper (BGP_W000 172x200 + BGP_W001 240x284) preserving stock layout; Slot 6 flashes a full 7-entry .watch binary to /WATCH129 with dual-layer hand control and HH:MM:SS.]]"
            ],
            [
                "Definitive Real-Time mg/dL Answer (17 Native .sty Variables)",
                "[[BLUE:Only 17 RTOS variables exist (ampm, bat, bat_pre, ble, btn_hr, btn_spt, cal, dist, heart, none, rtc, sprg, step, u_weath, wea_map, weather, week). Zero native glucose binding exists; BFM pushes live mg/dL via RCSP re-bake.]]"
            ]
        ],
        "takeaway": "Separating Slot 5 photo overlays from Slot 6 standalone .watch binaries prevents overwriting factory slots while answering the closed-RTOS glucose question with binary proof.",
        "right_header": "VERIFIED VEE FLASH FILES & SLOT MAPPING",
        "right_badge": "9 FILES • CRC-16 OK",
        "right_badge_col": "#0369a1",
        "right_html": (
            "<table style='width:100%;border-collapse:collapse;font-size:0.70rem;'>"
            "<thead><tr style='background:#0f172a;color:#f8fafc;text-align:left;'>"
            "<th style='padding:3px 6px;'>Flash Path / Slot</th><th style='padding:3px 6px;'>Size / CRC-16</th><th style='padding:3px 6px;'>Engineering Role</th></tr></thead>"
            "<tbody>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:3px 6px;'><code>/WATCH000</code> (Slot 5)</td><td style='padding:3px 6px;'>180,752 B • <code>0xDC75</code></td><td style='padding:3px 6px;'>Photo dial host (<code>BGP_W000</code> + <code>BGP_W001</code>)</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:3px 6px;'><code>/WATCH129</code> (Slot 6)</td><td style='padding:3px 6px;'>Custom <code>.watch</code></td><td style='padding:3px 6px;'>Full custom UI (hands on/off, <code>HH:MM:SS</code>)</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:3px 6px;'><code>KONE</code> + <code>FONT</code> + <code>SIDEBAR</code></td><td style='padding:3px 6px;'>6,398,864 B • Match</td><td style='padding:3px 6px;'>OS assets, system fonts, sidebar tiles</td></tr>"
            "<tr><td style='padding:3px 6px;'><code>WATCH337..WATCH012</code></td><td style='padding:3px 6px;'>5 Factory Dials</td><td style='padding:3px 6px;'>Slots 0–4 immutable; 17 <code>.sty</code> bindings decoded</td></tr>"
            "</tbody></table>"
        ),
        "tab_screenshot": "images/charlie_official_collection.png",
        "tab_title": "CHARLIE DIAL COMPOSER • BFM1/2/3 COLLECTION & 9-FILE ROM DUMP",
        "left_visual_html_rel_prefix": None,
        "footer_right": "VEE AC701N 240x284 • RCSP 0000AE00 PROVEN",
    },
    {
        "id": 93,
        "num": "93",
        "module": "Charlie R&D • Official Watchface Collection",
        "title": "Official BFM1, BFM2 & BFM3 Watchfaces & Unified Perimeter Chronometer",
        "desc": "Three clinical-grade [[BLUE:240x284 Shape-50]] watchfaces seeded into BFM Vault with Pure Zero-Data defaults and 1-click Slot 5 / Slot 6 RCSP deployment.",
        "narration": (
            "Slide 93 showcases the Official BFM Watchface Collection plus our live Unified Perimeter Glucose Ring Chronometer. "
            "BFM1 delivers a crisp Digital Clinical clock with live seconds, battery, Bluetooth signal, blood pressure, heart rate, glucose, and steps, with analog hands suppressed cleanly at both the CSS and pivot layers. "
            "BFM2 introduces the Dark Unified Perimeter Chronometer where an outer glucose ring sweeps smoothly around live physical hands and dedicated heart rate and step pods. "
            "And BFM3 provides an Inverted Clinical White high-contrast outdoor edition—every template honoring Pure Zero-Data honesty until real sensors sync."
        ),
        "card_title": "OFFICIAL COLLECTION & CHRONOMETER ENGINEERING",
        "bullets": [
            [
                "BFM1 Clinical Digital (HH:MM:SS • Dual Hand Suppression)",
                "[[BLUE:10,599 B (240x284) custom .watch with CSS bounds (12000,12000) and off-screen pivots (1000,1000) eliminating unwanted stock hands over digital HH:MM:SS + baked BP/Glu canvas.]]"
            ],
            [
                "BFM2 & BFM3 Unified Perimeter Glucose Ring Chronometers",
                "[[BLUE:Dark Clinical (41,331 B) and Inverted Clinical White (42,214 B) editions combining live analog hands at pivot (120,142) with crisp 12x18 HH:MM, live HR (%03d), and live Steps (%05d).]]"
            ],
            [
                "Pure Zero-Data Honesty + Live SQLite Telemetry Baking",
                "[[BLUE:Chronometer defaults to zero until live watch and metabolic readings hydrate from telemetry.db, supporting 1-click Export PNG and Slot 5 / Slot 6 flashing over WebBLE or Bleak.]]"
            ]
        ],
        "takeaway": "BFM1, BFM2, and BFM3 transform raw clinical metrics into glare-proof, high-contrast wrist displays validated with 7/7 outer and 85/85 .res CRCs.",
        "right_header": "OFFICIAL BFM COLLECTION GALLERY (240x284)",
        "right_badge": "BFM1 • BFM2 • BFM3",
        "right_badge_col": "#0284c7",
        "right_html": (
            "<div style='display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center;'>"
            "<div style='background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;padding:5px;'>"
            "<img src='{IMG_PRE}charlie_bfm1.png' style='width:100%;max-width:96px;border-radius:6px;border:1px solid #94a3b8;display:block;margin:0 auto 4px auto;'/>"
            "<div style='font-family:monospace;font-size:0.68rem;font-weight:800;color:#0f172a;'>BFM1 DIGITAL</div>"
            "<div style='font-size:0.63rem;color:#475569;'>HH:MM:SS • 10,599 B</div></div>"
            "<div style='background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;padding:5px;'>"
            "<img src='{IMG_PRE}charlie_bfm2.png' style='width:100%;max-width:96px;border-radius:6px;border:1px solid #94a3b8;display:block;margin:0 auto 4px auto;'/>"
            "<div style='font-family:monospace;font-size:0.68rem;font-weight:800;color:#0f172a;'>BFM2 CHRONO DARK</div>"
            "<div style='font-size:0.63rem;color:#475569;'>Dark Ring • 41,331 B</div></div>"
            "<div style='background:#f8fafc;border:1px solid #cbd5e1;border-radius:5px;padding:5px;'>"
            "<img src='{IMG_PRE}charlie_bfm3.png' style='width:100%;max-width:96px;border-radius:6px;border:1px solid #94a3b8;display:block;margin:0 auto 4px auto;'/>"
            "<div style='font-family:monospace;font-size:0.68rem;font-weight:800;color:#0f172a;'>BFM3 INVERTED</div>"
            "<div style='font-size:0.63rem;color:#475569;'>White High-Contrast</div></div>"
            "</div>"
        ),
        "tab_screenshot": "images/charlie_chronometer_live.png",
        "tab_title": "UNIFIED PERIMETER GLUCOSE RING CHRONOMETER • LIVE CANVAS",
        "left_visual_html_rel_prefix": None,
        "footer_right": "OFFICIAL BFM COLLECTION • SLOT 5 & SLOT 6 READY",
    },
    {
        "id": 94,
        "num": "94",
        "module": "Charlie R&D • 112p Manual, Doc Suite & GitHub Release",
        "title": "112-Page Watchface Manual, Unified 13-PDF Doc Suite & GitHub Charlie Release",
        "desc": "Standardized every Charlie specification into our Gold-Standard PDF visual language and published [[BLUE:charlie.00.01.0021]] cleanly to both local Git and Internet GitHub.",
        "narration": (
            "And finally on Slide 94, Charlie consolidates all hardware, protocol, and clinical discoveries into an institutional-grade engineering library. "
            "At its centerpiece is our 112-page VEEPOO Watchface Development Manual featuring 16 crisp vector diagrams and an end-to-end Appendix A lab for building BFM1 from raw pixels. "
            "Every companion specification—twelve manuals, requirements docs, BLE references, and clinician monographs—now renders in the exact same clinical typography alongside updated Charlie and Root READMEs. "
            "Full trajectory logs and Charlie commits are now synced across both local origin and Internet GitHub while Beta stays 108 of 108 files untouched."
        ),
        "card_title": "INSTITUTIONAL DOC SUITE & DUAL-REMOTE CHECK-IN",
        "bullets": [
            [
                "112-Page VEEPOO Watchface Development Manual",
                "[[BLUE:16 inline vector SVGs, byte-accurate 7-entry container math, PackBits RU30 compression analysis, 85-sprite table, Row 33 live traces, and complete BFM1 Appendix A build lab.]]"
            ],
            [
                "13 Unified Gold-Standard PDF Specifications & Both READMEs",
                "[[BLUE:Updated all 12 companion Markdown and HTML specs into unified clinical PDF formatting, created Charlie/README.md, and added a Charlie R&D showcase to root README.md.]]"
            ],
            [
                "Dual-Remote GitHub Check-in & 108/108 Beta Immutability",
                "[[BLUE:Archived .jsonl trajectories in session_logs/, tagged charlie.00.01.0021 on local origin and github/charlie, and verified 6/6 strict_gate_charlie.py + 0 Playwright console errors.]]"
            ]
        ],
        "takeaway": "Complete documentation parity, clean GitHub charlie branch publishing, and zero impact to Production Beta establish an auditable foundation for continued wearable R&D.",
        "right_header": "CHARLIE.00.01.0021 RELEASE VERIFICATION MATRIX",
        "right_badge": "13 PDFs • GITHUB CHARLIE",
        "right_badge_col": "#15803d",
        "right_html": (
            "<table style='width:100%;border-collapse:collapse;font-size:0.70rem;'>"
            "<thead><tr style='background:#0f172a;color:#f8fafc;text-align:left;'>"
            "<th style='padding:3px 6px;'>Deliverable / Gate</th><th style='padding:3px 6px;'>Scope</th><th style='padding:3px 6px;'>Verified Status</th></tr></thead>"
            "<tbody>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:3px 6px;'>Watchface Manual PDF</td><td style='padding:3px 6px;'>16 SVGs + App A BFM1</td><td style='padding:3px 6px;color:#15803d;font-weight:700;'>112 Pages • 2.79 MB</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:3px 6px;'>Companion Gold PDFs</td><td style='padding:3px 6px;'>12 Specs + CMO Guide</td><td style='padding:3px 6px;color:#15803d;font-weight:700;'>100% Unified Theme</td></tr>"
            "<tr style='border-bottom:1px solid #e2e8f0;'><td style='padding:3px 6px;'>Presentation Deck</td><td style='padding:3px 6px;'>Slides 01–94 + Natasha MP3</td><td style='padding:3px 6px;color:#0284c7;font-weight:700;'>94/94 • Zero Box-Art</td></tr>"
            "<tr><td style='padding:3px 6px;'>Beta Lock &amp; Git Remotes</td><td style='padding:3px 6px;'>origin + github (charlie/main)</td><td style='padding:3px 6px;color:#15803d;font-weight:700;'>108/108 Immutable</td></tr>"
            "</tbody></table>"
        ),
        "tab_screenshot": "images/charlie_11watch_dials.png",
        "tab_title": "BFM CHARLIE RELEASE charlie.00.01.0021 • PORT 8999 VERIFIED",
        "left_visual_html_rel_prefix": None,
        "footer_right": "THE AUTHOR & GOOGLE GEMINI AI • charlie.00.01.0021",
    },
]


def _fmt_inline_tokens(txt: str) -> str:
    esc = html.escape(txt, quote=False)
    esc = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", esc)
    esc = re.sub(r"\[\[BLUE:(.*?)\]\]", r'<span style="color:#0284c7;font-weight:700;">\1</span>', esc)
    return esc


def render_standalone_slide(s: dict, img_prefix: str, total_slides: int) -> str:
    img_src = s["tab_screenshot"].replace("images/", img_prefix)
    right_html = s["right_html"].replace("{IMG_PRE}", img_prefix)
    desc_html = _fmt_inline_tokens(s["desc"])

    bullets_html = []
    for idx, (bhead, bbody) in enumerate(s["bullets"]):
        bullets_html.append(
            f'<div class="bullet-item bullet-item-{idx}" data-idx="{idx}">'
            f'<strong style="color:#0284c7;">{html.escape(bhead)}:</strong> '
            f'{_fmt_inline_tokens(bbody)}</div>'
        )
    bullets_block = "\n          ".join(bullets_html)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Slide {s["num"]}: {html.escape(s["title"])}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 100%; height: 100vh; overflow: hidden; background: #f8fafc; color: #0f172a;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }}
    .slide-container {{ width: 100%; height: 100vh; padding: 12px 18px; display: flex; flex-direction: column; background: #f8fafc; }}
    .slide-header {{ border-bottom: 2px solid #cbd5e1; padding-bottom: 6px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: flex-end; flex-shrink: 0; }}
    .module-badge {{ display: inline-block; background: #e0f2fe; border: 1px solid #0284c7; color: #0369a1; font-size: 0.65rem; font-weight: 800; padding: 2px 7px; border-radius: 3px; text-transform: uppercase; letter-spacing: 0.05em; font-family: monospace; margin-bottom: 3px; }}
    .slide-title {{ font-size: 1.24rem; font-weight: 800; color: #0f172a; line-height: 1.15; }}
    .slide-desc {{ font-size: 0.78rem; color: #475569; margin-top: 2px; font-weight: 500; }}
    .slide-num-badge {{ font-family: monospace; font-size: 0.78rem; font-weight: 800; color: #0284c7; background: #ffffff; border: 1px solid #cbd5e1; padding: 3px 9px; border-radius: 4px; flex-shrink: 0; }}
    .grid-2col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; flex: 1; min-height: 0; overflow: hidden; }}
    .left-screenshot-card {{ background: #ffffff; border: 1.5px solid #cbd5e1; border-radius: 6px; padding: 8px; display: flex; flex-direction: column; min-height: 0; overflow: hidden; }}
    .left-screenshot-header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1.5px solid #e2e8f0; padding-bottom: 5px; margin-bottom: 6px; flex-shrink: 0; }}
    .left-screenshot-viewport {{ flex: 1; overflow-y: auto; border: 1px solid #e2e8f0; border-radius: 4px; background: #ffffff; }}
    .right-column {{ display: flex; flex-direction: column; gap: 8px; min-height: 0; overflow: hidden; }}
    .content-card {{ background: #ffffff; border: 1.5px solid #cbd5e1; border-radius: 6px; padding: 9px 13px; display: flex; flex-direction: column; gap: 5px; flex: 1; overflow-y: auto; }}
    .bullet-item {{ border-left: 4px solid transparent; border-radius: 4px; padding: 5px 8px; font-size: 0.76rem; line-height: 1.35; color: #1e293b; background: #f8fafc; transition: background 0.25s ease, border-left-color 0.25s ease; }}
    .visual-card {{ background: #ffffff; border: 1.5px solid #cbd5e1; border-radius: 6px; padding: 8px 12px; flex-shrink: 0; max-height: 46%; overflow-y: auto; }}
    .card-header-strip {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1.5px solid #e2e8f0; padding-bottom: 4px; margin-bottom: 5px; font-family: monospace; font-size: 0.70rem; font-weight: 800; color: #0284c7; }}
    .slide-footer {{ border-top: 1px solid #cbd5e1; padding-top: 4px; margin-top: 6px; display: flex; justify-content: space-between; font-family: monospace; font-size: 0.67rem; color: #64748b; font-weight: 600; flex-shrink: 0; }}
  </style>
</head>
<body>
  <div class="slide-container">
    <div class="slide-header">
      <div>
        <div class="module-badge">{html.escape(s["module"])}</div>
        <div class="slide-title">{html.escape(s["title"])}</div>
        <div class="slide-desc">{desc_html}</div>
      </div>
      <div class="slide-num-badge">SLIDE {s["num"]} / {total_slides}</div>
    </div>

    <div class="grid-2col">
      <div class="left-screenshot-card">
        <div class="left-screenshot-header">
          <span style="font-family: monospace; font-size: 0.69rem; color: #0284c7; font-weight: 800;">{html.escape(s["tab_title"])}</span>
          <span style="background: #0284c7; color: #ffffff; font-size: 0.59rem; font-weight: 800; padding: 2px 6px; border-radius: 3px; font-family: monospace;">PORT 8999 LIVE</span>
        </div>
        <div class="left-screenshot-viewport">
          <img src="{html.escape(img_src)}" alt="{html.escape(s["title"])}" style="width:100%;height:auto;display:block;">
        </div>
      </div>

      <div class="right-column">
        <div class="content-card">
          <div class="card-header-strip">
            <span>{html.escape(s["card_title"])}</span>
            <span style="color: #0284c7;">PORT 8999 &bull; CHARLIE.00.01.0021</span>
          </div>
          {bullets_block}
          <div style="background: #eff6ff; border-left: 4px solid #0284c7; padding: 6px 10px; border-radius: 4px; font-size: 0.74rem; color: #1e3a8a; margin-top: auto; flex-shrink: 0;">
            <strong>Key Takeaway:</strong> {html.escape(s["takeaway"])}
          </div>
        </div>

        <div class="visual-card">
          <div class="card-header-strip">
            <span>{html.escape(s["right_header"])}</span>
            <span style="background: {s["right_badge_col"]}; color: #ffffff; font-size: 0.57rem; padding: 2px 6px; border-radius: 3px;">{html.escape(s["right_badge"])}</span>
          </div>
          {right_html}
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>BFM BIOMETRIC FUNCTION MONITOR &bull; CHARLIE R&amp;D &bull; POWERED BY GOOGLE GEMINI AI</div>
      <div>{html.escape(s["footer_right"])}</div>
    </div>
  </div>
  <script>
    (function() {{
      let curL = 0, tgtL = 0, curR = 0, tgtR = 0;
      const vp = document.querySelector('.left-screenshot-viewport');
      const vc = document.querySelector('.visual-card');
      const bullets = document.querySelectorAll('.bullet-item');
      window.addEventListener('message', (ev) => {{
        const d = ev.data;
        if (!d || d.type !== 'bfmSync') return;
        bullets.forEach((b, idx) => {{
          if (idx === d.activeIdx) {{
            b.style.background = '#e0f2fe';
            b.style.borderLeft = '4px solid #0284c7';
            b.style.color = '#0369a1';
          }} else {{
            b.style.background = '#f8fafc';
            b.style.borderLeft = '4px solid transparent';
            b.style.color = '#1e293b';
          }}
        }});
        if (d.isSteady) {{ tgtL = 0; tgtR = 0; }}
        else {{
          if (vp && vp.scrollHeight > vp.clientHeight) tgtL = (d.targetPct || 0) * (vp.scrollHeight - vp.clientHeight);
          if (vc && vc.scrollHeight > vc.clientHeight) tgtR = (d.rightPct || 0) * (vc.scrollHeight - vc.clientHeight);
        }}
      }});
      document.addEventListener('keydown', (e) => {{
        if (['Space', 'ArrowRight', 'ArrowLeft'].includes(e.code) && window.parent && window.parent !== window) {{
          e.preventDefault();
          window.parent.postMessage({{ type: 'bfmKey', code: e.code }}, '*');
        }}
      }});
      function tick() {{
        if (vp && vp.scrollHeight > vp.clientHeight) {{ curL += (tgtL - curL) * 0.12; if (Math.abs(vp.scrollTop - curL) > 0.4) vp.scrollTop = curL; }}
        if (vc && vc.scrollHeight > vc.clientHeight) {{ curR += (tgtR - curR) * 0.12; if (Math.abs(vc.scrollTop - curR) > 0.4) vc.scrollTop = curR; }}
        requestAnimationFrame(tick);
      }}
      requestAnimationFrame(tick);
    }})();
  </script>
</body>
</html>
"""


def update_preview_html():
    p = PRES_DIR / "preview.html"
    txt = p.read_text(encoding="utf-8")
    txt = txt.replace(
        "<title>BFM Biometric Function Monitor - 90-Slide User & Physician Overview</title>",
        "<title>BFM Biometric Function Monitor - 94-Slide User & Physician Overview (Charlie)</title>",
    )
    txt = txt.replace(
        '<span style="color:#0066cc;">91-SLIDE (CHARLIE)</span>',
        '<span style="color:#0066cc;">94-SLIDE (CHARLIE)</span>',
    )
    txt = txt.replace(">01 / 91</span>", ">01 / 94</span>")

    m = re.search(r"const slides = (\[.*?\]);\s*\n", txt, re.S)
    if not m:
        raise RuntimeError("Could not locate const slides = [...] in preview.html")
    arr = json.loads(m.group(1))
    # Keep slides 1..90 untouched, replace 91 and append 92..94 idempotently
    base = [row for row in arr if int(row["id"]) <= 90]
    for s in SLIDES_DEF:
        entry = {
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
            "right_html": s["right_html"].replace("{IMG_PRE}", "images/"),
            "tab_screenshot": s["tab_screenshot"],
            "tab_title": s["tab_title"],
            "no_scroll": True,
            "scroll_stops": [0.0, 0.0, 0.0],
            "step_focus": [
                {"bullet": i, "focus_desc": b[0], "scroll_pct": 0.0}
                for i, b in enumerate(s["bullets"])
            ],
        }
        base.append(entry)
    assert len(base) == 94, f"Expected 94 slides, got {len(base)}"
    new_json = json.dumps(base, indent=2, ensure_ascii=False)
    txt = txt[:m.start(1)] + new_json + txt[m.end(1):]
    if BOX_CHARS_RE.search(txt):
        raise ValueError("Forbidden box-art detected in preview.html")
    p.write_text(txt, encoding="utf-8")
    print(f"[OK] Updated preview.html -> {len(base)} slides")


def update_transcript_and_qa():
    # Update TRANSCRIPT.md cleanly (keep up to Slide 90, write clean Slides 91-94)
    tp = PRES_DIR / "TRANSCRIPT.md"
    t_txt = tp.read_text(encoding="utf-8")
    idx91 = t_txt.find("## Slide 91:")
    if idx91 >= 0:
        t_txt = t_txt[:idx91].rstrip()
    t_txt = re.sub(r"Slides:\*\*\s*\d+\s*slides", "Slides:** 94 slides", t_txt)
    t_chunks = [t_txt, ""]
    for s in SLIDES_DEF:
        t_chunks.append(f"## Slide {s['num']}: {s['title']}\n")
        t_chunks.append(f"- **Section:** {s['module']}")
        t_chunks.append(f"- **Visual:** `{s['tab_screenshot']}` (`{s['tab_title']}`)")
        t_chunks.append(f"- **Key Takeaway:** {s['takeaway']}\n")
        t_chunks.append(f"> {s['narration']}\n")
    t_out = "\n".join(t_chunks)
    if BOX_CHARS_RE.search(t_out):
        raise ValueError("Forbidden box-art in TRANSCRIPT.md")
    tp.write_text(t_out, encoding="utf-8")

    qp = PRES_DIR / "NARRATION_QA.md"
    q_txt = qp.read_text(encoding="utf-8")
    idx91q = q_txt.find("### Slide 91 ")
    if idx91q >= 0:
        q_txt = q_txt[:idx91q].rstrip()
    q_chunks = [q_txt, ""]
    for s in SLIDES_DEF:
        q_chunks.append(f"### Slide {s['num']} — {s['module']} | {s['title']}\n")
        q_chunks.append(s["narration"] + "\n")
    q_out = "\n".join(q_chunks)
    if BOX_CHARS_RE.search(q_out):
        raise ValueError("Forbidden box-art in NARRATION_QA.md")
    qp.write_text(q_out, encoding="utf-8")
    print("[OK] Updated TRANSCRIPT.md and NARRATION_QA.md for Slides 91-94")


async def synth_audio():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    for s in SLIDES_DEF:
        out_mp3 = AUDIO_DIR / f"slide_{s['num']}.mp3"
        comm = edge_tts.Communicate(s["narration"], VOICE)
        await comm.save(str(out_mp3))
        print(f"[AUDIO OK] {out_mp3.name} ({out_mp3.stat().st_size:,} B)")


def main():
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    for s in SLIDES_DEF:
        # Canonical iframe slide under presentation/slides/ (uses ../images/)
        iframe_html = render_standalone_slide(s, "../images/", 94)
        (SLIDES_DIR / f"slide_{s['num']}.html").write_text(iframe_html, encoding="utf-8")
        # Top-level presentation/ mirror (uses images/)
        top_html = render_standalone_slide(s, "images/", 94)
        (PRES_DIR / f"slide_{s['num']}.html").write_text(top_html, encoding="utf-8")
        print(f"[SLIDE OK] slide_{s['num']}.html + slides/slide_{s['num']}.html")

    update_preview_html()
    update_transcript_and_qa()
    asyncio.run(synth_audio())


if __name__ == "__main__":
    main()
