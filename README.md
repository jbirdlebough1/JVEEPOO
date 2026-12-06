# BFM Biometric Function Monitor — Continuous Metabolic & Clinical Telemetry Platform (`beta.00.01.0080`)

The **BFM Biometric Function Monitor** (`JVEEPOO`) is an independent, open-source, clinician-aligned ambulatory telemetry workstation and zero-account mobile companion built by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), developed with Google Gemini AI (currently independent with no sponsors).

[![Build: beta.00.01.0080](https://img.shields.io/badge/Build-beta.00.01.0080-blue.svg)](Beta/docs/walkthrough_beta_00_01_0080.md)
[![Hardware: Model 5010](https://img.shields.io/badge/Hardware-FITAOS%205150%20%2F%20Veepoo%205010-orange.svg)](https://fitaos.com)
[![Presentation: 89 Slides](https://img.shields.io/badge/Presentation-89%20Slides%20%2B%20Audio-green.svg)](https://jbirdlebough1.github.io/JVEEPOO/presentation/preview.html)
[![Zero Defect: Six Sigma](https://img.shields.io/badge/CLEBUGGER-80%2F80%20Zero%20Open-brightgreen.svg)](Beta/docs/BETA_BACKLOG_TODO.md)
[![License: GPL v3 / Open Source](https://img.shields.io/badge/License-GPL%20v3%20%2F%20Open%20Source-green.svg)](https://github.com/jbirdlebough1/JVEEPOO)
[![Charlie Current Release: charlie.00.01.0022](https://img.shields.io/badge/Charlie%20Current%20Release-charlie.00.01.0022-0284c7.svg)](https://github.com/jbirdlebough1/JVEEPOO/tree/charlie)

> [!IMPORTANT]
> **Quick Launch — 1-Click Download & Full Windows Install (Do NOT Clone the 1.4 GB Repo)**
> Clicking `.HTM` files inside GitHub's code viewer opens raw source code. Use these 1-click links instead:
> - **1-Click Full Windows Installer (`BFM_Installer.exe`):** [**Download `BFM_Installer.exe`**](https://jbirdlebough1.github.io/JVEEPOO/download.html?file=BFM_Installer.exe) *(downloads into your `Downloads` folder -> run -> installs BFM cleanly, adds **Desktop** + **Start Menu** icons, and launches BFM)*
> - **1-Click Standalone `BFM.HTM` (`1.6 MB` -> Saves to `Downloads`):** [**Download `BFM.HTM`**](https://jbirdlebough1.github.io/JVEEPOO/download.html?file=BFM.HTM) *(one-click download straight to `Downloads` -> double-click in Chrome/Edge to run offline with Web Bluetooth `0xDF` / `0x88` / `0xE0` / `0x07` decoding)*
> - **1-Click Live Web App (0 MB Download — Windows & macOS Chrome/Edge; Linux UI-Only, BT Unsupported on Linux):** [**Launch Live BFM Workstation Console**](https://jbirdlebough1.github.io/JVEEPOO/) *(runs directly over HTTPS with Web Bluetooth watch sync on supported hosts and browser vault — zero install required)*
> - **Android Field Companion (`BFM-Cell.apk`):** [**Download `BFM-Cell.apk`**](https://jbirdlebough1.github.io/JVEEPOO/download.html?file=BFM-Cell.apk) *(or scan QR in `10-CONFIG -> ADD CELL`)*

---

## Author's Dedication: Why This Platform Exists (Beta)

> *"That Others May Survive Type II Diabetes"* — through watch, cell, and PC data collection and analysis.

Conceived and architected out of personal necessity by **The Author** while managing Type 2 Diabetes, **BFM Biometric Function Monitor** (currently in **Beta**) gives everyday individuals and their care teams objective, high-resolution, single-screen correlation across nutrition, physical activity, medications, and wearable physiology:

- **Diabetic Pharmacist**: Daily adherence tracking (`Morning Intake 1` / `Dinner Intake 2`) and medication titration context.
- **Primary Care Physician (PCP)**: Longitudinal ambulatory review and permanent **Epic FHIR R4** + **SQLite** clinical exports.
- **Endocrinologist**: Postprandial glycemic curves, `ADAG` estimated `eA1C` (`(Glucose + 46.7) / 28.7`), Lead-I `QTc` ECG, and BIA skeletal-muscle glucose sink trends.
- **Diet & Lifestyle Coach**: Pre-choice meal planning with `<= 45g` net-carb ceiling verification and post-meal `GLUT4` walking clearance prescriptions.

### Volunteer Call, Sponsorship & Clinical Impact
- **Volunteers Needed**: The Author is seeking volunteer **medical professionals who have Type 2 Diabetes**, **medical application programmers who have Type 2 Diabetes**, and **developers with Type 2 Diabetes on macOS and Linux** to test, review, and help advance this Beta platform across desktop operating systems.
- **Sponsorship & 8-Day Gemini Pro Build Showcase**: We are seeking sponsorship from **Veepoo / FITAOS**, other similar PPG watch vendors, and **Google Gemini**. This entire Beta solution was designed and built to Beta in **8 working days using Gemini Pro** — serving as a showcase for Google that validates the AI development process (complete `.jsonl` session logs are included directly in this source tree) and proves to industry and consumers that AI can be used to meaningfully improve human health.
- **For Doctors & Specialists**: Solves the blind spot of 90-day point-in-time lab samples by capturing **288 automated samples per day** across **multi-year** longitudinal timelines, enabling significantly more detailed discovery of real-world events impacting the patient.
- **Community Feedback & Continuous Improvement**: We welcome all comments and clinical/engineering reviews. If you find something incorrect, please send us a solution — the goal of **BFM** is continuous improvement driven by real-world field-use data.
- **Hardware Testing Note**: We currently only have the **Model 5010 Veepoo / FITAOS** watch available for hardware verification. Current-generation Veepoo watches will connect, and must include the required **PPG sensors** to fully utilize BFM.

---

## Visual Showcase (`beta.00.01.0080`)

| 14-Tab Desktop Console (`01-FULL SCAN`) | `03-MEAL PLANNER` (Saved Meals & Clean Coach) |
| :---: | :---: |
| ![01-FULL SCAN](images/bfm_t01_fullscan_top.png) | ![03-MEAL PLANNER](images/bfm_t03_meal_pantry.png) |
| **13-Channel 3D Fly-Through (`04-REPORTS`)** | **Google Lens QR -> `BFM Remote` Android Live** |
| ![04-REPORTS 3D Multichannel](images/bfm_t04_01_3d_multichannel.png) | ![BFM Remote Provisioning & Live Test](images/bfm_t10_cell_provisioning.png) |

| `BFM Remote` Android Field Companion |
| :---: |
| ![BFM Remote Mobile Screen](images/bfm_t10_cell_app_live_test.png) |

---

## 89-Slide Interactive Presentation & Audio Walkthrough

Clicking `.html` files inside GitHub's web viewer shows raw source code. Launch the synchronized **89-slide Australian-narrated clinical presentation** directly using either option:

1. **Watch Live Online**: [**Open Interactive 89-Slide Presentation Player**](https://jbirdlebough1.github.io/JVEEPOO/presentation/preview.html)
2. **Windows Local Launcher**: Download and run [**Preview_Presentation.exe**](https://raw.githubusercontent.com/jbirdlebough1/JVEEPOO/main/Preview_Presentation.exe) alongside [**presentation/TRANSCRIPT.md**](presentation/TRANSCRIPT.md).

---

## Key Capabilities (`beta.00.01.0080`)

### 1. Unified 14-Tab Workstation Console (`BFM.HTM`)
Operates identically via local server (`http://127.0.0.1:8899/`) and standalone desktop launch (`file:///D:/veepoo/BFM.HTM`):
- **`01-FULL SCAN` & `02-METABOLIC`**: Live hardware vitals harvest (`0xDF`, `0x88`, `0xE0`, `0xB8`, `0x96`/`0x97`, `0x93`), exercise logging, consumed meal ledger, and hydration tracking.
- **`03-MEAL PLANNER`**: Dual-pathway pre-choice nutrition coach pairing **Pathway A (1-Click Saved Meal Pantry)** (`15` reusable templates with Edit/Delete) beside **Pathway B (Natural-Language Text, Voice Order & Plate Photo Input)**, ADA swap recommendations, and **Step 3** (`Add to Pantry as Meal/Snack`, `Consume Now`, `View in 13-Lane Chart`).
- **`04-REPORTS`**: Animated **13-Channel 3D Multi-Channel Fly-Through**, Goals Compliance Scorecard, **13-Lane Synchronized 24h–365d Scrubber Timeline**, and **6 Watch Biometric Sub-Reports** (Metabolism/GLUT4, Lead-I ECG/Bazett `QTc`, `MET` Load, Optical Blood Composition/Lipids, Body Composition/BIA, and Breath/Nocturnal AHI).
- **`05-LEARNING` through `14-TROUBLESHOOTING`**: Clinical physiology education, sensor calibration, ADA clinical goals, Daily Medication adherence registry, Multi-Cell Configuration (`10-CONFIG`), Watch Dial Transfer (`11-WATCH`), Live Data Log, **Epic FHIR R4 + SQLite + SHA-256 Dual USB/SD Export** (`13-EXPORT`), and hardware diagnostics.

### 2. Pure Zero-Data Reality (Beta)
- **Zero Synthetic Placeholders (`Zero Is Zero`)**: Unsynced watch streams strictly display `0`; empty meal/medication tables display explicit empty banners; unknown restaurant items output `0` macros rather than fabricated guesses.

### 3. `BFM Remote` Standalone Android App (`w11_htm_app/BFM-Cell.apk` `v0.1.77`)
- **Zero-Account Casual-User Ready**: Works immediately over cellular data or Wi-Fi with **zero Google Gemini account or API key required**, powered by official **U.S. Gov USDA FoodData Central public API + OpenStreetMap Nominatim geo-location**. Power users can optionally add a Google Gemini key once in `10-CONFIG` (Section 11B) to auto-sync live Google Search grounding to connected household phones over Home LAN.
- **Google Lens 2-Step QR Install**: Scan the QR code inside `10-CONFIG -> ADD CELL` (`/api/qrcode/cell` -> `/install/cell` -> `/download/BFM-Cell.apk` or `/download/BFM-Remote.apk`) to install and auto-pair.
- **Clean Role Separation (Zero Watch BLE)**: Strictly handles pre-choice meal nutrition lookups, **"How Do You Feel?" (HDYF)** voice/text/pain/mood logging, and the **3-state Daily Med toggle** (offline field staging with automatic Home Wi-Fi sync).
- **Hardened Android Security**: Signed (`apksigner` v2/v3), `allowBackup="false"`, `network_security_config.xml` (cleartext restricted strictly to `localhost`, `127.0.0.1`, and LAN server IP; HTTPS enforced externally), cross-file WebView access disabled, serving on virtual W3C secure origin `http://localhost:18899/cell.html`.

---

## Fast Operator Quickstart (Windows 11)

1. **Start the Workstation Server & UI**: Double-click [`BFM_Launcher.exe`](BFM_Launcher.exe), or run directly from the repo root:
   ```powershell
   & 'tools\python\python.exe' w11_htm_app\server.py
   ```
   Then open **`http://localhost:8899/`** (or open **`BFM.HTM`** directly in Chrome/Edge).
2. **Pair Your Smart Watch**: Click **Link / Connect** in the top status ribbon to connect to your Veepoo / FITAOS Model 5010 watch via Web Bluetooth, or let the background BLE daemon auto-sync nearby watch packets into `w11_htm_app/telemetry.db`.
3. **Install `BFM Remote` on Android**: Go to **`10-CONFIG` -> `ADD CELL`**, scan the QR code with **Google Lens** or your camera, tap **Install -> Open**, and begin logging meals, feelings, and medications immediately.

### Cross-Platform Support & Bluetooth Limitations (Windows Verified; Linux BT Unsupported)

`BFM.HTM` UI rendering works across desktop OS browsers, and `w11_htm_app/server.py` avoids Windows-only APIs except the shortcut installer route (`if sys.platform != "win32"`). **However, live Bluetooth LE watch sync is currently verified on Windows 10/11 only; Bluetooth does NOT work on Linux in testing.**

| Platform | `BFM.HTM` UI & Watch BLE | `w11_htm_app/server.py` (SQLite + Cell LAN + BLE) | Honest Reality / Status |
| :--- | :--- | :--- | :--- |
| **Windows 10/11** | **Yes (Verified)** (Chrome / Edge Web Bluetooth) | **Yes (Verified)** (`tools/python/python.exe w11_htm_app/server.py`) | Primary verified watch telemetry hardware platform. |
| **macOS** | **Experimental / Unverified** (Chrome / Edge; Safari/Firefox lack Web Bluetooth) | **Experimental / Unverified** (`python3 w11_htm_app/server.py`) | Community volunteer testing needed on macOS CoreBluetooth. |
| **Linux** | **UI Only — Bluetooth NOT Supported on Linux** | **Unsupported on Linux (BT Does Not Work)** | Chrome Web Bluetooth and Bleak/BlueZ watch syncing fail to establish reliable GATT sessions on Linux. |
| **Windows-Only Pieces** | None in `BFM.HTM` | Shortcut button route only (`server.py` PowerShell shortcut endpoint) | `BFM_Installer.exe` and `BFM_Launcher.exe` are Windows executables. |

---

## Six Sigma Verification & Quality Gates

| Suite / Tool | Enforced Scope | Verified Result |
| :--- | :--- | :--- |
| `tools/audit_presentation_full.py` *(local suite)* | 89 slides, 178 AU-English MP3 tracks, 144 3D orbital JPEGs, 4 image mirrors | `89/89 PASS` |
| [`audit_zero_defect.py`](audit_zero_defect.py) | HTML tag balance (`BFM.HTM` `1961/1961`, `cell.html` `77/77`), SHA-256 parity, zero-data rules | `21/21 PASS` |
| [`test_beta1_e2e.py`](test_beta1_e2e.py) | Live port `8899` APIs, Cell provisioning & dock, Epic FHIR R4 + SQLite backup, JS AST | `10/10 PASS` |
| [`strict_gate_v2.py`](strict_gate_v2.py) | Multi-tenant triad, GATT serialization, log flood guard, `0xE0`/`0xDF` parity, CLEBUGGER (`0 OPEN`) | `18/18 PASS` (`80/80` tags synced) |

---

## Current Release: Charlie R&D (`charlie` — `charlie.00.01.0022`)

Active development and the current release live on the [**`charlie` branch**](https://github.com/jbirdlebough1/JVEEPOO/tree/charlie) (`port :8999`), maintaining **108/108 SHA-256 immutability** across Production Beta (`main` / `beta-1.0` • `port :8899`) while tracking every Charlie build and fix in **CLEBUGGER (`JVEEPOO_CHARLIE`)**:

- **Charlie README & Dedicated Folders**:
  - [**Charlie Branch README**](https://github.com/jbirdlebough1/JVEEPOO/blob/charlie/README.md) — Complete release guide, Slot 5 vs. Slot 6 table, and Quickstart (`:8999`).
  - [**`charlie/docs/`** (Documentation Suite)](https://github.com/jbirdlebough1/JVEEPOO/tree/charlie/docs) — Complete **112-page** [`VEEPOO_Watchface_Development_Manual.pdf`](https://github.com/jbirdlebough1/JVEEPOO/blob/charlie/docs/VEEPOO_Watchface_Development_Manual/VEEPOO_Watchface_Development_Manual.pdf) (16 vector SVGs + Appendix A `BFM1` step-by-step lab), 12 unified Gold-Standard PDFs, and Charlie CLEBUGGER audit [`docs/cle_bugs_audit.json`](https://github.com/jbirdlebough1/JVEEPOO/blob/charlie/docs/cle_bugs_audit.json).
  - [**`charlie/presentation/`** (94-Slide Deck)](https://github.com/jbirdlebough1/JVEEPOO/tree/charlie/presentation) — Interactive 94-slide workstation briefing ([`preview.html`](https://github.com/jbirdlebough1/JVEEPOO/blob/charlie/presentation/preview.html), [`TRANSCRIPT.md`](https://github.com/jbirdlebough1/JVEEPOO/blob/charlie/presentation/TRANSCRIPT.md), and `en-AU-NatashaNeural` audio tracks covering Slides 91–94).
- **9-File VEE NOR Flash ROM Dump & RCSP Engine (`0000AE00`)**: Extracted `KONE` (`4.06 MB`), `FONT` (`2.09 MB`), `SIDEBAR` (`250 KB`), and all 6 stock dials (`WATCH000`–`WATCH337`) with 100% CRC-16 parity; confirmed only 17 native `.sty` RTOS variables exist (zero native glucose variable — solved by live BFM server dial re-baking).
- **Explicit Slot 5 vs. Slot 6 Dial Architecture & Official Collection**: Clean separation between Slot 5 (`/WATCH000` photo overlay) and Slot 6 (`/WATCH129` standalone custom `.watch`), featuring **`BFM1`** (`Clinical Digital HH:MM:SS`, dual-layer hand suppression), **`BFM2`** (`Unified Perimeter Chronometer — Dark`), and **`BFM3`** (`Unified Perimeter Chronometer — Inverted Clinical White`).
- **Universal `H8 (5115)` `0xA7`/`0xA1` + Family Modes + `0xD4` Walk Mode + CLEBUGGER**: `Analyze Watch` capability matrix, isolated household `TRIAD` / `WATCH_ONLY` / `PHONE_ONLY` modes, 60/hr 1-minute Walk Mode ingestion, and full `JVEEPOO_CHARLIE` CLEBUGGER gate (`strict_gate_charlie.py`, `7/7 PASS`).

---

## Repository Structure

| Path | Role & Contents |
| :--- | :--- |
| [`BFM.HTM`](BFM.HTM) / [`index.html`](index.html) / [`w11_htm_app/index.html`](w11_htm_app/index.html) | Single-file 14-tab BFM workstation console (binary SHA-256 mirrored) |
| [`w11_htm_app/server.py`](w11_htm_app/server.py) | Multithreaded HTTP API & BLE auto-sync server (port `8899`) + USDA/Nominatim/Gemini bridge |
| [`w11_htm_app/cell.html`](w11_htm_app/cell.html) & [`w11_htm_app/BFM-Cell.apk`](w11_htm_app/BFM-Cell.apk) | `BFM Remote` Android companion web bundle & signed standalone `.apk` (`v0.1.77`) |
| [`w11_htm_app/fhir_export_engine.py`](w11_htm_app/fhir_export_engine.py) & [`w11_htm_app/dual_backup_engine.py`](w11_htm_app/dual_backup_engine.py) | Epic FHIR R4 JSON + raw SQLite + SHA-256 manifest export engines |
| [`presentation/`](presentation/) & [`Preview_Presentation.exe`](Preview_Presentation.exe) | 89-slide clinical deck (`preview.html`, `TRANSCRIPT.md`, `audio/`, `images/`) |
| [`Beta/docs/`](Beta/docs/) & [`docs/`](docs/) | Build walkthroughs (`beta.00.01.0001`–`0074`), specs, backlog (`BETA_BACKLOG_TODO.md`), CMO docs |
| [`session_logs/`](session_logs/) & [`archive_alpha/logs/`](archive_alpha/logs/) | Complete `.jsonl` AI conversation & execution trajectories (`transcript.jsonl`, `transcript_full.jsonl`) |
| `tools/` *(gitignored locally)* | Standalone Python 3.11 runtime, JDK 17, Android SDK 34, APK builder (`build_cell_apk.py`), CLEBUGGER sync |

---

## Session Trajectory Logs (`.jsonl`)

Complete build trajectories and tool logs are preserved under [`session_logs/`](session_logs/) and [`archive_alpha/logs/`](archive_alpha/logs/):
- [`session_logs/transcript.jsonl`](session_logs/transcript.jsonl) — Compact chronological engineering trajectory.
- [`session_logs/transcript_full.jsonl`](session_logs/transcript_full.jsonl) — Full un-truncated step and tool log archive.

---

> [!CAUTION]
> **RESEARCH & CLINICAL DISCLAIMER**  
> This software is experimental open-source assistive research software for wellness tracking and diabetes self-help education. It is **not an FDA-cleared continuous glucose monitor (CGM)** and must **never** be used to diagnose disease or calculate/adjust insulin doses. Always rely on prescription glucometers or cleared CGMs and consult your attending physician or endocrinologist for clinical decisions.
