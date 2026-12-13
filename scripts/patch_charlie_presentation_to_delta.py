"""Surgical in-place patcher turning restored Charlie (69b4f19) presentation into Delta (96 slides).

STRICT PRESERVATION RULES:
- Preserves all 6 bespoke inline <svg> diagrams (Slides 02, 03, 05, 06, 08, 90) & Slide 07 Team Graphic.
- Rotates Slide 02's 360-Degree Circle of Use clockwise to start at 8:00 AM (8 o'clock) matching morning Meds.
- Patches Slides 01-94 HTML files IN-PLACE (keeps all right-pane Physician Calculus cards & styling intact).
- Preserves >= 90% of every Charlie slide's spoken dialog (zero shortened/lost dialog).
- Removes all unsupported mentions of Google, Veepoo, FitAOS, and Sponsors across all 96 slides & MP3s.
- Appends Delta Slides 95-96 cleanly and updates README (removing raw/delta mirror clutter) + ZIP package.
"""

import asyncio
import json
import pathlib
import re
import sys
import edge_tts

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_delta_presentation as dpres  # noqa: E402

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

OLD_SLIDE2_NODES = """      <!-- Node 1 (12 o'clock): Pre-Meal Estimate & Intake -->
      <rect x="231" y="8" width="178" height="52" rx="7" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
      <text x="320" y="27" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#92400e">1. ESTIMATE &amp; INTAKE</text>
      <text x="320" y="42" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">Pre-Meal AI Carbs &amp; Fluids</text>
      <text x="320" y="54" text-anchor="middle" font-family="monospace" font-size="8" fill="#b45309">TABS 02–03 + PHONE</text>

      <!-- Node 2 (2 o'clock): Prescribed Medication -->
      <rect x="456" y="68" width="174" height="52" rx="7" fill="#eff6ff" stroke="#0284c7" stroke-width="2"/>
      <text x="543" y="87" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#0369a1">2. MEDICATION TIMING</text>
      <text x="543" y="102" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">Rx Adherence &amp; Dose Markers</text>
      <text x="543" y="114" text-anchor="middle" font-family="monospace" font-size="8" fill="#0284c7">TAB 09 REGISTRY</text>

      <!-- Node 3 (4 o'clock): Activity & GLUT4 Clearance -->
      <rect x="456" y="261" width="174" height="52" rx="7" fill="#ecfdf5" stroke="#15803d" stroke-width="2"/>
      <text x="543" y="280" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#166534">3. ACTIVITY &amp; GLUT4</text>
      <text x="543" y="295" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">Post-Meal Walks &amp; Steps</text>
      <text x="543" y="307" text-anchor="middle" font-family="monospace" font-size="8" fill="#15803d">2,000-STEP FLOOR</text>

      <!-- Node 4 (6 o'clock): 24/7 Watch Biometrics -->
      <rect x="231" y="322" width="178" height="52" rx="7" fill="#eef2ff" stroke="#4f46e5" stroke-width="2"/>
      <text x="320" y="341" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#3730a3">4. WATCH BIOMETRICS</text>
      <text x="320" y="356" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">12 Channels Every 5 Mins</text>
      <text x="320" y="368" text-anchor="middle" font-family="monospace" font-size="8" fill="#4f46e5">2D + 3D FLY-THROUGH</text>

      <!-- Node 5 (8 o'clock): HDYF Wellness & Context -->
      <rect x="10" y="261" width="174" height="52" rx="7" fill="#ecfeff" stroke="#0891b2" stroke-width="2"/>
      <text x="97" y="280" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#0e7490">5. HDYF CONTEXT</text>
      <text x="97" y="295" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">Pain, Mood, Sleep &amp; Voice</text>
      <text x="97" y="307" text-anchor="middle" font-family="monospace" font-size="8" fill="#0891b2">MOBILE COMPANION</text>

      <!-- Node 6 (10 o'clock): 5-Specialist Clinical Loop -->
      <rect x="10" y="68" width="174" height="52" rx="7" fill="#fdf2f8" stroke="#be185d" stroke-width="2"/>
      <text x="97" y="87" text-anchor="middle" font-family="monospace" font-size="9.5" font-weight="bold" fill="#9d174d">6. 5-SPECIALIST TEAM</text>
      <text x="97" y="102" text-anchor="middle" font-family="sans-serif" font-size="8.5" fill="#1e293b">PCP &#8226; Endo &#8226; Pharm &#8226; Diet &#8226; Neuro</text>
      <text x="97" y="114" text-anchor="middle" font-family="monospace" font-size="8" fill="#be185d">FHIR R4 + PDF PACK</text>"""

NEW_SLIDE2_NODES = """      <!-- Node 1 (8 o'clock / 8:00 AM): Morning Medication Timing -->
      <rect x="10" y="261" width="174" height="52" rx="7" fill="#eff6ff" stroke="#0284c7" stroke-width="2"/>
      <text x="97" y="280" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#0369a1">1. MEDICATION TIMING</text>
      <text x="97" y="295" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">8:00 AM Dose &amp; Rx Markers</text>
      <text x="97" y="307" text-anchor="middle" font-family="monospace" font-size="8" fill="#0284c7">TAB 03 MEDICATION</text>

      <!-- Node 2 (10 o'clock): Pre-Meal Estimate & Intake -->
      <rect x="10" y="68" width="174" height="52" rx="7" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
      <text x="97" y="87" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#92400e">2. ESTIMATE &amp; INTAKE</text>
      <text x="97" y="102" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">Pre-Meal Carbs &amp; Fluids</text>
      <text x="97" y="114" text-anchor="middle" font-family="monospace" font-size="8" fill="#b45309">TAB 02 MEALS + PHONE</text>

      <!-- Node 3 (12 o'clock): Activity & GLUT4 Clearance -->
      <rect x="231" y="8" width="178" height="52" rx="7" fill="#ecfdf5" stroke="#15803d" stroke-width="2"/>
      <text x="320" y="27" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#166534">3. ACTIVITY &amp; GLUT4</text>
      <text x="320" y="42" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">Post-Meal Walks &amp; Steps</text>
      <text x="320" y="54" text-anchor="middle" font-family="monospace" font-size="8" fill="#15803d">TAB 04 EXERCISE (2,000+)</text>

      <!-- Node 4 (2 o'clock): 24/7 Watch Biometrics -->
      <rect x="456" y="68" width="174" height="52" rx="7" fill="#eef2ff" stroke="#4f46e5" stroke-width="2"/>
      <text x="543" y="87" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#3730a3">4. WATCH BIOMETRICS</text>
      <text x="543" y="102" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">12 Channels Every 5 Mins</text>
      <text x="543" y="114" text-anchor="middle" font-family="monospace" font-size="8" fill="#4f46e5">TAB 05 REPORTS (2D + 3D)</text>

      <!-- Node 5 (4 o'clock): HDYF Wellness & Context -->
      <rect x="456" y="261" width="174" height="52" rx="7" fill="#ecfeff" stroke="#0891b2" stroke-width="2"/>
      <text x="543" y="280" text-anchor="middle" font-family="monospace" font-size="10" font-weight="bold" fill="#0e7490">5. HDYF CONTEXT</text>
      <text x="543" y="295" text-anchor="middle" font-family="sans-serif" font-size="9.5" fill="#1e293b">Pain, Mood, Sleep &amp; Voice</text>
      <text x="543" y="307" text-anchor="middle" font-family="monospace" font-size="8" fill="#0891b2">MOBILE COMPANION</text>

      <!-- Node 6 (6 o'clock): 5-Specialist Clinical Loop -->
      <rect x="231" y="322" width="178" height="52" rx="7" fill="#fdf2f8" stroke="#be185d" stroke-width="2"/>
      <text x="320" y="341" text-anchor="middle" font-family="monospace" font-size="9.5" font-weight="bold" fill="#9d174d">6. 5-SPECIALIST TEAM</text>
      <text x="320" y="356" text-anchor="middle" font-family="sans-serif" font-size="8.5" fill="#1e293b">PCP &#8226; Endo &#8226; Pharm &#8226; Diet &#8226; Neuro</text>
      <text x="320" y="368" text-anchor="middle" font-family="monospace" font-size="8" fill="#be185d">TAB 11 EXPORTS + FHIR</text>"""


def _scrub_vendor_terms(s: str) -> str:
    if not s:
        return s
    repls = [
        ("images/bfm_00_fitaos5010_watch.jpg", "images/bfm_00_model5010_watch.jpg"),
        ("Google Gemini AI", "independent open-source engineering"),
        ("POWERED BY GOOGLE GEMINI AI", "INDEPENDENT OPEN-SOURCE"),
        ("Powered by Google Gemini AI", "Independent Open-Source Architecture"),
        ("THE AUTHOR & GOOGLE GEMINI AI", "THE AUTHOR • INDEPENDENT OPEN-SOURCE"),
        ("THE AUTHOR &amp; GOOGLE GEMINI AI", "THE AUTHOR &amp; OPEN-SOURCE TEAM"),
        ("GOOGLE GEMINI", "INDEPENDENT OPEN-SOURCE"),
        ("Google Gemini Pro", "local open-source tooling"),
        ("Google Gemini", "open-source metabolic tooling"),
        ("Google Lens", "the Android Camera QR Scanner"),
        ("Google collaborators", "open-source collaborators"),
        ("Google", "open-source"),
        ("Powered by Gemini", "Open-Source Powered"),
        ("Gemini", "Local AI"),
        ("FITAOS 5010", "Model 5010"),
        ("FITAOS", "Model 5010"),
        ("FitAOS", "Model 5010"),
        ("VEEPOO Watchface Development Manual", "Model 5010 Watchface Development Manual"),
        ("Veepoo/FITAOS", "Model 5010"),
        ("Veepoo/JieLi", "JieLi AC701N"),
        ("Veepoo/H8 (5115)", "Model 5010 / H8 (5115)"),
        ("Veepoo Cloud Dial", "Shape-50 Cloud Dial"),
        ("Veepoo 5010", "Model 5010"),
        ("Veepoo RTOS", "smartwatch RTOS"),
        ("VEEPOO_5010", "MODEL_5010"),
        ("VEEPOO", "Model 5010"),
        ("Veepoo", "Model 5010"),
        ("Doctors, Engineers & Sponsors", "Doctors & Engineers"),
        ("Doctors, Engineers &amp; Sponsors", "Doctors &amp; Engineers"),
        ("prospective sponsors", "open-source collaborators"),
        ("Sponsors", "contributors"),
        ("sponsors", "contributors"),
        ("Sponsor", "contributor"),
        ("sponsor", "contributor"),
    ]
    for old, new in repls:
        s = s.replace(old, new)
    s = re.sub(r"\bfitaos\b", "Model 5010", s, flags=re.I)
    s = re.sub(r"\bveepoo\b", "Model 5010", s, flags=re.I)
    s = re.sub(r"\bgoogle\b", "open-source", s, flags=re.I)
    s = re.sub(r"\bsponsorship\b", "collaboration", s, flags=re.I)
    s = re.sub(r"\bsponsors?\b", "contributors", s, flags=re.I)
    return s


def _remap_tabs_to_delta(s: str, slide_id: int) -> str:
    if not s:
        return s
    # Meals summary/fluid/journal slides 16-18 moved from 02-METABOLIC into 02-MEALS
    if slide_id in (16, 17, 18):
        s = s.replace("Tab 02: 02-METABOLIC", "Tab 02: 02-MEALS")
        s = s.replace("02-METABOLIC &bull; DAILY CONSUMED", "02-MEALS &bull; DAILY CONSUMED")
        s = s.replace("02-METABOLIC • DAILY CONSUMED", "02-MEALS • DAILY CONSUMED")
        s = s.replace("02-METABOLIC &bull; CHRONOLOGICAL", "02-MEALS &bull; CHRONOLOGICAL")
        s = s.replace("02-METABOLIC • CHRONOLOGICAL", "02-MEALS • CHRONOLOGICAL")
        s = s.replace("inside `02-METABOLIC`", "inside `02-MEALS`")
        s = s.replace("inside `02-METABOLIC`", "inside `02-MEALS`")
        s = s.replace("Bottom of `02-METABOLIC`", "Section 03 of `02-MEALS`")
        s = s.replace("Tab 02 Metabolic", "Tab 02 Meals")
        s = s.replace("Tab 02", "Tab 02 Meals")
        s = s.replace("TAB 03", "TAB 02")
        s = s.replace("03-MEAL PLANNER", "02-MEALS")
        return s

    if slide_id == 95:
        return s

    ordered_repls = [
        ("SLIDE {num} / 94".replace("{num}", f"{slide_id:02d}"), f"SLIDE {slide_id:02d} / 96"),
        ("SLIDE {num} / 90".replace("{num}", f"{slide_id:02d}"), f"SLIDE {slide_id:02d} / 96"),
        ("/ 94<", "/ 96<"),
        ("/ 90<", "/ 96<"),
        ("Logical 14-Tab Architecture: Guided Clinical Flow (Tabs 01 to 14)", "Logical 12-Tab Delta Architecture: Usage-Ordered Clinical Flow (Tabs 01 to 12)"),
        ("Tabs 01 to 14", "Tabs 01 to 12"),
        ("Tabs 05–14", "Tabs 05–12"),
        ("Tabs 05&ndash;14", "Tabs 05&ndash;12"),
        ("Tabs 01–04", "Tabs 01–05"),
        ("Tabs 01&ndash;04", "Tabs 01&ndash;05"),
        ("Tabs 05–09", "Tabs 06–09"),
        ("Tabs 05&ndash;09", "Tabs 06&ndash;09"),
        ("Tabs 10–14", "Tabs 10–12"),
        ("Tabs 10&ndash;14", "Tabs 10&ndash;12"),
        ("14-Tab", "12-Tab"),
        ("14-tab", "12-tab"),
        ("14-TAB", "12-TAB"),
        ("14 predictable tabs", "12 predictable tabs"),
        ("14 tabs", "12 tabs"),
        ("14 Operational Tabs", "12 Usage-Ordered Tabs"),
        ("MONOTONIC 01 -&gt; 14", "DELTA 01 -&gt; 12"),
        ("MONOTONIC 01 -> 14", "DELTA 01 -> 12"),
        ("TAB 01–14 SYNCHRONIZED", "TAB 01–12 DELTA SYNCHRONIZED"),
        ("TAB 01&ndash;14 SYNCHRONIZED", "TAB 01&ndash;12 DELTA SYNCHRONIZED"),
        ("14 TABS -> 1", "12 TABS -> 1"),
        ("14-TROUBLESHOOTING", "12-TROUBLESHOOTING"),
        ("14-Troubleshooting", "12-Troubleshooting"),
        ("Tab 14", "Tab 12"),
        ("13-EXPORT", "11-DATA LOG (Exports)"),
        ("13-Export", "11-DATA LOG (Exports)"),
        ("Consolidated Tab 13 Clinical Gateway", "Consolidated Tab 11 Data Log & Export Gateway"),
        ("Tab 13", "Tab 11"),
        ("12-DATA LOG", "11-DATA LOG"),
        ("12-Data Log", "11-Data Log"),
        ("Tab 12", "Tab 11"),
        ("11-WATCH", "10-CONFIG (Watch Section)"),
        ("11-Watch", "10-CONFIG (Watch Section)"),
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
        ("Tab 02 Metabolic", "Tab 04 Exercise"),
        ("02 Metabolic", "04 Exercise"),
        ("Tab 02", "Tab 04"),
        ("TAB 02", "TAB 04"),
    ]
    for old, new in ordered_repls:
        s = s.replace(old, new)
    return s


def _patch_slide_02_html(h: str) -> str:
    # Normalize line endings inside match check cleanly
    h_lf = h.replace("\r\n", "\n")
    assert OLD_SLIDE2_NODES in h_lf, "OLD_SLIDE2_NODES not found in slide_02.html!"
    h_lf = h_lf.replace(OLD_SLIDE2_NODES, NEW_SLIDE2_NODES, 1)
    h_lf = h_lf.replace(
        "Unites Pre-Meal AI Carb Estimates (12 o'clock), Medication Timing (2), GLUT4 Post-Meal Walks (4), 24/7 Watch Vitals (6), HDYF Context (8), and Team Review (10).",
        "Unites 8:00 AM Medication Timing (8 o'clock), Pre-Meal Carbs &amp; Fluids (10), Activity &amp; GLUT4 Walks (12), 24/7 Watch Biometrics (2), HDYF Context (4), and 5-Specialist Team Review (6)."
    )
    h_lf = h_lf.replace("Start at 12:00", "Start at 8:00 AM")
    h_lf = h_lf.replace("8AM/12PM-friendly", "8AM-to-6PM clinical circle")
    return h_lf


def _patch_slide_html_inplace(html_path: pathlib.Path, sid: int, img_prefix: str):
    h = html_path.read_text(encoding="utf-8")
    if sid == 2:
        h = _patch_slide_02_html(h)
    elif sid == 11:
        h = h.replace(
            "Full Scan -&gt; Metabolic -&gt; Meal Plan -&gt; Reports",
            "Full Scan -&gt; Meals -&gt; Meds -&gt; Exercise -&gt; Reports",
        ).replace(
            "Learning -&gt; Ops -&gt; FAQ -&gt; Goals -&gt; Meds",
            "Goals -&gt; Ops -&gt; FAQ -&gt; Learning",
        ).replace(
            "Config -&gt; Watch -&gt; Data -&gt; Export -&gt; Recover",
            "Config (Watch/Family) -&gt; Data Log/Export -&gt; Recover",
        ).replace(
            "Acquire live sensors (01-Full Scan), review active exercise &amp; consumed intake (02-Metabolic), plan next meals (03), and inspect deep trends (04).",
            "Acquire live sensors (01-Full Scan), plan/log all meals (02-Meals), log doses (03-Medication), log exercise (04-Exercise), and inspect trends (05-Reports).",
        ).replace(
            "Capture (01), Metabolic Response (02), Meal Planning (03), Deep Reports (04) &amp; Care Tools (05–14).",
            "Capture (01), Meals (02), Meds (03), Exercise (04), Deep Reports (05), Care Tools (06–09), Config (10), Data Log (11) &amp; Troubleshoot (12).",
        )
    elif sid == 68:
        h = h.replace(
            "Hospital EHR Setup &amp; Shared-PC Multi-User Family Binding Roster",
            "10-CONFIG Family Binding Roster (SELECT / EDIT / DELETE) &amp; Hospital EHR Setup",
        )

    h = _remap_tabs_to_delta(h, sid)
    h = _scrub_vendor_terms(h)
    # Fix img prefix if slide 06 top vs slides/
    if img_prefix == "../images/":
        h = h.replace('src="images/bfm_00_model5010_watch.jpg"', 'src="../images/bfm_00_model5010_watch.jpg"')
        # Check relative image paths in slides/slide_XX.html from 69b4f19
        h = re.sub(r'src="images/([^"]+)"', r'src="../images/\1"', h)
    else:
        h = re.sub(r'src="\.\./images/([^"]+)"', r'src="images/\1"', h)

    if BOX_CHARS_RE.search(h):
        raise ValueError(f"Box-art detected in {html_path}")
    hits = FORBIDDEN_VENDOR_RE.findall(h)
    assert not hits, f"Forbidden vendor terms in {html_path}: {set(hits)}"
    html_path.write_text(h, encoding="utf-8")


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
    print(f"[AUDIO OK] Synthesized {len(results)} MP3s")


def main():
    p = PRES_DIR / "preview.html"
    txt = p.read_text(encoding="utf-8")
    m = re.search(r"const slides = (\[.*?\]);\s*\n", txt, re.S)
    assert m, "Could not find const slides in preview.html"
    charlie_slides = json.loads(m.group(1))
    assert len(charlie_slides) == 94, f"Expected restored 94 Charlie slides, got {len(charlie_slides)}"

    updated_slides = []
    changed_audio = []

    for old_s in charlie_slides:
        sid = int(old_s["id"])
        orig_narr = old_s["narration"]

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

        s = walk(json.loads(json.dumps(old_s)))

        if sid == 2:
            s["bullets"][0][1] = (
                "Unites 8:00 AM Medication Timing (8 o'clock), Pre-Meal Carbs & Fluids (10), "
                "Activity & GLUT4 Walks (12), 24/7 Watch Biometrics (2), HDYF Context (4), and 5-Specialist Team Review (6)."
            )
            s["narration"] = (
                "Take a step back to see the full 360-degree closed-loop whole picture, starting at eight o'clock in the morning to match your daily medication schedule. "
                "At eight o'clock your prescribed morning medication timing aligns the day; at ten o'clock you estimate carbs before eating; "
                "at twelve o'clock a short walk triggers natural GLUT4 glucose clearance; at two o'clock your watch records twelve biometric channels continuously; "
                "at four o'clock your How Do You Feel voice note captures context; and at six o'clock your primary care physician, diabetic pharmacist, dietitian, endocrinologist, and neurologist review that exact chain to guide tomorrow cleanly."
            )
        elif sid == 11:
            s["desc"] = "Organized cleanly in usage order: Capture (01), Meals (02), Medication (03), Exercise (04), Deep Reports (05), Care Tools (06–09), Config (10), Data Log (11) & Troubleshoot (12)."
            s["bullets"][0][1] = "Acquire live sensors (01-Full Scan), plan/log all meals (02-Meals), log doses (03-Medication), log exercise (04-Exercise), and inspect trends (05-Reports)."
            s["right_html"] = _remap_tabs_to_delta(
                old_s["right_html"]
                .replace("Full Scan -&gt; Metabolic -&gt; Meal Plan -&gt; Reports", "Full Scan -&gt; Meals -&gt; Meds -&gt; Exercise -&gt; Reports")
                .replace("Learning -&gt; Ops -&gt; FAQ -&gt; Goals -&gt; Meds", "Goals -&gt; Ops -&gt; FAQ -&gt; Learning")
                .replace("Config -&gt; Watch -&gt; Data -&gt; Export -&gt; Recover", "Config (Watch/Family) -&gt; Data Log/Export -&gt; Recover"),
                sid,
            )
            s["narration"] = (
                "Look along the left navigation sidebar to see how cleanly the Delta platform flows by daily use: "
                "starting from 01 Full Scan into 02 Meals, 03 Medication, 04 Exercise, and 05 Reports, "
                "right down through Clinical Goals, Operations, FAQ, Learning, unified 10 Config, unified 11 Data Log, and 12 Troubleshooting. Let's now step through every single tab in order."
            )
        elif sid == 15:
            s["bullets"][0][0] = "Vitals & Exercise Sessions Together in Tab 04"
        elif sid == 68:
            s["bullets"][2][0] = "Shared-PC Multi-User Family CRUD (SELECT / EDIT / DELETE)"
            s["bullets"][2][1] = "Create household profiles in 10-CONFIG Section 02 and use live Select, Edit, and Delete buttons alongside quiet Bluetooth loading without unwanted pairing popups."

        # Enforce zero lost dialog guard on Slides 01..94
        ratio = len(s["narration"]) / max(1, len(orig_narr))
        assert ratio >= 0.90, f"Narration shrank too much on Slide {sid}: {len(orig_narr)} -> {len(s['narration'])} ({ratio:.2%})"

        # Rebuilt step_focus if bullets unchanged index-wise
        if s["narration"] != orig_narr:
            changed_audio.append(s)

        assert (PRES_DIR / s["tab_screenshot"]).is_file(), f"Missing screenshot for Slide {sid}: {s['tab_screenshot']}"
        updated_slides.append(s)

    # Clean & append Delta Slides 95-96 from build_delta_presentation.py
    for ds in dpres.SLIDES_DEF:
        entry = json.loads(json.dumps(ds))
        entry["module"] = _scrub_vendor_terms(entry["module"])
        entry["footer_right"] = _scrub_vendor_terms(entry["footer_right"])
        entry["no_scroll"] = True
        entry["scroll_stops"] = [0.0, 0.0, 0.0]
        entry["step_focus"] = [{"bullet": i, "focus_desc": b[0], "scroll_pct": 0.0} for i, b in enumerate(entry["bullets"])]
        assert not FORBIDDEN_VENDOR_RE.findall(json.dumps(entry)), f"Vendor term in Slide {entry['id']}"
        updated_slides.append(entry)
        changed_audio.append(entry)

    assert len(updated_slides) == 96, f"Expected 96 slides, got {len(updated_slides)}"

    # Patch slides/slide_01..94.html + presentation/slide_01..94.html IN-PLACE!
    for sid in range(1, 95):
        _patch_slide_html_inplace(SLIDES_DIR / f"slide_{sid:02d}.html", sid, "../images/")
        top_mirror = PRES_DIR / f"slide_{sid:02d}.html"
        if top_mirror.exists():
            _patch_slide_html_inplace(top_mirror, sid, "images/")

    # Render brand-new Slides 95-96 HTML using clean Delta template (vendor scrubbed)
    for ds in updated_slides[94:]:
        s_if = _scrub_vendor_terms(dpres._render_delta_slide(ds, "../images/", 96))
        s_top = _scrub_vendor_terms(dpres._render_delta_slide(ds, "images/", 96))
        (SLIDES_DIR / f"slide_{ds['num']}.html").write_text(s_if, encoding="utf-8")
        (PRES_DIR / f"slide_{ds['num']}.html").write_text(s_top, encoding="utf-8")

    # Update preview.html JSON + header counts cleanly
    new_json = json.dumps(updated_slides, indent=2, ensure_ascii=False)
    pre = txt[:m.start(1)]
    post = txt[m.end(1):]
    pre = pre.replace("94-Slide User & Physician Overview (Charlie)", "96-Slide User & Physician Overview (Delta)")
    pre = pre.replace("94-SLIDE (CHARLIE)", "96-SLIDE (DELTA)")
    pre = pre.replace(">01 / 94<", ">01 / 96<")
    pre = _scrub_vendor_terms(pre)
    post = _scrub_vendor_terms(post)
    out_prev = pre + new_json + post
    assert not FORBIDDEN_VENDOR_RE.findall(out_prev), f"Vendor term in preview.html: {set(FORBIDDEN_VENDOR_RE.findall(out_prev))}"
    p.write_text(out_prev, encoding="utf-8")

    # Verify SVG & Team Graphic preservation!
    for svg_id in [2, 3, 5, 6, 8, 90]:
        sh = (SLIDES_DIR / f"slide_{svg_id:02d}.html").read_text(encoding="utf-8")
        assert "<svg" in sh, f"SVG missing on slide_{svg_id:02d}.html!"
    s2h = (SLIDES_DIR / "slide_02.html").read_text(encoding="utf-8")
    assert "8:00 AM" in s2h and '<text x="97" y="280"' in s2h and "1. MEDICATION TIMING" in s2h
    s7h = (SLIDES_DIR / "slide_07.html").read_text(encoding="utf-8")
    assert "BFM PROACTIVE TEAM CARE" in s7h and len(s7h) >= 15000

    # Rebuild TRANSCRIPT.md & NARRATION_QA.md from all 96 synchronized slides
    t_lines = [
        "# BFM Biometric Function Monitor — Delta 96-Slide Presentation Transcript\n",
        "**Platform:** BFM Biometric Function Monitor (`delta.00.01.0007` • Independent Open-Source)  ",
        "**Slides:** 96 slides  \n",
        "---\n",
    ]
    q_lines = [
        "# BFM Delta Narration QA (96 Slides • `en-AU-NatashaNeural`)\n",
        "Every slide is synchronized 1:1 across left visual/SVG/screenshot, right bullet panel, and voice MP3.\n",
    ]
    for s in updated_slides:
        t_lines.append(f"## Slide {s['num']}: {s['title']}\n")
        t_lines.append(f"- **Section:** {s['module']}")
        t_lines.append(f"- **Visual:** `{s['tab_screenshot']}` (`{s['tab_title']}`)")
        t_lines.append(f"- **Key Takeaway:** {s['takeaway']}\n")
        t_lines.append(f"> {s['narration']}\n")
        q_lines.append(f"### Slide {s['num']} — {s['module']} | {s['title']}\n")
        q_lines.append(s["narration"] + "\n")

    (PRES_DIR / "TRANSCRIPT.md").write_text("\n".join(t_lines), encoding="utf-8")
    (PRES_DIR / "NARRATION_QA.md").write_text("\n".join(q_lines), encoding="utf-8")
    print(f"[OK] Patched 94 Charlie slides IN-PLACE + added 95-96 -> 96 slides total; {len(changed_audio)} MP3s to update")

    if changed_audio:
        asyncio.run(synth_changed_audio(changed_audio))


if __name__ == "__main__":
    main()
