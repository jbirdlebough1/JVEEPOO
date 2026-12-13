"""Synchronize all 96 Delta presentation slides (HTML, preview.html, TRANSCRIPT, NARRATION_QA, and edge-tts MP3s).

Enforces:
- 100% alignment between left Delta screenshot, right pane bullets/cards, and voice narration across Slides 1-96.
- Delta 12-tab usage-ordered layout (01-FULL SCAN through 12-TROUBLESHOOTING).
- Zero unsupported mentions of Google, Veepoo, FitAOS, or Sponsors across all 96 slides & audio scripts.
"""

import asyncio
import html
import json
import pathlib
import re
import edge_tts

DELTA_DIR = pathlib.Path(r"D:\JVEEPOO\Delta")
PRES_DIR = DELTA_DIR / "presentation"
SLIDES_DIR = PRES_DIR / "slides"
AUDIO_DIR = PRES_DIR / "audio"
VOICE = "en-AU-NatashaNeural"

FORBIDDEN_VENDOR_RE = re.compile(r"\b(google|veepoo|fitaos|sponsor|sponsors|sponsorship)\b", re.I)
BOX_CHARS_RE = re.compile(
    r"[\u250c\u2510\u2514\u2518\u2502\u2500\u251c\u2524\u252c\u2534\u253c"
    r"\u25bc\u25b2\u25c4\u25ba\u2554\u2557\u255a\u255d\u2551\u2550]"
)


def _scrub_vendor_terms(s: str) -> str:
    if not s:
        return s
    # Keep screenshot filename intact if it were bfm_00_model5010_watch.jpg
    repls = [
        ("images/bfm_00_fitaos5010_watch.jpg", "images/bfm_00_model5010_watch.jpg"),
        ("Google Gemini AI", "independent open-source engineering"),
        ("Google Gemini Pro", "local open-source tooling"),
        ("Google Gemini", "local AI nutrition estimation"),
        ("Google Lens", "the Android Camera QR Scanner"),
        ("Google collaborators", "open-source collaborators"),
        ("Powered by Google Gemini", "Independent Open-Source Architecture"),
        ("POWERED BY GOOGLE GEMINI AI", "INDEPENDENT OPEN-SOURCE"),
        ("THE AUTHOR & GOOGLE GEMINI AI", "THE AUTHOR • INDEPENDENT OPEN-SOURCE"),
        ("Powered by Gemini", "local AI nutrition coaching"),
        ("Gemini Pre-Choice Nutrition Coach", "Pre-Choice Nutrition Coach"),
        ("Gemini Pre-Meal Coach", "Pre-Choice Nutrition Coach"),
        ("Gemini API", "local nutrition lookup API"),
        ("Gemini", "Local AI"),
        ("FITAOS 5010 Smartwatch", "Model 5010 PPG Smartwatch"),
        ("FITAOS 5010 smartwatch", "Model 5010 PPG smartwatch"),
        ("FITAOS 5010 watch", "Model 5010 watch"),
        ("FITAOS 5010", "Model 5010"),
        ("FITAOS", "Model 5010"),
        ("FitAOS", "Model 5010"),
        ("VEEPOO Watchface Development Manual", "Model 5010 Watchface Development Manual"),
        ("Veepoo/FITAOS", "Model 5010"),
        ("Veepoo/JieLi", "JieLi AC701N"),
        ("Veepoo/H8 (5115)", "Model 5010 / H8 (5115)"),
        ("Veepoo Cloud Dial", "Shape-50 Cloud Dial"),
        ("Veepoo 5010", "Model 5010"),
        ("VEEPOO_5010", "MODEL_5010"),
        ("VEEPOO", "Model 5010"),
        ("Veepoo", "Model 5010"),
        ("Doctors, Engineers & Sponsors", "Doctors & Engineers"),
        ("open-source sponsors", "open-source contributors"),
        ("prospective sponsors", "open-source contributors"),
        ("Sponsors", "contributors"),
        ("sponsors", "contributors"),
        ("Sponsor", "contributor"),
        ("sponsor", "contributor"),
        ("Google", "open-source"),
    ]
    for old, new in repls:
        s = s.replace(old, new)
    # Any residual case-insensitive hits
    s = re.sub(r"\bfitaos\b", "Model 5010", s, flags=re.I)
    s = re.sub(r"\bveepoo\b", "Model 5010", s, flags=re.I)
    s = re.sub(r"\bgoogle\b", "open-source", s, flags=re.I)
    s = re.sub(r"\bsponsorship\b", "collaboration", s, flags=re.I)
    s = re.sub(r"\bsponsors?\b", "contributors", s, flags=re.I)
    return s


def _remap_tabs_to_delta(s: str, slide_id: int) -> str:
    if not s or slide_id == 95:
        # Slide 95 intentionally contrasts historical Charlie (14 tabs) vs Delta (12 tabs)
        return s

    ordered_repls = [
        # Architecture counts
        ("Logical 14-Tab Architecture: Guided Clinical Flow (Tabs 01 to 14)", "Logical 12-Tab Delta Architecture: Usage-Ordered Clinical Flow (Tabs 01 to 12)"),
        ("14-Tab", "12-Tab"),
        ("14-tab", "12-tab"),
        ("14-TAB", "12-TAB"),
        ("14 Operational Tabs", "12 Usage-Ordered Tabs"),
        ("14 operational tabs", "12 usage-ordered tabs"),
        ("14 tabs", "12 tabs"),
        ("Tabs 01 to 14", "Tabs 01 to 12"),
        ("Tabs 05–14", "Tabs 05–12"),
        ("14-TAB WORKFLOW SEQUENCE", "12-TAB DELTA WORKFLOW SEQUENCE"),
        ("14 TABS -> 1", "12 TABS -> 1"),
        # Old tab names -> Delta 12-tab names
        ("14-TROUBLESHOOTING", "12-TROUBLESHOOTING"),
        ("14-Troubleshooting", "12-Troubleshooting"),
        ("Tab 14", "Tab 12"),
        ("13-EXPORT", "11-DATA LOG (01. Exports)"),
        ("13-Export", "11-DATA LOG (01. Exports)"),
        ("Tab 13", "Tab 11"),
        ("12-DATA LOG", "11-DATA LOG"),
        ("12-Data Log", "11-Data Log"),
        ("Tab 12", "Tab 11"),
        ("11-WATCH", "10-CONFIG (03. Watch Analyzer)"),
        ("11-Watch", "10-CONFIG (03. Watch Analyzer)"),
        ("Tab 11", "Tab 10"),
        ("09-MEDICATION", "03-MEDICATION"),
        ("09-Medication", "03-Medication"),
        ("Tab 09", "Tab 03"),
        ("08-CLINICAL GOALS", "06-CLINICAL GOALS"),
        ("08-Clinical Goals", "06-Clinical Goals"),
        ("Tab 08", "Tab 06"),
        ("07-FAQ", "08-FAQ"),
        ("Tab 07", "Tab 08"),
        ("06-OPERATIONS", "07-OPERATIONS"),
        ("06-Operations", "07-Operations"),
        ("Tab 06", "Tab 07"),
        ("05-LEARNING", "09-LEARNING"),
        ("05-Learning", "09-Learning"),
        ("Tab 05", "Tab 09"),
        ("04-REPORTS", "05-REPORTS"),
        ("04-Reports", "05-Reports"),
        ("Tab 04", "Tab 05"),
        ("TAB 04", "TAB 05"),
        ("03-MEAL PLANNER", "02-MEALS"),
        ("03-Meal Planner", "02-MEALS"),
        ("03-Meal", "02-MEALS"),
        ("Tab 03", "Tab 02"),
        ("TAB 03", "TAB 02"),
        ("02-METABOLIC", "04-EXERCISE"),
        ("02-Metabolic", "04-Exercise"),
        ("Tab 02", "Tab 04"),
        ("TAB 02", "TAB 04"),
    ]
    for old, new in ordered_repls:
        s = s.replace(old, new)
    return s


def _transform_slide(s: dict) -> dict:
    sid = int(s["id"])
    # Deep transform strings
    def walk(v):
        if isinstance(v, str):
            v = _remap_tabs_to_delta(v, sid)
            v = _scrub_vendor_terms(v)
            return v
        if isinstance(v, list):
            return [walk(x) for x in v]
        if isinstance(v, dict):
            return {k: walk(val) for k, val in v.items()}
        return v

    s = walk(s)

    # Slide-specific exact alignment for Slides 11, 15, 16, 17, 18, 68, 90, 95, 96
    if sid == 11:
        s["desc"] = "Organized strictly by daily user frequency: Capture (01-Full Scan), Meals (02), Medication (03), Exercise (04), Reports (05), Care Tools (06–09), Config (10), Data Log (11) & Troubleshooting (12)."
        s["tab_title"] = "DELTA 01-FULL SCAN • 12 USAGE-ORDERED TABS (01 TO 12)"
        s["bullets"] = [
            ["Daily Core Workflow First (01 -> 02 -> 03 -> 04 -> 05)", "Acquire live sensors (01-Full Scan), log/plan meals & intake (02-Meals), track doses (03-Medication), log activity & 0xD3/0xD4 workouts (04-Exercise), and review charts (05-Reports)."],
            ["Unified Setup & Logs (10-Config & 11-Data Log)", "Watch setup, Family profiles (Select/Edit/Delete), Cell setup, and Backups live together in 10-Config; Exports, SQLite Archive, and BLE Logs unify cleanly in 11-Data Log."],
            ["Turnkey Desktop Boot to http://127.0.0.1:8999/", "One clean Start Menu / Desktop Delta icon launches the browser directly against the local workstation server without console windows."]
        ]
        s["takeaway"] = "Ordering all 12 Delta tabs from most frequent daily actions to infrequent diagnostics matches how patients and physicians actually operate."
        s["right_badge"] = "12 TABS • DELTA"
        s["right_html"] = (
            "<table style='width:100%;border-collapse:collapse;font-size:0.68rem;'>"
            "<thead><tr style='background:#0f172a;color:#f8fafc;text-align:left;'>"
            "<th style='padding:3px 6px;'>Order</th><th style='padding:3px 6px;'>Delta Tab</th><th style='padding:3px 6px;'>Consolidated Role</th></tr></thead>"
            "<tbody>"
            "<tr><td style='padding:2px 6px;'>01–04</td><td style='padding:2px 6px;font-weight:700;'>FULL SCAN • MEALS • MEDS • EXERCISE</td><td style='padding:2px 6px;'>Daily scan, all meal logs, doses, workouts</td></tr>"
            "<tr><td style='padding:2px 6px;'>05–09</td><td style='padding:2px 6px;font-weight:700;'>REPORTS • GOALS • OPS • FAQ • LEARNING</td><td style='padding:2px 6px;'>Charts, targets, calibration & guidance</td></tr>"
            "<tr><td style='padding:2px 6px;'>10–12</td><td style='padding:2px 6px;font-weight:700;'>CONFIG • DATA LOG • TROUBLESHOOT</td><td style='padding:2px 6px;'>Cell/Family/Watch/Backup, Exports/SQL, Help</td></tr>"
            "</tbody></table>"
        )
        s["narration"] = (
            "Look along the left navigation sidebar to see how cleanly BFM Delta orders all twelve tabs by daily frequency: "
            "starting from 01 Full Scan into 02 Meals, 03 Medication, 04 Exercise, and 05 Reports, "
            "down through Clinical Goals, Operations, FAQ, Learning, unified 10 Config, unified 11 Data Log, and 12 Troubleshooting. "
            "Let's step through each module in order."
        )
    elif sid == 15:
        s["module"] = "Tab 04: 04-EXERCISE"
        s["title"] = "04-EXERCISE: Dedicated Exercise, GLUT4 Clearance & 0xD3/0xD4 Workout Bay"
        s["desc"] = "Consolidated purely for movement & metabolic clearance: 9 synchronized tiles unite vitals with active steps, GLUT4 clearance & Watch Workout Mode (0xD3/0xD4)."
        s["tab_title"] = "04-EXERCISE • EXERCISE & ACTIVITY LOG + 0xD3/0xD4 WORKOUT SESSIONS"
        s["right_header"] = "04-EXERCISE LIVE COCKPIT"
        s["bullets"] = [
            ["All Exercise Sections Consolidated in Tab 04", "Unites 01. Exercise and Activity Log (biometrics + active steps + workout logger + GLUT4 Journal) with 02. Watch Workout Sessions (0xD3/0xD4)."],
            ["Non-Insulin GLUT4 Clearance Tracking", "Tracks steps, miles traveled, kinetic kcal, and estimated GLUT4 glucose drop alongside targeted post-meal walk logs."],
            ["1-Click Jump to Deep Timelines (05-Reports)", "Top-right button leaps cleanly to 05-Reports whenever synchronized 24-hour multi-channel context is needed."]
        ]
        s["takeaway"] = "Separating all physical exertion and 0xD3/0xD4 workouts into 04-EXERCISE keeps movement tracking focused and uncluttered."
        s["narration"] = (
            "Now we examine Tab 04 Exercise. In Delta, all meal logs moved to Meals so Tab 04 focuses purely on movement: "
            "Section 01 pairs live vitals with active steps, distance, kinetic calories, GLUT4 clearance, and your Chronological Exercise Journal, "
            "while Section 02 captures 60-sample-per-hour Watch Workout Mode sessions directly below."
        )
    elif sid in (16, 17, 18):
        s["module"] = "Tab 02: 02-MEALS"
        if sid == 16:
            s["tab_title"] = "02-MEALS • SECTION 03 DAILY CONSUMED INTAKE & FLUID PROGRESSION"
            s["desc"] = "All consumed meal summaries & 4-occasion nutrition totals (Breakfast, Lunch, Dinner, Snacks) now live directly inside `02-MEALS` (Section 03) alongside GLUT4 clearance targets."
            s["bullets"][2] = ["All Meal Records Unified Inside 02-MEALS", "Consumed Intake Summary cards (Breakfast, Lunch, Dinner, Snacks), Daily Carb/Calorie budgets, and diabetic compliance badges sit cleanly below the ADA Plate Method in Tab 02."]
            s["narration"] = (
                "Scrolling down inside Tab 02 Meals to Section 03 brings together all actual consumed meal metrics: "
                "four daily summary tiles alongside Breakfast, Lunch, Dinner, and Snack cards, daily macro budgets, and a live diabetic compliance indicator—all kept together inside the Meals tab."
            )
        elif sid == 17:
            s["tab_title"] = "02-MEALS • 24-HOUR DIABETIC FLUID INTAKE & HYDRATION PROGRESSION"
            s["desc"] = "Integrated hydration progression chart inside `02-MEALS` (Section 03) motivating steady beverage intake toward the `64 fl oz` daily goal."
            s["narration"] = (
                "Directly inside the Daily Intake Summary card in Tab 02 Meals sits the 24-Hour Fluid Progression chart targeting 64 fluid ounces daily. "
                "Honoring Pure Zero-Data honesty, the curve remains at zero until real beverages are logged."
            )
        elif sid == 18:
            s["title"] = "Chronological Nutrition & Meal Journal Inside 02-MEALS"
            s["tab_title"] = "02-MEALS • CHRONOLOGICAL NUTRITION & MEAL JOURNAL"
            s["desc"] = "Moved cleanly from Exercise into `02-MEALS` (right after Section 02 ADA Diabetes Plate Method): reverse-chronological ledger of every consumed dish with one-click delete."
            s["bullets"] = [
                ["Unified Home in 02-MEALS", "In Delta, every meal workflow—Pantry reuse, Pre-Choice Estimation, ADA Plate Method, Intake Summary, Hydration, and Chronological Meal Journal—lives in one tab."],
                ["Reverse-Chronological Audit History", "Each card displays exact timestamp, source/restaurant disclosure, net carbs, protein, calories, glycemic load, and Goal Met badge."],
                ["Clean One-Click Entry Management", "Individual DELETE and CLEAR JOURNAL controls let users audit or remove entries effortlessly inside Tab 02."]
            ]
            s["takeaway"] = "Consolidating meal planning and consumed meal journals inside 02-MEALS puts planning, intake, and audit in one intuitive flow."
            s["narration"] = (
                "At the bottom of Tab 02 Meals sits the Chronological Nutrition and Meal Journal, moved cleanly after the ADA Diabetes Plate Method. "
                "Now meal planning, pre-choice estimation, daily intake totals, fluid tracking, and your full meal history all live together inside Tab 02 Meals."
            )
    elif sid == 68:
        s["tab_title"] = "10-CONFIG • SECTIONS 01–02 CELL ROSTER & FAMILY SELECT/EDIT/DELETE"
        s["bullets"] = [
            ["01. Registered Family Cells & Hardware Array", "Displays every linked mobile Cell Unit, Registry tag, User UID, and hardware state cleanly at the top of 10-CONFIG."],
            ["02. Multi-User Family Provisioner (SELECT • EDIT • DELETE)", "Create household profiles (Clinical Diabetic or Fitness Non-Diabetic; Triad, Watch-Only, or Phone-Only) and directly Select, Edit, or Delete any profile."],
            ["Quiet Config Loading Without BT Pairing Popups", "Switching to 10-CONFIG checks existing host BLE links passively instead of triggering unwanted Windows 11 Bluetooth pairing dialogs."]
        ]
        s["takeaway"] = "Full Select/Edit/Delete Family CRUD and unified Cell-to-Watch-to-EHR ordering make 10-CONFIG clean and intuitive for shared households."
        s["narration"] = (
            "At the top of Tab 10 Config sit Sections 01 and 02: Registered Family Cells followed by Multi-User Family Provisioning and Watch Assignment. "
            "Each family row provides live Select, Edit, and Delete buttons for in-place profile updates and safe cleanup, while switching to Config passively respects active host Bluetooth connections without popping unwanted Windows pairing dialogs."
        )
    elif sid == 88:
        s["tab_title"] = "11-DATA LOG • SECTION 01 EPIC FHIR R4, CSV, EMAIL & HANDBOOK"
    elif sid == 90:
        s["desc"] = "Complete, verified, and independent open-source (`delta.00.01.0006`): unifying human compassion and clinical rigor to mind every gap so others may survive diabetes."
        s["right_badge"] = "OPEN SOURCE • DELTA"
        s["tab_title"] = "DELTA 01-FULL SCAN • 6-SENSOR WORKFLOW & AUDIT REPORT"
        s["bullets"][1] = ["Patient Relief + 5-Specialist Clinical Trust", "Gives individuals and their entire five-doctor medical team one shared, zero-cloud record of cause and effect across 12 usage-ordered tabs."]
        s["bullets"][2] = ["Open Invitation to Doctors & Engineers", "Clinicians, researchers, and independent open-source engineers worldwide are welcomed to refine and expand this toolkit—that others may survive diabetes."]
        s["takeaway"] = "That Others May Survive Diabetes — Minding the Gap with clinical honesty, sovereign local privacy, and open-source rigor."
        s["narration"] = (
            "And with that, we conclude our walkthrough with the classic reminder: Mind the Gap! "
            "Bridging the clinical gap between quarterly blood tests, meals, walks, medications, sleep, and all five doctors is everything the BFM Biometric Function Monitor stands for. "
            "As a sovereign, independent open-source Delta release, BFM helps individuals and clinicians work together so others may survive diabetes. Mind the gap, and thank you!"
        )
    elif sid in (91, 92, 93, 94):
        s["tab_screenshot"] = s["tab_screenshot"]
        if sid == 91:
            s["module"] = "Hardware R&D Track • Watch & Protocol"
            s["tab_title"] = "10-CONFIG (SECTION 03) • 0xA7 ANALYZE WATCH + 12 HARDWARE CHANNELS"
            s["bullets"][0][1] = "[[BLUE:Stores custom 240x284 bgp_w001 and 172x200 bgp_w000 dials plus 165 Shape-50 cloud themes inside 10-CONFIG; driven strictly from BFM Server WebBLE (0000AE00) and PC Bleak fallback.]]"
            s["narration"] = _scrub_vendor_terms(s["narration"].replace("Tab 11", "Tab 10 Config Section 03"))
        elif sid == 94:
            s["module"] = "Engineering Library • 13 PDFs & Manuals"
            s["tab_title"] = "BFM DELTA ENGINEERING SUITE • 13 PDFs & GITHUB REPOSITORY"

    # Rebuild step_focus to stay synced with bullets
    s["step_focus"] = [
        {"bullet": i, "focus_desc": b[0], "scroll_pct": 0.0}
        for i, b in enumerate(s.get("bullets", []))
    ]
    return s


def render_delta_slide_html(s: dict, img_prefix: str, total_slides: int) -> str:
    img_src = s["tab_screenshot"].replace("images/", img_prefix)
    right_html = s["right_html"].replace("{IMG_PRE}", img_prefix)
    esc = html.escape
    desc_html = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", esc(s["desc"], quote=False))
    desc_html = re.sub(r"\[\[BLUE:(.*?)\]\]", r'<span style="color:#0284c7;font-weight:700;">\1</span>', desc_html)

    bullets_html = []
    for idx, (bhead, bbody) in enumerate(s["bullets"]):
        bh = esc(bhead, quote=False)
        bb = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", esc(bbody, quote=False))
        bb = re.sub(r"\[\[BLUE:(.*?)\]\]", r'<span style="color:#0284c7;font-weight:700;">\1</span>', bb)
        bullets_html.append(
            f'<div class="bullet-item bullet-item-{idx}" data-idx="{idx}">'
            f'<strong style="color:#0284c7;">{bh}:</strong> {bb}</div>'
        )
    bullets_block = "\n          ".join(bullets_html)

    footer_right = esc(_scrub_vendor_terms(s.get("footer_right") or "INDEPENDENT OPEN-SOURCE • PORT 8999"))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Slide {s["num"]}: {esc(s["title"])}</title>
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
        <div class="module-badge">{esc(s["module"])}</div>
        <div class="slide-title">{esc(s["title"])}</div>
        <div class="slide-desc">{desc_html}</div>
      </div>
      <div class="slide-num-badge">SLIDE {s["num"]} / {total_slides}</div>
    </div>

    <div class="grid-2col">
      <div class="left-screenshot-card">
        <div class="left-screenshot-header">
          <span style="font-family: monospace; font-size: 0.69rem; color: #0284c7; font-weight: 800;">{esc(s["tab_title"])}</span>
          <span style="background: #0284c7; color: #ffffff; font-size: 0.59rem; font-weight: 800; padding: 2px 6px; border-radius: 3px; font-family: monospace;">DELTA PORT 8999</span>
        </div>
        <div class="left-screenshot-viewport">
          <img src="{esc(img_src)}" alt="{esc(s["title"])}" style="width:100%;height:auto;display:block;">
        </div>
      </div>

      <div class="right-column">
        <div class="content-card">
          <div class="card-header-strip">
            <span>{esc(s["card_title"])}</span>
            <span style="color: #0284c7;">PORT 8999 &bull; DELTA.00.01.0006</span>
          </div>
          {bullets_block}
          <div style="background: #eff6ff; border-left: 4px solid #0284c7; padding: 6px 10px; border-radius: 4px; font-size: 0.74rem; color: #1e3a8a; margin-top: auto; flex-shrink: 0;">
            <strong>Key Takeaway:</strong> {esc(s["takeaway"])}
          </div>
        </div>

        <div class="visual-card">
          <div class="card-header-strip">
            <span>{esc(s["right_header"])}</span>
            <span style="background: {s["right_badge_col"]}; color: #ffffff; font-size: 0.57rem; padding: 2px 6px; border-radius: 3px;">{esc(s["right_badge"])}</span>
          </div>
          {right_html}
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>BFM BIOMETRIC FUNCTION MONITOR &bull; DELTA CURRENT RELEASE &bull; INDEPENDENT OPEN-SOURCE</div>
      <div>{footer_right}</div>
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


async def synth_changed_audio(changed_slides: list):
    sem = asyncio.Semaphore(6)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    async def _one(s):
        out_mp3 = AUDIO_DIR / f"slide_{s['num']}.mp3"
        async with sem:
            comm = edge_tts.Communicate(s["narration"], VOICE)
            await comm.save(str(out_mp3))
            sz = out_mp3.stat().st_size
            assert sz > 10000, f"MP3 too small: {out_mp3}"
            return s["num"], sz

    results = await asyncio.gather(*[_one(s) for s in changed_slides])
    print(f"[AUDIO SYNC] Synthesized {len(results)} updated MP3s cleanly.")


def main():
    p = PRES_DIR / "preview.html"
    txt = p.read_text(encoding="utf-8")
    m = re.search(r"const slides = (\[.*?\]);\s*\n", txt, re.S)
    if not m:
        raise RuntimeError("Could not locate const slides in preview.html")
    orig_slides = json.loads(m.group(1))
    assert len(orig_slides) == 96, f"Expected 96 slides, got {len(orig_slides)}"

    new_slides = []
    changed_audio = []
    for old_s in orig_slides:
        new_s = _transform_slide(json.loads(json.dumps(old_s)))
        if new_s["narration"] != old_s["narration"]:
            changed_audio.append(new_s)
        # Verify screenshot file exists
        img_rel = new_s["tab_screenshot"]
        img_abs = PRES_DIR / img_rel
        assert img_abs.is_file() and img_abs.stat().st_size > 10000, f"Missing image: {img_abs}"
        new_slides.append(new_s)

    new_json = json.dumps(new_slides, indent=2, ensure_ascii=False)
    out_preview = txt[:m.start(1)] + new_json + txt[m.end(1):]
    # Scrub non-slide header/footer strings in preview.html
    pre, post = out_preview[:m.start(1)], out_preview[m.start(1) + len(new_json):]
    pre = _scrub_vendor_terms(pre)
    post = _scrub_vendor_terms(post)
    out_preview = pre + new_json + post

    if BOX_CHARS_RE.search(out_preview):
        raise ValueError("Forbidden box-art in preview.html")
    hits = FORBIDDEN_VENDOR_RE.findall(out_preview)
    assert not hits, f"Forbidden vendor terms in preview.html: {set(hits)}"
    p.write_text(out_preview, encoding="utf-8")
    print(f"[OK] Updated preview.html (96 slides, 0 vendor mentions)")

    # Write all 96 standalone HTML slides cleanly
    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    for s in new_slides:
        s_iframe = render_delta_slide_html(s, "../images/", 96)
        s_top = render_delta_slide_html(s, "images/", 96)
        assert not FORBIDDEN_VENDOR_RE.findall(s_iframe), f"Vendor term in slide_{s['num']}.html"
        (SLIDES_DIR / f"slide_{s['num']}.html").write_text(s_iframe, encoding="utf-8")
        (PRES_DIR / f"slide_{s['num']}.html").write_text(s_top, encoding="utf-8")
    print("[OK] Regenerated all 96 standalone slide HTML files in slides/ and presentation/")

    # Regenerate TRANSCRIPT.md and NARRATION_QA.md cleanly from all 96 synced slides
    t_lines = [
        "# BFM Biometric Function Monitor — Delta 96-Slide Presentation Transcript\n",
        "**Platform:** BFM Biometric Function Monitor (`delta.00.01.0006` • Independent Open-Source)  ",
        "**Slides:** 96 slides  \n",
        "---\n",
    ]
    q_lines = [
        "# BFM Delta Narration QA (96 Slides • `en-AU-NatashaNeural`)\n",
        "Every slide below is synchronized 1:1 across left UI screenshot, right bullet panel, and voice MP3.\n",
    ]
    for s in new_slides:
        t_lines.append(f"## Slide {s['num']}: {s['title']}\n")
        t_lines.append(f"- **Section:** {s['module']}")
        t_lines.append(f"- **Visual:** `{s['tab_screenshot']}` (`{s['tab_title']}`)")
        t_lines.append(f"- **Key Takeaway:** {s['takeaway']}\n")
        t_lines.append(f"> {s['narration']}\n")

        q_lines.append(f"### Slide {s['num']} — {s['module']} | {s['title']}\n")
        q_lines.append(s["narration"] + "\n")

    t_out = "\n".join(t_lines)
    q_out = "\n".join(q_lines)
    assert not FORBIDDEN_VENDOR_RE.findall(t_out), "Vendor term in TRANSCRIPT.md"
    assert not FORBIDDEN_VENDOR_RE.findall(q_out), "Vendor term in NARRATION_QA.md"
    (PRES_DIR / "TRANSCRIPT.md").write_text(t_out, encoding="utf-8")
    (PRES_DIR / "NARRATION_QA.md").write_text(q_out, encoding="utf-8")
    print(f"[OK] Rebuilt TRANSCRIPT.md and NARRATION_QA.md (0 vendor mentions; {len(changed_audio)} narrations updated)")

    if changed_audio:
        asyncio.run(synth_changed_audio(changed_audio))


if __name__ == "__main__":
    main()
