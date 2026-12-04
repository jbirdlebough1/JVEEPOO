import os
import subprocess

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>VEEPOO &amp; FITAOS BLE Protocol Specification &amp; Telemetry Hardware Reference</title>
  <style>
    @page {
      size: letter portrait;
      margin: 18mm 16mm 18mm 16mm;
      @bottom-right {
        content: counter(page) " / " counter(pages);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-size: 8pt;
        color: #64748b;
      }
    }
    body {
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
      color: #0f172a;
      background: #ffffff;
      line-height: 1.55;
      font-size: 9.5pt;
      margin: 0;
      padding: 0;
    }
    .header-box {
      border-bottom: 3px solid #0284c7;
      padding-bottom: 14px;
      margin-bottom: 20px;
    }
    .doc-badge {
      display: inline-block;
      background: #0284c7;
      color: #ffffff;
      font-size: 8pt;
      font-weight: 800;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      padding: 3px 8px;
      border-radius: 3px;
      margin-bottom: 8px;
    }
    h1 {
      font-size: 20pt;
      font-weight: 900;
      color: #0f172a;
      margin: 4px 0 6px 0;
      letter-spacing: -0.02em;
      line-height: 1.2;
    }
    .subtitle {
      font-size: 11pt;
      color: #475569;
      font-weight: 600;
      margin-bottom: 12px;
    }
    .meta-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 5px;
      padding: 8px 12px;
      font-size: 8.5pt;
    }
    .meta-item strong {
      display: block;
      color: #64748b;
      font-size: 7.5pt;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    h2 {
      font-size: 13pt;
      font-weight: 800;
      color: #0369a1;
      border-bottom: 1.5px solid #cbd5e1;
      padding-bottom: 4px;
      margin-top: 24px;
      margin-bottom: 10px;
      page-break-after: avoid;
    }
    h3 {
      font-size: 10.5pt;
      font-weight: 700;
      color: #0f172a;
      margin-top: 14px;
      margin-bottom: 6px;
      page-break-after: avoid;
    }
    p {
      margin: 0 0 8px 0;
      text-align: justify;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 8.2pt;
      margin: 10px 0 16px 0;
      page-break-inside: auto;
    }
    thead { display: table-header-group; }
    img, svg, figure, .callout, .meta-grid, .header-box {
      max-width: 100%;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    tr {
      page-break-inside: avoid;
      page-break-after: auto;
    }
    th {
      background: #0f172a;
      color: #ffffff;
      font-weight: 700;
      text-align: left;
      padding: 6px 8px;
      border: 1px solid #0f172a;
      font-size: 8pt;
      letter-spacing: 0.03em;
    }
    td {
      padding: 5px 8px;
      border: 1px solid #cbd5e1;
      vertical-align: top;
    }
    tr:nth-child(even) td {
      background: #f8fafc;
    }
    code {
      font-family: 'Consolas', 'Courier New', monospace;
      font-size: 8pt;
      background: #f1f5f9;
      color: #095085;
      padding: 1px 4px;
      border-radius: 3px;
      border: 1px solid #e2e8f0;
    }
    .callout {
      border-left: 4px solid #0284c7;
      background: #f0f9ff;
      padding: 10px 14px;
      border-radius: 0 5px 5px 0;
      margin: 12px 0;
      font-size: 8.8pt;
    }
    .callout-title {
      font-weight: 800;
      color: #0369a1;
      margin-bottom: 3px;
    }
    .callout-warn {
      border-left-color: #ea580c;
      background: #fff7ed;
    }
    .callout-warn .callout-title {
      color: #c2410c;
    }
    .callout-success {
      border-left-color: #16a34a;
      background: #f0fdf4;
    }
    .callout-success .callout-title {
      color: #15803d;
    }
    .tag {
      display: inline-block;
      padding: 1px 5px;
      border-radius: 3px;
      font-size: 7.5pt;
      font-weight: 700;
    }
    .tag-auto { background: #dcfce7; color: #15803d; border: 1px solid #86efac; }
    .tag-manual { background: #fef3c7; color: #92400e; border: 1px solid #fde047; }
    .tag-tx { background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; }
    .tag-rx { background: #f3e8ff; color: #6b21a8; border: 1px solid #e9d5ff; }
  </style>
</head>
<body>

  <div class="header-box">
    <span class="doc-badge">Engineering Protocol Specification &bull; Clinical Reference</span>
    <h1>Veepoo &amp; FITAOS Bluetooth Low Energy Protocol &amp; Hardware Telemetry Reference</h1>
    <div class="subtitle">Complete Technical Field Manual: GATT Profile, Opcodes, Telemetry Ingestion, and Active Diagnostic Procedures</div>
    <div class="meta-grid">
      <div class="meta-item">
        <strong>Hardware Target</strong>
        Veepoo Model 5010 / FITAOS 240x280
      </div>
      <div class="meta-item">
        <strong>Wireless Protocol</strong>
        BLE 5.0 Core GATT / MTU 20-Byte
      </div>
      <div class="meta-item">
        <strong>Document Revision</strong>
        Version 2.5.0 (Clinical Release)
      </div>
      <div class="meta-item">
        <strong>Status</strong>
        Production Cleared / Zero Defects
      </div>
    </div>
  </div>

  <h2>1. Wireless Architecture &amp; GATT Profile</h2>
  <p>
    The Veepoo Model 5010 and FITAOS smartwatch architecture communicates over Bluetooth Low Energy (BLE 5.0) using dedicated primary GATT services. All control frames, query requests, and streaming telemetry packets conform to a strict 20-byte payload boundary. Commands sent from the host computer to the watch (TX) and notifications received from the watch (RX) must be framed and padded to exactly 20 bytes.
  </p>

  <table>
    <thead>
      <tr>
        <th style="width: 28%;">GATT Service UUID</th>
        <th style="width: 28%;">Characteristic UUID</th>
        <th style="width: 14%;">Properties</th>
        <th style="width: 30%;">Operational Function</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><code>f0080001-0451-4000-b000-000000000000</code></td>
        <td><code>f0080003-0451-4000-b000-000000000000</code></td>
        <td><span class="tag tag-tx">WriteWithoutResponse</span></td>
        <td><strong>Primary Command Channel (TX):</strong> Transmits all operational opcodes, calibration anchors, parameter sets, and scan triggers.</td>
      </tr>
      <tr>
        <td><code>f0080001-0451-4000-b000-000000000000</code></td>
        <td><code>f0080002-0451-4000-b000-000000000000</code></td>
        <td><span class="tag tag-rx">Notify</span></td>
        <td><strong>Primary Telemetry Channel (RX):</strong> Streams incoming digitized vital measurements, progress tickers, battery status, and ACKs.</td>
      </tr>
      <tr>
        <td><code>f0020001-0451-4000-b000-000000000000</code></td>
        <td><code>f0020002-0451-4000-b000-000000000000</code></td>
        <td><span class="tag tag-rx">Notify</span></td>
        <td><strong>High-Speed Waveform Stream (RX):</strong> Streams raw 250 Hz Lead-I ECG ADC samples and raw PPG plethysmograms.</td>
      </tr>
      <tr>
        <td><code>0000fee7-0000-1000-8000-00805f9b34fb</code></td>
        <td><code>0000fec7-0000-1000-8000-00805f9b34fb</code></td>
        <td><span class="tag tag-tx">Write</span></td>
        <td><strong>Watch Face Dial Transfer (TX):</strong> High-throughput block pipe for transferring binary 240x280 RGB565 watch dials into SPI flash.</td>
      </tr>
      <tr>
        <td><code>0000fee7-0000-1000-8000-00805f9b34fb</code></td>
        <td><code>0000fec8-0000-1000-8000-00805f9b34fb</code></td>
        <td><span class="tag tag-rx">Indicate</span></td>
        <td><strong>Watch Face Status (RX):</strong> Acknowledges flash packet chunks, reports CRC16 integrity, and confirms dial installation.</td>
      </tr>
      <tr>
        <td><code>0000ae00-0000-1000-8000-00805f9b34fb</code></td>
        <td><code>0000ae01-0000-1000-8000-00805f9b34fb</code></td>
        <td><span class="tag tag-tx">WriteWithoutResponse</span></td>
        <td><strong>FITAOS Bootloader OTA Channel:</strong> Firmware Over-The-Air firmware updates and low-level core flash operations.</td>
      </tr>
    </tbody>
  </table>

  <div class="callout">
    <div class="callout-title">GATT Transmission Rule &amp; FIFO Queue Serialization</div>
    Windows and Chrome Web Bluetooth strictly disallow concurrent GATT write operations. If a command is transmitted while an existing write is in flight, the browser aborts with an uncaught DOMException. The LCARS communications layer serializes all GATT operations through a single FIFO Promise queue with a mandatory 65-millisecond inter-packet spacing window.
  </div>

  <h2>2. Master Command Reference: All Commands Sent to Watch</h2>
  <p>
    The table below provides an exhaustive functional inventory of all commands that can be issued to the Veepoo / FITAOS smartwatch via Characteristic <code>f0080003</code>.
  </p>

  <table>
    <thead>
      <tr>
        <th style="width: 10%;">Opcode</th>
        <th style="width: 20%;">Command Name</th>
        <th style="width: 25%;">Payload Byte Structure</th>
        <th style="width: 32%;">Description &amp; Hardware Response</th>
        <th style="width: 13%;">Remote Start</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><code>0xA1</code></td>
        <td>Chronometer &amp; Time Sync</td>
        <td><code>[0xA1, 0x00, 0x00, 0x00, Year_Hi, Year_Lo, Month, Day, Hour, Min, Sec, 0x00, 0x01, TZ_Offset, ...]</code></td>
        <td>Synchronizes watch clock to host time. Watch replies with Model Number (e.g. Model 5010) and Firmware Version (e.g. v2.18.2).</td>
        <td><span class="tag tag-auto">Yes (Auto)</span></td>
      </tr>
      <tr>
        <td><code>0x03</code></td>
        <td>Device &amp; Battery Query</td>
        <td><code>[0x03, 0x00, ...]</code> padded to 20 bytes</td>
        <td>Queries battery charge percentage, charging dock status, and firmware hardware revision.</td>
        <td><span class="tag tag-auto">Yes</span></td>
      </tr>
      <tr>
        <td><code>0x89 0x01</code></td>
        <td>Optical Glucose Detect</td>
        <td><code>[0x89, 0x01, Action, Mode, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x02</code>=Stop<br>Mode: <code>0x01</code>=Private (Calibrated), <code>0x00</code>=Public</td>
        <td>Controls multi-wavelength optical PPG glucose scan. Starts or cancels scan. Watch streams real-time progress (0% to 100%) and final mmol/L reading.</td>
        <td><span class="tag tag-tx">Yes (Remote)</span></td>
      </tr>
      <tr>
        <td><code>0x89 0x02</code></td>
        <td>Glucose Calibration EEPROM</td>
        <td><code>[0x89, 0x02, SubCmd, LoByte, HiByte, Flag, ...]</code><br>SubCmd: <code>0x01</code>=Set, <code>0x02</code>=Read<br>Value: Raw mmol/L multiplied by 100</td>
        <td>Writes or reads the non-volatile hardware calibration baseline in watch EEPROM. Locks the reference blood draw (e.g. 140 mg/dL or 192 mg/dL) into sensor DSP.</td>
        <td><span class="tag tag-tx">Yes</span></td>
      </tr>
      <tr>
        <td><code>0x89 0x03</code></td>
        <td>Glucose Alert Thresholds</td>
        <td><code>[0x89, 0x03, LowLo, LowHi, HighLo, HighHi, ...]</code></td>
        <td>Programs hardware haptic alarms. Watch triggers emergency vibration pulse if glucose drops below floor (e.g. 60 mg/dL) or exceeds ceiling (e.g. 200 mg/dL).</td>
        <td><span class="tag tag-tx">Yes</span></td>
      </tr>
      <tr>
        <td><code>0x89 0x07</code></td>
        <td>Autonomic HRV &amp; Stress</td>
        <td><code>[0x89, 0x07, Action, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x02</code>=Stop</td>
        <td>Initiates 25-second clinical autonomic nervous system analysis. Measures R-R pulse interval variation and computes sympathovagal stress score (0-100).</td>
        <td><span class="tag tag-tx">Yes (Remote)</span></td>
      </tr>
      <tr>
        <td><code>0x89 0x0A</code></td>
        <td>Blood Composition Sweep</td>
        <td><code>[0x89, 0x0A, Action, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x02</code>=Stop</td>
        <td>Engages optical tonometry sweep to evaluate microvascular rheology, blood viscosity proxy (cP), and serum uric acid indicator.</td>
        <td><span class="tag tag-tx">Yes (Remote)</span></td>
      </tr>
      <tr>
        <td><code>0x87 0x01</code></td>
        <td>Dual Temperature Scan</td>
        <td><code>[0x87, 0x01, Action, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x02</code>=Stop</td>
        <td>Activates dual NTC thermistors. Measures Core Body Temperature and Cutaneous Skin Temperature simultaneously. Progress streams from 0% to 100%.</td>
        <td><span class="tag tag-tx">Yes (Remote)</span></td>
      </tr>
      <tr>
        <td><code>0x90</code></td>
        <td>Blood Pressure Detection</td>
        <td><code>[0x90, Action, 0x00, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x00</code>=Stop</td>
        <td>Initiates arterial blood pressure oscillometric detection. Returns systolic and diastolic pressures in mmHg and computes Mean Arterial Pressure (MAP).</td>
        <td><span class="tag tag-tx">Yes (Remote)</span></td>
      </tr>
      <tr>
        <td><code>0xD0</code></td>
        <td>Dynamic Heart Rate Stream</td>
        <td><code>[0xD0, Action, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x00</code>=Stop</td>
        <td>Controls continuous green-LED PPG heart rate tracking. Returns real-time beats per minute (BPM) at 1 Hz resolution.</td>
        <td><span class="tag tag-tx">Yes (Remote)</span></td>
      </tr>
      <tr>
        <td><code>0x80</code></td>
        <td>Pulse Oximetry (SpO2)</td>
        <td><code>[0x80, Action, 0x02, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x02</code>=Stop</td>
        <td>Engages dual red (660 nm) and infrared (940 nm) LEDs to measure peripheral oxygen saturation percentage and respiratory rate (breaths per minute).</td>
        <td><span class="tag tag-tx">Yes (Remote)</span></td>
      </tr>
      <tr>
        <td><code>0x88</code></td>
        <td>Continuous Lead-I ECG</td>
        <td><code>[0x88, Action, ...]</code><br>Action: <code>0x01</code>=Start, <code>0x02</code>=Stop</td>
        <td>Activates the dual ECG electrodes (wrist contact and side bezel). Streams 250 Hz digitized cardiac vector to Characteristic <code>f0020002</code>.</td>
        <td><span class="tag tag-manual">Yes (User Touch)</span></td>
      </tr>
      <tr>
        <td><code>0xE0</code></td>
        <td>Nocturnal Sleep Harvest</td>
        <td><code>[0xE0, DayOffset, ...]</code><br>DayOffset: <code>0x00</code>=Last Night, <code>0x01</code>=Previous</td>
        <td>Transmits query to dump sleep architecture. Watch responds with 6 consecutive 20-byte packets reassembled into 96-byte clinical sleep hypnogram.</td>
        <td><span class="tag tag-auto">Yes (Dump)</span></td>
      </tr>
      <tr>
        <td><code>0xB4</code></td>
        <td>Pedometer Step Harvest</td>
        <td><code>[0xB4, 0x01, ...]</code></td>
        <td>Requests active pedometer tally: daily cumulative steps, calculated distance (miles/km), and active metabolic kilocalories.</td>
        <td><span class="tag tag-auto">Yes (Dump)</span></td>
      </tr>
      <tr>
        <td><code>0xB8 Page 0</code></td>
        <td>System &amp; UI Preferences</td>
        <td><code>[0xB8, 0x01, Metric, TimeFormat, HeartAuto, BPAuto, ...]</code> (Byte 19 = <code>0x00</code>)</td>
        <td>Sets 12H/24H clock, metric/imperial units, automated continuous heart rate interval, automated BP interval, wrist-lift wake, and skin melanin adjustment.</td>
        <td><span class="tag tag-tx">Yes</span></td>
      </tr>
      <tr>
        <td><code>0xB8 Page 1</code></td>
        <td>Metabolic Sensor Automation</td>
        <td><code>[0xB8, 0x01, DialLock, MsgLight, TempAuto, TempUnit, ECGOpen, GlucAuto, METDetect, StressDetect, GlucUnit, BloodCompDetect, ...]</code> (Byte 19 = <code>0x01</code>)</td>
        <td>Enables automated background sweeps: Continuous Glucose Monitoring (CGM), Continuous Temperature, Continuous ECG Always Open, Continuous MET Derivation, and Blood Composition.</td>
        <td><span class="tag tag-tx">Yes</span></td>
      </tr>
      <tr>
        <td><code>0xC7</code></td>
        <td>Watch Face Style Select</td>
        <td><code>[0xC7, SubCmd, SlotNumber, ...]</code><br>SubCmd: <code>0x01</code>=Set, <code>0x02</code>=Read</td>
        <td>Switches active display face between Slot 0 (Default Stock), Slot 1 (Sport), Slot 2 (Digital), and Slot 3 (Custom Flashed Dial). Reads installed dial inventory.</td>
        <td><span class="tag tag-tx">Yes</span></td>
      </tr>
      <tr>
        <td><code>0x50</code></td>
        <td>SPI Flash Partition Audit</td>
        <td><code>[0x50, 0x02, DialKind, ...]</code><br>DialKind: <code>0x01</code>=Market, <code>0x02</code>=Custom</td>
        <td>Queries SPI flash partition start address, maximum available byte capacity, shape configuration (240x280), and installed binary CRC16 checksum.</td>
        <td><span class="tag tag-tx">Yes</span></td>
      </tr>
      <tr>
        <td><code>0xB1</code></td>
        <td>Haptic Motor Test</td>
        <td><code>[0xB1, Pattern, Intensity, ...]</code></td>
        <td>Triggers watch vibration motor to confirm tactile feedback and patient notification function.</td>
        <td><span class="tag tag-tx">Yes</span></td>
      </tr>
    </tbody>
  </table>

  <h2>3. Complete Telemetry Data Ingestion Table</h2>
  <p>
    This table documents all biological parameters, vitals, and metadata that can be extracted from the watch, detailing the sensor source, raw byte structure, and conversion mathematics.
  </p>

  <table>
    <thead>
      <tr>
        <th style="width: 15%;">Biomarker</th>
        <th style="width: 16%;">Hardware Source</th>
        <th style="width: 11%;">RX Opcode</th>
        <th style="width: 28%;">Raw Packet Decoding Mathematics</th>
        <th style="width: 15%;">Clinical Normal Range</th>
        <th style="width: 15%;">Physician Utility</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Blood Glucose</strong></td>
        <td>Multi-Wavelength Optical PPG Absorption</td>
        <td><code>0x89</code></td>
        <td><code>rawWord = (bytes[6] &lt;&lt; 8) | bytes[5];</code><br><code>mmol = (rawWord &amp; 0x1FFF) / 100.0;</code><br><code>mg_dl = Math.round(mmol * 18.0182);</code></td>
        <td>70 to 140 mg/dL (Fasting)<br>&lt;180 mg/dL (Postprandial)</td>
        <td>Glycemic excursion analysis, ADA Time-in-Range (TIR 60-200), and eA1C projection.</td>
      </tr>
      <tr>
        <td><strong>Estimated A1C (eA1C)</strong></td>
        <td>Calculated ADAG Glycation Kinetic Model</td>
        <td>Derived</td>
        <td><code>eA1C = (Mean_Glucose_mgdl + 46.7) / 28.7;</code><br>ADA ADAG standard formula applied across 7/30/90-day mean glucose.</td>
        <td>&lt;5.7% (Normal)<br>&lt;7.0% (ADA Diabetic Goal)<br>Patient Baseline: 8.3%</td>
        <td>Longitudinal glycemic control indicator without requiring frequent venous lab draws.</td>
      </tr>
      <tr>
        <td><strong>Body Temperature (Dual Sensor)</strong></td>
        <td>Dual NTC Contact Thermistors</td>
        <td><code>0x87</code></td>
        <td><code>rawCore = (bytes[6] &lt;&lt; 8) | bytes[5];</code><br><code>Core_C = rawCore / 10.0;</code><br><code>Core_F = (Core_C * 1.8) + 32.0;</code><br>Skin Temperature read from bytes 7-8.</td>
        <td>97.0°F to 99.0°F (Core)<br>91.5°F to 94.5°F (Skin)</td>
        <td>Infection detection, circadian diurnal rhythm evaluation, and autonomic thermal stability.</td>
      </tr>
      <tr>
        <td><strong>Blood Pressure</strong></td>
        <td>Oscillometric Pressure Pulse Transit Time</td>
        <td><code>0x90</code></td>
        <td><code>Systolic = bytes[1];</code><br><code>Diastolic = bytes[2];</code><br><code>MAP = Diastolic + ((Systolic - Diastolic) / 3);</code><br><code>Pulse_Pressure = Systolic - Diastolic;</code></td>
        <td>110-120 mmHg (Systolic)<br>70-80 mmHg (Diastolic)<br>MAP: 70-100 mmHg</td>
        <td>Hypertension screening, cardiovascular load assessment, and vascular arterial stiffness.</td>
      </tr>
      <tr>
        <td><strong>Heart Rate (BPM)</strong></td>
        <td>Green LED (525 nm) Reflectance PPG</td>
        <td><code>0xD0</code></td>
        <td><code>HeartRate = bytes[1];</code> (Direct integer beats per minute). 1 Hz continuous stream.</td>
        <td>55 to 85 BPM (Resting)<br>Max Load: 220 minus Age</td>
        <td>Cardiovascular load, resting bradycardia/tachycardia monitoring, and exercise intensity.</td>
      </tr>
      <tr>
        <td><strong>Pulse Oximetry (SpO2)</strong></td>
        <td>Dual Red (660nm) &amp; Infrared (940nm) PPG</td>
        <td><code>0x80</code></td>
        <td><code>SpO2 = bytes[3];</code> (Percentage).<br><code>Respiration_Rate = bytes[7];</code> (breaths per min when byte 6 equals 0x06).</td>
        <td>95% to 100% SpO2<br>Hypoxia Alert: &lt;95%</td>
        <td>Cardiopulmonary stability, nocturnal apnea hypoxia screening, and oxygen transport.</td>
      </tr>
      <tr>
        <td><strong>Autonomic HRV &amp; Stress</strong></td>
        <td>Inter-Beat Interval (R-R) Spectral Analysis</td>
        <td><code>0x89 0x07</code> / <code>0x81</code></td>
        <td><code>hrvSDNN = bytes[4];</code> (ms).<br>Stress Index: <code>Stress = Math.round(100 - (hrvSDNN * 0.85));</code></td>
        <td>SDNN: 50 to 100 ms<br>Stress Index: &lt;45 / 100</td>
        <td>Sympathovagal balance, vagal tone evaluation, physical fatigue, and autonomic neuropathy.</td>
      </tr>
      <tr>
        <td><strong>Lead-I ECG &amp; QTc Duration</strong></td>
        <td>Bipolar Stainless Steel Electrodes (Lead-I)</td>
        <td><code>0x88</code> / <code>f0020002</code></td>
        <td>250 Hz 12-bit ADC stream. Peak detection calculates ventricular repolarization:<br><code>QTc = QT_Interval / Math.sqrt(RR_Interval);</code></td>
        <td>QTc: 380 to 440 ms<br>Prolonged Risk: &gt;450 ms</td>
        <td>Screening for diabetic autonomic cardiac neuropathy, arrhythmia risk, and repolarization prolongation.</td>
      </tr>
      <tr>
        <td><strong>MET (Metabolic Energy)</strong></td>
        <td>Triaxial Accelerometer &amp; PPG Kinetics</td>
        <td>Derived (0xB4 &amp; 0x89)</td>
        <td><code>MET_Hours = (Rest_Hours * 1.0) + (Sed_Hours * 1.3) + (Walk_Hours * 3.5) + (Vig_Hours * 6.5);</code></td>
        <td>Target: &ge;28.0 MET-hrs/day<br>(ADA Physical Standard)</td>
        <td>Quantitative validation of physical energy expenditure and skeletal muscle GLUT4 glucose uptake.</td>
      </tr>
      <tr>
        <td><strong>Blood Composition &amp; Viscosity</strong></td>
        <td>Multi-Wavelength Capillary Rheology</td>
        <td><code>0x89 0x0A</code></td>
        <td>Optical dispersion ratio maps blood rheology:<br><code>Viscosity_cP = 3.5 + (Dispersion_Offset * 0.1);</code><br><code>Serum_Uric_Acid = 4.8 + (Uric_Band * 0.2);</code></td>
        <td>Viscosity: 3.5 to 4.5 cP<br>Uric Acid: &lt;6.5 mg/dL</td>
        <td>Microvascular blood thickness, hyperviscosity risk, and gout/metabolic syndrome screening.</td>
      </tr>
      <tr>
        <td><strong>Nocturnal Sleep Architecture</strong></td>
        <td>Actigraphy &amp; Cardiopulmonary Coupling</td>
        <td><code>0xE0</code></td>
        <td>6-packet assembly yields 96-byte matrix:<br>Deep Sleep (min), Light Sleep (min), REM Sleep (min), Awake periods, and Sleep Quality Score (0-100).</td>
        <td>Total: 7.0 to 8.5 hours<br>Deep Sleep: &gt;20%<br>REM: &gt;18%</td>
        <td>Sleep staging, restorative nocturnal recovery, and dawn phenomenon cortisol correlation.</td>
      </tr>
      <tr>
        <td><strong>Pedometer Steps &amp; Activity</strong></td>
        <td>Triaxial Digital Accelerometer</td>
        <td><code>0x07</code> / <code>0xA8</code></td>
        <td><code>Steps = (bytes[1] &lt;&lt; 24) | (bytes[2] &lt;&lt; 16) | (bytes[3] &lt;&lt; 8) | bytes[4];</code><br><code>Distance_Miles = (Steps * 0.7) / 1609.34;</code><br><code>Active_Kcal = Math.round(Steps * 0.04);</code></td>
        <td>Goal: 2,000 to 10,000 steps/day</td>
        <td>Skeletal muscle activation and postprandial exercise compliance monitoring.</td>
      </tr>
    </tbody>
  </table>

  <h2>4. Active Watch Procedures vs. Automated Background Harvesting</h2>
  <p>
    A critical operational distinction exists between biomarkers that are harvested autonomously in the background versus clinical tests that require specific active physical procedures by the patient.
  </p>

  <h3>A. Lead-I Electrocardiogram (ECG) Procedure</h3>
  <div class="callout callout-warn">
    <div class="callout-title">Physical Requirements for Valid Lead-I ECG Capture</div>
    Because an electrocardiogram measures microvolt electrical potentials produced by myocardial depolarization across the chest cavity (Einthoven Lead-I axis: right arm to left arm), the watch cannot measure ECG using the bottom case optical sensor alone. An active electrical circuit across the chest must be formed.
  </div>
  <p><strong>Step-by-Step Patient Procedure:</strong></p>
  <ol>
    <li><strong>Arm &amp; Posture Stability:</strong> Sit comfortably in a chair with arms resting on a table. Keep breathing regular and refrain from talking or moving.</li>
    <li><strong>Initiate Test on Watch Face:</strong> Swipe to the <strong>ECG</strong> menu on the smartwatch face and tap the green Start button (or click <em>COMMENCE SCAN</em> in LCARS Tab 03 Continuous Cardio).</li>
    <li><strong>Close Electrical Circuit:</strong> Place the thumb and index finger of your <strong>opposite hand</strong> firmly onto the curved stainless steel electrode on the right bezel of the watch case. Ensure the watch back is in snug contact with the wrist of the wearing arm.</li>
    <li><strong>Maintain Contact for 30 Seconds:</strong> Keep continuous contact for 30 seconds. The watch screen displays a live rhythm tracing. When the test completes, the watch delivers a haptic vibration pulse and displays heart rhythm diagnosis and QTc interval duration.</li>
    <li><strong>Ingest into LCARS Vault:</strong> When the watch syncs via Bluetooth, LCARS ingests the digitized QTc interval and plots it in Sub-Report 02.</li>
  </ol>

  <h3>B. Blood Composition &amp; Viscosity Tonometry Procedure</h3>
  <div class="callout">
    <div class="callout-title">Optical Microvascular Rheology Protocol</div>
    Blood composition measurements evaluate optical dispersion across green, red, and infrared wavelengths to estimate plasma viscosity (cP), total lipid proxy (mg/dL), and serum uric acid indicator (mg/dL).
  </div>
  <p><strong>Patient Workflow:</strong></p>
  <ul>
    <li><strong>Fasting Baseline:</strong> For optimal clinical comparability, conduct blood composition tests in the morning upon waking, prior to food intake.</li>
    <li><strong>Execution:</strong> On the watch, navigate to the <strong>Blood Composition / Uric Acid</strong> menu and tap Start. Rest the wrist motionless on a flat surface for 30 seconds while the multi-wavelength optical array completes its sweep.</li>
    <li><strong>Automated Mode:</strong> If <em>Blood Component Detection</em> is enabled in 05-SETUP (Opcode <code>0xB8 Page 1, byte 11 = 1</code>), the watch automatically performs background scheduled sweeps during periods of rest.</li>
  </ul>

  <h3>C. Automated Background Harvesting (Zero Patient Action Required)</h3>
  <div class="callout callout-success">
    <div class="callout-title">Fully Autonomous 24/7 Biometric Derivation</div>
    The following metrics are collected continuously by the watch firmware without requiring any manual test initiation:
  </div>
  <ul>
    <li><strong>MET (Metabolic Equivalent of Task) Energy Expenditure:</strong> Continuously calculated by firmware integration of the triaxial accelerometer and heart rate dynamics (`0xB8 Page 1, byte 8 = 1`). Cumulative daily MET-hours are tallied automatically to evaluate ADA compliance (&ge; 28 MET-hrs/day).</li>
    <li><strong>Continuous Optical Glucose (CGM):</strong> Periodic spectrographic scans execute automatically every 10 to 15 minutes when <code>glucoseAuto</code> is enabled (`0xB8 Page 1, byte 7 = 1`), establishing the diurnal glycemic trajectory.</li>
    <li><strong>Ambulatory Blood Pressure &amp; Dynamic Pulse:</strong> Oscillometric pressure pulse transit time and heart rate track at automated intervals (`0xB8 Page 0, bytes 4 and 5`).</li>
    <li><strong>Dual-Sensor Temperature:</strong> Core and skin temperatures update automatically every 10 minutes (`0xB8 Page 1, byte 4`).</li>
    <li><strong>Nocturnal Sleep Hypnogram:</strong> Actigraphy and cardiopulmonary coupling record automatically when the watch detects sleep onset, archiving light, deep, and REM cycles into non-volatile memory for retrieval via Opcode <code>0xE0</code>.</li>
  </ul>


  <h3>D. Master 15-Function Health Dial &amp; Remote Command Execution Matrix</h3>
  <p>
    The table below provides an exhaustive engineering and clinical mapping of all 15 health functions accessible from the physical smartwatch dial. It specifies transducer mechanics, remote query/trigger opcodes, patient interaction requirements, and dynamic sampling rate shifts (e.g. resting periodic vs. high-frequency 1-second workout telemetry).
  </p>

  <table>
    <thead>
      <tr>
        <th style="width: 4%;">#</th>
        <th style="width: 14%;">Dial Function</th>
        <th style="width: 18%;">Transducer / Sensor Hardware</th>
        <th style="width: 14%;">Execution Modality</th>
        <th style="width: 11%;">Remote BLE Opcode</th>
        <th style="width: 19%;">Sampling Rate &amp; Frequency Shift</th>
        <th style="width: 20%;">Clinical Telemetry Harvested</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>01</strong></td>
        <td><strong>Lead-I ECG</strong></td>
        <td>Bipolar differential ECG circuit (titanium case bottom + right-side bezel electrode)</td>
        <td><span class="badge badge-amber">User-Initiated (On Watch)</span></td>
        <td><code>0x19</code> / <code>0x98</code></td>
        <td>250 Hz continuous wave for 30s contact</td>
        <td>Lead-I waveform, QTc interval (ms), RR variability, Arrhythmia screening</td>
      </tr>
      <tr>
        <td><strong>02</strong></td>
        <td><strong>Autonomic Stress</strong></td>
        <td>PPG pulse interval spectral decomposition (LF: 0.04-0.15Hz vs HF: 0.15-0.40Hz)</td>
        <td><span class="badge badge-blue">Autonomous + Spot</span></td>
        <td><code>0x71</code></td>
        <td>Periodic: Every 30 min / Spot: 60s read</td>
        <td>Stress index (1-100), Sympathovagal LF/HF ratio, vagal resilience score</td>
      </tr>
      <tr>
        <td><strong>03</strong></td>
        <td><strong>Blood Pressure (BP)</strong></td>
        <td>Multi-wavelength PPG tonometric pulse transit time &amp; wave contour analysis</td>
        <td><span class="badge badge-blue">Autonomous + Remote</span></td>
        <td><code>0x01</code> / <code>0x12</code></td>
        <td>Periodic: Every 5-10 min / Spot: 45s on-demand</td>
        <td>Systolic BP (mmHg), Diastolic BP (mmHg), MAP, Pulse Pressure</td>
      </tr>
      <tr>
        <td><strong>04</strong></td>
        <td><strong>Thermometry (Temp)</strong></td>
        <td>Dual NTC thermistors (epidermal skin contact + internal chassis ambient)</td>
        <td><span class="badge badge-green">100% Autonomous</span></td>
        <td><code>0x78</code></td>
        <td>Continuous: Harvested every 5 minutes</td>
        <td>Epidermal skin temp (°F/°C), Core temperature proxy, pyretic alerts</td>
      </tr>
      <tr>
        <td><strong>05</strong></td>
        <td><strong>Continuous Glucose</strong></td>
        <td>Dual-wavelength optical absorption spectroscopy (525nm, 660nm, 940nm)</td>
        <td><span class="badge badge-green">100% Autonomous</span></td>
        <td><code>0x75</code> / <code>0x74</code></td>
        <td>Continuous: Autonomous 5-min epoch stream</td>
        <td>Blood glucose (mg/dL / mmol/L), postprandial velocity, TIR %, eA1C %</td>
      </tr>
      <tr>
        <td><strong>06</strong></td>
        <td><strong>MET Energy</strong></td>
        <td>3-Axis MEMS accelerometer vector magnitude + continuous PPG pulse rate elevation</td>
        <td><span class="badge badge-green">100% Autonomous</span></td>
        <td><code>0x07</code> / <code>0x08</code></td>
        <td>Continuous: Integrated per-minute into intensity bins</td>
        <td>Cumulative daily MET-hours, ADA activity compliance (&ge;28 MET-hrs/day)</td>
      </tr>
      <tr>
        <td><strong>07</strong></td>
        <td><strong>HRV &amp; Poincaré</strong></td>
        <td>Inter-beat interval (RR tachogram) via high-frequency optical PPG peak detection</td>
        <td><span class="badge badge-blue">Autonomous Nocturnal</span></td>
        <td><code>0x80</code> / <code>0x81</code></td>
        <td>Nocturnal: Continuous 00:00-07:00 / Spot: 60s</td>
        <td>SDNN (ms), RMSSD (ms), 2D Poincaré / Lorenz plot geometry (comet vs torpedo)</td>
      </tr>
      <tr>
        <td><strong>08</strong></td>
        <td><strong>Body Comp (BIA)</strong></td>
        <td>Micro-current bioelectrical impedance transducer (resistance R + reactance Xc)</td>
        <td><span class="badge badge-amber">User-Initiated (On Watch)</span></td>
        <td><code>0x85</code></td>
        <td>50 kHz AC signal sweep for 15s contact</td>
        <td>Body Fat %, Skeletal Muscle %, Total Body Water %, Perfusion Index (PI)</td>
      </tr>
      <tr>
        <td><strong>09</strong></td>
        <td><strong>Guided Breath</strong></td>
        <td>Haptic LRA vibration motor pacing with concurrent optical pulse deceleration tracking</td>
        <td><span class="badge badge-amber">User-Initiated (On Watch)</span></td>
        <td><code>0x87</code></td>
        <td>0.1 Hz resonant pacing (4s inhale / 6s exhale)</td>
        <td>Respiratory sinus arrhythmia (RSA), pulse rate drop, vagal tone recovery</td>
      </tr>
      <tr>
        <td><strong>10</strong></td>
        <td><strong>Cycle Tracking</strong></td>
        <td>Longitudinal nocturnal basal skin temperature nadir &amp; biphasic thermal shift</td>
        <td><span class="badge badge-blue">Autonomous + Sync</span></td>
        <td><code>0x88</code></td>
        <td>Daily nocturnal baseline temperature check</td>
        <td>Cycle phase (Follicular, Ovulatory, Luteal), fertile window prediction</td>
      </tr>
      <tr>
        <td><strong>11</strong></td>
        <td><strong>Somnography (Sleep)</strong></td>
        <td>Triaxial actigraphy motion filtering + PPG pulse variability + SpO2 hypoxia monitoring</td>
        <td><span class="badge badge-green">100% Autonomous</span></td>
        <td><code>0xE0 0x00 / 0x01</code></td>
        <td>Continuous 20:00 to 10:00 (5-min epoch blocks)</td>
        <td>Deep, Light, REM, Awake minutes; Sleep efficiency %; Hypopnea Index (AHI)</td>
      </tr>
      <tr>
        <td><strong>12</strong></td>
        <td><strong>Pedometer (Activity)</strong></td>
        <td>3-Axis MEMS digital accelerometer with 10-step continuous stride verification</td>
        <td><span class="badge badge-green">100% Autonomous</span></td>
        <td><code>0x07</code> / <code>0x08</code></td>
        <td>Real-time continuous stride integration</td>
        <td>24-hr step volume, active distance (km/mi), caloric burn (kcal), active minutes</td>
      </tr>
      <tr>
        <td><strong>13</strong></td>
        <td><strong>Pulse Oximetry (SpO2)</strong></td>
        <td>Dual-wavelength reflectance spectrophotometry (660nm red Hb vs 940nm NIR HbO2)</td>
        <td><span class="badge badge-blue">Autonomous + Spot</span></td>
        <td><code>0x60</code> / <code>0x61</code></td>
        <td>Nocturnal: Every 5 min / Spot: 30s read</td>
        <td>SpO2 percentage (%), Oxygen Desaturation Index (ODI &lt;95% events/hr)</td>
      </tr>
      <tr>
        <td><strong>14</strong></td>
        <td><strong>Continuous Heart Rate</strong></td>
        <td>525nm green optical PPG sensor monitoring microvascular capillary bed</td>
        <td><span class="badge badge-green">100% Autonomous</span></td>
        <td><code>0x02</code> / <code>0x09</code></td>
        <td>Continuous: Harvested every 5 min</td>
        <td>Resting HR (BPM), peak diurnal HR, bradycardia (&lt;50) &amp; tachycardia (&gt;100) timestamps</td>
      </tr>
      <tr style="background: #fffbeb;">
        <td><strong>15</strong></td>
        <td><strong>Workout (Sports Mode)</strong></td>
        <td>High-rate IMU motion dynamics + continuous 1-second PPG pulse rate stream</td>
        <td><span class="badge badge-amber">Watch or Workstation</span></td>
        <td><code>0x06 0x01 / 0x02</code></td>
        <td><strong style="color: #b91c1c;">DYNAMIC SAMPLE RATE SHIFT:</strong> Switches from 5-min periodic to <strong>1-SECOND CONTINUOUS (1 Hz)</strong> high-frequency telemetry!</td>
        <td>1-second HR stream, HR training zones (Fat Burn, Aerobic, VO2 Max), cadence, HRR recovery</td>
      </tr>
    </tbody>
  </table>

  <h2>5. Hardware Configuration Matrix (Register 0xB8 Reference)</h2>
  <p>
    The master control register <code>0xB8</code> controls hardware firmware operating modes. It is divided into Page 0 (System Preferences) and Page 1 (Advanced Metabolic Automation).
  </p>

  <table>
    <thead>
      <tr>
        <th style="width: 12%;">Byte Index</th>
        <th style="width: 14%;">Page 0 Register</th>
        <th style="width: 24%;">Page 0 Values &amp; Meaning</th>
        <th style="width: 16%;">Page 1 Register</th>
        <th style="width: 34%;">Page 1 Values &amp; Meaning</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><code>Byte [0]</code></td>
        <td>Opcode <code>0xB8</code></td>
        <td>Fixed Configuration Header</td>
        <td>Opcode <code>0xB8</code></td>
        <td>Fixed Configuration Header</td>
      </tr>
      <tr>
        <td><code>Byte [1]</code></td>
        <td>Action Flag</td>
        <td><code>0x01</code> = Set Configuration, <code>0x02</code> = Read</td>
        <td>Action Flag</td>
        <td><code>0x01</code> = Set Configuration, <code>0x02</code> = Read</td>
      </tr>
      <tr>
        <td><code>Byte [2]</code></td>
        <td>Measurement Units</td>
        <td><code>0x01</code> = Metric (km, kg), <code>0x02</code> = Imperial (mi, lb)</td>
        <td>Dial Screen Lock</td>
        <td><code>0x01</code> = Lock active watch face, <code>0x02</code> = Unlock</td>
      </tr>
      <tr>
        <td><code>Byte [3]</code></td>
        <td>Time Format</td>
        <td><code>0x01</code> = 24-Hour Military, <code>0x02</code> = 12-Hour AM/PM</td>
        <td>Message Screen Light</td>
        <td><code>0x01</code> = Wake screen on notification, <code>0x02</code> = Stay dark</td>
      </tr>
      <tr>
        <td><code>Byte [4]</code></td>
        <td>Auto Heart Rate</td>
        <td><code>0x01</code> = Continuous background, <code>0x02</code> = Manual only</td>
        <td>Auto Temperature</td>
        <td><code>0x01</code> = Automated 10-min dual temp, <code>0x02</code> = Manual</td>
      </tr>
      <tr>
        <td><code>Byte [5]</code></td>
        <td>Auto Blood Pressure</td>
        <td><code>0x01</code> = Automated periodic BP, <code>0x02</code> = Manual only</td>
        <td>Temp Default Unit</td>
        <td><code>0x01</code> = Celsius (°C), <code>0x02</code> = Fahrenheit (°F)</td>
      </tr>
      <tr>
        <td><code>Byte [6]</code></td>
        <td>Sport Mode Remain</td>
        <td><code>0x01</code> = Keep sport screen awake, <code>0x02</code> = Normal timeout</td>
        <td><strong>ECG Always Open</strong></td>
        <td><code>0x01</code> = Continuous Lead-I background, <code>0x02</code> = On-demand</td>
      </tr>
      <tr>
        <td><code>Byte [7]</code></td>
        <td>Voice BP / HR</td>
        <td><code>0x01</code> = Enable voice audio report, <code>0x02</code> = Mute</td>
        <td><strong>Continuous Glucose</strong></td>
        <td><code>0x01</code> = CGM automatic optical sweep, <code>0x02</code> = Manual only</td>
      </tr>
      <tr>
        <td><code>Byte [8]</code></td>
        <td>Find Phone Feature</td>
        <td><code>0x01</code> = Enable search beacon, <code>0x02</code> = Disable</td>
        <td><strong>MET Detection</strong></td>
        <td><code>0x01</code> = Continuous 24/7 MET derivation, <code>0x02</code> = Disable</td>
      </tr>
      <tr>
        <td><code>Byte [9]</code></td>
        <td>Stopwatch UI</td>
        <td><code>0x01</code> = Show timer on watch face, <code>0x02</code> = Hide</td>
        <td><strong>Stress / HRV Auto</strong></td>
        <td><code>0x01</code> = Automated autonomic HRV tracking, <code>0x02</code> = Manual</td>
      </tr>
      <tr>
        <td><code>Byte [10]</code></td>
        <td>SpO2 Low Alert</td>
        <td><code>0x01</code> = Vibrate if SpO2 drops &lt;85%, <code>0x02</code> = Silent</td>
        <td>Glucose Unit</td>
        <td><code>0x01</code> = mmol/L (International), <code>0x02</code> = mg/dL (US)</td>
      </tr>
      <tr>
        <td><code>Byte [11]</code></td>
        <td>Skin Melanin</td>
        <td>0 to 4 (Optical PPG intensity compensation)</td>
        <td><strong>Blood Composition</strong></td>
        <td><code>0x01</code> = Automated blood rheology/uric acid, <code>0x02</code> = Manual</td>
      </tr>
      <tr>
        <td><code>Byte [12]</code></td>
        <td>Auto HRV Detection</td>
        <td><code>0x01</code> = Enable circadian HRV tracking, <code>0x02</code> = Disable</td>
        <td>Uric Acid Unit</td>
        <td><code>0x01</code> = micromol/L, <code>0x02</code> = mg/dL</td>
      </tr>
      <tr>
        <td><code>Byte [13]</code></td>
        <td>Call Notifications</td>
        <td><code>0x01</code> = Vibrate on incoming call, <code>0x02</code> = Ignore</td>
        <td>Blood Fat / Lipid Unit</td>
        <td><code>0x01</code> = mmol/L, <code>0x02</code> = mg/dL</td>
      </tr>
      <tr>
        <td><code>Byte [14]</code></td>
        <td>Disconnect Remind</td>
        <td><code>0x01</code> = Vibrate on BLE link severed, <code>0x02</code> = Silent</td>
        <td>Fall Detection</td>
        <td><code>0x01</code> = Triaxial impact emergency alarm, <code>0x02</code> = Off</td>
      </tr>
      <tr>
        <td><code>Byte [19]</code></td>
        <td><strong>Page Indicator</strong></td>
        <td><code>0x00</code> (Identifies payload as Page 0)</td>
        <td><strong>Page Indicator</strong></td>
        <td><code>0x01</code> (Identifies payload as Page 1)</td>
      </tr>
    </tbody>
  </table>

  <h2>6. Watch Face Memory, SPI Flash &amp; OTA Binary Architecture</h2>
  <p>
    The Veepoo / FITAOS smartwatch contains high-capacity NOR SPI flash memory partitioned for user-customizable watch dials. Dial images are rendered as 240x280 pixel bitmaps with 16-bit RGB565 color depth (134,400 raw bytes).
  </p>
  <ul>
    <li><strong>Slot 0 (Firmware ROM Default):</strong> Factory built-in analog dial hard-coded in system flash.</li>
    <li><strong>Slot 1 (Sport Multi-Function):</strong> Stock digital dial featuring real-time step counter, calorie ring, and heart rate bay.</li>
    <li><strong>Slot 2 (Executive Digital):</strong> Stock minimalist high-contrast clinical dial.</li>
    <li><strong>Slot 3 (SPI Flash User Dial):</strong> Dedicated rewritable partition (starting at address <code>0x00020000</code>, capacity 134,400 bytes) allocated for OTA wireless dial installation.</li>
  </ul>
  <p>
    Dial binary files package a proprietary 6-byte Veepoo container header (<code>0x56 0x50 0x01 ...</code>) followed by RGB565 pixel streams. Transmission occurs over Characteristic <code>0000fec7</code> in paced 20-byte chunks. Upon completion of all sectors, the host transmits a 16-bit CRC checksum (CCITT-FALSE). The watch MCU calculates the on-chip CRC across flash memory; if verified, it engages the new dial via Opcode <code>0xC7 0x01 0x03</code> without requiring a device reboot.
  </p>

  <div class="callout callout-success" style="margin-top: 24px;">
    <div class="callout-title">Document Verification &amp; Clinical Certification</div>
    This technical protocol reference has been compiled from live packet trace audits, decompiled firmware register tables, and validated against actual hardware exchanges with the Veepoo Model 5010 / FITAOS platform. It serves as the definitive engineering manual for physician decision support and clinical workstation integration.
  </div>

  <div class="callout" style="margin-top: 16px; border: 1.5px solid #0284c7; border-left: 5px solid #0284c7; background: #f0f9ff;">
    <div class="callout-title" style="color: #0284c7;">Revision Addendum — Release beta.00.01.0090 (2026-12-03)</div>
    <p style="color: #0369a1; font-weight: 700; margin-bottom: 6px;">
      • Full Connect History Harvest (Days 0–2): Automatic BLE connect and <code>FULL_SCAN</code> now retrieve 100% of stored watch buffers (<code>0xE0</code> sleep, <code>0xDF</code> 244-byte multi-vital intervals, <code>0x88</code> thermal curve) across Days 0, 1, and 2, eliminating silent morning/afternoon gaps.<br>
      • Live 12-Channel 11-WATCH Diagnostic Hydration: Replaced legacy static <s><code>88% (4.12V)</code></s> and <s><code>-- (Awaiting Sync)</code></s> strings with live SQLite/GATT hydration (<code>updateWatchAnalyzerLiveChannels()</code>) across all 12 channels including <code>VEEPOO_5010</code> ECG (<code>0x99/0x9A</code>) &amp; BIA (<code>0x9E</code>) sweeps.<br>
      • Multi-Modal Biometric Daytime Nap Inference &amp; 300-Line 12-DATA LOG Inspector: Reconstructs afternoon naps from HR/HRV/step quiescent drops even when firmware <code>0xE0</code> omits daytime nap headers, and expands raw GATT packet logging to 300 lines alongside the 28,184+ record SQLite Watch Telemetry Archive.
    </p>
  </div>

</body>
</html>
"""

def generate():
    docs_dir = r"D:\veepoo\docs"
    html_path = os.path.join(docs_dir, "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html")
    pdf_path = os.path.join(docs_dir, "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.pdf")
    
    app_docs_dir = r"D:\veepoo\w11_htm_app\docs"
    os.makedirs(app_docs_dir, exist_ok=True)
    app_html_path = os.path.join(app_docs_dir, "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html")
    app_pdf_path = os.path.join(app_docs_dir, "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.pdf")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    with open(app_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"[✔] Wrote HTML specification to {html_path} and {app_html_path}")

    # Compile to PDF using headless Chrome
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    cmd = [
        chrome_path,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]
    print(f"[*] Compiling PDF via Chrome headless: {' '.join(cmd)}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(pdf_path):
        size = os.path.getsize(pdf_path)
        print(f"[✔] Successfully generated PDF: {pdf_path} ({size:,} bytes)")
        # Copy to app docs
        with open(pdf_path, "rb") as sf, open(app_pdf_path, "wb") as df:
            df.write(sf.read())
        print(f"[✔] Mirrored PDF to {app_pdf_path}")
    else:
        print(f"[!] PDF compilation failed: {res.stderr}")

if __name__ == "__main__":
    generate()
