"""Render Model 5010 Core Flash pi32v2 Disassembly Report to Gold-Standard HTML & PDF.

Reuses D:\\veepoo\\Charlie\\scripts\\build_charlie_doc_suite.py with 2 custom vector
SVG architecture diagrams and compiles to Letter PDF via Playwright Chromium.
"""

import pathlib
import subprocess
import sys
import tempfile

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
DOCS_DIR = CHARLIE_DIR / "docs"
SCRIPTS_DIR = CHARLIE_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_charlie_doc_suite as gold  # noqa: E402

SVG_DISASM_DIAGRAMS = {
    "FLASH_DUAL_BANK_MAP": """<figure class="svg-figure">
<svg viewBox="0 0 760 250" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">MODEL 5010 CORE FLASH A/B BANKS &amp; SHANNON ENTROPY BOUNDARIES (update.ufw)</text>

  <!-- Bank A Bar -->
  <text x="18" y="54" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Bank A (flash.bin: 1,556,480 B) &amp; Bank B (flash2.bin: 1,552,384 B)</text>
  <rect x="18" y="62" width="135" height="62" rx="4" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.6"/>
  <text x="85" y="81" text-anchor="middle" fill="#0c4a6e" font-family="Consolas, monospace" font-size="8.2" font-weight="700">SDFile Header + Boot</text>
  <text x="85" y="96" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.5">uboot.boot (3,795 B)</text>
  <text x="85" y="109" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.5">isd_config.ini (178 B)</text>

  <rect x="157" y="62" width="160" height="62" rx="4" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
  <text x="237" y="81" text-anchor="middle" fill="#166534" font-family="Consolas, monospace" font-size="8.2" font-weight="700">user_api.bin (EXAP)</text>
  <text x="237" y="96" text-anchor="middle" fill="#166534" font-family="Consolas, monospace" font-size="7.5">21,640 B @ 0x00170000</text>
  <text x="237" y="109" text-anchor="middle" fill="#166534" font-family="Consolas, monospace" font-size="7.5">5,784 pi32v2 insns (OPEN)</text>

  <rect x="321" y="62" width="320" height="62" rx="4" fill="#fee2e2" stroke="#dc2626" stroke-width="1.8"/>
  <text x="481" y="81" text-anchor="middle" fill="#991b1b" font-family="Consolas, monospace" font-size="8.5" font-weight="700">app_dir_head (flags=0xFF81 | ENCRYPTED)</text>
  <text x="481" y="96" text-anchor="middle" fill="#7f1d1d" font-family="Consolas, monospace" font-size="7.6">0x007000 (Bank A) / 0x006500 (Bank B) .. 0x17C000</text>
  <text x="481" y="109" text-anchor="middle" fill="#7f1d1d" font-family="Consolas, monospace" font-size="7.6">23 sectors x 64 KB: Entropy H = 7.928 - 7.996 bits/B</text>

  <rect x="645" y="62" width="97" height="62" rx="4" fill="#fef3c7" stroke="#d97706" stroke-width="1.6"/>
  <text x="693" y="83" text-anchor="middle" fill="#92400e" font-family="Consolas, monospace" font-size="8.2" font-weight="700">key_mac</text>
  <text x="693" y="98" text-anchor="middle" fill="#78350f" font-family="Consolas, monospace" font-size="7.2">0x1FF000 (4KB)</text>
  <text x="693" y="111" text-anchor="middle" fill="#78350f" font-family="Consolas, monospace" font-size="7.2">0x1FFF00 (256B)</text>

  <!-- Bottom Boxes: ota.bin & External Flash -->
  <rect x="18" y="142" width="354" height="90" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.6"/>
  <rect x="18" y="142" width="354" height="22" rx="4" fill="#0369a1"/>
  <text x="195" y="157" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">ota.bin (ble_app_ota.bin - UFW Entry 5, 83,298 B)</text>
  <text x="28" y="181" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">Load Base: 0x00140000 | BSS: 0x0015A560 (0xC000 B)</text>
  <text x="28" y="196" fill="#166534" font-family="Consolas, monospace" font-size="7.8">66,112 B Open Code -> 27,539 pi32v2 insns (94 funcs)</text>
  <text x="28" y="211" fill="#334155" font-family="Consolas, monospace" font-size="7.8">17,122 B Packed Data (RCSP_BLE, hw_dma.c, RF_ble, Dec 2022)</text>

  <rect x="388" y="142" width="354" height="90" rx="6" fill="#ffffff" stroke="#0d9488" stroke-width="1.6"/>
  <rect x="388" y="142" width="354" height="22" rx="4" fill="#0f766e"/>
  <text x="565" y="157" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">External Quad-SPI NOR Flash (PC00..05, PC08)</text>
  <text x="398" y="181" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">Live Index 1: /KONE (4,058,592 B, CRC16=0x1BEA) -&gt; Outcome B</text>
  <text x="398" y="196" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Live Index 9: /FONT (2,089,984 B: F_UNIC_20.PIX, gpos, ascii)</text>
  <text x="398" y="211" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Dials: WATCH000..337 + Slot 6 WATCH129 + SIDEBAR (250,288 B)</text>
</svg>
<figcaption>Figure 1: Model 5010 Core Flash Dual-Bank Architecture, Plaintext vs. Encrypted Entropy Boundaries, and External FatFS Partitions.</figcaption>
</figure>""",

    "PI32V2_EXEC_MMIO_MAP": """<figure class="svg-figure">
<svg viewBox="0 0 760 220" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">DISASSEMBLED JL701N (pi32v2) EXECUTION &amp; HARDWARE MMIO CALL GRAPH</text>

  <rect x="18" y="54" width="215" height="145" rx="6" fill="#ffffff" stroke="#16a34a" stroke-width="1.8"/>
  <text x="125" y="74" text-anchor="middle" fill="#166534" font-family="Segoe UI, Arial" font-size="9.2" font-weight="700">user_api.bin (0x00170000)</text>
  <text x="28" y="94" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">EXAP Init: 0x00172E0E</text>
  <text x="28" y="109" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">ui_disp:   0x00172F70</text>
  <text x="28" y="124" fill="#0369a1" font-family="Consolas, monospace" font-size="7.8">veepoo_lcd:0x00172358</text>
  <text x="28" y="139" fill="#334155" font-family="Consolas, monospace" font-size="7.8">lcd_pap:   0x001733C0</text>
  <text x="28" y="154" fill="#334155" font-family="Consolas, monospace" font-size="7.8">lcd_rgb:   0x00173700</text>
  <text x="28" y="175" fill="#166534" font-family="Consolas, monospace" font-size="7.5">33 string XRefs | 66 funcs</text>

  <line x1="233" y1="126" x2="262" y2="126" stroke="#0284c7" stroke-width="2"/>
  <polygon points="262,121 270,126 262,131" fill="#0284c7"/>

  <rect x="270" y="54" width="220" height="145" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="380" y="74" text-anchor="middle" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9.2" font-weight="700">JL701N OS / BootROM Bridge</text>
  <text x="282" y="96" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">Jump Table: 0x0001FD72..FE02</text>
  <text x="282" y="112" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- log_print / MEM_HEAP</text>
  <text x="282" y="127" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- Shared RAM: 0x00FE2D00..34</text>
  <text x="282" y="148" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">ota.bin (0x00140000)</text>
  <text x="282" y="164" fill="#334155" font-family="Consolas, monospace" font-size="7.6">sp=0x125000 | call 0x145A96</text>
  <text x="282" y="179" fill="#334155" font-family="Consolas, monospace" font-size="7.6">BLE RF + RCSP + Flash Prog</text>

  <line x1="490" y1="126" x2="518" y2="126" stroke="#0284c7" stroke-width="2"/>
  <polygon points="518,121 526,126 518,131" fill="#0284c7"/>

  <rect x="526" y="54" width="216" height="145" rx="6" fill="#ffffff" stroke="#475569" stroke-width="1.8"/>
  <text x="634" y="74" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.2" font-weight="700">Hardware MMIO Registers</text>
  <text x="536" y="96" fill="#0369a1" font-family="Consolas, monospace" font-size="7.7">0x00FD1800 : SPI0 (GC9307)</text>
  <text x="536" y="111" fill="#0369a1" font-family="Consolas, monospace" font-size="7.7">0x00FD1C00 : SPI1 (Flash)</text>
  <text x="536" y="126" fill="#334155" font-family="Consolas, monospace" font-size="7.7">0x00FD2000 : UART0 (PA04)</text>
  <text x="536" y="141" fill="#334155" font-family="Consolas, monospace" font-size="7.7">0x00FD3500 : IIC (PPG/IMU)</text>
  <text x="536" y="156" fill="#334155" font-family="Consolas, monospace" font-size="7.7">0x00FD3B00 : WDT / SysTimer</text>
  <text x="536" y="171" fill="#334155" font-family="Consolas, monospace" font-size="7.7">0x00FD5008..58B8 : GPIO/IOMAP</text>
  <text x="536" y="186" fill="#0f766e" font-family="Consolas, monospace" font-size="7.7">0x00FD6000 : IMD LCD DMA</text>
</svg>
<figcaption>Figure 2: Verified pi32v2 Execution Targets, OS Jump Table Bridges, and JL701N Hardware MMIO Map from Plaintext Core Flash Disassembly.</figcaption>
</figure>""",
}

NODE_PDF_SCRIPT = r"""
const { chromium } = require('D:/veepoo/node_modules/playwright');
const fs = require('fs');
const htmlPath = process.argv[2];
const pdfPath = process.argv[3];
(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  });
  try {
    const page = await browser.newPage();
    await page.goto('file:///' + htmlPath.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 60000 });
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.pdf({
      path: pdfPath,
      format: 'Letter',
      printBackground: true,
      displayHeaderFooter: true,
      headerTemplate: '<div style="width:100%;font-size:7.5pt;color:#64748b;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>BFM Biometric Function Monitor &middot; Core Flash pi32v2 Disassembly &amp; KONE Audit</span><span>charlie.00.01.0029</span></div>',
      footerTemplate: '<div style="width:100%;font-size:7.5pt;color:#64748b;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>Author: The Author &middot; Technology Sponsor: Google (Gemini AI)</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>',
      margin: { top: '0.72in', bottom: '0.72in', left: '0.6in', right: '0.6in' }
    });
    const hdr = fs.readFileSync(pdfPath).slice(0, 5).toString();
    const sz = fs.statSync(pdfPath).size;
    if (hdr !== '%PDF-' || sz < 100000) {
      throw new Error('Invalid/undersized PDF: ' + pdfPath + ' bytes=' + sz);
    }
    console.log('PDF_OK:', pdfPath, 'BYTES:', sz);
  } finally {
    await browser.close();
  }
})();
"""


def main():
    """Generate Gold-Standard HTML and PDF for 5010_CORE_FLASH_PI32V2_DISASSEMBLY_REPORT."""
    md_path = DOCS_DIR / "5010_CORE_FLASH_PI32V2_DISASSEMBLY_REPORT.md"
    html_path = DOCS_DIR / "5010_CORE_FLASH_PI32V2_DISASSEMBLY_REPORT.html"
    pdf_path = DOCS_DIR / "5010_CORE_FLASH_PI32V2_DISASSEMBLY_REPORT.pdf"

    md_text = md_path.read_text(encoding="utf-8")
    if gold.BOX_CHARS_RE.search(md_text):
        raise ValueError(f"Unicode box-art found in {md_path}")
    if "vertexaisearch" in md_text:
        raise ValueError(f"Redirect vertexaisearch URL found in {md_path}")
    if "$$" in md_text:
        raise ValueError(f"Raw LaTeX $$ delimiter found in {md_path}")

    gold.SVG_DIAGRAMS.update(SVG_DISASM_DIAGRAMS)
    gold._render_md_to_gold_html(
        md_text,
        "Model 5010 Core Flash pi32v2 Disassembly, Dual-Bank Layout & Live KONE Audit",
        "BFM-CHARLIE-DISASM-5010",
        html_path,
    )
    htxt = html_path.read_text(encoding="utf-8").replace("charlie.00.01.0021", "charlie.00.01.0029")
    html_path.write_text(htxt, encoding="utf-8")

    tf = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    tf.write(NODE_PDF_SCRIPT)
    tf.close()
    try:
        res = subprocess.run(
            ["node", tf.name, str(html_path).replace("\\", "/"), str(pdf_path).replace("\\", "/")],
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
