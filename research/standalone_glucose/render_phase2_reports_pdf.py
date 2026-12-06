"""Render Phase 2 RE and Provenance Markdown reports to Gold-Standard HTML and PDF.

Reuses D:\\veepoo\\Charlie\\scripts\\build_charlie_doc_suite.py's exact Gold-Standard CSS
and Markdown-to-HTML converter, then drives Playwright Chromium to emit print-quality PDFs
matching VEEPOO_Watchface_Development_Manual.pdf.
"""

import pathlib
import subprocess
import sys

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
DOCS_DIR = CHARLIE_DIR / "docs"
SCRIPTS_DIR = CHARLIE_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_charlie_doc_suite as gold  # noqa: E402

TARGETS = [
    {
        "md": DOCS_DIR / "5010_STANDALONE_GLUCOSE_RE_REPORT.md",
        "html": DOCS_DIR / "5010_STANDALONE_GLUCOSE_RE_REPORT.html",
        "pdf": DOCS_DIR / "5010_STANDALONE_GLUCOSE_RE_REPORT.pdf",
        "title": "Model 5010 Standalone 15-Minute Glucose (mg/dL) Reverse-Engineering Report",
        "code": "BFM-CHARLIE-RE-5010-GLU",
        "header": "MODEL 5010 STANDALONE GLUCOSE REVERSE-ENGINEERING REPORT",
    },
    {
        "md": DOCS_DIR / "5010_ORIGINAL_INVENTORS_PROVENANCE_REPORT.md",
        "html": DOCS_DIR / "5010_ORIGINAL_INVENTORS_PROVENANCE_REPORT.html",
        "pdf": DOCS_DIR / "5010_ORIGINAL_INVENTORS_PROVENANCE_REPORT.pdf",
        "title": "Model 5010 Original Code & Technology Inventors Provenance Report",
        "code": "BFM-CHARLIE-PROV-5010-INV",
        "header": "MODEL 5010 ORIGINAL CODE & TECHNOLOGY INVENTORS REPORT",
    },
]

NODE_SCRIPT = r"""
const { chromium } = require('D:/veepoo/node_modules/playwright');
const fs = require('fs');
const targets = JSON.parse(process.argv[2]);
(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  });
  try {
    const page = await browser.newPage();
    for (const item of targets) {
      await page.goto('file:///' + item.html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 60000 });
      await page.pdf({
        path: item.pdf,
        format: 'Letter',
        printBackground: true,
        displayHeaderFooter: true,
        margin: { top: '0.72in', bottom: '0.72in', left: '0.6in', right: '0.6in' },
        headerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>' + item.header + '</span><span>BFM BIOMETRIC FUNCTION MONITOR (CHARLIE)</span></div>',
        footerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>The Author &amp; Google Gemini AI &bull; Release charlie.00.01.0025</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
      });
      const hdr = fs.readFileSync(item.pdf).slice(0, 5).toString();
      const sz = fs.statSync(item.pdf).size;
      if (hdr !== '%PDF-' || sz < 10000) {
        throw new Error('Invalid PDF emitted: ' + item.pdf);
      }
      console.log('PDF_OK:', item.pdf, 'BYTES:', sz);
    }
  } finally {
    await browser.close();
  }
})();
"""


def main():
    """Generate Gold-Standard HTML and PDF artifacts for both Phase 2 reports."""
    import json
    import tempfile

    pw_targets = []
    for t in TARGETS:
        md_text = t["md"].read_text(encoding="utf-8")
        if gold.BOX_CHARS_RE.search(md_text):
            raise ValueError(f"Box-art character found in {t['md']}")
        gold._render_md_to_gold_html(md_text, t["title"], t["code"], t["html"])
        # Upgrade banner release string cleanly to charlie.00.01.0025
        h_txt = t["html"].read_text(encoding="utf-8").replace("charlie.00.01.0021", "charlie.00.01.0025")
        t["html"].write_text(h_txt, encoding="utf-8")
        pw_targets.append({
            "html": str(t["html"]).replace("\\", "/"),
            "pdf": str(t["pdf"]).replace("\\", "/"),
            "header": t["header"],
        })

    tf = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    tf.write(NODE_SCRIPT)
    tf.close()
    try:
        res = subprocess.run(
            ["node", tf.name, json.dumps(pw_targets)],
            capture_output=True,
            text=True,
            check=True,
        )
        print(res.stdout.strip())
    except Exception as exc:
        print(f"[MIL-SPEC HANDLED FAULT] Playwright PDF build failed: {exc}")
        raise
    finally:
        pathlib.Path(tf.name).unlink(missing_ok=True)


if __name__ == "__main__":
    main()
