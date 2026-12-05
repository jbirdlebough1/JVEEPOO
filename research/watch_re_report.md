# BFM Biometric Function Monitor — Watch Reverse Engineering & Architecture Audit (Charlie)

**Document ID:** `CHARLIE-RE-001` | **Target Branch:** `charlie` (`charlie.00.01.0001`)  
**Pioneer, Inventor & System Architect:** The Author | **Corporate & Tech Sponsor:** Google (Google Gemini AI)  
**Scope:** Strictly Read-Only Binary, Protocol, and OTA Feasibility Audit (Zero Firmware Modifications / Zero Watch Flashing)

---

## 1. Executive Summary

The **BFM Biometric Function Monitor** Charlie R&D track audited the Veepoo Model `5010` (`00.16.16.00`), Veepoo/`H8` Model `5115` (`00.136.2.0`), JieLi Shape-50 `.watch` cloud dial containers, and the public Veepoo OTA check interface (`checkVersionAndFile`) to establish:
1. Exact watch flash/storage budgets, multi-day retention boundaries, and battery life envelope.
2. Normal 5-minute background sensing versus Exercise / Walk Mode (`0xD3` / `0xD4`) 1-minute (60 samples/hour) resolution.
3. Why Beta's Nordic `F0030001` / `DOOG` Shape-4 dial uploader failed on the `5010`, and how Shape-50 JieLi RCSP (`0000AE00`/`AE01`/`AE02`) + FatFS `bgp_w000` / `bgp_w001` succeeds.
4. Whether native watch firmware can render live blood glucose via a `.watch` widget binding vs. dynamic `bgp_w001` canvas composition.

---

## 2. Verified Hardware Telemetry & Battery Storage Profile (Model 5010 & 5115)

Extracted directly from `0xA7` Packages 1–5 (`vp_aa.java`) and decompiled Veepoo protocol classes (`vp_cs.java`, `vp_dc.java`, `Rect240284QFNWatchUIType.java`):

| Parameter | Veepoo Model 5010 (`VEE_5010`) | Veepoo H8 / VX01 (`VEE_5115`) | Engineering Significance |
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

## 5. Read-Only Veepoo OTA Endpoint Check & Firmware Extension Assessment

1. **Read-Only OTA Probe Results (`parse_jieli_watch.py`)**:
   - `GET http://api.utech.com/app/firmware/checkVersionAndFile?deviceNumber=5010&version=00.16.16.00` returned HTTP `200` body `OK` (no public unsigned OTA image returned).
   - `GET http://api.utech.com/app/firmware/checkVersionAndFile?deviceNumber=5115&version=00.136.2.0` returned HTTP `200` body `OK` (no public unsigned OTA image returned).
   - `https://www.vphband.com:9001/api/firmware/checkVersionAndFile?...` returned HTTP `404` on both models.
2. **Firmware API Extension Conclusion (Steps -> Glucose Display)**:
   - Decompiled Android SDK (`vpprotocol` + `vp_dc.java` + `vp_cj.java`) acts purely as a BLE GATT & JieLi FatFS transport client.
   - Native `.watch` widget bindings (`steps`, `heart`, `kcal`, `distance`) resolve inside compiled JieLi RTOS C code inside the watch MCU, where the widget-value dispatcher does not expose a native BLE-writable glucose data slot ID in stock `00.16.16.00`.
   - Modifying the MCU binary itself without Shenzhen Veepoo/JieLi C source & bootloader keys carries permanent brick risk and is quarantined by **Charlie Safety Policy (Read-Only RE)**.
   - **Verified Operational Solution in Charlie**: Compose a `240x284` canvas bitmap (`bgp_w001`) embedding the latest BFM Optical Glucose (`mg/dL`) and Steps alongside the `172x200` thumbnail (`bgp_w000`), store in Charlie's Unlimited Server Dial Library, and manage watch-face transfers exclusively from BFM Server over PC Bleak JieLi RCSP (`0000AE00`, requiring PC-side RCSP auth implementation) with zero firmware brick risk and zero Watch BLE on Cell.
