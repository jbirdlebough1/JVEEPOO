"""Render Market, Remarketer & Clinical Trials Monograph to Gold-Standard HTML and PDF.

Reuses D:\\veepoo\\Charlie\\scripts\\build_charlie_doc_suite.py (GOLD_STANDARD_CSS and
_md_to_html_fragment) with 3 custom vector SVG diagrams, then compiles to Letter PDF via
Playwright Chromium matching VEEPOO_Watchface_Development_Manual.pdf.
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

SVG_MARKET_DIAGRAMS = {
    "MKT_SILICON_TO_REMARKETER_CHAIN": """<figure class="svg-figure">
<svg viewBox="0 0 760 270" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">GLOBAL PPG WATCH SUPPLY CHAIN: SILICON &amp; OPTICAL DIES -> ODM -> 500+ B2B REMARKETERS</text>

  <!-- Tier 1: Optoelectronics & AFE -->
  <rect x="16" y="54" width="170" height="190" rx="6" fill="#ffffff" stroke="#0d9488" stroke-width="1.8"/>
  <rect x="16" y="54" width="170" height="24" rx="5" fill="#0f766e"/>
  <text x="101" y="70" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="9.2" font-weight="700">1. Silicon &amp; Optical Dies</text>
  <text x="26" y="96" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">Optoelectronics (OFE)</text>
  <text x="26" y="110" fill="#334155" font-family="Consolas, monospace" font-size="7.8">ams-OSRAM SFH 2703 / 7072</text>
  <text x="26" y="123" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Vcare VP60A2 Dual-PD</text>
  <text x="26" y="143" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">Mixed-Signal AFEs</text>
  <text x="26" y="157" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Vcare VC9201 (I2C 0x33)</text>
  <text x="26" y="170" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Goodix GH3220 (24b PPG+ECG)</text>
  <text x="26" y="183" fill="#334155" font-family="Consolas, monospace" font-size="7.8">TYHX HX3690 (21b 4-phase)</text>
  <text x="26" y="203" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">MCU + DSP Host SoC</text>
  <text x="26" y="217" fill="#0369a1" font-family="Consolas, monospace" font-size="7.8">JieLi JL701N / JL7012F</text>
  <text x="26" y="230" fill="#334155" font-family="Consolas, monospace" font-size="7.6">160MHz 32b Dual-DSP + FPU</text>

  <!-- Arrow 1->2 -->
  <line x1="186" y1="149" x2="210" y2="149" stroke="#0284c7" stroke-width="2"/>
  <polygon points="210,144 218,149 210,154" fill="#0284c7"/>

  <!-- Tier 2: Shenzhen ODM Stacks -->
  <rect x="218" y="54" width="166" height="190" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.8"/>
  <rect x="218" y="54" width="166" height="24" rx="5" fill="#0369a1"/>
  <text x="301" y="70" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="9.2" font-weight="700">2. Shenzhen ODM Stacks</text>
  <text x="228" y="96" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">Veepoo (0xFEE7 / H Band)</text>
  <text x="228" y="110" fill="#334155" font-family="Consolas, monospace" font-size="7.7">5010, E500, ET480, F57L</text>
  <text x="228" y="123" fill="#0369a1" font-family="Consolas, monospace" font-size="7.7">500+ B2B | 900+ projects</text>
  <text x="228" y="143" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">Yucheng / Kronus</text>
  <text x="228" y="157" fill="#334155" font-family="Consolas, monospace" font-size="7.7">HealthWear (E400/E600/TK12)</text>
  <text x="228" y="177" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">JointCorp (J-Style)</text>
  <text x="228" y="191" fill="#334155" font-family="Consolas, monospace" font-size="7.7">JCHealth / BGEM (2051F)</text>
  <text x="228" y="211" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6" font-weight="700">Tier-1 Closed Ecosystem</text>
  <text x="228" y="225" fill="#334155" font-family="Consolas, monospace" font-size="7.7">Huawei Watch 4 (TruSeen)</text>

  <!-- Arrow 2->3 -->
  <line x1="384" y1="149" x2="408" y2="149" stroke="#0284c7" stroke-width="2"/>
  <polygon points="408,144 416,149 408,154" fill="#0284c7"/>

  <!-- Tier 3: Private-Label Remarketers -->
  <rect x="416" y="54" width="166" height="190" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.8"/>
  <rect x="416" y="54" width="166" height="24" rx="5" fill="#0284c7"/>
  <text x="499" y="70" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="9.2" font-weight="700">3. Private-Label Remarketers</text>
  <text x="426" y="96" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="8.5" font-weight="700">Veepoo H Band Channels:</text>
  <text x="426" y="110" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- Rotating OEMs (~45-55%)</text>
  <text x="426" y="123" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- Lige / Fire-Boltt (select)</text>
  <text x="426" y="136" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- MorePro / Rogbid (select)</text>
  <text x="426" y="149" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- FITAOS / Bearscome / Spovan</text>
  <text x="426" y="169" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="8.5" font-weight="700">Non-Veepoo Remarketers:</text>
  <text x="426" y="183" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- Fitvii / Quantyvo Care</text>
  <text x="426" y="196" fill="#334155" font-family="Consolas, monospace" font-size="7.6">- KOSPET Tank / Dido (Vcare)</text>
  <text x="426" y="218" fill="#0369a1" font-family="Consolas, monospace" font-size="7.6">Est. 12M-18M Veepoo units</text>
  <text x="426" y="231" fill="#0369a1" font-family="Consolas, monospace" font-size="7.6">(10M-11M+ Play Installs)</text>

  <!-- Arrow 3->4 -->
  <line x1="582" y1="149" x2="606" y2="149" stroke="#0284c7" stroke-width="2"/>
  <polygon points="606,144 614,149 606,154" fill="#0284c7"/>

  <!-- Tier 4: Global Distribution -->
  <rect x="614" y="54" width="130" height="190" rx="6" fill="#ffffff" stroke="#475569" stroke-width="1.6"/>
  <rect x="614" y="54" width="130" height="24" rx="5" fill="#334155"/>
  <text x="679" y="70" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="9.2" font-weight="700">4. Marketplaces</text>
  <text x="624" y="98" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.4" font-weight="700">Cross-Border Retail</text>
  <text x="624" y="114" fill="#334155" font-family="Consolas, monospace" font-size="7.7">Amazon US / EU</text>
  <text x="624" y="128" fill="#334155" font-family="Consolas, monospace" font-size="7.7">AliExpress / Temu</text>
  <text x="624" y="142" fill="#334155" font-family="Consolas, monospace" font-size="7.7">Walmart / eBay</text>
  <text x="624" y="156" fill="#334155" font-family="Consolas, monospace" font-size="7.7">Shopify DTC Sites</text>
  <text x="624" y="178" fill="#991b1b" font-family="Segoe UI, Arial" font-size="8.2" font-weight="700">Regulatory Fence:</text>
  <text x="624" y="192" fill="#7f1d1d" font-family="Consolas, monospace" font-size="7.5">Wellness Trend Only</text>
  <text x="624" y="205" fill="#7f1d1d" font-family="Consolas, monospace" font-size="7.5">0% Global Diagnostic</text>
  <text x="624" y="218" fill="#7f1d1d" font-family="Consolas, monospace" font-size="7.5">PPG Glucose Clearance</text>
</svg>
<figcaption>Figure 1: End-to-End Multi-Modal PPG Smartwatch Supply Chain from Optoelectronic/AFE Silicon to 500+ Global B2B Remarketers.</figcaption>
</figure>""",

    "MKT_GLOBAL_REGULATORY_MATRIX": """<figure class="svg-figure">
<svg viewBox="0 0 760 250" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">GLOBAL CLINICAL CLEARANCE REALITY: CLEARED VITAL WEARABLES VS. STANDALONE PPG GLUCOSE</text>

  <!-- Left Column: Cleared Clinical Modalities -->
  <rect x="18" y="48" width="352" height="184" rx="6" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.8"/>
  <rect x="18" y="48" width="352" height="24" rx="5" fill="#15803d"/>
  <text x="194" y="64" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">CLINICALLY CLEARED IN MAJOR JURISDICTIONS</text>
  <text x="30" y="92" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">Single-Lead ECG &amp; PPG AFib Detection</text>
  <text x="30" y="106" fill="#334155" font-family="Consolas, monospace" font-size="7.8">US FDA 510(k)/De Novo, EU CE-MDR, UK MHRA, PMDA, NMPA</text>
  <text x="30" y="126" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">Wrist Micro-Cuff Oscillometric BP</text>
  <text x="30" y="140" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Omron HeartGuide (FDA/PMDA); Huawei Watch D/D2 (NMPA/CE)</text>
  <text x="30" y="160" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">FDA-Cleared CGM Companion Watch Displays</text>
  <text x="30" y="174" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Dexcom G7 / Libre Direct-to-Watch (Apple Watch / Wear OS)</text>
  <text x="30" y="194" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">China Research-Only Risk Screening</text>
  <text x="30" y="208" fill="#166534" font-family="Consolas, monospace" font-size="7.8">Huawei Watch 4 + Beijing 301 Hospital Hyperglycemia Opt-In</text>
  <text x="30" y="222" fill="#166534" font-family="Consolas, monospace" font-size="7.6">(Framed as risk evaluation research; NOT NMPA diagnostic)</text>

  <!-- Right Column: Unapproved Standalone PPG Glucose -->
  <rect x="390" y="48" width="352" height="184" rx="6" fill="#fef2f2" stroke="#dc2626" stroke-width="1.8"/>
  <rect x="390" y="48" width="352" height="24" rx="5" fill="#b91c1c"/>
  <text x="566" y="64" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">ZERO DIAGNOSTIC CLEARANCE GLOBALLY (PPG GLUCOSE)</text>
  <text x="402" y="92" fill="#7f1d1d" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">US FDA (Feb 21, 2024 Safety Communication)</text>
  <text x="402" y="106" fill="#334155" font-family="Consolas, monospace" font-size="7.8">0 cleared standalone non-invasive glucose watches/rings</text>
  <text x="402" y="126" fill="#7f1d1d" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">Health Canada / UK MHRA / Australia TGA</text>
  <text x="402" y="140" fill="#334155" font-family="Consolas, monospace" font-size="7.8">Active public safety advisories &amp; unauthorized-sale crackdowns</text>
  <text x="402" y="160" fill="#7f1d1d" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">EU CE-MDR / Japan PMDA / Korea MFDS / India CDSCO</text>
  <text x="402" y="174" fill="#334155" font-family="Consolas, monospace" font-size="7.8">0 diagnostic approvals without piercing skin or clinical MARD</text>
  <text x="402" y="194" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.8" font-weight="700">Physics &amp; Regulatory Evidentiary Gap</text>
  <text x="402" y="208" fill="#7f1d1d" font-family="Consolas, monospace" font-size="7.8">400-1100nm Si PDs miss 1500-2400nm glucose overtones;</text>
  <text x="402" y="222" fill="#7f1d1d" font-family="Consolas, monospace" font-size="7.6">insulin dosing from unvalidated PPG risks fatal hypoglycemia</text>
</svg>
<figcaption>Figure 2: Global Regulatory Boundary Between Clinically Cleared Wearable Modalities and Unapproved Standalone Non-Invasive PPG Glucose Watches.</figcaption>
</figure>""",

    "MKT_BFM_US_RPM_PIPELINE": """<figure class="svg-figure">
<svg viewBox="0 0 760 220" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="11.5" font-weight="700">U.S. CLINICAL RPM PARALLEL TO BFM BIOMETRIC FUNCTION MONITOR (EPIC FHIR R4 + CMS CPT)</text>

  <rect x="16" y="56" width="168" height="138" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="100" y="76" text-anchor="middle" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9" font-weight="700">1. Edge Acquisition</text>
  <text x="26" y="96" fill="#0f172a" font-family="Consolas, monospace" font-size="7.7">U.S. Clinical RPM:</text>
  <text x="26" y="110" fill="#334155" font-family="Consolas, monospace" font-size="7.5">FDA-cleared CGM, cuff BP,</text>
  <text x="26" y="122" fill="#334155" font-family="Consolas, monospace" font-size="7.5">ECG watch, SpO2 pulse ox</text>
  <text x="26" y="144" fill="#0369a1" font-family="Consolas, monospace" font-size="7.7">BFM Charlie/Beta Parity:</text>
  <text x="26" y="158" fill="#334155" font-family="Consolas, monospace" font-size="7.5">288 5-min epochs/day BLE</text>
  <text x="26" y="170" fill="#334155" font-family="Consolas, monospace" font-size="7.5">5010 PPG/ECG/Temp/Steps</text>
  <text x="26" y="182" fill="#991b1b" font-family="Consolas, monospace" font-size="7.3">(Non-diagnostic gated)</text>

  <line x1="184" y1="125" x2="206" y2="125" stroke="#0284c7" stroke-width="2"/>
  <polygon points="206,120 214,125 206,130" fill="#0284c7"/>

  <rect x="214" y="56" width="168" height="138" rx="6" fill="#ffffff" stroke="#0d9488" stroke-width="1.8"/>
  <text x="298" y="76" text-anchor="middle" fill="#0f766e" font-family="Segoe UI, Arial" font-size="9" font-weight="700">2. Aggregation &amp; FHIR</text>
  <text x="224" y="96" fill="#0f172a" font-family="Consolas, monospace" font-size="7.7">FHIR R4 Data Resources:</text>
  <text x="224" y="110" fill="#334155" font-family="Consolas, monospace" font-size="7.5">- Observation (LOINC/UCUM)</text>
  <text x="224" y="123" fill="#334155" font-family="Consolas, monospace" font-size="7.5">- Device (UDI / firmware)</text>
  <text x="224" y="136" fill="#334155" font-family="Consolas, monospace" font-size="7.5">- Patient (opt. MRN)</text>
  <text x="224" y="156" fill="#0369a1" font-family="Consolas, monospace" font-size="7.7">BFM Local Sovereignty:</text>
  <text x="224" y="170" fill="#334155" font-family="Consolas, monospace" font-size="7.5">SQLite telemetry.db +</text>
  <text x="224" y="182" fill="#334155" font-family="Consolas, monospace" font-size="7.5">FHIR R4 Bundle Export</text>

  <line x1="382" y1="125" x2="404" y2="125" stroke="#0284c7" stroke-width="2"/>
  <polygon points="404,120 412,125 404,130" fill="#0284c7"/>

  <rect x="412" y="56" width="168" height="138" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="496" y="76" text-anchor="middle" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9" font-weight="700">3. Health System EHR</text>
  <text x="422" y="96" fill="#0f172a" font-family="Consolas, monospace" font-size="7.7">U.S. Clinical Leaders:</text>
  <text x="422" y="110" fill="#334155" font-family="Consolas, monospace" font-size="7.5">- Mayo Clinic Platform</text>
  <text x="422" y="123" fill="#334155" font-family="Consolas, monospace" font-size="7.5">- Stanford Heart / Health</text>
  <text x="422" y="136" fill="#334155" font-family="Consolas, monospace" font-size="7.5">- Kaiser Permanente RPM</text>
  <text x="422" y="149" fill="#334155" font-family="Consolas, monospace" font-size="7.5">- VA Home Telehealth</text>
  <text x="422" y="168" fill="#0369a1" font-family="Consolas, monospace" font-size="7.5">Epic Flowsheets &amp; In-Basket</text>
  <text x="422" y="181" fill="#0369a1" font-family="Consolas, monospace" font-size="7.5">PGHD Trend Triage</text>

  <line x1="580" y1="125" x2="602" y2="125" stroke="#0284c7" stroke-width="2"/>
  <polygon points="602,120 610,125 602,130" fill="#0284c7"/>

  <rect x="610" y="56" width="134" height="138" rx="6" fill="#ffffff" stroke="#15803d" stroke-width="1.8"/>
  <text x="677" y="76" text-anchor="middle" fill="#15803d" font-family="Segoe UI, Arial" font-size="9" font-weight="700">4. CMS RPM CPT</text>
  <text x="620" y="98" fill="#0f172a" font-family="Consolas, monospace" font-size="7.7">99453: Setup &amp; Edu</text>
  <text x="620" y="115" fill="#0f172a" font-family="Consolas, monospace" font-size="7.7">99454: Device Supply</text>
  <text x="620" y="128" fill="#15803d" font-family="Consolas, monospace" font-size="7.3">(&gt;=16 days / 30 days)</text>
  <text x="620" y="146" fill="#0f172a" font-family="Consolas, monospace" font-size="7.7">99457: First 20 min</text>
  <text x="620" y="162" fill="#0f172a" font-family="Consolas, monospace" font-size="7.7">99458: Add'l 20 min</text>
  <text x="620" y="182" fill="#334155" font-family="Consolas, monospace" font-size="7.3">Requires FDA-cleared HW</text>
</svg>
<figcaption>Figure 3: Alignment Between U.S. Clinical Remote Patient Monitoring (Epic FHIR R4 + CMS CPT Codes) and BFM Biometric Function Monitor Architecture.</figcaption>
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
      headerTemplate: '<div style="width:100%;font-size:7.5pt;color:#64748b;padding:0 0.6in;font-family:Segoe UI,Arial,sans-serif;display:flex;justify-content:space-between;"><span>BFM Biometric Function Monitor &middot; Market, Remarketers, Silicon &amp; Clinical Trials</span><span>charlie.00.01.0028</span></div>',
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
    """Generate Gold-Standard HTML and PDF for VEEPOO_5010_MARKET_REMARKETER_AND_CLINICAL_TRIALS_REPORT."""
    md_path = DOCS_DIR / "VEEPOO_5010_MARKET_REMARKETER_AND_CLINICAL_TRIALS_REPORT.md"
    html_path = DOCS_DIR / "VEEPOO_5010_MARKET_REMARKETER_AND_CLINICAL_TRIALS_REPORT.html"
    pdf_path = DOCS_DIR / "VEEPOO_5010_MARKET_REMARKETER_AND_CLINICAL_TRIALS_REPORT.pdf"

    md_text = md_path.read_text(encoding="utf-8")
    if gold.BOX_CHARS_RE.search(md_text):
        raise ValueError(f"Unicode box-art found in {md_path}")
    if "vertexaisearch" in md_text:
        raise ValueError(f"Redirect vertexaisearch URL found in {md_path}")
    if "$$" in md_text:
        raise ValueError(f"Raw LaTeX $$ delimiter found in {md_path}")

    gold.SVG_DIAGRAMS.update(SVG_MARKET_DIAGRAMS)
    gold._render_md_to_gold_html(
        md_text,
        "Veepoo 5010 Market Discovery, Global Remarketers, Silicon Stack & Clinical Trials Report",
        "BFM-CHARLIE-MKT-5010",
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
            cwd=str(CHARLIE_DIR),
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
