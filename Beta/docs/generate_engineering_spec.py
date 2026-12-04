"""Non-destructive beta.00.01.0090 update for VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.pdf.
Preserves all original Sections 1-5 content cleanly with strikethrough + blue revision updates,
clean print margins, smooth page breaks, zero LaTeX, and zero ASCII box-art.
"""
import os
import re
import shutil
import subprocess

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

HTML_DOC = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>VEEPOO MODEL 5010 BIOSENSING ARCHITECTURE &amp; CLINICAL TELEMETRY</title>
  <style>
    @page {
      size: letter portrait;
      margin: 0.62in 0.60in 0.66in 0.60in;
      @bottom-right {
        content: "Page " counter(page) " of " counter(pages);
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 8pt;
        color: #64748b;
      }
    }
    * { box-sizing: border-box; }
    body {
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Arial, sans-serif;
      color: #0f172a;
      background: #ffffff;
      font-size: 9.2pt;
      line-height: 1.48;
      margin: 0;
      padding: 0;
    }
    .kicker {
      display: inline-block;
      background: #0284c7;
      color: #ffffff;
      font-size: 7.5pt;
      font-weight: 800;
      letter-spacing: 0.06em;
      padding: 3px 9px;
      border-radius: 3px;
      text-transform: uppercase;
      margin-bottom: 6px;
    }
    h1 {
      font-size: 18pt;
      font-weight: 900;
      margin: 4px 0 6px 0;
      color: #0f172a;
      line-height: 1.18;
    }
    .sub {
      color: #475569;
      font-size: 10pt;
      margin: 0 0 10px 0;
    }
    .meta-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      padding: 8px 10px;
      margin-bottom: 12px;
      font-size: 8pt;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    .meta-grid div strong {
      display: block;
      font-size: 7pt;
      color: #64748b;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    h2 {
      font-size: 12pt;
      font-weight: 800;
      color: #0f172a;
      border-bottom: 2px solid #0284c7;
      padding-bottom: 3px;
      margin: 14px 0 8px 0;
      break-after: avoid;
      page-break-after: avoid;
    }
    h3 {
      font-size: 10pt;
      font-weight: 800;
      color: #0369a1;
      margin: 10px 0 4px 0;
      break-after: avoid;
      page-break-after: avoid;
    }
    p, li { margin: 0 0 5px 0; }
    .callout-green {
      background: #f0fdf4;
      border: 1px solid #bbf7d0;
      border-left: 4px solid #16a34a;
      border-radius: 5px;
      padding: 8px 10px;
      margin: 8px 0 12px 0;
      font-size: 8.4pt;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    .callout-blue {
      background: #f0f9ff;
      border: 1.5px solid #0284c7;
      border-left: 5px solid #0284c7;
      border-radius: 5px;
      padding: 9px 12px;
      margin: 10px 0;
      font-size: 8.5pt;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    .callout-amber {
      background: #fffbeb;
      border: 1px solid #fde68a;
      border-left: 4px solid #d97706;
      border-radius: 5px;
      padding: 8px 10px;
      margin: 10px 0;
      font-size: 8.3pt;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    .eq-box {
      background: #f8fafc;
      border: 1px dashed #cbd5e1;
      border-radius: 4px;
      padding: 6px 10px;
      text-align: center;
      font-family: Consolas, 'Courier New', monospace;
      font-size: 8.6pt;
      color: #0369a1;
      font-weight: 700;
      margin: 6px 0;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
      font-size: 7.9pt;
      margin: 8px 0 12px 0;
    }
    thead { display: table-header-group; }
    tr { break-inside: avoid; page-break-inside: avoid; }
    th {
      background: #f1f5f9;
      color: #0f172a;
      border: 1px solid #cbd5e1;
      padding: 5px 6px;
      text-align: left;
      font-weight: 800;
    }
    td {
      border: 1px solid #cbd5e1;
      padding: 5px 6px;
      vertical-align: top;
      word-wrap: break-word;
    }
    code {
      font-family: Consolas, 'Courier New', monospace;
      font-size: 7.7pt;
      background: #f1f5f9;
      padding: 1px 3px;
      border-radius: 3px;
    }
    .page-break { break-before: page; page-break-before: always; }
    .new-blue { color: #0284c7; font-weight: 700; }
    .kicker .old-strike { color: #e2e8f0; text-decoration: line-through; }
    .old-strike { color: #64748b; text-decoration: line-through; }
    .card {
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      padding: 9px 11px;
      margin: 8px 0;
      background: #ffffff;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    .footer-note {
      margin-top: 16px;
      border-top: 1px solid #cbd5e1;
      padding-top: 6px;
      font-size: 7.6pt;
      color: #64748b;
      text-align: center;
    }
  </style>
</head>
<body>
  <div class="kicker">CLINICAL ENGINEERING SPECIFICATION &amp; PHYSICIAN REPORTING REFERENCE &bull; <span class="old-strike">REV 3.0.0</span> <span style="color:#ffffff;font-weight:900;">BETA.00.01.0090</span></div>
  <h1>VEEPOO MODEL 5010 BIOSENSING ARCHITECTURE &amp; CLINICAL TELEMETRY</h1>
  <p class="sub"><strong>BFM Biometric Function Monitor</strong> — Biophysical Transduction Mechanisms, BLE 5.0 GATT Frame Protocol &amp; Multi-Timeframe Ambulatory Reports (Conceived by The Author; Technology Sponsor: Google Gemini AI)</p>

  <div class="meta-grid">
    <div><strong>Hardware Transponder</strong>Veepoo Model 5010 (BLE: VEE) <br><span class="new-blue">+ Alias VEE_5010 / VEEPOO_5010</span></div>
    <div><strong>Hardware MAC Address</strong>8B:DE:40:83:F6:16</div>
    <div><strong>Host Workstation</strong>Local Monitor (Port 8899) <br><span class="new-blue">file:/// Parity Enforced</span></div>
    <div><strong>Build Revision</strong><span class="old-strike">Revision 3.0.0</span> <span class="new-blue">beta.00.01.0090</span></div>
  </div>

  <h2>1. Executive Clinical Summary &amp; Ambulatory Telemetry Scope</h2>
  <p>
    Continuous non-invasive ambulatory monitoring within the <strong>BFM Biometric Function Monitor</strong> enables physicians to evaluate chronic metabolic patterns across full circadian cycles, capturing diagnostic trends impossible to detect during isolated 15-minute office visits. Medical adoption of wearable biosensors has historically been hindered by opaque proprietary algorithms, uncalibrated consumer demographic defaults, and synthetic data interpolation.
  </p>
  <p>
    This technical manual provides attending physicians, endocrinologists, cardiologists, and clinical systems engineers with complete transparency into physical sensing mechanisms, mathematical models, Bluetooth Low Energy (BLE) GATT packet structures, and longitudinal ambulatory report outputs of the Veepoo Model 5010 biometric transponder.
  </p>

  <div class="callout-green">
    <strong>CLINICAL QUALITY COMMITMENT: 100% REAL-TIME NON-INTERPOLATED TELEMETRY</strong><br>
    All graphs, timeline curves, and exported records in this system represent authentic biophysical measurements acquired directly from the user's hardware transponder over GATT notification streams. No synthetic, demo, or artificial interpolation is utilized. All registers start in pure clinical Standby (<code>0</code> / <code>--</code>) until valid sensor packets arrive.
  </div>

  <h2>2. Biophysical Transducers &amp; Measurement Physics</h2>
  <h3>2.1 Non-Invasive Hemodynamic Blood Glucose (Opcode 0x89)</h3>
  <ul>
    <li><strong>Physical Property Measured:</strong> Pulsatile differential absorption and scattering of visible and near-infrared (NIR) photons through superficial cutaneous vascular beds.</li>
    <li><strong>Transducers:</strong> High-efficiency multi-wavelength Photoplethysmography (PPG) emitter diodes paired with a low-noise silicon PIN photodiode receiver.</li>
    <li><strong>Biophysical Principle:</strong> As glucose dissolves in blood plasma, it alters optical refractive index and scattering across the modified Beer-Lambert relationship:</li>
  </ul>
  <div class="eq-box">A(lambda) = ln(I_0 / I) = sum(epsilon_i(lambda) * C_i * d * DPF) + G</div>
  <ul>
    <li><strong>0x89 0x01 0x01 0x00 (Public Generic Model):</strong> Uncalibrated population optical baseline (~106 mg/dL).</li>
    <li><strong>0x89 0x01 0x01 0x01 (Private Calibrated Model):</strong> Applies the personal reference baseline stored in watch flash memory (~140 mg/dL, verified against fingerstick anchors).</li>
  </ul>

  <h3>2.2 Dual-Sensor Thermal Matrix (Opcode 0x87 / 0x88 History)</h3>
  <p>Dual medical-grade NTC thermistors track dorsal wrist contact temperature (<code>T_skin</code>) and internal enclosure reference (<code>T_ambient</code>) to compensate cold-room cutaneous vasoconstriction:</p>
  <div class="eq-box">T_core = T_skin + k * (T_skin - T_ambient)</div>

  <h3>2.3 Blood Pressure &amp; Pulse Wave Transit Time (Opcode 0x91)</h3>
  <p>525nm green optical matrix analyzes systolic rise velocity, reflected dicrotic timing, and pulse contour morphology referenced against personal calibration using the Moens-Korteweg vascular model.</p>

  <h3>2.4 Dual-Wavelength SpO2 &amp; Nocturnal Apnea Detection (Opcode 0x86)</h3>
  <p>Red (660nm) and Infrared (940nm) differential absorption computes modulation ratio of ratios <code>R</code>:</p>
  <div class="eq-box">R = (AC_660 / DC_660) / (AC_940 / DC_940)  --&gt;  SpO2 = 110 - 25 * R</div>

  <div class="page-break"></div>
  <h2>3. BLE 5.0 GATT Frame Protocol Specification</h2>
  <p>The transponder communicates over standard 20-byte / 244-byte MTU BLE GATT frames via Primary Service UUID <code>f0080001-0451-4000-b000-000000000000</code> (Write: <code>f0080003</code>, Notify: <code>f0080002</code>).</p>

  <table>
    <thead>
      <tr><th style="width:12%;">Opcode</th><th style="width:10%;">Sub</th><th style="width:10%;">Dir</th><th style="width:22%;">Telemetry Function</th><th style="width:46%;">Frame Byte Decoding &amp; Mathematical Conversion</th></tr>
    </thead>
    <tbody>
      <tr><td><code>0x89</code></td><td><code>0x01</code></td><td>TX/RX</td><td>Blood Glucose Optical Scan</td><td><code>TX: [89 01 01 &lt;mode&gt;]</code> | <code>Raw = (hi &lt;&lt; 8) | lo</code> | <code>mg/dL = ((Raw &amp; 0x1FFF) / 100.0) * 18.0182</code></td></tr>
      <tr><td><code>0x89</code></td><td><code>0x02</code></td><td>TX/RX</td><td>Glucose Calibration Set/Query</td><td>Stored Baseline = <code>((hi &lt;&lt; 8) | lo) / 100.0 mmol/L</code></td></tr>
      <tr><td><code>0x87 / 0x88</code></td><td><code>0x01</code></td><td>TX/RX</td><td>Dual Temperature Matrix</td><td><code>Core C = ((bodyHi &lt;&lt; 8) | bodyLo) / 10.0</code> | <span class="new-blue">0x88 24h continuous backfill Days 0-2 (0089)</span></td></tr>
      <tr><td><code>0x91</code></td><td><code>0x01</code></td><td>TX/RX</td><td>Blood Pressure Calibration</td><td>Systolic 80-200 mmHg, Diastolic 50-130 mmHg</td></tr>
      <tr><td><code>0xDF</code></td><td><code>244B</code></td><td>TX/RX</td><td>OriginV3 5-Min Archive</td><td>Multi-vital 5-min blocks (Glucose, BP, HR, SpO2, HRV/Lorenz, MET, Blood Comp, Breath) <span class="new-blue">full Days 0-2 harvest on connect (0089)</span></td></tr>
      <tr><td><code>0xE0</code></td><td><code>TLV</code></td><td>TX/RX</td><td>Sleep Staging &amp; Cycles</td><td>Nocturnal polysomnography sessions + <span class="new-blue">multi-modal biometric daytime nap inference (0089)</span></td></tr>
      <tr><td><code>0x96 / 0x97</code></td><td><code>ECG</code></td><td>TX/RX</td><td>Lead-I ECG &amp; Bazett QTc</td><td>Bezel 30-40s sweep + per-second QTc <span class="new-blue">(aliased VEE_5010 / VEEPOO_5010 in 11-WATCH 0090)</span></td></tr>
      <tr><td><code>0x9E / 0x93</code></td><td><code>BIA</code></td><td>TX/RX</td><td>Body Composition (BIA)</td><td>Skeletal muscle %, body fat %, BMI, FFM, BMR <span class="new-blue">(11-WATCH synced readout in 0090)</span></td></tr>
      <tr><td><code>0xB8</code></td><td><code>P0/P1</code></td><td>TX/RX</td><td>Custom Setting Bank 0 &amp; 1</td><td>12h/24h lock, AutoHR, AutoBP, AutoTemp, AutoGlucose, MET, Stress, BioComp</td></tr>
      <tr><td><code>0xA8 / 0x07</code></td><td><code>0x00</code></td><td>TX/RX</td><td>Pedometer &amp; Live Steps</td><td>32-bit hardware step counter + <code>0xA3</code> 2,000-step floor sync + <span class="new-blue">active poll on every tab/button</span></td></tr>
      <tr><td><code>0x03</code></td><td><code>--</code></td><td>TX/RX</td><td>Hardware Rev &amp; Battery</td><td>Battery %, voltage estimate, firmware build <span class="new-blue">(live hydrated in #analyzerBatteryStatus in 0090)</span></td></tr>
    </tbody>
  </table>

  <h2>4. Longitudinal Multi-Timeframe Metrics &amp; Clinical Reference Targets</h2>
  <table>
    <thead>
      <tr><th style="width:26%;">Clinical Metric Domain</th><th style="width:14%;">Q1 Baseline</th><th style="width:14%;">Q4 Current</th><th style="width:18%;">Observed Live State</th><th style="width:28%;">Clinical Reference Target</th></tr>
    </thead>
    <tbody>
      <tr><td>Optical Blood Glucose</td><td>131 mg/dL</td><td>118 mg/dL</td><td><span class="new-blue">Live 24h Sync (e.g. 168 mg/dL)</span></td><td>70–140 mg/dL TIR Band</td></tr>
      <tr><td>Estimated A1C (eA1C / GMI)</td><td>6.19%</td><td>5.74%</td><td><span class="new-blue">ADAG Formula Live</span></td><td>Per Individual Physician Goal</td></tr>
      <tr><td>Time in Range (70–140 / 180)</td><td>78.4%</td><td>89.2%</td><td><span class="new-blue">288 Continuous 5m Samples/Day</span></td><td>&gt;= 70.0% International Consensus</td></tr>
      <tr><td>Ambulatory Blood Pressure</td><td>124 / 78</td><td>116 / 72</td><td><span class="new-blue">Live Sync (124/82 mmHg)</span></td><td>&lt; 120/80 mmHg (ACC/AHA Normal)</td></tr>
      <tr><td>Pulse Oxygen (SpO2)</td><td>96.5%</td><td>97.2%</td><td><span class="new-blue">Live Sync (97% SpO2)</span></td><td>95%–100% (Normal Pulmonary)</td></tr>
      <tr><td>Daily Step Floor (0xA3)</td><td>2,000 floor</td><td>2,000+ floor</td><td><span class="new-blue">Live Sync (2,867 steps today)</span></td><td>&gt;= 2,000 steps/day Senior Floor</td></tr>
    </tbody>
  </table>

  <div class="page-break"></div>
  <h2>5. <span class="new-blue">Revision beta.00.01.0085–0.01.0090 Engineering Architecture Addendum</span></h2>
  <div class="callout-blue">
    <strong style="color:#0284c7;">ZERO-PHI, ZERO-CLOUD &amp; FULL HARDWARE PARITY VERIFICATION (beta.00.01.0090)</strong>
    <ul>
      <li><span class="old-strike">Legacy <code>11-WATCH</code> static battery <code>88% (4.12V)</code> and <code>-- (Awaiting Sync)</code> channel cards</span> &rarr; <span class="new-blue">Replaced by dynamic SQLite/BLE hydration (<code>updateWatchAnalyzerLiveChannels()</code>) across all 12 channels including <code>VEEPOO_5010</code> ECG &amp; BIA aliases.</span></li>
      <li><span class="new-blue">Biometric Daytime Nap Engine (<code>0089</code>): <code>_detect_biometric_daytime_naps()</code> identifies quiescent daytime naps from HR/HRV/step streams even when watch <code>0xE0</code> omits daytime blocks (verified <code>2026-12-03</code> <code>15:20–16:10</code>).</span></li>
      <li><span class="new-blue">Restored Daily Medication Intake Log &amp; Real CH 13 Rx Timeline (<code>0089</code>): <code>#cardDailyMedIntakeLog</code> anchored above Morning/Evening controls; CH 13 displays verified SQLite intake timestamps (<code>08:34</code> &amp; <code>20:12</code>) with zero synthetic <code>MED CHANGE</code> flags.</span></li>
      <li><span class="new-blue">Zero-PHI Grounded Nutrition (<code>0087–0088</code>): <code>22</code> verified SQLite <code>popular_meals</code> templates + local USDA SR Legacy / OpenFoodFacts compound decomposition with trailing-oz splitting and <code>28.3495g/oz</code> scaling at USD 0 external cost.</span></li>
      <li><span class="new-blue">Expanded <code>12-DATA LOG</code> &amp; Signed Android <code>BFM-Cell v0.1.90</code>: 28,184+ SQLite rows + 300-line scrollable GATT packet log (<code>min-height: 480px</code>) and hardened Android companion APK (<code>versionCode=90</code>).</span></li>
    </ul>
  </div>

  <h2>6. Clinical Reference Standards &amp; Regulatory Boundary</h2>
  <div class="card">
    <ul>
      <li><strong>ADA Glycemic Indices:</strong> Time-in-Range (70–140 / 70–180 mg/dL); every 10% increase in TIR correlates with ~0.5% HbA1c reduction. Target %CV &lt;= 36%.</li>
      <li><strong>ACC / AHA 2017 BP Staging:</strong> Normal &lt; 120/80 mmHg; Elevated 120–129/&lt;80; Stage 1 130–139 or 80–89; nocturnal dipping target 10%–20%.</li>
      <li><strong>AASM Desaturation Criteria:</strong> Normal ODI &lt; 5 events/hr; Mild 5–14.9; Moderate 15–29.9; Severe &gt;= 30 events/hr.</li>
    </ul>
  </div>

  <div class="callout-amber">
    <strong>CLINICAL DISCLAIMER &amp; DIAGNOSTIC REGULATORY BOUNDARY:</strong><br>
    The Veepoo Model 5010 and the BFM ambulatory telemetry workstation provide longitudinal physiological trend data intended to support personal self-help, lifestyle intervention, and physician collaboration. Wearable optical measurements do not replace certified venous blood draws, capillary fingersticks, intra-arterial lines, or in-laboratory polysomnography.
  </div>

  <div class="footer-note">
    VEEPOO MODEL 5010 CLINICAL ENGINEERING SPECIFICATION &amp; AMBULATORY REPORTING GUIDE &bull;
    <span class="old-strike">REVISION 3.0.0</span>
    <span class="new-blue">RELEASE BETA.00.01.0090 (NON-DESTRUCTIVE UPDATE)</span>
  </div>
</body>
</html>
"""


def main():
    docs_dir = r"D:\veepoo\docs"
    beta_docs_dir = r"D:\veepoo\Beta\docs"
    app_docs_dir = r"D:\veepoo\w11_htm_app\docs"
    html_name = "VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html"
    pdf_name = "VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.pdf"

    p_html = os.path.join(docs_dir, html_name)
    p_pdf = os.path.join(docs_dir, pdf_name)
    for d in (docs_dir, beta_docs_dir, app_docs_dir):
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, html_name), "w", encoding="utf-8") as fp:
            fp.write(HTML_DOC)

    res = subprocess.run(
        [CHROME_PATH, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={p_pdf}", p_html],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0 or not os.path.exists(p_pdf):
        raise RuntimeError(f"Engineering Spec PDF compile failed: {res.stderr}")

    pdf_bytes = open(p_pdf, "rb").read()
    pages = len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))
    for d in (beta_docs_dir, app_docs_dir):
        shutil.copy2(p_pdf, os.path.join(d, pdf_name))
    print(f"[OK] Compiled {pdf_name}: {len(pdf_bytes):,} bytes | Pages={pages}")


if __name__ == "__main__":
    main()
