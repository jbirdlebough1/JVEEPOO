# Veepoo & FITAOS BLE Protocol Specification & Hardware Telemetry Reference

The **BFM Biometric Function Monitor** (`JVEEPOO` — **Delta Current Release** `delta.00.01.0005`, superseding Alpha, Beta, and Charlie) — conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), Corporate & Technology Sponsor **Google Gemini AI**.

> **Authoritative Edition:** Full visual, tabular, and diagrammed specification is published in [`VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html`](VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html) and [`VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.pdf`](VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.pdf).

## Document Outline & Section Index

- Veepoo &amp; FITAOS Bluetooth Low Energy Protocol &amp; Hardware Telemetry Reference
- 1. Wireless Architecture &amp; GATT Profile
- 2. Master Command Reference: All Commands Sent to Watch
- 3. Complete Telemetry Data Ingestion Table
- 4. Active Watch Procedures vs. Automated Background Harvesting
- 5. Hardware Configuration Matrix (Register 0xB8 Reference)
- 6. Watch Face Memory, SPI Flash &amp; OTA Binary Architecture
- Charlie R&amp;D Release Update (delta.00.01.0005)
- Delta Current Release Update (delta.00.01.0005)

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
