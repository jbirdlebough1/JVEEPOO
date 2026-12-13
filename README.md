# BFM Biometric Function Monitor — Delta Current Release (`delta.00.01.0006`)

The **BFM Biometric Function Monitor** (`JVEEPOO` — **Delta Current Release**, branch `delta` & `main`, port `:8999`) replaces **Alpha**, **Beta**, and **Charlie** as the unified current release of our standalone, **independent open-source** hardware-research, custom watchface-engineering, and universal wearable telemetry workstation conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader). **Note:** This independent project currently operates without backing or affiliation from outside vendors; our formal partnership requests appear solely inside [`docs/GOOGLE_LEADERSHIP_PRIMER.md`](docs/GOOGLE_LEADERSHIP_PRIMER.md).

[![Build: delta.00.01.0006](https://img.shields.io/badge/Build-delta.00.01.0006-0284c7.svg)](docs/cle_bugs_audit.json)
[![Replaces: Alpha • Beta • Charlie](https://img.shields.io/badge/Supersedes-Alpha%20%E2%80%A2%20Beta%20%E2%80%A2%20Charlie-0369a1.svg)](#charlie-to-delta-change-summary)
[![Docs: 13 PDFs](https://img.shields.io/badge/Delta%20Docs-docs%2F%20(13%20PDFs)-0369a1.svg)](docs/)
[![Presentation: 96 Slides](https://img.shields.io/badge/Delta%20Deck-96%20Slides%20(Download)-15803d.svg)](#download-interactive-presentation-96-slides--voice)

---

## Download Interactive Presentation (96 Slides + Voice)

> **[Download BFM Delta Presentation (`BFM_Delta_Presentation.zip`)](https://github.com/jbirdlebough1/JVEEPOO/raw/main/BFM_Delta_Presentation.zip)**  
> *(Direct branch mirror: [`raw/delta/BFM_Delta_Presentation.zip`](https://github.com/jbirdlebough1/JVEEPOO/raw/delta/BFM_Delta_Presentation.zip))*

1. **Click the link above** to download `BFM_Delta_Presentation.zip` directly into your `Downloads` folder (`C:\Users\<YourUser>\Downloads\`). *(Clicking downloads the offline self-contained ZIP package rather than opening remote HTML.)*
2. **Right-click `BFM_Delta_Presentation.zip` -> Extract All...** into `C:\Users\<YourUser>\Downloads\BFM_Delta_Presentation\`.
3. **Double-click `Preview_Presentation.exe`** (or open `preview.html`) inside the extracted folder to launch all **96 synchronized Delta slides** with live screenshots and voice narration directly from your PC.

---

## 1-Click Windows 11 Delta Installer

> **[Download BFM Delta Installer (`BFM_Installer.exe`)](https://github.com/jbirdlebough1/JVEEPOO/raw/main/BFM_Installer.exe)**  
> *(Direct branch mirror: [`raw/delta/BFM_Installer.exe`](https://github.com/jbirdlebough1/JVEEPOO/raw/delta/BFM_Installer.exe))*

1. **Click the link above** to download `BFM_Installer.exe` to your Windows 11 PC.
2. **Double-click `BFM_Installer.exe`** to install or upgrade BFM automatically into `%LOCALAPPDATA%\BFM_Delta` — provisioning standalone Python 3.11 + SQLite3, migrating/backing up any existing `telemetry.db` history, removing all legacy BFM Start Menu/Desktop shortcuts (leaving one **`BFM Biometric Function Monitor (Delta)`** icon), and registering the Windows 11 boot daemon `BFM_Delta_Server.lnk`.
3. **Wait for setup to finish** — your browser opens automatically to **`http://127.0.0.1:8999/`**.

> [!NOTE]
> Production Beta (`D:\veepoo`, port `:8899`) and frozen Charlie (`D:\veepoo\Charlie`, branch `charlie`) remain untouched for historical reference and `108/108` SHA-256 baseline verification via [`strict_gate_charlie.py`](strict_gate_charlie.py).

---

## Charlie to Delta Change Summary

| Area | Frozen Charlie (`charlie.00.01.0034`) | Delta Current Release (`delta.00.01.0006`) |
| :--- | :--- | :--- |
| **Navigation Architecture** | 14 tabs (`WATCH` & `EXPORT` separate) | 12 usage-ordered tabs (`01-FULL SCAN` through `12-TROUBLESHOOTING`) |
| **Meals & Exercise Consolidation** | Meals split across `METABOLIC` & `MEAL PLANNER` | All meal logging, intake totals, 24-hr hydration chart & meal journal unified in `02-MEALS`; `04-METABOLIC` renamed to `04-EXERCISE` (solely exercise + `0xD3`/`0xD4` workouts) |
| **Config, Family CRUD & BLE Guard** | Separate `CONFIG` & `WATCH` tabs; `CONFIG` triggered unwanted W11 BT pairing popup; Family table had `SELECT` only | Unified `10-CONFIG` (`01.`–`18.`): Cell -> Family (`SELECT`/`EDIT`/`DELETE` CRUD) -> Watch -> Parameters -> Backup/EHR; passive BLE guard prevents unwanted BT pairing popups |
| **Data Log & Exports** | Separate `DATA LOG` & `EXPORT` tabs | Unified `11-DATA LOG` (`01.` Exports -> `02.` SQLite Archive -> `03.` Live BLE Packet Log) |
| **Section Numbering & Header** | Out-of-order numbers (`12.`, `00.`, `13.`, `11B.`, `08-` Goals); header showed literal `CHARLIE R&D &BULL;` | Strictly sequential numbering across all 12 tabs; stale Charlie header removed |
| **W11 Installer & Launcher** | Installed to `BFM_Charlie`, opened `file:///C:/...`, left 5 legacy Start Menu/Desktop icons | Installs/upgrades into `BFM_Delta` (preserves `telemetry.db`), purges all legacy BFM icons on install/upgrade, creates 1 Delta icon + `BFM_Delta_Server.lnk`, always opens `http://127.0.0.1:8999/` |

---

## Delta Visual Showcase (`delta.00.01.0006`)

| `01-FULL SCAN` (12 Usage-Ordered Tabs) | `10-CONFIG` (Family `SELECT`/`EDIT`/`DELETE` & Cell/Watch Hub) |
| :---: | :---: |
| ![Delta 01-FULL SCAN](presentation/images/delta_01_fullscan.png) | ![Delta 10-CONFIG](presentation/images/delta_10_config.png) |

| `02-MEALS` (Unified Meals & Journal) | `04-EXERCISE` (Exercise & `0xD3`/`0xD4`) | `11-DATA LOG` (Exports, SQL & BLE Log) |
| :---: | :---: | :---: |
| ![Delta 02-MEALS](presentation/images/delta_02_meals.png) | ![Delta 04-EXERCISE](presentation/images/delta_04_exercise.png) | ![Delta 11-DATA LOG](presentation/images/delta_11_datalog.png) |

| `BFM1` Digital (`HH:MM:SS`) | `BFM2` Chrono (Dark) | `BFM3` Chrono (Inverted) | Live Perimeter Chronometer |
| :---: | :---: | :---: | :---: |
| ![BFM1](presentation/images/charlie_bfm1.png) | ![BFM2](presentation/images/charlie_bfm2.png) | ![BFM3](presentation/images/charlie_bfm3.png) | ![Chronometer](presentation/images/charlie_chronometer_live.png) |

---

## Core Platform Capabilities (Delta `delta.00.01.0006`)

### 1. Shape-50 Dial Engine, 9-File ROM Dump & Slot 5 vs. Slot 6 Architecture
Delta implements full read/write JieLi AC701N RCSP (`0000AE00` / `AE01` / `AE02`) protocol support directly in BFM Server WebBLE (plus PC Python Bleak fallback — **zero Watch BLE on Android Cell**):

- **Complete 9-File Model 5010 NOR Flash Dump (`240x284`, `W002`)**: Extracted and CRC-16 verified `KONE` (`4,058,592 B`, `0x1BEA`), `FONT` (`2,089,984 B`, `0x6E4D`), `SIDEBAR` (`250,288 B`, `0xAFC3`), and all 6 stock `.watch` dials (`WATCH000`, `WATCH012`, `WATCH187`, `WATCH189`, `WATCH308`, `WATCH337`).
- **Explicit Slot 5 vs. Slot 6 Control**:

| Flash Slot | Watch Path | Binary Payload | Purpose & Hardware Behavior |
| :--- | :--- | :--- | :--- |
| **Slot 5 (Photo Overlay)** | `/WATCH000` | `/BGP_W000` (`172x200`) + `/BGP_W001` (`240x284`) | Custom photo wallpaper overlay preserving stock watch digital time/HR/Steps layout and factory Slots 1–4. |
| **Slot 6 (Custom `.watch`)** | `/WATCH129` | Complete 7-entry `.watch` container (`.sty` + `.res` + `.json` + preview) | Standalone custom binary dial replacing only the dynamic custom slot cleanly. Supports dual-layer hand suppression (`BFM1`) or live analog hands `(120,142)` + live `12x18` `h`/`m`/`heart`/`step` (`BFM2`/`BFM3`). |

### 2. Definitive RTOS Proof & Multi-Model Hardware Matrix (`5010` + `H8 5115`)
- **17 Native Firmware Bindings**: Reverse-engineering all 6 ROM `.sty` scene graphs confirmed closed RTOS firmware lacks native optical `mg/dL` rendering (`ampm`, `bat`, `bat_pre`, `ble`, `btn_hr`, `btn_spt`, `cal`, `dist`, `heart`, `none`, `rtc`, `sprg`, `step`, `u_weath`, `wea_map`, `weather`, `week`), so BFM synthesizes real-time telemetry onto custom Shape-50 faces cleanly over RCSP.
- **`0xA7` Capability Analyzer, Family Silos & `0xD4` Walk Mode**: Supports multi-user households (`TRIAD`, `WATCH_ONLY`, `PHONE_ONLY`) with full `SELECT`/`EDIT`/`DELETE` CRUD in `10-CONFIG`, strict `0xA1` RX gating, and 60-sample/hr `0xD4` Workout streams inside `04-EXERCISE` and `05-REPORTS`.

---

## Unified Gold-Standard Documentation Suite (13 PDFs + Markdown + HTML)

Every Delta technical specification is strictly independent open-source (`delta.00.01.0006`); our formal partnership proposal lives separately inside [`GOOGLE_LEADERSHIP_PRIMER.md`](docs/GOOGLE_LEADERSHIP_PRIMER.md):

| Document | Format Editions | Scope & Key Contents |
| :--- | :--- | :--- |
| **112-Page Watchface Development Manual** | [PDF](docs/VEEPOO_Watchface_Development_Manual/VEEPOO_Watchface_Development_Manual.pdf) • [HTML](docs/VEEPOO_Watchface_Development_Manual/VEEPOO_Watchface_Development_Manual.html) • [MD](docs/VEEPOO_Watchface_Development_Manual/VEEPOO_Watchface_Development_Manual.md) | 16 vector SVGs, container binary math, PackBits `RU30`, `.sty`/`.res` byte layouts, 85-sprite table, Appendix A `BFM1` build lab |
| **BFM Runtime Execution Manual** | [PDF](docs/BFM_RUNTIME_EXECUTION_MANUAL.pdf) • [HTML](docs/BFM_RUNTIME_EXECUTION_MANUAL.html) • [MD](docs/BFM_RUNTIME_EXECUTION_MANUAL.md) | MIL-STD-882E / NASA-STD-8719.13 runtime audit, BLE packet state machine & Delta consolidation updates |
| **CMO Clinical Specification & Reporting Guide** | [PDF](docs/cmo_spec.pdf) • [Guide PDF](docs/VEEPOO_5010_CLINICAL_SPECIFICATION_AND_REPORTING_GUIDE.pdf) • [HTML](docs/cmo_spec.html) • [MD](docs/cmo_spec.md) | Physician clinical metrology monograph, 288-point cadence, GLUT4/ECG/BIA + Delta workflow |
| **Model 5010 Clinical Engineering Specification** | [PDF](docs/VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.pdf) • [HTML](docs/VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html) • [MD](docs/VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.md) | Transducer biophysics, GATT frame protocol, longitudinal targets & Delta Slot 5/6 architecture |
| **Smartwatch BLE & RCSP Protocol Specification** | [PDF](docs/VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.pdf) • [HTML](docs/VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html) • [MD](docs/VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.md) | Complete `0xFEE7` command reference, RCSP `0000AE00`, `0xA7`, `0xD4`, and Delta passive BLE guard |
| **Watch Reverse Engineering Report** | [PDF](research/watch_re_report.pdf) • [HTML](research/watch_re_report.html) • [MD](research/watch_re_report.md) | Raw `.sty` widget table, `17` firmware variable proof, and `watch_re_facts.json` extraction |
| **Functional Specification (Delta)** | [PDF](docs/bfm_diabetes_beta1_functional_specification.pdf) • [HTML](docs/bfm_diabetes_beta1_functional_specification.html) • [MD](docs/bfm_diabetes_beta1_functional_specification.md) | End-to-end functional requirements across 12 usage-ordered Delta tabs, Cell APK & Dial Engine |
| **Requirements & Architectural Spec** | [PDF](docs/bfm_diabetes_beta_requirements_specification.pdf) • [HTML](docs/bfm_diabetes_beta_requirements_specification.html) • [MD](docs/bfm_diabetes_beta_requirements_specification.md) | System architecture, SQLite schemas, zero-data invariants, and multi-user Family CRUD boundaries |
| **Master Test Plan** | [PDF](docs/bfm_beta1_master_test_plan.pdf) • [HTML](docs/bfm_beta1_master_test_plan.html) • [MD](docs/bfm_beta1_master_test_plan.md) | Six Sigma verification gates, Playwright UI checks, installer validation & CRC integrity tests |
| **Clinical Optical PPG Glucose vs. HbA1c Study** | [PDF](docs/clinical_glucose_study_and_a1c_analysis.pdf) • [HTML](docs/clinical_glucose_study_and_a1c_analysis.html) • [MD](docs/clinical_glucose_study_and_a1c_analysis.md) | Hematological HbA1c kinetics and `0x89 0x02` calibration offset (`70.0 mg/dL` anchor) |
| **Glucose Watches Market Intelligence** | [PDF](docs/glucose_watches.pdf) • [HTML](docs/glucose_watches.html) • [MD](docs/glucose_watches.md) | 2001–2026 wearable market analysis, regulatory history, and open-source positioning |
| **Executive Partnership Proposal (Requesting Google, Veepoo & FitAOS Support)** | [PDF](docs/GOOGLE_LEADERSHIP_PRIMER.pdf) • [HTML](docs/GOOGLE_LEADERSHIP_PRIMER.html) • [MD](docs/GOOGLE_LEADERSHIP_PRIMER.md) | Formal proposal requesting Google, Veepoo & FitAOS partnership and support |
| **Standalone `.HTM` Cross-Platform Proposal** | [PDF](docs/standalone_htm_cross_platform_architecture_proposal.pdf) • [HTML](docs/standalone_htm_cross_platform_architecture_proposal.html) • [MD](docs/standalone_htm_cross_platform_architecture_proposal.md) | Single-file portability, W11 Delta installer, 365-day local vault, and dual USB/FHIR backup |

---

## Operator Quickstart (Developer / Source Launch — Port `8999`)

```powershell
Set-Location D:\JVEEPOO\Delta\w11_htm_app
& 'D:\veepoo\tools\python\python.exe' -u server.py
```

Open **`http://127.0.0.1:8999/`** in Chrome/Edge (or launch the installed Windows shortcut `BFM Biometric Function Monitor (Delta)`).

### Session Trajectory Logs (`.jsonl`)
Complete unedited AI conversation trajectories for reproducible scientific auditing live under [`session_logs/transcript.jsonl`](session_logs/transcript.jsonl) and [`session_logs/transcript_full.jsonl`](session_logs/transcript_full.jsonl).

---

> [!CAUTION]
> **RESEARCH & CLINICAL DISCLAIMER**  
> This software is experimental open-source assistive research software for wellness tracking and diabetes self-help education. It is **not an FDA-cleared continuous glucose monitor (CGM)** and must **never** be used to diagnose disease or calculate/adjust insulin doses. Always rely on prescription glucometers or cleared CGMs and consult your attending physician or endocrinologist for clinical decisions.
