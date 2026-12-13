# BFM Biometric Function Monitor: Master Test Plan
## Build Under Test: ~~`beta.00.01.0057`~~ <span style="color:#0284c7;font-weight:700;">`beta.00.01.0090` (`BFM-Cell v0.1.90`)</span> • Six Sigma & SEI-CMMI Level 5 Quality Assurance
**System Architecture:** BFM Biometric Function Monitor (`BFM.HTM` & `BFM_Launcher.exe`) • Desktop Console & Home Wi-Fi Companion Portal (`cell.html`)  
**Document Classification:** Enterprise Quality Management & Human-Centric Testing Protocol  
**Pioneer, Inventor & Philosophical Leader:** The Author (Creator, Chief Architect, and Inventor)  
**Collaboratorship Status:** Independent Open-Source Beta (No current collaborators; actively seeking collaboratorship from Model 5010 / Model 5010, PPG watch vendors, and Local AI Nutrition Estimator)  

---

### 1. Prime Philosophy & Human-Centric Mission Charter

The foundational goal of testing the **BFM Biometric Function Monitor** (Console Powered By Gemini) is to **ensure that the system creates demonstrable, daily success for users and their attending doctors in managing diabetes, diet, and physical activity**.

#### Core Testing Principles:
1. **Beyond Six Sigma & CMMI Level 5**: While mathematical Six Sigma (<= 3.4 Defects Per Million Opportunities) and SEI-CMMI Level 5 process rigor are strictly enforced, they are insufficient on their own. The true measure of quality is **Human-Centric Success**:
   * **User Success**: The user genuinely likes BFM, understands their circadian glycemic curves, relies on it daily, and achieves stable glucose control.
   * **Doctor Success**: The user's physicians trust the high-density ambulatory data, review the generated Epic FHIR R4 reports, and actively utilize BFM telemetry in clinical consultations.
2. **"We The People" Advocacy**: Every test procedure validates that Local AI Nutrition Estimator functions as a compassionate, transparent, and sovereign health advocate for everyday people.
3. **Total Quality Management (TQM) & Closed-Loop Engineering**: Real-world field test findings feed directly into root cause analysis, permanently resolving defect patterns before subsequent releases.
4. **Pure Zero-Data Reality Principle**: In clinical medical software, mock data is hazardous. If data does not exist, the test asserts that charts and gauges display **0**, journals display empty notices, and patient identifiers remain blank until configured.

---

### 2. Two-Pass Testing Methodology

Testing is executed in two strictly decoupled phases:

| Testing Tier | Verification Method | Execution Environment | Tools & Harnesses | Pass / Fail Criteria |
| :--- | :--- | :--- | :--- | :--- |
| **Pass 1: Gemini Automated Validation** | Headless automated compilation, AST parsing, schema checks, presentation audit, and REST dispatch | Local Server (`127.0.0.1:8899`) | `audit_zero_defect.py` (`21/21`)<br>~~`strict_gate_v2.py` (`19/19`)~~ <span style="color:#0284c7;font-weight:700;">`strict_gate_v2.py` (`26/26`)</span><br>`test_beta1_e2e.py` (`10/10`)<br><span style="color:#0284c7;font-weight:700;">`verify_gui_3tools.py` (`3/3`)</span><br>~~`tools/audit_presentation_full.py` (`87/87`)~~ <span style="color:#0284c7;font-weight:700;">`tools/audit_presentation_full.py` (`90/90`)</span> | 100% Pass (0 errors, 0 warnings, 0 defects, 0 OPEN CLEBUGGER items) |
| **Pass 2: Human-in-the-Loop Validation** | Human operator manual UI/UX execution via `BFM_Launcher.exe` or double-clicking `BFM.HTM` | Windows 11 Desktop + Chrome/Edge | Windows Explorer<br>`BFM.HTM` / `BFM_Launcher.exe`<br>`D:\CLEBUGGER\bugs.db` | All 14 tabs nominal; 0 blocking defects; user approves UX |

#### Cross-Platform Test Matrix (Windows Verified; Linux BT Unsupported)

`BFM.HTM` UI rendering is OS-agnostic HTML5/CSS/JS, and `w11_htm_app/server.py` runs across desktop Python (`if sys.platform != "win32"` guards Windows-only calls), **but Bluetooth hardware sync is currently verified only on Windows 10/11**. **Bluetooth does NOT work on Linux** (unsupported). **We are seeking volunteer developers with Type 2 Diabetes to test macOS compatibility.**

| Platform | `BFM.HTM` UI & Watch BLE | `w11_htm_app/server.py` (SQLite + Cell LAN + BLE) | Notes / Requirements |
| :--- | :--- | :--- | :--- |
| **macOS** | **Unverified** (Chrome / Edge / Brave — Volunteer Testers Wanted) | **Experimental** (`python3 w11_htm_app/server.py`) | **Safari & Firefox lack Web Bluetooth** — requires Chrome/Edge and macOS Bluetooth permission prompt; untested on real macOS hardware. |
| **Linux** | **UI Only — Bluetooth NOT Supported on Linux** | **Unsupported for BLE (BT Does Not Work on Linux)** | Linux Chrome Web Bluetooth and Bleak/BlueZ watch sync fail in practice; use **Windows 10/11** for hardware watch telemetry. |
| **Windows-Only Pieces** | None in `BFM.HTM` | Shortcut button route only (`server.py` PowerShell shortcut endpoint) | `BFM_Launcher.exe` and `BFM_Installer.exe` are Windows desktop conveniences. |

---

### 3. Pass 1: Gemini Automated Pre-Flight Suite

Before any human testing begins, the automated suite must certify the build with zero defects:

1. **Check 1: Zero Defect Visual Cleanliness & Runtime Parity (`audit_zero_defect.py` — 21 Checks)**:
   * Evaluates documentation, presentations, `BFM.HTM`, `cell.html`, and `server.py` across 21 automated checks.
   * Asserts 0 broken image links, 0 fragile SVG embeds, 0 LaTeX math tokens, 0 ASCII box-art, 0 raw flowcharts, `file:///` parity, and pure zero-data compliance.
2. **Check 2: Nineteen-Point Six Sigma Pre-Commit Gate (`strict_gate_v2.py` — 19 Checks)**:
   * Bit-for-bit SHA-256 parity between root `BFM.HTM`, `index.html`, and `w11_htm_app/index.html`.
   * HTML DOM tag balance (Opens == Closes == `1,957`, Diff == `0`) across all 14 direct-child `<main>` tabs.
   * JavaScript AST compilation via Node.js `--check` and Python AST bytecode compilation (`server.py`).
   * SQLite deduplication & confectionery safety truth tables, zero monetary cost residue, and multi-tenant 3-way triad schema integrity.
   * Fail-closed CLEBUGGER synchronization (`tools/sync_clebugger.py --check`, `0 OPEN` across all tagged Beta builds).
3. **Check 3: Dual-Origin & Telemetry E2E Suite (`test_beta1_e2e.py` — 10 Checks)**:
   * Validates dynamic endpoint resolution (`window.location.protocol === 'file:' ? 'http://127.0.0.1:8899' : ''`), Bleak arbitration (`/api/browser_active`), and zero cross-tenant pollution.
4. **Check 4: Full 87-Slide Presentation Audit (`tools/audit_presentation_full.py`)**:
   * Verifies every slide (`01`–`87`) across `presentation/`, `presentation/slides/`, and `slides/` in strict Tab 01 (`01-FULL SCAN`) -> Tab 02 (`02-METABOLIC`) -> Tab 03 (`03-MEAL PLANNER`) -> ... -> Tab 14 order, all live PNG/JPG screenshots (`> 15 KB`), Slide 02 360-degree closed-loop graphic, Slide 03 90-day sampling SVG, Slide 05 collector-to-PC topology, Slide 06 Model 5010 watch & LED/metal sensors diagram, Slide 07 5-specialist team view, Slide 08 information-loss math graphic, Slide 25 animated 3D fly-through JPEGs, Slides 27–29 voice-synced smooth scrolling (`bfm_t04_tall_full_panorama.png`), Slide 30 unified 2D Watch Off-Wrist blue outage bands (`bfm_t04_watch_off_wrist.png`), Slide 37 live synced MET/BloodComp/Breath (`bfm_t04_met_bloodcomp_live.png`), screen-matched Tabs 05–06, Mind the Gap Slide 87, single Aussie female MP3 narrations, zero programmer jargon, and clinical measurement truth.

---

### 4. Pass 2: Human Manual Test Protocol (Step-by-Step)

The human tester executes the following sequential protocol, beginning by locating the single-file entry point:

#### Step 1: Launch via `BFM.HTM` & Origin Verification
1. Navigate to `D:\Model 5010` in Windows Explorer.
2. Locate the file **`BFM.HTM`** and double-click it.
3. Verify the browser launches under `file:///D:/Model 5010/BFM.HTM` and loads without script errors or broken layouts.

#### Step 2: Critical Clinical Notice & Terms Acceptance (Startup Modal)
1. Verify `#modalLegalStartup` appears on first boot, blocking workspace interaction.
2. Verify clinical notice: Non-invasive PPG trend monitor only; personal self-help biofeedback tool.
3. Verify Terms Version displays **`BFM-BETA1-2026`**.
4. Click **"✓ I ACCEPT AND UNDERSTAND ALL CLINICAL NOTICES"**.
5. Verify modal dismisses smoothly, sets `bfm_legal_accepted` in `localStorage`, and commits audit record to database.

#### Step 3: Luminous Clinical Visual Aesthetic Verification
1. Verify application boots **by default into Light Theme** (High-Contrast Luminous Clinical Standard).
2. Canvas background is clean luminous slate (`#f8fafc`); cards are crisp white (`#ffffff`) with subtle 1px borders (`#cbd5e1`).
3. Primary telemetry accents render in clinical ice-blue (`#0284c7`), cobalt (`#1d4ed8`), and cyan (`#06b6d4`).
4. Zero 1990s clunky pill bars; high-contrast medical cards with monospaced tabular numerals.

#### Step 4: Header Strip & Comm Link Status Check
1. Verify top header bar displays **single consolidated battery & Bluetooth monitor** in the status ribbon.
2. Verify smaller duplicate battery and BT icons have been completely removed from the top strip.
3. Verify Comm Link State ribbon displays **`Connected`** (in luminous emerald) when watch sensor is linked, never displaying `STANDBY`.

#### Step 5: Pure Zero-Data Reality Baseline Check
1. Before watch scan, verify all telemetry tiles (`tile360Glucose`, `tile360Bp`, `tile360Spo2`, `tile360Temp`, `tile360HrHrv`) display **`0`** or **`--`** with `(NO DATA)` notice.
2. Verify 24-hour diurnal charts plot **0** across all intervals, and all future hours beyond current wall-clock time are set strictly to 0 or null.
3. Verify Chronological Nutrition & Meal Journal displays: `[NO NUTRITION LOGGED — JOURNAL EMPTY]`.
4. Verify Medication Management table displays: `[NO ACTIVE MEDICATIONS RECORDED]`.
5. Verify Patient Chart Number / MRN field displays: `[UNASSIGNED]`. Zero synthetic MRN strings.

#### Step 6: Watch Connection, `0xDF`/`0x88`/`0xE0`/`0xB8` Scan & Real-Time Ingestion
1. Click **`⚡ SYNC WATCH NOW`** on the status ribbon (or run tab switch / button press active hardware harvest).
2. Watch sensor links via Web Bluetooth; `0xDF` OriginV3 244B MTU 5-min history, `0x88` Core/Skin temperature history (`00:00–23:59`), and `0xE0` 24h Sleep + daytime naps ingest automatically.
3. Verify `0xB8` Page-0 `READ` guard preserves user **12-hour vs 24-hour** clock format across all Reports charts and **2,000** step goal parity (`0xA3`).
4. Verify **13-Channel 3D Multi** and **13-Lane Tall Chart** display identical signals (`CH 01` Glucose through `CH 13` Medications Rx), blue off-wrist exclusion bands during charging/shower, and event overlays (`GLUT4 marker`, `Carbs marker`, `+oz` Fluid, `Rx marker`).

#### Step 7: HBand 2.0 Sensor Equivalence & Model 5010 Dial Boundary
1. Verify continuous optical glucose, blood pressure, resting heart rate, genuine **`8,859`-epoch R-R Lorenz Poincaré**, SpO2, Core/Skin Temperature, and METs.
2. Verify **raw ECG rhythm strip canvas** (25 mm/sec sweep, PR/QT intervals) and **multi-stage sleep architecture hypnogram** (`Deep`, `REM`, `Light`, `Awake` + daytime naps).
3. In `11-WATCH`, verify Model 5010 non-writable dial hardware correctly hides dial-overwrite UI below `#boxDialOverwriteExp`.

#### Step 8: Meal Planner, Exact Estimation & Hydration Commitment (`03-MEAL PLANNER`)
1. Navigate to **`03-MEAL PLANNER`** (`pageDietTrades`).
2. Enter: *"Taco Time Northwest: Fiesta Platter, seasoned beef, sour cream, and 32 oz diet soda"*.
3. Click **`ESTIMATE NUTRITION (GEMINI)`** and verify exact published facts: **520 kcal, 33g net carbs, 28g protein, 28g fat, 32 oz fluid**, with zero monetary price strings.
4. Click **`🚀 CONSUME NOW (LOG TO MEAL LOG)`** and verify total calories, net carbs, and daily hydration (`fl oz`, e.g., `80.0 fl oz`) update immediately on Charts (`CH 11` & `CH 12`).

#### Step 9: Android `BFM-Cell.apk` QR Installation, Offline Field Mode, HDYF & 3-State Med Toggle (`Cell PASS`)
1. Open **`10-CONFIG`** on the Windows 11 BFM Server, confirm no `BFM Mobile Cell Gateway.lnk` exists in Windows 11 Start Menu Programs, click **`+ ADD CELL`**, and scan the QR code (`/api/qrcode/cell` -> `http://<PC-IP>:8899/install/cell`) using Android Camera / Android Camera QR Scanner.
2. Verify `/install/cell` automatically downloads **`BFM-Cell.apk`** (`com.bfm.cell`, `41829` bytes, zero Bluetooth permissions) into Android **Downloads**; tap **Open -> Install -> Open**, then close Chrome and launch **BFM Cell** solely from the phone Home Screen icon.
3. Verify installed app startup: **`#pwaInstallBanner` is hidden**, top-right status pill displays green **`CONNECTED TO BFM SERVER`** (tap-to-edit server IP works), and **`10-CONFIG`** roster automatically shows **`Cell 1 | Android BFM Cell App | ESN-9482-A01 | ACTIVE`**.
4. Tap `#btnCellDailyMed`: verify **light blue** (`MEDS: NOT TAKEN YET`) -> 1st press transitions to **mid blue** (`MORNING MEDS TAKEN`) -> 2nd press transitions to **green** (`MORNING & DINNER MEDS TAKEN`), syncing cleanly via `/api/meds/daily_status` and auto-resetting at `00:01`.
5. Submit a test meal / HDYF feeling note while disconnected from home Wi-Fi (status pill displays **`FIELD MODE (SAVING LOCALLY)`**), reconnect home Wi-Fi, and verify automatic upload into `w11_htm_app/telemetry.db` (`feeling_entries` & meal intake timeline) with zero data loss.

#### Real-Device Android Result: **`PASS` (`beta.00.01.0068` — `Cell 1 ACTIVE`, Morning Med Synced `09:22 AM`)**

#### Step 10: Single Consolidated EHR Data Export & USB Backup (`13-EXPORT`)
1. Navigate to **`13-EXPORT`** (`pageExport`).
2. Verify all export triggers (Epic FHIR R4 JSON, LOINC CSV, SQLite snapshot, deduplicated USB backup) are centralized in `13-EXPORT` without scattered buttons across other tabs.
3. Click **`1-CLICK GENERATE EPIC FHIR R4 JSON`** and verify HL7 FHIR R4 validation with zero synthetic MRNs.

---

### 5. Defect Logging & CLEBUGGER Synchronization (`D:\CLEBUGGER\bugs.db`)

Every anomaly, UI defect, or change request discovered during testing is persisted in **`D:\CLEBUGGER\bugs.db`** (`JModel 5010` project) and audited by **`tools/sync_clebugger.py`**:

* **Canonical CLI Gate**: `python tools/sync_clebugger.py --check` (enforced by `strict_gate_v2.py` Check 12/13).
* **Defect Classification**:
  - **Sev 0 / Sev 1 (Critical Safety / Data Loss)**: Fake mock data leaks, missing sensor bands (`0xDF`/`0x88`/`0xE0`), 12h clock overwrites, or failed GATT transport.
  - **Sev 2 (Functional / Visual Anomaly)**: Chart desync between 3D Multi and Tall Chart, theme clipping, incorrect nutrition calculation.
  - **Sev 3 (Cosmetic / Usability)**: Button alignment, label wording, layout padding.
* **Zero-Open Certification**: Build release requires **`0 OPEN`** unresolved defects in `D:\CLEBUGGER\bugs.db` (`CLE-001`–`CLE-112` + all Beta builds resolved).

---

### 6. Human-Centric Success Verification Form

| Human Success Criterion | Operational Verification | Result (Pass / Fail) |
| :--- | :--- | :--- |
| **User Joy & Usability** | Did the user find the High-Contrast Clinical UI elegant, intuitive, and easy to read? | Evaluated in Pass 2 |
| **Zero Data Panic** | Did the user experience complete trust in the data (zero fake meds, zero fake meals, zero fake MRN)? | Evaluated in Pass 2 |
| **Nutritional Confidence** | Did the Meal Planner return exact, reliable nutritional estimates without price clutter? | Evaluated in Pass 2 |
| **Physiological Insight** | Did the watch scan immediately update the Metabolic console with real-time biometric readings? | Evaluated in Pass 2 |
| **Holistic Expression** | Did the HDYF portal accurately capture subjective pain, discomfort, and feelings onto the timeline? | Evaluated in Pass 2 |
| **Physician Trust** | Can the attending doctor open Bay 05, download the Epic FHIR R4 bundle, and review clean LOINC telemetry? | Evaluated in Pass 2 |

---

### <span style="color:#0284c7;font-weight:700;">7. Beta 0.1.85–0.1.90 Verification Addendum (Playwright + Six Sigma Gates)</span>

1. <span style="color:#0284c7;font-weight:700;">**Check 26 (`strict_gate_v2.py`) — Pantry & Estimator Zero-Hijack Gate (`0087–0088`)**: Verifies all 22 `popular_meals` rows in `telemetry.db` match grounded USDA/OFF nutrition, guards against synthetic meal-name hijacks, and validates trailing-oz shared decomposition (`green beans and corn 3 oz` -> `466 kcal, 34.7g net carbs`) plus exact `28.3495g/oz` scaling.</span>
2. <span style="color:#0284c7;font-weight:700;">**Multi-Modal Daytime Nap & Real CH 13 Rx Gate (`0089`)**: Verifies `_detect_biometric_daytime_naps()` captures quiescent daytime naps (`15:15–16:10`, cyan `NAP` pill on CH 08), `#cardDailyMedIntakeLog` renders above side-by-side Morning/Evening intake windows on `09-MEDICATION`, and CH 13 displays verified `daily_med_adherence` timestamps without synthetic `MED CHANGE` blocks.</span>
3. <span style="color:#0284c7;font-weight:700;">**Live 12-Channel `11-WATCH` & Scrollable `12-DATA LOG` Playwright Gate (`0089–0090`)**: Verifies `11-WATCH` eliminates static `88% • 4.12V` and `-- (Awaiting Sync)` placeholders by hydrating live SQLite watch channels (`12/12` synced including `MODEL_5010` ECG & BIA) and live battery %, active pill contrast stays `#0284c7` / `#ffffff` on hover, and `12-DATA LOG` `#diagLog` scrolls cleanly at `min-height: 480px`.</span>

---

### <span style="color:#0066cc;font-weight:700;">8. Charlie R&D Verification Addendum (`charlie.00.01.0001` — Local Branch `charlie`, Port `8999`)</span>

1. <span style="color:#0066cc;font-weight:700;">**Beta Immutability SHA-256 Gate (`strict_gate_charlie.py`)**: Verifies all `108` entries in `Charlie/beta_immutability_manifest.json` match `100%` and production `:8899` remains untouched while Charlie `:8999` serves concurrently.</span>
2. <span style="color:#0066cc;font-weight:700;">**BFM Server Shape-50 Dial Library & Direct BLE Verification**: Validates `jieli_dial_engine.py` Shape-50 catalog (`165` dials), `240x284` + `172x200` `bgp_w000` custom dial storage/deletion, PC Bleak RCSP prober (`0000AE00`/`AE01`/`AE02`), rejection of Cell dial upload (`queue_for_cell` -> HTTP `400`), and pure data-collector `BFM-Cell.apk` (`0` Bluetooth permissions, `0` JieLi `.so` libs, v2/v3 `apksigner verify`).</span>
3. <span style="color:#0066cc;font-weight:700;">**Universal `0xA7`/`0xA1` Watch Analysis & Family Isolation**: Verifies `POST /api/watches/analyze` across Model `5010` and `H8` (`Model 5115`), strict `0xA1` RX ACK timeout guard, `user_uid` isolation across meals/meds/feelings/vitals, and `PHONE_ONLY` / `WATCH_ONLY` / `FITNESS_NON_DIABETIC` modes.</span>
4. <span style="color:#0066cc;font-weight:700;">**Exercise / Walk Mode (`0xD3`/`0xD4`) & `HOUR EXPAND` Overlay**: Verifies 60 samples/hr (`1 sample/min`) `0xD4` block ingest (`POST /api/workouts/ingest`) and minute-level sample return inside `/api/telemetry/timeline/hour`.</span>

---

<!-- CHARLIE_0021_SECTION_START -->
## Charlie R&D Milestone Archive (`charlie.00.01.0021`)

Within the **BFM Biometric Function Monitor** (conceived and architected by **The Author**, Sole Pioneer, Inventor, System Architect, and Philosophical Leader; independent open-source tooling), the **Charlie R&D track** (`D:\Model 5010\Charlie\`, branch `charlie`, port `:8999`) operates with strict filesystem, database, and SHA-256 boundary isolation from Production Beta (`D:\Model 5010\`, port `:8899`, `108/108` Beta immutability verified by `strict_gate_charlie.py`).

{{SVG:CHARLIE_SLOT_ARCHITECTURE}}

### Key Empirical Milestones in `charlie.00.01.0021`

| Subsystem | Verified Implementation in `charlie.00.01.0021` | Verification Evidence |
| :--- | :--- | :--- |
| **9-File VEE NOR Flash ROM Dump** | Extracted all 9 files over live WebBLE RCSP (`0000AE00`) from VEE Model 5010 (`240x284`, `W002`): `KONE` (`4,058,592 B`), `FONT` (`2,089,984 B`), `SIDEBAR` (`250,288 B`), and 6 stock dials (`WATCH000`, `WATCH012`, `WATCH187`, `WATCH189`, `WATCH308`, `WATCH337`). | 100% hardware CRC-16 match (`0x1BEA`, `0x6E4D`, `0xAFC3`, `0xDC75`, `0x1145`). |
| **Slot 5 vs. Slot 6 Dial Architecture** | Explicit separation between **Slot 5** (`/WATCH000` photo overlay via `/BGP_W000` `172x200` + `/BGP_W001` `240x284`) and **Slot 6** (`/WATCH129` standalone `.watch` binary replacing the dynamic custom slot without overwriting factory Slots 1–5). | Live WebBLE & PC Bleak (`upload_custom_watch`) verified on physical VEE watch. |
| **Official BFM Watchface Collection** | Seeded **`BFM1`** (`BFM1 Clinical Digital HH:MM:SS`, dual-layer analog hand suppression, `10,599 B`), **`BFM2`** (`Unified Chronometer Dark`, active hands `(120,142)` + live `HH:MM`/HR/Steps, `41,331 B`), and **`BFM3`** (`Unified Chronometer Inverted Clinical White`, `42,214 B`). | `7/7` outer CRCs + `85/85` `.res` CRCs + live SQLite hydration. |
| **Real-Time `mg/dL` Binding Proof** | Exhaustive parser audit of all 6 ROM `.sty` files proves only 17 native firmware variables exist (`ampm`, `bat`, `bat_pre`, `ble`, `btn_hr`, `btn_spt`, `cal`, `dist`, `heart`, `none`, `rtc`, `sprg`, `step`, `u_weath`, `wea_map`, `weather`, `week`). Zero native glucose variable exists in the closed Smartwatch RTOS; therefore BFM pushes live glucose via sub-second re-bake + RCSP flash. | Deterministic `.sty` binary parse in [`watch_re_facts.json`](../research/watch_re_facts.json). |
| **Universal Watch, Family & Walk Mode** | Added `0xA7` Pkgs 1–5 analyzer for Model 5010 & `H8 (5115)` with strict `0xA1` RX ACK gating, Multi-User Family isolation (`TRIAD`, `WATCH_ONLY`, `PHONE_ONLY`), and `0xD4` 60/hr 1-minute Walk Mode ingestion. | `6/6` `strict_gate_charlie.py` + extended Playwright `0` console errors. |
| **112-Page Watchface Manual** | Authored comprehensive 112-page [`Model 5010_Watchface_Development_Manual.pdf`](VEEPOO_Watchface_Development_Manual/VEEPOO_Watchface_Development_Manual.pdf) with 16 inline vector SVGs and Appendix A `BFM1` step-by-step build lab. | Verified PDF (`2.79 MB`, 112 pages). |

{{SVG:CHARLIE_ISOLATION_TOPOLOGY}}
<!-- CHARLIE_0021_SECTION_END -->

---

<!-- DELTA_0005_SECTION_START -->
## Delta Current Release Update (`delta.00.01.0006`)

Within the **BFM Biometric Function Monitor** (conceived and architected by **The Author**, Sole Pioneer, Inventor, System Architect, and Philosophical Leader — Independent Open-Source Project), the **Delta Current Release** (`delta` & `main` branches, port `:8999`) supersedes **Alpha**, **Beta**, and frozen **Charlie** (`charlie.00.01.0034`) as the unified operator and clinician release. Production Beta (`D:\Model 5010\`, port `:8899`, `108/108` SHA-256) and frozen Charlie (`D:\Model 5010\Charlie\`) remain untouched historical baselines.

### Summary of Charlie to Delta Changes (`delta.00.01.0006`)

| Area | Frozen Charlie (`charlie.00.01.0034`) | Delta Current Release (`delta.00.01.0006`) |
| :--- | :--- | :--- |
| **Navigation Layout** | 14 tabs (`WATCH` & `EXPORT` separate) | 12 usage-ordered tabs (`01-FULL SCAN` -> `12-TROUBLESHOOTING`) |
| **Meals & Exercise Separation** | Meal records & journal split inside `METABOLIC` and `MEAL PLANNER` | All meal inputs, intake summary, 24-hr fluid chart & meal journal unified in `02-MEALS`; `04-METABOLIC` renamed to `04-EXERCISE` (solely exercise & `0xD3`/`0xD4` workouts) |
| **Config Hub & BLE Guard** | Separate `CONFIG`/`WATCH` tabs; `CONFIG` triggered W11 BT pairing popup; Family had `SELECT` only | Unified `10-CONFIG` (`01.`–`18.`): Cell -> Family (`SELECT`/`EDIT`/`DELETE` CRUD) -> Watch -> Parameters -> Backup/EHR; passive BLE guard prevents unwanted BT pairing popups |
| **Data Log Consolidation** | Separate `DATA LOG` and `EXPORT` tabs | Unified `11-DATA LOG` (`01.` Exports -> `02.` SQLite Archive -> `03.` Live BLE Packet Log) |
| **Section Numbering & Banner** | Non-sequential IDs (`12.`, `00.`, `13.`, `11B.`, `08-`) and literal `CHARLIE R&D &BULL;` banner | Strictly sequential numbering across all 12 tabs; stale Charlie banner removed |
| **1-Click W11 Installer & Launcher** | Installed to `BFM_Charlie`, opened `file:///C:/...`, left 5 legacy icons | Installs/upgrades into `%LOCALAPPDATA%\BFM_Delta` (preserving `telemetry.db`), purges all legacy BFM icons leaving 1 Delta icon + `BFM_Delta_Server.lnk`, always opens `http://127.0.0.1:8999/` |
<!-- DELTA_0005_SECTION_END -->
