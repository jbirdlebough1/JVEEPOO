#!/usr/bin/env python3
"""
Surgically align Slides 24-26 and 54-82 across:
  - D:/JVEEPOO/Delta/presentation/slides/slide_XX.html
  - D:/JVEEPOO/Delta/presentation/slide_XX.html (mirror)
  - D:/JVEEPOO/Delta/presentation/preview.html
  - D:/JVEEPOO/Delta/presentation/TRANSCRIPT.md
  - D:/JVEEPOO/Delta/presentation/NARRATION_QA.md
so every screenshot (12-tab Delta UI), right pane table/text, and voice narration match 1:1.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(r"D:\JVEEPOO\Delta\presentation")
PREVIEW_PATH = ROOT / "preview.html"
TRANSCRIPT_PATH = ROOT / "TRANSCRIPT.md"
QA_PATH = ROOT / "NARRATION_QA.md"

SLIDE_UPDATES = {
    24: {
        "desc": (
            "Section 01 shows SQLite-verified adherence (Today `2026-12-12`: Morning Pending, Evening Taken at `17:42`; `2026-12-03`: `08:34` & `20:12`) right above Morning (`08:00 AM`) and Evening (`06:30 PM`) windows."
        ),
        "bullets": [
            (
                "01. Daily Medication Intake Log & Adherence Registry",
                "Section 01 sits above the active regimen—showing SQLite-verified adherence across Desktop & Cell (Today 2026-12-12 Evening Taken at 17:42; 2026-12-03 Complete 2/2 at 08:34 & 20:12).",
            ),
            (
                "02. Side-by-Side Morning & Evening Intake Windows",
                "Displays explicit user-entered split dosing cleanly: Morning Intake 1 (08:00 AM Breakfast) alongside Evening Intake 2 (06:30 PM Dinner split Metformin XR).",
            ),
            (
                "Strict Zero Pre-Populated Defaults & Real CH 13 Markers",
                "Fresh installs start empty; logged Morning and Evening confirmations synchronize directly onto Reports Lane 13 without fabricated regimen changes.",
            ),
        ],
        "right_header": "01. INTAKE LOG & ACTIVE REGIMEN",
        "right_badge": "EVENING 17:42 • 2/2 HIST",
        "right_badge_col": "#15803d",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">01. INTAKE LOG &amp; ACTIVE REGIMEN</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">EVENING 17:42 • 2/2 HIST</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">01. Intake Log</span>'
            '<span style="font-family:monospace;color:#475569;">Today 12-12: Evening 17:42 | 12-03: 08:34 &amp; 20:12</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">SQLITE SYNCED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">02. Morning / Evening</span>'
            '<span style="font-family:monospace;color:#475569;">08:00 AM Breakfast &amp; 06:30 PM Dinner windows</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">USER ENTERED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Sanctity Guarantee</span>'
            '<span style="font-family:monospace;color:#475569;">0 factory defaults; synced Desktop + Cell</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">EXPLICIT INPUT</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • THERAPY ATTRIBUTION INVARIANT</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">Logged_Regimen(t) = Explicit User/Physician Records Only (0 Fabricated Entries)</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Fresh installs stay empty by rule; once your physician and you record prescriptions, the Section 01 intake registry tracks every morning, evening, and titration timestamp accurately.'
            '</div>'
        ),
        "narration": (
            "Moving into 03-MEDICATION enforces strict medical sanctity while highlighting Section 01 Daily Medication Intake Log right above Section 02 Morning and Evening windows—showing today's Evening intake taken at 17:42 and complete two-of-two history like 8:34 AM and 8:12 PM synced seamlessly from SQLite."
        ),
    },
    26: {
        "html_replacements": [
            (
                "Transitions cleanly from clinical treatment records into hardware setup, backups, and household configuration.",
                "Transitions seamlessly from prescribed dose timing into 04-EXERCISE metabolic movement and insulin-independent GLUT4 glucose clearance.",
            ),
            ("Handoff Into Tab 10 System Setup", "Handoff Into 04-EXERCISE • Metabolic Output"),
        ],
    },
    54: {
        "desc": (
            "Personalizing clinical boundaries inside `06-CLINICAL GOALS`: `8.3%` Target eA1C, `80–130 mg/dL` Fasting, `180 mg/dL` 2-hr ceiling, `>=75%` TIR, `45g/meal` (`130g/day`) carbs, and `2,000` steps."
        ),
        "bullets": [
            (
                "Metabolic & Glucose Targets",
                "Sets the 8.3% Target eA1C Anchor, 80–130 mg/dL Fasting Range, 180 mg/dL 2-Hr Post-Meal Ceiling, >=75% Time-in-Range (70–180), and 70 mg/dL Hypoglycemia Floor.",
            ),
            (
                "Dietary & Carbohydrate Limits",
                "Locks Max Net Carbs Per Meal at 45g, Daily Net Carbs at 130g/day, and Min Dietary Fiber at 30g/day with physician dietary guidance synchronized directly to 02-MEALS.",
            ),
            (
                "Physical Activity & GLUT4 Walks",
                "Pairs the 2,000-step daily floor (-5.2 mg/dL drop per 1,000 extra steps) with a 15-minute post-meal walk timed 20–45 min after meals (blunting peaks 28–42 mg/dL).",
            ),
        ],
        "right_header": "CUSTOM CLINICAL GOALS CORRIDOR",
        "right_badge": "8.3% EA1C • 130G CARBS",
        "right_badge_col": "#15803d",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">CUSTOM CLINICAL GOALS CORRIDOR</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">8.3% EA1C • 130G CARBS</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Glucose Corridor</span>'
            '<span style="font-family:monospace;color:#475569;">8.3% eA1C | 80–130 Fast | 180 Post | 70 Floor</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">TIR &gt;=75%</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Dietary Limits</span>'
            '<span style="font-family:monospace;color:#475569;">&lt;=45g/meal | 130g/day Net | 30g Fiber</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ADA NUTRITION</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">GLUT4 Walk Goal</span>'
            '<span style="font-family:monospace;color:#475569;">2,000 steps | 15m walk 20–45m (-28 to -42)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">LIVE SYNC</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • CLINICAL CORRIDOR</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">70 &lt;= G_safe &lt;= 180 mg/dL   |   C_meal &lt;= 45g   |   S_target = 2,000 steps</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Anchoring an individualized 8.3% eA1C target alongside a 70 mg/dL hypo floor and 130g daily carb budget tunes alerts to the exact senior patient.'
            '</div>'
        ),
        "narration": (
            "Stepping out of 05-REPORTS into 06-CLINICAL GOALS, user and doctor collaborate on personalized target corridors shown on screen: an 8.3 percent eA1C anchor, 80 to 130 fasting glucose, 180 post-meal ceiling, 75 percent Time-in-Range, 45 grams max per meal, 130 daily net carbs, 30 grams fiber, and a 2,000-step walking target."
        ),
    },
    56: {
        "html_replacements": [
            ("Direct Bridge Into 03-MEDICATION:", "Direct Bridge Into 07-OPERATIONS:"),
            (
                "Leads logically into pharmacological safety review on the adjacent tab.",
                "Transitions seamlessly next into standard clinical operations and venous lab calibration.",
            ),
        ],
    },
    64: {
        "desc": (
            "Closed-loop Section 03 compares pre-meal net carbs against live watch pre-glucose and 2-hour peaks—including Dec 12 Dinner (`24.6g` net: `129 -> 152 mg/dL`) and Dec 05 Lunch (`16g` net: `137 -> 152 mg/dL`)."
        ),
        "bullets": [
            (
                "Closed Feedback Table (Pre-Glucose -> 2-Hr Peak)",
                "Compares real logged meals directly against watch outcomes: Steak/Potato/Salad (24.6g net, 343 kcal -> 129 to 152 mg/dL, +23), Water 12 oz (0g -> +0), and Grilled Cheese/Soup Lunch (16g net -> 137 to 152, +15).",
            ),
            (
                "Verified Compliance & Excursion Badges",
                "Stamps `TIR COMPLIANT (100%)` on balanced meals within the 45g ceiling while clearly marking high-carb events (Sunday Breakfast 40.5g net +38, Bubba's 75g net +65) as `MODERATE EXCURSION`.",
            ),
            (
                "One-Click Bridge Back to 02-MEALS Planner",
                "Top-right gold `OPEN MEAL PLANNER & COACH` button leaps cleanly into 02-MEALS whenever phenotypes inspire smarter upcoming choices.",
            ),
        ],
        "takeaway": (
            "Seeing real post-meal delta-G rows (+15 to +23 mg/dL compliant vs +65 mg/dL excursion) closes the learning feedback loop effortlessly."
        ),
        "right_header": "PRE-MEAL VS 2-HR WATCH OUTCOME",
        "right_badge": "100% TIR VS EXCURSION",
        "right_badge_col": "#15803d",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">PRE-MEAL VS 2-HR WATCH OUTCOME</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">100% TIR VS EXCURSION</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Dec 12 Steak Dinner</span>'
            '<span style="font-family:monospace;color:#475569;">24.6g Net (343 kcal) | 129 -&gt; 152 (+23)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">100% TIR</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Dec 05 Soup &amp; Lunch</span>'
            '<span style="font-family:monospace;color:#475569;">16g Net (125 kcal) | 137 -&gt; 152 (+15)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">100% TIR</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Bubba&#x27;s 75g Meal</span>'
            '<span style="font-family:monospace;color:#475569;">75g Net (890 kcal) | 87 -&gt; 152 (+65)</span>'
            '<span style="background:#fffbeb;border:1px solid #fcd34d;color:#d97706;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">EXCURSION</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • POST-MEAL EXCURSION DELTA</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">Delta G_2hr = G_peak - G_pre   (+15 to +23 mg/dL Safe vs +65 mg/dL Overload)</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Comparing pre-meal nutrition against exact 2-hour watch excursions reveals which real meals stay 100% TIR compliant versus which drive +65 mg/dL surges.'
            '</div>'
        ),
        "narration": (
            "At the bottom of 09-LEARNING sits Section 03 Pre-Meal Coaching versus Post-Meal Metrics—tracking real entries like tonight's 24.6-gram net steak dinner moving cleanly from 129 to 152 for a 100 percent Time-in-Range pass, alongside 16-gram soup lunches at plus 15 and high-carb restaurant excursions at plus 65."
        ),
    },
    65: {
        "desc": "Scanning the `10-CONFIG` QR code auto-downloads signed `BFM-Cell.apk` v0.1.90 (56.9 KB) directly onto Android phones with zero account logins—and stays out of Windows 11 Start Menu.",
        "html_replacements": [
            ('<s style="color:#64748b;">(41.8 KB)</s> ', ''),
        ],
    },
    67: {
        "title": "10-CONFIG (Section 03): Live 12-Channel Watch Capability & Command Diagnostics",
        "desc": (
            "Section 03 Watch Analyzer shows Model `5010` (`V00.16.16.00`), `60%` battery charging (`3.92V`, synced `19:36`), `100% Pass` across all 12 channels, `22` opcodes, and `0xA7` multi-watch probing."
        ),
        "bullets": [
            (
                "Live Hardware Health & Dock State (03. Analyzer)",
                "Displays Model 5010 / Jieli 240x284 (`V00.16.16.00 GATT + RCSP`), `60% • Charging on Dock (3.92V)` synced at `19:36`, and `100% Pass • 12/12 Channels` with `22 Remote Opcodes Operational`.",
            ),
            (
                "All 12 Biometric Channels Synced Live",
                "Reads live SQLite/watch values across channels: Optical Glucose `179 mg/dL (7.9% eA1C)`, PWTT BP `129/86 mmHg`, Temp `94.6°F / 81.7°F skin`, SpO2 `98%`, Pulse `79 BPM`, and HRV `41 ms • Stress 9`.",
            ),
            (
                "0xA7 Pkgs 1–5 Hardware Compatibility Matrix",
                "Audits connected MAC addresses, Jieli Shape-50 vs Nordic Origin V0 SoCs, flash history days, and clinical tier eligibility (`GLU / ECG / TEMP / BC / BIA`) per family member.",
            ),
        ],
        "takeaway": (
            "Section 03 proves watch health, dock state (60% / 3.92V), 0xA7 compatibility, and all 12 live sensor channels directly inside 10-CONFIG."
        ),
        "right_header": "LIVE 12-CHANNEL WATCH DIAGNOSTICS",
        "right_badge": "60% DOCK • 12/12 LIVE",
        "right_badge_col": "#0284c7",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">LIVE 12-CHANNEL WATCH DIAGNOSTICS</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">60% DOCK • 12/12 LIVE</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Hardware State</span>'
            '<span style="font-family:monospace;color:#475569;">5010 V00.16.16.00 | 60% Charging (3.92V) @ 19:36</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">PRIVATE MODE</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Live Vitals Strip</span>'
            '<span style="font-family:monospace;color:#475569;">179 mg/dL | 129/86 | 94.6°F | 98% | 79 BPM | 41 ms</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">12/12 SYNCED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">0xA7 Matrix Audit</span>'
            '<span style="font-family:monospace;color:#475569;">Shape-50 5010 &amp; 5115 Tier 1 vs incompatible IDs</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">22 OPCODES</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • CHANNEL PROBE INVARIANT</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">12/12 Biometric Channels Active (0xA7 Validated) | V_batt = 3.92V (60%)</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Immediate visibility into dock voltage, firmware mode (0x01 Private), and all 12 synchronized channels eliminates blind troubleshooting.'
            '</div>'
        ),
        "narration": (
            "Directly beneath family assignment inside 10-CONFIG sits Section 03 Watch Capability and Protocol Analyzer. Notice live hardware state right on screen: Model 5010 on firmware V00.16.16.00 at 60 percent battery charging on dock at 3.92 volts, with all twelve biometric channels synced—including 179 glucose, 129 over 86 blood pressure, 94.6 degrees temperature, 98 percent oxygen, 79 BPM pulse, and 41 millisecond HRV."
        ),
    },
    68: {
        "title": "10-CONFIG: Watch Hardware Controller & Charlie Shape-50 Dial Studio",
        "desc": (
            "Inside `10-CONFIG`: control `0xC7`/`0xB4`/`0xB1` slots (`Slot 0` ROM Default through `Slot 6 .watch`), compose custom `240x284` glucose dials (`BFM1`–`BFM3`), or browse `165` Shape-50 cloud dials."
        ),
        "bullets": [
            (
                "Active Slot & ROM Boundary Controls",
                "Displays active wrist dial (`STYLE 0: BIO-METABOLIC BFM CONSOLE • Firmware ROM Default 0x00`), fast switches for Slots 0–4, `SLOT 5 (PHOTO)`, `SLOT 6 (.WATCH)`, and read-only boundary gating for fixed-ROM watches.",
            ),
            (
                "BFM1, BFM2 & BFM3 Custom Glucose Dials",
                "Includes 3 BFM custom dials (`BFM1 Clinical Digital`, `BFM2 Unified Chronometer Dark`, `BFM3 Inverted`) plus `165` Shape-50 cloud dials and one-click `/WATCH000` or `/WATCH129` flashing.",
            ),
            (
                "Custom 240x284 Photo Dial Composer",
                "Previews live vitals right inside the dial composer (`59%`, `BP 127/84 mmHg`, `78 BPM`, `GLU 152 mg/dL`, `STEPS 2,585`) before uploading to the watch.",
            ),
        ],
        "takeaway": (
            "Unifying dial slot switches, BFM1–BFM3 custom chronometers, and 165 Shape-50 dials inside 10-CONFIG replaces fragmented phone apps cleanly."
        ),
        "right_header": "WATCH CONTROLLER & DIAL STUDIO",
        "right_badge": "3 BFM • 165 SHAPE-50",
        "right_badge_col": "#0284c7",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">WATCH CONTROLLER &amp; DIAL STUDIO</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">3 BFM • 165 SHAPE-50</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Active Hardware Dial</span>'
            '<span style="font-family:monospace;color:#475569;">Style 0 ROM Default (0x00) | Slots 0–6 (0xC7)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">CONFIRMED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Shape-50 Dial Library</span>'
            '<span style="font-family:monospace;color:#475569;">BFM1, BFM2, BFM3 Custom + 165 Cloud Dials</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">240X284 RCSP</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Live Photo Composer</span>'
            '<span style="font-family:monospace;color:#475569;">BP 127/84 | 78 BPM | GLU 152 | STEPS 2,585</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">SLOT 5 / 6</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • WRITABLE SLOT BOUNDARY</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">Slot 0–4 Fixed ROM vs Slot 5 (/WATCH000) &amp; Slot 6 (.watch /WATCH129)</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Supporting BFM1–BFM3 custom glucose dials directly on 240x284 Shape-50 watches keeps live glucose and daily steps visible right on the wrist.'
            '</div>'
        ),
        "narration": (
            "Scrolling slightly further inside 10-CONFIG reveals the Watch Hardware Controller and Shape-50 Dial Studio shown on your left—switching smoothly between ROM Slot 0 and custom Slot 5 photo or Slot 6 watch files across BFM1, BFM2, BFM3, and 165 cloud dials while embedding live BP, heart rate, glucose, and steps right on your watch face."
        ),
    },
    70: {
        "title": "10-CONFIG (Section 18): Critical Contraindications & 11-Step Onboarding Guide",
        "desc": (
            "Section 18 inside `10-CONFIG`: transparent Type 1 insulin-dosing contraindication card paired cleanly with the 11-Step Chronological Family Onboarding SOP."
        ),
        "bullets": [
            (
                "18. 11-Step Chronological Family SOP",
                "Guides users step-by-step from clinical prerequisites and 24-hour conditioning charge through initial Full Scan, 10-CONFIG setup, concurrent lab calibration, and Mobile Cell onboarding.",
            ),
            (
                "Transparent Type 1 Contraindication Card",
                "States prominently directly below Section 18 that this non-CGM biofeedback system is engineered strictly for Type 2 wellness learning, never rapid insulin bolus dosing.",
            ),
            (
                "Unified 10-CONFIG Compliance Governance",
                "Links every family step cleanly back to `01-FULL SCAN`, `07-OPERATIONS`, `08-FAQ`, and `09-LEARNING` without external cloud registration.",
            ),
        ],
        "narration": (
            "Closing Section 18 of 10-CONFIG highlights our 11-Step Chronological Setup Checklist directly above clear Type 1 clinical safety warnings—walking every user smoothly from physician consultation and conditioning charge through Bluetooth linking and calibration."
        ),
    },
    71: {
        "title": "10-CONFIG (Section 12): Display, Gestures, Brightness & Timeout Controls",
        "desc": (
            "Section 12 inside `10-CONFIG`: locking Clinical Daylight Palette contrast alongside screen-on timeout (`10s` via `0xB4`), daytime/nighttime brightness (`0xB1`), wrist-wake sensitivity, and dial lock."
        ),
        "bullets": [
            (
                "Clinical Daylight Specification & Timeout (0xB4)",
                "Locks the high-luminance clinical white palette and configures Screen-On Timeout (`10 seconds recommended for BLE stability`) plus `Long-Click Watchface Dial Lock`.",
            ),
            (
                "Daytime & Nighttime Optical Brightness (0xB1)",
                "Sets Daytime Brightness (`Level 3 / 60%` from `07:00`–`22:00`), Nighttime Dimming (`Level 1 / 20%`), and Auto Ambient Brightness Adaptation cleanly.",
            ),
            (
                "Raise-Wrist Gesture & Notification Triggers",
                "Enables Raise Wrist to Wake (`24H`), tunes Wrist Turn Sensitivity (`Level 5`), and toggles screen wake on incoming messages via the watch parameter bar.",
            ),
        ],
        "right_header": "SECTION 12 • DISPLAY & DIAL CONTROLS",
        "right_badge": "0xB1 / 0xAA / 0xB8",
        "right_badge_col": "#0284c7",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">SECTION 12 • DISPLAY &amp; DIAL CONTROLS</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">0xB1 / 0xAA / 0xB8</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Daylight &amp; Timeout</span>'
            '<span style="font-family:monospace;color:#475569;">Daylight Spec Locked | 10s Timeout (0xB4)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">LOCKED ACTIVE</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Brightness (0xB1)</span>'
            '<span style="font-family:monospace;color:#475569;">Day Level 3 (60% 07:00–22:00) | Night Level 1 (20%)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">AUTO AMBIENT</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Wrist &amp; Dial Lock</span>'
            '<span style="font-family:monospace;color:#475569;">Raise-to-Wake 24H | Sensitivity 5 | Long-Click Lock</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ENABLED</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • BATTERY &amp; READABILITY</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">10s BLE Wake Window + Level 1 Night Dimming -&gt; Multi-Day Cell Reserve</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Dial lock prevents accidental face switches on seniors&apos; wrists while balanced 60% daytime brightness keeps vitals readable without draining watch battery.'
            '</div>'
        ),
        "narration": (
            "Scrolling into Section 12 Display, Gestures and Dial Controls lets families tune screen brightness—Level 3 daytime at 60 percent, Level 1 nighttime dimming at 20 percent—alongside a 10-second BLE-safe timeout, wrist-wake sensitivity Level 5, and accidental dial-change protection."
        ),
    },
    72: {
        "title": "10-CONFIG (Section 15 & 16): Automated Nightly USB Backup & EHR Setup",
        "desc": (
            "Section 15 SHA-256 deduplicated nightly USB backup (`14` files, `14/14` reused, `7.83 MB -> 6.99 MB`, `10.7%` saved) directly above Section 16 Patient EHR Setup."
        ),
        "bullets": [
            (
                "15. Nightly 01:00 AM Hands-Free USB Backups",
                "Automatically targets bound external drives (`D:\\LCARS_USB_BACKUP`) using SHA-256 content-addressable pooling so unchanged vault files occupy zero extra flash bytes.",
            ),
            (
                "Live Content Deduplication Telemetry",
                "Verified live on screen: `14 Files`, `14 / 14 (100%)` reused safely, shrinking `7.83 MB` logical app data to `6.99 MB` (`10.7% Saved`) with one-click manual trigger.",
            ),
            (
                "16. Patient EHR Setup Right Below Backup",
                "Configures Health System, optional `[UNASSIGNED]` MRN, Attending Clinic Email, and USCDI v3 HL7 FHIR R4 standard synchronized directly with `11-DATA LOG` exports.",
            ),
        ],
        "narration": (
            "Below display settings sits Section 15 Automated Daily USB Backup right above Section 16 Patient EHR Setup. Shown live on screen, SHA-256 deduplication backs up all 14 vault files at 1 AM nightly—shrinking 7.83 megabytes down to 6.99 megabytes and saving 10.7 percent capacity."
        ),
    },
    73: {
        "title": "10-CONFIG (Section 02): Multi-User Family Profiles, Modes & Watch CRUD",
        "tab_title": "10-CONFIG • SECTION 02 MULTI-USER FAMILY ROSTER & HARDWARE BINDING",
        "desc": (
            "Section 02 inside `10-CONFIG`: binding up to 7 family members across `TRIAD`, `WATCH-ONLY`, and `PHONE-ONLY` hardware modes with per-user calorie/carb/protein targets and `SELECT / EDIT / DELETE` buttons."
        ),
        "bullets": [
            (
                "Multi-User Family & Hardware Mode Matrix",
                "Supports per-person Clinical Diabetic vs Wellness profiles and explicit `TRIAD (PC + Watch + Cell)`, `WATCH-ONLY`, or `PHONE-ONLY` modes with custom kcal/carb/protein targets (`2000 / 135g / 75g / 64oz`).",
            ),
            (
                "Live 7-Member Family Roster & Hardware Binding",
                "Displays active roster entries cleanly—showing Primary User `USR-9482-01` (`JOHN`) bound strictly to `WATCH: VEE_5010 • CELL: ANDROID BFM CELL APP`, isolating every member's telemetry.",
            ),
            (
                "Full Inline SELECT, EDIT & DELETE CRUD Actions",
                "Dedicated color-coded action buttons let administrators switch active profiles, edit targets inline without opening console logs, or remove unused test entries cleanly.",
            ),
        ],
        "takeaway": (
            "Isolating every household member's watch, cell phone, and daily targets under strict TRIAD/WATCH/PHONE CRUD prevents family data cross-contamination."
        ),
        "right_header": "02. FAMILY PROFILES & HARDWARE BINDING",
        "right_badge": "TRIAD • 7 PROFILES • CRUD",
        "right_badge_col": "#0284c7",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">02. FAMILY PROFILES &amp; HARDWARE BINDING</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">TRIAD • 7 PROFILES • CRUD</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Primary Binding</span>'
            '<span style="font-family:monospace;color:#475569;">USR-9482-01 JOHN | VEE_5010 + Android Cell</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">TRIAD ACTIVE</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Per-User Targets</span>'
            '<span style="font-family:monospace;color:#475569;">2000 kcal | 135g Carb | 75g Pro | 64 oz</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ISOLATED DB</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Roster Controls</span>'
            '<span style="font-family:monospace;color:#475569;">Add/Update + Assign Watch + SELECT / EDIT / DELETE</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">FULL CRUD</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • TENANT ISOLATION</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">User_UID ∩ Watch_ID ∩ Cell_ID -&gt; Zero Cross-Patient Leakage Across 7 Slots</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Binding each watch and cell phone strictly by user UID lets a single family computer host seven separate relatives without mixing readings.'
            '</div>'
        ),
        "narration": (
            "Section 02 Multi-User Family Roster inside 10-CONFIG isolates each relative's hardware and targets—displaying Primary User John in TRIAD mode bound strictly to watch VEE 5010 and the Android Cell app, alongside single-click Select, Edit, and Delete buttons across seven profiles."
        ),
    },
    74: {
        "title": "10-CONFIG (Section 04): Hardware Transducer Reference & Physical Sensor Bounds",
        "desc": (
            "Section 04 inside `10-CONFIG`: complete hardware provenance mapping (`CH-01`–`CH-10+`) from optical LEDs, thermistors, and ECG electrodes down to `telemetry.db` tables."
        ),
        "bullets": [
            (
                "04. Transparent Hardware Sensor Provenance",
                "Documents the exact physical hardware behind every channel: Multi-Wavelength Optical Spectrograph (`CH-01`), Dual Green PPG (`CH-02`), PWTT + Micro-Cuff (`CH-03`), and Red/IR `660/940nm` SpO2 (`CH-04`).",
            ),
            (
                "Published Dynamic Range & Resolution Bounds",
                "States clinical hardware bounds cleanly: Heart Rate `40–220 BPM (±1 BPM)`, SpO2 `70–100% (±1%)`, ECG QTc `300–600 ms (512 Hz)`, and Contact NTC Temp `85.0–108.0°F (0.1°F)`.",
            ),
            (
                "Live Streaming & SQLite Storage Mapping",
                "Shows every row `STREAMING` live into `telemetry.db` `vital_records` (`GLUCOSE`, `HEART_RATE`, `BLOOD_PRESSURE`, `BLOOD_OXYGEN`, `HRV_STRESS`, `ECG`, `BREATH`, `TEMPERATURE`, `PEDOMETER`).",
            ),
        ],
        "takeaway": (
            "Auditing every transducer channel alongside published resolution bounds and storage vectors proves full scientific transparency before data export."
        ),
        "tab_screenshot": "images/bfm_t10_config_transducers.png",
        "tab_title": "10-CONFIG • SECTION 04 HARDWARE TRANSDUCERS & SENSOR BOUNDS",
        "narration": (
            "Completing 10-CONFIG is Section 04 Hardware Transducers and Function Mapping—documenting physical light wavelengths, contact thermistors, 512-hertz ECG electrodes, exact resolution bounds, and live streaming into SQLite vital records before moving into 11-DATA LOG."
        ),
    },
    75: {
        "html_replacements": [
            (
                "all hospital deliverables live cleanly in Tab 10.",
                "all hospital deliverables live cleanly at the top of 11-DATA LOG.",
            ),
        ],
    },
    78: {
        "html_replacements": [
            ("TAB 14 NEXT", "SEC 02 NEXT"),
        ],
    },
    79: {
        "title": "11-DATA LOG (Section 02 & 03): SQLite Archive (41,298 Records) & BLE Stream",
        "desc": (
            "Direct Section 02 view into your `41,298` SQLite watch telemetry records (`276` pages, `2026-11-18` -> `2026-12-12`) paired with Section 03 raw `F0080002/3` packet logs."
        ),
        "bullets": [
            (
                "02. Searchable 41,298-Record SQLite Watch Archive",
                "Displays multi-week watch archive metrics (`Battery 7,471`, `HR 4,166`, `HRV 4,163`, `Lorenz 3,739`, `Breath 3,707`, `Pedometer 2,485`, `Temp 2,430`, `Glucose 2,406`, `BP 2,264`, `Blood Comp 1,875`, `SpO2 1,681`, `MET 1,397`) across `276` pages.",
            ),
            (
                "03. BLE Protocol Packet Log (Channel F0080002/3)",
                "Streams real-time RX Telemetry and TX Command frames with instant filter pills (`ALL PACKETS`, `RX TELEMETRY`, `TX COMMANDS`, `ERRORS`), `PURGE BUFFER`, and `EXPORT LOG`.",
            ),
            (
                "Exact Record Timestamps & Raw Hex Provenance",
                "Inspects every decoded timestamp, `VAL 1 / VAL 2`, status (`PRIVATE CALIBRATED`, `ACTIVE`, `DISCHARGING`), and original `RAW HEX` bytes side-by-side.",
            ),
        ],
        "takeaway": (
            "Pairing 41,298 structured SQLite telemetry rows with the raw F0080002/3 BLE packet log gives doctors and engineers zero-black-box auditability."
        ),
        "right_header": "SQLITE 41,298 RECORDS & BLE LOG",
        "right_badge": "41,298 ROWS • 276 PAGES",
        "right_badge_col": "#0284c7",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">SQLITE 41,298 RECORDS &amp; BLE LOG</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">41,298 ROWS • 276 PAGES</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">02. SQLite Archive</span>'
            '<span style="font-family:monospace;color:#475569;">41,298 rows (2026-11-18 -&gt; 12-12) | 276 pages</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">13 FILTERS</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Latest Live Rows</span>'
            '<span style="font-family:monospace;color:#475569;">SLEEP 9.2h | CAL 70 | STEPS 2,544 | BATT 60%</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">RAW HEX</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">03. BLE Stream</span>'
            '<span style="font-family:monospace;color:#475569;">Channel F0080002/3 RX &amp; TX + Purge / Export</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ZERO LOSS</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • RAW PROVENANCE TRACEABILITY</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">41,298 SQLite Rows (Glucose 2,406 | Temp 2,430 | BP 2,264) &lt;-&gt; Raw Hex</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Multi-week searchable watch provenance lets clinicians audit any isolated reading directly down to raw BLE hex bytes.'
            '</div>'
        ),
        "narration": (
            "Directly below Exports inside 11-DATA LOG sit Section 02 SQLite Watch Telemetry Archive—holding 41,298 verified watch records across 276 searchable pages from November 18 through December 12—paired with Section 03 raw BLE protocol packet stream logging."
        ),
    },
    80: {
        "html_replacements": [
            ("TAB 12 -&gt; TAB 13", "SEC 02 &lt;-&gt; SEC 01"),
            ("TAB 13 NEXT", "TAB 12 NEXT"),
        ],
    },
    81: {
        "desc": (
            "Section 01 (`01. Bluetooth Telemetry Bridge Port 8999`: `97% • -62 dBm`, `17,508 records`, `100% GATT Integrity`) and 1-click recovery actions completing all 12 Delta tabs."
        ),
        "bullets": [
            (
                "01. Bluetooth Telemetry Bridge (Port 8999) Diagnostics",
                "Displays Connected Watch Profile (`5010 VEE`), Signal & Battery (`97% • -62 dBm • Proximity Excellent <1.5m`), and SQLite Deduplication (`17,508 records • 100% GATT Integrity`).",
            ),
            (
                "One-Click Non-Technical Recovery Actions",
                "Provides three instant recovery buttons: `Force Bluetooth Radio Yield (Release Python Lock)`, `Trigger Clean Watch Reconnect`, and `Test Port 8999 API Ping`.",
            ),
            (
                "Completes All 12 Delta Sidebar Tabs In Exact Order",
                "Closes the 12-tab Delta workspace sequence (`01-FULL SCAN` through `12-TROUBLESHOOTING`) cleanly without intimidating terminal commands.",
            ),
        ],
        "right_header": "01. BRIDGE PORT 8999 DIAGNOSTICS",
        "right_badge": "97% • -62 DBM • PORT 8999",
        "right_badge_col": "#15803d",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">01. BRIDGE PORT 8999 DIAGNOSTICS</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">97% • -62 DBM • PORT 8999</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Bridge Health</span>'
            '<span style="font-family:monospace;color:#475569;">5010 (VEE) | 97% &amp; -62 dBm (&lt;1.5m)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">LISTENING</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">GATT Integrity</span>'
            '<span style="font-family:monospace;color:#475569;">17,508 deduplicated records (100% pass)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">SQLITE SAFE</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Recovery Buttons</span>'
            '<span style="font-family:monospace;color:#475569;">Radio Yield | Clean Reconnect | Port 8999 Ping</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">1-CLICK OPS</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • CONTINUOUS TRANSPORT RELIABILITY</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">Bridge Port 8999 Health = 100%   |   17,508 Deduplicated Records Verified</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> One-click Port 8999 API ping, Python BLE lock release, and clean reconnect resolve household link stalls in seconds without losing stored records.'
            '</div>'
        ),
        "narration": (
            "Completing all 12 Delta workstation tabs is 12-TROUBLESHOOTING. Section 01 checks the Port 8999 Bluetooth Bridge live on screen—showing model 5010 at minus 62 dBm signal strength, 17,508 deduplicated records at 100 percent GATT integrity, and one-click buttons for radio yield, clean reconnect, and Port 8999 API ping."
        ),
    },
    82: {
        "title": "12-TROUBLESHOOTING (Section 02): Watch Wake, 5s Reset & Dual-Watch Isolation",
        "desc": (
            "Section 02 (`Hardware Recovery Procedures`) walks calmly through Screen Wake, Magnetic Charger 5-Second Hard Reset, and `H8 (VX001)` vs `5010 (VEE)` dual-watch isolation."
        ),
        "bullets": [
            (
                "Step 1: Watch Screen Wake Before BLE Pairing",
                "Smartwatches enter ultra-low-power BLE sleep when the AMOLED screen goes dark; pressing the side button or raising your wrist wakes advertising immediately.",
            ),
            (
                "Step 2: Magnetic Charger 5-Second Hard Reset",
                "If a watch refuses GATT connection, attaching the magnetic USB charger for 5 seconds power-cycles the BLE microcontroller without clearing buffered health memory.",
            ),
            (
                "Step 3: Dual-Watch Profile Isolation (H8 vs 5010)",
                "Automatically separates `H8_VX001` from `VEE_5010` telemetry cleanly so households using multiple compatible watches never mix readings before mobile sync.",
            ),
        ],
        "takeaway": (
            "Clear three-step watch recovery—screen wake, 5-second magnetic reset, and H8/5010 profile isolation—prevents data rollovers or dropped syncs."
        ),
        "right_header": "02. HARDWARE RECOVERY STEPS 1–3",
        "right_badge": "WAKE • 5S RESET • H8/5010",
        "right_badge_col": "#15803d",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">02. HARDWARE RECOVERY STEPS 1–3</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">WAKE • 5S RESET • H8/5010</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Step 1: Screen Wake</span>'
            '<span style="font-family:monospace;color:#475569;">Illuminate AMOLED face before BLE pairing</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">WAKE RADIO</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Step 2: 5s Hard Reset</span>'
            '<span style="font-family:monospace;color:#475569;">Magnetic USB cable for 5s (keeps stored RAM)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">SAFE REBOOT</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Step 3: Dual Watch ID</span>'
            '<span style="font-family:monospace;color:#475569;">Isolates H8_VX001 from 5010 VEE_5010 cleanly</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ZERO MIXING</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • WATCH MEMORY RETENTION</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">NVRAM Flash Buffers Retained Across 5s Magnetic Charger Cycle (0 Loss)</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Three clear recovery steps ensure seniors keep watch radio links healthy and dual devices strictly separated without technical support.'
            '</div>'
        ),
        "narration": (
            "Section 02 right below lays out three calm hardware recovery steps—waking the watch screen before pairing, attaching the magnetic USB charger for 5 seconds when a radio stalls without erasing stored vitals, and keeping H8 and 5010 watch profiles cleanly isolated before exploring the Mobile Companion next."
        ),
    },
}


def patch_standalone(path: pathlib.Path, slide_num: int, cfg: dict, is_mirror: bool):
    text = path.read_text(encoding="utf-8")

    if "title" in cfg:
        t_esc = html.escape(cfg["title"])
        text, n = re.subn(
            r"(<title>Slide )\d{2}(: ).*?(</title>)",
            lambda m: f"{m.group(1)}{slide_num:02d}{m.group(2)}{t_esc}{m.group(3)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: <title> missing in {path}"
        text, n = re.subn(
            r'(<div class="slide-title">).*?(</div>)',
            lambda m: f"{m.group(1)}{t_esc}{m.group(2)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: .slide-title missing in {path}"

    if "desc" in cfg:
        d_html = re.sub(r"`([^`]+)`", r"<code>\1</code>", cfg["desc"])
        text, n = re.subn(
            r'(<div class="slide-desc">).*?(</div>)',
            lambda m: f"{m.group(1)}{d_html}{m.group(2)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: .slide-desc missing in {path}"

    if "tab_screenshot" in cfg:
        img_src = cfg["tab_screenshot"] if is_mirror else f"../{cfg['tab_screenshot']}"
        text, n = re.subn(
            r'(<div class="left-screenshot-viewport"[^>]*>\s*<img\s+src=")[^"]+(")',
            lambda m: f"{m.group(1)}{img_src}{m.group(2)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: img src missing in {path}"

    if "tab_title" in cfg:
        tt_esc = html.escape(cfg["tab_title"])
        text, n = re.subn(
            r'(<div class="left-screenshot-header">\s*<span[^>]*>).*?(</span>)',
            lambda m: f"{m.group(1)}{tt_esc}{m.group(2)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: left-screenshot-header missing in {path}"
        text = re.sub(
            r'(alt=")[^"]*(")',
            lambda m: f"{m.group(1)}{tt_esc}{m.group(2)}",
            text, count=1,
        )

    if "bullets" in cfg:
        for idx, (label, body) in enumerate(cfg["bullets"]):
            pat = rf'(<div class="bullet-item bullet-item-{idx}" data-idx="{idx}">\s*).*?(\s*</div>)'
            rep = f'<strong style="color: #0284c7;">{html.escape(label)}:</strong> {body}'
            text, n = re.subn(pat, lambda m: f"{m.group(1)}{rep}{m.group(2)}", text, count=1, flags=re.S)
            assert n == 1, f"Slide {slide_num}: bullet {idx} missing in {path}"

    if "takeaway" in cfg:
        pat = r'(<strong style="color: #15803d;">Key Takeaway:</strong>\s*).*?(\s*</div>)'
        text, n = re.subn(
            pat,
            lambda m: f"{m.group(1)}{html.escape(cfg['takeaway'])}{m.group(2)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: takeaway missing in {path}"

    if "right_html" in cfg:
        vc_idx = text.find('<div class="visual-card">')
        footer_idx = text.find('<div class="slide-footer">')
        assert vc_idx != -1 and footer_idx != -1 and vc_idx < footer_idx, f"Slide {slide_num}: visual-card boundary missing"
        badge_col = cfg.get("right_badge_col", "#0284c7")
        hdr = html.escape(cfg["right_header"])
        badge = html.escape(cfg["right_badge"])
        new_vc = (
            f'<div class="visual-card">\n'
            f'          <div class="card-header-strip">\n'
            f'            <span>{hdr}</span>\n'
            f'            <span style="background: {badge_col}; color: #ffffff; font-size: 0.57rem; padding: 2px 6px; border-radius: 3px;">{badge}</span>\n'
            f'          </div>\n'
            f'          {cfg["right_html"]}\n'
            f'        </div>\n'
            f'      </div>\n'
            f'    </div>\n\n    '
        )
        text = text[:vc_idx] + new_vc + text[footer_idx:]

    for old_s, new_s in cfg.get("html_replacements", []):
        if old_s in text:
            text = text.replace(old_s, new_s)

    path.write_text(text, encoding="utf-8")


def main():
    prev_txt = PREVIEW_PATH.read_text(encoding="utf-8")
    m = re.search(r"(const slides\s*=\s*)(\[.*?\])(;\s*\n)", prev_txt, re.S)
    assert m, "Could not locate const slides = [...] in preview.html"
    slides = json.loads(m.group(2))
    assert len(slides) == 96

    for num, cfg in SLIDE_UPDATES.items():
        s = slides[num - 1]
        assert s["id"] == num
        for k in ("title", "desc", "right_header", "right_badge", "right_badge_col", "right_html", "takeaway", "tab_screenshot", "tab_title", "narration"):
            if k in cfg:
                s[k] = cfg[k]
        if "bullets" in cfg:
            s["bullets"] = [[lbl, re.sub(r"<[^>]+>", "", body)] for lbl, body in cfg["bullets"]]
        for old_s, new_s in cfg.get("html_replacements", []):
            old_u = html.unescape(old_s)
            new_u = html.unescape(new_s)
            s["bullets"] = [[b[0].replace(old_u, new_u), b[1].replace(old_u, new_u)] for b in s.get("bullets", [])]
            if "right_html" in s and s["right_html"]:
                s["right_html"] = s["right_html"].replace(old_s, new_s)
            if "right_badge" in s and s["right_badge"]:
                s["right_badge"] = s["right_badge"].replace(old_u, new_u)

        patch_standalone(ROOT / "slides" / f"slide_{num:02d}.html", num, cfg, is_mirror=False)
        mirror = ROOT / f"slide_{num:02d}.html"
        if mirror.exists():
            patch_standalone(mirror, num, cfg, is_mirror=True)

    serialized = json.dumps(slides, indent=2, ensure_ascii=False)
    PREVIEW_PATH.write_text(prev_txt[:m.start(2)] + serialized + prev_txt[m.end(2):], encoding="utf-8")

    # Regenerate TRANSCRIPT.md and NARRATION_QA.md cleanly
    t_lines = [
        "# BFM Biometric Function Monitor — Delta 96-Slide Presentation Transcript\n\n",
        "**Platform:** BFM Biometric Function Monitor (`delta.00.01.0012` • Independent Open-Source)  \n",
        "**Slides:** 96 slides (Usage-Ordered Tabs `01-FULL SCAN` -> `12-TROUBLESHOOTING`)  \n\n---\n\n",
    ]
    qa_lines = [
        "# BFM Delta Narration QA (96 Slides • `en-AU-NatashaNeural`)\n\n",
        "Every slide is synchronized 1:1 across left visual/SVG/screenshot, right bullet panel, and voice MP3.\n\n",
    ]
    for s in slides:
        t_lines.append(f"## Slide {s['id']:02d}: {s['title']}\n\n")
        t_lines.append(f"- **Section:** {s['module']}  \n")
        t_lines.append(f"- **Visual:** `{s.get('tab_screenshot', '')}` (`{s.get('tab_title', '')}`)  \n")
        t_lines.append(f"- **Key Takeaway:** {s.get('takeaway', '')}\n\n")
        t_lines.append(f"> {s['narration']}\n\n")

        qa_lines.append(f"### Slide {s['id']:02d} — {s['module']} | {s['title']}\n\n")
        qa_lines.append(f"{s['narration']}\n\n")

    TRANSCRIPT_PATH.write_text("".join(t_lines), encoding="utf-8")
    QA_PATH.write_text("".join(qa_lines), encoding="utf-8")

    # Sanity checks across all 96 slides
    forb = re.compile(r"\b(google|veepoo|fitaos|sponsor)\b", re.I)
    for num in range(1, 97):
        stxt = (ROOT / "slides" / f"slide_{num:02d}.html").read_text(encoding="utf-8")
        assert not forb.search(stxt), f"Forbidden term in slide_{num:02d}.html"
        assert not forb.search(slides[num - 1]["narration"]), f"Forbidden term in narration {num:02d}"
    for num in SLIDE_UPDATES:
        stxt = (ROOT / "slides" / f"slide_{num:02d}.html").read_text(encoding="utf-8")
        assert "<s " not in stxt and "<del" not in stxt, f"Stale strikethrough remains in slide_{num:02d}.html"
    narration_synth = sorted([k for k, v in SLIDE_UPDATES.items() if "narration" in v])
    print("SUCCESS: Synchronized Slides", sorted(SLIDE_UPDATES.keys()))
    print("MP3 re-synthesis needed:", narration_synth)


if __name__ == "__main__":
    main()
