"""Build single-file self-contained offline BFM_Delta_Presentation.html (zero unzip, zero .exe).

Embeds:
- All 96 standalone HTML slides (slides/slide_01.html..slide_96.html), preserving all 6 inline <svg>
  diagrams, Slide 2's 8:00 AM Circle of Use, and Slide 7's Team Graphic intact.
- Deduplicated base64 data URIs for every referenced image.
- All 96 en-AU-NatashaNeural MP3 audio tracks as base64 data URIs.
"""

import base64
import json
import mimetypes
import pathlib
import re

ROOT = pathlib.Path(r"D:\JVEEPOO\Delta")
PRES = ROOT / "presentation"
OUT_HTML = ROOT / "BFM_Delta_Presentation.html"

FORBIDDEN_VENDOR_RE = re.compile(r"\b(google|veepoo|fitaos|sponsor|sponsors|sponsorship)\b", re.I)


def _to_data_uri(path: pathlib.Path, default_mime: str) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    mime = mime or default_mime
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def main():
    txt = (PRES / "preview.html").read_text(encoding="utf-8")
    m = re.search(r"const slides = (\[.*?\]);\s*\n", txt, re.S)
    assert m, "Could not locate const slides in preview.html"
    slides = json.loads(m.group(1))
    assert len(slides) == 96, f"Expected 96 slides, got {len(slides)}"

    # Collect all referenced image paths across preview.html + slides/slide_01..96.html
    img_rels = {s["tab_screenshot"] for s in slides if s.get("tab_screenshot")}
    embedded_slides = {}
    for s in slides:
        num = s["num"]
        sh_path = PRES / "slides" / f"slide_{num}.html"
        sh = sh_path.read_text(encoding="utf-8")
        for m_img in re.findall(r'''src=["'](?:\.\./)?(images/[^"']+)["']''', sh):
            img_rels.add(m_img)
        embedded_slides[num] = sh

    fly_dir = PRES / "images" / "fly3d"
    if fly_dir.is_dir():
        for fp in sorted(fly_dir.glob("*.jpg")):
            img_rels.add(f"images/fly3d/{fp.name}")

    embedded_images = {}
    for rel in sorted(img_rels):
        ip = PRES / rel
        assert ip.is_file(), f"Missing image {ip}"
        embedded_images[rel] = _to_data_uri(ip, "image/png")

    embedded_audio = {}
    for s in slides:
        num = s["num"]
        mp3 = PRES / "audio" / f"slide_{num}.mp3"
        assert mp3.is_file() and mp3.stat().st_size > 10000, f"Missing/small {mp3}"
        embedded_audio[num] = _to_data_uri(mp3, "audio/mpeg")

    # Escape </script> inside JSON payloads safely so outer <script> never closes early
    def safe_json(obj) -> str:
        return json.dumps(obj, ensure_ascii=False).replace("</script>", "<\\/script>").replace("</SCRIPT>", "<\\/SCRIPT>")

    payload_block = (
        f"const EMBEDDED_IMAGES = {safe_json(embedded_images)};\n"
        f"    const EMBEDDED_SLIDES = {safe_json(embedded_slides)};\n"
        f"    const EMBEDDED_AUDIO = {safe_json(embedded_audio)};\n"
        "    function _resolveOfflineSlideHtml(num) {\n"
        "      let raw = EMBEDDED_SLIDES[num] || '';\n"
        "      raw = raw.replace(/(?:\\.\\.\\/)?(images\\/[^\"'\\s>]+)/g, function(full, key) {\n"
        "        return EMBEDDED_IMAGES[key] || full;\n"
        "      });\n"
        "      raw = raw.replace(\n"
        "        \"'images/fly3d/bfm_3d_fly_' + String(i).padStart(2, '0') + '.jpg'\",\n"
        "        \"(window.parent && window.parent.EMBEDDED_IMAGES && window.parent.EMBEDDED_IMAGES['images/fly3d/bfm_3d_fly_' + String(i).padStart(2, '0') + '.jpg']) || ''\"\n"
        "      );\n"
        "      raw = raw.replace(\n"
        "        \"'images/fly3d/bfm_3d_fly_' + pad + '.jpg'\",\n"
        "        \"(window.parent && window.parent.EMBEDDED_IMAGES && window.parent.EMBEDDED_IMAGES['images/fly3d/bfm_3d_fly_' + pad + '.jpg']) || ''\"\n"
        "      );\n"
        "      return raw;\n"
        "    }\n"
    )

    # Patch preview.html cleanly
    assert '<iframe id="slideIframe" src="slides/slide_01.html"></iframe>' in txt
    out = txt.replace('<iframe id="slideIframe" src="slides/slide_01.html"></iframe>', '<iframe id="slideIframe"></iframe>', 1)

    assert "const nextSrc = `audio/slide_${s.num}.mp3`;" in out
    out = out.replace("const nextSrc = `audio/slide_${s.num}.mp3`;", "const nextSrc = EMBEDDED_AUDIO[s.num] || '';", 1)

    assert "document.getElementById('slideIframe').src = `slides/slide_${s.num}.html`;" in out
    out = out.replace(
        "document.getElementById('slideIframe').src = `slides/slide_${s.num}.html`;",
        "document.getElementById('slideIframe').srcdoc = _resolveOfflineSlideHtml(s.num);",
        1,
    )

    anchor = "const audioEl = document.getElementById('audioPlayer');"
    # Insert payload block cleanly right after `const slides = [...];`
    m2 = re.search(r"(const slides = \[.*?\];\s*\n)", out, re.S)
    assert m2
    out = out[:m2.end(1)] + "    " + payload_block + out[m2.end(1):]

    OUT_HTML.write_text(out, encoding="utf-8")
    sz_mb = OUT_HTML.stat().st_size / (1024 * 1024)
    assert sz_mb < 65.0, f"Offline HTML too large: {sz_mb:.2f} MB"
    print(f"[OFFLINE HTML OK] {OUT_HTML.name}: {sz_mb:.2f} MB (96 slides, {len(embedded_images)} images, 96 MP3s)")


if __name__ == "__main__":
    main()
