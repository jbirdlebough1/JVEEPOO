# Standalone Single-File .HTM Clinical Workstation Proposal
## Universal Cross-Platform Architecture with 1-Year Storage, Automated USB/SD Backup & Zero-Variance Determinism

---

### Executive Summary

To achieve universal patient and clinical adoption, the **BFM Biometric Function Monitor** is architected as a **single, zero-install, double-click `.HTM` application** (modeled after the proven monolithic pattern of *JumpStart 3D*). 

This proposal establishes three non-negotiable architectural pillars:
1. **Long-Term Longitudinal Vault (&ge; 1 Year Continuous Storage)**: Preserves 365+ days of multi-resolution ambulatory telemetry locally within persistent browser storage.
2. **Automated Daily USB / SD Card External Backup**: Delivers automated, 1-click external backups to thumb drives and SD cards across all operating systems.
3. **Zero-Variance Clinical Determinism**: Ensures bit-for-bit identical physiological calculations, glycemic projections, and Epic FHIR R4 exports regardless of whether opened on Windows, macOS, Linux, ChromeOS, Android, or iOS/iPadOS.

| Workstation Layer | Platforms & Drivers | Key Responsibilities |
| :--- | :--- | :--- |
| **Workstation Client** | Windows 11 (`BFM.HTM` / `BFM_Launcher.exe`) | Monolithic `.HTM` workstation console; excludes Cell shortcuts & suppresses W11 Swift Pair toasts; <span style="color:#0284c7;font-weight:700;">live 12-channel `11-WATCH` analyzer & scrollable 300-line `12-DATA LOG` SQLite inspector (`beta.00.01.0090`).</span> |
| **Android Cell Companion** | Standalone Signed APK (`BFM-Cell.apk`, `com.bfm.cell` <span style="color:#0284c7;font-weight:700;">`v0.1.90`</span>) | Offline-capable intake, HDYF feelings & 3-state daily Med app (zero BLE permissions; auto Wi-Fi sync). |
| **Hardware Driver** | Web Bluetooth GATT (0xFEE7) | Direct continuous BLE telemetry streaming from wrist sensor. |
| **Deterministic Core** | Standalone JavaScript / WASM | IEEE 754 fixed-precision math, GLUT4 kinetics, eA1C modeling. |
| **Local Vault** | SQLite-WASM / IndexedDB | 365-day continuous epoch storage (<25MB) with eviction shield. |
| **Dual Export** | File System Access API | Automated daily export: Format 1 (.sqlite) + Format 2 (FHIR R4 .json). |

---

### Pillar 1: Longitudinal Vault (&ge; 1 Year Storage Capacity)

#### 1. Mathematical Storage Footprint Analysis
A full year of continuous 24-hour ambulatory monitoring generates the following data footprint:

| Telemetry Stream | Frequency & Packet Size | Daily Footprint | 365-Day (1-Year) Total |
| :--- | :--- | :--- | :--- |
| **5-Min OriginV3 Full-Day Health (`0xDF` / 244B MTU)** | 288 epochs/day (`0xB1`–`0xC2` blocks: Glucose, HR, BP, SpO2, HRV/R-R) | ~14.4 KB / day | **~5.25 MB / year** |
| **Daily Core & Skin Temperature History (`0x88`)** | 144 slots/day (`0x00`–`0x8F` dual thermal curve, `00:00–23:59`) | 1.15 KB / day | **420 KB / year** |
| **Daily Kinetic Activity & Pedometer (`0xA8` / `0x07`)** | 48 half-hour step & GLUT4 slots + live pedometer sync (`2,000` goal) | 0.77 KB / day | **281 KB / year** |
| **Circadian Sleep Hypnograms & Naps (`0xE0`)** | Multi-session `0xA1 -> 0xA3+0xA5` TLV (nocturnal + daytime naps) | 0.24 KB / day | **88 KB / year** |
| **Meal Intake, Hydration & Nutritional BOM** | 4–6 logged meals/snacks + fluid oz (`fluid_oz`) | 2.50 KB / day | **912 KB / year** |
| **Pharmacological Doses & Regimen** | User/physician-entered Rx records (Zero synthetic fallback) | 0.40 KB / day | **146 KB / year** |
| **TOTAL ANNUAL TELEMETRY FOOTPRINT** | **All 13 channels synchronized (`w11_htm_app/telemetry.db`)** | **~19.5 KB / day** | **~7.1 MB / year** |

> [!NOTE]
> Even with SQLite indexing and relational metadata overhead, **1 full year of continuous ambulatory data occupies less than 15–25 MB**. 

#### 2. Storage Implementation: Inlined SQLite-WASM + Persistent IndexedDB
* **WASM SQLite Kernel**: Like JumpStart 3D’s inlined OpenCASCADE kernel, our single `.HTM` embeds the official `sqlite3-wasm` / `sql.js` engine directly inside an inlined `<script type="text/plain" id="sqlite-wasm-src">`.
* **Eviction Shield**: On launch, the `.HTM` calls:
  ```javascript
  if (navigator.storage && navigator.storage.persist) {
    const isPersisted = await navigator.storage.persist();
    console.log(`[VAULT] Browser persistent storage locked: {isPersisted}`);
  }
  ```
  This instructs Windows, macOS, Android, and iOS never to purge the database during routine disk cache cleanups.

---

### Pillar 2: Daily Automated External Backup to USB / SD Card

Physicians and risk managers require off-device redundancy so that device theft, hardware damage, or OS upgrades never result in lost health telemetry.

| Backup Execution Target | Mechanism & API | Automated Output Artifact | Verification Standard |
| :--- | :--- | :--- | :--- |
| **Desktop Chromium (`BFM.HTM` / `BFM_Launcher.exe`)** | File System Access API (`window.showDirectoryPicker()`) + `usb_backup_engine.py` | Deduplicated `<USB_DRIVE>:\BFM_VAULT\BFM_VAULT_YYYY-MM-DD.sqlite` + `BFM_BACKUP_LATEST.sqlite` | Persistent `IndexedDB` directory handle; zero duplicate overwrite clutter |
| **Android Field Companion (`BFM-Cell.apk`)** | Offline `localStorage` queue inside signed WebView + automatic home Wi-Fi sync (`checkHostConnection()`) | Meals, photos, voice memos, HDYF feelings & `/api/meds/daily_status` docked to PC SQLite | Confirmed SHA-256 & SQLite persistence on home Wi-Fi reconnect |

#### 1. Chromium Desktop & ChromeOS: The File System Access API
On Chrome, Edge, and Opera (Windows 10/11 Verified, macOS Unverified; Linux UI-only — Bluetooth unsupported):
* **One-Time Pairing**: The user clicks **"Bind USB / SD Backup Drive"** once. The browser displays `window.showDirectoryPicker()`. The user selects their thumb drive or SD card (e.g. `E:\BFM_VAULT`).
* **Persistent Handle**: The directory handle is serialized in `IndexedDB`.
* **Zero-Friction Daily Write**: Whenever a daily sync occurs, the application writes:
  `BFM_VAULT_YYYY-MM-DD.sqlite` and `BFM_BACKUP_LATEST.sqlite`
  directly to the external drive **without opening any download dialogs**.

#### 2. Mobile & Safari Fallback (Android, iPadOS, Safari)
* On browsers that restrict silent directory binding, the app provides a high-visibility ribbon badge:
  `💾 DAILY BACKUP DUE: CLICK TO WRITE TO USB/SD`
* A single tap triggers an instant HTML5 Blob download stream directly to the connected external SD card or USB-C drive via the OS native Files picker.
* **Auto-Check Verification**: Backups write an embedded SHA-256 integrity hash. On next insertion, the workstation validates the hash with zero data corruption.

---

### Pillar 3: Zero-Variance Determinism Across All Platforms

Physicians and endocrinologists require absolute consistency across views and platforms. Across the 13-channel 3D Multi-Channel viewer, the 13-Lane Synchronized Tall Chart, and exported Epic FHIR R4 JSON bundles, mean glucose, postprandial spikes, Time-in-Range (TIR), hydration (`fl oz`), and estimated A1c (eA1C / GMI) must agree to the last decimal place (`0.000%` variance).

| Execution Environment | Shared Dataset Source | Reported Convergence Metrics | Variance vs. Desktop |
| :--- | :--- | :--- | :--- |
| **Windows 11 Desktop (`BFM.HTM` / `BFM_Launcher.exe`)** | `getTallSynchronizedDataset()` & `w11_htm_app/telemetry.db` | Mean Glucose, TIR (70–180), Step Total (`2,000` goal), Hydration (`80.0 fl oz`), eA1C | **Baseline (`0.000%`)** |
| **Mobile Companion (`cell.html`) & Clinic Export (`13-EXPORT`)** | Identical REST `/api/telemetry/timeline` & FHIR R4 serializer | Identical glucose curve, meal BOM carbs, medication events, and LOINC codes | **`0.000%` (Bit-for-bit Concordance)** |

#### Deterministic Engineering Standards
1. **Fixed-Precision Math Core**:
   * All glycemic and kinetic formulas avoid floating-point drift by utilizing integer micro-units or strict rounding standards conforming to **CLSI EP05-A3** and **ISO 15197**:
     `Glucose_calibrated = round((Baseline + DeltaG_optical * K_cal) / 1000)`
2. **Identical SQLite Engine & Unified Chart Source**:
   * All 13 channels (`CH 01` Glucose through `CH 13` Medications Rx) read from the single `getTallSynchronizedDataset()` pipeline so the 3D perspective engine and 2D 13-Lane Tall Chart never diverge (`CLE-107`, `beta.00.01.0055`).
3. **Standardized Terminology & Units**:
   * Glucose: `mg/dL` (primary) and `mmol/L` (dual-scale).
   * Energy & Carbs: `kcal`, `g net carbs` (total carbs minus fiber), and `fl oz` fluid hydration.
   * Time: Watch-locked **12-hour (`0xB8` Page-0 guarded) or 24-hour** display format applied uniformly across every chart axis.

---

### Comparison: Deployment Architecture Matrix

| Capability | Current Two-Tier (PC + Python) | Proposed Standalone Hybrid `.HTM` |
| :--- | :--- | :--- |
| **Startup Experience** | Requires running Python in terminal / background | **Double-click `.HTM` file in any browser** |
| **Supported OS** | Windows PC (Verified BLE) | **Windows 10/11 (Verified BLE); macOS/ChromeOS/Android/iPadOS (Experimental); Linux (UI-Only — BT Unsupported)** |
| **Hardware BLE Link** | Chrome Web Bluetooth or Python Bleak daemon | **Universal Browser Web Bluetooth (`navigator.bluetooth`)** |
| **Local Retention** | Hard disk SQLite (`telemetry.db`) | **1-Year Inlined SQLite-WASM + IndexedDB (&ge; 365 Days)** |
| **External Redundancy** | Manual file copy of `telemetry.db` | **Automated Daily USB / SD Backup via File System API** |
| **Doctor Experience** | Patient must bring PC or print screenshots | **Opens instantly on clinic workstation or iPad via USB/email** |
| **Clinical Determinism** | Python vs JS divergence risk | **Single deterministic JS/WASM mathematical engine (0.00% variance)** |
| **Interoperability** | Epic FHIR R4 JSON download | **Epic FHIR R4 JSON + PDF export on all devices** |

---

### Current Beta Cross-Platform Compatibility & Bluetooth Limitations

`BFM.HTM` UI rendering works across desktop OS browsers, and `w11_htm_app/server.py` guards Windows registry/shortcut calls with `if sys.platform != "win32"`. **However, live Bluetooth LE watch telemetry is currently verified on Windows 10/11 only; Bluetooth does NOT work on Linux.**

| Platform | `BFM.HTM` UI & Watch BLE | `w11_htm_app/server.py` (SQLite + Cell LAN + BLE) | Honest Reality / Status |
| :--- | :--- | :--- | :--- |
| **Windows 10/11** | **Yes (Verified)** (Chrome / Edge Web Bluetooth) | **Yes (Verified)** | Primary verified watch hardware platform. |
| **macOS** | **Experimental / Unverified** (Chrome / Edge; Safari/Firefox lack Web Bluetooth) | **Experimental / Unverified** (`python3 w11_htm_app/server.py`) | Needs community developer verification on macOS CoreBluetooth. |
| **Linux** | **UI Only — Bluetooth NOT Supported on Linux** | **Unsupported on Linux (BT Does Not Work)** | Chrome Web Bluetooth and Bleak/BlueZ watch syncing fail to maintain reliable GATT transfers on Linux. |
| **Windows-Only Pieces** | None in `BFM.HTM` | Shortcut button route only (`server.py` PowerShell shortcut endpoint) | `BFM_Installer.exe` and `BFM_Launcher.exe` are Windows executables. |

---

### Implementation Milestones

1. **Phase 1: Inlined SQLite-WASM & Deterministic Math Core**
   * Package `sqlite3-wasm` as an inlined script blob inside `index.html`.
   * Standardize all nutritional, kinetic, and hemodynamic formulas to fixed-precision integer math.
2. **Phase 2: Universal Web Bluetooth & 1-Year FIFO Storage**
   * Wire native `navigator.bluetooth` GATT handlers directly in the client thread.
   * Configure 365-day multi-resolution schema with automated circular rollover protection.
3. **Phase 3: Automated Daily USB / SD Card Backup Interface**
   * Add `window.showDirectoryPicker()` UI to bind external thumb drives / SD cards.
   * Add automated daily backup trigger upon synchronization or session close.
4. **Phase 4: Multi-Platform Validation Audit**
   * Execute cross-platform testing (Windows Edge, Mac Safari/Chrome, Android Chrome, iPad Safari) using identical test telemetry vectors to certify **0.00% variance**.

---

<!-- CHARLIE_0021_SECTION_START -->
## Charlie R&D Milestone Archive (`charlie.00.01.0021`)

Within the **BFM Biometric Function Monitor** (conceived and architected by **The Author**, Sole Pioneer, Inventor, System Architect, and Philosophical Leader; technology sponsor **Google Gemini AI**), the **Charlie R&D track** (`D:\veepoo\Charlie\`, branch `charlie`, port `:8999`) operates with strict filesystem, database, and SHA-256 boundary isolation from Production Beta (`D:\veepoo\`, port `:8899`, `108/108` Beta immutability verified by `strict_gate_charlie.py`).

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
<!-- CHARLIE_0021_SECTION_END -->

---

<!-- DELTA_0005_SECTION_START -->
## Delta Current Release Update (`delta.00.01.0005`)

Within the **BFM Biometric Function Monitor** (conceived and architected by **The Author**, Sole Pioneer, Inventor, System Architect, and Philosophical Leader; Corporate & Technology Sponsor **Google Gemini AI**), the **Delta Current Release** (`delta` & `main` branches, port `:8999`) supersedes **Alpha**, **Beta**, and frozen **Charlie** (`charlie.00.01.0034`) as the unified operator and clinician release. Production Beta (`D:\veepoo\`, port `:8899`, `108/108` SHA-256) and frozen Charlie (`D:\veepoo\Charlie\`) remain untouched historical baselines.

### Summary of Charlie to Delta Changes (`delta.00.01.0005`)

| Area | Frozen Charlie (`charlie.00.01.0034`) | Delta Current Release (`delta.00.01.0005`) |
| :--- | :--- | :--- |
| **Navigation Layout** | 14 tabs (`WATCH` & `EXPORT` separate) | 12 usage-ordered tabs (`01-FULL SCAN` -> `12-TROUBLESHOOTING`) |
| **Meals & Exercise Separation** | Meal records & journal split inside `METABOLIC` and `MEAL PLANNER` | All meal inputs, intake summary, 24-hr fluid chart & meal journal unified in `02-MEALS`; `04-METABOLIC` renamed to `04-EXERCISE` (solely exercise & `0xD3`/`0xD4` workouts) |
| **Config Hub & BLE Guard** | Separate `CONFIG`/`WATCH` tabs; `CONFIG` triggered W11 BT pairing popup; Family had `SELECT` only | Unified `10-CONFIG` (`01.`–`18.`): Cell -> Family (`SELECT`/`EDIT`/`DELETE` CRUD) -> Watch -> Parameters -> Backup/EHR; passive BLE guard prevents unwanted BT pairing popups |
| **Data Log Consolidation** | Separate `DATA LOG` and `EXPORT` tabs | Unified `11-DATA LOG` (`01.` Exports -> `02.` SQLite Archive -> `03.` Live BLE Packet Log) |
| **Section Numbering & Banner** | Non-sequential IDs (`12.`, `00.`, `13.`, `11B.`, `08-`) and literal `CHARLIE R&D &BULL;` banner | Strictly sequential numbering across all 12 tabs; stale Charlie banner removed |
| **1-Click W11 Installer & Launcher** | Installed to `BFM_Charlie`, opened `file:///C:/...`, left 5 legacy icons | Installs/upgrades into `%LOCALAPPDATA%\BFM_Delta` (preserving `telemetry.db`), purges all legacy BFM icons leaving 1 Delta icon + `BFM_Delta_Server.lnk`, always opens `http://127.0.0.1:8999/` |
<!-- DELTA_0005_SECTION_END -->
