"""Unified Gold-Standard Charlie Documentation Publisher (charlie.00.01.0021).

Applies the exact VEEPOO Watchface Development Manual visual theme, typography,
inline vector diagrams, zero-box-art compliance, Paragraph-1 nomenclature, and
charlie.00.01.0021 technical updates across all 12 companion BFM documents.
"""

import html
import pathlib
import re
import sys

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
DOCS_DIR = CHARLIE_DIR / "docs"
RESEARCH_DIR = CHARLIE_DIR / "research"

# Use Unicode escapes so the publisher source itself contains zero literal box-art glyphs.
BOX_CHARS_RE = re.compile(
    r"[\u250c\u2510\u2514\u2518\u2502\u2500\u251c\u2524\u252c\u2534\u253c"
    r"\u25bc\u25b2\u25c4\u25ba\u2554\u2557\u255a\u255d\u2551\u2550]"
)

LITERAL_BOX_LIST_RE = re.compile(
    r"\(`[\u250c\u2510\u2514\u2518\u2502\u2500\u251c\u2524\u252c\u2534\u253c\u25bc` ,]+\)"
)

CHARLIE_START_MARKER = "<!-- CHARLIE_0021_SECTION_START -->"
CHARLIE_END_MARKER = "<!-- CHARLIE_0021_SECTION_END -->"
GOLD_CSS_START = "<!-- GOLD_STANDARD_THEME_START -->"
GOLD_CSS_END = "<!-- GOLD_STANDARD_THEME_END -->"


GOLD_STANDARD_CSS = """
    @page {
      size: Letter;
      margin: 0.68in 0.6in 0.72in 0.6in;
    }
    * { box-sizing: border-box; }
    body {
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 9.6pt;
      line-height: 1.44;
      color: #0f172a;
      background: #ffffff;
      margin: 0;
    }
    h1.doc-title, h1 {
      font-size: 21pt;
      color: #0f172a;
      border-bottom: 4px solid #0284c7;
      padding-bottom: 8px;
      margin-top: 8px;
      margin-bottom: 10px;
      line-height: 1.2;
      page-break-after: avoid;
      break-after: avoid;
    }
    h2 {
      font-size: 14pt;
      color: #0369a1;
      border-bottom: 2px solid #bae6fd;
      padding-bottom: 4px;
      margin-top: 18px;
      margin-bottom: 8px;
      page-break-after: avoid;
      break-after: avoid;
    }
    h2.chapter-break {
      page-break-before: always;
      break-before: page;
    }
    h3 {
      font-size: 11pt;
      color: #1e293b;
      margin-top: 12px;
      margin-bottom: 5px;
      page-break-after: avoid;
      break-after: avoid;
    }
    h4 {
      font-size: 9.8pt;
      color: #334155;
      margin-top: 10px;
      margin-bottom: 4px;
      page-break-after: avoid;
      break-after: avoid;
    }
    p, li {
      margin-top: 0;
      margin-bottom: 5px;
    }
    a {
      color: #0284c7;
      text-decoration: none;
    }
    code {
      font-family: Consolas, "Courier New", monospace;
      font-size: 8.5pt;
      background: #f1f5f9;
      padding: 1px 4px;
      border-radius: 3px;
      color: #0f172a;
    }
    pre.code-block, pre {
      background: #0f172a;
      color: #e2e8f0;
      padding: 8px 10px;
      border-radius: 5px;
      font-family: Consolas, "Courier New", monospace;
      font-size: 7.5pt;
      line-height: 1.34;
      white-space: pre-wrap;
      word-break: break-word;
      margin: 8px 0;
      page-break-inside: avoid;
    }
    pre.code-block code, pre code {
      background: transparent;
      color: #e2e8f0;
      padding: 0;
      border: none;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 8px 0 12px 0;
      font-size: 8pt;
      page-break-inside: auto;
    }
    thead { display: table-header-group; }
    tr { page-break-inside: avoid; break-inside: avoid; }
    th, td {
      border: 1px solid #cbd5e1;
      padding: 4px 6px;
      text-align: left;
      vertical-align: top;
      word-break: break-word;
    }
    th {
      background: #0f172a !important;
      color: #f8fafc !important;
      font-weight: 700;
    }
    tr:nth-child(even) td {
      background: #f8fafc;
    }
    blockquote, .callout-blue, .lead {
      border-left: 4px solid #0284c7;
      background: #f0f9ff;
      padding: 7px 10px;
      margin: 8px 0;
      color: #0c4a6e;
      border-radius: 0 4px 4px 0;
    }
    blockquote.alert-important {
      border-left-color: #0369a1;
      background: #e0f2fe;
      color: #0c4a6e;
    }
    blockquote.alert-warning {
      border-left-color: #d97706;
      background: #fffbeb;
      color: #78350f;
    }
    .doc-banner {
      background: linear-gradient(135deg, #0f172a 0%, #0c4a6e 100%);
      color: #f8fafc;
      border-radius: 6px;
      padding: 12px 16px;
      margin-bottom: 12px;
      border-bottom: 4px solid #0284c7;
      page-break-inside: avoid;
    }
    .doc-banner .kicker {
      font-family: Consolas, monospace;
      font-size: 7.5pt;
      font-weight: 700;
      color: #38bdf8;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 4px;
    }
    .doc-banner .banner-meta {
      font-size: 8pt;
      color: #cbd5e1;
      margin-top: 4px;
    }
    .meta-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 5px;
      padding: 7px 10px;
      margin: 8px 0 12px 0;
      font-size: 8pt;
      page-break-inside: avoid;
    }
    .old-strike, del, s { color: #64748b; }
    .new-blue { color: #0284c7; font-weight: 700; }
    figure.svg-figure, .svg-card {
      margin: 10px 0 14px 0;
      text-align: center;
      page-break-inside: avoid;
      break-inside: avoid;
    }
    img { max-width: 100%; height: auto; page-break-inside: avoid; }
    figcaption {
      font-size: 8.2pt;
      color: #475569;
      font-weight: 700;
      margin-top: 3px;
    }
    div.math-block {
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-left: 3px solid #0284c7;
      padding: 6px 10px;
      margin: 6px 0;
      font-family: Consolas, monospace;
      font-size: 8.5pt;
    }
"""


SVG_DIAGRAMS = {
    "CHARLIE_SLOT_ARCHITECTURE": """<figure class="svg-figure">
<svg viewBox="0 0 760 275" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="12" font-weight="700">CHARLIE R&amp;D: VEE MODEL 5010 SLOT 5 vs. SLOT 6 DIAL ARCHITECTURE &amp; 9-FILE ROM</text>
  <rect x="18" y="48" width="225" height="205" rx="6" fill="#ffffff" stroke="#0284c7" stroke-width="1.6"/>
  <rect x="18" y="48" width="225" height="24" rx="5" fill="#0284c7"/>
  <text x="130" y="64" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="10.5" font-weight="700">BFM CHARLIE SERVER (:8999)</text>
  <text x="28" y="92" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">1. Dual Mode Dial Baker</text>
  <text x="28" y="108" fill="#334155" font-family="Consolas, monospace" font-size="8.5">BFM1: HH:MM:SS (Hands Hidden)</text>
  <text x="28" y="122" fill="#334155" font-family="Consolas, monospace" font-size="8.5">BFM2: Unified Chrono (Dark)</text>
  <text x="28" y="136" fill="#334155" font-family="Consolas, monospace" font-size="8.5">BFM3: Unified Chrono (White)</text>
  <text x="28" y="158" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9.5" font-weight="700">2. RCSP Encoder (240x284)</text>
  <text x="28" y="174" fill="#334155" font-family="Consolas, monospace" font-size="8.5">RGB565 (0x24) + RU30 PackBits</text>
  <text x="28" y="188" fill="#334155" font-family="Consolas, monospace" font-size="8.5">7-Entry .watch Container</text>
  <text x="28" y="202" fill="#334155" font-family="Consolas, monospace" font-size="8.5">Live SQLite mg/dL &amp; BP Overlay</text>
  <rect x="28" y="216" width="205" height="26" rx="4" fill="#e0f2fe" stroke="#0369a1"/>
  <text x="130" y="233" text-anchor="middle" fill="#0c4a6e" font-family="Segoe UI, Arial" font-size="9" font-weight="700">Cell Remotely Zero Watch BLE</text>

  <line x1="243" y1="115" x2="292" y2="95" stroke="#0284c7" stroke-width="2" marker-end="url(#arr)"/>
  <line x1="243" y1="165" x2="292" y2="185" stroke="#0f172a" stroke-width="2"/>
  <text x="268" y="88" text-anchor="middle" fill="#0369a1" font-family="Consolas" font-size="8" font-weight="700">Slot 5</text>
  <text x="268" y="195" text-anchor="middle" fill="#0f172a" font-family="Consolas" font-size="8" font-weight="700">Slot 6</text>

  <rect x="294" y="48" width="228" height="96" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.5"/>
  <text x="306" y="67" fill="#0369a1" font-family="Segoe UI, Arial" font-size="10.5" font-weight="700">Slot 5: /WATCH000 (Photo Overlay)</text>
  <text x="306" y="85" fill="#0f172a" font-family="Consolas, monospace" font-size="8.5">/BGP_W000 (172x200 picker thumb)</text>
  <text x="306" y="100" fill="#0f172a" font-family="Consolas, monospace" font-size="8.5">/BGP_W001 (240x284 active dial)</text>
  <text x="306" y="116" fill="#475569" font-family="Segoe UI, Arial" font-size="8.5">Fixed stock HH:MM + HR/Steps layout</text>
  <text x="306" y="131" fill="#475569" font-family="Segoe UI, Arial" font-size="8.5">Preserves factory watchface Slots 1-4</text>

  <rect x="294" y="156" width="228" height="97" rx="6" fill="#ecfdf5" stroke="#16a34a" stroke-width="1.5"/>
  <text x="306" y="175" fill="#15803d" font-family="Segoe UI, Arial" font-size="10.5" font-weight="700">Slot 6: /WATCH129 (Custom .watch)</text>
  <text x="306" y="193" fill="#0f172a" font-family="Consolas, monospace" font-size="8.5">Full .sty Scene + .res Sprite Table</text>
  <text x="306" y="208" fill="#0f172a" font-family="Consolas, monospace" font-size="8.5">BFM1: Hands suppressed (12000,12000)</text>
  <text x="306" y="223" fill="#0f172a" font-family="Consolas, monospace" font-size="8.5">BFM2/3: Live hands (120,142) + 12x18</text>
  <text x="306" y="238" fill="#166534" font-family="Segoe UI, Arial" font-size="8.5">Dynamic custom slot; never overwrites S1-5</text>

  <rect x="538" y="48" width="204" height="205" rx="6" fill="#0f172a"/>
  <text x="640" y="69" text-anchor="middle" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="10.5" font-weight="700">VEE AC701N NOR FLASH (9 FILES)</text>
  <text x="550" y="91" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">KONE      4,058,592 B  0x1BEA</text>
  <text x="550" y="106" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">FONT      2,089,984 B  0x6E4D</text>
  <text x="550" y="121" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">SIDEBAR     250,288 B  0xAFC3</text>
  <text x="550" y="136" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">WATCH337    265,264 B  0x1145</text>
  <text x="550" y="151" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">WATCH308    221,632 B  0x035C</text>
  <text x="550" y="166" fill="#38bdf8" font-family="Consolas, monospace" font-size="8.5">WATCH000    180,752 B  0xDC75 (S5)</text>
  <text x="550" y="181" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">WATCH187    155,232 B  0x6324</text>
  <text x="550" y="196" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">WATCH189    150,816 B  0xE619</text>
  <text x="550" y="211" fill="#e2e8f0" font-family="Consolas, monospace" font-size="8.5">WATCH012    114,368 B  0xD096</text>
  <text x="550" y="234" fill="#94a3b8" font-family="Segoe UI, Arial" font-size="8.2">17 .sty RTOS Bindings: ZERO native</text>
  <text x="550" y="246" fill="#94a3b8" font-family="Segoe UI, Arial" font-size="8.2">mg/dL var -> BFM Server re-bake</text>
</svg>
<figcaption>Figure: VEE Model 5010 Slot 5 (/WATCH000) vs. Slot 6 (/WATCH129) Custom Dial Engine &amp; 9-File NOR Flash Layout</figcaption>
</figure>""",
    "CHARLIE_ISOLATION_TOPOLOGY": """<figure class="svg-figure">
<svg viewBox="0 0 760 220" width="100%" xmlns="http://www.w3.org/2000/svg" style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px;">
  <rect x="0" y="0" width="760" height="32" fill="#0f172a"/>
  <text x="16" y="21" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="12" font-weight="700">CHARLIE ISOLATION &amp; MULTI-USER TELEMETRY TOPOLOGY (PORT 8999 vs. IMMUTABLE BETA 8899)</text>
  <rect x="20" y="50" width="215" height="148" rx="6" fill="#ffffff" stroke="#64748b" stroke-width="1.5"/>
  <rect x="20" y="50" width="215" height="22" rx="5" fill="#334155"/>
  <text x="127" y="65" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="10" font-weight="700">PRODUCTION BETA (:8899)</text>
  <text x="32" y="90" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9">Branch: main / beta-1.0</text>
  <text x="32" y="106" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9">Directory: D:\veepoo</text>
  <text x="32" y="124" fill="#15803d" font-family="Consolas" font-size="8.5" font-weight="700">108/108 SHA-256 IMMUTABLE</text>
  <text x="32" y="142" fill="#475569" font-family="Segoe UI" font-size="8.5">Zero Charlie bleed; verified</text>
  <text x="32" y="156" fill="#475569" font-family="Segoe UI" font-size="8.5">before &amp; after every Charlie commit</text>
  <text x="32" y="176" fill="#0369a1" font-family="Consolas" font-size="8">Remote: origin + github/main</text>

  <rect x="260" y="50" width="245" height="148" rx="6" fill="#f0f9ff" stroke="#0284c7" stroke-width="2"/>
  <rect x="260" y="50" width="245" height="22" rx="5" fill="#0284c7"/>
  <text x="382" y="65" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial" font-size="10" font-weight="700">CHARLIE R&amp;D (:8999 • charlie.00.01.0021)</text>
  <text x="272" y="90" fill="#0f172a" font-family="Segoe UI, Arial" font-size="9">Branch: charlie (D:\veepoo\Charlie)</text>
  <text x="272" y="106" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6">WS-1: Shape-50 Dial Engine + BFM1/2/3</text>
  <text x="272" y="121" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6">WS-2: H8 (5115) 0xA7 + Family Modes</text>
  <text x="272" y="136" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6">WS-3: 0xD4 Walk Mode (60/hr 1-min)</text>
  <text x="272" y="151" fill="#0f172a" font-family="Segoe UI, Arial" font-size="8.6">WS-4: 9-File ROM Dump &amp; 112p Manual</text>
  <text x="272" y="176" fill="#0369a1" font-family="Consolas" font-size="8">Remote: origin + github/charlie</text>

  <rect x="530" y="50" width="210" height="148" rx="6" fill="#ffffff" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="530" y="50" width="210" height="22" rx="5" fill="#0f172a"/>
  <text x="635" y="65" text-anchor="middle" fill="#38bdf8" font-family="Segoe UI, Arial" font-size="10" font-weight="700">MULTI-USER FAMILY ISOLATION</text>
  <text x="542" y="90" fill="#0f172a" font-family="Consolas" font-size="8.5">TRIAD: Watch + Cell + PC</text>
  <text x="542" y="107" fill="#0f172a" font-family="Consolas" font-size="8.5">WATCH_ONLY: Auto-sync Watch</text>
  <text x="542" y="124" fill="#0f172a" font-family="Consolas" font-size="8.5">PHONE_ONLY: Fitness Non-Diabetic</text>
  <text x="542" y="144" fill="#475569" font-family="Segoe UI" font-size="8.4">Pure Zero-Data Reality: zero fake</text>
  <text x="542" y="158" fill="#475569" font-family="Segoe UI" font-size="8.4">meals, meds, MRN, or sine data.</text>
  <text x="542" y="176" fill="#15803d" font-family="Consolas" font-size="8">6/6 strict_gate_charlie PASS</text>
</svg>
<figcaption>Figure: Isolated Charlie R&amp;D Workstation Architecture (Port 8999) vs. Immutable Beta Production (Port 8899)</figcaption>
</figure>""",
}


CHARLIE_SECTION_COMMON_MD = """
## Charlie R&D Release Update (`charlie.00.01.0021`)

Within the **BFM Biometric Function Monitor** (conceived and architected by **The Author**, Sole Pioneer, Inventor, System Architect, and Philosophical Leader; technology sponsor **Google Gemini AI**), the **Charlie R&D track** (`D:\\veepoo\\Charlie\\`, branch `charlie`, port `:8999`) operates with strict filesystem, database, and SHA-256 boundary isolation from Production Beta (`D:\\veepoo\\`, port `:8899`, `108/108` Beta immutability verified by `strict_gate_charlie.py`).

{{SVG:CHARLIE_SLOT_ARCHITECTURE}}

### Key Empirical Milestones in `charlie.00.01.0021`

| Subsystem | Verified Implementation in `charlie.00.01.0021` | Verification Evidence |
| :--- | :--- | :--- |
| **9-File VEE NOR Flash ROM Dump** | Extracted all 9 files over live WebBLE RCSP (`0000AE00`) from VEE Model 5010 (`240x284`, `W002`): `KONE` (`4,058,592 B`), `FONT` (`2,089,984 B`), `SIDEBAR` (`250,288 B`), and 6 stock dials (`WATCH000`, `WATCH012`, `WATCH187`, `WATCH189`, `WATCH308`, `WATCH337`). | 100% hardware CRC-16 match (`0x1BEA`, `0x6E4D`, `0xAFC3`, `0xDC75`, `0x1145`). |
| **Slot 5 vs. Slot 6 Dial Architecture** | Explicit separation between **Slot 5** (`/WATCH000` photo overlay via `/BGP_W000` `172x200` + `/BGP_W001` `240x284`) and **Slot 6** (`/WATCH129` standalone `.watch` binary replacing the dynamic custom slot without overwriting factory Slots 1–5). | Live WebBLE & PC Bleak (`upload_custom_watch`) verified on physical VEE watch. |
| **Official BFM Watchface Collection** | Seeded **`BFM1`** (`BFM1 Clinical Digital HH:MM:SS`, dual-layer analog hand suppression, `10,599 B`), **`BFM2`** (`Unified Chronometer Dark`, active hands `(120,142)` + live `HH:MM`/HR/Steps, `41,331 B`), and **`BFM3`** (`Unified Chronometer Inverted Clinical White`, `42,214 B`). | `7/7` outer CRCs + `85/85` `.res` CRCs + live SQLite hydration. |
| **Real-Time `mg/dL` Binding Proof** | Exhaustive parser audit of all 6 ROM `.sty` files proves only 17 native firmware variables exist (`ampm`, `bat`, `bat_pre`, `ble`, `btn_hr`, `btn_spt`, `cal`, `dist`, `heart`, `none`, `rtc`, `sprg`, `step`, `u_weath`, `wea_map`, `weather`, `week`). Zero native glucose variable exists in the closed Veepoo RTOS; therefore BFM pushes live glucose via sub-second re-bake + RCSP flash. | Deterministic `.sty` binary parse in [`watch_re_facts.json`](../research/watch_re_facts.json). |
| **Universal Watch, Family & Walk Mode** | Added `0xA7` Pkgs 1–5 analyzer for Model 5010 & `H8 (5115)` with strict `0xA1` RX ACK gating, Multi-User Family isolation (`TRIAD`, `WATCH_ONLY`, `PHONE_ONLY`), and `0xD4` 60/hr 1-minute Walk Mode ingestion. | `6/6` `strict_gate_charlie.py` + extended Playwright `0` console errors. |
| **112-Page Watchface Manual** | Authored comprehensive 112-page [`VEEPOO_Watchface_Development_Manual.pdf`](VEEPOO_Watchface_Development_Manual/VEEPOO_Watchface_Development_Manual.pdf) with 16 inline vector SVGs and Appendix A `BFM1` step-by-step build lab. | Verified PDF (`2.79 MB`, 112 pages). |

{{SVG:CHARLIE_ISOLATION_TOPOLOGY}}
"""


CHARLIE_SECTION_COMMON_HTML = f"""
{CHARLIE_START_MARKER}
<h2 class="chapter-break">Charlie R&amp;D Release Update (charlie.00.01.0021)</h2>
<p>
  Within the <strong>BFM Biometric Function Monitor</strong> (conceived and architected by <strong>The Author</strong>, Sole Pioneer, Inventor, System Architect, and Philosophical Leader; technology sponsor <strong>Google Gemini AI</strong>), the isolated <strong>Charlie R&amp;D track</strong> (<code>D:\\veepoo\\Charlie\\</code>, branch <code>charlie</code>, port <code>:8999</code>) extends hardware dial engineering, multi-vendor watch interoperability, and clinical workflow modularity while keeping Production Beta (<code>D:\\veepoo\\</code>, port <code>:8899</code>, <code>108/108</code> SHA-256 verified) 100% untouched.
</p>
{SVG_DIAGRAMS["CHARLIE_SLOT_ARCHITECTURE"]}
<table>
  <thead>
    <tr>
      <th>Charlie Subsystem</th>
      <th>Verified Implementation (<code>charlie.00.01.0021</code>)</th>
      <th>Verification Evidence</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>9-File VEE NOR Flash ROM Dump</strong></td>
      <td>Extracted all 9 NOR flash files over active WebBLE RCSP (<code>0000AE00</code>): <code>KONE</code> (<code>4,058,592 B</code>), <code>FONT</code> (<code>2,089,984 B</code>), <code>SIDEBAR</code> (<code>250,288 B</code>), and 6 stock dials (<code>WATCH000</code>, <code>WATCH012</code>, <code>WATCH187</code>, <code>WATCH189</code>, <code>WATCH308</code>, <code>WATCH337</code>).</td>
      <td>100% hardware CRC-16 match (<code>0x1BEA</code>, <code>0x6E4D</code>, <code>0xAFC3</code>, <code>0xDC75</code>, <code>0x1145</code>).</td>
    </tr>
    <tr>
      <td><strong>Slot 5 vs. Slot 6 Dial Architecture</strong></td>
      <td>Explicit targeting between <strong>Slot 5</strong> (<code>/WATCH000</code> photo overlay via <code>/BGP_W000</code> <code>172x200</code> + <code>/BGP_W001</code> <code>240x284</code>) and <strong>Slot 6</strong> (<code>/WATCH129</code> standalone <code>.watch</code> binary replacing the dynamic custom slot cleanly).</td>
      <td>Verified via active WebBLE &amp; PC Bleak (<code>upload_custom_watch</code>).</td>
    </tr>
    <tr>
      <td><strong>Official BFM Watchface Collection</strong></td>
      <td><strong><code>BFM1</code></strong> (Clinical Digital <code>HH:MM:SS</code>, dual-layer hand suppression, <code>10,599 B</code>), <strong><code>BFM2</code></strong> (Unified Chronometer Dark, active hands <code>(120,142)</code> + live <code>HH:MM</code>/HR/Steps, <code>41,331 B</code>), and <strong><code>BFM3</code></strong> (Inverted Clinical White, <code>42,214 B</code>).</td>
      <td><code>7/7</code> outer container CRCs + <code>85/85</code> <code>.res</code> CRCs verified.</td>
    </tr>
    <tr>
      <td><strong>Real-Time <code>mg/dL</code> Binding Proof</strong></td>
      <td>Exhaustive parse of all 6 ROM <code>.sty</code> files confirms only 17 native firmware variables exist (<code>ampm</code>, <code>bat</code>, <code>bat_pre</code>, <code>ble</code>, <code>btn_hr</code>, <code>btn_spt</code>, <code>cal</code>, <code>dist</code>, <code>heart</code>, <code>none</code>, <code>rtc</code>, <code>sprg</code>, <code>step</code>, <code>u_weath</code>, <code>wea_map</code>, <code>weather</code>, <code>week</code>). Closed Veepoo RTOS has zero native glucose binding; BFM updates <code>mg/dL</code> via re-bake + RCSP flash.</td>
      <td>Full Scene-Graph decode in <code>research/watch_re_facts.json</code>.</td>
    </tr>
    <tr>
      <td><strong>Universal 0xA7, Family Modes &amp; 0xD4 Walk</strong></td>
      <td>Decodes <code>0xA7</code> Pkgs 1&ndash;5 across Model 5010 &amp; <code>H8 (5115)</code> with strict <code>0xA1</code> RX ACK check; isolates <code>TRIAD</code>, <code>WATCH_ONLY</code>, and <code>PHONE_ONLY</code> family profiles; ingests <code>0xD4</code> 60/hr 1-min Walk Mode telemetry.</td>
      <td><code>6/6</code> <code>strict_gate_charlie.py</code> + Playwright <code>0</code> errors.</td>
    </tr>
    <tr>
      <td><strong>112-Page Watchface Manual</strong></td>
      <td>Complete 112-page <code>VEEPOO_Watchface_Development_Manual.pdf</code> covering container binary math, PackBits RLE, Shape-50 <code>240x284</code> canvas engineering, and Appendix A <code>BFM1</code> lab.</td>
      <td><code>docs/VEEPOO_Watchface_Development_Manual/</code> (112 pages).</td>
    </tr>
  </tbody>
</table>
{SVG_DIAGRAMS["CHARLIE_ISOLATION_TOPOLOGY"]}
{CHARLIE_END_MARKER}
"""


def _strip_box_art(text: str) -> str:
    text = LITERAL_BOX_LIST_RE.sub("(Unicode U+2500..U+257F box-drawing glyphs)", text)
    text = BOX_CHARS_RE.sub("-", text)
    return text


def _md_inline(text: str) -> str:
    # Preserve safe intentional inline HTML spans/tags used for clinical change tracking
    safe_tokens = []

    def _stash(m):
        idx = len(safe_tokens)
        safe_tokens.append(m.group(0))
        return f"\x03SAFE{idx}\x04"

    # Allow <span>, </span>, <s>, </s>, <del>, </del>, <br>, <br/>, <strong>, </strong>, <em>, </em>, <sup>, </sup>, <sub>, </sub>, &entities;
    text = re.sub(
        r"</?(?:span|s|del|br|strong|em|sup|sub)(?:\s+style=\"[^\"]*\")?\s*/?>",
        _stash,
        text,
        flags=re.I,
    )
    # Links [label](url)
    def _link_sub(m):
        idx = len(safe_tokens)
        lbl = html.escape(m.group(1), quote=False)
        href = html.escape(m.group(2), quote=True)
        safe_tokens.append(f"<a href=\"{href}\">{lbl}</a>")
        return f"\x03SAFE{idx}\x04"

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link_sub, text)
    # Code spans
    code_tokens = []

    def _code_sub(m):
        idx = len(code_tokens)
        code_tokens.append(f"<code>{html.escape(m.group(1), quote=False)}</code>")
        return f"\x01CODE{idx}\x02"

    text = re.sub(r"`([^`]+)`", _code_sub, text)
    # Escape remaining HTML safely, then restore HTML entities like &ge; &amp; &mdash;
    esc = html.escape(text, quote=False)
    esc = re.sub(r"&amp;([a-zA-Z0-9#]+;)", r"&\1", esc)
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", esc)
    esc = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", esc)

    for idx, tok in enumerate(code_tokens):
        esc = esc.replace(f"\x01CODE{idx}\x02", tok)
    for idx, tok in enumerate(safe_tokens):
        esc = esc.replace(f"\x03SAFE{idx}\x04", tok)
    return esc


def _md_to_html_fragment(md: str) -> str:
    lines = md.splitlines()
    out = []
    i = 0
    in_code = False
    code_lang = ""
    code_buf = []
    list_stack = []

    def _close_lists():
        while list_stack:
            out.append(f"</{list_stack.pop()}>")

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if in_code:
            if stripped.startswith("```"):
                if code_lang == "mermaid":
                    out.append(
                        f"<div class='callout-blue'><strong>Architecture Diagram Spec:</strong>"
                        f"<pre class='code-block'><code>{html.escape(chr(10).join(code_buf))}</code></pre></div>"
                    )
                else:
                    out.append(
                        f"<pre class='code-block'><code>{html.escape(chr(10).join(code_buf))}</code></pre>"
                    )
                in_code = False
                code_buf = []
            else:
                code_buf.append(line)
            i += 1
            continue

        if stripped.startswith("```"):
            _close_lists()
            in_code = True
            code_lang = stripped[3:].strip().lower()
            code_buf = []
            i += 1
            continue

        if stripped.startswith("<!--") and stripped.endswith("-->"):
            i += 1
            continue

        svg_m = re.match(r"^\{\{SVG:([A-Za-z0-9_]+)\}\}$", stripped)
        if svg_m:
            _close_lists()
            key = svg_m.group(1)
            out.append(SVG_DIAGRAMS.get(key, f"<p><em>[Vector Diagram: {html.escape(key)}]</em></p>"))
            i += 1
            continue

        if stripped == "---":
            _close_lists()
            out.append("<hr style='border:none;border-top:1px solid #cbd5e1;margin:12px 0;'/>")
            i += 1
            continue

        if stripped.startswith("# "):
            _close_lists()
            out.append(f"<h1 class='doc-title'>{_md_inline(stripped[2:])}</h1>")
            i += 1
            continue
        if stripped.startswith("## "):
            _close_lists()
            title = stripped[3:]
            cls = " class='chapter-break'" if title.startswith("Charlie R&D") else ""
            out.append(f"<h2{cls}>{_md_inline(title)}</h2>")
            i += 1
            continue
        if stripped.startswith("### "):
            _close_lists()
            out.append(f"<h3>{_md_inline(stripped[4:])}</h3>")
            i += 1
            continue
        if stripped.startswith("#### "):
            _close_lists()
            out.append(f"<h4>{_md_inline(stripped[5:])}</h4>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            _close_lists()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            tbl = [
                "<table><thead><tr>"
                + "".join(f"<th>{_md_inline(h)}</th>" for h in headers)
                + "</tr></thead><tbody>"
            ]
            for r in rows:
                tbl.append("<tr>" + "".join(f"<td>{_md_inline(c)}</td>" for c in r) + "</tr>")
            tbl.append("</tbody></table>")
            out.append("\n".join(tbl))
            continue

        if stripped.startswith("> "):
            _close_lists()
            bq_lines = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                bq_lines.append(lines[i].strip()[2:])
                i += 1
            joined = " ".join(bq_lines)
            cls = ""
            if joined.startswith("[!IMPORTANT]"):
                cls = " class='alert-important'"
                joined = joined.replace("[!IMPORTANT]", "<strong>IMPORTANT:</strong>", 1).strip()
            elif joined.startswith("[!WARNING]") or joined.startswith("[!CAUTION]"):
                cls = " class='alert-warning'"
                joined = re.sub(r"^\[!(WARNING|CAUTION)\]", r"<strong>\1:</strong>", joined).strip()
            elif joined.startswith("[!NOTE]"):
                joined = joined.replace("[!NOTE]", "<strong>NOTE:</strong>", 1).strip()
            out.append(f"<blockquote{cls}>{_md_inline(joined)}</blockquote>")
            continue

        ul_m = re.match(r"^[-*]\s+(.+)$", stripped)
        if ul_m:
            if not list_stack or list_stack[-1] != "ul":
                _close_lists()
                out.append("<ul>")
                list_stack.append("ul")
            out.append(f"<li>{_md_inline(ul_m.group(1))}</li>")
            i += 1
            continue

        ol_m = re.match(r"^\d+\.\s+(.+)$", stripped)
        if ol_m:
            if not list_stack or list_stack[-1] != "ol":
                _close_lists()
                out.append("<ol>")
                list_stack.append("ol")
            out.append(f"<li>{_md_inline(ol_m.group(1))}</li>")
            i += 1
            continue

        if not stripped:
            _close_lists()
            i += 1
            continue

        _close_lists()
        out.append(f"<p>{_md_inline(stripped)}</p>")
        i += 1

    _close_lists()
    return "\n".join(out)


def _upsert_charlie_md(md_path: pathlib.Path, extra_md: str = "", ensure_p1_bfm: bool = True) -> str:
    txt = md_path.read_text(encoding="utf-8")
    txt = _strip_box_art(txt)

    if ensure_p1_bfm:
        # Ensure Paragraph 1 introduces BFM Biometric Function Monitor if absent near top
        head_chunk = txt[:1000]
        if "BFM Biometric Function Monitor" not in head_chunk:
            lines = txt.splitlines()
            out_lines = []
            inserted = False
            for line in lines:
                out_lines.append(line)
                if not inserted and line.startswith("# "):
                    out_lines.append("")
                    out_lines.append(
                        "> **Platform Nomenclature & Attribution:** **BFM Biometric Function Monitor** (`JVEEPOO` — Charlie R&D `charlie.00.01.0021`), conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), powered by **Google Gemini AI**."
                    )
                    inserted = True
            txt = "\n".join(out_lines)

    block = f"{CHARLIE_START_MARKER}\n{CHARLIE_SECTION_COMMON_MD.strip()}\n"
    if extra_md.strip():
        block += f"\n{extra_md.strip()}\n"
    block += f"{CHARLIE_END_MARKER}\n"

    pat = re.compile(re.escape(CHARLIE_START_MARKER) + r".*?" + re.escape(CHARLIE_END_MARKER) + r"\n?", re.S)
    if pat.search(txt):
        txt = pat.sub(block, txt)
    else:
        txt = txt.rstrip() + "\n\n---\n\n" + block

    if BOX_CHARS_RE.search(txt):
        raise ValueError(f"Box-art char remained in {md_path}")
    md_path.write_text(txt, encoding="utf-8")
    return txt


def _render_md_to_gold_html(md_text: str, doc_title: str, doc_code: str, out_html: pathlib.Path):
    body_html = _md_to_html_fragment(md_text)
    banner = (
        f"<div class='doc-banner'>"
        f"<div class='kicker'>{html.escape(doc_code)} &bull; CHARLIE R&amp;D RELEASE charlie.00.01.0021</div>"
        f"<div style='font-size:13.5pt;font-weight:800;line-height:1.2;'>{html.escape(doc_title)}</div>"
        f"<div class='banner-meta'>BFM Biometric Function Monitor &bull; The Author (Sole Pioneer, Inventor, System Architect) &bull; Technology Sponsor: Google Gemini AI</div>"
        f"</div>"
    )
    full_html = (
        "<!DOCTYPE html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "  <meta charset=\"utf-8\"/>\n"
        f"  <title>{html.escape(doc_title)} — BFM Biometric Function Monitor (Charlie)</title>\n"
        f"  <style>\n{GOLD_STANDARD_CSS}\n  </style>\n"
        "</head>\n"
        "<body>\n"
        f"{banner}\n"
        f"{body_html}\n"
        "</body>\n"
        "</html>\n"
    )
    if BOX_CHARS_RE.search(full_html):
        raise ValueError(f"Box-art char detected in generated HTML {out_html}")
    out_html.write_text(full_html, encoding="utf-8")


def _update_group_b_html(html_path: pathlib.Path, fix_cmo_imgs: bool = False, ensure_p1_bfm: bool = False):
    raw = html_path.read_text(encoding="utf-8")
    raw = _strip_box_art(raw)

    if fix_cmo_imgs:
        raw = raw.replace('src="../images/', 'src="../presentation/images/')

    # Update stale beta.00.01.0090 release ribbons non-destructively to show charlie.00.01.0021
    raw = raw.replace(
        "BETA.00.01.0090</span>",
        "<span class=\"old-strike\">BETA.00.01.0090</span> &rarr; CHARLIE.00.01.0021</span>",
    )
    raw = raw.replace(
        "Version 2.5.0 (Clinical Release)",
        "<s style=\"color:#64748b;\">v2.5.0</s> &rarr; <strong style=\"color:#0284c7;\">charlie.00.01.0021</strong>",
    )

    if ensure_p1_bfm and "BFM Biometric Function Monitor" not in raw[:3200]:
        raw = raw.replace(
            "<h2>1. Wireless Architecture",
            "<blockquote class='callout-blue'><strong>System Scope &amp; Attribution:</strong> The <strong>BFM Biometric Function Monitor</strong> (<code>JVEEPOO</code>, Charlie R&amp;D <code>charlie.00.01.0021</code>), conceived by <strong>The Author</strong> (Sole Pioneer, Inventor, System Architect, and Philosophical Leader) with Corporate &amp; Technology Sponsor <strong>Google Gemini AI</strong>, documents the BLE GATT and RCSP hardware interfaces defined below.</blockquote>\n  <h2>1. Wireless Architecture",
            1,
        )

    # Inject Gold-Standard CSS override block cleanly before </style>
    css_pat = re.compile(re.escape(GOLD_CSS_START) + r".*?" + re.escape(GOLD_CSS_END), re.S)
    css_block = f"{GOLD_CSS_START}\n{GOLD_STANDARD_CSS}\n{GOLD_CSS_END}"
    if css_pat.search(raw):
        raw = css_pat.sub(css_block, raw)
    else:
        raw = raw.replace("</style>", f"\n{css_block}\n  </style>", 1)

    # Upsert Charlie R&D section cleanly before </body>
    ch_pat = re.compile(re.escape(CHARLIE_START_MARKER) + r".*?" + re.escape(CHARLIE_END_MARKER) + r"\n?", re.S)
    if ch_pat.search(raw):
        raw = ch_pat.sub(CHARLIE_SECTION_COMMON_HTML + "\n", raw)
    else:
        raw = raw.replace("</body>", f"\n{CHARLIE_SECTION_COMMON_HTML}\n</body>", 1)

    if BOX_CHARS_RE.search(raw):
        raise ValueError(f"Box-art char detected in {html_path}")
    html_path.write_text(raw, encoding="utf-8")


def _extract_html_to_companion_md(html_path: pathlib.Path, md_path: pathlib.Path, title: str):
    txt = html_path.read_text(encoding="utf-8")
    h2s = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h2[^>]*>(.*?)</h2>", txt, re.S)]
    h1s = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h1[^>]*>(.*?)</h1>", txt, re.S)]
    toc = "\n".join(f"- {h}" for h in (h1s + h2s) if h)
    md = (
        f"# {title}\n\n"
        "The **BFM Biometric Function Monitor** (`JVEEPOO`, Charlie R&D `charlie.00.01.0021`) — conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), technology sponsor **Google Gemini AI**.\n\n"
        f"> **Authoritative Edition:** Full visual, tabular, and diagrammed specification is published in [`{html_path.name}`]({html_path.name}) and [`{html_path.stem}.pdf`]({html_path.stem}.pdf).\n\n"
        "## Document Outline & Section Index\n\n"
        f"{toc}\n\n---\n\n{CHARLIE_START_MARKER}\n{CHARLIE_SECTION_COMMON_MD.strip()}\n{CHARLIE_END_MARKER}\n"
    )
    md = _strip_box_art(md)
    md_path.write_text(md, encoding="utf-8")


def main():
    group_a = [
        (DOCS_DIR / "bfm_diabetes_beta1_functional_specification.md", "BFM Diabetes Functional Specification (Charlie)", "FS-CHARLIE-0021", ""),
        (DOCS_DIR / "bfm_diabetes_beta_requirements_specification.md", "BFM Diabetes Requirements & Architectural Specification", "REQ-CHARLIE-0021", ""),
        (DOCS_DIR / "bfm_beta1_master_test_plan.md", "BFM Master Verification & Validation Test Plan", "MTP-CHARLIE-0021", ""),
        (DOCS_DIR / "clinical_glucose_study_and_a1c_analysis.md", "Clinical Optical PPG Glucose vs. Lab HbA1c Study", "CLINICAL-STUDY-0021", ""),
        (DOCS_DIR / "glucose_watches.md", "Glucose Watches & PPG Wearable Market Intelligence (2001–2026)", "MARKET-INTEL-0021", ""),
        (DOCS_DIR / "GOOGLE_LEADERSHIP_PRIMER.md", "Executive Leadership Primer: BFM Console (Powered by Gemini)", "EXEC-PRIMER-0021", ""),
        (DOCS_DIR / "standalone_htm_cross_platform_architecture_proposal.md", "Standalone Single-File .HTM Cross-Platform Architecture", "ARCH-HTM-0021", ""),
        (RESEARCH_DIR / "watch_re_report.md", "VEEPOO Model 5010 Watch Reverse Engineering Report", "WATCH-RE-0021", ""),
    ]

    for md_path, doc_title, doc_code, extra in group_a:
        md_txt = _upsert_charlie_md(md_path, extra_md=extra, ensure_p1_bfm=True)
        out_html = md_path.with_suffix(".html")
        _render_md_to_gold_html(md_txt, doc_title, doc_code, out_html)
        print(f"[GROUP A OK] {md_path.name} -> {out_html.name}")

    # Group B: preserve full rich HTML content, upgrade with Gold-Standard theme + Charlie sections + verified image paths
    _update_group_b_html(DOCS_DIR / "BFM_RUNTIME_EXECUTION_MANUAL.html", fix_cmo_imgs=False, ensure_p1_bfm=False)
    _upsert_charlie_md(DOCS_DIR / "BFM_RUNTIME_EXECUTION_MANUAL.md", ensure_p1_bfm=True)
    print("[GROUP B OK] BFM_RUNTIME_EXECUTION_MANUAL.html + .md")

    _update_group_b_html(DOCS_DIR / "cmo_spec.html", fix_cmo_imgs=True, ensure_p1_bfm=False)
    _extract_html_to_companion_md(
        DOCS_DIR / "cmo_spec.html",
        DOCS_DIR / "cmo_spec.md",
        "BFM Clinical Metrology Monograph & Physician Reporting Guide",
    )
    print("[GROUP B OK] cmo_spec.html + .md")

    _update_group_b_html(DOCS_DIR / "VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html", fix_cmo_imgs=False, ensure_p1_bfm=False)
    _extract_html_to_companion_md(
        DOCS_DIR / "VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html",
        DOCS_DIR / "VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.md",
        "VEEPOO Model 5010 Biosensing Architecture & Clinical Telemetry",
    )
    print("[GROUP B OK] VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html + .md")

    _update_group_b_html(DOCS_DIR / "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html", fix_cmo_imgs=False, ensure_p1_bfm=True)
    _extract_html_to_companion_md(
        DOCS_DIR / "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html",
        DOCS_DIR / "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.md",
        "Veepoo & FITAOS BLE Protocol Specification & Hardware Telemetry Reference",
    )
    print("[GROUP B OK] VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html + .md")


if __name__ == "__main__":
    main()
