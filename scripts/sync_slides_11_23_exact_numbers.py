#!/usr/bin/env python3
"""
Surgically align Slides 11-23 right-pane HTML, preview.html JSON, TRANSCRIPT.md,
NARRATION_QA.md, and slide_XX.html mirrors 1:1 with exact values shown in the
left-pane screenshots of D:/JVEEPOO/Delta/presentation.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(r"D:\JVEEPOO\Delta\presentation")
PREVIEW_PATH = ROOT / "preview.html"
TRANSCRIPT_PATH = ROOT / "TRANSCRIPT.md"
QA_PATH = ROOT / "NARRATION_QA.md"

UPDATES = {
    12: {
        "module": "Tab 01: 01-FULL SCAN",
        "desc": (
            "One green button sequences Optical Glucose (179 mg/dL), Temp (94.6°F), "
            "BP (129/86 mmHg), SpO2 (98%), Pulse (79 BPM), and HRV (41 ms) calmly without lockouts."
        ),
        "bullets": [
            (
                "Non-Interfering Sensor Sequence",
                "Completes Glucose (179 mg/dL) -> Thermal (94.6°F) -> BP (129/86 mmHg) -> "
                "SpO2 (98%) -> Heart Rate (79 BPM) -> HRV (41 ms) cleanly at 100%.",
            ),
            (
                "Clear Progress HUD & Countdown",
                "Displays 100% completion across all six cards plus Sync Watch Dial (164 mg/dL) "
                "quick-trigger while preventing motion errors.",
            ),
            (
                "Safe One-Click Cancellation",
                "Clean Cancel Sequence button lets users pause comfortably anytime without corrupting stored records.",
            ),
        ],
        "takeaway": (
            "Guided sequential scanning gives families hospital-grade multi-sensor readings from a single button click."
        ),
        "right_badge": "6 STAGES • 100%",
        "right_badge_col": "#0284c7",
        "right_header": "TAB 01 PIPELINE TIMELINE",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">TAB 01 PIPELINE TIMELINE</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">6 STAGES • 100%</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Pipeline Stages</span>'
            '<span style="font-family:monospace;color:#475569;">179 mg/dL | 94.6°F | 129/86 | 98% | 79 BPM | 41 ms</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ALL 100% READY</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Quick Action</span>'
            '<span style="font-family:monospace;color:#475569;">Sync Watch Dial (164 mg/dL) trigger</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">TOP RIBBON</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Cancel Control</span>'
            '<span style="font-family:monospace;color:#475569;">Safe abort without half-written junk</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">USER SAFE</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • SEQUENTIAL SENSOR INVARIANT</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">T_total = sum(i=1..6) tau_i   where optical cross-talk = 0 during serial lock</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Running optical wavelengths sequentially eliminates LED photonic interference and ensures repeatable resting capillary conditions.'
            '</div>'
        ),
        "narration": (
            "We begin on Tab 01 Full Scan. Clicking Start Full Scan sequences all six core sensors cleanly one after another to 100 percent—showing 179 milligrams per deciliter optical glucose, 94.6 degrees body temperature, 129 over 86 blood pressure, 98 percent oxygen saturation, 79 beats per minute, and 41 milliseconds HRV—right beside the 164 milligram per deciliter Sync Watch Dial button."
        ),
    },
    13: {
        "module": "Tab 01: 01-FULL SCAN",
        "desc": (
            "Consolidated audit summary cards pairing exact numeric readings (`179 mg/dL`, `94.6°F`, `129/86`, `98% SpO2`, `79 BPM`, `41 ms`) with clinical status labels."
        ),
        "bullets": [
            (
                "Immediate Risk Categorization",
                "Stamps intuitive green/blue health tags: TIR Safe (60-200) at 179 mg/dL, Euvolemic at 94.6°F, Normotensive at 129/86 mmHg, and Optimal at 98% SpO2.",
            ),
            (
                "Hemodynamic Pulse Pressure Included",
                "Reports Pulse Pressure (43 mmHg from 129/86 mmHg), Mean Arterial Pressure (100.3 mmHg), and skin temp (81.7°F / 27.6°C) alongside 79 BPM and 41 ms HRV.",
            ),
            (
                "Instant Share Actions",
                "One-click Copy Summary or Print / PDF prepares a clean timestamped audit report (2026-12-12T19:30:00) right from Tab 01.",
            ),
        ],
        "takeaway": (
            "Pairing every measurement with instant target context helps families recognize healthy stability immediately."
        ),
        "right_badge": "ALL 6 VITAL CARDS",
        "right_badge_col": "#15803d",
        "right_header": "AUDIT CARD HEMODYNAMICS",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">AUDIT CARD HEMODYNAMICS</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">ALL 6 VITAL CARDS</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Glycemic Check</span>'
            '<span style="font-family:monospace;color:#475569;">179 mg/dL (TIR Safe 60–200 band)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">TIR SAFE</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Arterial &amp; Thermal</span>'
            '<span style="font-family:monospace;color:#475569;">129/86 mmHg (43 mmHg PP) | 94.6°F / 81.7°F skin</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">NORMOTENSIVE</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Oxygen, Pulse &amp; HRV</span>'
            '<span style="font-family:monospace;color:#475569;">98% SpO2 | 79 BPM | 41 ms HRV (Stress 9/100)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">BALANCED</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • HEMODYNAMIC CALCULUS</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">PP = 129 - 86 = 43 mmHg   |   MAP = 86 + (43 / 3) = 100.3 mmHg</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Pulse pressure (43 mmHg) and Mean Arterial Pressure (100.3 mmHg) confirm balanced arterial compliance and systemic perfusion.'
            '</div>'
        ),
        "narration": (
            "Directly below the pipeline sits the Consolidated Biometric Audit Report. Notice the exact six readings on screen: 179 milligrams per deciliter optical glucose inside safe range, 94.6 degrees core temperature with 81.7 degrees skin temperature, 129 over 86 blood pressure yielding a 43 millimeter pulse pressure and 100.3 Mean Arterial Pressure, 98 percent oxygen saturation, 79 beats per minute pulse, and 41 milliseconds HRV."
        ),
    },
    14: {
        "module": "Tab 01: 01-FULL SCAN",
        "desc": (
            "Automated plain-English synthesis unifying glycemic range (`168 mg/dL`), vascular tension (`124/82`), oxygenation (`97%`), temp (`96.1°F`), and HRV (`35 ms SDNN`)."
        ),
        "bullets": [
            (
                "Translates Isolated Numbers Into Context",
                "Connects 168 mg/dL (60–200 TIR), 124/82 mmHg (42 mmHg pulse pressure), 79 BPM, 97% SpO2, 96.1°F (86.9°F skin), and 35 ms SDNN (9/100 stress) into one clear paragraph.",
            ),
            (
                "Immediate Downstream Updates",
                "Finished full scans propagate immediately into 04-EXERCISE tiles and 05-REPORTS continuous charts.",
            ),
            (
                "Append-Only Historical Safety",
                "Every verified scan adds safely to your multi-month record without wiping earlier history.",
            ),
        ],
        "takeaway": (
            "Multi-vector synthesis closes the gap between raw sensor digits and practical human understanding."
        ),
        "right_badge": "CROSS-SYSTEM BRIDGE",
        "right_badge_col": "#0284c7",
        "right_header": "WHOLE-SYSTEM SCAN SYNTHESIS",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">WHOLE-SYSTEM SCAN SYNTHESIS</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">CROSS-SYSTEM BRIDGE</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Synthesis Panel</span>'
            '<span style="font-family:monospace;color:#475569;">168 mg/dL | 124/82 | 97% | 79 BPM | 96.1°F | 35 ms</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">PLAIN ENGLISH</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Cross-Tab Push</span>'
            '<span style="font-family:monospace;color:#475569;">Propagates to 04-Exercise &amp; 05-Reports</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">AUTOMATIC</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">History Mode</span>'
            '<span style="font-family:monospace;color:#475569;">Append-only longitudinal preservation</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ZERO LOSS</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • INTEGRATED WELLNESS VECTOR</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">||V_bio|| = weighted norm across normalized (Glucose, MAP, SpO2, Thermal, HRV)</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Evaluating multi-dimensional vital vectors together prevents tunnel vision on any single noisy reading.'
            '</div>'
        ),
        "narration": (
            "Scrolling down Tab 01 reveals Clinical Multi-Vector Synthesis—weaving 168 milligrams per deciliter glucose, 96.1 degrees temperature, 124 over 82 blood pressure, 97 percent oxygen saturation, 79 BPM pulse, and 35 millisecond HRV with a stress score of 9 out of 100 into clear plain English while pushing scans forward into Tab 04 Exercise."
        ),
    },
    15: {
        "module": "Tab 04: 04-EXERCISE",
        "desc": (
            "Nine synchronized tiles unite live vitals (`179 mg/dL`, `129/86`, `98%`) with `2,544` daily steps (`127%` goal), `1.11` miles & `-33 mg/dL` GLUT4 clearance."
        ),
        "bullets": [
            (
                "Vitals & Movement Side by Side",
                "Displays 179 mg/dL (eA1C 7.9%), 129/86 mmHg, 98% SpO2, 79 BPM / 41 ms HRV, and 94.6°F (81.7°F skin), plus 2,544 steps today.",
            ),
            (
                "Live Progress Toward 2,000-Step Senior Floor",
                "Computes 127% of the 2,000-step goal, 1.11 miles traveled, 102 kcal active energy expenditure, and estimated -33 mg/dL postprandial spike suppression.",
            ),
            (
                "1-Click Deep Timeline Jump",
                "Top-right button leaps cleanly into 05-REPORTS 360-degree synchronized tall chart whenever deeper context is needed.",
            ),
        ],
        "takeaway": (
            "Placing live vitals right alongside daily walking output turns 04-EXERCISE into the core daily movement station."
        ),
        "right_badge": "179 MG/DL / 2,544 STEPS",
        "right_badge_col": "#0284c7",
        "right_header": "04-EXERCISE LIVE COCKPIT",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">04-EXERCISE LIVE COCKPIT</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">179 MG/DL / 2,544 STEPS</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Live Vitals</span>'
            '<span style="font-family:monospace;color:#475569;">179 mg/dL | 129/86 | 98% | 79 BPM | 94.6°F</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">REAL-TIME</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Kinetic Totals</span>'
            '<span style="font-family:monospace;color:#475569;">2,544 Steps (127% of 2,000) | 1.11 mi | 102 kcal</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">WATCH SYNCED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Clearance Est.</span>'
            '<span style="font-family:monospace;color:#475569;">-33 mg/dL postprandial spike suppression</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">GLUT4 RATE</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • KINETIC CLEARANCE RATE</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">Delta G = G_pre - G_post   |   Mean Rate = dG/dt = -Delta G / Delta t_walk</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Exceeding the 2,000-step floor with 2,544 steps drives meaningful insulin-independent GLUT4 glucose clearance (-33 mg/dL).'
            '</div>'
        ),
        "narration": (
            "Now we step directly into Tab 04 Exercise. Across nine crisp live cards you read current vitals—179 glucose, 129 over 86 blood pressure, 98 percent oxygen, 79 BPM, and 94.6 degrees—paired directly beside 2,544 steps today at 127 percent of the 2,000-step goal, 1.11 miles walked, 102 kilocalories burned, and minus 33 milligrams per deciliter estimated GLUT4 clearance."
        ),
    },
    16: {
        "module": "Tab 02: 02-MEALS",
        "desc": (
            "Connecting insulin-independent post-meal GLUT4 walking (`2,544` steps, `-33 mg/dL`) with Breakfast (`0g`), Lunch (`0g`), Dinner (`25g`), and Snacks (`0g`) inside `02-MEALS`."
        ),
        "bullets": [
            (
                "Non-Insulin GLUT4 Muscle Clearance",
                "Post-meal walking pulls glucose into muscle without extra insulin—automatically paired from Tab 04 watch telemetry (2,544 steps, -33 mg/dL est.).",
            ),
            (
                "Daily Consumed Intake KPI Summary",
                "Tracks 25 / 135g Net Carbs, 19 / 75g Protein, 343 / 2,000 kcal, 17g Total Fat, and 5g Fiber across Breakfast (0g), Lunch (0g), Dinner (343 kcal, 25g net carbs), and Snacks (0g).",
            ),
            (
                "Cause-and-Effect Balance in One Tab",
                "Green compliance badge (ALL INTAKES MET DIABETIC GOALS ≤45G NET • ≤135G/DAY) pairs consumed dinner intake directly with GLUT4 walk clearance.",
            ),
        ],
        "takeaway": (
            "Pairing watch GLUT4 step clearance with exact window-by-window net carb totals proves how daily movement offsets food influx."
        ),
        "right_badge": "25G NET / -33 MG/DL WALK",
        "right_badge_col": "#15803d",
        "right_header": "GLUT4 & 4-WINDOW INTAKE LEDGER",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">GLUT4 &amp; 4-WINDOW INTAKE LEDGER</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">25G NET / -33 MG/DL WALK</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">GLUT4 Walk Window</span>'
            '<span style="font-family:monospace;color:#475569;">2,544 watch steps (-33 mg/dL est.)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">AUTO-SYNCED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Day Intake Totals</span>'
            '<span style="font-family:monospace;color:#475569;">25/135g Net | 19/75g Pro | 343/2,000 kcal | 17g Fat | 5g Fib</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">WITHIN GOAL</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Meal Breakdown</span>'
            '<span style="font-family:monospace;color:#475569;">Bkfst 0g | Lunch 0g | Dinner 25g (343 kcal) | Snacks 0g</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ALL GOALS MET</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • INTAKE VS GLUT4 CLEARANCE</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">dG/dt = Influx(C_net = 25g) - k_GLUT4 * I_walk(t) * [Glucose(t)]</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> First-order muscle glucose contraction uptake directly counteracts postprandial carbohydrate influx, keeping net excursions below renal and vascular ceilings.'
            '</div>'
        ),
        "narration": (
            "Inside Tab 02 Meals, the Daily Intake Summary connects directly with post-meal GLUT4 walking clearance. Notice today's exact windows on screen: Breakfast 0, Lunch 0, Snacks 0, and Dinner 1 item at 343 kilocalories and 25 grams net carbs out of 135 daily grams, alongside 19 grams protein, 17 grams fat, and 5 grams fiber—meeting diabetic targets cleanly."
        ),
    },
    17: {
        "module": "Tab 02: 02-MEALS",
        "desc": (
            "Integrated 24-hour hydration chart inside `02-MEALS` showing `24.0 fl oz (710 mL)` logged (`38%` of `64 fl oz` target) with Hydration Attention Needed alert."
        ),
        "bullets": [
            (
                "Why Hydration Protects Glycemic Accuracy",
                "Insufficient fluid intake concentrates plasma glucose and raises blood viscosity, distorting both capillary and optical tests.",
            ),
            (
                "Honest Stepwise Zero-to-Intake Curve",
                "Remains honestly at 0 oz through the day until 24.0 fl oz (710 mL) of water is logged at dinner, displaying 38% of senior target and a Hydration Attention Needed badge.",
            ),
            (
                "Clear 64 oz Reference Ceiling",
                "Dashed 64 fl oz (2,000 mL) target line makes the remaining 40.0 fl oz needed immediately visible at a glance.",
            ),
        ],
        "takeaway": (
            "Prompting steady daytime hydration early prevents dehydration-driven blood sugar concentration spikes."
        ),
        "right_badge": "24.0 / 64 FL OZ (38%)",
        "right_badge_col": "#0284c7",
        "right_header": "24H DIABETIC FLUID PROGRESSION",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">24H DIABETIC FLUID PROGRESSION</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">24.0 / 64 FL OZ (38%)</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Senior Target</span>'
            '<span style="font-family:monospace;color:#475569;">64 fl oz (2,000 mL) dashed reference line</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">REFERENCE</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Logged Fluid</span>'
            '<span style="font-family:monospace;color:#475569;">24.0 fl oz (710 mL) • 38% -> 40.0 oz remaining</span>'
            '<span style="background:#fef2f2;border:1px solid #fca5a5;color:#dc2626;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ATTENTION NEEDED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Metabolic Role</span>'
            '<span style="font-family:monospace;color:#475569;">Stabilizes plasma volume &amp; optical SNR</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">RENAL SUPPORT</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • DILUTION CONCENTRATION</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">G(t) = Mass_glucose / V_plasma(Hydration)   -&gt;   dG/dV &lt; 0</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Decreasing plasma volume through dehydration concentrates solute mass proportionally; maintaining &gt;= 64 fl oz stabilizes effective distribution volume.'
            '</div>'
        ),
        "narration": (
            "Just beneath the meal cards sits the 24-Hour Fluid Progression chart targeting 64 fluid ounces daily. Notice Pure Zero-Data honesty across the day: the line stays faithfully at zero until your logged 24 fluid ounces at dinner—38 percent of target, 710 milliliters—triggering a gentle Hydration Attention Needed flag while 40 ounces remain."
        ),
    },
    18: {
        "module": "Tab 02: 02-MEALS",
        "desc": (
            "Section 03 of `02-MEALS` lists every timestamped meal (`343 kcal`, `24.6g` net carbs latest)—leaving `110g` carb and `1,657 kcal` daily headroom."
        ),
        "bullets": [
            (
                "Reverse-Chronological Audit History",
                "LATEST card (2026-12-12 17:41:33): Steak 4 oz, Baked Potato w/ Sour Cream & Cheese 4 oz, Salad 3 oz, Water 24 oz — 24.6g Net Carbs, 18.7g Protein, 343 kcal, GL 13 (Safe Low-Med); below it, Sunday Breakfast 1 (2026-12-06 09:23:45) at 40.5g Net Carbs, 17.3g Protein, 586 kcal, GL 21.",
            ),
            (
                "Clean One-Click Entry Correction",
                "Individual Delete buttons on every meal card and a top Clear Journal button remove mistaken logs cleanly without technical steps.",
            ),
            (
                "Natural Handoff Into Section 01 Planner",
                "Seeing remaining daily budget (110g net carbs / 1,657 kcal left out of 135g / 2,000 kcal) guides smart upcoming choices in Section 01 of 02-MEALS.",
            ),
        ],
        "takeaway": (
            "Clean chronological intake logs paired with 110g net carb remaining headroom make meal planning stress-free right inside Tab 02."
        ),
        "right_badge": "110G NET REMAINING",
        "right_badge_col": "#15803d",
        "right_header": "ITEMIZED NUTRITION LEDGER",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#15803d;">ITEMIZED NUTRITION LEDGER</span>'
            '<span style="background:#15803d;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">110G NET REMAINING</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Latest Entry</span>'
            '<span style="font-family:monospace;color:#475569;">Steak/Potato/Salad (17:41) • 24.6g Net | 343 kcal | GL 13</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">GOAL MET</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Prior Logged</span>'
            '<span style="font-family:monospace;color:#475569;">Sunday Breakfast 1 (12-06) • 40.5g Net | 586 kcal | GL 21</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">SORTED NEWEST</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Daily Buffer</span>'
            '<span style="font-family:monospace;color:#475569;">110g net carbs / 1,657 kcal remaining today</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#15803d;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">135G CEILING</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • CUMULATIVE REMAINING BUDGET</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">B_rem(t) = B_target - integral_0^t r_intake(tau) d(tau) = 110g net</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #15803d;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Integrating cumulative intake (25g net, 343 kcal) against a fixed daily ceiling shows 110g net carbs remaining objectively.'
            '</div>'
        ),
        "narration": (
            "At the bottom of Tab 02 Meals lies the Chronological Meal Journal—listing tonight's Steak, Baked Potato, Salad, and 24-ounce Water entry at 24.6 grams net carbs, 343 kilocalories, and Glycemic Load 13 alongside earlier logs like Sunday Breakfast at 40.5 grams net and 586 kilocalories—leaving 110 grams net carbs and 1,657 kilocalories of daily headroom."
        ),
    },
    19: {
        "module": "Tab 02: 02-MEALS",
        "desc": (
            "Side-by-side Step 1 workflow: Pathway A 1-click Saved Meal Pantry (24 reusable USDA-grounded templates with Edit/Delete) paired with Pathway B text (`Snack Strawberry Vanilla Granola`), Voice Order, Plate Photo & `16 fl oz` hydration."
        ),
        "bullets": [
            (
                "Pathway A: 1-Click Saved Meal Pantry",
                "Reuses your saved daily breakfast, lunch, dinner, and snack templates instantly with dedicated Edit Selected Meal and Delete Selected Meal controls — 24 USDA-grounded templates in the Delta Pantry.",
            ),
            (
                "Pathway B: Uncluttered Zero-PHI Meal Query",
                "Clean natural-language box accepting typed dishes (e.g., Snack Strawberry Vanilla Granola), Voice Order dictation, Menu/Plate Photo upload, and 16 fl oz beverage input — decomposing locally via USDA SR Legacy & OpenFoodFacts with zero external PHI exposure.",
            ),
            (
                "Non-Consumption Pre-Choice Coach",
                "Evaluator stays honestly in Ready state (-- KCAL / -- G) until you click Estimate, and never alters today's live calorie total until you click Consume Now in Step 3.",
            ),
        ],
        "takeaway": (
            "Keeping 24 one-click saved favorites beside a zero-PHI local USDA/OpenFoodFacts estimator avoids repetitive entry and prevents cloud data leaks."
        ),
        "right_badge": "24 SAVED • ZERO PHI",
        "right_badge_col": "#0284c7",
        "right_header": "STEP 1: PANTRY & CLEAN INPUTS",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">STEP 1: PANTRY &amp; CLEAN INPUTS</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">24 SAVED • ZERO PHI</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Pathway A</span>'
            '<span style="font-family:monospace;color:#475569;"><span style="color:#0284c7;font-weight:700;">24</span> Saved Meals • 1-Click + Edit/Delete</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">MEAL PANTRY</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Pathway B</span>'
            '<span style="font-family:monospace;color:#475569;">Text + Voice + Photo | <span style="color:#0284c7;font-weight:700;">USDA/OFF Local</span></span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ZERO PHI</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Hydration &amp; Pre-State</span>'
            '<span style="font-family:monospace;color:#475569;">16.0 fl oz (473 mL) | Honest -- kcal pre-run</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">ZERO COST</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • OPTIMAL PORTION SEARCH</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">Choose Portion x minimizing  |G_peak(x) - G_target|  subject to C_net(x) &lt;= 45g</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Solving portion sizing constraints locally before ingestion flattens postprandial excursions far more reliably than post-hoc medication tweaks.'
            '</div>'
        ),
        "narration": (
            "Section 01 of Tab 02 Meals shifts focus from past logs to planning upcoming choices cleanly before taking a single bite. Pathway A lets you reuse twenty-four USDA-grounded saved meal templates in one click with Edit and Delete controls, alongside Pathway B accepting text like Snack Strawberry Vanilla Granola, voice, or photo with sixteen fluid ounces of beverage before running an estimate."
        ),
    },
    20: {
        "module": "Tab 02: 02-MEALS",
        "desc": (
            "Live evaluation of Cottage Cheese 3 oz, Chicken 3 oz, Garlic Bread 2 oz, Green Beans &amp; Corn 3 oz (`466 kcal`, `34.7g` net carbs vs `45g` limit, `GL 18` Safe Low-Med), `16.0 fl oz` hydration buffer &amp; 21-minute GLUT4 walk."
        ),
        "bullets": [
            (
                "Seven Live Macro & Glycemic Load Tiles",
                'Grounded USDA SR Legacy sum displays <span style="color:#0284c7;font-weight:700;">466 kcal Calories, 34.7g Net Carbs (within 45g max), 38.5g Total Carbs, 3.8g Fiber, 43.7g Protein, 15.3g Fat, and GL 18 (Safe Low-Med)</span>.',
            ),
            (
                "Exact Shared-Ounce & 28.35g Conversion",
                '<span style="color:#0284c7;font-weight:700;">Automatically splits paired items like green beans and corn 3 oz into 1.5 oz (43g) each with exact gram scaling and zero hallucinated filler foods.</span>',
            ),
            (
                "Local AI Coaching + 16.0 fl oz & Post-Meal GLUT4 Walk",
                "Pairs 16.0 fl oz (473 mL) hydration buffering (-10 to -16 mg/dL peak attenuation) directly with a 21-minute brisk post-meal walk predicting a safe 128 mg/dL peak.",
            ),
        ],
        "takeaway": (
            "Reviewing all 7 USDA-grounded macro tiles, fluid attenuation, and GLUT4 walk timing BEFORE eating removes diabetes guesswork."
        ),
        "right_badge": "466 KCAL • 34.7G NET",
        "right_badge_col": "#0284c7",
        "right_header": "PRE-CHOICE METABOLIC COST",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#0284c7;">PRE-CHOICE METABOLIC COST</span>'
            '<span style="background:#0284c7;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">466 KCAL • 34.7G NET</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Live Macro Strip</span>'
            '<span style="font-family:monospace;color:#475569;"><span style="color:#0284c7;font-weight:700;">466 kcal | 34.7g Net | 43.7g Pro | GL 18</span></span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">7 LIVE CHIPS</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">USDA Grounding</span>'
            '<span style="font-family:monospace;color:#475569;"><span style="color:#0284c7;font-weight:700;">SR Legacy #173417, #171477, #174926, #169961, #169998</span></span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">EXACT OZ-&gt;G</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Clinical Rx</span>'
            '<span style="font-family:monospace;color:#475569;">Meets &lt;=45g net ceiling + 21m GLUT4 walk (128 peak)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#0284c7;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">PRE-PLANNED</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • GLYCEMIC LOAD &amp; FIBER NET</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">C_net = C_total - C_fiber = 38.5g - 3.8g = 34.7g   |   GL = 18 (Safe Low-Med)   |   Buffer = -10 to -16 mg/dL</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #0284c7;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Combining exact ounce-to-gram net carbohydrate subtraction with GL weighting and pre-meal fluid buffering predicts postprandial excursion amplitude reliably.'
            '</div>'
        ),
        "narration": None,  # Slide 20 narration already matches 100%
    },
    21: {
        "module": "Tab 02: 02-MEALS",
        "desc": (
            "Pinning exact Sultan, WA `98294` entries visible in Pantry (`Bubba's Restaurant`: `75g Net Carb` Burger dip + Diet Coke 32 oz; `4-pc Chicken strip basket`) while refusing to guess un-estimated inputs (`--`)."
        ),
        "bullets": [
            (
                "Local Zip-Code Outlet Precision (98294)",
                "Pathway A directly highlights Bubba's Restaurant in Sultan, WA 98294—flagging 'Burger dip 4 oz no fries, diet Coke 32oz' with an amber warning at 75g Net Carbs vs the 45g ceiling, alongside the 4-piece chicken strip basket.",
            ),
            (
                "Regional Franchise Verification",
                "Pairs local independent outlets in 98294 with published chain disclosures (e.g., Taco Time NW Fiesta Platter at 520 kcal / 33g net carbs) instead of generic estimates.",
            ),
            (
                "Transparent Refusal to Guess Unknowns",
                "When Pathway B holds an un-run dish ('Snack Strawberry Vanilla Granola' + 16.0 fl oz), macro tiles stay honestly blank ('--')—never inventing fake numbers.",
            ),
        ],
        "takeaway": (
            "Flagging 75g net carb local restaurant orders while refusing fake guesses protects insulin-sensitive users everywhere they dine."
        ),
        "right_badge": "ZIP 98294 • 75G FLAG",
        "right_badge_col": "#d97706",
        "right_header": "GEO-LOCATED MENU PRECISION",
        "right_html": (
            '<div style="background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:6px;padding:7px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid #cbd5e1;padding-bottom:3px;margin-bottom:5px;">'
            '<span style="font-family:monospace;font-size:0.70rem;font-weight:800;color:#d97706;">GEO-LOCATED MENU PRECISION</span>'
            '<span style="background:#d97706;color:#fff;font-family:monospace;font-size:0.58rem;font-weight:800;padding:2px 6px;border-radius:3px;">ZIP 98294 • 75G FLAG</span>'
            '</div>'
            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:5px;overflow:hidden;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Bubba&#x27;s (Sultan 98294)</span>'
            '<span style="font-family:monospace;color:#475569;">Burger dip 4 oz, Diet Coke 32 oz = 75g Net Carb</span>'
            '<span style="background:#fffbeb;border:1px solid #fcd34d;color:#d97706;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">AMBER &gt;45G</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Regional Chains</span>'
            '<span style="font-family:monospace;color:#475569;">Verified disclosures (e.g., Fiesta Platter 520 kcal / 33g)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#d97706;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">GEO-ANCHORED</span>'
            '</div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 8px;border-bottom:1px solid #e2e8f0;font-size:0.73rem;">'
            '<span style="font-weight:700;color:#1e293b;">Un-Run Input Policy</span>'
            '<span style="font-family:monospace;color:#475569;">Tiles remain -- until Estimate runs (0 mocks)</span>'
            '<span style="background:#f1f5f9;border:1px solid #cbd5e1;color:#d97706;font-family:monospace;font-size:0.63rem;font-weight:800;padding:1px 5px;border-radius:3px;">HONEST ZERO</span>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#f0fdf4;border:1.5px solid #86efac;border-radius:5px;padding:6px 9px;">'
            '<div style="font-family:monospace;font-size:0.65rem;font-weight:800;color:#15803d;margin-bottom:2px;">PHYSICIAN CALCULUS &amp; MEASUREMENT FITNESS • ESTIMATION ERROR BOUND</div>'
            '<div style="font-family:monospace;font-size:0.74rem;font-weight:700;color:#0f172a;line-height:1.35;">|C_est - C_true| -&gt; 0 under pinned disclosure vs +/- 40g in generic averages</div>'
            '</div>'
            '</div>'
            '<div style="margin-top:6px;background:#eff6ff;border-left:3.5px solid #d97706;padding:6px 9px;border-radius:4px;font-size:0.72rem;color:#1e3a8a;line-height:1.35;">'
            '<strong>Clinical Significance:</strong> Catching a 75g net carb local restaurant plate before ordering avoids unexpected +60 mg/dL post-restaurant glucose excursions.'
            '</div>'
        ),
        "narration": (
            "Look right inside Pathway A on screen to see geo-located restaurant precision in Sultan, Washington, zip 98294. Bubba's Restaurant Burger Dip with a 32-ounce Diet Coke is flagged clearly in amber at 75 grams net carbs alongside the 4-piece chicken strip basket, pairing local outlet facts and verified chain disclosures while keeping un-run boxes at honest dashes rather than guessing."
        ),
    },
    22: {
        "module": "Tab 02: 02-MEALS",
        "narration": (
            "Here in the Recipe Bill of Materials for zip code 98294, ingredients are organized straight by grocery aisle alongside diabetic and net carb impact—with zero price clutter—paired directly with Fred Meyer and QFC at 2.8 miles, Safeway and Albertsons at 4.1 miles, and Walmart and WinCo at 5.9 miles ready to print or copy."
        ),
    },
    23: {
        "module": "Tab 02: 02-MEALS",
        "bullets": [
            (
                "Simple Harm-Reduction Swaps",
                "Step 2 illustrates easy trades right on screen: swapping Mexi-Fries for fresh side salad (-42g net carbs) or choosing unsweetened tea (-65g sugar).",
            ),
            (
                "Tweak & Re-Assess Iteratively",
                "Lets users tweak ingredients repeatedly or review clinical ADA trades until metabolic impact turns green.",
            ),
            (
                "Step 3 Actions & Longitudinal Trajectory",
                "Add Meal or Snack to Pantry, Consume Now, or inspect the 13-lane chart — showing 98.8% Time-In-Range (60–200), 139 mg/dL baseline, and a flattened 168 mg/dL peak vs 195 mg/dL unmitigated.",
            ),
        ],
        "narration": (
            "If a meal lands above target, Step 2 suggests swaps—trading Mexi-Fries for side salad saves 42 grams net carbs, or switching to unsweetened tea saves 65 grams sugar—before Step 3 lets you add to Pantry, consume now, or inspect the chart below showing 98.8 percent Time-In-Range and a flattened 168 milligram per deciliter peak versus 195 unmitigated."
        ),
    },
}


def patch_standalone_slide(path: pathlib.Path, slide_num: int, cfg: dict, is_mirror: bool):
    text = path.read_text(encoding="utf-8")

    if "module" in cfg:
        new_mod = html.escape(cfg["module"])
        text, n = re.subn(
            r'(<div class="module-badge">).*?(</div>)',
            lambda m: f"{m.group(1)}{new_mod}{m.group(2)}",
            text,
            count=1,
            flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: module-badge not found in {path}"

    if "desc" in cfg:
        # Format backticks in desc as <code>...</code> if any, matching other slides
        desc_html = re.sub(r"`([^`]+)`", r"<code>\1</code>", cfg["desc"])
        text, n = re.subn(
            r'(<div class="slide-desc">).*?(</div>)',
            lambda m: f"{m.group(1)}{desc_html}{m.group(2)}",
            text,
            count=1,
            flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: slide-desc not found in {path}"

    if "bullets" in cfg:
        for idx, (label, body) in enumerate(cfg["bullets"]):
            pat = rf'(<div class="bullet-item bullet-item-{idx}" data-idx="{idx}">\s*).*?(\s*</div>)'
            rep = f'<strong style="color: #0284c7;">{html.escape(label)}:</strong> {body}'
            text, n = re.subn(pat, lambda m: f"{m.group(1)}{rep}{m.group(2)}", text, count=1, flags=re.S)
            assert n == 1, f"Slide {slide_num}: bullet {idx} not found in {path}"

    if "takeaway" in cfg:
        pat = r'(<strong style="color: #15803d;">Key Takeaway:</strong>\s*).*?(\s*</div>)'
        text, n = re.subn(
            pat,
            lambda m: f"{m.group(1)}{html.escape(cfg['takeaway'])}{m.group(2)}",
            text,
            count=1,
            flags=re.S,
        )
        assert n == 1, f"Slide {slide_num}: takeaway not found in {path}"

    if "right_html" in cfg:
        # Update outer visual-card card-header-strip badge too if present
        vc_pat = (
            r'(<div class="visual-card">\s*<div class="card-header-strip">\s*<span>)'
            r'.*?(</span>\s*<span[^>]*>).*?(</span>\s*</div>\s*).*?(\s*</div>\s*</div>\s*<div class="slide-footer">)'
        )
        def _vc_rep(m):
            hdr = html.escape(cfg["right_header"])
            badge = html.escape(cfg["right_badge"])
            return f"{m.group(1)}{hdr}{m.group(2)}{badge}{m.group(3)}{cfg['right_html']}\n        {m.group(4).lstrip()}"

        # Wait: let's match up to the closing </div> of visual-card carefully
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

    path.write_text(text, encoding="utf-8")


def main():
    prev_txt = PREVIEW_PATH.read_text(encoding="utf-8")
    m = re.search(r'(const slides\s*=\s*)(\[.*?\])(;\s*\n)', prev_txt, re.S)
    assert m, "Could not locate const slides = [...] in preview.html"
    slides = json.loads(m.group(2))

    for num, cfg in UPDATES.items():
        s = slides[num - 1]
        assert s["id"] == num
        if "module" in cfg:
            s["module"] = cfg["module"]
        if "desc" in cfg:
            s["desc"] = cfg["desc"]
        if "bullets" in cfg:
            s["bullets"] = [[lbl, re.sub(r"<[^>]+>", "", body)] for lbl, body in cfg["bullets"]]
        if "takeaway" in cfg:
            s["takeaway"] = cfg["takeaway"]
        if "right_header" in cfg:
            s["right_header"] = cfg["right_header"]
        if "right_badge" in cfg:
            s["right_badge"] = cfg["right_badge"]
        if "right_badge_col" in cfg:
            s["right_badge_col"] = cfg["right_badge_col"]
        if "right_html" in cfg:
            s["right_html"] = cfg["right_html"]
        if cfg.get("narration"):
            s["narration"] = cfg["narration"]

        patch_standalone_slide(ROOT / "slides" / f"slide_{num:02d}.html", num, cfg, is_mirror=False)
        mirror = ROOT / f"slide_{num:02d}.html"
        if mirror.exists():
            patch_standalone_slide(mirror, num, cfg, is_mirror=True)

    new_slides_json = json.dumps(slides, indent=2, ensure_ascii=False)
    new_prev = prev_txt[:m.start(2)] + new_slides_json + prev_txt[m.end(2):]
    PREVIEW_PATH.write_text(new_prev, encoding="utf-8")

    # Sync TRANSCRIPT.md entries for Slides 11-23
    t_txt = TRANSCRIPT_PATH.read_text(encoding="utf-8")
    qa_txt = QA_PATH.read_text(encoding="utf-8")
    for num in range(11, 24):
        s = slides[num - 1]
        narr = s["narration"]
        sec = s["module"]
        title = s["title"]
        tk = s["takeaway"]
        t_pat = rf'(## Slide {num:02d}: .*?\n\n- \*\*Section:\*\* ).*?(\n- \*\*Visual:\*\* .*?\n- \*\*Key Takeaway:\*\* ).*?(\n\n> ).*?(\n\n)'
        t_txt, nt = re.subn(
            t_pat,
            lambda mm: f"{mm.group(1)}{sec}{mm.group(2)}{tk}{mm.group(3)}{narr}{mm.group(4)}",
            t_txt,
            count=1,
            flags=re.S,
        )
        assert nt == 1, f"TRANSCRIPT.md block not found for Slide {num:02d}"

        qa_pat = rf'(### Slide {num:02d} — ).*?( \| .*?\n\n).*?(\n\n)'
        qa_txt, nq = re.subn(
            qa_pat,
            lambda mm: f"{mm.group(1)}{sec}{mm.group(2)}{narr}{mm.group(3)}",
            qa_txt,
            count=1,
            flags=re.S,
        )
        assert nq == 1, f"NARRATION_QA.md block not found for Slide {num:02d}"

    TRANSCRIPT_PATH.write_text(t_txt, encoding="utf-8")
    QA_PATH.write_text(qa_txt, encoding="utf-8")

    # Sanity checks
    forbidden = re.compile(r"\b(google|veepoo|fitaos|sponsor)\b", re.I)
    for num in range(11, 24):
        s_txt = (ROOT / "slides" / f"slide_{num:02d}.html").read_text(encoding="utf-8")
        assert not forbidden.search(s_txt), f"Forbidden term in slide_{num:02d}.html"
        assert not forbidden.search(slides[num - 1]["narration"]), f"Forbidden term in narration {num:02d}"
        assert "<s " not in s_txt and "<del" not in s_txt, f"Stale strikethrough remains in slide_{num:02d}.html"
    print("SUCCESS: Synchronized Slides 12-23 across slides/, mirrors, preview.html, TRANSCRIPT.md, and NARRATION_QA.md.")


if __name__ == "__main__":
    main()
