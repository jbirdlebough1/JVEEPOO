#!/usr/bin/env python3
"""
Permute Slides 12-82 of the 96-slide Delta presentation strictly into
Delta 12-tab sidebar order (01-FULL SCAN -> 12-TROUBLESHOOTING), normalize
every tab slide's module badge to clean Delta tab names (mapping 04-EXERCISE
to 04-EXERCISE • METABOLIC), update transition copy & narration on moved
boundary slides atomically, and preserve all inline SVGs & screenshots.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(r"D:\JVEEPOO\Delta\presentation")
SLIDES_DIR = ROOT / "slides"
AUDIO_DIR = ROOT / "audio"
PREVIEW_PATH = ROOT / "preview.html"
TRANSCRIPT_PATH = ROOT / "TRANSCRIPT.md"
QA_PATH = ROOT / "NARRATION_QA.md"

NEW_ORDER = (
    list(range(1, 12))                      # 01-11: Intro
    + [12, 13, 14]                          # 12-14: 01-FULL SCAN
    + [19, 20, 21, 22, 23, 24, 16, 17, 18]  # 15-23: 02-MEALS
    + [62, 63, 64]                          # 24-26: 03-MEDICATION
    + [15]                                  # 27:    04-EXERCISE • METABOLIC
    + list(range(25, 51))                   # 28-53: 05-REPORTS
    + [59, 60, 61]                          # 54-56: 06-CLINICAL GOALS
    + [54, 55]                              # 57-58: 07-OPERATIONS
    + [56, 57, 58]                          # 59-61: 08-FAQ
    + [51, 52, 53]                          # 62-64: 09-LEARNING
    + [69, 70, 72, 73, 74, 65, 66, 67, 68, 71]  # 65-74: 10-CONFIG
    + [77, 78, 79, 80, 75, 76]              # 75-80: 11-DATA LOG
    + [81, 82]                              # 81-82: 12-TROUBLESHOOTING
    + list(range(83, 97))                   # 83-96: Closing / Releases
)
assert len(NEW_ORDER) == 96 and set(NEW_ORDER) == set(range(1, 97)), "Invalid permutation!"


def target_module_name(new_id: int, existing: str) -> str:
    if 12 <= new_id <= 14:
        return "01-FULL SCAN"
    if 15 <= new_id <= 23:
        return "02-MEALS"
    if 24 <= new_id <= 26:
        return "03-MEDICATION"
    if new_id == 27:
        return "04-EXERCISE • METABOLIC"
    if 28 <= new_id <= 53:
        return "05-REPORTS"
    if 54 <= new_id <= 56:
        return "06-CLINICAL GOALS"
    if 57 <= new_id <= 58:
        return "07-OPERATIONS"
    if 59 <= new_id <= 61:
        return "08-FAQ"
    if 62 <= new_id <= 64:
        return "09-LEARNING"
    if 65 <= new_id <= 74:
        return "10-CONFIG"
    if 75 <= new_id <= 80:
        return "11-DATA LOG"
    if 81 <= new_id <= 82:
        return "12-TROUBLESHOOTING"
    return existing


BOUNDARY_OVERRIDES = {
    15: {
        "narration": (
            "Stepping into 02-MEALS opens Section 01, the Meal and Snack Planner, helping you evaluate upcoming choices cleanly before taking a single bite. Pathway A lets you reuse twenty-four USDA-grounded saved meal templates in one click with Edit and Delete controls, alongside Pathway B accepting text like Snack Strawberry Vanilla Granola, voice, or photo with sixteen fluid ounces of beverage before running an estimate."
        ),
    },
    20: {
        "narration": (
            "Continuing inside 02-MEALS, the Meal-to-Metric Explorer proves why pre-planning works. Notice the dashed red 195 curve versus the actual walked green curve peaking safely below the 200 ceiling—delivering 98.8 percent Time in Range."
        ),
    },
    21: {
        "title": "02-MEALS: Daily Consumed Intake Balance & Four Meal Windows",
        "desc": (
            "Section 02 of `02-MEALS` tracks Breakfast (`0g`), Lunch (`0g`), Dinner (`25g` net carbs, `343 kcal`), and Snacks (`0g`)—linked to `04-EXERCISE • METABOLIC` GLUT4 clearance (`2,544` steps, `-33 mg/dL`)."
        ),
        "narration": (
            "Next inside 02-MEALS, the Daily Consumed Intake Summary tracks all four meal windows in one metabolic ledger. Notice today's exact figures on screen: Breakfast 0, Lunch 0, Snacks 0, and Dinner 1 item at 343 kilocalories and 25 grams net carbs out of 135 daily grams, alongside 19 grams protein, 17 grams fat, and 5 grams fiber—meeting diabetic targets cleanly."
        ),
    },
    24: {
        "narration": (
            "Moving into 03-MEDICATION enforces strict medical sanctity while highlighting today's Section 00 Daily Medication Intake Log right above the side-by-side Morning and Evening windows—showing verified SQLite adherence at 8:34 AM and 8:12 PM synced seamlessly from your phone and workstation."
        ),
    },
    26: {
        "desc": "Auditing safe dosage adjustments cleanly across weeks before tracking post-meal metabolic clearance in 04-EXERCISE.",
        "narration": (
            "Clean edit controls preserve exact prescription history for pharmacists and endocrinologists—leading naturally now into 04-EXERCISE for metabolic activity, step clearance, and workout logging."
        ),
        "html_replacements": [
            ("Tab 10 System Setup", "04-EXERCISE • Metabolic Output"),
            ("hardware setup, backups, and household family management.", "movement velocity and insulin-independent GLUT4 glucose clearance."),
        ],
    },
    27: {
        "title": "04-EXERCISE (Metabolic): Live Cardiometabolic & GLUT4 Movement Cockpit",
        "narration": (
            "Next is 04-EXERCISE, mapped directly to your metabolic and GLUT4 movement cockpit. Across nine crisp live cards you read current vitals—179 glucose, 129 over 86 blood pressure, 98 percent oxygen, 79 BPM, and 94.6 degrees—paired directly beside 2,544 steps today at 127 percent of the 2,000-step goal, 1.11 miles walked, 102 kilocalories burned, and minus 33 milligrams per deciliter estimated GLUT4 clearance."
        ),
    },
    54: {
        "narration": (
            "Stepping out of 05-REPORTS into 06-CLINICAL GOALS, user and doctor collaborate to customize fasting ceilings, safe glucose bands, and daily net-carb targets that immediately update compliance gauges across the entire platform."
        ),
    },
    56: {
        "desc": "Charting gradual safe quarterly progress (`8.2% -&gt; 7.5% -&gt; &lt;6.8% eA1C`) before moving into 07-OPERATIONS workflow.",
        "narration": (
            "Clinicians adjust quarterly milestones safely step-by-step here—preventing overly rapid drops—before transitioning cleanly next into 07-OPERATIONS."
        ),
    },
    62: {
        "narration": (
            "Following 08-FAQ, 09-LEARNING opens with Section 01 Discovery and the first two phenotype cards visible on screen: taking a 15 to 20 minute post-meal walk cuts glucose spikes by an average of 38 milligrams per deciliter, while keeping meals at or below 22 grams net carbs maintains flat metabolic stability."
        ),
    },
    65: {
        "narration": (
            "Moving into 10-CONFIG opens with Cell Provisioning right at the top. Clicking Add Cell opens the streamlined QR provisioning portal shown on the left—scanning with your Android Camera QR Scanner downloads the signed BFM Remote app with zero account setup or API key needed."
        ),
    },
    67: {
        "title": "10-CONFIG (Watch Section): Live 12-Channel Watch Capability & Command Diagnostics",
        "narration": (
            "Directly beneath Cell Provisioning inside 10-CONFIG sits the Watch Hardware Capability Analyzer shown on your left. Notice live watch battery at 93 percent and 4.15 volts, and all twelve biometric channels synced with real readings and timestamps straight from your database."
        ),
    },
    70: {
        "narration": (
            "Scrolling further inside 10-CONFIG highlights clear medical safety disclaimers alongside our 11-Step Chronological Setup Checklist—walking every user smoothly from initial doctor consultation through desktop pairing."
        ),
    },
    75: {
        "title": "11-DATA LOG (Exports): Consolidated Single-Bay Clinical Interoperability Center",
        "narration": (
            "Moving into 11-DATA LOG opens with the consolidated Exports center at the top—putting HL7 FHIR bundles, clinical CSV spreadsheets, doctor emails, and our Physician Monograph all in one effortless view."
        ),
    },
    78: {
        "narration": (
            "Finally, Card 4 opens the comprehensive 23-page Physician Clinical Reference Monograph—complete with clean graphical mathematical equations, five live sub-report chapters, LOINC mapping, and thirty hyperlinked peer-reviewed citations before inspecting the SQLite Data Log right below in 11-DATA LOG."
        ),
    },
    79: {
        "title": "11-DATA LOG: SQLite Archive (28,184+ Records) & Scrollable Stream Inspector",
        "narration": (
            "Directly below Exports inside 11-DATA LOG sit two observability layers: your searchable SQLite Watch Telemetry Archive holding over twenty-eight thousand verified watch records across every sensor, and the expanded scrollable packet stream inspector."
        ),
    },
    80: {
        "narration": (
            "Because every captured interval writes durably to local disk, brief PC restarts never wipe out recent history—unifying raw verification with top-bay exports before stepping into 12-TROUBLESHOOTING."
        ),
        "html_replacements": [
            ("Transitions Into Tab 10 EHR Exports:", "Unified With Top-Bay EHR Exports:"),
            ("before handing verified records to physicians in Tab 10.", "right alongside one-click physician export bundles."),
        ],
    },
    81: {
        "narration": (
            "Completing all 12 Delta workstation tabs is 12-TROUBLESHOOTING. Crafted in plain non-technical language, it guides users calmly through re-linking Bluetooth, verifying storage readiness, and maintaining clean optical posture without needing IT support."
        ),
    },
    82: {
        "narration": (
            "Proactive 24-hour overdue sync reminders safeguard watch flash memory against accidental rollovers—wrapping up all 12 Delta workstation tabs before checking how the Mobile Companion follows you on the road."
        ),
    },
}


def patch_html(raw_html: str, new_id: int, new_mod: str, cfg: dict | None) -> str:
    text = raw_html
    # Update <title>Slide XX: ... -> Slide {new_id:02d}: title
    if cfg and "title" in cfg:
        new_title_esc = html.escape(cfg["title"])
        text, n = re.subn(
            r"(<title>Slide )\d{2}(: ).*?(</title>)",
            lambda m: f"{m.group(1)}{new_id:02d}{m.group(2)}{new_title_esc}{m.group(3)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {new_id}: <title> not updated"
        text, n = re.subn(
            r'(<div class="slide-title">).*?(</div>)',
            lambda m: f"{m.group(1)}{new_title_esc}{m.group(2)}",
            text, count=1, flags=re.S,
        )
        assert n == 1, f"Slide {new_id}: .slide-title not updated"
    else:
        text, n = re.subn(
            r"(<title>Slide )\d{2}(: )",
            lambda m: f"{m.group(1)}{new_id:02d}{m.group(2)}",
            text, count=1,
        )
        assert n == 1, f"Slide {new_id}: <title> number not updated"

    text, n = re.subn(
        r'(<div class="slide-num-badge">SLIDE )\d+( / )\d+(</div>)',
        lambda m: f"{m.group(1)}{new_id:02d}{m.group(2)}96{m.group(3)}",
        text, count=1,
    )
    assert n == 1, f"Slide {new_id}: slide-num-badge not updated"

    mod_esc = html.escape(new_mod)
    text, n = re.subn(
        r'(<div class="module-badge">).*?(</div>)',
        lambda m: f"{m.group(1)}{mod_esc}{m.group(2)}",
        text, count=1, flags=re.S,
    )
    assert n == 1, f"Slide {new_id}: module-badge not updated"

    if cfg:
        if "desc" in cfg:
            desc_html = re.sub(r"`([^`]+)`", r"<code>\1</code>", cfg["desc"])
            text, n = re.subn(
                r'(<div class="slide-desc">).*?(</div>)',
                lambda m: f"{m.group(1)}{desc_html}{m.group(2)}",
                text, count=1, flags=re.S,
            )
            assert n == 1, f"Slide {new_id}: slide-desc not updated"
        for old_s, new_s in cfg.get("html_replacements", []):
            text = text.replace(old_s, new_s)

    return text


def main():
    prev_txt = PREVIEW_PATH.read_text(encoding="utf-8")
    m = re.search(r"(const slides\s*=\s*)(\[.*?\])(;\s*\n)", prev_txt, re.S)
    assert m, "Could not locate const slides = [...] in preview.html"
    old_slides = json.loads(m.group(2))
    assert len(old_slides) == 96

    # 1. Read EVERYTHING into memory atomically before mutating disk
    old_slide_html = {i: (SLIDES_DIR / f"slide_{i:02d}.html").read_text(encoding="utf-8") for i in range(1, 97)}
    old_mirror_html = {i: (ROOT / f"slide_{i:02d}.html").read_text(encoding="utf-8") for i in range(1, 97)}
    old_audio = {i: (AUDIO_DIR / f"slide_{i:02d}.mp3").read_bytes() for i in range(1, 97)}

    svg_before = sum(old_slide_html[i].count("<svg") for i in range(1, 97))

    new_slides_json = []
    new_slide_html = {}
    new_mirror_html = {}
    new_audio = {}

    for new_idx, old_id in enumerate(NEW_ORDER, start=1):
        s = dict(old_slides[old_id - 1])
        new_mod = target_module_name(new_idx, s["module"])
        cfg = BOUNDARY_OVERRIDES.get(new_idx)

        s["id"] = new_idx
        s["num"] = f"{new_idx:02d}"
        s["module"] = new_mod
        if cfg:
            if "title" in cfg:
                s["title"] = cfg["title"]
            if "desc" in cfg:
                s["desc"] = cfg["desc"]
            if "narration" in cfg:
                s["narration"] = cfg["narration"]

        new_slides_json.append(s)
        new_slide_html[new_idx] = patch_html(old_slide_html[old_id], new_idx, new_mod, cfg)
        new_mirror_html[new_idx] = patch_html(old_mirror_html[old_id], new_idx, new_mod, cfg)
        new_audio[new_idx] = old_audio[old_id]

    svg_after = sum(new_slide_html[i].count("<svg") for i in range(1, 97))
    assert svg_before == svg_after and svg_before >= 6, f"SVG count mismatch! {svg_before} -> {svg_after}"

    # 2. Write permuted files atomically
    for i in range(1, 97):
        (SLIDES_DIR / f"slide_{i:02d}.html").write_text(new_slide_html[i], encoding="utf-8")
        (ROOT / f"slide_{i:02d}.html").write_text(new_mirror_html[i], encoding="utf-8")
        (AUDIO_DIR / f"slide_{i:02d}.mp3").write_bytes(new_audio[i])

    serialized = json.dumps(new_slides_json, indent=2, ensure_ascii=False)
    PREVIEW_PATH.write_text(prev_txt[:m.start(2)] + serialized + prev_txt[m.end(2):], encoding="utf-8")

    # 3. Regenerate TRANSCRIPT.md and NARRATION_QA.md in exact 1..96 order
    t_lines = [
        "# BFM Biometric Function Monitor — Delta 96-Slide Presentation Transcript\n\n",
        "**Platform:** BFM Biometric Function Monitor (`delta.00.01.0011` • Independent Open-Source)  \n",
        "**Slides:** 96 slides (Usage-Ordered Tabs `01-FULL SCAN` -> `12-TROUBLESHOOTING`)  \n\n---\n\n",
    ]
    qa_lines = [
        "# BFM Delta Narration QA (96 Slides • `en-AU-NatashaNeural`)\n\n",
        "Every slide is synchronized 1:1 across left visual/SVG/screenshot, right bullet panel, and voice MP3.\n\n",
    ]
    for s in new_slides_json:
        t_lines.append(f"## Slide {s['id']:02d}: {s['title']}\n\n")
        t_lines.append(f"- **Section:** {s['module']}  \n")
        t_lines.append(f"- **Visual:** `{s.get('tab_screenshot', '')}` (`{s.get('tab_title', '')}`)  \n")
        t_lines.append(f"- **Key Takeaway:** {s.get('takeaway', '')}\n\n")
        t_lines.append(f"> {s['narration']}\n\n")

        qa_lines.append(f"### Slide {s['id']:02d} — {s['module']} | {s['title']}\n\n")
        qa_lines.append(f"{s['narration']}\n\n")

    TRANSCRIPT_PATH.write_text("".join(t_lines), encoding="utf-8")
    QA_PATH.write_text("".join(qa_lines), encoding="utf-8")

    # Sanity checks
    forb = re.compile(r"\b(google|veepoo|fitaos|sponsor)\b", re.I)
    for i in range(1, 97):
        assert not forb.search(new_slide_html[i]), f"Forbidden term in slide_{i:02d}.html"
        assert not forb.search(new_slides_json[i - 1]["narration"]), f"Forbidden term in narration {i:02d}"
    print(f"SUCCESS: Permuted all 96 slides & MP3s cleanly into Delta 12-tab order (inline <svg> preserved: {svg_after}).")
    print("Narration re-synthesis required for slides:", sorted(BOUNDARY_OVERRIDES.keys()))


if __name__ == "__main__":
    main()
