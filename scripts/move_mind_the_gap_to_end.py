#!/usr/bin/env python3
"""
Move Slide 90 ('Empowering Users, Physicians & Open Science — Mind the Gap')
to the final slot Slide 96 so the release finale reads strictly:
  86-88 Alpha vs Beta -> 89 Beta 0.1.90 -> 90-93 Charlie -> 94-95 Delta -> 96 Mind the Gap.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(r"D:\JVEEPOO\Delta\presentation")
SLIDES_DIR = ROOT / "slides"
AUDIO_DIR = ROOT / "audio"
PREVIEW_PATH = ROOT / "preview.html"
TRANSCRIPT_PATH = ROOT / "TRANSCRIPT.md"
QA_PATH = ROOT / "NARRATION_QA.md"

REMAP = {
    90: 91,  # NEW 90 <- OLD 91 (Charlie 1/4)
    91: 92,  # NEW 91 <- OLD 92 (Charlie 2/4)
    92: 93,  # NEW 92 <- OLD 93 (Charlie 3/4)
    93: 94,  # NEW 93 <- OLD 94 (Charlie 4/4)
    94: 95,  # NEW 94 <- OLD 95 (Delta 1/2)
    95: 96,  # NEW 95 <- OLD 96 (Delta 2/2)
    96: 90,  # NEW 96 <- OLD 90 (Closing: Mind the Gap)
}

NARR_PREFIX_FIXES = {
    91: ("Slide 92 details", "Slide 91 details"),
    92: ("Slide 93 showcases", "Slide 92 showcases"),
    93: ("And finally on Slide 94, Charlie", "Rounding out Charlie on Slide 93, BFM"),
    94: ("Welcome to Slide 95", "Welcome to Slide 94"),
    95: ("On Slide 96,", "On Slide 95,"),
}


def update_slide_numbers(text: str, new_id: int) -> str:
    text, n = re.subn(
        r"(<title>Slide )\d{2}(: )",
        lambda m: f"{m.group(1)}{new_id:02d}{m.group(2)}",
        text, count=1,
    )
    assert n == 1, f"Slide {new_id}: <title> number not found"
    text, n = re.subn(
        r'(<div class="slide-num-badge">SLIDE )\d+( / )\d+(</div>)',
        lambda m: f"{m.group(1)}{new_id:02d}{m.group(2)}96{m.group(3)}",
        text, count=1,
    )
    assert n == 1, f"Slide {new_id}: .slide-num-badge not found"
    return text


def main():
    prev_txt = PREVIEW_PATH.read_text(encoding="utf-8")
    m = re.search(r"(const slides\s*=\s*)(\[.*?\])(;\s*\n)", prev_txt, re.S)
    assert m, "Could not locate const slides in preview.html"
    slides = json.loads(m.group(2))
    assert len(slides) == 96

    # Atomic read of all 90..96 files + full SVG count
    svg_before = sum((SLIDES_DIR / f"slide_{i:02d}.html").read_text(encoding="utf-8").count("<svg") for i in range(1, 97))
    old_json = {old_id: dict(slides[old_id - 1]) for old_id in range(90, 97)}
    old_html = {old_id: (SLIDES_DIR / f"slide_{old_id:02d}.html").read_text(encoding="utf-8") for old_id in range(90, 97)}
    old_mirror = {old_id: (ROOT / f"slide_{old_id:02d}.html").read_text(encoding="utf-8") for old_id in range(90, 97)}
    old_mp3 = {old_id: (AUDIO_DIR / f"slide_{old_id:02d}.mp3").read_bytes() for old_id in range(90, 97)}

    for new_id, old_id in REMAP.items():
        s = dict(old_json[old_id])
        s["id"] = new_id
        s["num"] = f"{new_id:02d}"
        if new_id in NARR_PREFIX_FIXES:
            src_s, rep_s = NARR_PREFIX_FIXES[new_id]
            assert src_s in s["narration"], f"Slide {new_id}: missing narration phrase {src_s!r}"
            s["narration"] = s["narration"].replace(src_s, rep_s, 1)
        slides[new_id - 1] = s

        (SLIDES_DIR / f"slide_{new_id:02d}.html").write_text(update_slide_numbers(old_html[old_id], new_id), encoding="utf-8")
        (ROOT / f"slide_{new_id:02d}.html").write_text(update_slide_numbers(old_mirror[old_id], new_id), encoding="utf-8")
        (AUDIO_DIR / f"slide_{new_id:02d}.mp3").write_bytes(old_mp3[old_id])

    svg_after = sum((SLIDES_DIR / f"slide_{i:02d}.html").read_text(encoding="utf-8").count("<svg") for i in range(1, 97))
    assert svg_before == svg_after and svg_after == 6, f"SVG mismatch: {svg_before} -> {svg_after}"
    assert (SLIDES_DIR / "slide_96.html").read_text(encoding="utf-8").count("<svg") >= 1, "Slide 96 missing inline <svg>"

    serialized = json.dumps(slides, indent=2, ensure_ascii=False)
    PREVIEW_PATH.write_text(prev_txt[:m.start(2)] + serialized + prev_txt[m.end(2):], encoding="utf-8")

    # Regenerate TRANSCRIPT.md and NARRATION_QA.md cleanly
    t_lines = [
        "# BFM Biometric Function Monitor — Delta 96-Slide Presentation Transcript\n\n",
        "**Platform:** BFM Biometric Function Monitor (`delta.00.01.0013` • Independent Open-Source)  \n",
        "**Slides:** 96 slides (Usage-Ordered Tabs `01-FULL SCAN` -> `12-TROUBLESHOOTING`, Releases Alpha->Beta->Charlie->Delta, Closing: Mind the Gap)  \n\n---\n\n",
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

    forb = re.compile(r"\b(google|veepoo|fitaos|sponsor)\b", re.I)
    for num in range(1, 97):
        assert not forb.search((SLIDES_DIR / f"slide_{num:02d}.html").read_text(encoding="utf-8")), f"Forbidden term slide {num}"
        assert not forb.search(slides[num - 1]["narration"]), f"Forbidden term narration {num}"
    print("SUCCESS: Mind the Gap moved to Slide 96; inline SVGs preserved (6); Slides 91-95 narration ready for synthesis.")


if __name__ == "__main__":
    main()
