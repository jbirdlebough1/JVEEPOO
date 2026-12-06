"""Render Model 5010 Optical PPG Sensor Deep-Dive Monograph to Gold-Standard HTML and PDF.

Reuses D:\\veepoo\\Charlie\\scripts\\build_charlie_doc_suite.py (GOLD_STANDARD_CSS and
_md_to_html_fragment) with 3 custom vector SVG optical engineering diagrams, then compiles to
Letter PDF via Playwright Chromium matching VEEPOO_Watchface_Development_Manual.pdf.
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

SVG_OPTICAL_DIAGRAMS = {
    "OPT_VC9201_PINOUT": """<figure class="svg-figure">
<svg viewBox="0 0 760 295" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">WEIKEXIN (VCARE) VC9201 QFN-16 (3x3mm) PINOUT &amp; VP60A2 OPTICAL INTERFACE</text>

  <!-- QFN-16 Package Center -->
  <rect x="305" y="72" width="150" height="150" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/>
  <rect x="335" y="102" width="90" height="90" rx="4" fill="#1e293b" stroke="#64748b" stroke-dasharray="4,3"/>
  <text x="380" y="142" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">VC9201</text>
  <text x="380" y="158" text-anchor="middle" fill="#94a3b8" font-family="Consolas, monospace" font-size="8.2">QFN-16 (3x3mm)</text>
  <text x="380" y="173" text-anchor="middle" fill="#38bdf8" font-family="Consolas, monospace" font-size="8">I2C Addr: 0x33</text>
  <circle cx="319" cy="86" r="4.5" fill="#38bdf8"/>

  <!-- Left Pins 1..4 -->
  <rect x="20" y="68" width="235" height="95" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="32" y="86" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Pins 1–4 (LED Drivers &amp; PD Input)</text>
  <text x="32" y="103" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">Pin 1  RLED : Red 660nm LED Cathode</text>
  <text x="32" y="117" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">Pin 2  ILED : IR 940nm LED Cathode</text>
  <text x="32" y="131" fill="#0369a1" font-family="Consolas, monospace" font-size="8.2">Pin 3  EPDN : External PD Cathode</text>
  <text x="32" y="145" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 4  AVDD : 3.0–3.6V Analog (100nF)</text>

  <!-- Bottom Pins 5..8 -->
  <rect x="20" y="176" width="235" height="95" rx="5" fill="#ffffff" stroke="#64748b" stroke-width="1.4"/>
  <text x="32" y="194" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Pins 5–8 (Supply, Reset &amp; MCU IRQ)</text>
  <text x="32" y="211" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 5  AVDD  : Analog Power (100nF)</text>
  <text x="32" y="225" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 6  VDDIO : 1.8–3.6V Logic Supply</text>
  <text x="32" y="239" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 7  RSTN  : Active-Low Chip Reset</text>
  <text x="32" y="253" fill="#0369a1" font-family="Consolas, monospace" font-size="8.2">Pin 8  INT   : FIFO / Wear IRQ -> JL701N</text>

  <!-- Right Pins 9..12 -->
  <rect x="505" y="176" width="235" height="95" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="517" y="194" fill="#0369a1" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Pins 9–12 (I2C Host Bus &amp; Power)</text>
  <text x="517" y="211" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">Pin 9  SCL  : I2C Clock (up to 400kHz)</text>
  <text x="517" y="225" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">Pin 10 SDA  : I2C Data (7-bit 0x33)</text>
  <text x="517" y="239" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 11 GND  : System Ground (+EPAD)</text>
  <text x="517" y="253" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 12 DVDD : Digital Core Cap (100nF)</text>

  <!-- Top Pins 13..16 -->
  <rect x="505" y="68" width="235" height="95" rx="5" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.6"/>
  <text x="517" y="86" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Pins 13–16 (Green Driver &amp; Bias)</text>
  <text x="517" y="103" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 13 DVDD : Digital Core (100nF)</text>
  <text x="517" y="117" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 14 VCP  : Green LED Boost / Ctrl</text>
  <text x="517" y="131" fill="#334155" font-family="Consolas, monospace" font-size="8.2">Pin 15 VCH  : Internal Bias Reference</text>
  <text x="517" y="145" fill="#0369a1" font-family="Consolas, monospace" font-size="8.2">Pin 16 GLED : Green 530nm LED Cathode</text>

  <line x1="255" y1="115" x2="305" y2="115" stroke="#0284c7" stroke-width="1.8"/>
  <line x1="255" y1="205" x2="305" y2="205" stroke="#64748b" stroke-width="1.6"/>
  <line x1="455" y1="115" x2="505" y2="115" stroke="#0284c7" stroke-width="1.8"/>
  <line x1="455" y1="205" x2="505" y2="205" stroke="#0284c7" stroke-width="1.8"/>
</svg>
<figcaption>Figure 1: Chengdu Weikexin (Vcare) VC9201 QFN-16 Package Pin Assignment &amp; Companion VP60A2 Optical Connections.</figcaption>
</figure>""",

    "OPT_SIGNAL_CHAIN": """<figure class="svg-figure">
<svg viewBox="0 0 760 225" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">END-TO-END WRIST PPG SIGNAL CHAIN (OFE -&gt; AFE -&gt; JL701N -&gt; 0xF008 BLE)</text>

  <rect x="18" y="64" width="165" height="122" rx="6" fill="#ffffff" stroke="#0d9488" stroke-width="1.8"/>
  <text x="100" y="83" text-anchor="middle" fill="#0f766e" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">1. Optical Chamber (OFE)</text>
  <text x="100" y="99" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">VP60A2 / OSRAM SFH2703</text>
  <text x="100" y="114" text-anchor="middle" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">530nm + 660nm + 940nm</text>
  <text x="100" y="129" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Optical Baffle Barrier</text>
  <text x="100" y="144" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Broadband Silicon PIN PD</text>
  <text x="100" y="160" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="7.8">(AC/DC Ratio ~0.2%–2%)</text>

  <rect x="203" y="64" width="165" height="122" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="285" y="83" text-anchor="middle" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">2. Mixed-Signal AFE</text>
  <text x="285" y="99" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">VC9201 / GH3220 / HX3690</text>
  <text x="285" y="114" text-anchor="middle" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">TIA + Ambient IDAC Cancel</text>
  <text x="285" y="129" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.8">16–24b ADC + 128B FIFO</text>
  <text x="285" y="144" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.8">LED DAC: 1.25–155 mA AGC</text>
  <text x="285" y="160" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="7.8">(I2C 0x33 + INT Wakeup)</text>

  <rect x="388" y="64" width="175" height="122" rx="6" fill="#0f172a" stroke="#0284c7" stroke-width="1.8"/>
  <text x="475" y="83" text-anchor="middle" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">3. JL701N MCU DSP</text>
  <text x="475" y="99" text-anchor="middle" fill="#cbd5e1" font-family="Consolas, monospace" font-size="8">pi32v2 Watch Firmware</text>
  <text x="475" y="114" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="7.8">IMU Motion Rejection</text>
  <text x="475" y="129" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="7.8">HR / SpO2 / BP / HRV Calc</text>
  <text x="475" y="144" text-anchor="middle" fill="#fbbf24" font-family="Consolas, monospace" font-size="7.8">5-Min Glucose Heuristic</text>
  <text x="475" y="160" text-anchor="middle" fill="#38bdf8" font-family="Consolas, monospace" font-size="7.8">(fiveMinuteData + 0x89)</text>

  <rect x="583" y="64" width="159" height="122" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="662" y="83" text-anchor="middle" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">4. BFM Workstation</text>
  <text x="662" y="99" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">F008 GATT (:8999/:8899)</text>
  <text x="662" y="114" text-anchor="middle" fill="#0f172a" font-family="Consolas, monospace" font-size="7.8">0xDF / 0xA7 Sync</text>
  <text x="662" y="129" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Per-Watch SQLite DB</text>
  <text x="662" y="144" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="7.8">13-Channel Timeline</text>
  <text x="662" y="160" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="7.8">(Non-Diagnostic Biofeedback)</text>

  <line x1="183" y1="125" x2="203" y2="125" stroke="#0284c7" stroke-width="2.2"/>
  <line x1="368" y1="125" x2="388" y2="125" stroke="#0284c7" stroke-width="2.2"/>
  <line x1="563" y1="125" x2="583" y2="125" stroke="#0284c7" stroke-width="2.2"/>
</svg>
<figcaption>Figure 2: Complete Signal Flow from Skin Photons through Silicon AFE &amp; JL701N MCU Estimation to BFM Biometric Function Monitor.</figcaption>
</figure>""",

    "OPT_PHYSICS_BUDGET": """<figure class="svg-figure">
<svg viewBox="0 0 760 220" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">OPTICAL PENETRATION DEPTH &amp; WHY SILICON PHOTODIODES CANNOT SEE DIRECT GLUCOSE BANDS</text>

  <!-- Green Bar -->
  <text x="22" y="64" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9" font-weight="700">525–535 nm (Green)</text>
  <rect x="175" y="50" width="140" height="22" rx="3" fill="#16a34a"/>
  <text x="325" y="65" fill="#334155" font-family="Consolas, monospace" font-size="8.2">0.5–1.0 mm (Capillaries) • High HR SNR • Indirect Glucose Surrogates Only</text>

  <!-- Red Bar -->
  <text x="22" y="98" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9" font-weight="700">655–660 nm (Red)</text>
  <rect x="175" y="84" width="235" height="22" rx="3" fill="#dc2626"/>
  <text x="420" y="99" fill="#334155" font-family="Consolas, monospace" font-size="8.2">1.5–2.5 mm (Dermal Arterioles) • HbO2/Hb SpO2 Differentiation</text>

  <!-- NIR Bar -->
  <text x="22" y="132" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9" font-weight="700">880–940 nm (NIR)</text>
  <rect x="175" y="118" width="325" height="22" rx="3" fill="#4f46e5"/>
  <text x="510" y="133" fill="#334155" font-family="Consolas, monospace" font-size="8.2">2.5–4.0 mm • Max Silicon PD (SFH2703) Efficiency + Wear Detect</text>

  <!-- SWIR Glucose Boundary -->
  <text x="22" y="168" fill="#92400e" font-family="Segoe UI, Arial" font-size="9" font-weight="700">1500–2400 nm (SWIR)</text>
  <rect x="175" y="154" width="430" height="24" rx="3" fill="#fef3c7" stroke="#d97706" stroke-dasharray="5,3"/>
  <text x="390" y="170" text-anchor="middle" fill="#78350f" font-family="Consolas, monospace" font-size="8.2" font-weight="700">True Direct Glucose Molecular Overtone Bands (Beyond 1100 nm Si Cutoff)</text>

  <text x="22" y="202" fill="#475569" font-family="Segoe UI, Arial" font-size="8.2">Note: Broad silicon PIN diodes cut off near 1100 nm; wrist glucose trend features therefore rely on autonomic, vascular, &amp; empirical regression signals.</text>
</svg>
<figcaption>Figure 3: Optical Spectral Penetration Profile vs. Silicon PIN Cutoff (1100 nm) and Direct SWIR Glucose Absorption Window.</figcaption>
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
    await page.pdf({
      path: pdfPath,
      format: 'Letter',
      printBackground: true,
      displayHeaderFooter: true,
      margin: { top: '0.72in', bottom: '0.72in', left: '0.6in', right: '0.6in' },
      headerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>VEEPOO 5010 OPTICAL PPG SENSOR DEEP-DIVE &amp; DEV ECOSYSTEM</span><span>BFM BIOMETRIC FUNCTION MONITOR (CHARLIE)</span></div>',
      footerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>The Author &amp; Google Gemini AI &bull; Release charlie.00.01.0028</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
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
    """Generate Gold-Standard HTML and PDF for VEEPOO_5010_OPTICAL_PPG_SENSOR_DEEP_DIVE."""
    md_path = DOCS_DIR / "VEEPOO_5010_OPTICAL_PPG_SENSOR_DEEP_DIVE.md"
    html_path = DOCS_DIR / "VEEPOO_5010_OPTICAL_PPG_SENSOR_DEEP_DIVE.html"
    pdf_path = DOCS_DIR / "VEEPOO_5010_OPTICAL_PPG_SENSOR_DEEP_DIVE.pdf"

    md_text = md_path.read_text(encoding="utf-8")
    if gold.BOX_CHARS_RE.search(md_text):
        raise ValueError(f"Unicode box-art found in {md_path}")
    if "vertexaisearch" in md_text:
        raise ValueError(f"Redirect vertexaisearch URL found in {md_path}")

    gold.SVG_DIAGRAMS.update(SVG_OPTICAL_DIAGRAMS)
    gold._render_md_to_gold_html(
        md_text,
        "Veepoo Model 5010 Optical PPG Sensor Deep-Dive, Official Datasheets, Literature & Global Dev Groups",
        "BFM-CHARLIE-OPT-5010",
        html_path,
    )
    htxt = html_path.read_text(encoding="utf-8").replace("charlie.00.01.0021", "charlie.00.01.0028")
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
