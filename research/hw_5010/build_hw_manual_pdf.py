"""Render Veepoo Model 5010 Hardware Architecture & Pinout Manual in Gold-Standard PDF format.

Reuses D:\\veepoo\\Charlie\\scripts\\build_charlie_doc_suite.py (GOLD_STANDARD_CSS and
_md_to_html_fragment) with custom vector SVG engineering diagrams, then compiles to Letter PDF
via Playwright Chromium matching VEEPOO_Watchface_Development_Manual.pdf.
"""

import html
import json
import pathlib
import subprocess
import sys
import tempfile

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
DOCS_DIR = CHARLIE_DIR / "docs"
SCRIPTS_DIR = CHARLIE_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import build_charlie_doc_suite as gold  # noqa: E402

SVG_HW_DIAGRAMS = {
    "HW5010_SYSTEM_BLOCK": """<figure class="svg-figure">
<svg viewBox="0 0 760 320" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">MODEL 5010 HARDWARE SYSTEM BLOCK TOPOLOGY (JL701N / AC701N + GC9307 + BIO-SENSING)</text>

  <!-- Central SoC -->
  <rect x="255" y="54" width="250" height="190" rx="8" fill="#0f172a" stroke="#0284c7" stroke-width="2.2"/>
  <text x="380" y="76" text-anchor="middle" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="12" font-weight="800">Zhuhai JieLi JL701N</text>
  <text x="380" y="92" text-anchor="middle" fill="#cbd5e1" font-family="Consolas, monospace" font-size="8.5">(AC701N / BR28 / JL7012F QFN52)</text>
  <rect x="270" y="102" width="220" height="22" rx="3" fill="#1e293b"/>
  <text x="380" y="117" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="8.5">Dual pi32v2 RISC • 640 KB SRAM</text>
  <rect x="270" y="129" width="220" height="22" rx="3" fill="#1e293b"/>
  <text x="380" y="144" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="8.5">2 MB SIP Flash (Bank A/B + app)</text>
  <rect x="270" y="156" width="220" height="22" rx="3" fill="#1e293b"/>
  <text x="380" y="171" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="8.5">BT 5.3 BR/EDR/BLE (+9dBm / BT_RF)</text>
  <rect x="270" y="183" width="220" height="22" rx="3" fill="#1e293b"/>
  <text x="380" y="198" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="8.5">2D IMD Engine • 4xSPI • 2xI2C • ADC</text>
  <rect x="270" y="210" width="220" height="22" rx="3" fill="#0369a1"/>
  <text x="380" y="225" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="8.5">Buck DC-DC • LDO • 200mA LiPo PMU</text>

  <!-- Left Peripherals -->
  <rect x="18" y="54" width="185" height="62" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="110" y="72" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">External QSPI NOR Flash</text>
  <text x="110" y="86" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="8">PC01 CLK | PC03 CS# | PC08 PWR</text>
  <text x="110" y="100" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">IO0..3: PC02/04/05/00 (FatFS)</text>

  <rect x="18" y="130" width="185" height="62" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="110" y="148" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">GalaxyCore GC9307 TFT</text>
  <text x="110" y="162" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="8">240x284 RGB565 • 60Hz TE • IMD</text>
  <text x="110" y="176" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">4-Wire SPI (SCK/MOSI/CS/DC/RST)</text>

  <rect x="18" y="206" width="185" height="54" rx="5" fill="#ffffff" stroke="#64748b" stroke-width="1.4"/>
  <text x="110" y="224" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">CST816D Touch + UART</text>
  <text x="110" y="238" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">I2C 0x15 (IRQ/RST) • PA04 1Mbps</text>

  <!-- Right Peripherals -->
  <rect x="557" y="54" width="185" height="68" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="650" y="72" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Optical PPG &amp; Glucose AFE</text>
  <text x="650" y="86" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="8">Green/Red/IR + PD (I2C/SPI)</text>
  <text x="650" y="100" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">SpO2 • HRV • BloodComp • Glu(tag=4)</text>

  <rect x="557" y="136" width="185" height="60" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="650" y="154" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Lead-I ECG &amp; Skin Temp</text>
  <text x="650" y="168" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="8">Bezel/Back Electrodes (ecg=6)</text>
  <text x="650" y="182" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">NTC Thermistor -> 10-bit SARADC</text>

  <rect x="557" y="210" width="185" height="50" rx="5" fill="#ffffff" stroke="#64748b" stroke-width="1.4"/>
  <text x="650" y="228" text-anchor="middle" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">3-Axis IMU (SC7A20 class)</text>
  <text x="650" y="242" text-anchor="middle" fill="#334155" font-family="Consolas, monospace" font-size="8">I2C (0x18/19) + INT1 Wake/Steps</text>

  <!-- Power & Crystals Bottom Bar -->
  <rect x="255" y="260" width="250" height="44" rx="5" fill="#fffbeb" stroke="#d97706" stroke-width="1.4"/>
  <text x="380" y="278" text-anchor="middle" fill="#92400e" font-family="Segoe UI, Arial" font-size="9" font-weight="700">Clocks, RF &amp; Power Rails</text>
  <text x="380" y="293" text-anchor="middle" fill="#78350f" font-family="Consolas, monospace" font-size="8">24MHz + 32.768kHz | VPWR 5V | VBAT 3.8V | IOVDD 3.3V</text>

  <!-- Connectors -->
  <line x1="203" y1="85" x2="255" y2="85" stroke="#0284c7" stroke-width="2"/>
  <line x1="203" y1="160" x2="255" y2="160" stroke="#0284c7" stroke-width="2"/>
  <line x1="203" y1="230" x2="255" y2="230" stroke="#64748b" stroke-width="1.6"/>
  <line x1="505" y1="88" x2="557" y2="88" stroke="#0284c7" stroke-width="2"/>
  <line x1="505" y1="166" x2="557" y2="166" stroke="#0284c7" stroke-width="2"/>
  <line x1="505" y1="232" x2="557" y2="232" stroke="#64748b" stroke-width="1.6"/>
  <line x1="380" y1="244" x2="380" y2="260" stroke="#d97706" stroke-width="2"/>
</svg>
<figcaption>Figure 1: Model 5010 System Block Architecture, Verified Bus Assignments, and Live 0xA7 Sensor Integration.</figcaption>
</figure>""",

    "HW5010_QFN52_PINOUT": """<figure class="svg-figure">
<svg viewBox="0 0 760 285" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">JL7012F (AC701N) QFN52 (6x6mm) FUNCTIONAL DOMAINS &amp; MODEL 5010 VERIFIED PINS</text>

  <!-- Center QFN52 Chip -->
  <rect x="295" y="68" width="170" height="170" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/>
  <rect x="330" y="103" width="100" height="100" rx="4" fill="#1e293b" stroke="#64748b" stroke-dasharray="4,3"/>
  <text x="380" y="148" text-anchor="middle" fill="#f8fafc" font-family="Segoe UI, Arial" font-size="11" font-weight="700">JL7012F</text>
  <text x="380" y="164" text-anchor="middle" fill="#94a3b8" font-family="Consolas, monospace" font-size="8.5">QFN52 • 6x6 mm</text>
  <text x="380" y="180" text-anchor="middle" fill="#38bdf8" font-family="Consolas, monospace" font-size="8">EPAD = VSS/GND</text>
  <circle cx="310" cy="83" r="4.5" fill="#38bdf8"/>

  <!-- Left Domain (Power & RF) -->
  <rect x="20" y="54" width="235" height="92" rx="5" fill="#ffffff" stroke="#d97706" stroke-width="1.5"/>
  <text x="32" y="72" fill="#92400e" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Power, Buck PMU &amp; RF Sector [Ref]</text>
  <text x="32" y="88" fill="#334155" font-family="Consolas, monospace" font-size="8">Pin 1: PB9 (HV / ADC9) | Pin 2: PGND</text>
  <text x="32" y="102" fill="#334155" font-family="Consolas, monospace" font-size="8">Pin 3: SW (Inductor)   | Pin 4: VBAT</text>
  <text x="32" y="116" fill="#334155" font-family="Consolas, monospace" font-size="8">Pin 5~: VPWR (5V Chg)  | IOVDD (3.3V)</text>
  <text x="32" y="130" fill="#0369a1" font-family="Consolas, monospace" font-size="8">Pin 14~: BT_RF | 15/16: XOSCI/O 24MHz</text>

  <!-- Left Bottom (Debug UART & PA/PB) -->
  <rect x="20" y="160" width="235" height="90" rx="5" fill="#ffffff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="32" y="178" fill="#0369a1" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Port A &amp; Port B Banks [5010 Binary]</text>
  <text x="32" y="194" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2" font-weight="700">PA04 (Idx 4): UTTX 1,000,000 bps</text>
  <text x="32" y="208" fill="#334155" font-family="Consolas, monospace" font-size="8">MMIO JL_PORTA = 0x00FD5000</text>
  <text x="32" y="222" fill="#334155" font-family="Consolas, monospace" font-size="8">MMIO JL_PORTB = 0x00FD5100</text>
  <text x="32" y="236" fill="#334155" font-family="Consolas, monospace" font-size="8">PB1: HV Pull-up / Reset / LP_Touch</text>

  <!-- Right Top (Port C External QSPI Flash) -->
  <rect x="505" y="54" width="235" height="106" rx="5" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="517" y="72" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Port C QSPI NOR Flash [5010 VERIFIED]</text>
  <text x="517" y="88" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">PC01 (Idx 33): QSPI SCLK</text>
  <text x="517" y="102" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">PC03 (Idx 35): Flash CS# (Port 1A)</text>
  <text x="517" y="116" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">PC02/04/05/00: QSPI IO0 / IO1 / IO2 / IO3</text>
  <text x="517" y="130" fill="#0f172a" font-family="Consolas, monospace" font-size="8.2">PC08 (Idx 40): External Flash PWR Ctrl</text>
  <text x="517" y="146" fill="#0369a1" font-family="Consolas, monospace" font-size="8">MMIO JL_PORTC = 0x00FD5200</text>

  <!-- Right Bottom (MMIO Extended & Display) -->
  <rect x="505" y="174" width="235" height="76" rx="5" fill="#ffffff" stroke="#64748b" stroke-width="1.5"/>
  <text x="517" y="192" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">Extended Ports &amp; IMD SPI LCD</text>
  <text x="517" y="208" fill="#334155" font-family="Consolas, monospace" font-size="8">PORTD/E/G/P: 0xFD5300..0xFD5700</text>
  <text x="517" y="222" fill="#334155" font-family="Consolas, monospace" font-size="8">GC9307 SPI (RST/CS/DC/EN logged PA04)</text>
  <text x="517" y="236" fill="#334155" font-family="Consolas, monospace" font-size="8">I2C0/1: Touch 0x15 + IMU + PPG AFE</text>

  <line x1="255" y1="100" x2="295" y2="100" stroke="#d97706" stroke-width="1.8"/>
  <line x1="255" y1="205" x2="295" y2="205" stroke="#0284c7" stroke-width="1.8"/>
  <line x1="465" y1="105" x2="505" y2="105" stroke="#0284c7" stroke-width="2"/>
  <line x1="465" y1="210" x2="505" y2="210" stroke="#64748b" stroke-width="1.8"/>
</svg>
<figcaption>Figure 2: JL701N / JL7012F QFN52 Pad Domains, Extracted MMIO Register Bases, and Model 5010 Verified Port C / PA04 Wiring.</figcaption>
</figure>""",

    "HW5010_FLASH_MAP": """<figure class="svg-figure">
<svg viewBox="0 0 760 225" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">MODEL 5010 DUAL-FLASH MEMORY MAP (2 MB INTERNAL SIP + EXTERNAL QSPI FATFS)</text>

  <!-- Internal Flash Bar -->
  <text x="20" y="56" fill="#0f172a" font-family="Segoe UI, Arial" font-size="10" font-weight="700">A. Internal 2 MB (16 Mbit) SIP Flash — Bank A (flash.bin = 1,556,480 B) + Bank B (flash2.bin)</text>
  <rect x="20" y="66" width="85" height="44" fill="#0284c7" stroke="#0f172a"/>
  <text x="62" y="85" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="7.5" font-weight="700">uboot.boot</text>
  <text x="62" y="99" text-anchor="middle" fill="#e0f2fe" font-family="Consolas, monospace" font-size="7">0x00C0 (3.8K)</text>

  <rect x="105" y="66" width="80" height="44" fill="#0369a1" stroke="#0f172a"/>
  <text x="145" y="85" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="7.5" font-weight="700">isd_config</text>
  <text x="145" y="99" text-anchor="middle" fill="#e0f2fe" font-family="Consolas, monospace" font-size="7">0x0F93 (178B)</text>

  <rect x="185" y="66" width="115" height="44" fill="#0d9488" stroke="#0f172a"/>
  <text x="242" y="85" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="7.5" font-weight="700">user_api.bin</text>
  <text x="242" y="99" text-anchor="middle" fill="#ccfbf1" font-family="Consolas, monospace" font-size="7">0x1045 (21.6K pi32v2)</text>

  <rect x="300" y="66" width="350" height="44" fill="#334155" stroke="#0f172a"/>
  <text x="475" y="85" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="8.2" font-weight="700">app_dir_head (0x7000..0x17C000, flags=0xFF81 Encrypted MCU App + RTOS)</text>
  <text x="475" y="99" text-anchor="middle" fill="#cbd5e1" font-family="Consolas, monospace" font-size="7.2">Includes BLE Stack, PPG Glucose Estimator, GC9307 UI Action Watch Table</text>

  <rect x="650" y="66" width="90" height="44" fill="#d97706" stroke="#0f172a"/>
  <text x="695" y="85" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="7.5" font-weight="700">key_mac</text>
  <text x="695" y="99" text-anchor="middle" fill="#fef3c7" font-family="Consolas, monospace" font-size="7">0x1FF000 (4K)</text>

  <!-- External Flash Bar -->
  <text x="20" y="138" fill="#0f172a" font-family="Segoe UI, Arial" font-size="10" font-weight="700">B. External Quad-SPI NOR Flash (PC00..PC05, PC08) — Plaintext FatFS (7,486,928 B Active)</text>
  <rect x="20" y="148" width="245" height="44" fill="#0284c7" stroke="#0f172a"/>
  <text x="142" y="167" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="8.2" font-weight="700">/KONE (Cluster 2)</text>
  <text x="142" y="181" text-anchor="middle" fill="#e0f2fe" font-family="Consolas, monospace" font-size="7.5">4,058,592 B (App UI &amp; Icons)</text>

  <rect x="265" y="148" width="60" height="44" fill="#0369a1" stroke="#0f172a"/>
  <text x="295" y="167" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="7.5" font-weight="700">SIDEBAR</text>
  <text x="295" y="181" text-anchor="middle" fill="#e0f2fe" font-family="Consolas, monospace" font-size="7">250 KB</text>

  <rect x="325" y="148" width="125" height="44" fill="#0f766e" stroke="#0f172a"/>
  <text x="387" y="167" text-anchor="middle" fill="#ffffff" font-family="Consolas, monospace" font-size="7.8" font-weight="700">WATCH308..000</text>
  <text x="387" y="181" text-anchor="middle" fill="#ccfbf1" font-family="Consolas, monospace" font-size="7">6 Dials (1.09 MB)</text>

  <rect x="450" y="148" width="155" height="44" fill="#1e293b" stroke="#0f172a"/>
  <text x="527" y="167" text-anchor="middle" fill="#f8fafc" font-family="Consolas, monospace" font-size="8" font-weight="700">/FONT (Cluster 1323)</text>
  <text x="527" y="181" text-anchor="middle" fill="#cbd5e1" font-family="Consolas, monospace" font-size="7.2">2,089,984 B</text>

  <rect x="605" y="148" width="135" height="44" fill="#ecfeff" stroke="#0284c7" stroke-dasharray="4,2"/>
  <text x="672" y="167" text-anchor="middle" fill="#0369a1" font-family="Consolas, monospace" font-size="7.8" font-weight="700">Free FatFS Space</text>
  <text x="672" y="181" text-anchor="middle" fill="#0c4a6e" font-family="Consolas, monospace" font-size="7">Slot 6 (/WATCH129) + BG</text>
</svg>
<figcaption>Figure 3: Exact Dual-Flash Partition Map Across Internal 2 MB SIP NOR Flash and External Quad-SPI NOR Flash.</figcaption>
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
      headerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>VEEPOO MODEL 5010 HARDWARE ARCHITECTURE &amp; PINOUT MANUAL</span><span>BFM BIOMETRIC FUNCTION MONITOR (CHARLIE)</span></div>',
      footerTemplate: '<div style="font-size:7.5pt;color:#64748b;width:100%;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>The Author &amp; Google Gemini AI &bull; Release charlie.00.01.0026</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>'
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
    """Build Gold-Standard HTML and PDF for VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL."""
    md_path = DOCS_DIR / "VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL.md"
    html_path = DOCS_DIR / "VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL.html"
    pdf_path = DOCS_DIR / "VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL.pdf"

    md_text = md_path.read_text(encoding="utf-8")
    if gold.BOX_CHARS_RE.search(md_text):
        raise ValueError(f"Unicode box-art found in {md_path}")

    # Register SVG diagrams with build_charlie_doc_suite cleanly without editing it on disk
    gold.SVG_DIAGRAMS.update(SVG_HW_DIAGRAMS)
    gold._render_md_to_gold_html(
        md_text,
        "Veepoo Model 5010 Hardware Architecture, Bus Topology & Pinout Reference Manual",
        "BFM-CHARLIE-HW-5010",
        html_path,
    )
    htxt = html_path.read_text(encoding="utf-8").replace("charlie.00.01.0021", "charlie.00.01.0026")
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
