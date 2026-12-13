# BFM Biometric Function Monitor — Watch Reverse Engineering & Architecture Audit (Charlie)

**Document ID:** `CHARLIE-RE-001` | **Target Branch:** `charlie` (`charlie.00.01.0001`)  
**Pioneer, Inventor & System Architect:** The Author | **Corporate & Tech Independent:** Open-Source (Local Open-Source Nutrition Estimator)  
**Scope:** Strictly Read-Only Binary, Protocol, and OTA Feasibility Audit (Zero Firmware Modifications / Zero Watch Flashing)

---

## 1. Executive Summary

The **BFM Biometric Function Monitor** Charlie R&D track audited the Model 5010 Model `5010` (`00.16.16.00`), Model 5010/`H8` Model `5115` (`00.136.2.0`), JieLi Shape-50 `.watch` cloud dial containers, and the public Model 5010 OTA check interface (`checkVersionAndFile`) to establish:
1. Exact watch flash/storage budgets, multi-day retention boundaries, and battery life envelope.
2. Normal 5-minute background sensing versus Exercise / Walk Mode (`0xD3` / `0xD4`) 1-minute (60 samples/hour) resolution.
3. Why Beta's Nordic `F0030001` / `DOOG` Shape-4 dial uploader failed on the `5010`, and how Shape-50 JieLi RCSP (`0000AE00`/`AE01`/`AE02`) + FatFS `bgp_w000` / `bgp_w001` succeeds.
4. Whether native watch firmware can render live blood glucose via a `.watch` widget binding vs. dynamic `bgp_w001` canvas composition.

---

## 2. Verified Hardware Telemetry & Battery Storage Profile (Model 5010 & 5115)

Extracted directly from `0xA7` Packages 1–5 (`vp_aa.java`) and decompiled Model 5010 protocol classes (`vp_cs.java`, `vp_dc.java`, `Rect240284QFNWatchUIType.java`):

| Parameter | Model 5010 Model 5010 (`VEE_5010`) | Model 5010 H8 / VX01 (`VEE_5115`) | Engineering Significance |
| :--- | :--- | :--- | :--- |
| **Firmware Reported on 0xA1** | `00.16.16.00` | `00.136.2.0` | Both expose identical Protocol v5 (`originProtocolVersion = 5`) |
| **Display SoC & CPU Type** | JieLi (`cpuType = 1`) | JieLi (`cpuType = 1`) | Routes custom watch faces through JieLi RCSP `0000AE00` / FatFS |
| **Dial Geometry (`shapeId`)** | Shape `50` (`240x284` Rect) | Shape `50` (`240x284` Rect) | Thumbnail `bgp_w000` = `172x200` (outer) / `152x180` (inner); Hero `bgp_w001` = `240x284` |
| **Max Custom Dial Flash** | `600,960 B` (~586.9 KB) | `600,960 B` (~586.9 KB) | Single active custom slot on watch; BFM server stores unlimited library |
| **Rolling Telemetry Flash** | `watchDataDay = 3` days (`0xDF`) | `watchDataDay = 3` days (`0xDF`) | `288` 5-min epochs/day = `864` epochs before circular overwrite |
| **Sport / Walk Mode Buffer** | `sportModelDay = 3` (`sportModelType = 3`) | `sportModelDay = 3` (`sportModelType = 3`) | Binary `0xD4` sessions (42-byte header + 16 bytes/minute item) |
| **Sensor Tags (`0xA7`)** | Glucose=4, ECG=6, Temp=4, BC=1, BIA=1 | Glucose=4, ECG=6, Temp=4, BC=1, BIA=1 | Full 12-channel biometric equivalence once `0xA1` RX ACK succeeds |
| **Battery Envelope (Full Charge)** | ~5–7 days normal (5m auto) / ~24–48 hrs heavy active walk + continuous 1Hz sensing | ~5–7 days normal / ~24–48 hrs heavy active walk | High-frequency PPG LEDs + BLE streaming increase current draw during workouts |

---

## 3. Normal Mode vs. Exercise / Walk Mode (`0xD3` / `0xD4`) Sampling Comparison

| Sensing Regime | Trigger Opcode | Samples / Hour | Per-Sample Payload (`vp_cs.java`) | Fields Captured & Stored in BFM Charlie |
| :--- | :--- | :--- | :--- | :--- |
| **Normal Autonomous (`0xDF`)** | Automatic + `0xDF` pull | **12 samples/hr** (every 5 min) | 244-byte origin frames | Steps/5m, Wear flag, HR, SpO2, BP, Optical Glucose, Skin Temp, R-R, Breath Rate, MET |
| **Exercise / Walk Mode (`0xD3`/`0xD4`)** | Watch Workout menu -> Start, pulled via `0xD3 0x01` | **60 samples/hr** (every 1 min) | 42-byte session header (`crc`, `sportType`, `startTime`, `stopTime`, totals) + **16 bytes/minute** | Minute-level HR (`bpm`), `steps_min`, `distance_m`, `kcal_min`, `sport_load`, `is_paused`, plus `HOUR EXPAND` zoom overlay |

---

## 4. Shape-50 Cloud `.watch` Binary Container Dissection

Direct inspection of `240X284JL129.watch` (`117,360 B`), `240X284JL175.watch` (`138,032 B`), and `240X284JL178.watch` (`92,208 B`) fetched from `https://www.vphband.com:9001/api/system/getthemes?dialShape=50&binProtocol=2&maxLength=600960&deviceNumber=5010`:

| Container Offset / Section | Observed Value / Structure | Purpose |
| :--- | :--- | :--- |
| `0x00 .. 0x0F` | 4 x Little-Endian `uint32` (`crc/id`, `0x20` hdr len, `payload_len`, `0xff03` version) | JieLi Shape-50 container envelope |
| `0x30` .. `0xD0` Index Table | `index.idx`, `watchXXX.sty`, `watchXXX.res`, `watchXXX.str`, `watchXXX.view`, `watchXXX.json` | Embedded UI scene graph, bitmaps, string table & style descriptor |
| Extracted Widget / Resource Tokens | `week`, `wea_map`, `heart`, `slow`, `btn_bg`, `RU30` | Standard watch-UI bindings (day, weather, HR, buttons); **no glucose widget ID exposed** |
| Trailing JSON Descriptor | `{"prj_uuid": "22222222-2222-2222-2222-222222222222", "version_id": "W002"}` | JieLi watch project manifest |

---

## 5. Read-Only Model 5010 OTA Endpoint Check & Firmware Extension Assessment

1. **Read-Only OTA Probe Results (`parse_jieli_watch.py`)**:
   - `GET http://api.utech.com/app/firmware/checkVersionAndFile?deviceNumber=5010&version=00.16.16.00` returned HTTP `200` body `OK` (no public unsigned OTA image returned).
   - `GET http://api.utech.com/app/firmware/checkVersionAndFile?deviceNumber=5115&version=00.136.2.0` returned HTTP `200` body `OK` (no public unsigned OTA image returned).
   - `https://www.vphband.com:9001/api/firmware/checkVersionAndFile?...` returned HTTP `404` on both models.
2. **Firmware API Extension Conclusion (Steps -> Glucose Display)**:
   - Decompiled Android SDK (`vpprotocol` + `vp_dc.java` + `vp_cj.java`) acts purely as a BLE GATT & JieLi FatFS transport client.
   - Native `.watch` widget bindings (`steps`, `heart`, `kcal`, `distance`) resolve inside compiled JieLi RTOS C code inside the watch MCU, where the widget-value dispatcher does not expose a native BLE-writable glucose data slot ID in stock `00.16.16.00`.
   - Modifying the MCU binary itself without Shenzhen JieLi AC701N C source & bootloader keys carries permanent brick risk and is quarantined by **Charlie Safety Policy (Read-Only RE)**.
   - **Verified Operational Solution in Charlie**: Compose a `240x284` canvas bitmap (`bgp_w001`) embedding the latest BFM Optical Glucose (`mg/dL`) and Steps alongside the `172x200` thumbnail (`bgp_w000`), store in Charlie's Unlimited Server Dial Library, and manage watch-face transfers exclusively from BFM Server over PC Bleak JieLi RCSP (`0000AE00`, requiring PC-side RCSP auth implementation) with zero firmware brick risk and zero Watch BLE on Cell.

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
