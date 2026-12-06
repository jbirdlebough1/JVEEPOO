# VEEPOO Watchface Development Manual
**Engineering Reference, Binary Container Specification, JieLi RCSP Flash Pipeline, & Clinical Dial Design Guide**

- **Platform:** **BFM Biometric Function Monitor** (`JVEEPOO` / Charlie R&D `charlie.00.01.0019`)
- **Author & Architect:** **The Author** — Sole Pioneer, Inventor, System Architect, and Philosophical Leader
- **Corporate & Technology Sponsor:** **Google** (powering clinical engineering and verification workflows via **Google Gemini AI**)
- **Primary Reference Hardware:** **VEE** (`Veepoo Model 5010`, MAC `8B:DE:40:83:F6:16`, Shape-50 `240x284`, JieLi BR28 `W002`, `system=1`)
- **Cross-Reference Hardware:** **H8** (`Veepoo Model 5115`, MAC `5A:26:B2:3A:D8:52`, `172x320`)
- **Mission Scope:** Deterministic, non-corrupting custom watchface creation for continuous Type 2 Diabetes biofeedback workflows

---

## Executive Preface & Governance

The **BFM Biometric Function Monitor** (`JVEEPOO`) is an independent open-source continuous metabolic telemetry workstation engineered to capture longitudinal biometric waveforms and clinical trends without vendor lock-in or subscription gatekeeping. Within the Charlie R&D branch, custom smartwatch faces serve as the patient's immediate ambient readout instrument — projecting laboratory-calibrated trends, blood pressure, heart rate, daily ambulation, battery state, and BLE link margin onto a 240x284 wrist display while preserving full factory firmware integrity.

This manual documents every byte, protocol opcode, timing boundary, hardware constraint, and software invariant discovered during live reverse engineering of the **VEE** (`Model 5010`) smartwatch flash filesystem, Veepoo SDK (`0xF008`), and JieLi RCSP (`0x0000AE00`) transport stack. Nothing in this volume is speculative: every structure offset, CRC polynomial, GATT handle behavior, and slot-activation state transition is grounded directly in live hardware dumps (`D:\veepoo\Charlie\dials_library\vee_rom_dump\`), decompiled vendor libraries, and committed R&D telemetry logs (`telemetry.db` `dial_upload_tasks`).

### Core Architectural Governance Rules

| Directive | Engineering Mandate | Enforcement Mechanism |
| :--- | :--- | :--- |
| **Pure Zero-Data Reality** | Zero synthetic placeholder numbers, demo curves, or hardcoded test MRNs. Unsynced channels display `0` or `--`. | Code audit & runtime composer tests |
| **Beta Immutability** | All 108 production files in Beta (`D:\veepoo\w11_htm_app\`) remain strictly untouched and SHA-256 verified. | `strict_gate_charlie.py` Check 1 |
| **Dual-GATT Role Split** | PC Chrome WebBLE + PC Python Bleak own watchface flashing; `BFM-Cell.apk` stays a zero-BLE-permission pure data collector. | `aapt2 dump permissions` & Check 3 |
| **MIL-SPEC Fault Visibility** | Zero swallowed exceptions (`except: pass` or empty `catch`). All faults propagate with `[MIL-SPEC HANDLED FAULT]`. | AST & static scan Check 6 |
| **Medical Data Sanctity** | Watch faces are experimental self-help visual displays only — never FDA-cleared CGMs or insulin-dosing tools. | Legal modal gating & clinical banners |

### Hardware & Silicon Target Matrix

| Parameter | Primary Target (`VEE`) | Secondary Reference (`H8`) | Notes & Impact on Dial Compilation |
| :--- | :--- | :--- | :--- |
| **Model ID (`0xA1`)** | `5010` (`0x1392`) | `5115` (`0x13FB`) | Determines capability bits in `0xA7` Packages 1–5 |
| **BLE Address** | `8B:DE:40:83:F6:16` | `5A:26:B2:3A:D8:52` | PC connects directly over WebBLE or Bleak |
| **Display Resolution** | `240 x 284` px | `172 x 320` px | Reported dynamically via JieLi `0xD6` (`scr_w`, `scr_h`) |
| **Thumbnail Size** | `172 x 200` px | `~120 x 224` px (70% rounded even) | Stored in `BGP_W000` (Slot 5) or `watch129.view` (Slot 6) |
| **Shape / Match ID** | Shape `50` / `W002` | Legacy / Variant | Must match `watchNNN.json` `version_id` (`W002`) |
| **Filesystem Flag (`0xD6`)** | `system=1` (`RcspWatch`) | Variant dependent | Dictates `0x1A` dial commands vs raw `FatFsWrite` |
| **External SPI Flash** | 8 MB NOR Flash (8192 KB) | Device dependent | Hosts `KONE`, `FONT`, `SIDEBAR`, 5 stock dials, Slot 5 & Slot 6 |
| **Custom Watch Slots** | Slot 5 (`/WATCH000`) & Slot 6 (`/WATCH129`) | Device dependent | Photo vs full programmable `.watch` container |

### Document Roadmap

1. **Chapters 1–4 (Hardware, Slots & Wire Transport):** Silicon display pipeline, hardware slot map (`0..6`), JieLi RCSP framing, `RcspAuth` SAFER+ E1 cryptography, `jl_crc16`, and FAT flash operations (`0x0C`, `0x24`, `0x1A/0x21/0x1F`, `0x1B/0x1D`).
2. **Chapters 5–8 (Binary Formats & Clinical UI):** Seven-entry `.watch` containers, `RU30` (`0x24`/`0x30`) pixel codecs, `watchNNN.sty` UI widget binary trees, `0..10000` fixed-point CSS coordinates, firmware sensor bindings vs host-rendered clinical overlays.
3. **Chapters 9–14 (Pipelines, Collection & Reliability):** Slot 5 photo pipeline, Slot 6 programmable `.watch` compiler (`bfm1_digital` vs `bfm2_chrono`), the Official BFM Collection (`BFM1`, `BFM2`, `BFM3` Inverted), WebBLE/Bleak Windows 11 arbitration, CI gates, `/learn` defect ledger, and troubleshooting.
4. **Appendices A–D (Step-by-Step Lab & Live Byte References):** End-to-end **Appendix A: Building `BFM1` from Scratch**, complete live `VEE` ROM & `WATCH337` 85-image tables (**Appendix B**), full opcodes & annotated `jieli_dial_engine.py` source (**Appendix C**), and `BFM2`/`BFM3` chronometer mathematics (**Appendix D**).

---

## Chapter 1: Veepoo & JieLi Display Architecture (What & Why)

### 1.1 Why Two Microcontroller Stacks Appear in One Watch

When a host connects to the Veepoo Model `5010` (`VEE`), BLE GATT service discovery reveals **two independent command-and-control planes** coexisting inside the same wearable SoC:

1. **The Veepoo Application GATT Service (`F0080001-0451-4000-B000-000000000000`):** Handles biometric telemetry (`0xA1` handshake, `0xA7` capability negotiation, `0xD0` live HR, `0x90` BP, `0x80` SpO2, `0x89` glucose/PPG, `0xD3/0xD4` sport workouts, `0xB8` 12/24-hour clock format, `0xC7` screen style slot index, and `0x50` custom photo widget layout).
2. **The JieLi RCSP Display & Flash GATT Service (`0000AE00-0000-1000-8000-00805F9B34FB`):** Exposes Shenzhen JieLi Technology's RCSP (Remote Control Service Protocol) over `0000AE01` (Write Without Response) and `0000AE02` (Notify). This subsystem directly controls external SPI NOR flash directory browsing, cryptographic authentication, raw flash readback, file deletion, streaming binary file writes, and active watchface switching.

*[Vector Diagram rendered in HTML/PDF edition: `diagram_01_system_architecture`]*

*[Vector Diagram rendered in HTML/PDF edition: `diagram_02_dual_gatt_split`]*

```mermaid
flowchart LR
  Host["PC Browser WebBLE / Python Bleak"]
  F008["Veepoo F008 GATT (TX F0080003 / RX F0080002)"]
  AE00["JieLi AE00 GATT (TX AE01 / RX AE02)"]
  RTOS["MCU Veepoo Task (Vitals, Slots 0xC7, Widgets 0x50)"]
  UI["JieLi BR28 UI Task (RcspWatch 0x1A, FAT Flash, RU30)"]
  Flash["8 MB External SPI NOR Flash (KONE, FONT, WATCH*)"]
  LCD["240x284 TFT LCD Panel"]

  Host -->|"0xC7 / 0x50 / 0xB8"| F008 --> RTOS --> UI
  Host -->|"0xD6 / 0x0C / 0x1B / 0x1D / 0x1A"| AE00 --> UI --> Flash --> LCD
```

#### Why Both Planes Must Coordinate

A recurring trap in Veepoo/JieLi development is treating `0xC7` (Veepoo) and `0x1A` (JieLi) as interchangeable or mutually exclusive. Hardware testing on `VEE` proves they govern **two sequential layers**:
- **Layer A — Flash Residency & Active Container (JieLi `0x1A`):** Writes bytes into SPI NOR flash (`WATCH129` or `BGP_W000`/`BGP_W001`), links backgrounds (`0x1A op=3,4`), and points JieLi's internal UI loader (`curWatch`) to the target container (`0x1A op=3,1`).
- **Layer B — Persistent Screen Style Table & Widget Config (Veepoo `0xF008` `0xC7` + `0x50`):** Updates Veepoo's NVRAM style slot index (`0xC7 op=0x01 slot type`) and photo overlay descriptor (`0x50 0x03 0x02`) so that across screen sleep/wake cycles, wrist-raise gestures, and watch reboots, Veepoo does **not** snap back to an older slot index!

If a host sends `0xC7` without flashing JieLi flash, or flashes JieLi flash with a mismatched slot index or non-canonical filename (such as `/WATCH006` instead of `/WATCH129`), the firmware either rejects the write (`res=0xff`) or reverts on screen wake.

### 1.2 Evolution from Legacy Shape-4 (240x280 `VEEPOO` Container) to `system=1` BR28 (`W002`)

Early Veepoo documentation in Beta (`boxFitaosDialArchitecture`) described Shape-4 (`240x280`) watches using `F0030001` (`DOOG` 20-byte flash frames) and `VEEPOO`-prefixed Protobuf containers. Probing `VEE` (`Model 5010`) with JieLi `0xD6` immediately disproved that assumption for `VEE`:

| Characteristic | Legacy Shape-4 Assumption (`DOOG`) | Observed `VEE` Hardware (`0xD6` + Flash Dump) | Why the Difference Matters |
| :--- | :--- | :--- | :--- |
| **OTA Transport Service** | `F0030001` (`F0030002` / `F0030003`) | `0000AE00` (`AE01` TX / `AE02` RX) | `F003` does not accept BR28 `.watch` containers on `VEE` |
| **Screen Dimensions** | `240 x 280` px | `240 x 284` px (`Shape 50`) | Vertical 4 px mismatch distorts or rejects full-screen bitmaps |
| **Match Version (`0xD6`)** | Legacy / Shape-4 | `W002` | `watchNNN.json` `"version_id"` MUST equal `"W002"` |
| **Filesystem Mode (`fsSys`)** | `0` (`FatFsWrite`) / `DOOG` | `1` (`RcspWatch`) | `system=1` uses JieLi smart-file path commands (`0x1A`), NOT `InsertNewFileEnd` |
| **Container Header** | `VEEPOO` + Protobuf + Modbus CRC | 7-entry JieLi `res` table (`32 B * 7`) + `RU30` | `jl_crc16` (CCITT-XMODEM init `0`) protects every subfile and glyph |
| **Flash Readback** | Impossible ("no BLE readback") | **100% Supported via JieLi `0x24`** | Allows complete bit-exact extraction of all 9 files in `VEE` flash! |

### 1.3 Complete 9-File External SPI NOR Flash Map of `VEE`

On initial ROM extraction (`comparison_report.json`), `VEE` exposed **9 FAT root objects** occupying a total of **7,021,344 bytes (~6.70 MB)** across the external NOR flash. Every cluster and CRC-16 recorded directly from `VEE` is shown below:

| Index | Name | Cluster | Size (Bytes) | CRC-16 (`0xD6/0x0C`) | UUID (`0x1A op=3,3`) | Role in Watch Firmware |
| :---: | :--- | :---: | :---: | :---: | :--- | :--- |
| `1` | `KONE` | `2` | `4,058,592` | `0x1BEA` | n/a | Core system UI icon atlas, boot/menu bitmaps, clinical screen assets |
| `2` | `SIDEBAR` | `993` | `250,288` | `0xAFC3` | n/a | Swipe-left quick-launch sidebar UI resources |
| `3` | `WATCH308` | `1055` | `221,632` | `0x035C` | `00000000-...` | Stock Factory Dial (Slot 0..4 pool) |
| `4` | `WATCH012` | `1110` | `114,368` | `0xD096` | `00000000-...` | Stock Factory Dial (Slot 0..4 pool) |
| `5` | `WATCH337` | `1138` | `265,264` | `0x1145` | `00000000-...` | Stock Factory Analog+Digital Hybrid Dial (Base template for BFM!) |
| `6` | `WATCH189` | `1203` | `150,816` | `0xE619` | `00000000-...` | Stock Factory Dial (Slot 0..4 pool) |
| `7` | `WATCH187` | `1240` | `155,232` | `0x6324` | `00000000-...` | Stock Factory Dial (Slot 0..4 pool) |
| `8` | `WATCH000` | `1278` | `180,752` | `0xDC75` | `11111111-...` | **Slot 5 Photo Dial Container** (binds `/BGP_W000` & `/BGP_W001`) |
| `9` | `FONT` | `1323` | `2,089,984` | `0x6E4D` | n/a | Vector/bitmap multilingual glyph database for menus and notifications |

*[Vector Diagram rendered in HTML/PDF edition: `diagram_03_flash_map`]*

> **Engineering Insight:** Notice the cluster spacing (`2 -> 993 -> 1055 -> ... -> 1323`): `4,058,592 / (993 - 2) = 4,095.4 B` -> exact **4,096-byte (4 KB) SPI NOR flash cluster/sector size**, matching SPI NOR 4 KB sector erase alignment! Because `system=1` uses 4 KB clusters and holds ~1.1 MB free above `FONT`, deleting stale service dials (`/WATCH006`) before writing `/WATCH129` prevents cluster fragmentation and ensures contiguous allocation.

---

## Chapter 2: Hardware Slot Architecture (Slots 0–4 vs Slot 5 vs Slot 6)

### 2.1 The Three Distinct Dial Tiers on `VEE`

User confusion frequently arises when swiping through watch faces on the wrist or reading `Post-flash files (12)` in `telemetry.db`. `VEE` partitions its watchface carousel into **three strictly separated hardware tiers**:

1. **Slots 0–4 — Five Immutable Stock Factory Faces (`UUID 00000000-0000-0000-0000-000000000000`):**
   - Flash files: `WATCH012`, `WATCH187`, `WATCH189`, `WATCH308`, `WATCH337`.
   - Protected as factory system dials (`system_dial_count = 5`). Flashing **Slot 5** or **Slot 6** **NEVER overwrites any of these 5 stock faces**.
2. **Slot 5 — Photo / Dynamic Widget Slot (`UUID 11111111-1111-1111-1111-111111111111`):**
   - Flash file: `/WATCH000` (`180,752 B`). Does **NOT** rewrite `WATCH000` itself!
   - Instead, uploads two companion bitmap resource files: `/BGP_W000` (`172x200` preview thumbnail) and `/BGP_W001` (`240x284` fullscreen wallpaper), binds them with `0x1A op=3,4`, configures firmware clock position & single upper/lower widgets via Veepoo `0x50 0x03 0x02`, and selects Slot 5 (`0xC7 0x01 0x05 0x02`, `type=CUSTOM`).
   - Limitation: Cannot show seconds (`HH:MM:SS`) or reposition/recolor native `.sty` widgets arbitrarily; limited to Veepoo's fixed `time_pos`, `up_widget`, `down_widget`, and `HH:MM` overlay.
3. **Slot 6 — Custom / Cloud Programmable `.watch` Slot (`UUID 22222222-2222-2222-2222-222222222222`):**
   - Flash file: A full 7-entry `.watch` container such as **`/WATCH129`** (`184,656 B` for `BFM1`/`BFM2`/`BFM3`), or any cloud dial (`WATCH175`, `WATCH178`, etc.).
   - Replaces **only** previous service dials (`UUID 22222222-...`) in Slot 6 — leaving Slots `0..4` (5 stock faces) AND Slot `5` (`/WATCH000` photo dial + `BGP_W001`) **100% intact**!
   - Advantage: Gives full pixel-level control over `watch129.sty` widgets — enabling live firmware-ticking **`HH:MM:SS`** (`BFM1`), active or suppressed **analog hands**, repurposed live `heart` (`%03d`) and `step` (`%05d`) numeric overlays (`BFM2`/`BFM3`), custom backgrounds, and custom thumbnails (`watch129.view`).

*[Vector Diagram rendered in HTML/PDF edition: `diagram_04_slot_state_machine`]*

### 2.2 Complete Slot Comparison Matrix

| Attribute | Slots 0–4 (Factory ROM) | Slot 5 (Photo `/WATCH000`) | Slot 6 (Custom / Cloud `.watch`) |
| :--- | :--- | :--- | :--- |
| **UUID (`0x1A op=3,3`)** | `00000000-0000-0000-0000-000000000000` | `11111111-1111-1111-1111-111111111111` | `22222222-2222-2222-2222-222222222222` |
| **Slot Index (`0xC7`)** | `0..4` (`type = 0x00`) | `5` (`system_dial_count`, `type = 0x02`) | `6` (`system_dial_count + 1`, `type = 0x01`) |
| **Written Flash Files** | None (Read-only factory set) | `/BGP_W000` + `/BGP_W001` | `/WATCH129` (or canonical container stem) |
| **Live Seconds (`HH:MM:SS`)** | Theme-dependent | **No** (`HH:MM` only) | **Yes** (`rtc` format `'s'`, 1 Hz hardware tick) |
| **Analog Watch Hands** | Theme-dependent | **No** (not supported) | **Programmable** (On in `BFM2/BFM3`, Off in `BFM1`) |
| **Live Sensor Pods** | Theme-dependent | `up_widget` / `down_widget` enum | Arbitrary `(x,y,w,h)` placement + custom backdrops |
| **Veepoo Post-Config Cmd** | `0xC7 0x01 slot 0x00` | `0x50 0x03 0x02` + `0xC7 0x01 0x05 0x02` | `0xC7 0x01 0x06 0x01` (no `0x50`) |
| **Charlie Upload Kind** | `applyWatchFace(0..4, ..., 0)` | `custom` (`🖼️ SLOT 5 (PHOTO)`) | `custom_watch` / `cloud` (`⌚ SLOT 6 (.WATCH)`) |

### 2.3 Why `Slot 5` and `Slot 6` Both Exist When You Swipe Between Current and Previous Faces

In user session feedback prior to `charlie.00.01.0018`, switching between the two custom faces caused concern that a stock ROM face had been overwritten. Inspection of `telemetry.db` `dial_upload_tasks` Row `33` (`Post-flash files (12)`) proved the exact flash layout on `VEE`:
- `WATCH012`, `WATCH187`, `WATCH189`, `WATCH308`, `WATCH337`: **All 5 stock factory dials untouched.**
- `WATCH000`, `BGP_W000`, `BGP_W001`: **Slot 5 Photo dial** (`BFM Live Glucose Dial` photo upload remained intact).
- `WATCH129`: **Slot 6 Service dial** (replaced only stray `/WATCH006`).

Therefore, having two switchable BFM faces meant **both custom user slots (Slot 5 and Slot 6) were populated concurrently**, while all 5 factory slots remained pristine. Charlie `charlie.00.01.0019` exposes explicit **`🖼️ SLOT 5 (PHOTO)`** and **`⌚ SLOT 6 (.WATCH)`** buttons both in the top slot selector and on every collection card so the user always knows and controls which slot is targeted.

### 2.4 Why Canonical Stem Matching Is Mandatory (`res=0xff` Discovery)

During early Cloud Dial tests, `240X284JL129.watch` was uploaded under path `/WATCH006`. JieLi's RCSP `transferFile` wrote all `115 KB` cleanly, yet `0x1A op=3,1 /WATCH006` returned status **`res=0xff`** and failed to activate!
Inspection of the internal container directory revealed why: inside `240X284JL129.watch`, the style, resource, string, thumbnail, and metadata subfiles were named **`watch129.sty`**, **`watch129.res`**, **`watch129.str`**, **`watch129.view`**, and **`watch129.json`**. JieLi `system=1` firmware validates that the **FAT filename (`/WATCH129`) matches the `<stem>` of `<stem>.sty` inside the container**! Uploading under `/WATCH006` fails internal lookup of `watch006.sty`.
Charlie solved this permanently via `extract_watch_container_stem()`, which scans subfile entries 1..6 for `.sty`, derives uppercase `WATCH129` (`WATCH175`, `WATCH178`, etc.), deletes stale `/WATCH*` service dials, and uploads directly to `/<STEM>`.

---

## Chapter 3: BLE Transport & JieLi RCSP Wire Protocol

### 3.1 RCSP Frame Format (`FE DC BA ... EF`)

Every command and response traveling over `0000AE01` (writeWithoutResponse) and `0000AE02` (notify) is wrapped in a big-endian JieLi RCSP frame:

| Byte Offset | Length | Field | Value / Semantics |
| :---: | :---: | :--- | :--- |
| `0..2` | `3 B` | **Sync Header (`MAGIC`)** | `0xFE 0xDC 0xBA` |
| `3` | `1 B` | **Flags Byte** | Bit `7` (`0x80`): `isCmd` (`1`=cmd, `0`=resp). Bit `6` (`0x40`): `hasResp` (`1`=expect reply, `0`=fire-and-forget) |
| `4` | `1 B` | **Opcode** | Command ID (e.g. `0xD6`, `0x0C`, `0x1A`, `0x1B`, `0x1D`, `0x1F`, `0x21`, `0x24`) |
| `5..6` | `2 B` | **Payload Length (`uint16 BE`)** | Exact length `1 + len(params)` (Wait: `plen` counts `[SN, params...]`? Verification from `pack_rcsp_packet`: `out[5]=(bodyLen>>8); out[6]=bodyLen&0xff; out[7]=sn`, total packet length `8 + p.length + 1`) |
| `7` | `1 B` | **Sequence Number (`SN`)** | Incremented `1..255` (`(sn & 0xFF)`). For responses (`isCmd=0`), payload starts `[status, sn, ...data]` or `[status, ...]` depending on opcode! |
| `8..8+L-1` | `L B` | **Parameters (`p`)** | Opcode-specific payload |
| `8+L` | `1 B` | **End Delimiter** | `0xEF` |

*[Vector Diagram rendered in HTML/PDF edition: `diagram_05_rcsp_frame`]*

> **Parser Note (`verify stream resync`):** Because BLE notifications can fragment frames or coalesce back-to-back responses inside a single notification callback, both JavaScript (`_streamBuf`) and Python (`_stream_buf`) maintain a streaming ring buffer that searches for `FE DC BA`, waits until `buf.length >= 8 + plen`, verifies `buf[7 + plen] == 0xEF`, and deletes malformed headers safely. Notice the total byte length math: `3 (magic) + 1 (flags) + 1 (op) + 2 (plen) + 1 (sn) + p.length + 1 (0xEF) = 9 + p.length`. Since `plen = 1 + p.length`, `total_len = 8 + plen`. That matches both `packRcspPacket` (JS) and `pack_rcsp_packet` (Python) byte-for-byte!

### 3.2 `RcspAuth` Cryptographic Challenge-Response (SAFER+ E1)

Unlike unencrypted UART consoles, JieLi BR28 locks all RCSP file-system commands (`0x0C`, `0x1A`, `0x1B`, `0x1D`, `0x24`) until the GATT link passes **`RcspAuth`** on raw packets sent over `AE01`/`AE02` **without** `FE DC BA` framing:

1. **Host -> Watch (`rand17`):** `0x00 || 16 random bytes` (`17 bytes`).
2. **Watch -> Host (`watch_enc17`):** `0x01 || E1(rand16)` (`17 bytes`) AND simultaneously **Watch -> Host (`watch_rand17`)**: `0x00 || watch_rand16` (`17 bytes`).
3. **Host Verification & Reply:** Host verifies Watch's `0x01` reply (or computes `host_enc17 = 0x01 || E1(watch_rand16)` using the `SAFER+` 16-byte default JieLi key `0x06, 0x77, ...` / backend `/api/dials/rcsp_auth_encrypt`), sends `host_enc17` back on `AE01`.
4. **Watch -> Host (`PASS`):** `0x02 0x70 0x61 0x73 0x73` (`0x02` + ASCII `"pass"`).

*[Vector Diagram rendered in HTML/PDF edition: `diagram_06_rcsp_auth_seq`]*

```mermaid
sequenceDiagram
  participant H as Host (WebBLE / Bleak)
  participant W as Watch (VEE AE01/AE02)
  H->>W: 0x00 + rand16 (17B Challenge)
  W-->>H: 0x01 + E1(rand16) (Watch Auth Reply)
  W-->>H: 0x00 + watch_rand16 (17B Watch Challenge)
  H->>W: 0x01 + E1(watch_rand16) (Host SAFER+ E1 Response)
  W-->>H: 0x02 "pass" (RCSP Session Unlocked)
  H->>W: FE DC BA ... 0xD6 ... EF (Ext Flash Geometry Query)
```

#### Vector Known-Answer Test (Continuous CI Assertion)

Charlie's `strict_gate_charlie.py` Check 3 tests both the Python engine (`jde.jl_rcsp_encrypt_auth`) and the live HTTP endpoint (`/api/dials/rcsp_auth_encrypt`) on every build against the canonical SAFER+ E1 known-answer vector:
- **Input (`rand17_hex`):** `006b2e33e5c2d2c6e5df0f9520b69411ae`
- **Expected Output (`enc17_hex`):** `01f336ae1443ca1e3e91fca83c42e704fd`

#### Why Back-to-Back Transfers Timed Out & How Session Reuse Fixes It

If a connection has *already* passed `RcspAuth` once on the active `gattServer`, JieLi firmware silently ignores a second `0x00` `RcspAuth` challenge (`RcspAuth timed out 6320ms` in early logs!). Therefore, `_openJlRcspWebBleSession()`:
1. First sends a lightweight `0xD6` probe (`timeout = 1800 ms`) on any already-connected `gattServer`.
2. If `0xD6` succeeds immediately (`status === 0`), **reuses the authenticated RCSP session with zero re-auth**!
3. Only if `0xD6` times out does it send `authenticate()`, and if authentication itself fails (`stale GATT cache`), automatically triggers `cycleGattAndReauth()` (`disconnect -> 650ms -> connect -> re-discover F008 + AE00`).

### 3.3 `jl_crc16` Bitwise Polynomial Mathematics

JieLi uses big-endian CRC-16/XMODEM (polynomial `0x1021`, initial seed `0x0000`, no reflection, no final XOR), implemented identically in both JavaScript (`jlCrc16`) and Python (`jl_crc16`):

```python
def jl_crc16(data: bytes, init: int = 0) -> int:
    crc = init & 0xFFFF
    for b in data:
        crc = ((crc >> 8) | ((crc << 8) & 0xFFFF)) ^ (b & 0xFF)
        crc ^= (crc & 0xFF) >> 4
        crc ^= (crc << 12) & 0xFFFF
        crc ^= (crc & 0xFF) << 5
        crc &= 0xFFFF
    return crc
```

- **Standard Check Vector:** `jl_crc16(b"123456789") == 0x31C3` (`12739` decimal).
- **Per-Write Chunk CRC (Firmware Validation):** When `chunkCrc == true` in `0x1B`, `0x1D` embeds `jl_crc16(chunk_bytes)` inside every 4 KB sliding-window flash block so bit flips on BLE trigger instant retransmission rather than bricking external flash.

---

## Chapter 4: Flash Filesystem Operations & Streaming Transfers

### 4.1 Directory Browsing (`0x0C`) & External Flash Geometry (`0xD6`)

Before reading or writing flash files, the host always queries `0xD6` (`ExtFlashMsg`) and `0x0C` (`BrowseFile`):

- **`0xD6` Response Decoding (Big-Endian):**
  - `bytes[0..3]`: Total NOR flash size (`8,388,608 B` = 8 MB on `VEE`)
  - `bytes[4..7]`: FAT filesystem size
  - `bytes[8]`: `system` (`1` = `RcspWatch`; `0` = raw `FatFsWrite`)
  - `bytes[9]`: `sysStatus`
  - `bytes[10..11]`: `watchVersion`
  - `bytes[12..13]`: `blockSize` / `sector`
  - `bytes[14..15]`: `clusterSize` (`4096 B`)
  - `bytes[16..17]`: `mvLen` (MatchVersion string length), followed by `matchVersions` ASCII (`"W002"`)
  - `rest[0..5]`: `receiveMtu` (big-endian `u16`), `screenWidth` (`240`), `screenHeight` (`284`)
- **`0x0C` File Listing (`[type=0x01 (SD1/NOR), startIndex (u16 BE), count (u8)]`):**
  - Streams directory packets on `0x0C` carrying `{type: 15, cluster (u32 BE), index (u16 BE), name (ASCII or \U UTF-16)}`. Note that file *sizes* and *CRC-16s* for root flash items are often returned separately or queried per-file!

### 4.2 High-Speed Streaming Writes (`0x1B` Init + `0x1D` Windowed Data)

Uploading a `~185 KB` `.watch` container uses JieLi's big-file transfer state machine:

| Step | Opcode | Direction | Payload & Purpose | Critical Edge Case / Rule |
| :---: | :---: | :---: | :--- | :--- |
| **1** | `0x1B` | Host -> Watch -> Host | `[size(u32 BE), crc16(u16 BE), fatName]` -> Watch returns `[devMtu(u16), chunkMtu(u16), chunkCrcFlag]` | On `VEE`, `devMtu=512, chunkMtu=512, chunkCrc=true`. Erase occurs before Ack! |
| **2** | `0x1D` | Watch -> Host | `[status, offset(u32 BE), bufSz(u16 BE)]` — Watch *pulls* windows! | Watch initiates every `4096 B` window (`bufSz=4096`); do **NOT** push blindly! |
| **3** | `0x1D` | Host -> Watch (`hasResp=0`) | Streams `512 B` BLE slices (`jl_crc16` prepended on window/chunk per spec) until `bufSz` complete | Watch sends next `0x1D` request once SRAM buffer drains to SPI NOR flash |
| **4** | `0x1D` | Watch -> Host (`offset=0, bufSz=512`) | **Out-of-order re-read/tail check!** | Watch requests offset `0` (header verification) right at 100%; honor every request! |
| **5** | `GetName` | Auto / `0x1D` end | Watch confirms transfer completion (`Transfer completed /WATCH129`) | **CRITICAL:** On `system=1`, do **NOT** send `InsertNewFileEnd (0x1A op=2,0)`! Wait 150–200 ms, then `0x1A op=3,1` (`SetWatch`)! |

*[Vector Diagram rendered in HTML/PDF edition: `diagram_07_write_sequence`]*

> **Why Skipping `InsertNewFileEnd` Fixed Slot 5 & Slot 6:** Decompiled Android reference `WatchProgressHandler.java` (lines 110–114) explicitly branches on `system == 1`: when uploading dial backgrounds or `.watch` files via `RcspWatch`, JieLi firmware internally registers the FAT entry upon the final `0x1D` verification! Calling `InsertNewFileEnd (0x1A op=2,0)` prematurely corrupted or reset the dial state machine on `VEE`.

### 4.3 Cluster File Deletion (`0x1A op=5,1` -> `0x21 0x01` -> `0x1F`)

Before flashing a new `WATCH*` container into Slot 6, any existing service dial (`UUID 22222222-...`) or orphan file (e.g., `/WATCH006` or `/WATCH129`) is cleanly removed using the 3-step JieLi FAT unlink transaction:
1. `0x1A [0x05, 0x01, pathBytes...]` — Notify Watch Manager of pending watch file deletion (releases UI handle if active).
2. `0x21 [0x01, cluster(u32 BE), fatNameBytes...]` — Unlink FAT entry by cluster number.
3. `0x1F` — Flush/sync FAT directory sector to NOR flash.

Live log confirmation from `VEE` Row `33`:
`[WEBBLE_RCSP] Delete /WATCH006 (cluster=1844): 0x1A=0/00 0x21=0 0x1F=0/`

### 4.4 Raw ROM Extraction (`0x24`) & Screen Sleep Throughput

JieLi `0x24` reads arbitrary byte ranges from named FAT files (`[0x00, offset(u32 BE), len(u16 BE), pathBytes...]`). During `VEE` ROM dumping, live logs revealed a dramatic **4.5x BLE throughput jump** (4.7 KB/s -> 23.8 KB/s) caused by BLE connection interval power management and SPI flash wait states when screen wake vs idle state changed — proving why `dumpCharlieWatchRomDials()` implements per-file `.part` resume and skips already CRC-verified files cleanly!


---

## Chapter 5: Anatomy of the `.watch` Resource Container

### 5.1 Why JieLi Wraps Multiple Subfiles into a Single Flat Container

Embedded NOR flash drivers prioritize deterministic O(1) memory-mapped XIP (Execute-In-Place) indexing over POSIX directory trees. Consequently, every programmable JieLi watchface (`WATCH012`, `WATCH337`, `WATCH129`, `240X284JL129`) is compiled into a **single flat binary archive** containing a fixed **224-byte (`7 x 32 B`) directory header** followed by 16-byte `0xFF`-aligned payload blobs.

| Dir Index | Offset in File | Entry Name (`WATCH129`) | Flags (`u32 LE`) | Meaning & Why Required |
| :---: | :---: | :--- | :---: | :--- |
| **`0`** | `0x0000..0x001F` | `res` | `0x0000FF03` | **Master Superblock Header**: `offset = 0x20`, `length = total_file_size - 0x20`, `data_crc = jl_crc16(file[0x20:])` |
| **`1`** | `0x0020..0x003F` | `index.idx` | `0x0000FF02` | Watch metadata descriptor index (`103 B` on W002); provides lookup metadata compatible with `WATCH129` |
| **`2`** | `0x0040..0x005F` | `watch129.sty` | `0x0000FF02` | UI Layout & Widget Binary Tree (`2,088 B`); defines clock format, glyph IDs, fixed-point rects, and analog hands |
| **`3`** | `0x0060..0x007F` | `watch129.res` | `0x0000FF02` | `RU30` Pixel Atlas (`~166 KB`–`206 KB`); holds `240x284` canvas `img[0]` + 84 firmware font/hand/dial glyphs `img[1..84]` |
| **`4`** | `0x0080..0x009F` | `watch129.str` | `0x0000FF02` | String table resource (`28 B`); minimal empty/stub resource required for structural parity |
| **`5`** | `0x00A0..0x00BF` | `watch129.view` | `0x0000FF02` | Carousel Preview Thumbnail (`172x200` `RU30` container); displayed when user long-presses watchface to switch dials |
| **`6`** | `0x00C0..0x00DF` | `watch129.json` | `0x0001FF02` | Manifest JSON (`89 B`); declares `"prj_uuid": "22222222-..."` (Slot 6 service dial) and `"version_id": "W002"` |

*[Vector Diagram rendered in HTML/PDF edition: `diagram_08_watch_container`]*

### 5.2 Exact 32-Byte Directory Record Structure

Every 32-byte entry (`dir_entries[0..6]`) uses little-endian byte order and dual CRC-16 protection:

| Relative Offset | Size | C Type | Field Name | Computation / Rule |
| :---: | :---: | :--- | :--- | :--- |
| `+0x00` | `2 B` | `uint16 LE` | `head_crc` | `jl_crc16(entry[0x02 : 0x20])` — Protects the 30-byte descriptor itself! |
| `+0x02` | `2 B` | `uint16 LE` | `data_crc` | `jl_crc16(payload)` (for `idx 0`: `jl_crc16(file[0x20:])`) |
| `+0x04` | `4 B` | `uint32 LE` | `offset` | Byte offset from start of `.watch` file (`0x20` for entry `0`, `0xE0` for entry `1`, `16`-byte aligned thereafter) |
| `+0x08` | `4 B` | `uint32 LE` | `length` | Exact unpadded byte length of payload |
| `+0x0C` | `4 B` | `uint32 LE` | `flags` | `0x0000FF03` for `res` root, `0x0000FF02` for binary subfiles, `0x0001FF02` for JSON |
| `+0x10` | `16 B` | `char[16]` | `name` | Null-padded ASCII filename (max 15 chars + ` `) |

### 5.3 Why 16-Byte `0xFF` Alignment & Composite Root CRC Matter

1. **16-Byte `0xFF` Padding:** JieLi's SPI DMA flash controller fetches glyph blocks and resource tables on 16-byte boundaries (`pad_len = (-cursor) & 0x0F`). NOR flash erased state is `0xFF`; padding gaps with `0xFF` avoids programming zeros unnecessarily and maintains exact hardware alignment between every subfile.
2. **Header + Payload CRC Coupling:** Because `entry[0]` (`res`) hashes **the entire byte stream from `0x0020` to EOF** (including subfile directory entries `1..6` and all `0xFF` padding!), modifying even **one single bit** inside `watch129.sty` or `watch129.res` invalidates:
   - The inner `RU30` entry CRCs (if inside `.res`),
   - The corresponding outer directory `data_crc` and `head_crc`, AND
   - Master entry `0` `res` `data_crc` and `head_crc`!

### 5.4 Live Empirical Comparison of All 6 Dumped `VEE` ROM Containers

| Dial Stem | Total Size | File CRC-16 | `.sty` Size | `.res` Size & Sprites | Version | UUID Prefix |
| :--- | ---: | :---: | ---: | :--- | :---: | :--- |
| `WATCH000` | `180,752` B | `0xDC75` | `2,020` B | `111,672` B (`56` imgs) | `W002` | `11111111-1111-1111...` |
| `WATCH012` | `114,368` B | `0xD096` | `1,410` B | `67,174` B (`38` imgs) | `W002` | `00000000-0000-0000...` |
| `WATCH187` | `155,232` B | `0x6324` | `2,450` B | `120,244` B (`78` imgs) | `W002` | `00000000-0000-0000...` |
| `WATCH189` | `150,816` B | `0xE619` | `1,674` B | `114,738` B (`53` imgs) | `W002` | `00000000-0000-0000...` |
| `WATCH308` | `221,632` B | `0x035C` | `1,556` B | `152,211` B (`54` imgs) | `W002` | `00000000-0000-0000...` |
| `WATCH337` | `265,264` B | `0x1145` | `2,088` B | `206,077` B (`85` imgs) | `W002` | `00000000-0000-0000...` |

---

## Chapter 6: `RU30` Image Resource Engine & Pixel Codecs

### 6.1 Binary Anatomy of `RU30` Files (`.res`, `.view`, `BGP_W000`, `BGP_W001`)

Every graphical asset inside JieLi firmware — whether a standalone photo dial background (`BGP_W001`), a dial carousel thumbnail (`BGP_W000` / `watch129.view`), or an 85-image multi-glyph atlas (`watch337.res`) — shares the identical **`RU30`** container format:

| Offset | Size | Field / Signature | Value & Purpose |
| :---: | :---: | :--- | :--- |
| `0x00..0x03` | `4 B` | Magic Signature | ASCII `"RU30"` (`52 55 33 30`) |
| `0x04..0x27` | `36 B` | Resource Table Header | Format version, header constants (`00 03 01 00 01 00 00 00...`) |
| `0x28..0x29` | `2 B` | `img_count` (`u16 LE`) | `1` for single images (`view`/`BGP_*`); `85` (`0x0055`) for `watch337.res` |
| `0x3C + k*20` | `20 B` | Image Descriptor `k` | `head_crc(2) | data_crc(2) | fmt(4) | width(2) | height(2) | plen(4) | doff(4)` |
| `0x0450+` (single) / `doff` | `plen B` | Compressed Pixel Blob | Raw compressed pixels (`0x24` opaque RGB565 or `0x30` ARGB8565 alpha RLE) |

*[Vector Diagram rendered in HTML/PDF edition: `diagram_09_ru30_atlas`]*

### 6.2 `0x24` Opaque RGB565 vs `0x30` Transparent ARGB8565 Glyphs

Why do `img[0]` backgrounds use `fmt = 0x24010000` while digits `img[1..84]` use `fmt = 0x30020000`..`0x30550000`?
- **Backgrounds (`0x24` — Opaque RGB565 Row-Encoded):** Full `240x284` images have zero transparent alpha channel (`alpha = 255` everywhere). Encoding strictly 16-bit big/little RGB565 pixels with JieLi's `jl_compress` scanline/block compressor yields high speed and compact flash size (`~20 KB–63 KB` for a full `240x284` clinical UI canvas, or `68,160 * 2 = 136,320 B` uncompressed ceiling).
- **Overlays, Digits & Hands (`0x30` — Alpha ARGB8565):** Watch digits (`28x37` white numerals, `12x18` medium numerals, `16x104` / `16x136` / `24x152` watch hands) must composite smoothly over arbitrary artwork without black rectangular bounding boxes! Byte 1 increments by image ID (`0x30020000`, `0x30030000`, ..., `0x30550000`), storing anti-aliased edge alpha alongside RGB565 color.

### 6.3 The `img[0]` Background Swap & Cascade `img[1..84]` Offset Recalculation

To replace only the visual dial artwork in `WATCH337.res` while keeping every single firmware font digit (`img[1..82]`) and analog hand sprite (`img[83..85]`) bit-identical:
1. Encode our `240x284` RGBA canvas via `encode_br28_bmp_to_res(big_rgba, 240, 284)` and extract its pixel payload `new_bg_payload = bg_res[0x450:]`.
2. Read `img[0]` original `(old_plen, old_doff)` from descriptor `0x3C + 12` (`62,823 B` at `0x0AE0` in `WATCH337.res`).
3. Splice byte array: `new_res = res[:old_doff] + new_bg_payload + res[old_doff + old_plen:]`.
4. Compute signed size shift: `delta = len(new_bg_payload) - old_plen` (can be positive or negative — typically around `-10 KB` to `-30 KB` because crisp flat clinical dark/light canvases compress far better than textured photo art!).
5. Patch `img[0]` descriptor (`data_crc`, `0x24010000`, `w`, `h`, `len(new_bg_payload)`, `old_doff`) and recompute its 18-byte `head_crc = jl_crc16(new_res[0x3E:0x50])`.
6. **Mandatory Cascade Loop:** For every subsequent sprite `k = 1..84`, read `cur_doff`, write `cur_doff + delta`, and **recompute its descriptor `head_crc`** (`jl_crc16(new_res[eoff+2 : eoff+20])`). Failure to update `head_crc` after shifting `doff` causes hardware sprite decoder fault (scrambled digits or black screen).

### 6.4 Single-Image `BGP_W001`, `BGP_W000` & `watch129.view` Geometry Constraints

| Asset Role | Width x Height | Even-Width Align | Max Flash Size Budget | Encoder Function |
| :--- | :---: | :---: | :--- | :--- |
| **`VEE` Fullscreen** (`BGP_W001` / `img[0]`) | `240 x 284` px | Even (`240 % 2 == 0`) | Under ~120 KB recommended | `encode_br28_bmp_to_res` (`0x450` header) |
| **`VEE` Thumbnail** (`BGP_W000` / `.view`) | `172 x 200` px | Even (`172 % 2 == 0`) | Under ~45 KB | `encode_br28_bmp_to_res` (`0x450` header) |
| **`H8` Fullscreen** (`0xD6` dynamic scale) | `172 x 320` px | Even (`172 % 2 == 0`) | Auto-computed | `resize_rgba` + `encode_br28_bmp_to_res` |
| **`H8` Thumbnail** (`70%` scaled) | `120 x 224` px | `(int(w*0.70) & ~1)` | Auto-computed | `resize_rgba` + `encode_br28_bmp_to_res` |

---

## Chapter 7: `watchNNN.sty` UI Tree, Fixed-Point CSS Math & Dual-Layer Hand Suppression

### 7.1 Container Tree & Widget Binary Architecture

Whereas `watch337.res` holds raw pixel sprites, `watch337.sty` (`2,088 B`) is a compact binary scene graph defining what widget draws where, which firmware data source feeds it, what sprintf format string renders it, and which `img[k]` IDs represent digits `0..9`.

| Widget Index | Offset in `WATCH337.sty` | Type Byte | Record Size | CSS Table Offset | Native `px` Rect `(x, y, w, h)` | Binding / Name |
| :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **`0`** | `0x00A8` | `0x19` | `0x1C` (28 B) | `0x0700` | `(112, 61, 16, 104)` | **Hour Analog Hand** (`pivot 120, 142`, `img 0x53`) |
| **`1`** | `0x00C4` | `0x1A` | `0x1C` (28 B) | `0x06D8` | `(112, 37, 16, 136)` | **Minute Analog Hand** (`pivot 120, 142`, `img 0x54`) |
| **`2`** | `0x00E0` | `0x1B` | `0x1C` (28 B) | `0x06B0` | `(108, 20, 24, 152)` | **Second Analog Hand** (`pivot 120, 142`, `img 0x55`) |
| **`3`** | `0x00FC` | `0x0A` | `0x64` (100 B) | `0x0684` | `(54, 24, 132, 37)` | **`rtc` #1** (`"h:m"`, `28x37` digits `0x03..0x0C`, colon `0x02`) |
| **`4`** | `0x0160` | `0x08` | `0x34` (52 B) | `0x064C` | `(106, 71, 29, 14)` | **`ble`** Bluetooth connection indicator icon |
| **`5`** | `0x0194` | `0x08` | `0x34` (52 B) | `0x060C` | `(94, 98, 53, 12)` | **`ampm`** AM/PM label sprite |
| **`6`** | `0x01C8` | `0x0F` | `0x64` (100 B) | `0x05E0` | `(27, 99, 36, 18)` | **`heart`** Live BPM (`"%03d"`, `12x18` digits `0x0E..0x17`) |
| **`7`** | `0x022C` | `0x0F` | `0x64` (100 B) | `0x05B4` | `(169, 99, 60, 18)` | **`step`** Live Steps (`"%05d"`, `12x18` digits `0x0E..0x17`) |
| **`8`** | `0x0290` | `0x0F` | `0x64` (100 B) | `0x0588` | `(45, 154, 28, 10)` | **`cal`** Live Kcal (`"%04d"`, `7x10` digits `0x23..0x2C`) |
| **`9`** | `0x02F4` | `0x0F` | `0x64` (100 B) | `0x055C` | `(168, 154, 21, 10)` | **`weather`** Temperature integer (`"%d"`) |
| **`10`** | `0x0358` | `0x08` | `0x34` (52 B) | `0x0524` | `(189, 154, 10, 10)` | **`u_weath`** Unit degree glyph (`°C` / `°F`) |
| **`11`** | `0x038C` | `0x08` | `0x34` (52 B) | `0x04D4` | `(80, 166, 83, 82)` | **`week`** Rotating weekday sub-dial (`img 0x4C..0x52`) |
| **`12`** | `0x03C0` | `0x0A` | `0x64` (100 B) | `0x04A8` | `(109, 198, 22, 17)` | **`rtc` #2** (`"D"` Day-of-Month, `11x17` digits `0x18..0x21`) |
| **`13`** | `0x0424` | `0x08` | `0x34` (52 B) | `0x0458` | `(172, 128, 18, 18)` | **`wea_map`** Weather condition icon |

*[Vector Diagram rendered in HTML/PDF edition: `diagram_10_sty_tree`]*

### 7.2 Normalized `0..10000` Fixed-Point CSS Coordinate Mathematics

JieLi `.sty` files make UI layouts resolution-independent by storing every CSS bounding box in **ten-thousandths of screen width/height (`0..10000`)** inside a 20-byte CSS block `[flags_c0, css_x, css_y, css_w, css_h]` (`<iiiii>`):

$$
\text{{css\_x}} = \operatorname{{round}}\left(\frac{{px_x \cdot 10000}}{{W_{{\text{{screen}}}}}}\right), \qquad
\text{{css\_y}} = \operatorname{{round}}\left(\frac{{px_y \cdot 10000}}{{H_{{\text{{screen}}}}}}\right)
$$

$$
\text{{css\_w}} = \operatorname{{round}}\left(\frac{{px_w \cdot 10000}}{{W_{{\text{{screen}}}}}}\right), \qquad
\text{{css\_h}} = \operatorname{{round}}\left(\frac{{px_h \cdot 10000}}{{H_{{\text{{screen}}}}}}\right)
$$

On `VEE` ($W=240,\; H=284$), setting **`BFM1` `HH:MM:SS`** places `rtc h:m` (`5` chars wide: `28+28+19+28+28 + padding = 132 px`) and `rtc s` (`2` chars wide: `28+28+2 = 58 px`) horizontally centered on $y = 30$:
- `h:m`: $px = (18, 30, 132, 37) \implies css = (750, 1056, 5500, 1303)$ (sum check: $18 + 132 = 150$).
- `:` canvas divider: drawn statically onto `img[0]` at $x = 156\text{..}161, y = 40\text{..}59$!
- `s`: $px = (166, 30, 58, 37) \implies css = (6917, 1056, 2417, 1303)$ ($166 + 58 = 224$, symmetric $18\text{ px}$ left and $16\text{ px}$ right margin!).

And moving unused widgets off-screen (`css_x = 12000, css_y = 12000`) pushes them past $x = 288\text{ px},\; y = 341\text{ px}$, completely outside the `240x284` framebuffer clip region without altering `watch/slow` child count (`0x0E = 14`), preserving every byte pointer in the binary!

### 7.3 Why Dual-Layer Suppression Was Needed for Analog Watch Hands (`charlie.00.01.0018`)

When building `BFM1`, moving normal widgets (`ble`, `ampm`, `heart`, `step`, etc.) to `(12000, 12000)` hid them cleanly, **yet the 3 analog watch hands still appeared over `BFM1`!** Why?
Inspection of records `0x00A8`, `0x00C4`, and `0x00E0` (`size = 28 B`) uncovered JieLi's specialized rotating-hand descriptor:
- Unlike static `0x0F` or `0x0A` widgets, `ui_watch` renders type `0x19` (`hour`), `0x1A` (`minute`), and `0x1B` (`second`) directly around an **embedded 16-bit screen pivot coordinate `(cx, cy)`** stored at `+0x14..+0x17` inside each 28-byte hand record (`78 00 8e 00` = `(120, 142)`)!
- Thus, hiding an analog hand reliably on JieLi BR28 requires **Dual-Layer Hand Suppression**:
  1. Zero-size & clip the CSS bounding box: `_set_css(hand_css_off, 12000, 12000, 0, 0)` at `0x0700`, `0x06D8`, `0x06B0`.
  2. Relocate the rotating pivot center `(cx, cy)` far outside `240x284`: `struct.pack_into("<HH", sty, hand_piv_off, 1000, 1000)` at `0x00BC`, `0x00D8`, `0x00F4`.
  Zero `res` images are deleted, `watch/slow` pointer offsets remain 100% unchanged, and firmware safely clips all 3 hands off-screen!

---

## Chapter 8: Firmware Sensor Bindings vs Host Canvas Push & Clinical Design Standards

### 8.1 The Closed-RTOS Glucose Boundary (`EWatchUIElementType`)

Decompilation of `vpprotocol-2.3.96.15.aar` (`EWatchUIElementType.java`) confirms the exact finite set of native real-time widget bindings in Veepoo's watchface renderer:
- **JieLi `.sty` Native Dynamic Fields:** `rtc` (`h:m`, `h`, `m`, `s`, `D`, `M`, `Y`), `heart` (`%03d`), `step` (`%05d`), `cal` (`%04d`), `week`, `ampm`, `ble`, `weather`, `u_weath`, `wea_map`, `hour_hand`, `min_hand`, `sec_hand`.
- **Missing Firmware Enum:** There is **no native `GLUCOSE` or `BP` live register binding** inside `watch337.sty` or `EWatchUIElementType`.
- **Architectural Consequence ("What & Why"):** Native sub-second tick timers (`h`, `m`, `s`), analog hand rotations, real-time `heart` BPM, and real-time `step` counter **MUST come from `.sty` firmware widgets** so they never freeze! Meanwhile, laboratory-calibrated **Glucose (`mg/dL`), Blood Pressure (`mmHg`), BLE RSSI signal bars (`dBm`), and Battery %** are freshly rendered on the PC (`BFM Biometric Function Monitor`) into the `240x284` canvas (`img[0]` in Slot 6, `BGP_W001` in Slot 5) whenever updated and pushed rapidly (`~10–25 KB/s`) over RCSP!

### 8.2 Clinical Typography, Luminance Contrast & Pure Zero-Data Reality

1. **Pure Zero-Data Reality:** Neither `.svg` DOM templates nor static canvas exporters ever invent fake numbers (`124`, `72`, `8,420`, `Poached eggs`). When telemetry is unsynced, pods render `0`, `--%`, or `SCAN`; when synced (e.g., `VEE` latest telemetry: `GLU 162`, `HR 98`, `BP 138/92`, `STEPS 6,212`, `BATT 89%`), exact recorded integers appear.
2. **Senior Typography:** Primary time (`HH:MM:SS`) uses high-contrast `28x37 px` pure white digits (`15.6:1` luminance ratio on `#091428`); primary clinical glucose numerals in `BFM2`/`BFM3` occupy `25 pt` bold monospace inside dedicated `32 px`-radius hubs.
3. **White Firmware Glyph Readability on Inverted White Faces (`BFM3`):** Because `watch337.res` digits (`img[1..84]`) are fixed white sprites, `BFM3` intentionally retains crisp **`#091c38` dark midnight pills** strictly behind live firmware numeric cutouts (`12 o'clock` clock box, `3 o'clock` PULSE numeral pill, `6 o'clock` STEPS numeral pill) while inverting the dial plate, bezels, pods, and static telemetry ink to crisp clinical daylight white! Result: **`>14:1` glyph legibility in bright outdoor sun without regenerating 84 alpha sprites!**

---

## Chapter 9: Slot 5 Photo Dial Pipeline (`/WATCH000`)

### 9.1 End-to-End Execution Flow (`upload_custom` / `custom`)

Slot 5 leverages Veepoo's built-in customizable wallpaper engine bound to `/WATCH000` (`UUID 11111111-1111-1111-1111-111111111111`). When the user clicks **`🖼️ SLOT 5 (PHOTO)`** or **`🖼️ FLASH SLOT 5 (PHOTO)`**:

1. Host compiles two `RU30` (`0x450`-header + compressed RGB565) binaries:
   - `BGP_W000` (`172 x 200 px` dial picker thumbnail)
   - `BGP_W001` (`240 x 284 px` fullscreen background)
2. Over JieLi `AE00`:
   - `0x1A [0x03, 0x01] + "/WATCH000"` — Switch firmware dial context to Slot 5 container.
   - Stream `BGP_W000` via `0x1B`/`0x1D`, sleep `150 ms`, link via `0x1A [0x03, 0x04] + "/BGP_W000"`.
   - Stream `BGP_W001` via `0x1B`/`0x1D`, sleep `150 ms`, link via `0x1A [0x03, 0x04] + "/BGP_W001"`.
   - **No `InsertNewFileEnd` (`0x1A op=2,0`)!** Issue post-enable `0x1A op=3,1 /WATCH000`, verify `0x1A op=3,0` (`curWatch=/WATCH000`) and `0x1A op=3,5 /WATCH000` (`customBg`).
3. Over Veepoo `F008`:
   - Send `0x50 0x03 0x02` (`setCustomWacthUi`): `b[3] = (isDefault<<5) | timePos`, `b[4] = (upWidget<<4) | downWidget`, `b[5..7] = [B, G, R]` **little-endian RGB888** (`color_rgb888 & 0xFF` first — verified in `vp_dc.java`; big-endian turned white `0xFFFFFF` into wrong channels!).
   - Send `0xC7 0x01 <system_dial_count=5> 0x02` (`type = CUSTOM`), followed by `0xC7 0x02` + `0x50 0x02 0x02` verification readbacks.

---

## Chapter 10: Slot 6 Custom `.watch` Compiler Pipeline (`/WATCH129`)

### 10.1 How `build_bfm_watch_binary()` Compiles Two Distinct Families from One Clean Architecture

Rather than duplicating fragile `.watch` binary packers, Charlie compiles **both** `BFM1` (`layout_mode="bfm1_digital"`) and `BFM2`/`BFM3` (`layout_mode="bfm2_chrono"`) through `build_bfm_watch_binary()` inside `jieli_dial_engine.py`, parameterizing only `.sty` widget transforms while sharing `.res` `img[0]` splicing, 85-entry `RU30` CRC recalculation, `172x200` `.view` encoding, `W002` `SERVICE_DIAL` JSON generation, and 7-entry container packing:

| Compilation Stage | `layout_mode = "bfm1_digital"` (`BFM1`) | `layout_mode = "bfm2_chrono"` (`BFM2` / `BFM3`) |
| :--- | :--- | :--- |
| **Template Inputs** | `WATCH337.watch` + `240X284JL129.watch` (`index.idx`) | Identical template base |
| **Analog Hands (`0x19..0x1B`)** | **Suppressed**: CSS `-> (12000,12000,0,0)`, pivots `-> (1000,1000)` | **Active**: Native pivots `(120, 142)` preserved untouched |
| **First `rtc` (`@0x00FC`)** | Format `"h:m"`, `28x37` digits (`0x03..0x0C`), `px(18, 30, 132, 37)` | Patched `"h"`, `12x18` digits (`0x0E..0x17`), `px(91, 52, 24, 18)` |
| **Second `rtc` (`@0x03C0`)** | Patched `'s'`, `28x37` digits (`0x03..0x0C`), `px(166, 30, 58, 37)` | Patched `'m'`, `12x18` digits (`0x0E..0x17`), `px(125, 52, 24, 18)` |
| **Live `heart` (`@0x01C8`)** | Hidden `(12000, 12000)` | Active `%03d`, `px(162, 134, 36, 18)` (inside 3 o'clock pod) |
| **Live `step` (`@0x022C`)** | Hidden `(12000, 12000)` | Active `%05d`, `px(90, 212, 60, 18)` (inside 6 o'clock pod) |
| **Static Canvas Cutouts (`img[0]`)** | White `:` at `(156, 40..54)`; telemetry below `y=116` | Hands/text hidden on export; white `:` at `(118, 56..63)`; `#091c38` digit boxes |
| **Flash Path & Activation** | Delete old Slot 6/orphan `WATCH*` -> write `/WATCH129` -> `0x1A op=3,1` -> `0xC7 0x01 0x06 0x01` | Identical Slot 6 pipeline |


---

## Chapter 11: The Official BFM Watch Face Collection (`BFM1`, `BFM2`, `BFM3`)

### 11.1 Collection Taxonomy & Versioning (`manifest.json`)

Starting in `charlie.00.01.0019`, all BFM-authored custom watchfaces are tracked in `D:\veepoo\Charlie\dials_library\manifest.json` with explicit `collection_code`, `layout_mode`, `theme`, and `slot_target` fields. Every entry renders dual `240x284` + `172x200` PNG assets, pre-generates raw `.rgb565` backups, and exposes **both** `⌚ SLOT 6 (.WATCH)` and `🖼️ SLOT 5 (PHOTO)` deployment buttons in the Charlie UI.

| Code | ID | Layout Mode | Theme | Slot Target | Big PNG Size | Thumb PNG Size |
| :---: | :--- | :--- | :--- | :---: | ---: | ---: |
| **`BFM1`** | `BFM1_BFM1_Clinical_Digital__HH_MM_SS` | `bfm1_digital` | `clinical_dark` | `slot6` | `10,599` B | `11,273` B |
| **`BFM2`** | `BFM2_BFM2_Unified_Chronometer__Dark` | `bfm2_chrono` | `day` | `slot6` | `45,753` B | `31,541` B |
| **`BFM3`** | `BFM3_BFM3_Unified_Chronometer__Inverted` | `bfm2_chrono` | `inverted` | `slot6` | `42,214` B | `29,368` B |

### 11.2 Deep Breakdown of the Three Inaugural Faces

1. **`BFM1` — Clinical Digital Telemetry (`HH:MM:SS`):**
   - **Use Case:** High-legibility bedside, clinical rounds, and walking telemetry check where exact seconds and stacked full-text clinical values (`BP`, `Heart + HR`, `GLU`, `STEPS`, `Battery %`, `BT RSSI dBm`) take priority over analog needles.
   - **Geometry:** Top clean dark navy gradient header reserved for native `28x37` white `HH:MM:SS`; middle telemetry ribbon (`y=116..146`) showing Battery graphic + `%` and Bluetooth rune + 4 signal bars + dBm; `BP` strip (`y=152..180`); cyan-framed Clinical Matrix box (`y=186..274`).

*[Vector Diagram rendered in HTML/PDF edition: `diagram_11_bfm1_blueprint`]*

2. **`BFM2` — Unified Perimeter Glucose Ring Chronometer (Dark Clinical Blue):**
   - **Use Case:** Flagship analog-digital hybrid daily wear chronometer combining instant peripheral GYR range awareness (`330°` perimeter arc `60–200 mg/dL` with glowing cyan indicator puck) with live physical yellow/white/orange sweeping analog hands (`(120, 142)` pivot) plus digital `HH:MM` clock at 12 o'clock, live firmware `PULSE` BPM at 3 o'clock, live firmware `DAILY STEPS` at 6 o'clock, and large `25 pt` `GLUCOSE` hub at 9 o'clock.

*[Vector Diagram rendered in HTML/PDF edition: `diagram_12_bfm2_blueprint`]*

3. **`BFM3` — Unified Perimeter Glucose Ring Chronometer (Inverted Clinical Daylight White):**
   - **Use Case:** Direct high-contrast inverted daylight theme of `BFM2` engineered for outdoor sunlight readability, stark paper-like clinical legibility (`#f8fafc` dial plate, `#0f172a` typography, `#b45309` deep amber elevated glucose numeral, `#15803d` deep forest battery readout), and `#091c38` recessed digit pods that preserve full white-sprite luminance contrast for firmware `h`, `m`, `heart`, and `step` numbers!

*[Vector Diagram rendered in HTML/PDF edition: `diagram_13_bfm3_blueprint`]*

### 11.3 Night Vision Modes & Expanding the Collection (`BFM4+`)

The Unified Chronometer Studio additionally offers **Tactical Red Night Vision** (preserving retinal rhodopsin dark adaptation), **Deep Marine Blue Night Vision**, and **21:00–07:00 Auto-Night** scheduling. To mint **`BFM4`**, **`BFM5`**, and beyond:
- Choose any vision theme or adjust `CODE` in the Composer (`BFM4` is automatically suggested by `_next_bfm_collection_code()` if `CODE` is left blank).
- Click **`💾 SAVE BFM2/BFM3`** (or **`💾 SAVE PHOTO & THUMBNAIL TO VAULT`**) — Charlie generates the `240x284` + `172x200` + `.rgb565` files and registers the card immediately.

---

## Chapter 12: Dual Transport Architecture (`WebBLE` vs `PC Python Bleak`) & Radio Arbitration

### 12.1 Why Two Host Uploaders Coexist Inside Charlie

Charlie supports two bit-identical RCSP transport engines on the PC (`http://127.0.0.1:8999`):
1. **Primary Transport — Active Chrome `WebBLE` (`uploadCharlieDialViaWebBle`):** When the user has already connected `VEE` inside `index.html`, Windows 11 holds an active GATT connection to `8B:DE:40:83:F6:16`. Spawning a separate Python Bleak client on the same machine would either contend or fail to connect unless WebBLE disconnects. Running RCSP directly over Chrome's open `window._jlTxChar` / `window._jlRxChar` enables **zero-disconnect, 1-click flashing**.
2. **Fallback Transport — PC Python `Bleak` (`JieLiBleDialUploader`):** When Chrome WebBLE is disconnected (e.g., headless automation or CLI flashing), `server.py` invokes `JieLiBleDialUploader` via `/api/dials/upload` (`transport="pc_rcsp"`), using identical `0xD6 -> 0x1A -> 0x1B/0x1D -> 0xC7` state machines.

*[Vector Diagram rendered in HTML/PDF edition: `diagram_14_webble_bleak_arb`]*

### 12.2 Windows 11 BLE Radio Locking (`/api/browser_active`) & Cell Collector Quarantine

- Every `3,000 ms` while `index.html` holds an active `gattServer.connected`, `pingBrowserActiveToDaemon()` POSTs to `/api/browser_active`, instructing Charlie's Python background scanner to stand down and never wrestle the Windows BLE stack away from Chrome.
- **Cell Data-Collector Quarantine:** Per architecture governance, `BFM-Cell.apk` has **zero** `BLUETOOTH` / `BLUETOOTH_CONNECT` / `BLUETOOTH_SCAN` permissions and **zero** `libjl_*.so` libraries (`strict_gate_charlie.py` Check 3). Any attempt to hit `/api/dials/upload` with `transport != "pc_rcsp"` is deterministically rejected with `HTTP 400`.

### 12.3 MIL-STD-882E Zero Silent Failures & SQLite `dial_upload_tasks` Telemetry

Every upload transaction writes structured step traces (`trace[]`, `device`, `dial_kind`, `dial_id`, `pic_dial_path`, `system_dial_count`, `status = FLASHED | FAILED`) to `/api/dials/log_result`, persisting permanently in `D:\veepoo\Charlie\w11_htm_app\telemetry.db` (`dial_upload_tasks`). Zero bare `except:` or empty `catch(e){}` handlers are permitted anywhere in either transport stack.

---

## Chapter 13: Verification Engineering, CI Gates & The `/learn` Institutional Defect Ledger

### 13.1 Six-Sigma Charlie Strict Gate (`strict_gate_charlie.py`)

Before any Charlie build is tagged or delivered, `strict_gate_charlie.py` executes 6 automated verification gates:

| Gate Check | What Is Verified | Failure Threshold |
| :---: | :--- | :--- |
| **1. Beta Immutability** | SHA-256 hash comparison across all **108 Beta files** in `D:\veepoo\w11_htm_app\` | Any single byte changed in Beta aborts build |
| **2. Dual-Server Health** | Both `:8899` (Beta) and `:8999` (Charlie) answer `HTTP 200` on `/api/telemetry/latest` | Any down server or 500 error |
| **3. Workstream 1 & APK** | 165 cloud dials, custom dial CRUD, `rcsp_auth_encrypt` E1 vector, `RU30` CRCs, `HTTP 400` on Cell upload, `0 BLE perms` in `BFM-Cell.apk` | Any CRC, auth, or APK leakage error |
| **4. Family & H8 Decode** | `0xA7` Pkgs 1–5 decoding for `5115` (`H8`), Phone-Only empty MAC, profile meal isolation, SQLite test-row cleanup | Any leak across `user_uid` boundaries |
| **5. Walk Mode `0xD3/0xD4`** | 60 samples/hr workout ingestion + 1-hour zoom `/api/telemetry/timeline/hour` + cleanup | Missing samples or orphan rows |
| **6. Hygiene & `/codereview`** | `py_compile`, zero silent `except: pass`, zero ASCII box-art across all `docs/*.md`, Chrome/Node `--check` AST validation on every `<script>` block | Any JS syntax error or ASCII box char |

*[Vector Diagram rendered in HTML/PDF edition: `diagram_15_verification_pipeline`]*

### 13.2 Complete `/learn` Institutional Defect Ledger (Watchface Engineering History)

Every defect encountered while bringing `VEE` custom watchfaces from zero to reliable live `HH:MM:SS` + analog chronometer flashing is recorded permanently below so future engineers never repeat a resolved failure mode:

| Incident / Tag | Observed Failure Symptom | Exact Root Cause Diagnosed | Permanent Fix & Regression Assertion |
| :--- | :--- | :--- | :--- |
| **`L01` (`0e3347c`)** | Photo upload completed (`100%`), watch stayed on 5 stock faces | Out-of-spec `InsertNewFileEnd (0x1A op=2,0)` called on `system=1`, plus big-endian `RGB` in `0x50` | Removed `InsertNewFileEnd` for `system=1` (per `WatchProgressHandler.java`); packed `[B,G,R]` LE; added `0x1A op=3,1` + `0xC7` + `0x50` verification |
| **`L02` (`4ac5c85`)** | Cloud dial `240X284JL129` uploaded as `/WATCH006` returned `res=0xff` | Filename `/WATCH006` mismatched container's internal `watch129.sty` stem (`WATCH129`) | Added `extract_watch_container_stem()` + `deleteFlashFile()` (`0x1A/0x21/0x1F`) before upload |
| **`L03` (`3aee8b0`)** | Second consecutive upload on same open WebBLE session hit `RcspAuth timed out (6320ms)` | Firmware silently ignores repeat `0x00` `RcspAuth` once session is already authenticated | Probe `0xD6` first to reuse active RCSP auth; only cycle GATT + re-auth if `0xD6` times out |
| **`L04` (`f751686`)** | BFM photo dial lacked seconds, battery icon, BT bars, BP, HR+Heart | `BGP_W001` only used static canvas; `0x50` Photo slot doesn't support `HH:MM:SS` | Built `WATCH129` compiler repurposing `WATCH337.sty` `'D'` -> `'s'`, plus status/BP/HR canvas strips |
| **`L05` (`0ff5637`)** | Analog hour/min/sec hands still rendered over `BFM1` `HH:MM:SS` face | `WATCH337.sty` types `0x19/0x1A/0x1B` draw around embedded pivot `(120, 142)` at `0x00BC/0x00D8/0x00F4` | Added Dual-Layer Suppression: CSS `(12000,12000,0,0)` AND pivots `(1000, 1000)` |
| **`L06` (`charlie.00.01.0019`)** | Clicking `APPLY TO WATCH` on Chronometer silently flashed factory Slot 0 (`0xC7 01 00 00`); `custom` silently routed to `custom_watch` | Stubbed chronometer button + implicit `chkDialLiveSeconds` override blurred Slot 5 vs Slot 6 | Added explicit Slot 5 & Slot 6 controls, real `exportHybridChronoToPng()`, `bfm2_chrono` compiler, and `BFM1`/`BFM2`/`BFM3` collection |

---

## Chapter 14: Troubleshooting Playbook, Wire-Trace Decoding & Factory Recovery

### 14.1 Symptom-to-Root-Cause Diagnostic Matrix

| Observed Watch / Log Symptom | Probable Cause | Deterministic Recovery Procedure |
| :--- | :--- | :--- |
| **`0xD6 failed` / `RcspAuth timed out`** | Stale Windows GATT cache or duplicate `0x00` auth while already unlocked | Cycle GATT (`disconnect -> 650ms -> reconnect`) or click `STOP -> CONNECT` in top bar |
| **`0x1A op=3,1` returns `res=0xff`** | Filename/stem mismatch (e.g. `/WATCH006` with `watch129.sty`) or corrupted `RU30`/`res` CRC | Verify `extract_watch_container_stem()`, run `jl_crc16` verification on all 7 outer + 85 inner entries |
| **Firmware digits render scrambled / missing** | `watchNNN.res` `img[1..84]` offsets shifted without updating per-entry `doff` + `head_crc` | Re-run cascade offset + `jl_crc16(new_res[eoff+2:eoff+20])` for `k=1..84` |
| **Analog hands unexpectedly appear on digital face** | Only CSS rect moved, leaving `0x00BC/0x00D8/0x00F4` pivots at `(120, 142)` | Apply dual-layer suppression (CSS `(12000,12000,0,0)` + pivots `(1000,1000)`) |
| **Uploaded dial disappears after screen wake** | Missing Veepoo `0xC7 0x01` slot persistence command (`slot=5,type=2` or `slot=6,type=1`) | Ensure post-RCSP `0xF008` `0xC7` + `0x50` dispatch completes without error |
| **ROM Dump `0x24` stalls at 4.7 KB/s** | Watch display asleep / low BLE connection interval; timeout on SPI read | Keep session resume `.part` enabled; click `DUMP ALL 9 WATCH FLASH FILES` again (auto-skips completed files!) |
| **Manual safety revert to factory face** | User wishes to verify or restore stock factory dial immediately | Click **`⚡ SLOT 0 (DEFAULT)`** or swipe on watch to `WATCH012..WATCH337` |


---

## Appendix A: Complete Step-by-Step Lab Guide — Building `BFM1` Watchface from Scratch

This hands-on laboratory guide walks through every concrete command, byte edit, verification check, and BLE transaction required to construct, compile, verify, and flash **`BFM1`** (`WATCH129`, `184,656 B`, live firmware `HH:MM:SS` with zero analog hands) onto **`VEE` (`Model 5010`, `8B:DE:40:83:F6:16`)** without risking any factory stock dial.

{SVG:diagram_16_bfm1_pipeline}

### Step 1 — Preconditions & Required Artifacts
1. Active Charlie R&D workstation running on port `:8999` (`D:\veepoo\Charlie\w11_htm_app\server.py`).
2. `VEE` smartwatch (`8B:DE:40:83:F6:16`) paired/awake with Chrome WebBLE OR reachable by Windows 11 Bleak.
3. Extracted donor files already cached in `D:\veepoo\Charlie\dials_library\`:
   - `vee_rom_dump\WATCH337.watch` (`265,264 B`, CRC-16 `0x1145`) — supplies `watch337.sty`, `watch337.res` (`85` sprites including `28x37` & `12x18` pure white numerals), and `watch337.str`.
   - `cloud_shape50\240X284JL129.watch` — supplies the exact 103-byte `index.idx` matching stem `WATCH129`.

### Step 2 — Dump & Verify Factory Flash Integrity via `0xD6` / `0x24` (One-Time Safety Baseline)
1. Open `http://127.0.0.1:8999/` -> navigate to **`11-WATCH`** -> click **`🔗 CONNECT WATCH (VEE)`**.
2. Click **`⬇ DUMP ALL 9 WATCH FLASH FILES`** inside `CHARLIE SHAPE-50 DIAL LIBRARY`.
3. Wait for `comparison_report.json` (`9` directory entries, all `WATCH*` `crc_match: true`, `is_complete: true`). Never proceed with binary patching until `WATCH337.watch` passes its `0x1145` CRC-16 check!

### Step 3 — Design the `240x284` Clinical Canvas (`BFM1`)
Using `#canvasDialComposer` (`240 x 284`) or an offline RGBA PNG generator, compose the non-overlapping vertical regions:

| Y Band (px) | Width (px) | Content & Ink Color | Firmware / Host Owner |
| :---: | :---: | :--- | :--- |
| `0..29` | `240` | Deep navy gradient top bezel (`#0c4a6e -> #090e18`) | Host PNG (`img[0]`) |
| `30..67` | `240` | Clean unobstructed digital clock header; static white colon `:` (`5x5` px squares at `(156,40)` & `(156,54)`) | Firmware `rtc[0]` (`h:m` `px 18,30,132,37`) + `rtc[1]` (`s` `px 166,30,58,37`) |
| `116..146` | `220` | Dark strip (`x=10, rx=1`): Vector Battery icon + green/amber/red fill + `%`; BT rune + 4 signal strength bars + dBm | Host PNG (`img[0]`) from `window._latestTelemetry` & `window._latestBle` |
| `152..180` | `220` | Slate-bordered Blood Pressure bar: `BP: 138/92 mmHg` | Host PNG (`img[0]`) |
| `186..274` | `220` | Cyan-bordered Clinical Box (`2px #38bdf8`): Vector Red Heart + `HR BPM`, Green `GLU: 162 mg/dL`, Amber `STEPS: 6,212` | Host PNG (`img[0]`) |

### Step 4 — Generate `172x200` Picker Thumbnail (`watch129.view`)
Downsample the exact `240x284` RGBA canvas to `172x200` RGBA using high-quality bilinear scaling (`resize_rgba` in `jieli_dial_engine.py`), then encode it as a standalone single-image `RU30` blob via `encode_br28_bmp_to_res(thumb_rgba, 172, 200)`.

### Step 5 — Patch `watch337.sty` for Live `HH:MM:SS` & Zero Analog Hands
Extract `watch337.sty` (`2,088 B`) from `WATCH337.watch` and apply four deterministic binary patches:
1. **Convert Day-of-Month `rtc[1]` -> Seconds (`'s'`):** Assert `sty[0x03DC:0x03DE] == b"D\x00"`, write `sty[0x03DC] = ord("s")`.
2. **Replace `11x17` Digits (`0x18..0x21`) with `28x37` White Digits (`0x03..0x0C`):** Locate `18001900...2100` in `[0x03D0..0x0430]` and overwrite with `03000400...0c00`.
3. **Reposition `rtc h:m` & `rtc s` + Hide 9 Unused Stock Widgets:**
   - `_set_css(0x0684, 750, 1056, 5500, 1303)` (`h:m` -> `px 18, 30, 132, 37`)
   - `_set_css(0x04A8, 6917, 1056, 2417, 1303)` (`s` -> `px 166, 30, 58, 37`)
   - Move `0x064C, 0x060C, 0x05E0, 0x05B4, 0x0588, 0x055C, 0x0524, 0x04D4, 0x0458` -> `(12000, 12000, hw, hh)`.
4. **Dual-Layer Analog Hand Removal (`charlie.00.01.0018`):**
   - Zero CSS bounds: `(0x0700, 0x06D8, 0x06B0) -> (12000, 12000, 0, 0)`.
   - Relocate rotation pivots (`0x00BC, 0x00D8, 0x00F4`, asserting `78 00 8e 00`) -> `(1000, 1000)`.

### Step 6 — Splice `img[0]` into `watch337.res` & Cascade Offsets `img[1..84]`
Encode the `240x284` RGBA array via `encode_br28_bmp_to_res`, strip the `0x450`-byte single-image prefix, splice at `(old_doff, old_doff + old_plen)`, update `img[0]` descriptor (`data_crc`, `plen`, `head_crc`), and add `delta = len(new_bg_payload) - old_plen` + recompute `head_crc` for all 84 remaining sprites (`k = 1..84`).

### Step 7 — Pack the 7-Entry `WATCH129` `.watch` Container
Assemble `[index.idx, watch129.sty, watch129.res, watch129.str, watch129.view, watch129.json]` (`prj_uuid = "22222222-2222-2222-2222-222222222222"`, `version_id = "W002"`) on 16-byte `0xFF`-padded boundaries starting at `0x00E0`, compute directory CRCs `[1..6]`, then compute master `res` directory `[0]` wrapping `[0x0020..EOF]`.

### Step 8 — Standalone Verification Script (Run Before Every Hardware Flash)
```python
import base64, json, struct, urllib.request
from jieli_dial_engine import jl_crc16

req = urllib.request.Request(
    "http://127.0.0.1:8999/api/dials/prepare_payload",
    data=json.dumps({"dial_kind": "custom_watch", "dial_id": "BFM1_BFM1_Clinical_Digital__HH_MM_SS"}).encode(),
    headers={"Content-Type": "application/json"}, method="POST"
)
resp = json.loads(urllib.request.urlopen(req).read())
blob = base64.b64decode(resp["files"][0]["b64"])
assert resp["activate_name"] == "/WATCH129"
for idx in range(7):
    off = idx * 32
    hcrc, dcrc, doff, dlen, _ = struct.unpack_from("<HHIII", blob, off)
    assert hcrc == jl_crc16(blob[off+2:off+32])
    assert dcrc == jl_crc16(blob[doff:doff+dlen])
```

### Step 9 — Transmit over Active WebBLE (`0x1A` Clean -> `0x1B/0x1D` -> `0x1A Activate` -> `0xC7 Persist`)
In `index.html`, click **`⌚ SLOT 6 (.WATCH)`** on the `BFM1` card:
1. `0xD6` probe reuses active `RcspAuth` session (or re-auths cleanly).
2. Any prior Slot 6 file (`UUID 22222222-...`) is deleted cleanly via `0x1A op=5,1` -> `0x21 0x01` -> `0x1F`.
3. `/WATCH129` (`~185 KB`) streams in `4096 B` pull windows over `AE01` (`devMtu=512`), finishing with the tail check `offset=0, bufSz=512`.
4. Watch activates `/WATCH129` (`0x1A op=3,1 -> st=0 res=00`), verifies `curWatch=/WATCH129`, and Veepoo persists Slot 6 via `F008 0xC7 0x01 0x06 0x01`.

### Step 10 — Confirm on Physical Wrist Hardware (`VEE`)
Verify visually on the watch:
- White `HH:MM:SS` ticks cleanly at 1 Hz with crisp `:` divider.
- Zero yellow/white/orange analog hands appear anywhere on the dial.
- All 5 stock faces (`Slot 0..4`) and `Slot 5` (`/WATCH000`) remain selectable by long-pressing the dial or clicking the top `SLOT 0..6` buttons!

---

## Appendix B: Live `VEE` ROM Dump Inventory & Complete `WATCH337` Binary Tables

Every byte in this appendix was extracted automatically by `build_veepoo_watchface_manual.py` directly from `D:\veepoo\Charlie\dials_library\vee_rom_dump\*.watch` on the Charlie workstation.

### B.1 Outer 7-Entry Directory Headers for All 6 Dumped `VEE` ROM `.watch` Files

#### Container Directory: `WATCH000.watch` (`180,752 B`, CRC-16 `0xDC75`)

| Idx | Entry | Flags | Offset | Length | Header CRC | Data CRC | Raw 32-Byte Record (Hex) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `res` | `0x0000FF03` | `0x000020` | `180,752` | `0x99A2` | `0x3533` | `a29933352000000010c2020003ff000072657300ffffffffffffffffffffffff` |
| `1` | `index.idx` | `0x0000FF02` | `0x0000E0` | `103` | `0x04C3` | `0x6200` | `c3040062e00000006700000002ff0000696e6465782e69647800ffffffffffff` |
| `2` | `watch000.sty` | `0x0000FF02` | `0x000150` | `2,020` | `0x5C86` | `0x7FEC` | `865cec7f50010000e407000002ff000077617463683030302e73747900ffffff` |
| `3` | `watch000.res` | `0x0000FF02` | `0x000940` | `111,672` | `0xC22E` | `0x1455` | `2ec255144009000038b4010002ff000077617463683030302e72657300ffffff` |
| `4` | `watch000.str` | `0x0000FF02` | `0x01BD80` | `28` | `0x43BF` | `0xD5BB` | `bf43bbd580bd01001c00000002ff000077617463683030302e73747200ffffff` |
| `5` | `watch000.view` | `0x0000FF02` | `0x01BDA0` | `66,571` | `0xFD42` | `0x20A9` | `42fda920a0bd01000b04010002ff000077617463683030302e7669657700ffff` |
| `6` | `watch000.json` | `0x0001FF02` | `0x02C1B0` | `89` | `0x3275` | `0x93F4` | `7532f493b0c102005900000002ff010077617463683030302e6a736f6e00ffff` |

#### Container Directory: `WATCH012.watch` (`114,368 B`, CRC-16 `0xD096`)

| Idx | Entry | Flags | Offset | Length | Header CRC | Data CRC | Raw 32-Byte Record (Hex) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `res` | `0x0000FF03` | `0x000020` | `114,368` | `0x55B7` | `0xB6D1` | `b755d1b620000000c0be010003ff000072657300ffffffffffffffffffffffff` |
| `1` | `index.idx` | `0x0000FF02` | `0x0000E0` | `103` | `0x2527` | `0x6C83` | `2725836ce00000006700000002ff0000696e6465782e69647800ffffffffffff` |
| `2` | `watch012.sty` | `0x0000FF02` | `0x000150` | `1,410` | `0x2460` | `0x5283` | `60248352500100008205000002ff000077617463683031322e73747900ffffff` |
| `3` | `watch012.res` | `0x0000FF02` | `0x0006E0` | `67,174` | `0x047E` | `0x92BE` | `7e04be92e00600006606010002ff000077617463683031322e72657300ffffff` |
| `4` | `watch012.str` | `0x0000FF02` | `0x010D50` | `28` | `0x974C` | `0xD5BB` | `4c97bbd5500d01001c00000002ff000077617463683031322e73747200ffffff` |
| `5` | `watch012.view` | `0x0000FF02` | `0x010D70` | `45,285` | `0xAAD4` | `0xBCA6` | `d4aaa6bc700d0100e5b0000002ff000077617463683031322e7669657700ffff` |
| `6` | `watch012.json` | `0x0001FF02` | `0x01BE60` | `89` | `0x318F` | `0x03A8` | `8f31a80360be01005900000002ff010077617463683031322e6a736f6e00ffff` |

#### Container Directory: `WATCH187.watch` (`155,232 B`, CRC-16 `0x6324`)

| Idx | Entry | Flags | Offset | Length | Header CRC | Data CRC | Raw 32-Byte Record (Hex) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `res` | `0x0000FF03` | `0x000020` | `155,232` | `0xBF5D` | `0x0410` | `5dbf100420000000605e020003ff000072657300ffffffffffffffffffffffff` |
| `1` | `index.idx` | `0x0000FF02` | `0x0000E0` | `103` | `0xBF8B` | `0x2B29` | `8bbf292be00000006700000002ff0000696e6465782e69647800ffffffffffff` |
| `2` | `watch187.sty` | `0x0000FF02` | `0x000150` | `2,450` | `0x8B1F` | `0x8110` | `1f8b1081500100009209000002ff000077617463683138372e73747900ffffff` |
| `3` | `watch187.res` | `0x0000FF02` | `0x000AF0` | `120,244` | `0x3D61` | `0xF6F7` | `613df7f6f00a0000b4d5010002ff000077617463683138372e72657300ffffff` |
| `4` | `watch187.str` | `0x0000FF02` | `0x01E0B0` | `28` | `0x7FBA` | `0xD5BB` | `ba7fbbd5b0e001001c00000002ff000077617463683138372e73747200ffffff` |
| `5` | `watch187.view` | `0x0000FF02` | `0x01E0D0` | `32,041` | `0x9DAE` | `0x1D73` | `ae9d731dd0e00100297d000002ff000077617463683138372e7669657700ffff` |
| `6` | `watch187.json` | `0x0001FF02` | `0x025E00` | `89` | `0xAE46` | `0x03A8` | `46aea803005e02005900000002ff010077617463683138372e6a736f6e00ffff` |

#### Container Directory: `WATCH189.watch` (`150,816 B`, CRC-16 `0xE619`)

| Idx | Entry | Flags | Offset | Length | Header CRC | Data CRC | Raw 32-Byte Record (Hex) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `res` | `0x0000FF03` | `0x000020` | `150,816` | `0x8484` | `0xB992` | `848492b920000000204d020003ff000072657300ffffffffffffffffffffffff` |
| `1` | `index.idx` | `0x0000FF02` | `0x0000E0` | `103` | `0x3842` | `0xE8E5` | `4238e5e8e00000006700000002ff0000696e6465782e69647800ffffffffffff` |
| `2` | `watch189.sty` | `0x0000FF02` | `0x000150` | `1,674` | `0xF752` | `0x6E53` | `52f7536e500100008a06000002ff000077617463683138392e73747900ffffff` |
| `3` | `watch189.res` | `0x0000FF02` | `0x0007E0` | `114,738` | `0xD61C` | `0xFC96` | `1cd696fce007000032c0010002ff000077617463683138392e72657300ffffff` |
| `4` | `watch189.str` | `0x0000FF02` | `0x01C820` | `28` | `0x3A0E` | `0xD5BB` | `0e3abbd520c801001c00000002ff000077617463683138392e73747200ffffff` |
| `5` | `watch189.view` | `0x0000FF02` | `0x01C840` | `33,913` | `0x6A27` | `0x8ED1` | `276ad18e40c801007984000002ff000077617463683138392e7669657700ffff` |
| `6` | `watch189.json` | `0x0001FF02` | `0x024CC0` | `89` | `0x7DE6` | `0x03A8` | `e67da803c04c02005900000002ff010077617463683138392e6a736f6e00ffff` |

#### Container Directory: `WATCH308.watch` (`221,632 B`, CRC-16 `0x035C`)

| Idx | Entry | Flags | Offset | Length | Header CRC | Data CRC | Raw 32-Byte Record (Hex) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `res` | `0x0000FF03` | `0x000020` | `221,632` | `0x84C8` | `0xE92C` | `c8842ce920000000c061030003ff000072657300ffffffffffffffffffffffff` |
| `1` | `index.idx` | `0x0000FF02` | `0x0000E0` | `103` | `0x6855` | `0x96CD` | `5568cd96e00000006700000002ff0000696e6465782e69647800ffffffffffff` |
| `2` | `watch308.sty` | `0x0000FF02` | `0x000150` | `1,556` | `0xB83B` | `0x8979` | `3bb87989500100001406000002ff000077617463683330382e73747900ffffff` |
| `3` | `watch308.res` | `0x0000FF02` | `0x000770` | `152,211` | `0x74C8` | `0x781E` | `c8741e78700700009352020002ff000077617463683330382e72657300ffffff` |
| `4` | `watch308.str` | `0x0000FF02` | `0x025A10` | `28` | `0x1A96` | `0xD5BB` | `961abbd5105a02001c00000002ff000077617463683330382e73747200ffffff` |
| `5` | `watch308.view` | `0x0000FF02` | `0x025A30` | `67,367` | `0x55FD` | `0xB0B1` | `fd55b1b0305a02002707010002ff000077617463683330382e7669657700ffff` |
| `6` | `watch308.json` | `0x0001FF02` | `0x036160` | `89` | `0x1D67` | `0x03A8` | `671da803606103005900000002ff010077617463683330382e6a736f6e00ffff` |

#### Container Directory: `WATCH337.watch` (`265,264 B`, CRC-16 `0x1145`)

| Idx | Entry | Flags | Offset | Length | Header CRC | Data CRC | Raw 32-Byte Record (Hex) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `res` | `0x0000FF03` | `0x000020` | `265,264` | `0xB711` | `0x983A` | `11b73a9820000000300c040003ff000072657300ffffffffffffffffffffffff` |
| `1` | `index.idx` | `0x0000FF02` | `0x0000E0` | `103` | `0x4A0A` | `0xC673` | `0a4a73c6e00000006700000002ff0000696e6465782e69647800ffffffffffff` |
| `2` | `watch337.sty` | `0x0000FF02` | `0x000150` | `2,088` | `0x8E73` | `0x3C1F` | `738e1f3c500100002808000002ff000077617463683333372e73747900ffffff` |
| `3` | `watch337.res` | `0x0000FF02` | `0x000980` | `206,077` | `0xEE3C` | `0x5CE9` | `3ceee95c80090000fd24030002ff000077617463683333372e72657300ffffff` |
| `4` | `watch337.str` | `0x0000FF02` | `0x032E80` | `28` | `0x1863` | `0xD5BB` | `6318bbd5802e03001c00000002ff000077617463683333372e73747200ffffff` |
| `5` | `watch337.view` | `0x0000FF02` | `0x032EA0` | `56,616` | `0x0C6B` | `0xE16A` | `6b0c6ae1a02e030028dd000002ff000077617463683333372e7669657700ffff` |
| `6` | `watch337.json` | `0x0001FF02` | `0x040BD0` | `89` | `0x8696` | `0x03A8` | `9686a803d00b04005900000002ff010077617463683333372e6a736f6e00ffff` |

### B.2 Complete 14-Widget Decode & Raw Hex Table (`WATCH337.sty`, 2,088 Bytes)

| Widget | Offset | Type | Len | ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | Label / Format |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `0x00A8` | `0x19` | `28` B | `0x04006400` | `0x0700` | `(4667,2148,667,3662)` | `(112,61,16,104)` | `....x.......` |
| `1` | `0x00C4` | `0x1A` | `28` B | `0x04006800` | `0x06D8` | `(4667,1303,667,4789)` | `(112,37,16,136)` | `....x.......` |
| `2` | `0x00E0` | `0x1B` | `28` B | `0x04006C00` | `0x06B0` | `(4500,705,1000,5353)` | `(108,20,24,152)` | `....x.......` |
| `3` | `0x00FC` | `0x0A` | `100` B | `0x04002800` | `0x0684` | `(2250,846,5500,1303)` | `(54,24,132,37)` | `rtc.........h:m.........` |
| `4` | `0x0160` | `0x08` | `52` B | `0x04002000` | `0x064C` | `(4417,2500,1209,493)` | `(106,71,29,14)` | `ble.............d...D...` |
| `5` | `0x0194` | `0x08` | `52` B | `0x04002001` | `0x060C` | `(3917,3451,2209,423)` | `(94,98,53,12)` | `ampm............d.......` |
| `6` | `0x01C8` | `0x0F` | `100` B | `0x04003C00` | `0x05E0` | `(1125,3486,1500,634)` | `(27,99,36,18)` | `heart...%03d............` |
| `7` | `0x022C` | `0x0F` | `100` B | `0x04003C01` | `0x05B4` | `(7042,3486,2500,634)` | `(169,99,60,18)` | `step....%05d............` |
| `8` | `0x0290` | `0x0F` | `100` B | `0x04003C02` | `0x0588` | `(1875,5423,1167,353)` | `(45,154,28,10)` | `cal.....%04d............` |
| `9` | `0x02F4` | `0x0F` | `100` B | `0x04003C03` | `0x055C` | `(7000,5423,875,353)` | `(168,154,21,10)` | `weather.%d..............` |
| `10` | `0x0358` | `0x08` | `52` B | `0x04002002` | `0x0524` | `(7875,5423,417,353)` | `(189,154,10,10)` | `u_weath.........d.......` |
| `11` | `0x038C` | `0x08` | `52` B | `0x04002003` | `0x04D4` | `(3334,5846,3459,2888)` | `(80,166,83,82)` | `week............d.......` |
| `12` | `0x03C0` | `0x0A` | `100` B | `0x04002801` | `0x04A8` | `(4542,6972,917,599)` | `(109,198,22,17)` | `rtc.........D........J..` |
| `13` | `0x0424` | `0x08` | `52` B | `0x04002004` | `0x0458` | `(7167,4508,750,634)` | `(172,128,18,18)` | `wea_map.........d...P...` |

#### Complete `WATCH337.sty` Per-Widget & CSS Binary Hex Dump

**Widget `[0]` @ `0x00A8` (`type=0x19`, `28 B`, `css=0x0700`):**
```text
  +0x00: 19 00 01 1c 00 ff ff ff 00 64 00 04 d4 06 00 04
  +0x10: 08 00 17 00 78 00 8e 00 f8 06 00 04
  css@0x0700: 01 00 00 ff 3b 12 00 00 64 08 00 00 9b 02 00 00 4e 0e 00 00
```

**Widget `[1]` @ `0x00C4` (`type=0x1A`, `28 B`, `css=0x06D8`):**
```text
  +0x00: 1a 00 01 1c 00 ff ff ff 00 68 00 04 ac 06 00 04
  +0x10: 08 00 1f 00 78 00 8e 00 d0 06 00 04
  css@0x06D8: 01 00 00 ff 3b 12 00 00 17 05 00 00 9b 02 00 00 b5 12 00 00
```

**Widget `[2]` @ `0x00E0` (`type=0x1B`, `28 B`, `css=0x06B0`):**
```text
  +0x00: 1b 00 01 1c 00 ff ff ff 00 6c 00 04 84 06 00 04
  +0x10: 0c 00 1e 00 78 00 8e 00 a8 06 00 04
  css@0x06B0: 01 00 00 ff 94 11 00 00 c1 02 00 00 e8 03 00 00 e9 14 00 00
```

**Widget `[3]` @ `0x00FC` (`type=0x0A`, `100 B`, `css=0x0684`):**
```text
  +0x00: 0a 00 01 64 00 ff ff ff 00 28 00 04 58 06 00 04
  +0x10: 72 74 63 00 03 00 00 00 00 ff ff ff 68 3a 6d 00
  +0x20: 03 00 00 00 84 7f c0 08 e8 97 f4 00 ff ff ff 64
  +0x30: ff ff ff 64 03 00 04 00 05 00 06 00 07 00 08 00
  +0x40: 09 00 0a 00 0b 00 0c 00 02 00 ff ff ff ff ff ff
  +0x50: ff ff ff ff ff ff ff ff ff ff ff ff 7c 06 00 04
  +0x60: 80 06 00 04
  css@0x0684: 01 00 00 ff ca 08 00 00 4e 03 00 00 7c 15 00 00 17 05 00 00
```

**Widget `[4]` @ `0x0160` (`type=0x08`, `52 B`, `css=0x064C`):**
```text
  +0x00: 08 00 01 34 00 ff ff ff 00 20 00 04 20 06 00 04
  +0x10: 62 6c 65 00 03 00 00 00 00 ff 00 00 00 00 00 ff
  +0x20: 64 00 ff ff 44 06 00 04 00 00 00 00 50 06 00 04
  +0x30: 54 06 00 04
  css@0x064C: 01 00 00 ff 41 11 00 00 c4 09 00 00 b9 04 00 00 ed 01 00 00
```

**Widget `[5]` @ `0x0194` (`type=0x08`, `52 B`, `css=0x060C`):**
```text
  +0x00: 08 00 01 34 00 ff ff ff 01 20 00 04 e0 05 00 04
  +0x10: 61 6d 70 6d 00 00 00 00 00 ff 00 00 00 00 00 ff
  +0x20: 64 00 ff ff 04 06 00 04 00 00 00 00 18 06 00 04
  +0x30: 1c 06 00 04
  css@0x060C: 01 00 00 ff 4d 0f 00 00 7b 0d 00 00 a1 08 00 00 a7 01 00 00
```

**Widget `[6]` @ `0x01C8` (`type=0x0F`, `100 B`, `css=0x05E0`):**
```text
  +0x00: 0f 00 01 64 00 ff ff ff 00 3c 00 04 b4 05 00 04
  +0x10: 68 65 61 72 74 00 00 00 25 30 33 64 00 00 00 00
  +0x20: ac c6 c0 08 e8 97 f4 00 ff ff ff 64 ff ff ff 64
  +0x30: 0e 00 0f 00 10 00 11 00 12 00 13 00 14 00 15 00
  +0x40: 16 00 17 00 ff ff ff ff ff ff ff ff ff ff ff ff
  +0x50: ff ff ff ff ff ff ff ff 0d 00 ff ff d8 05 00 04
  +0x60: dc 05 00 04
  css@0x05E0: 01 00 00 ff 65 04 00 00 9e 0d 00 00 dc 05 00 00 7a 02 00 00
```

**Widget `[7]` @ `0x022C` (`type=0x0F`, `100 B`, `css=0x05B4`):**
```text
  +0x00: 0f 00 01 64 00 ff ff ff 01 3c 00 04 88 05 00 04
  +0x10: 73 74 65 70 00 00 00 00 25 30 35 64 00 00 00 00
  +0x20: 08 db c0 08 e8 97 f4 00 ff ff ff 64 ff ff ff 64
  +0x30: 0e 00 0f 00 10 00 11 00 12 00 13 00 14 00 15 00
  +0x40: 16 00 17 00 ff ff ff ff ff ff ff ff ff ff ff ff
  +0x50: ff ff ff ff ff ff ff ff ff ff ff ff ac 05 00 04
  +0x60: b0 05 00 04
  css@0x05B4: 01 00 00 ff 82 1b 00 00 9e 0d 00 00 c4 09 00 00 7a 02 00 00
```

**Widget `[8]` @ `0x0290` (`type=0x0F`, `100 B`, `css=0x0588`):**
```text
  +0x00: 0f 00 01 64 00 ff ff ff 02 3c 00 04 5c 05 00 04
  +0x10: 63 61 6c 00 03 00 00 00 25 30 34 64 00 00 00 00
  +0x20: fc ee c0 08 e8 97 f4 00 ff ff ff 64 ff ff ff 64
  +0x30: 23 00 24 00 25 00 26 00 27 00 28 00 29 00 2a 00
  +0x40: 2b 00 2c 00 ff ff ff ff ff ff ff ff ff ff ff ff
  +0x50: ff ff ff ff ff ff ff ff ff ff ff ff 80 05 00 04
  +0x60: 84 05 00 04
  css@0x0588: 01 00 00 ff 53 07 00 00 2f 15 00 00 8f 04 00 00 61 01 00 00
```

**Widget `[9]` @ `0x02F4` (`type=0x0F`, `100 B`, `css=0x055C`):**
```text
  +0x00: 0f 00 01 64 00 ff ff ff 03 3c 00 04 30 05 00 04
  +0x10: 77 65 61 74 68 65 72 00 25 64 00 00 03 00 00 00
  +0x20: f8 02 c1 08 e8 97 f4 00 ff ff ff 64 ff ff ff 64
  +0x30: 23 00 24 00 25 00 26 00 27 00 28 00 29 00 2a 00
  +0x40: 2b 00 2c 00 ff ff ff ff ff ff ff ff ff ff ff ff
  +0x50: ff ff ff ff ff ff ff ff 22 00 ff ff 54 05 00 04
  +0x60: 58 05 00 04
  css@0x055C: 01 00 00 ff 58 1b 00 00 2f 15 00 00 6b 03 00 00 61 01 00 00
```

**Widget `[10]` @ `0x0358` (`type=0x08`, `52 B`, `css=0x0524`):**
```text
  +0x00: 08 00 01 34 00 ff ff ff 02 20 00 04 f8 04 00 04
  +0x10: 75 5f 77 65 61 74 68 00 00 ff 00 00 00 00 00 ff
  +0x20: 64 00 ff ff 1c 05 00 04 00 00 00 00 28 05 00 04
  +0x30: 2c 05 00 04
  css@0x0524: 01 00 00 ff c3 1e 00 00 2f 15 00 00 a1 01 00 00 61 01 00 00
```

**Widget `[11]` @ `0x038C` (`type=0x08`, `52 B`, `css=0x04D4`):**
```text
  +0x00: 08 00 01 34 00 ff ff ff 03 20 00 04 a8 04 00 04
  +0x10: 77 65 65 6b 00 00 00 00 00 ff 00 00 00 00 00 ff
  +0x20: 64 00 ff ff cc 04 00 04 00 00 00 00 f0 04 00 04
  +0x30: f4 04 00 04
  css@0x04D4: 01 00 00 ff 06 0d 00 00 d6 16 00 00 83 0d 00 00 48 0b 00 00
```

**Widget `[12]` @ `0x03C0` (`type=0x0A`, `100 B`, `css=0x04A8`):**
```text
  +0x00: 0a 00 01 64 00 ff ff ff 01 28 00 04 7c 04 00 04
  +0x10: 72 74 63 00 03 00 00 00 00 ff ff ff 44 00 00 00
  +0x20: 03 00 00 00 dc 4a c1 08 e8 97 f4 00 ff ff ff 64
  +0x30: ff ff ff 64 18 00 19 00 1a 00 1b 00 1c 00 1d 00
  +0x40: 1e 00 1f 00 20 00 21 00 ff ff ff ff ff ff ff ff
  +0x50: ff ff ff ff ff ff ff ff ff ff ff ff a0 04 00 04
  +0x60: a4 04 00 04
  css@0x04A8: 01 00 00 ff be 11 00 00 3c 1b 00 00 95 03 00 00 57 02 00 00
```

**Widget `[13]` @ `0x0424` (`type=0x08`, `52 B`, `css=0x0458`):**
```text
  +0x00: 08 00 01 34 00 ff ff ff 04 20 00 04 2c 04 00 04
  +0x10: 77 65 61 5f 6d 61 70 00 00 ff 00 00 00 00 00 ff
  +0x20: 64 00 ff ff 50 04 00 04 00 00 00 00 74 04 00 04
  +0x30: 78 04 00 04
  css@0x0458: 01 00 00 ff ff 1b 00 00 9c 11 00 00 ee 02 00 00 7a 02 00 00
```

#### Cross-Dial `.sty` Scene Graph Comparison (`WATCH000`, `WATCH012`, `WATCH187`, `WATCH189`, `WATCH308`, `WATCH337`)

#### Style Tree Summary: `watch000.sty` (`2,020 B`, Root Children = `4`)

| Child # | Offset | Type | Size (B) | Widget ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | ASCII Signature |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `0x00A8` | `0x19` | `28` | `0x04006400` | `0x06AC` | `(4709,2078,584,3099)` | `(113,59,14,88)` | `............` |
| `1` | `0x00C4` | `0x1A` | `28` | `0x04006800` | `0x0684` | `(4667,1127,667,4085)` | `(112,32,16,116)` | `........|...` |
| `2` | `0x00E0` | `0x1B` | `28` | `0x04006C00` | `0x065C` | `(4667,317,959,6867)` | `(112,9,23,195)` | `..E.....T...` |
| `3` | `0x00FC` | `0x03` | `28` | `0x04000C01` | `0x0630` | `(1584,3170,5250,3310)` | `(38,90,126,94)` | `(...,.......` |

#### Style Tree Summary: `watch012.sty` (`1,410 B`, Root Children = `9`)

| Child # | Offset | Type | Size (B) | Widget ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | ASCII Signature |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `0x00A8` | `0x19` | `28` | `0x04006400` | `0x0488` | `(4584,2219,834,2888)` | `(110,63,20,82)` | `....x.......` |
| `1` | `0x00C4` | `0x1A` | `28` | `0x04006800` | `0x0460` | `(4584,1162,834,3944)` | `(110,33,20,112)` | `....x...X...` |
| `2` | `0x00E0` | `0x1B` | `28` | `0x04006C00` | `0x0438` | `(4500,740,1000,5141)` | `(108,21,24,146)` | `....x...0...` |
| `3` | `0x00FC` | `0x0F` | `100` | `0x04003C00` | `0x040C` | `(6167,2430,1584,599)` | `(148,69,38,17)` | `dist....%02d.%01d.0........d` |
| `4` | `0x0160` | `0x0F` | `100` | `0x04003C01` | `0x03E0` | `(1584,4824,1000,458)` | `(38,137,24,13)` | `heart...%03d....xG0........d` |
| `5` | `0x01C4` | `0x0A` | `100` | `0x04002800` | `0x03B4` | `(6917,4648,1334,810)` | `(166,132,32,23)` | `rtc.........h........[0.....` |
| `6` | `0x0228` | `0x0A` | `100` | `0x04002801` | `0x0388` | `(8584,4648,1334,810)` | `(206,132,32,23)` | `rtc.........m........r0.....` |
| `7` | `0x028C` | `0x0F` | `100` | `0x04003C02` | `0x035C` | `(6167,7008,2917,599)` | `(148,199,70,17)` | `cal.....%04d......0........d` |
| `8` | `0x02F0` | `0x08` | `52` | `0x04002000` | `0x0324` | `(8167,6198,1000,423)` | `(196,176,24,12)` | `ble.............d...........` |

#### Style Tree Summary: `watch187.sty` (`2,450 B`, Root Children = `17`)

| Child # | Offset | Type | Size (B) | Widget ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | ASCII Signature |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `0x00A8` | `0x19` | `28` | `0x04006400` | `0x084C` | `(4667,2853,667,2360)` | `(112,81,16,67)` | `....x...D...` |
| `1` | `0x00C4` | `0x1A` | `28` | `0x04006800` | `0x0824` | `(4667,1444,667,3768)` | `(112,41,16,107)` | `....x.......` |
| `2` | `0x00E0` | `0x1B` | `28` | `0x04006C00` | `0x07FC` | `(4750,1057,500,4860)` | `(114,30,12,138)` | `....x.......` |
| `3` | `0x00FC` | `0x08` | `52` | `0x04002000` | `0x07C8` | `(417,423,1667,1409)` | `(10,12,40,40)` | `btn_spt.........d...........` |
| `4` | `0x0130` | `0x08` | `52` | `0x04002001` | `0x0780` | `(6417,493,3334,2219)` | `(154,14,80,63)` | `sprg............d...x.......` |
| `5` | `0x0164` | `0x0A` | `100` | `0x04002800` | `0x0754` | `(3250,2782,2250,529)` | `(78,79,54,15)` | `rtc.........h:m.......3.....` |
| `6` | `0x01C8` | `0x08` | `52` | `0x04002002` | `0x0720` | `(5500,2782,250,529)` | `(132,79,6,15)` | `none............d...........` |
| `7` | `0x01FC` | `0x0A` | `100` | `0x04002801` | `0x06F4` | `(5750,2782,1000,529)` | `(138,79,24,15)` | `rtc.........s.........3.....` |
| `8` | `0x0260` | `0x0F` | `100` | `0x04003C00` | `0x06C8` | `(1750,5106,1750,529)` | `(42,145,42,15)` | `dist....%02d.%01d.4........d` |
| `9` | `0x02C4` | `0x08` | `52` | `0x04002003` | `0x0678` | `(6500,4402,1584,493)` | `(156,125,38,14)` | `week............d...p.......` |
| `10` | `0x02F8` | `0x0A` | `100` | `0x04002802` | `0x064C` | `(6834,5106,1000,529)` | `(164,145,24,15)` | `rtc.........D.......0;4.....` |
| `11` | `0x035C` | `0x08` | `52` | `0x04002004` | `0x05FC` | `(4250,6409,1584,1092)` | `(102,182,38,31)` | `wea_map.........d...........` |
| `12` | `0x0390` | `0x08` | `52` | `0x04002005` | `0x05B4` | `(250,7289,3334,2219)` | `(6,207,80,63)` | `bat.............d...........` |
| `13` | `0x03C4` | `0x0F` | `100` | `0x04003C01` | `0x0588` | `(417,8944,1250,458)` | `(10,254,30,13)` | `bat_pre.%03d....H.4........d` |
| `14` | `0x0428` | `0x08` | `52` | `0x04002006` | `0x0554` | `(1667,8944,500,458)` | `(40,254,12,13)` | `none............d...L.......` |
| `15` | `0x045C` | `0x0F` | `100` | `0x04003C02` | `0x0528` | `(8000,8627,1584,529)` | `(192,245,38,15)` | `heart...%03d......4........d` |
| `16` | `0x04C0` | `0x08` | `52` | `0x04002007` | `0x04F4` | `(7875,8029,1792,1515)` | `(189,228,43,43)` | `btn_hr..........d...........` |

#### Style Tree Summary: `watch189.sty` (`1,674 B`, Root Children = `11`)

| Child # | Offset | Type | Size (B) | Widget ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | ASCII Signature |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `0x00A8` | `0x19` | `28` | `0x04006400` | `0x057C` | `(4792,2536,84,71)` | `(115,72,2,2)` | `............` |
| `1` | `0x00C4` | `0x1A` | `28` | `0x04006800` | `0x0554` | `(4875,775,84,71)` | `(117,22,2,2)` | `............` |
| `2` | `0x00E0` | `0x1B` | `28` | `0x04006C00` | `0x052C` | `(4709,247,0,0)` | `(113,7,0,0)` | `............` |
| `3` | `0x00FC` | `0x0A` | `100` | `0x04002800` | `0x0500` | `(500,1339,5834,3416)` | `(12,38,140,97)` | `rtc.........h........#......` |
| `4` | `0x0160` | `0x0A` | `100` | `0x04002801` | `0x04D4` | `(500,5282,5834,3416)` | `(12,150,140,97)` | `rtc.........m........9......` |
| `5` | `0x01C4` | `0x08` | `52` | `0x04002000` | `0x0498` | `(7417,1726,834,529)` | `(178,49,20,15)` | `bat.............d...........` |
| `6` | `0x01F8` | `0x08` | `52` | `0x04002001` | `0x0460` | `(8584,1726,917,529)` | `(206,49,22,15)` | `ble.............d...X.......` |
| `7` | `0x022C` | `0x08` | `52` | `0x04002002` | `0x0410` | `(7250,2817,1667,564)` | `(174,80,40,16)` | `week............d...........` |
| `8` | `0x0260` | `0x0A` | `100` | `0x04002802` | `0x03E4` | `(7167,3698,2250,493)` | `(172,105,54,14)` | `rtc.........M/D.............` |
| `9` | `0x02C4` | `0x0F` | `100` | `0x04003C00` | `0x03B8` | `(7584,5740,1500,493)` | `(182,163,36,14)` | `heart...%03d...............d` |
| `10` | `0x0328` | `0x0F` | `100` | `0x04003C01` | `0x038C` | `(7084,7712,2500,634)` | `(170,219,60,18)` | `step....%05d...............d` |

#### Style Tree Summary: `watch308.sty` (`1,556 B`, Root Children = `10`)

| Child # | Offset | Type | Size (B) | Widget ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | ASCII Signature |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `0x00A8` | `0x19` | `28` | `0x04006400` | `0x0514` | `(0,0,0,0)` | `(0,0,0,0)` | `............` |
| `1` | `0x00C4` | `0x1A` | `28` | `0x04006800` | `0x04EC` | `(0,0,0,0)` | `(0,0,0,0)` | `............` |
| `2` | `0x00E0` | `0x1B` | `28` | `0x04006C00` | `0x04C4` | `(0,0,0,0)` | `(0,0,0,0)` | `............` |
| `3` | `0x00FC` | `0x0A` | `100` | `0x04002800` | `0x0498` | `(2084,141,2667,1057)` | `(50,4,64,30)` | `rtc.........h........!......` |
| `4` | `0x0160` | `0x08` | `52` | `0x04002000` | `0x0464` | `(4750,141,459,1057)` | `(114,4,11,30)` | `none............d...\.......` |
| `5` | `0x0194` | `0x0A` | `100` | `0x04002801` | `0x0438` | `(5209,141,2667,1057)` | `(125,4,64,30)` | `rtc.........m.......tN......` |
| `6` | `0x01F8` | `0x0A` | `100` | `0x04002802` | `0x040C` | `(1542,1796,2375,423)` | `(37,51,57,12)` | `rtc.........M/D......d......` |
| `7` | `0x025C` | `0x0F` | `100` | `0x04003C00` | `0x03E0` | `(8042,2958,1500,388)` | `(193,84,36,11)` | `heart...%03d....d{.........d` |
| `8` | `0x02C0` | `0x0F` | `100` | `0x04003C01` | `0x03B4` | `(42,6057,1834,388)` | `(1,172,44,11)` | `cal.....%04d....\..........d` |
| `9` | `0x0324` | `0x0F` | `100` | `0x04003C02` | `0x0388` | `(6959,8803,2292,388)` | `(167,250,55,11)` | `step....%05d...............d` |

#### Style Tree Summary: `watch337.sty` (`2,088 B`, Root Children = `14`)

| Child # | Offset | Type | Size (B) | Widget ID | CSS Offset | CSS `(x, y, w, h)` | Pixel `(x, y, w, h)` | ASCII Signature |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `0x00A8` | `0x19` | `28` | `0x04006400` | `0x0700` | `(4667,2148,667,3662)` | `(112,61,16,104)` | `....x.......` |
| `1` | `0x00C4` | `0x1A` | `28` | `0x04006800` | `0x06D8` | `(4667,1303,667,4789)` | `(112,37,16,136)` | `....x.......` |
| `2` | `0x00E0` | `0x1B` | `28` | `0x04006C00` | `0x06B0` | `(4500,705,1000,5353)` | `(108,20,24,152)` | `....x.......` |
| `3` | `0x00FC` | `0x0A` | `100` | `0x04002800` | `0x0684` | `(2250,846,5500,1303)` | `(54,24,132,37)` | `rtc.........h:m.............` |
| `4` | `0x0160` | `0x08` | `52` | `0x04002000` | `0x064C` | `(4417,2500,1209,493)` | `(106,71,29,14)` | `ble.............d...D.......` |
| `5` | `0x0194` | `0x08` | `52` | `0x04002001` | `0x060C` | `(3917,3451,2209,423)` | `(94,98,53,12)` | `ampm............d...........` |
| `6` | `0x01C8` | `0x0F` | `100` | `0x04003C00` | `0x05E0` | `(1125,3486,1500,634)` | `(27,99,36,18)` | `heart...%03d...............d` |
| `7` | `0x022C` | `0x0F` | `100` | `0x04003C01` | `0x05B4` | `(7042,3486,2500,634)` | `(169,99,60,18)` | `step....%05d...............d` |
| `8` | `0x0290` | `0x0F` | `100` | `0x04003C02` | `0x0588` | `(1875,5423,1167,353)` | `(45,154,28,10)` | `cal.....%04d...............d` |
| `9` | `0x02F4` | `0x0F` | `100` | `0x04003C03` | `0x055C` | `(7000,5423,875,353)` | `(168,154,21,10)` | `weather.%d.................d` |
| `10` | `0x0358` | `0x08` | `52` | `0x04002002` | `0x0524` | `(7875,5423,417,353)` | `(189,154,10,10)` | `u_weath.........d...........` |
| `11` | `0x038C` | `0x08` | `52` | `0x04002003` | `0x04D4` | `(3334,5846,3459,2888)` | `(80,166,83,82)` | `week............d...........` |
| `12` | `0x03C0` | `0x0A` | `100` | `0x04002801` | `0x04A8` | `(4542,6972,917,599)` | `(109,198,22,17)` | `rtc.........D........J......` |
| `13` | `0x0424` | `0x08` | `52` | `0x04002004` | `0x0458` | `(7167,4508,750,634)` | `(172,128,18,18)` | `wea_map.........d...P.......` |

### B.3 Complete 85-Sprite `RU30` Image Descriptor Table (`watch337.res`, 206,077 Bytes)

| Img Index | ID Hex | Format | Dim (`W x H`) | Payload Offset | Length (B) | Header CRC | Data CRC | Role / Group |
| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |
| `0` | `0x01` | `0x24010000` | `240 x 284` | `0x000AE0` | `62,823` | `0xE59A` | `0x8BE1` | Full-Screen Dial Background (`img[0]`, Swapped per Design) |
| `1` | `0x02` | `0x30020000` | `19 x 37` | `0x010047` | `464` | `0x56B6` | `0x68AC` | 28x37 White Colon Glyph `:` |
| `2` | `0x03` | `0x30030000` | `28 x 37` | `0x010217` | `1,310` | `0xA1A1` | `0xD62C` | 28x37 White Numeral `'0'` (`BFM1` `HH:MM:SS`) |
| `3` | `0x04` | `0x30040000` | `28 x 37` | `0x010735` | `845` | `0xEE40` | `0x7EAC` | 28x37 White Numeral `'1'` (`BFM1` `HH:MM:SS`) |
| `4` | `0x05` | `0x30050000` | `28 x 37` | `0x010A82` | `1,049` | `0x1C14` | `0xC924` | 28x37 White Numeral `'2'` (`BFM1` `HH:MM:SS`) |
| `5` | `0x06` | `0x30060000` | `28 x 37` | `0x010E9B` | `1,173` | `0xDAD9` | `0x09D2` | 28x37 White Numeral `'3'` (`BFM1` `HH:MM:SS`) |
| `6` | `0x07` | `0x30070000` | `28 x 37` | `0x011330` | `1,036` | `0x0BDD` | `0x1B86` | 28x37 White Numeral `'4'` (`BFM1` `HH:MM:SS`) |
| `7` | `0x08` | `0x30080000` | `28 x 37` | `0x01173C` | `1,092` | `0x3341` | `0xD00C` | 28x37 White Numeral `'5'` (`BFM1` `HH:MM:SS`) |
| `8` | `0x09` | `0x30090000` | `28 x 37` | `0x011B80` | `1,129` | `0x3520` | `0xA2BF` | 28x37 White Numeral `'6'` (`BFM1` `HH:MM:SS`) |
| `9` | `0x0A` | `0x300A0000` | `28 x 37` | `0x011FE9` | `982` | `0x8946` | `0xAF56` | 28x37 White Numeral `'7'` (`BFM1` `HH:MM:SS`) |
| `10` | `0x0B` | `0x300B0000` | `28 x 37` | `0x0123BF` | `1,352` | `0xC5E2` | `0x7A89` | 28x37 White Numeral `'8'` (`BFM1` `HH:MM:SS`) |
| `11` | `0x0C` | `0x300C0000` | `28 x 37` | `0x012907` | `1,147` | `0x6A96` | `0xB890` | 28x37 White Numeral `'9'` (`BFM1` `HH:MM:SS`) |
| `12` | `0x0D` | `0x300D0000` | `12 x 18` | `0x012D82` | `204` | `0x62E5` | `0xA6F0` | 12x18 Medium White Numeral `'0'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `13` | `0x0E` | `0x300E0000` | `12 x 18` | `0x012E4E` | `581` | `0xB1C0` | `0x7D28` | 12x18 Medium White Numeral `'1'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `14` | `0x0F` | `0x300F0000` | `12 x 18` | `0x013093` | `422` | `0x723B` | `0xC118` | 12x18 Medium White Numeral `'2'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `15` | `0x10` | `0x30100000` | `12 x 18` | `0x013239` | `486` | `0xBE36` | `0xB2AE` | 12x18 Medium White Numeral `'3'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `16` | `0x11` | `0x30110000` | `12 x 18` | `0x01341F` | `535` | `0xA439` | `0x9E4E` | 12x18 Medium White Numeral `'4'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `17` | `0x12` | `0x30120000` | `12 x 18` | `0x013636` | `498` | `0xE4EB` | `0x869C` | 12x18 Medium White Numeral `'5'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `18` | `0x13` | `0x30130000` | `12 x 18` | `0x013828` | `489` | `0x56B7` | `0xD7A7` | 12x18 Medium White Numeral `'6'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `19` | `0x14` | `0x30140000` | `12 x 18` | `0x013A11` | `507` | `0xC78C` | `0x91FA` | 12x18 Medium White Numeral `'7'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `20` | `0x15` | `0x30150000` | `12 x 18` | `0x013C0C` | `457` | `0x387E` | `0x9CA9` | 12x18 Medium White Numeral `'8'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `21` | `0x16` | `0x30160000` | `12 x 18` | `0x013DD5` | `586` | `0x5703` | `0x7006` | 12x18 Medium White Numeral `'9'` (`BFM2/BFM3` `h`, `m`, `heart`, `step`) |
| `22` | `0x17` | `0x30170000` | `12 x 18` | `0x01401F` | `531` | `0xEB68` | `0xB667` | 11x17 Small Day-of-Month Numeral `'0'` |
| `23` | `0x18` | `0x30180000` | `11 x 17` | `0x014232` | `539` | `0xE80A` | `0xE538` | 11x17 Small Day-of-Month Numeral `'1'` |
| `24` | `0x19` | `0x30190000` | `11 x 17` | `0x01444D` | `400` | `0x85E5` | `0xBF34` | 11x17 Small Day-of-Month Numeral `'2'` |
| `25` | `0x1A` | `0x301A0000` | `11 x 17` | `0x0145DD` | `441` | `0x8616` | `0x34C4` | 11x17 Small Day-of-Month Numeral `'3'` |
| `26` | `0x1B` | `0x301B0000` | `11 x 17` | `0x014796` | `480` | `0xD23E` | `0xF81E` | 11x17 Small Day-of-Month Numeral `'4'` |
| `27` | `0x1C` | `0x301C0000` | `12 x 17` | `0x014976` | `473` | `0x89ED` | `0x635E` | 11x17 Small Day-of-Month Numeral `'5'` |
| `28` | `0x1D` | `0x301D0000` | `11 x 17` | `0x014B4F` | `457` | `0xA383` | `0xE175` | 11x17 Small Day-of-Month Numeral `'6'` |
| `29` | `0x1E` | `0x301E0000` | `11 x 17` | `0x014D18` | `502` | `0x4422` | `0xF888` | 11x17 Small Day-of-Month Numeral `'7'` |
| `30` | `0x1F` | `0x301F0000` | `11 x 17` | `0x014F0E` | `407` | `0xF173` | `0x625C` | 11x17 Small Day-of-Month Numeral `'8'` |
| `31` | `0x20` | `0x30200000` | `11 x 17` | `0x0150A5` | `541` | `0xCEFD` | `0x9505` | 11x17 Small Day-of-Month Numeral `'9'` |
| `32` | `0x21` | `0x30210000` | `11 x 17` | `0x0152C2` | `479` | `0x8B53` | `0xB975` | UI Glyph / Icon Sprite (`11x17`) |
| `33` | `0x22` | `0x30220000` | `7 x 10` | `0x0154A1` | `102` | `0x78D2` | `0x96EB` | UI Glyph / Icon Sprite (`7x10`) |
| `34` | `0x23` | `0x30230000` | `7 x 10` | `0x015507` | `256` | `0xA0D2` | `0xC004` | 7x10 Micro Kcal/Temp Numeral `'0'` |
| `35` | `0x24` | `0x30240000` | `7 x 10` | `0x015607` | `225` | `0x7332` | `0xF52A` | 7x10 Micro Kcal/Temp Numeral `'1'` |
| `36` | `0x25` | `0x30250000` | `7 x 10` | `0x0156E8` | `227` | `0x2947` | `0x9FEC` | 7x10 Micro Kcal/Temp Numeral `'2'` |
| `37` | `0x26` | `0x30260000` | `7 x 10` | `0x0157CB` | `241` | `0x9D23` | `0xB2B4` | 7x10 Micro Kcal/Temp Numeral `'3'` |
| `38` | `0x27` | `0x30270000` | `7 x 10` | `0x0158BC` | `228` | `0xD6FC` | `0x6D55` | 7x10 Micro Kcal/Temp Numeral `'4'` |
| `39` | `0x28` | `0x30280000` | `7 x 10` | `0x0159A0` | `226` | `0xF547` | `0x69BD` | 7x10 Micro Kcal/Temp Numeral `'5'` |
| `40` | `0x29` | `0x30290000` | `7 x 10` | `0x015A82` | `245` | `0x1ECD` | `0xDB44` | 7x10 Micro Kcal/Temp Numeral `'6'` |
| `41` | `0x2A` | `0x302A0000` | `7 x 10` | `0x015B77` | `220` | `0xCD27` | `0x7155` | 7x10 Micro Kcal/Temp Numeral `'7'` |
| `42` | `0x2B` | `0x302B0000` | `7 x 10` | `0x015C53` | `256` | `0xFE53` | `0x1016` | 7x10 Micro Kcal/Temp Numeral `'8'` |
| `43` | `0x2C` | `0x302C0000` | `7 x 10` | `0x015D53` | `246` | `0xF322` | `0x4BCC` | 7x10 Micro Kcal/Temp Numeral `'9'` |
| `44` | `0x2D` | `0x302D0000` | `18 x 18` | `0x015E49` | `405` | `0x1ED7` | `0x8817` | UI Glyph / Icon Sprite (`18x18`) |
| `45` | `0x2E` | `0x302E0000` | `18 x 18` | `0x015FDE` | `458` | `0xAA23` | `0x65E3` | UI Glyph / Icon Sprite (`18x18`) |
| `46` | `0x2F` | `0x302F0000` | `18 x 18` | `0x0161A8` | `430` | `0x1A84` | `0xC81D` | UI Glyph / Icon Sprite (`18x18`) |
| `47` | `0x30` | `0x30300000` | `18 x 18` | `0x016356` | `335` | `0xC756` | `0x8FCD` | UI Glyph / Icon Sprite (`18x18`) |
| `48` | `0x31` | `0x30310000` | `18 x 18` | `0x0164A5` | `472` | `0xE852` | `0x5A4C` | UI Glyph / Icon Sprite (`18x18`) |
| `49` | `0x32` | `0x30320000` | `18 x 18` | `0x01667D` | `421` | `0xA054` | `0x71B1` | UI Glyph / Icon Sprite (`18x18`) |
| `50` | `0x33` | `0x30330000` | `18 x 18` | `0x016822` | `395` | `0x0F8D` | `0x2FEB` | UI Glyph / Icon Sprite (`18x18`) |
| `51` | `0x34` | `0x30340000` | `18 x 18` | `0x0169AD` | `526` | `0x4AC0` | `0x2872` | UI Glyph / Icon Sprite (`18x18`) |
| `52` | `0x35` | `0x30350000` | `18 x 18` | `0x016BBB` | `560` | `0x448C` | `0x9491` | UI Glyph / Icon Sprite (`18x18`) |
| `53` | `0x36` | `0x30360000` | `18 x 18` | `0x016DEB` | `492` | `0xC85F` | `0xFD69` | UI Glyph / Icon Sprite (`18x18`) |
| `54` | `0x37` | `0x30370000` | `18 x 18` | `0x016FD7` | `407` | `0xCFF8` | `0x4E43` | UI Glyph / Icon Sprite (`18x18`) |
| `55` | `0x38` | `0x30380000` | `18 x 18` | `0x01716E` | `666` | `0xA395` | `0x0B19` | UI Glyph / Icon Sprite (`18x18`) |
| `56` | `0x39` | `0x30390000` | `18 x 18` | `0x017408` | `485` | `0x2A48` | `0x089A` | UI Glyph / Icon Sprite (`18x18`) |
| `57` | `0x3A` | `0x303A0000` | `18 x 18` | `0x0175ED` | `472` | `0xA65E` | `0x6C78` | UI Glyph / Icon Sprite (`18x18`) |
| `58` | `0x3B` | `0x303B0000` | `53 x 12` | `0x0177C5` | `874` | `0xFD87` | `0xC79C` | UI Glyph / Icon Sprite (`53x12`) |
| `59` | `0x3C` | `0x303C0000` | `53 x 12` | `0x017B2F` | `1,168` | `0xE2CC` | `0xA10F` | UI Glyph / Icon Sprite (`53x12`) |
| `60` | `0x3D` | `0x303D0000` | `53 x 12` | `0x017FBF` | `874` | `0xDBFE` | `0x9BEE` | UI Glyph / Icon Sprite (`53x12`) |
| `61` | `0x3E` | `0x303E0000` | `53 x 12` | `0x018329` | `1,168` | `0x712A` | `0x693C` | UI Glyph / Icon Sprite (`53x12`) |
| `62` | `0x3F` | `0x303F0000` | `53 x 12` | `0x0187B9` | `874` | `0x22D5` | `0xF6FE` | UI Glyph / Icon Sprite (`53x12`) |
| `63` | `0x40` | `0x30400000` | `53 x 12` | `0x018B23` | `1,168` | `0x46BC` | `0xD22B` | UI Glyph / Icon Sprite (`53x12`) |
| `64` | `0x41` | `0x30410000` | `29 x 14` | `0x018FB3` | `663` | `0xFEC4` | `0xC3D4` | UI Glyph / Icon Sprite (`29x14`) |
| `65` | `0x42` | `0x30420000` | `29 x 14` | `0x01924A` | `592` | `0xF7A8` | `0xBB89` | UI Glyph / Icon Sprite (`29x14`) |
| `66` | `0x43` | `0x30430000` | `10 x 10` | `0x01949A` | `251` | `0xAB9E` | `0x80CE` | UI Glyph / Icon Sprite (`10x10`) |
| `67` | `0x44` | `0x30440000` | `10 x 10` | `0x019595` | `230` | `0xDDD2` | `0x7DCF` | UI Glyph / Icon Sprite (`10x10`) |
| `68` | `0x45` | `0x30450000` | `83 x 82` | `0x01967B` | `5,598` | `0x852C` | `0xBA1C` | UI Glyph / Icon Sprite (`83x82`) |
| `69` | `0x46` | `0x30460000` | `83 x 82` | `0x01AC59` | `5,606` | `0x5EAD` | `0x8A33` | UI Glyph / Icon Sprite (`83x82`) |
| `70` | `0x47` | `0x30470000` | `83 x 82` | `0x01C23F` | `5,583` | `0xD420` | `0x402D` | UI Glyph / Icon Sprite (`83x82`) |
| `71` | `0x48` | `0x30480000` | `83 x 82` | `0x01D80E` | `5,575` | `0x0CDC` | `0xFBA8` | UI Glyph / Icon Sprite (`83x82`) |
| `72` | `0x49` | `0x30490000` | `83 x 82` | `0x01EDD5` | `5,606` | `0x8E86` | `0x4240` | UI Glyph / Icon Sprite (`83x82`) |
| `73` | `0x4A` | `0x304A0000` | `83 x 82` | `0x0203BB` | `5,602` | `0x32A6` | `0xC1BE` | UI Glyph / Icon Sprite (`83x82`) |
| `74` | `0x4B` | `0x304B0000` | `83 x 82` | `0x02199D` | `5,566` | `0x7F30` | `0x7BCF` | UI Glyph / Icon Sprite (`83x82`) |
| `75` | `0x4C` | `0x304C0000` | `83 x 82` | `0x022F5B` | `6,595` | `0xD602` | `0x06CC` | 83x82 Weekday Dial Graphic `#0` |
| `76` | `0x4D` | `0x304D0000` | `83 x 82` | `0x02491E` | `6,603` | `0x8C08` | `0x42A4` | 83x82 Weekday Dial Graphic `#1` |
| `77` | `0x4E` | `0x304E0000` | `83 x 82` | `0x0262E9` | `6,580` | `0x5468` | `0x7635` | 83x82 Weekday Dial Graphic `#2` |
| `78` | `0x4F` | `0x304F0000` | `83 x 82` | `0x027C9D` | `6,572` | `0x5892` | `0x0ACF` | 83x82 Weekday Dial Graphic `#3` |
| `79` | `0x50` | `0x30500000` | `83 x 82` | `0x029649` | `6,603` | `0xF8F7` | `0xD95A` | 83x82 Weekday Dial Graphic `#4` |
| `80` | `0x51` | `0x30510000` | `83 x 82` | `0x02B014` | `6,599` | `0xE112` | `0x2C49` | 83x82 Weekday Dial Graphic `#5` |
| `81` | `0x52` | `0x30520000` | `83 x 82` | `0x02C9DB` | `6,563` | `0xC3B6` | `0xEAC0` | 83x82 Weekday Dial Graphic `#6` |
| `82` | `0x53` | `0x30530000` | `16 x 104` | `0x02E37E` | `4,737` | `0x02B4` | `0x7A0F` | 16x104 Rotating Hour Analog Hand (`0x19`) |
| `83` | `0x54` | `0x30540000` | `16 x 136` | `0x02F5FF` | `6,460` | `0x4987` | `0xE3B1` | 16x136 Rotating Minute Analog Hand (`0x1A`) |
| `84` | `0x55` | `0x30550000` | `24 x 152` | `0x030F3B` | `5,570` | `0xEA6C` | `0xF691` | 24x152 Rotating Second Analog Hand (`0x1B`) |

#### Complete `.res` Sprite Atlases Across All 6 `VEE` ROM Dials

#### Sprite Resource Table: `watch000.res` (56 Images, 111,672 B)

| Idx | ID Hex | Format | Dim (`W x H`) | Offset | Length (B) | Header CRC | Data CRC | Classification |
| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |
| `0` | `0x01` | `0x2C010000` | `10 x 42` | `0x00089C` | `368` | `0xD01B` | `0x9062` | 0x2C010000 |
| `1` | `0x02` | `0x2C020000` | `20 x 42` | `0x000A0C` | `590` | `0x1B23` | `0xD5C0` | 0x2C020000 |
| `2` | `0x03` | `0x2C030000` | `20 x 42` | `0x000C5A` | `440` | `0xDF39` | `0x2BE1` | 0x2C030000 |
| `3` | `0x04` | `0x2C040000` | `20 x 42` | `0x000E12` | `460` | `0xEB73` | `0x817B` | 0x2C040000 |
| `4` | `0x05` | `0x2C050000` | `20 x 42` | `0x000FDE` | `449` | `0xA768` | `0xD3B6` | 0x2C050000 |
| `5` | `0x06` | `0x2C060000` | `20 x 42` | `0x00119F` | `520` | `0x7548` | `0x2162` | 0x2C060000 |
| `6` | `0x07` | `0x2C070000` | `20 x 42` | `0x0013A7` | `461` | `0x46D2` | `0x0286` | 0x2C070000 |
| `7` | `0x08` | `0x2C080000` | `20 x 42` | `0x001574` | `520` | `0x1DA2` | `0x1E83` | 0x2C080000 |
| `8` | `0x09` | `0x2C090000` | `20 x 42` | `0x00177C` | `430` | `0x1AE0` | `0x95EA` | 0x2C090000 |
| `9` | `0x0A` | `0x2C0A0000` | `20 x 42` | `0x00192A` | `570` | `0xA6EB` | `0x4B2A` | 0x2C0A0000 |
| `10` | `0x0B` | `0x2C0B0000` | `20 x 42` | `0x001B64` | `511` | `0x8B76` | `0x5D85` | 0x2C0B0000 |
| `11` | `0x0C` | `0x2C0C0000` | `6 x 18` | `0x001D63` | `127` | `0xAB47` | `0xAB6F` | 0x2C0C0000 |
| `12` | `0x0D` | `0x2C0D0000` | `12 x 18` | `0x001DE2` | `133` | `0x1BCF` | `0x2FCA` | 0x2C0D0000 |
| `13` | `0x0E` | `0x2C0E0000` | `12 x 18` | `0x001E67` | `225` | `0xC847` | `0x30A0` | 0x2C0E0000 |
| `14` | `0x0F` | `0x2C0F0000` | `12 x 18` | `0x001F48` | `283` | `0x790B` | `0x5CEA` | 0x2C0F0000 |
| `15` | `0x10` | `0x2C100000` | `12 x 18` | `0x002063` | `230` | `0xFD55` | `0xD62D` | 0x2C100000 |
| `16` | `0x11` | `0x2C110000` | `12 x 18` | `0x002149` | `249` | `0x4549` | `0x26BC` | 0x2C110000 |
| `17` | `0x12` | `0x2C120000` | `12 x 18` | `0x002242` | `265` | `0xF1C4` | `0x21EE` | 0x2C120000 |
| `18` | `0x13` | `0x2C130000` | `12 x 18` | `0x00234B` | `244` | `0x0015` | `0x7999` | 0x2C130000 |
| `19` | `0x14` | `0x2C140000` | `12 x 18` | `0x00243F` | `256` | `0x43D5` | `0x8E5A` | 0x2C140000 |
| `20` | `0x15` | `0x2C150000` | `12 x 18` | `0x00253F` | `285` | `0xCE41` | `0x94FA` | 0x2C150000 |
| `21` | `0x16` | `0x2C160000` | `12 x 18` | `0x00265C` | `222` | `0x7E96` | `0x2527` | 0x2C160000 |
| `22` | `0x17` | `0x2C170000` | `12 x 18` | `0x00273A` | `284` | `0x6A05` | `0x513F` | 0x2C170000 |
| `23` | `0x18` | `0x2C180000` | `12 x 18` | `0x002856` | `285` | `0xB824` | `0x7165` | 0x2C180000 |
| `24` | `0x19` | `0x2C190000` | `18 x 18` | `0x002973` | `376` | `0x1B5E` | `0x1D5C` | 0x2C190000 |
| `25` | `0x1A` | `0x2C1A0000` | `18 x 18` | `0x002AEB` | `284` | `0xAC25` | `0x8887` | 0x2C1A0000 |
| `26` | `0x1B` | `0x2C1B0000` | `18 x 18` | `0x002C07` | `280` | `0x6783` | `0x6F84` | 0x2C1B0000 |
| `27` | `0x1C` | `0x2C1C0000` | `18 x 18` | `0x002D1F` | `345` | `0x7810` | `0xDB0D` | 0x2C1C0000 |
| `28` | `0x1D` | `0x2C1D0000` | `28 x 18` | `0x002E78` | `302` | `0x27DE` | `0xBE2C` | 0x2C1D0000 |
| `29` | `0x1E` | `0x2C1E0000` | `28 x 18` | `0x002FA6` | `338` | `0x9742` | `0x72E1` | 0x2C1E0000 |
| `30` | `0x1F` | `0x2C1F0000` | `30 x 18` | `0x0030F8` | `276` | `0xDC81` | `0x2494` | 0x2C1F0000 |
| `31` | `0x20` | `0x2C200000` | `30 x 18` | `0x00320C` | `300` | `0xBF17` | `0xA90A` | 0x2C200000 |
| `32` | `0x21` | `0x2C210000` | `30 x 18` | `0x003338` | `324` | `0xC57E` | `0xB2FD` | 0x2C210000 |
| `33` | `0x22` | `0x2C220000` | `30 x 18` | `0x00347C` | `300` | `0x6A32` | `0x4E99` | 0x2C220000 |
| `34` | `0x23` | `0x2C230000` | `30 x 18` | `0x0035A8` | `324` | `0xA5B5` | `0xD8FB` | 0x2C230000 |
| `35` | `0x24` | `0x2C240000` | `30 x 18` | `0x0036EC` | `324` | `0x7986` | `0x71B3` | 0x2C240000 |
| `36` | `0x25` | `0x2C250000` | `30 x 18` | `0x003830` | `300` | `0xBB2A` | `0x17B4` | 0x2C250000 |
| `37` | `0x26` | `0x2C260000` | `30 x 18` | `0x00395C` | `324` | `0x2B9A` | `0x4A7D` | 0x2C260000 |
| `38` | `0x27` | `0x2C270000` | `30 x 18` | `0x003AA0` | `324` | `0x98AA` | `0x2A59` | 0x2C270000 |
| `39` | `0x28` | `0x2C280000` | `30 x 18` | `0x003BE4` | `300` | `0x68DC` | `0x2DBE` | 0x2C280000 |
| `40` | `0x29` | `0x2C290000` | `30 x 18` | `0x003D10` | `324` | `0x7E63` | `0xA27B` | 0x2C290000 |
| `41` | `0x2A` | `0x2C2A0000` | `30 x 18` | `0x003E54` | `308` | `0xA37D` | `0xE44D` | 0x2C2A0000 |
| `42` | `0x2B` | `0x2C2B0000` | `30 x 18` | `0x003F88` | `292` | `0x699F` | `0x84A5` | 0x2C2B0000 |
| `43` | `0x2C` | `0x2C2C0000` | `18 x 18` | `0x0040AC` | `292` | `0xEBD3` | `0xB7C2` | 0x2C2C0000 |
| `44` | `0x2D` | `0x2C2D0000` | `20 x 18` | `0x0041D0` | `332` | `0x3679` | `0x397C` | 0x2C2D0000 |
| `45` | `0x2E` | `0x2C2E0000` | `14 x 18` | `0x00431C` | `286` | `0x733D` | `0xDFDE` | 0x2C2E0000 |
| `46` | `0x2F` | `0x2C2F0000` | `30 x 18` | `0x00443A` | `475` | `0x5FAA` | `0xB0EB` | 0x2C2F0000 |
| `47` | `0x30` | `0x2C300000` | `30 x 18` | `0x004615` | `429` | `0x4F0C` | `0x7934` | 0x2C300000 |
| `48` | `0x31` | `0x2C310000` | `42 x 18` | `0x0047C2` | `633` | `0xD4FD` | `0x1476` | 0x2C310000 |
| `49` | `0x32` | `0x2C320000` | `42 x 18` | `0x004A3B` | `513` | `0x621C` | `0xD9F3` | 0x2C320000 |
| `50` | `0x33` | `0x2C330000` | `42 x 18` | `0x004C3C` | `684` | `0x60CE` | `0x7EDF` | 0x2C330000 |
| `51` | `0x34` | `0x2C340000` | `42 x 18` | `0x004EE8` | `536` | `0x5EEC` | `0x4D4D` | 0x2C340000 |
| `52` | `0x35` | `0x2C350000` | `42 x 18` | `0x005100` | `461` | `0xED8C` | `0x5C2D` | 0x2C350000 |
| `53` | `0x36` | `0x2C360000` | `42 x 18` | `0x0052CD` | `565` | `0xAB6F` | `0x1CDF` | 0x2C360000 |
| `54` | `0x37` | `0x2C370000` | `42 x 18` | `0x005502` | `584` | `0x3DBA` | `0x772A` | 0x2C370000 |
| `55` | `0x38` | `0x24380000` | `240 x 280` | `0x00574A` | `89,326` | `0x1CE7` | `0xFF63` | RGB565 (0x24) |

#### Sprite Resource Table: `watch012.res` (38 Images, 67,174 B)

| Idx | ID Hex | Format | Dim (`W x H`) | Offset | Length (B) | Header CRC | Data CRC | Classification |
| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |
| `0` | `0x01` | `0x24010000` | `240 x 284` | `0x000734` | `38,957` | `0x52AF` | `0x115D` | RGB565 (0x24) |
| `1` | `0x02` | `0x24020000` | `14 x 23` | `0x009F61` | `539` | `0x0A07` | `0xFFAB` | RGB565 (0x24) |
| `2` | `0x03` | `0x24030000` | `14 x 23` | `0x00A17C` | `429` | `0x8C85` | `0xA896` | RGB565 (0x24) |
| `3` | `0x04` | `0x24040000` | `14 x 23` | `0x00A329` | `409` | `0x9CC6` | `0x31A7` | RGB565 (0x24) |
| `4` | `0x05` | `0x24050000` | `14 x 23` | `0x00A4C2` | `411` | `0x541E` | `0xFBDC` | RGB565 (0x24) |
| `5` | `0x06` | `0x24060000` | `14 x 23` | `0x00A65D` | `487` | `0x367E` | `0xB0AA` | RGB565 (0x24) |
| `6` | `0x07` | `0x24070000` | `14 x 23` | `0x00A844` | `396` | `0x567D` | `0xE285` | RGB565 (0x24) |
| `7` | `0x08` | `0x24080000` | `14 x 23` | `0x00A9D0` | `467` | `0x2850` | `0x94AF` | RGB565 (0x24) |
| `8` | `0x09` | `0x24090000` | `14 x 23` | `0x00ABA3` | `445` | `0x0A76` | `0x1A45` | RGB565 (0x24) |
| `9` | `0x0A` | `0x240A0000` | `14 x 23` | `0x00AD60` | `527` | `0x10E8` | `0xDC07` | RGB565 (0x24) |
| `10` | `0x0B` | `0x240B0000` | `14 x 23` | `0x00AF6F` | `466` | `0x3E9F` | `0x90F3` | RGB565 (0x24) |
| `11` | `0x0C` | `0x240C0000` | `2 x 17` | `0x00B141` | `153` | `0xA8E8` | `0x2FFB` | RGB565 (0x24) |
| `12` | `0x0D` | `0x240D0000` | `10 x 17` | `0x00B1DA` | `341` | `0xDF19` | `0xB7D6` | RGB565 (0x24) |
| `13` | `0x0E` | `0x240E0000` | `10 x 17` | `0x00B32F` | `314` | `0x9760` | `0x502A` | RGB565 (0x24) |
| `14` | `0x0F` | `0x240F0000` | `10 x 17` | `0x00B469` | `261` | `0x3BC0` | `0x47C5` | RGB565 (0x24) |
| `15` | `0x10` | `0x24100000` | `10 x 17` | `0x00B56E` | `255` | `0x7119` | `0x58A4` | RGB565 (0x24) |
| `16` | `0x11` | `0x24110000` | `10 x 17` | `0x00B66D` | `314` | `0xCB51` | `0x8ED3` | RGB565 (0x24) |
| `17` | `0x12` | `0x24120000` | `10 x 17` | `0x00B7A7` | `261` | `0xCDE4` | `0xEABE` | RGB565 (0x24) |
| `18` | `0x13` | `0x24130000` | `10 x 17` | `0x00B8AC` | `304` | `0x6E6A` | `0x3DBE` | RGB565 (0x24) |
| `19` | `0x14` | `0x24140000` | `10 x 17` | `0x00B9DC` | `245` | `0x2350` | `0xCD5A` | RGB565 (0x24) |
| `20` | `0x15` | `0x24150000` | `10 x 17` | `0x00BAD1` | `337` | `0x09FB` | `0x9B72` | RGB565 (0x24) |
| `21` | `0x16` | `0x24160000` | `10 x 17` | `0x00BC22` | `306` | `0x7DB8` | `0x9A8B` | RGB565 (0x24) |
| `22` | `0x17` | `0x24170000` | `8 x 13` | `0x00BD54` | `103` | `0xC6DB` | `0xFD73` | RGB565 (0x24) |
| `23` | `0x18` | `0x24180000` | `8 x 13` | `0x00BDBB` | `239` | `0x27D6` | `0x85EF` | RGB565 (0x24) |
| `24` | `0x19` | `0x24190000` | `8 x 13` | `0x00BEAA` | `212` | `0x3B12` | `0xBA73` | RGB565 (0x24) |
| `25` | `0x1A` | `0x241A0000` | `8 x 13` | `0x00BF7E` | `180` | `0x63A1` | `0x6D96` | RGB565 (0x24) |
| `26` | `0x1B` | `0x241B0000` | `8 x 13` | `0x00C032` | `182` | `0xD2C0` | `0xD82E` | RGB565 (0x24) |
| `27` | `0x1C` | `0x241C0000` | `8 x 13` | `0x00C0E8` | `223` | `0x6DB1` | `0x1C99` | RGB565 (0x24) |
| `28` | `0x1D` | `0x241D0000` | `8 x 13` | `0x00C1C7` | `183` | `0x6494` | `0x594D` | RGB565 (0x24) |
| `29` | `0x1E` | `0x241E0000` | `8 x 13` | `0x00C27E` | `211` | `0x9FAB` | `0x7EF7` | RGB565 (0x24) |
| `30` | `0x1F` | `0x241F0000` | `8 x 13` | `0x00C351` | `191` | `0xF07E` | `0x4831` | RGB565 (0x24) |
| `31` | `0x20` | `0x24200000` | `8 x 13` | `0x00C410` | `235` | `0x243F` | `0xD215` | RGB565 (0x24) |
| `32` | `0x21` | `0x24210000` | `8 x 13` | `0x00C4FB` | `215` | `0xCB7C` | `0xC91B` | RGB565 (0x24) |
| `33` | `0x22` | `0x24220000` | `24 x 12` | `0x00C5D2` | `536` | `0x971E` | `0xF6C3` | RGB565 (0x24) |
| `34` | `0x23` | `0x24230000` | `24 x 12` | `0x00C7EA` | `480` | `0xD89F` | `0x5343` | RGB565 (0x24) |
| `35` | `0x24` | `0x30240000` | `20 x 82` | `0x00C9CA` | `3,826` | `0x33A7` | `0x01E6` | ARGB8565 Alpha (0x30) |
| `36` | `0x25` | `0x30250000` | `20 x 112` | `0x00D8BC` | `5,688` | `0xC8B8` | `0x70F2` | ARGB8565 Alpha (0x30) |
| `37` | `0x26` | `0x30260000` | `24 x 146` | `0x00EEF4` | `6,002` | `0xDACC` | `0x9FBD` | ARGB8565 Alpha (0x30) |

#### Sprite Resource Table: `watch187.res` (78 Images, 120,244 B)

| Idx | ID Hex | Format | Dim (`W x H`) | Offset | Length (B) | Header CRC | Data CRC | Classification |
| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |
| `0` | `0x01` | `0x24010000` | `240 x 284` | `0x000A54` | `18,498` | `0xBBF0` | `0x5804` | RGB565 (0x24) |
| `1` | `0x02` | `0x30020000` | `6 x 15` | `0x005296` | `210` | `0x78CB` | `0x97C5` | ARGB8565 Alpha (0x30) |
| `2` | `0x03` | `0x30030000` | `6 x 15` | `0x005368` | `165` | `0xA6D1` | `0x1593` | ARGB8565 Alpha (0x30) |
| `3` | `0x04` | `0x30040000` | `12 x 15` | `0x00540D` | `148` | `0xA0D9` | `0x9B4B` | ARGB8565 Alpha (0x30) |
| `4` | `0x05` | `0x30050000` | `12 x 15` | `0x0054A1` | `482` | `0x5125` | `0x560E` | ARGB8565 Alpha (0x30) |
| `5` | `0x06` | `0x30060000` | `12 x 15` | `0x005683` | `314` | `0xA57F` | `0x3C3D` | ARGB8565 Alpha (0x30) |
| `6` | `0x07` | `0x30070000` | `12 x 15` | `0x0057BD` | `409` | `0xE8F4` | `0x6780` | ARGB8565 Alpha (0x30) |
| `7` | `0x08` | `0x30080000` | `12 x 15` | `0x005956` | `461` | `0xA52B` | `0x1BF8` | ARGB8565 Alpha (0x30) |
| `8` | `0x09` | `0x30090000` | `12 x 15` | `0x005B23` | `397` | `0x9BE5` | `0x2BF2` | ARGB8565 Alpha (0x30) |
| `9` | `0x0A` | `0x300A0000` | `12 x 15` | `0x005CB0` | `438` | `0xDE53` | `0x2CE4` | ARGB8565 Alpha (0x30) |
| `10` | `0x0B` | `0x300B0000` | `12 x 15` | `0x005E66` | `507` | `0x2277` | `0xDB33` | ARGB8565 Alpha (0x30) |
| `11` | `0x0C` | `0x300C0000` | `12 x 15` | `0x006061` | `331` | `0x2A4E` | `0x6260` | ARGB8565 Alpha (0x30) |
| `12` | `0x0D` | `0x300D0000` | `12 x 15` | `0x0061AC` | `524` | `0x4D50` | `0x8215` | ARGB8565 Alpha (0x30) |
| `13` | `0x0E` | `0x300E0000` | `12 x 15` | `0x0063B8` | `507` | `0xB0D1` | `0x6F69` | ARGB8565 Alpha (0x30) |
| `14` | `0x0F` | `0x300F0000` | `12 x 13` | `0x0065B3` | `409` | `0x3CBE` | `0x760C` | ARGB8565 Alpha (0x30) |
| `15` | `0x10` | `0x30100000` | `10 x 13` | `0x00674C` | `393` | `0xA257` | `0xC88F` | ARGB8565 Alpha (0x30) |
| `16` | `0x11` | `0x30110000` | `10 x 13` | `0x0068D5` | `308` | `0x5201` | `0x1749` | ARGB8565 Alpha (0x30) |
| `17` | `0x12` | `0x30120000` | `10 x 13` | `0x006A09` | `353` | `0x4D44` | `0x81D5` | ARGB8565 Alpha (0x30) |
| `18` | `0x13` | `0x30130000` | `10 x 13` | `0x006B6A` | `388` | `0x62B1` | `0x6D33` | ARGB8565 Alpha (0x30) |
| `19` | `0x14` | `0x30140000` | `10 x 13` | `0x006CEE` | `361` | `0x10B4` | `0xE785` | ARGB8565 Alpha (0x30) |
| `20` | `0x15` | `0x30150000` | `10 x 13` | `0x006E57` | `369` | `0x12FB` | `0x9F74` | ARGB8565 Alpha (0x30) |
| `21` | `0x16` | `0x30160000` | `10 x 13` | `0x006FC8` | `401` | `0x1B8A` | `0xAEDA` | ARGB8565 Alpha (0x30) |
| `22` | `0x17` | `0x30170000` | `10 x 13` | `0x007159` | `290` | `0xEAFA` | `0xE89E` | ARGB8565 Alpha (0x30) |
| `23` | `0x18` | `0x30180000` | `10 x 13` | `0x00727B` | `420` | `0xC5BF` | `0xCE01` | ARGB8565 Alpha (0x30) |
| `24` | `0x19` | `0x30190000` | `10 x 13` | `0x00741F` | `408` | `0xBB19` | `0x8166` | ARGB8565 Alpha (0x30) |
| `25` | `0x1A` | `0x301A0000` | `16 x 67` | `0x0075B7` | `2,680` | `0x5641` | `0x7386` | ARGB8565 Alpha (0x30) |
| `26` | `0x1B` | `0x241B0000` | `80 x 63` | `0x00802F` | `2,836` | `0xC4CB` | `0x1F84` | RGB565 (0x24) |
| `27` | `0x1C` | `0x241C0000` | `80 x 63` | `0x008B43` | `2,886` | `0xBCBB` | `0x1B67` | RGB565 (0x24) |
| `28` | `0x1D` | `0x241D0000` | `80 x 63` | `0x009689` | `2,890` | `0xC7D1` | `0xAB80` | RGB565 (0x24) |
| `29` | `0x1E` | `0x241E0000` | `80 x 63` | `0x00A1D3` | `2,885` | `0x062F` | `0x7069` | RGB565 (0x24) |
| `30` | `0x1F` | `0x241F0000` | `80 x 63` | `0x00AD18` | `2,890` | `0xCA4B` | `0x107F` | RGB565 (0x24) |
| `31` | `0x20` | `0x24200000` | `80 x 63` | `0x00B862` | `2,886` | `0xC4BB` | `0xA992` | RGB565 (0x24) |
| `32` | `0x21` | `0x24210000` | `80 x 63` | `0x00C3A8` | `2,892` | `0x75B2` | `0x3322` | RGB565 (0x24) |
| `33` | `0x22` | `0x24220000` | `80 x 63` | `0x00CEF4` | `2,914` | `0x3720` | `0xE004` | RGB565 (0x24) |
| `34` | `0x23` | `0x24230000` | `80 x 63` | `0x00DA56` | `2,928` | `0x54F9` | `0x3A15` | RGB565 (0x24) |
| `35` | `0x24` | `0x24240000` | `80 x 63` | `0x00E5C6` | `2,930` | `0xD4FA` | `0x79F2` | RGB565 (0x24) |
| `36` | `0x25` | `0x24250000` | `80 x 63` | `0x00F138` | `2,907` | `0xFE6D` | `0xD61E` | RGB565 (0x24) |
| `37` | `0x26` | `0x24260000` | `80 x 63` | `0x00FC93` | `2,427` | `0xAC33` | `0x41CB` | RGB565 (0x24) |
| `38` | `0x27` | `0x24270000` | `80 x 63` | `0x01060E` | `2,466` | `0x6E2A` | `0xDD52` | RGB565 (0x24) |
| `39` | `0x28` | `0x24280000` | `80 x 63` | `0x010FB0` | `2,472` | `0x3545` | `0xB026` | RGB565 (0x24) |
| `40` | `0x29` | `0x24290000` | `80 x 63` | `0x011958` | `2,486` | `0x1444` | `0xA0A7` | RGB565 (0x24) |
| `41` | `0x2A` | `0x242A0000` | `80 x 63` | `0x01230E` | `2,510` | `0x2216` | `0x3B6E` | RGB565 (0x24) |
| `42` | `0x2B` | `0x242B0000` | `80 x 63` | `0x012CDC` | `2,512` | `0x5C51` | `0x1AC3` | RGB565 (0x24) |
| `43` | `0x2C` | `0x242C0000` | `80 x 63` | `0x0136AC` | `2,518` | `0x43EC` | `0xE35C` | RGB565 (0x24) |
| `44` | `0x2D` | `0x242D0000` | `80 x 63` | `0x014082` | `2,524` | `0x5F01` | `0x3494` | RGB565 (0x24) |
| `45` | `0x2E` | `0x242E0000` | `80 x 63` | `0x014A5E` | `2,528` | `0x4C0F` | `0x3AE3` | RGB565 (0x24) |
| `46` | `0x2F` | `0x242F0000` | `80 x 63` | `0x01543E` | `2,536` | `0x3359` | `0xFCE8` | RGB565 (0x24) |
| `47` | `0x30` | `0x24300000` | `80 x 63` | `0x015E26` | `2,503` | `0xF83B` | `0xB35B` | RGB565 (0x24) |
| `48` | `0x31` | `0x24310000` | `38 x 31` | `0x0167ED` | `806` | `0x6FA4` | `0xEC18` | RGB565 (0x24) |
| `49` | `0x32` | `0x24320000` | `38 x 31` | `0x016B13` | `699` | `0xC187` | `0x8DA3` | RGB565 (0x24) |
| `50` | `0x33` | `0x24330000` | `38 x 31` | `0x016DCE` | `696` | `0x7FA0` | `0xC887` | RGB565 (0x24) |
| `51` | `0x34` | `0x24340000` | `38 x 31` | `0x017086` | `559` | `0x601E` | `0x981C` | RGB565 (0x24) |
| `52` | `0x35` | `0x24350000` | `38 x 31` | `0x0172B5` | `667` | `0x4598` | `0xB9C7` | RGB565 (0x24) |
| `53` | `0x36` | `0x24360000` | `38 x 31` | `0x017550` | `623` | `0x33FB` | `0x39EB` | RGB565 (0x24) |
| `54` | `0x37` | `0x24370000` | `38 x 31` | `0x0177BF` | `542` | `0xF0AD` | `0xE8D9` | RGB565 (0x24) |
| `55` | `0x38` | `0x24380000` | `38 x 31` | `0x0179DD` | `785` | `0x5F2F` | `0xD5A8` | RGB565 (0x24) |
| `56` | `0x39` | `0x24390000` | `38 x 31` | `0x017CEE` | `867` | `0x2849` | `0xF0A8` | RGB565 (0x24) |
| `57` | `0x3A` | `0x243A0000` | `38 x 31` | `0x018051` | `747` | `0x9720` | `0x735B` | RGB565 (0x24) |
| `58` | `0x3B` | `0x243B0000` | `38 x 31` | `0x01833C` | `571` | `0x49CA` | `0x1CA8` | RGB565 (0x24) |
| `59` | `0x3C` | `0x243C0000` | `38 x 31` | `0x018577` | `805` | `0xA3A5` | `0x4012` | RGB565 (0x24) |
| `60` | `0x3D` | `0x243D0000` | `38 x 31` | `0x01889C` | `708` | `0xB6C9` | `0xEF17` | RGB565 (0x24) |
| `61` | `0x3E` | `0x243E0000` | `38 x 31` | `0x018B60` | `679` | `0xBD9B` | `0x7506` | RGB565 (0x24) |
| `62` | `0x3F` | `0x303F0000` | `16 x 107` | `0x018E07` | `4,040` | `0xA906` | `0x3241` | ARGB8565 Alpha (0x30) |
| `63` | `0x40` | `0x30400000` | `12 x 138` | `0x019DCF` | `5,628` | `0xF694` | `0xF521` | ARGB8565 Alpha (0x30) |
| `64` | `0x41` | `0x24410000` | `38 x 14` | `0x01B3CB` | `429` | `0x84FA` | `0x33A4` | RGB565 (0x24) |
| `65` | `0x42` | `0x24420000` | `38 x 14` | `0x01B578` | `447` | `0xBD3F` | `0x9C27` | RGB565 (0x24) |
| `66` | `0x43` | `0x24430000` | `38 x 14` | `0x01B737` | `465` | `0x4B6A` | `0xCFED` | RGB565 (0x24) |
| `67` | `0x44` | `0x24440000` | `38 x 14` | `0x01B908` | `729` | `0xE92A` | `0x2A5F` | RGB565 (0x24) |
| `68` | `0x45` | `0x24450000` | `38 x 14` | `0x01BBE1` | `601` | `0xA655` | `0x1BFD` | RGB565 (0x24) |
| `69` | `0x46` | `0x24460000` | `38 x 14` | `0x01BE3A` | `624` | `0x09B9` | `0x8FFF` | RGB565 (0x24) |
| `70` | `0x47` | `0x24470000` | `38 x 14` | `0x01C0AA` | `651` | `0x83DD` | `0xBA2B` | RGB565 (0x24) |
| `71` | `0x48` | `0x24480000` | `38 x 14` | `0x01C335` | `860` | `0x4BF7` | `0x68A1` | RGB565 (0x24) |
| `72` | `0x49` | `0x24490000` | `38 x 14` | `0x01C691` | `560` | `0xE885` | `0x2D67` | RGB565 (0x24) |
| `73` | `0x4A` | `0x244A0000` | `38 x 14` | `0x01C8C1` | `754` | `0xD111` | `0x85F7` | RGB565 (0x24) |
| `74` | `0x4B` | `0x244B0000` | `38 x 14` | `0x01CBB3` | `626` | `0x9CE5` | `0xD119` | RGB565 (0x24) |
| `75` | `0x4C` | `0x244C0000` | `38 x 14` | `0x01CE25` | `558` | `0x7F9A` | `0xB09D` | RGB565 (0x24) |
| `76` | `0x4D` | `0x244D0000` | `38 x 14` | `0x01D053` | `632` | `0x5D1F` | `0xFB21` | RGB565 (0x24) |
| `77` | `0x4E` | `0x244E0000` | `38 x 14` | `0x01D2CB` | `745` | `0xD493` | `0x6F3F` | RGB565 (0x24) |

#### Sprite Resource Table: `watch189.res` (53 Images, 114,738 B)

| Idx | ID Hex | Format | Dim (`W x H`) | Offset | Length (B) | Header CRC | Data CRC | Classification |
| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |
| `0` | `0x01` | `0x24010000` | `240 x 284` | `0x000860` | `20,688` | `0x2659` | `0xBC57` | RGB565 (0x24) |
| `1` | `0x02` | `0x30020000` | `70 x 97` | `0x005930` | `4,158` | `0xA863` | `0x40C7` | ARGB8565 Alpha (0x30) |
| `2` | `0x03` | `0x30030000` | `70 x 97` | `0x00696E` | `2,718` | `0xD573` | `0xA063` | ARGB8565 Alpha (0x30) |
| `3` | `0x04` | `0x30040000` | `70 x 97` | `0x00740C` | `3,478` | `0xA28E` | `0x2B79` | ARGB8565 Alpha (0x30) |
| `4` | `0x05` | `0x30050000` | `70 x 97` | `0x0081A2` | `3,754` | `0xEEEA` | `0xB565` | ARGB8565 Alpha (0x30) |
| `5` | `0x06` | `0x30060000` | `70 x 97` | `0x00904C` | `3,486` | `0x73A1` | `0x9B28` | ARGB8565 Alpha (0x30) |
| `6` | `0x07` | `0x30070000` | `70 x 97` | `0x009DEA` | `3,758` | `0x3AAD` | `0x5E76` | ARGB8565 Alpha (0x30) |
| `7` | `0x08` | `0x30080000` | `70 x 97` | `0x00AC98` | `4,149` | `0x57E9` | `0x1258` | ARGB8565 Alpha (0x30) |
| `8` | `0x09` | `0x30090000` | `70 x 97` | `0x00BCCD` | `2,841` | `0xFB59` | `0x419E` | ARGB8565 Alpha (0x30) |
| `9` | `0x0A` | `0x300A0000` | `70 x 97` | `0x00C7E6` | `4,272` | `0xC3D2` | `0xABBF` | ARGB8565 Alpha (0x30) |
| `10` | `0x0B` | `0x300B0000` | `70 x 97` | `0x00D896` | `4,193` | `0xD92C` | `0xB688` | ARGB8565 Alpha (0x30) |
| `11` | `0x0C` | `0x300C0000` | `70 x 97` | `0x00E8F7` | `4,158` | `0x087F` | `0x4723` | ARGB8565 Alpha (0x30) |
| `12` | `0x0D` | `0x300D0000` | `70 x 97` | `0x00F935` | `2,718` | `0xF9DD` | `0x6BDC` | ARGB8565 Alpha (0x30) |
| `13` | `0x0E` | `0x300E0000` | `70 x 97` | `0x0103D3` | `3,478` | `0xA9A5` | `0xBB81` | ARGB8565 Alpha (0x30) |
| `14` | `0x0F` | `0x300F0000` | `70 x 97` | `0x011169` | `3,754` | `0x45F3` | `0xE655` | ARGB8565 Alpha (0x30) |
| `15` | `0x10` | `0x30100000` | `70 x 97` | `0x012013` | `3,486` | `0xC4EB` | `0x61D7` | ARGB8565 Alpha (0x30) |
| `16` | `0x11` | `0x30110000` | `70 x 97` | `0x012DB1` | `3,758` | `0x9AD5` | `0xB90D` | ARGB8565 Alpha (0x30) |
| `17` | `0x12` | `0x30120000` | `70 x 97` | `0x013C5F` | `4,149` | `0x08B7` | `0xEBEA` | ARGB8565 Alpha (0x30) |
| `18` | `0x13` | `0x30130000` | `70 x 97` | `0x014C94` | `2,841` | `0x4B20` | `0x7FD2` | ARGB8565 Alpha (0x30) |
| `19` | `0x14` | `0x30140000` | `70 x 97` | `0x0157AD` | `4,272` | `0x8B2F` | `0x13BA` | ARGB8565 Alpha (0x30) |
| `20` | `0x15` | `0x30150000` | `70 x 97` | `0x01685D` | `4,193` | `0x7B69` | `0x8B2B` | ARGB8565 Alpha (0x30) |
| `21` | `0x16` | `0x30160000` | `6 x 14` | `0x0178BE` | `128` | `0x1907` | `0x1265` | ARGB8565 Alpha (0x30) |
| `22` | `0x17` | `0x30170000` | `12 x 14` | `0x01793E` | `428` | `0xA1D1` | `0xDA85` | ARGB8565 Alpha (0x30) |
| `23` | `0x18` | `0x30180000` | `12 x 14` | `0x017AEA` | `295` | `0x0E10` | `0x117A` | ARGB8565 Alpha (0x30) |
| `24` | `0x19` | `0x30190000` | `12 x 14` | `0x017C11` | `344` | `0xAA27` | `0x97FB` | ARGB8565 Alpha (0x30) |
| `25` | `0x1A` | `0x301A0000` | `12 x 14` | `0x017D69` | `402` | `0x4C16` | `0xC068` | ARGB8565 Alpha (0x30) |
| `26` | `0x1B` | `0x301B0000` | `12 x 14` | `0x017EFB` | `345` | `0x6136` | `0x8852` | ARGB8565 Alpha (0x30) |
| `27` | `0x1C` | `0x301C0000` | `12 x 14` | `0x018054` | `403` | `0x3ACB` | `0x74B5` | ARGB8565 Alpha (0x30) |
| `28` | `0x1D` | `0x301D0000` | `12 x 14` | `0x0181E7` | `448` | `0x18C3` | `0xEB76` | ARGB8565 Alpha (0x30) |
| `29` | `0x1E` | `0x301E0000` | `12 x 14` | `0x0183A7` | `275` | `0x779A` | `0x9072` | ARGB8565 Alpha (0x30) |
| `30` | `0x1F` | `0x301F0000` | `12 x 14` | `0x0184BA` | `458` | `0xA5E6` | `0x5FB1` | ARGB8565 Alpha (0x30) |
| `31` | `0x20` | `0x30200000` | `12 x 14` | `0x018684` | `446` | `0xB9B5` | `0xE434` | ARGB8565 Alpha (0x30) |
| `32` | `0x21` | `0x30210000` | `20 x 11` | `0x018842` | `236` | `0x30AF` | `0x51E7` | ARGB8565 Alpha (0x30) |
| `33` | `0x22` | `0x30220000` | `20 x 11` | `0x01892E` | `285` | `0x5BCA` | `0xD764` | ARGB8565 Alpha (0x30) |
| `34` | `0x23` | `0x30230000` | `20 x 11` | `0x018A4B` | `341` | `0xE1A1` | `0x4034` | ARGB8565 Alpha (0x30) |
| `35` | `0x24` | `0x30240000` | `20 x 11` | `0x018BA0` | `397` | `0xF6D6` | `0x4121` | ARGB8565 Alpha (0x30) |
| `36` | `0x25` | `0x30250000` | `20 x 11` | `0x018D2D` | `425` | `0xA7DB` | `0x0913` | ARGB8565 Alpha (0x30) |
| `37` | `0x26` | `0x30260000` | `22 x 11` | `0x018ED6` | `486` | `0x4B27` | `0x74C7` | ARGB8565 Alpha (0x30) |
| `38` | `0x27` | `0x30270000` | `22 x 11` | `0x0190BC` | `534` | `0x1EB2` | `0x79F8` | ARGB8565 Alpha (0x30) |
| `39` | `0x28` | `0x30280000` | `40 x 16` | `0x0192D2` | `596` | `0x5158` | `0x1388` | ARGB8565 Alpha (0x30) |
| `40` | `0x29` | `0x30290000` | `40 x 16` | `0x019526` | `603` | `0xFA5A` | `0xE482` | ARGB8565 Alpha (0x30) |
| `41` | `0x2A` | `0x302A0000` | `40 x 16` | `0x019781` | `628` | `0x19F8` | `0x0EC5` | ARGB8565 Alpha (0x30) |
| `42` | `0x2B` | `0x302B0000` | `40 x 16` | `0x0199F5` | `1,084` | `0x6E05` | `0xB07C` | ARGB8565 Alpha (0x30) |
| `43` | `0x2C` | `0x302C0000` | `40 x 16` | `0x019E31` | `834` | `0xD4DD` | `0x026F` | ARGB8565 Alpha (0x30) |
| `44` | `0x2D` | `0x302D0000` | `40 x 16` | `0x01A173` | `845` | `0x73BC` | `0x3898` | ARGB8565 Alpha (0x30) |
| `45` | `0x2E` | `0x302E0000` | `40 x 16` | `0x01A4C0` | `873` | `0x0667` | `0xB676` | ARGB8565 Alpha (0x30) |
| `46` | `0x2F` | `0x302F0000` | `40 x 16` | `0x01A829` | `1,121` | `0x046E` | `0xB110` | ARGB8565 Alpha (0x30) |
| `47` | `0x30` | `0x30300000` | `40 x 16` | `0x01AC8A` | `765` | `0xF33B` | `0xD3B0` | ARGB8565 Alpha (0x30) |
| `48` | `0x31` | `0x30310000` | `40 x 16` | `0x01AF87` | `1,118` | `0x6E45` | `0x4527` | ARGB8565 Alpha (0x30) |
| `49` | `0x32` | `0x30320000` | `40 x 16` | `0x01B3E5` | `796` | `0x3C1E` | `0x7ADF` | ARGB8565 Alpha (0x30) |
| `50` | `0x33` | `0x30330000` | `40 x 16` | `0x01B701` | `562` | `0x7111` | `0x5841` | ARGB8565 Alpha (0x30) |
| `51` | `0x34` | `0x30340000` | `40 x 16` | `0x01B933` | `860` | `0x4100` | `0x76A8` | ARGB8565 Alpha (0x30) |
| `52` | `0x35` | `0x30350000` | `40 x 16` | `0x01BC8F` | `931` | `0x57BD` | `0xD10E` | ARGB8565 Alpha (0x30) |

#### Sprite Resource Table: `watch308.res` (54 Images, 152,211 B)

| Idx | ID Hex | Format | Dim (`W x H`) | Offset | Length (B) | Header CRC | Data CRC | Classification |
| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |
| `0` | `0x01` | `0x30010000` | `240 x 284` | `0x000874` | `131,286` | `0xBFF1` | `0x3693` | ARGB8565 Alpha (0x30) |
| `1` | `0x02` | `0x30020000` | `12 x 11` | `0x02094A` | `139` | `0x7B08` | `0x50E9` | ARGB8565 Alpha (0x30) |
| `2` | `0x03` | `0x30030000` | `12 x 11` | `0x0209D5` | `304` | `0x47FE` | `0x81D6` | ARGB8565 Alpha (0x30) |
| `3` | `0x04` | `0x30040000` | `12 x 11` | `0x020B05` | `193` | `0x13C2` | `0x4D15` | ARGB8565 Alpha (0x30) |
| `4` | `0x05` | `0x30050000` | `12 x 11` | `0x020BC6` | `242` | `0xC944` | `0x36E1` | ARGB8565 Alpha (0x30) |
| `5` | `0x06` | `0x30060000` | `12 x 11` | `0x020CB8` | `251` | `0xED8B` | `0xF79F` | ARGB8565 Alpha (0x30) |
| `6` | `0x07` | `0x30070000` | `12 x 11` | `0x020DB3` | `279` | `0xCD1B` | `0xEC82` | ARGB8565 Alpha (0x30) |
| `7` | `0x08` | `0x30080000` | `12 x 11` | `0x020ECA` | `242` | `0x1ACF` | `0x14D1` | ARGB8565 Alpha (0x30) |
| `8` | `0x09` | `0x30090000` | `12 x 11` | `0x020FBC` | `282` | `0x5217` | `0xD920` | ARGB8565 Alpha (0x30) |
| `9` | `0x0A` | `0x300A0000` | `12 x 11` | `0x0210D6` | `235` | `0xFB55` | `0x69D9` | ARGB8565 Alpha (0x30) |
| `10` | `0x0B` | `0x300B0000` | `12 x 11` | `0x0211C1` | `298` | `0x855B` | `0x1BEE` | ARGB8565 Alpha (0x30) |
| `11` | `0x0C` | `0x300C0000` | `12 x 11` | `0x0212EB` | `282` | `0x3F4A` | `0x54D8` | ARGB8565 Alpha (0x30) |
| `12` | `0x0D` | `0x300D0000` | `13 x 12` | `0x021405` | `338` | `0xD2FB` | `0xC599` | ARGB8565 Alpha (0x30) |
| `13` | `0x0E` | `0x300E0000` | `6 x 12` | `0x021557` | `120` | `0xC408` | `0x3914` | ARGB8565 Alpha (0x30) |
| `14` | `0x0F` | `0x300F0000` | `13 x 12` | `0x0215CF` | `242` | `0x7ADF` | `0xE034` | ARGB8565 Alpha (0x30) |
| `15` | `0x10` | `0x30100000` | `13 x 12` | `0x0216C1` | `253` | `0x2865` | `0x1711` | ARGB8565 Alpha (0x30) |
| `16` | `0x11` | `0x30110000` | `13 x 12` | `0x0217BE` | `271` | `0x0B43` | `0x4783` | ARGB8565 Alpha (0x30) |
| `17` | `0x12` | `0x30120000` | `13 x 12` | `0x0218CD` | `335` | `0x7FBC` | `0xC67A` | ARGB8565 Alpha (0x30) |
| `18` | `0x13` | `0x30130000` | `13 x 12` | `0x021A1C` | `253` | `0xE2B4` | `0xB169` | ARGB8565 Alpha (0x30) |
| `19` | `0x14` | `0x30140000` | `13 x 12` | `0x021B19` | `294` | `0x67CC` | `0xF5A3` | ARGB8565 Alpha (0x30) |
| `20` | `0x15` | `0x30150000` | `13 x 12` | `0x021C3F` | `277` | `0x5ADE` | `0x520E` | ARGB8565 Alpha (0x30) |
| `21` | `0x16` | `0x30160000` | `13 x 12` | `0x021D54` | `317` | `0x62A0` | `0x3C02` | ARGB8565 Alpha (0x30) |
| `22` | `0x17` | `0x30170000` | `13 x 12` | `0x021E91` | `315` | `0xC0AA` | `0x8152` | ARGB8565 Alpha (0x30) |
| `23` | `0x18` | `0x30180000` | `11 x 11` | `0x021FCC` | `278` | `0xC20B` | `0x3119` | ARGB8565 Alpha (0x30) |
| `24` | `0x19` | `0x30190000` | `11 x 11` | `0x0220E2` | `234` | `0x087C` | `0xEA4C` | ARGB8565 Alpha (0x30) |
| `25` | `0x1A` | `0x301A0000` | `11 x 11` | `0x0221CC` | `235` | `0x0B80` | `0x070E` | ARGB8565 Alpha (0x30) |
| `26` | `0x1B` | `0x301B0000` | `11 x 11` | `0x0222B7` | `214` | `0x88DE` | `0x4139` | ARGB8565 Alpha (0x30) |
| `27` | `0x1C` | `0x301C0000` | `11 x 11` | `0x02238D` | `285` | `0x4291` | `0x30B0` | ARGB8565 Alpha (0x30) |
| `28` | `0x1D` | `0x301D0000` | `11 x 11` | `0x0224AA` | `232` | `0x46A7` | `0x9F5B` | ARGB8565 Alpha (0x30) |
| `29` | `0x1E` | `0x301E0000` | `11 x 11` | `0x022592` | `263` | `0x141A` | `0xE184` | ARGB8565 Alpha (0x30) |
| `30` | `0x1F` | `0x301F0000` | `11 x 11` | `0x022699` | `244` | `0x9A0B` | `0x93AB` | ARGB8565 Alpha (0x30) |
| `31` | `0x20` | `0x30200000` | `11 x 11` | `0x02278D` | `276` | `0xFEA2` | `0x53BA` | ARGB8565 Alpha (0x30) |
| `32` | `0x21` | `0x30210000` | `11 x 11` | `0x0228A1` | `256` | `0xB100` | `0x91FA` | ARGB8565 Alpha (0x30) |
| `33` | `0x22` | `0x30220000` | `11 x 11` | `0x0229A1` | `269` | `0xEDF4` | `0x1AC1` | ARGB8565 Alpha (0x30) |
| `34` | `0x23` | `0x30230000` | `11 x 11` | `0x022AAE` | `193` | `0xFF91` | `0xBD9C` | ARGB8565 Alpha (0x30) |
| `35` | `0x24` | `0x30240000` | `11 x 11` | `0x022B6F` | `211` | `0x62BE` | `0xB8FD` | ARGB8565 Alpha (0x30) |
| `36` | `0x25` | `0x30250000` | `11 x 11` | `0x022C42` | `223` | `0x1FD5` | `0x4A7C` | ARGB8565 Alpha (0x30) |
| `37` | `0x26` | `0x30260000` | `11 x 11` | `0x022D21` | `281` | `0x3626` | `0x5CA8` | ARGB8565 Alpha (0x30) |
| `38` | `0x27` | `0x30270000` | `11 x 11` | `0x022E3A` | `211` | `0x0767` | `0x6305` | ARGB8565 Alpha (0x30) |
| `39` | `0x28` | `0x30280000` | `11 x 11` | `0x022F0D` | `255` | `0x9907` | `0x27D2` | ARGB8565 Alpha (0x30) |
| `40` | `0x29` | `0x30290000` | `11 x 11` | `0x02300C` | `228` | `0x3149` | `0x5E16` | ARGB8565 Alpha (0x30) |
| `41` | `0x2A` | `0x302A0000` | `11 x 11` | `0x0230F0` | `253` | `0xBB94` | `0x2EF0` | ARGB8565 Alpha (0x30) |
| `42` | `0x2B` | `0x302B0000` | `11 x 11` | `0x0231ED` | `246` | `0x8285` | `0x1BF4` | ARGB8565 Alpha (0x30) |
| `43` | `0x2C` | `0x302C0000` | `11 x 30` | `0x0232E3` | `450` | `0x78CF` | `0x501F` | ARGB8565 Alpha (0x30) |
| `44` | `0x2D` | `0x302D0000` | `32 x 30` | `0x0234A5` | `970` | `0x16C8` | `0x1650` | ARGB8565 Alpha (0x30) |
| `45` | `0x2E` | `0x302E0000` | `32 x 30` | `0x02386F` | `571` | `0x7229` | `0x513D` | ARGB8565 Alpha (0x30) |
| `46` | `0x2F` | `0x302F0000` | `32 x 30` | `0x023AAA` | `690` | `0xEC58` | `0x04A8` | ARGB8565 Alpha (0x30) |
| `47` | `0x30` | `0x30300000` | `32 x 30` | `0x023D5C` | `677` | `0x2979` | `0xA314` | ARGB8565 Alpha (0x30) |
| `48` | `0x31` | `0x30310000` | `32 x 30` | `0x024001` | `884` | `0x88F0` | `0x82F2` | ARGB8565 Alpha (0x30) |
| `49` | `0x32` | `0x30320000` | `32 x 30` | `0x024375` | `671` | `0xED4E` | `0x6BD9` | ARGB8565 Alpha (0x30) |
| `50` | `0x33` | `0x30330000` | `32 x 30` | `0x024614` | `772` | `0x98D1` | `0xB4E9` | ARGB8565 Alpha (0x30) |
| `51` | `0x34` | `0x30340000` | `32 x 30` | `0x024918` | `697` | `0x49D7` | `0x6557` | ARGB8565 Alpha (0x30) |
| `52` | `0x35` | `0x30350000` | `32 x 30` | `0x024BD1` | `924` | `0x728B` | `0xF4A4` | ARGB8565 Alpha (0x30) |
| `53` | `0x36` | `0x30360000` | `32 x 30` | `0x024F6D` | `806` | `0xCF25` | `0x994E` | ARGB8565 Alpha (0x30) |

#### Sprite Resource Table: `watch337.res` (85 Images, 206,077 B)

| Idx | ID Hex | Format | Dim (`W x H`) | Offset | Length (B) | Header CRC | Data CRC | Classification |
| :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :--- |
| `0` | `0x01` | `0x24010000` | `240 x 284` | `0x000AE0` | `62,823` | `0xE59A` | `0x8BE1` | RGB565 (0x24) |
| `1` | `0x02` | `0x30020000` | `19 x 37` | `0x010047` | `464` | `0x56B6` | `0x68AC` | ARGB8565 Alpha (0x30) |
| `2` | `0x03` | `0x30030000` | `28 x 37` | `0x010217` | `1,310` | `0xA1A1` | `0xD62C` | ARGB8565 Alpha (0x30) |
| `3` | `0x04` | `0x30040000` | `28 x 37` | `0x010735` | `845` | `0xEE40` | `0x7EAC` | ARGB8565 Alpha (0x30) |
| `4` | `0x05` | `0x30050000` | `28 x 37` | `0x010A82` | `1,049` | `0x1C14` | `0xC924` | ARGB8565 Alpha (0x30) |
| `5` | `0x06` | `0x30060000` | `28 x 37` | `0x010E9B` | `1,173` | `0xDAD9` | `0x09D2` | ARGB8565 Alpha (0x30) |
| `6` | `0x07` | `0x30070000` | `28 x 37` | `0x011330` | `1,036` | `0x0BDD` | `0x1B86` | ARGB8565 Alpha (0x30) |
| `7` | `0x08` | `0x30080000` | `28 x 37` | `0x01173C` | `1,092` | `0x3341` | `0xD00C` | ARGB8565 Alpha (0x30) |
| `8` | `0x09` | `0x30090000` | `28 x 37` | `0x011B80` | `1,129` | `0x3520` | `0xA2BF` | ARGB8565 Alpha (0x30) |
| `9` | `0x0A` | `0x300A0000` | `28 x 37` | `0x011FE9` | `982` | `0x8946` | `0xAF56` | ARGB8565 Alpha (0x30) |
| `10` | `0x0B` | `0x300B0000` | `28 x 37` | `0x0123BF` | `1,352` | `0xC5E2` | `0x7A89` | ARGB8565 Alpha (0x30) |
| `11` | `0x0C` | `0x300C0000` | `28 x 37` | `0x012907` | `1,147` | `0x6A96` | `0xB890` | ARGB8565 Alpha (0x30) |
| `12` | `0x0D` | `0x300D0000` | `12 x 18` | `0x012D82` | `204` | `0x62E5` | `0xA6F0` | ARGB8565 Alpha (0x30) |
| `13` | `0x0E` | `0x300E0000` | `12 x 18` | `0x012E4E` | `581` | `0xB1C0` | `0x7D28` | ARGB8565 Alpha (0x30) |
| `14` | `0x0F` | `0x300F0000` | `12 x 18` | `0x013093` | `422` | `0x723B` | `0xC118` | ARGB8565 Alpha (0x30) |
| `15` | `0x10` | `0x30100000` | `12 x 18` | `0x013239` | `486` | `0xBE36` | `0xB2AE` | ARGB8565 Alpha (0x30) |
| `16` | `0x11` | `0x30110000` | `12 x 18` | `0x01341F` | `535` | `0xA439` | `0x9E4E` | ARGB8565 Alpha (0x30) |
| `17` | `0x12` | `0x30120000` | `12 x 18` | `0x013636` | `498` | `0xE4EB` | `0x869C` | ARGB8565 Alpha (0x30) |
| `18` | `0x13` | `0x30130000` | `12 x 18` | `0x013828` | `489` | `0x56B7` | `0xD7A7` | ARGB8565 Alpha (0x30) |
| `19` | `0x14` | `0x30140000` | `12 x 18` | `0x013A11` | `507` | `0xC78C` | `0x91FA` | ARGB8565 Alpha (0x30) |
| `20` | `0x15` | `0x30150000` | `12 x 18` | `0x013C0C` | `457` | `0x387E` | `0x9CA9` | ARGB8565 Alpha (0x30) |
| `21` | `0x16` | `0x30160000` | `12 x 18` | `0x013DD5` | `586` | `0x5703` | `0x7006` | ARGB8565 Alpha (0x30) |
| `22` | `0x17` | `0x30170000` | `12 x 18` | `0x01401F` | `531` | `0xEB68` | `0xB667` | ARGB8565 Alpha (0x30) |
| `23` | `0x18` | `0x30180000` | `11 x 17` | `0x014232` | `539` | `0xE80A` | `0xE538` | ARGB8565 Alpha (0x30) |
| `24` | `0x19` | `0x30190000` | `11 x 17` | `0x01444D` | `400` | `0x85E5` | `0xBF34` | ARGB8565 Alpha (0x30) |
| `25` | `0x1A` | `0x301A0000` | `11 x 17` | `0x0145DD` | `441` | `0x8616` | `0x34C4` | ARGB8565 Alpha (0x30) |
| `26` | `0x1B` | `0x301B0000` | `11 x 17` | `0x014796` | `480` | `0xD23E` | `0xF81E` | ARGB8565 Alpha (0x30) |
| `27` | `0x1C` | `0x301C0000` | `12 x 17` | `0x014976` | `473` | `0x89ED` | `0x635E` | ARGB8565 Alpha (0x30) |
| `28` | `0x1D` | `0x301D0000` | `11 x 17` | `0x014B4F` | `457` | `0xA383` | `0xE175` | ARGB8565 Alpha (0x30) |
| `29` | `0x1E` | `0x301E0000` | `11 x 17` | `0x014D18` | `502` | `0x4422` | `0xF888` | ARGB8565 Alpha (0x30) |
| `30` | `0x1F` | `0x301F0000` | `11 x 17` | `0x014F0E` | `407` | `0xF173` | `0x625C` | ARGB8565 Alpha (0x30) |
| `31` | `0x20` | `0x30200000` | `11 x 17` | `0x0150A5` | `541` | `0xCEFD` | `0x9505` | ARGB8565 Alpha (0x30) |
| `32` | `0x21` | `0x30210000` | `11 x 17` | `0x0152C2` | `479` | `0x8B53` | `0xB975` | ARGB8565 Alpha (0x30) |
| `33` | `0x22` | `0x30220000` | `7 x 10` | `0x0154A1` | `102` | `0x78D2` | `0x96EB` | ARGB8565 Alpha (0x30) |
| `34` | `0x23` | `0x30230000` | `7 x 10` | `0x015507` | `256` | `0xA0D2` | `0xC004` | ARGB8565 Alpha (0x30) |
| `35` | `0x24` | `0x30240000` | `7 x 10` | `0x015607` | `225` | `0x7332` | `0xF52A` | ARGB8565 Alpha (0x30) |
| `36` | `0x25` | `0x30250000` | `7 x 10` | `0x0156E8` | `227` | `0x2947` | `0x9FEC` | ARGB8565 Alpha (0x30) |
| `37` | `0x26` | `0x30260000` | `7 x 10` | `0x0157CB` | `241` | `0x9D23` | `0xB2B4` | ARGB8565 Alpha (0x30) |
| `38` | `0x27` | `0x30270000` | `7 x 10` | `0x0158BC` | `228` | `0xD6FC` | `0x6D55` | ARGB8565 Alpha (0x30) |
| `39` | `0x28` | `0x30280000` | `7 x 10` | `0x0159A0` | `226` | `0xF547` | `0x69BD` | ARGB8565 Alpha (0x30) |
| `40` | `0x29` | `0x30290000` | `7 x 10` | `0x015A82` | `245` | `0x1ECD` | `0xDB44` | ARGB8565 Alpha (0x30) |
| `41` | `0x2A` | `0x302A0000` | `7 x 10` | `0x015B77` | `220` | `0xCD27` | `0x7155` | ARGB8565 Alpha (0x30) |
| `42` | `0x2B` | `0x302B0000` | `7 x 10` | `0x015C53` | `256` | `0xFE53` | `0x1016` | ARGB8565 Alpha (0x30) |
| `43` | `0x2C` | `0x302C0000` | `7 x 10` | `0x015D53` | `246` | `0xF322` | `0x4BCC` | ARGB8565 Alpha (0x30) |
| `44` | `0x2D` | `0x302D0000` | `18 x 18` | `0x015E49` | `405` | `0x1ED7` | `0x8817` | ARGB8565 Alpha (0x30) |
| `45` | `0x2E` | `0x302E0000` | `18 x 18` | `0x015FDE` | `458` | `0xAA23` | `0x65E3` | ARGB8565 Alpha (0x30) |
| `46` | `0x2F` | `0x302F0000` | `18 x 18` | `0x0161A8` | `430` | `0x1A84` | `0xC81D` | ARGB8565 Alpha (0x30) |
| `47` | `0x30` | `0x30300000` | `18 x 18` | `0x016356` | `335` | `0xC756` | `0x8FCD` | ARGB8565 Alpha (0x30) |
| `48` | `0x31` | `0x30310000` | `18 x 18` | `0x0164A5` | `472` | `0xE852` | `0x5A4C` | ARGB8565 Alpha (0x30) |
| `49` | `0x32` | `0x30320000` | `18 x 18` | `0x01667D` | `421` | `0xA054` | `0x71B1` | ARGB8565 Alpha (0x30) |
| `50` | `0x33` | `0x30330000` | `18 x 18` | `0x016822` | `395` | `0x0F8D` | `0x2FEB` | ARGB8565 Alpha (0x30) |
| `51` | `0x34` | `0x30340000` | `18 x 18` | `0x0169AD` | `526` | `0x4AC0` | `0x2872` | ARGB8565 Alpha (0x30) |
| `52` | `0x35` | `0x30350000` | `18 x 18` | `0x016BBB` | `560` | `0x448C` | `0x9491` | ARGB8565 Alpha (0x30) |
| `53` | `0x36` | `0x30360000` | `18 x 18` | `0x016DEB` | `492` | `0xC85F` | `0xFD69` | ARGB8565 Alpha (0x30) |
| `54` | `0x37` | `0x30370000` | `18 x 18` | `0x016FD7` | `407` | `0xCFF8` | `0x4E43` | ARGB8565 Alpha (0x30) |
| `55` | `0x38` | `0x30380000` | `18 x 18` | `0x01716E` | `666` | `0xA395` | `0x0B19` | ARGB8565 Alpha (0x30) |
| `56` | `0x39` | `0x30390000` | `18 x 18` | `0x017408` | `485` | `0x2A48` | `0x089A` | ARGB8565 Alpha (0x30) |
| `57` | `0x3A` | `0x303A0000` | `18 x 18` | `0x0175ED` | `472` | `0xA65E` | `0x6C78` | ARGB8565 Alpha (0x30) |
| `58` | `0x3B` | `0x303B0000` | `53 x 12` | `0x0177C5` | `874` | `0xFD87` | `0xC79C` | ARGB8565 Alpha (0x30) |
| `59` | `0x3C` | `0x303C0000` | `53 x 12` | `0x017B2F` | `1,168` | `0xE2CC` | `0xA10F` | ARGB8565 Alpha (0x30) |
| `60` | `0x3D` | `0x303D0000` | `53 x 12` | `0x017FBF` | `874` | `0xDBFE` | `0x9BEE` | ARGB8565 Alpha (0x30) |
| `61` | `0x3E` | `0x303E0000` | `53 x 12` | `0x018329` | `1,168` | `0x712A` | `0x693C` | ARGB8565 Alpha (0x30) |
| `62` | `0x3F` | `0x303F0000` | `53 x 12` | `0x0187B9` | `874` | `0x22D5` | `0xF6FE` | ARGB8565 Alpha (0x30) |
| `63` | `0x40` | `0x30400000` | `53 x 12` | `0x018B23` | `1,168` | `0x46BC` | `0xD22B` | ARGB8565 Alpha (0x30) |
| `64` | `0x41` | `0x30410000` | `29 x 14` | `0x018FB3` | `663` | `0xFEC4` | `0xC3D4` | ARGB8565 Alpha (0x30) |
| `65` | `0x42` | `0x30420000` | `29 x 14` | `0x01924A` | `592` | `0xF7A8` | `0xBB89` | ARGB8565 Alpha (0x30) |
| `66` | `0x43` | `0x30430000` | `10 x 10` | `0x01949A` | `251` | `0xAB9E` | `0x80CE` | ARGB8565 Alpha (0x30) |
| `67` | `0x44` | `0x30440000` | `10 x 10` | `0x019595` | `230` | `0xDDD2` | `0x7DCF` | ARGB8565 Alpha (0x30) |
| `68` | `0x45` | `0x30450000` | `83 x 82` | `0x01967B` | `5,598` | `0x852C` | `0xBA1C` | ARGB8565 Alpha (0x30) |
| `69` | `0x46` | `0x30460000` | `83 x 82` | `0x01AC59` | `5,606` | `0x5EAD` | `0x8A33` | ARGB8565 Alpha (0x30) |
| `70` | `0x47` | `0x30470000` | `83 x 82` | `0x01C23F` | `5,583` | `0xD420` | `0x402D` | ARGB8565 Alpha (0x30) |
| `71` | `0x48` | `0x30480000` | `83 x 82` | `0x01D80E` | `5,575` | `0x0CDC` | `0xFBA8` | ARGB8565 Alpha (0x30) |
| `72` | `0x49` | `0x30490000` | `83 x 82` | `0x01EDD5` | `5,606` | `0x8E86` | `0x4240` | ARGB8565 Alpha (0x30) |
| `73` | `0x4A` | `0x304A0000` | `83 x 82` | `0x0203BB` | `5,602` | `0x32A6` | `0xC1BE` | ARGB8565 Alpha (0x30) |
| `74` | `0x4B` | `0x304B0000` | `83 x 82` | `0x02199D` | `5,566` | `0x7F30` | `0x7BCF` | ARGB8565 Alpha (0x30) |
| `75` | `0x4C` | `0x304C0000` | `83 x 82` | `0x022F5B` | `6,595` | `0xD602` | `0x06CC` | ARGB8565 Alpha (0x30) |
| `76` | `0x4D` | `0x304D0000` | `83 x 82` | `0x02491E` | `6,603` | `0x8C08` | `0x42A4` | ARGB8565 Alpha (0x30) |
| `77` | `0x4E` | `0x304E0000` | `83 x 82` | `0x0262E9` | `6,580` | `0x5468` | `0x7635` | ARGB8565 Alpha (0x30) |
| `78` | `0x4F` | `0x304F0000` | `83 x 82` | `0x027C9D` | `6,572` | `0x5892` | `0x0ACF` | ARGB8565 Alpha (0x30) |
| `79` | `0x50` | `0x30500000` | `83 x 82` | `0x029649` | `6,603` | `0xF8F7` | `0xD95A` | ARGB8565 Alpha (0x30) |
| `80` | `0x51` | `0x30510000` | `83 x 82` | `0x02B014` | `6,599` | `0xE112` | `0x2C49` | ARGB8565 Alpha (0x30) |
| `81` | `0x52` | `0x30520000` | `83 x 82` | `0x02C9DB` | `6,563` | `0xC3B6` | `0xEAC0` | ARGB8565 Alpha (0x30) |
| `82` | `0x53` | `0x30530000` | `16 x 104` | `0x02E37E` | `4,737` | `0x02B4` | `0x7A0F` | ARGB8565 Alpha (0x30) |
| `83` | `0x54` | `0x30540000` | `16 x 136` | `0x02F5FF` | `6,460` | `0x4987` | `0xE3B1` | ARGB8565 Alpha (0x30) |
| `84` | `0x55` | `0x30550000` | `24 x 152` | `0x030F3B` | `5,570` | `0xEA6C` | `0xF691` | ARGB8565 Alpha (0x30) |

---

## Appendix C: Protocol Opcode Reference, Wire Trace & Annotated Source Code

### C.1 Combined Veepoo `F008` + JieLi `AE00` Command Reference

| Plane | Opcode | Sub-Command / Params | Direction | Purpose |
| :---: | :---: | :--- | :---: | :--- |
| `F008` | `0xA1` | `[...]` Handshake | Bi-dir | Device model (`5010` / `5115`), firmware version, RTC sync |
| `F008` | `0xA7` | `[...]` Packages 1–5 | RX | Full hardware sensor capabilities (`bloodGlucose`, `ecg`, `temp`, `cpuType`) |
| `F008` | `0xB8` | Page 0 Time Format | TX | Switches watch between 12-hr AM/PM and 24-hr mode |
| `F008` | `0x50` | `0x02 0x02` (read) / `0x03 0x02 [timePos, widgets, B, G, R]` | Bi-dir | Slot 5 Custom Photo layout & LE RGB888 clock color |
| `F008` | `0xC7` | `0x01 [slot, type]` (`0`=ROM, `1`=SERVER, `2`=CUSTOM) / `0x02` read | Bi-dir | Sets & reads persistent active screen style slot |
| `F008` | `0xD3/D4` | Walk/Workout Sync | Bi-dir | Downloads 1-minute resolution SportModel 60 samples/hr history |
| `AE00` | `Auth` | `0x00+rand16` -> `0x01+E1` -> `0x02 "pass"` | Bi-dir | Mutual SAFER+ E1 session unlock (no `FE DC BA` wrapper) |
| `AE00` | `0xD6` | `ExtFlashMsg` | Bi-dir | Queries `flashSize`, `system=1`, `matchVersions="W002"`, `scrW x scrH` |
| `AE00` | `0x0C` | `[0x01, start(u16BE), count(u8)]` | Bi-dir | Lists external NOR flash root FAT directory + cluster IDs |
| `AE00` | `0x1A` | `op=3,0` (curWatch), `op=3,1` (setWatch), `op=3,3` (UUID), `op=3,4` (bindBG), `op=5,1` (delNotify) | Bi-dir | Primary `RcspWatch` Slot Manager |
| `AE00` | `0x1B/1D` | Transfer Init + 4 KB Window Pull Stream | Bi-dir | Streams `/BGP_W000`, `/BGP_W001`, `/WATCH129`, or cloud `.watch` |
| `AE00` | `0x21/1F` | Unlink FAT cluster + flush FAT sector | Bi-dir | Commits flash deletion alongside `0x1A op=5,1` |
| `AE00` | `0x24` | `[0x00, off(u32BE), len(u16BE), path]` | Bi-dir | Raw SPI flash file readback (used by ROM dumper) |

### C.2 Verified Live Hardware Wire Trace (`VEE` Row 33, `20:39:27`, `WATCH129` Slot 6 Activation)

#### DB Row `33` (`2026-12-05T20:39:27.327839`) | MAC `8B:DE:40:83:F6:16` | Kind `custom_watch` | Dial `BFM_Live_Glucose_Dial_1796531923` | Status **`FLASHED`**

```text
[WEBBLE_RCSP] TX AE01 RcspAuth Challenge...
[WEBBLE_RCSP] RCSP AUTH PASSED 100% OVER ACTIVE WEBBLE
[WEBBLE_RCSP] 0xD6 screen=240x284 system=1
[WEBBLE_RCSP] Delete /WATCH006 (cluster=1844): 0x1A=0/00 0x21=0 0x1F=0/
[WEBBLE_RCSP] Starting RCSP transfer /WATCH129 (184656 B, crc=0x72CD)...
[WEBBLE_RCSP] 0x1B ready: devMtu=512, chunkMtu=512, chunkCrc=true
[WEBBLE_RCSP] 0x1D offset=512 bufSz=4096 -> 4608/184656
[WEBBLE_RCSP] 0x1D offset=4608 bufSz=4096 -> 8704/184656
[WEBBLE_RCSP] 0x1D offset=8704 bufSz=4096 -> 12800/184656
[WEBBLE_RCSP] 0x1D offset=12800 bufSz=4096 -> 16896/184656
[WEBBLE_RCSP] 0x1D offset=16896 bufSz=4096 -> 20992/184656
[WEBBLE_RCSP] 0x1D offset=20992 bufSz=4096 -> 25088/184656
[WEBBLE_RCSP] 0x1D offset=25088 bufSz=4096 -> 29184/184656
[WEBBLE_RCSP] 0x1D offset=29184 bufSz=4096 -> 33280/184656
[WEBBLE_RCSP] 0x1D offset=33280 bufSz=4096 -> 37376/184656
[WEBBLE_RCSP] 0x1D offset=37376 bufSz=4096 -> 41472/184656
[WEBBLE_RCSP] 0x1D offset=41472 bufSz=4096 -> 45568/184656
[WEBBLE_RCSP] /WATCH129: 24% (45568/184656 B)
[WEBBLE_RCSP] 0x1D offset=45568 bufSz=4096 -> 49664/184656
[WEBBLE_RCSP] 0x1D offset=49664 bufSz=4096 -> 53760/184656
[WEBBLE_RCSP] 0x1D offset=53760 bufSz=4096 -> 57856/184656
[WEBBLE_RCSP] 0x1D offset=57856 bufSz=4096 -> 61952/184656
[WEBBLE_RCSP] 0x1D offset=61952 bufSz=4096 -> 66048/184656
[WEBBLE_RCSP] 0x1D offset=66048 bufSz=4096 -> 70144/184656
[WEBBLE_RCSP] 0x1D offset=70144 bufSz=4096 -> 74240/184656
[WEBBLE_RCSP] 0x1D offset=74240 bufSz=4096 -> 78336/184656
[WEBBLE_RCSP] 0x1D offset=78336 bufSz=4096 -> 82432/184656
[WEBBLE_RCSP] 0x1D offset=82432 bufSz=4096 -> 86528/184656
[WEBBLE_RCSP] 0x1D offset=86528 bufSz=4096 -> 90624/184656
[WEBBLE_RCSP] /WATCH129: 49% (90624/184656 B)
[WEBBLE_RCSP] 0x1D offset=90624 bufSz=4096 -> 94720/184656
[WEBBLE_RCSP] 0x1D offset=94720 bufSz=4096 -> 98816/184656
[WEBBLE_RCSP] 0x1D offset=98816 bufSz=4096 -> 102912/184656
[WEBBLE_RCSP] 0x1D offset=102912 bufSz=4096 -> 107008/184656
[WEBBLE_RCSP] 0x1D offset=107008 bufSz=4096 -> 111104/184656
[WEBBLE_RCSP] 0x1D offset=111104 bufSz=4096 -> 115200/184656
[WEBBLE_RCSP] 0x1D offset=115200 bufSz=4096 -> 119296/184656
[WEBBLE_RCSP] 0x1D offset=119296 bufSz=4096 -> 123392/184656
[WEBBLE_RCSP] 0x1D offset=123392 bufSz=4096 -> 127488/184656
[WEBBLE_RCSP] 0x1D offset=127488 bufSz=4096 -> 131584/184656
[WEBBLE_RCSP] 0x1D offset=131584 bufSz=4096 -> 135680/184656
[WEBBLE_RCSP] 0x1D offset=135680 bufSz=4096 -> 139776/184656
[WEBBLE_RCSP] /WATCH129: 75% (139776/184656 B)
[WEBBLE_RCSP] 0x1D offset=139776 bufSz=4096 -> 143872/184656
[WEBBLE_RCSP] 0x1D offset=143872 bufSz=4096 -> 147968/184656
[WEBBLE_RCSP] 0x1D offset=147968 bufSz=4096 -> 152064/184656
[WEBBLE_RCSP] 0x1D offset=152064 bufSz=4096 -> 156160/184656
[WEBBLE_RCSP] 0x1D offset=156160 bufSz=4096 -> 160256/184656
[WEBBLE_RCSP] 0x1D offset=160256 bufSz=4096 -> 164352/184656
[WEBBLE_RCSP] 0x1D offset=164352 bufSz=4096 -> 168448/184656
[WEBBLE_RCSP] 0x1D offset=168448 bufSz=4096 -> 172544/184656
[WEBBLE_RCSP] 0x1D offset=172544 bufSz=4096 -> 176640/184656
[WEBBLE_RCSP] 0x1D offset=176640 bufSz=4096 -> 180736/184656
[WEBBLE_RCSP] 0x1D offset=180736 bufSz=4096 -> 184656/184656
[WEBBLE_RCSP] /WATCH129: 100% (184656/184656 B)
[WEBBLE_RCSP] 0x1D offset=0 bufSz=512 -> 512/184656
[WEBBLE_RCSP] Sent GetName(WATCH129)
[WEBBLE_RCSP] Transfer completed /WATCH129 (184656 B)
[WEBBLE_RCSP] Activated /WATCH129 st=0 res=00
[WEBBLE_RCSP] Post-flash verify: curWatch=/WATCH129
[WEBBLE_RCSP] Post-flash files (12): KONE, SIDEBAR, WATCH308, WATCH012, WATCH337, WATCH189, WATCH187, WATCH000, FONT, BGP_W000, BGP_W001, WATCH129
[WEBBLE_RCSP] F008 TX 0xC7 settingScreenStyle(slot=6, type=SERVER(0x01))
[WEBBLE_RCSP] F008 TX 0xC7 0x02 readScreenStyle verify query sent
```

#### DB Row `32` (`2026-12-05T20:23:10.316384`) | MAC `8B:DE:40:83:F6:16` | Kind `custom` | Dial `BFM_Live_Glucose_Dial_1796530962` | Status **`FLASHED`**

```text
[WEBBLE_RCSP] TX AE01 RcspAuth Challenge...
[WEBBLE_RCSP] RCSP AUTH PASSED 100% OVER ACTIVE WEBBLE
[WEBBLE_RCSP] 0xD6 screen=240x284 system=1
[WEBBLE_RCSP] Switch /WATCH000 st=0 res=00
[WEBBLE_RCSP] Starting RCSP transfer /BGP_W000 (14971 B, crc=0x9F51)...
[WEBBLE_RCSP] 0x1B ready: devMtu=512, chunkMtu=512, chunkCrc=true
[WEBBLE_RCSP] 0x1D offset=512 bufSz=4096 -> 4608/14971
[WEBBLE_RCSP] /BGP_W000: 30% (4608/14971 B)
[WEBBLE_RCSP] 0x1D offset=4608 bufSz=4096 -> 8704/14971
[WEBBLE_RCSP] /BGP_W000: 58% (8704/14971 B)
[WEBBLE_RCSP] 0x1D offset=8704 bufSz=4096 -> 12800/14971
[WEBBLE_RCSP] /BGP_W000: 85% (12800/14971 B)
[WEBBLE_RCSP] 0x1D offset=12800 bufSz=4096 -> 14971/14971
[WEBBLE_RCSP] /BGP_W000: 100% (14971/14971 B)
[WEBBLE_RCSP] 0x1D offset=0 bufSz=512 -> 512/14971
[WEBBLE_RCSP] Sent GetName(BGP_W000)
[WEBBLE_RCSP] Transfer completed /BGP_W000 (14971 B)
[WEBBLE_RCSP] Enable /BGP_W000 st=0 res=00
[WEBBLE_RCSP] Starting RCSP transfer /BGP_W001 (23544 B, crc=0xE701)...
[WEBBLE_RCSP] 0x1B ready: devMtu=512, chunkMtu=512, chunkCrc=true
[WEBBLE_RCSP] 0x1D offset=512 bufSz=4096 -> 4608/23544
[WEBBLE_RCSP] 0x1D offset=4608 bufSz=4096 -> 8704/23544
[WEBBLE_RCSP] /BGP_W001: 36% (8704/23544 B)
[WEBBLE_RCSP] 0x1D offset=8704 bufSz=4096 -> 12800/23544
[WEBBLE_RCSP] 0x1D offset=12800 bufSz=4096 -> 16896/23544
[WEBBLE_RCSP] /BGP_W001: 71% (16896/23544 B)
[WEBBLE_RCSP] 0x1D offset=16896 bufSz=4096 -> 20992/23544
[WEBBLE_RCSP] 0x1D offset=20992 bufSz=4096 -> 23544/23544
[WEBBLE_RCSP] /BGP_W001: 100% (23544/23544 B)
[WEBBLE_RCSP] 0x1D offset=0 bufSz=512 -> 512/23544
[WEBBLE_RCSP] Sent GetName(BGP_W001)
[WEBBLE_RCSP] Transfer completed /BGP_W001 (23544 B)
[WEBBLE_RCSP] Enable /BGP_W001 st=0 res=00
[WEBBLE_RCSP] Post-enable switch /WATCH000 st=0 res=00
[WEBBLE_RCSP] Post-flash verify: curWatch=/WATCH000, customBg(/WATCH000)=storage/virfat_flash/C/bgp_w001
[WEBBLE_RCSP] Post-flash files (12): KONE, SIDEBAR, WATCH308, WATCH012, WATCH337, WATCH189, WATCH187, WATCH000, FONT, BGP_W000, BGP_W001, WATCH006
[WEBBLE_RCSP] F008 TX 0x50 setCustomWacthUi: 50 03 02 01 08 ff ff ff
[WEBBLE_RCSP] F008 TX 0xC7 settingScreenStyle(slot=5, type=CUSTOM(0x02))
[WEBBLE_RCSP] F008 TX 0xC7 0x02 + 0x50 0x02 0x02 verify queries sent
```

#### DB Row `31` (`2026-12-05T20:08:00.569327`) | MAC `8B:DE:40:83:F6:16` | Kind `cloud` | Dial `240X284JL129` | Status **`FAILED`**

```text
[WEBBLE_RCSP] TX AE01 RcspAuth Challenge...
```

#### DB Row `30` (`2026-12-05T20:06:40.229855`) | MAC `8B:DE:40:83:F6:16` | Kind `custom` | Dial `BFM_Live_Glucose_Dial_1796529968` | Status **`FLASHED`**

```text
[WEBBLE_RCSP] TX AE01 RcspAuth Challenge...
[WEBBLE_RCSP] RCSP AUTH PASSED 100% OVER ACTIVE WEBBLE
[WEBBLE_RCSP] 0xD6 screen=240x284 system=1
[WEBBLE_RCSP] Switch /WATCH000 st=0 res=00
[WEBBLE_RCSP] Starting RCSP transfer /BGP_W000 (11932 B, crc=0x8B6E)...
[WEBBLE_RCSP] 0x1B ready: devMtu=512, chunkMtu=512, chunkCrc=true
[WEBBLE_RCSP] 0x1D offset=512 bufSz=4096 -> 4608/11932
[WEBBLE_RCSP] /BGP_W000: 38% (4608/11932 B)
[WEBBLE_RCSP] 0x1D offset=4608 bufSz=4096 -> 8704/11932
[WEBBLE_RCSP] /BGP_W000: 72% (8704/11932 B)
[WEBBLE_RCSP] 0x1D offset=8704 bufSz=4096 -> 11932/11932
[WEBBLE_RCSP] /BGP_W000: 100% (11932/11932 B)
[WEBBLE_RCSP] 0x1D offset=0 bufSz=512 -> 512/11932
[WEBBLE_RCSP] Sent GetName(BGP_W000)
[WEBBLE_RCSP] Transfer completed /BGP_W000 (11932 B)
[WEBBLE_RCSP] Enable /BGP_W000 st=0 res=00
[WEBBLE_RCSP] Starting RCSP transfer /BGP_W001 (19815 B, crc=0x6E29)...
[WEBBLE_RCSP] 0x1B ready: devMtu=512, chunkMtu=512, chunkCrc=true
[WEBBLE_RCSP] 0x1D offset=512 bufSz=4096 -> 4608/19815
[WEBBLE_RCSP] 0x1D offset=4608 bufSz=4096 -> 8704/19815
[WEBBLE_RCSP] /BGP_W001: 43% (8704/19815 B)
[WEBBLE_RCSP] 0x1D offset=8704 bufSz=4096 -> 12800/19815
[WEBBLE_RCSP] 0x1D offset=12800 bufSz=4096 -> 16896/19815
[WEBBLE_RCSP] /BGP_W001: 85% (16896/19815 B)
[WEBBLE_RCSP] 0x1D offset=16896 bufSz=4096 -> 19815/19815
[WEBBLE_RCSP] /BGP_W001: 100% (19815/19815 B)
[WEBBLE_RCSP] 0x1D offset=0 bufSz=512 -> 512/19815
[WEBBLE_RCSP] Sent GetName(BGP_W001)
[WEBBLE_RCSP] Transfer completed /BGP_W001 (19815 B)
[WEBBLE_RCSP] Enable /BGP_W001 st=0 res=00
[WEBBLE_RCSP] Post-enable switch /WATCH000 st=0 res=00
[WEBBLE_RCSP] Post-flash verify: curWatch=/WATCH000, customBg(/WATCH000)=storage/virfat_flash/C/bgp_w001
[WEBBLE_RCSP] Post-flash files (12): KONE, SIDEBAR, WATCH308, WATCH012, WATCH337, WATCH189, WATCH187, WATCH000, FONT, BGP_W000, BGP_W001, WATCH006
[WEBBLE_RCSP] F008 TX 0x50 setCustomWacthUi: 50 03 02 01 00 f8 bd 38
[WEBBLE_RCSP] F008 TX 0xC7 settingScreenStyle(slot=5, type=CUSTOM(0x02))
[WEBBLE_RCSP] F008 TX 0xC7 0x02 + 0x50 0x02 0x02 verify queries sent
```


### C.3 Annotated Reference Production Implementation (`jieli_dial_engine.py`)

#### Complete Python Dialect & RCSP Engine (`D:\veepoo\Charlie\w11_htm_app\jieli_dial_engine.py`, 1366 Lines)

```python
"""Veepoo Model 5010 / JieLi Shape-50 (240x284) Watch Face Library & Path 1A Bleak RCSP Uploader.

Isolated exclusively to D:\\veepoo\\Charlie\\ — zero writes to production Beta.
Provides:
  1. Official Veepoo Shape-50 Cloud Dial catalog sync & caching (GET /api/system/getthemes).
  2. Unlimited server-side Custom Photo + Thumbnail (bgp_w001 240x284 & bgp_w000 172x200)
     dial storage, bilinear scaler, and JieLi RGB565 raw encoder.
  3. Path 1A PC Bleak JieLi RCSP (0000AE00 / AE01 / AE02) + Veepoo F0080001 transporter.
"""

import asyncio
import base64
import json
import os
import re
import ssl
import struct
import time
import urllib.parse
import urllib.request
import zlib

try:
    from bleak import BleakClient, BleakScanner
    BLEAK_OK = True
except Exception:
    BLEAK_OK = False

W11_DIR = os.path.dirname(os.path.abspath(__file__))
CHARLIE_ROOT = os.path.dirname(W11_DIR)
DIALS_ROOT = os.path.join(CHARLIE_ROOT, "dials_library")
CLOUD_DIR = os.path.join(DIALS_ROOT, "cloud_shape50")
CUSTOM_DIR = os.path.join(DIALS_ROOT, "custom_designs")
THUMB_DIR = os.path.join(DIALS_ROOT, "thumbnails")
JL_OUT_DIR = os.path.join(DIALS_ROOT, "jl_converted")
MANIFEST_PATH = os.path.join(DIALS_ROOT, "manifest.json")
CLOUD_CATALOG_PATH = os.path.join(CLOUD_DIR, "shape50_catalog.json")

for _d in (DIALS_ROOT, CLOUD_DIR, CUSTOM_DIR, THUMB_DIR, JL_OUT_DIR):
    os.makedirs(_d, exist_ok=True)

VEEPOO_SVC_UUID = "f0080001-0451-4000-b000-000000000000"
VEEPOO_RX_UUID = "f0080002-0451-4000-b000-000000000000"
VEEPOO_TX_UUID = "f0080003-0451-4000-b000-000000000000"

JL_SVC_UUID = "0000ae00-0000-1000-8000-00805f9b34fb"
JL_TX_UUID = "0000ae01-0000-1000-8000-00805f9b34fb"
JL_RX_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"

BIG_W, BIG_H = 240, 284
THUMB_W, THUMB_H = 172, 200
THUMB_PAD = 10
THUMB_INNER_W, THUMB_INNER_H = 152, 180


# ---------------------------------------------------------------------------
# Pure-Python PNG Decoder / Encoder + Bilinear Resizer (Zero external deps)
# ---------------------------------------------------------------------------
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png_rgba(png_bytes):
    """Decode an 8-bit PNG (RGB/RGBA/Gray/Gray+Alpha) into (width, height, bytearray RGBA)."""
    if png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Input is not a valid PNG signature")
    pos = 8
    width = height = bit_depth = color_type = 0
    idat_chunks = []
    palette = None
    while pos + 8 <= len(png_bytes):
        length = struct.unpack(">I", png_bytes[pos:pos + 4])[0]
        ctype = png_bytes[pos + 4:pos + 8]
        cdata = png_bytes[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", cdata)
            if bit_depth != 8 or interlace != 0:
                raise ValueError(f"Unsupported PNG bit_depth={bit_depth} interlace={interlace}")
        elif ctype == b"PLTE":
            palette = cdata
        elif ctype == b"IDAT":
            idat_chunks.append(cdata)
        elif ctype == b"IEND":
            break

    raw = zlib.decompress(b"".join(idat_chunks))
    bpp_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    bpp = bpp_map.get(color_type)
    if not bpp:
        raise ValueError(f"Unsupported PNG color_type={color_type}")
    stride = width * bpp
    recon = bytearray(height * stride)
    idx = 0
    for y in range(height):
        ftype = raw[idx]
        idx += 1
        row_start = y * stride
        prev_start = (y - 1) * stride
        for x in range(stride):
            val = raw[idx]
            idx += 1
            a = recon[row_start + x - bpp] if x >= bpp else 0
            b = recon[prev_start + x] if y > 0 else 0
            c = recon[prev_start + x - bpp] if (x >= bpp and y > 0) else 0
            if ftype == 0:
                recon[row_start + x] = val
            elif ftype == 1:
                recon[row_start + x] = (val + a) & 0xFF
            elif ftype == 2:
                recon[row_start + x] = (val + b) & 0xFF
            elif ftype == 3:
                recon[row_start + x] = (val + ((a + b) >> 1)) & 0xFF
            elif ftype == 4:
                recon[row_start + x] = (val + _paeth(a, b, c)) & 0xFF
            else:
                raise ValueError(f"Unknown PNG filter type={ftype}")

    rgba = bytearray(width * height * 4)
    if color_type == 6:
        rgba[:] = recon
    elif color_type == 2:
        for i in range(width * height):
            s = i * 3
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = recon[s], recon[s + 1], recon[s + 2], 255
    elif color_type == 0:
        for i in range(width * height):
            v = recon[i]
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = v, v, v, 255
    elif color_type == 4:
        for i in range(width * height):
            v, a = recon[i * 2], recon[i * 2 + 1]
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = v, v, v, a
    elif color_type == 3 and palette:
        for i in range(width * height):
            p = recon[i] * 3
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = palette[p], palette[p + 1], palette[p + 2], 255
    return width, height, rgba


def encode_png_rgba(width, height, rgba):
    """Encode RGBA buffer to PNG bytes."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(rgba[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def resize_rgba(src_w, src_h, src_rgba, dst_w, dst_h):
    """Center-crop + bilinear resize to exact target dimensions."""
    if src_w == dst_w and src_h == dst_h:
        return bytearray(src_rgba)
    target_ratio = dst_w / dst_h
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        crop_h = src_h
        crop_w = max(1, int(round(src_h * target_ratio)))
    else:
        crop_w = src_w
        crop_h = max(1, int(round(src_w / target_ratio)))
    off_x = (src_w - crop_w) // 2
    off_y = (src_h - crop_h) // 2

    out = bytearray(dst_w * dst_h * 4)
    sx_scale = (crop_w - 1) / max(1, dst_w - 1)
    sy_scale = (crop_h - 1) / max(1, dst_h - 1)
    for dy in range(dst_h):
        fy = off_y + dy * sy_scale
        y0 = min(src_h - 1, int(fy))
        y1 = min(src_h - 1, y0 + 1)
        wy = fy - y0
        for dx in range(dst_w):
            fx = off_x + dx * sx_scale
            x0 = min(src_w - 1, int(fx))
            x1 = min(src_w - 1, x0 + 1)
            wx = fx - x0
            i00 = (y0 * src_w + x0) * 4
            i10 = (y0 * src_w + x1) * 4
            i01 = (y1 * src_w + x0) * 4
            i11 = (y1 * src_w + x1) * 4
            oi = (dy * dst_w + dx) * 4
            for ch in range(4):
                v = (
                    src_rgba[i00 + ch] * (1 - wx) * (1 - wy)
                    + src_rgba[i10 + ch] * wx * (1 - wy)
                    + src_rgba[i01 + ch] * (1 - wx) * wy
                    + src_rgba[i11 + ch] * wx * wy
                )
                out[oi + ch] = int(round(v)) & 0xFF
    return out


def compose_thumbnail_172x200(big_rgba):
    """Create 172x200 bgp_w000 thumbnail matching Rect240284QFNWatchUIType (10px frame + 152x180 inset)."""
    inner = resize_rgba(BIG_W, BIG_H, big_rgba, THUMB_INNER_W, THUMB_INNER_H)
    thumb = bytearray(THUMB_W * THUMB_H * 4)
    # Fill sleek dark slate frame with subtle cyan bezel outline
    for y in range(THUMB_H):
        for x in range(THUMB_W):
            oi = (y * THUMB_W + x) * 4
            is_border = (x in (2, 3, THUMB_W - 3, THUMB_W - 4)) or (y in (2, 3, THUMB_H - 3, THUMB_H - 4))
            if THUMB_PAD <= x < THUMB_PAD + THUMB_INNER_W and THUMB_PAD <= y < THUMB_PAD + THUMB_INNER_H:
                ix = x - THUMB_PAD
                iy = y - THUMB_PAD
                ii = (iy * THUMB_INNER_W + ix) * 4
                thumb[oi:oi + 4] = inner[ii:ii + 4]
            elif is_border:
                thumb[oi:oi + 4] = b"\x38\xbd\xf8\xff"
            else:
                thumb[oi:oi + 4] = b"\x0f\x17\x2a\xff"
    return thumb


def encode_rgb565_le(rgba):
    """Convert RGBA bytes to RGB565 little-endian buffer for JieLi raw bitmap testing."""
    out = bytearray(len(rgba) // 2)
    for i in range(0, len(rgba), 4):
        r, g, b = rgba[i], rgba[i + 1], rgba[i + 2]
        rgb565 = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
        idx = i >> 1
        out[idx] = rgb565 & 0xFF
        out[idx + 1] = (rgb565 >> 8) & 0xFF
    return bytes(out)


# ---------------------------------------------------------------------------
# Cloud Catalog & Unlimited Custom Library Management
# ---------------------------------------------------------------------------
def _ssl_ctx():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def sync_cloud_catalog(dial_shape=50, bin_protocol=2, max_length=600960, device_number="5010", device_version="00.16.16"):
    """Fetch official Veepoo cloud dial catalog for Shape-50 (240x284 JieLi)."""
    qs = urllib.parse.urlencode({
        "dialShape": str(dial_shape),
        "binProtocol": str(bin_protocol),
        "maxLength": str(max_length),
        "deviceNumber": str(device_number),
        "deviceVersion": str(device_version),
        "appType": "1",
        "appVersion": "5.0.0",
    })
    urls = [
        f"https://www.vphband.com:9001/api/system/getthemes?{qs}",
        f"http://120.79.208.77:88/api/system/getthemes?{qs}",
    ]
    last_err = None
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Dalvik/2.1.0"})
            with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data, list):
                for entry in data:
                    nm = entry.get("name", "")
                    local_bin = os.path.join(CLOUD_DIR, f"{nm}.watch")
                    local_prev = os.path.join(CLOUD_DIR, f"{nm}_preview.png")
                    entry["local_cached"] = os.path.exists(local_bin) and os.path.getsize(local_bin) > 0
                    entry["preview_cached"] = os.path.exists(local_prev) and os.path.getsize(local_prev) > 0
                with open(CLOUD_CATALOG_PATH, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                return {"ok": True, "count": len(data), "catalog": data, "source": url}
        except Exception as e:
            last_err = str(e)
    return {"ok": False, "error": last_err or "Cloud catalog fetch failed", "catalog": load_cloud_catalog()}


def load_cloud_catalog():
    if os.path.exists(CLOUD_CATALOG_PATH):
        try:
            data = json.load(open(CLOUD_CATALOG_PATH, "r", encoding="utf-8"))
            for entry in data:
                nm = entry.get("name", "")
                local_bin = os.path.join(CLOUD_DIR, f"{nm}.watch")
                entry["local_cached"] = os.path.exists(local_bin) and os.path.getsize(local_bin) > 0
            return data
        except Exception:
            return []
    return []


def extract_watch_container_stem(watch_bytes: bytes, fallback: str = "WATCH009") -> str:
    """Extract canonical uppercased watch stem (e.g. 'WATCH129') from JieLi res container header entries."""
    if not watch_bytes or len(watch_bytes) < 64:
        return fallback
    max_entries = min(12, len(watch_bytes) // 32)
    for idx in range(1, max_entries):
        entry = watch_bytes[idx * 32:(idx + 1) * 32]
        raw_name = entry[16:32].split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        m = re.match(r"^(watch[0-9a-z_]+)\.(?:sty|json|res)$", raw_name, re.I)
        if m:
            return m.group(1).upper()
    return fallback


def ensure_cloud_dial_downloaded(name):
    """Download .watch binary + preview into Charlie/dials_library/cloud_shape50/."""
    catalog = load_cloud_catalog()
    entry = next((d for d in catalog if d.get("name") == name), None)
    if not entry:
        raise FileNotFoundError(f"Cloud dial '{name}' not found in Shape-50 catalog")

    bin_path = os.path.join(CLOUD_DIR, f"{name}.watch")
    if not os.path.exists(bin_path) or os.path.getsize(bin_path) == 0:
        req = urllib.request.Request(entry["fileUrl"], headers={"User-Agent": "Dalvik/2.1.0"})
        with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=20) as resp:
            raw = resp.read()
        with open(bin_path, "wb") as f:
            f.write(raw)

    prev_path = None
    prev_url = entry.get("previewUrl")
    if prev_url:
        ext = ".bmp" if prev_url.lower().endswith(".bmp") else ".png"
        prev_path = os.path.join(CLOUD_DIR, f"{name}_preview{ext}")
        if not os.path.exists(prev_path) or os.path.getsize(prev_path) == 0:
            try:
                req = urllib.request.Request(prev_url, headers={"User-Agent": "Dalvik/2.1.0"})
                with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=15) as resp:
                    praw = resp.read()
                with open(prev_path, "wb") as f:
                    f.write(praw)
            except Exception:
                prev_path = None

    return {
        "name": name,
        "watch_path": bin_path,
        "watch_size": os.path.getsize(bin_path),
        "preview_path": prev_path,
        "crc": entry.get("crc"),
        "dialShape": entry.get("dialShape"),
    }


def _load_manifest():
    if os.path.exists(MANIFEST_PATH):
        try:
            with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] _load_manifest: {e}")
            return []
    return []


def _save_manifest(items):
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def _next_bfm_collection_code(items):
    used = set()
    for it in items:
        code = str(it.get("collection_code") or "").strip().upper()
        if code.startswith("BFM") and code[3:].isdigit():
            used.add(int(code[3:]))
    idx = 1
    while idx in used:
        idx += 1
    return f"BFM{idx}"


def save_custom_dial(
    title,
    big_png_b64,
    thumb_png_b64=None,
    widget_cfg=None,
    glucose_mgdl=None,
    user_uid="USR-9482-01",
    collection_code=None,
    layout_mode="bfm1_digital",
    theme="clinical_dark",
    slot_target="slot6",
    upsert_id=None,
):
    """Save or update a custom 240x284 watch face + 172x200 thumbnail into unlimited server library."""
    if "," in big_png_b64:
        big_png_b64 = big_png_b64.split(",", 1)[1]
    raw_big = base64.b64decode(big_png_b64)
    sw, sh, srgba = decode_png_rgba(raw_big)
    big_rgba = resize_rgba(sw, sh, srgba, BIG_W, BIG_H)
    big_png = encode_png_rgba(BIG_W, BIG_H, big_rgba)

    if thumb_png_b64:
        if "," in thumb_png_b64:
            thumb_png_b64 = thumb_png_b64.split(",", 1)[1]
        tw, th, trgba = decode_png_rgba(base64.b64decode(thumb_png_b64))
        thumb_rgba = resize_rgba(tw, th, trgba, THUMB_W, THUMB_H)
    else:
        thumb_rgba = compose_thumbnail_172x200(big_rgba)
    thumb_png = encode_png_rgba(THUMB_W, THUMB_H, thumb_rgba)

    items = _load_manifest()
    clean_code = str(collection_code or "").strip().upper() or None
    existing_idx = None
    if upsert_id:
        for i, it in enumerate(items):
            if it.get("id") == upsert_id or (clean_code and str(it.get("collection_code") or "").upper() == clean_code):
                existing_idx = i
                break

    if existing_idx is not None:
        dial_id = items[existing_idx]["id"]
    elif clean_code:
        slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in (title or clean_code)).strip("_") or clean_code
        dial_id = f"{clean_code}_{slug}"
    else:
        slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in (title or "dial")).strip("_") or "dial"
        dial_id = f"{slug}_{int(time.time())}"

    if not clean_code:
        clean_code = (
            str(items[existing_idx].get("collection_code") or "").strip().upper()
            if existing_idx is not None
            else ""
        ) or _next_bfm_collection_code(items)

    big_fn = f"{dial_id}_bgp_w001.png"
    thumb_fn = f"{dial_id}_bgp_w000.png"
    rgb_fn = f"{dial_id}_bgp_w001.rgb565"

    if existing_idx is not None:
        old_it = items[existing_idx]
        for d, k, new_fn in ((CUSTOM_DIR, "big_file", big_fn), (THUMB_DIR, "thumb_file", thumb_fn), (JL_OUT_DIR, "rgb565_file", rgb_fn)):
            old_fn = old_it.get(k)
            if old_fn and old_fn != new_fn:
                old_p = os.path.join(d, old_fn)
                if os.path.exists(old_p):
                    os.remove(old_p)

    with open(os.path.join(CUSTOM_DIR, big_fn), "wb") as f:
        f.write(big_png)
    with open(os.path.join(THUMB_DIR, thumb_fn), "wb") as f:
        f.write(thumb_png)
    with open(os.path.join(JL_OUT_DIR, rgb_fn), "wb") as f:
        f.write(encode_rgb565_le(big_rgba))

    eff_layout = (layout_mode or "bfm1_digital").strip()
    if eff_layout not in ("bfm1_digital", "bfm2_chrono"):
        eff_layout = "bfm1_digital"
    eff_slot = "slot5" if str(slot_target or "slot6").strip().lower() == "slot5" else "slot6"

    entry = {
        "id": dial_id,
        "collection_code": clean_code,
        "title": title or dial_id,
        "layout_mode": eff_layout,
        "theme": (theme or "clinical_dark").strip(),
        "slot_target": eff_slot,
        "user_uid": user_uid,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "big_file": big_fn,
        "thumb_file": thumb_fn,
        "rgb565_file": rgb_fn,
        "big_size": len(big_png),
        "thumb_size": len(thumb_png),
        "widget_cfg": widget_cfg or {"time_pos": 1, "up_widget": 0, "down_widget": 0, "color_rgb888": 0xFFFFFF},
        "glucose_mgdl": glucose_mgdl,
        "shape": 50,
        "resolution": "240x284",
        "thumb_resolution": "172x200",
    }
    if existing_idx is not None:
        items[existing_idx] = entry
    else:
        items.insert(0, entry)
    _save_manifest(items)
    return entry


def delete_custom_dial(dial_id):
    items = _load_manifest()
    kept = []
    removed = False
    for it in items:
        if it.get("id") == dial_id:
            removed = True
            for d, k in ((CUSTOM_DIR, "big_file"), (THUMB_DIR, "thumb_file"), (JL_OUT_DIR, "rgb565_file")):
                fn = it.get(k)
                if fn:
                    p = os.path.join(d, fn)
                    if os.path.exists(p):
                        os.remove(p)
        else:
            kept.append(it)
    _save_manifest(kept)
    return removed


def get_full_library():
    return {
        "custom_dials": _load_manifest(),
        "cloud_dials": load_cloud_catalog(),
        "shape": 50,
        "watch_slots": {"cloud_slots": 1, "custom_photo_slots": 1, "note": "Watch holds 1 cloud + 1 custom dial; Charlie stores unlimited designs."},
    }


# ---------------------------------------------------------------------------
# Pure-Python JieLi Crypto (CRC16 + SAFER+ E1 RcspAuth) & br28_bmp_to_res
# ---------------------------------------------------------------------------
_JL_CRC16_TABLE = (
    0x0000, 0x1021, 0x2042, 0x3063, 0x4084, 0x50A5, 0x60C6, 0x70E7,
    0x8108, 0x9129, 0xA14A, 0xB16B, 0xC18C, 0xD1AD, 0xE1CE, 0xF1EF,
)


def jl_crc16(data: bytes, init: int = 0) -> int:
    """Compute exact 16-bit CRC matching JieLi libjl_crc.so (_Z5CRC16PKvjt)."""
    crc = init & 0xFFFF
    for b in data:
        da = (crc >> 12) & 0x0F
        crc = ((crc << 4) & 0xFFFF) ^ _JL_CRC16_TABLE[da ^ (b >> 4)]
        da = (crc >> 12) & 0x0F
        crc = ((crc << 4) & 0xFFFF) ^ _JL_CRC16_TABLE[da ^ (b & 0x0F)]
    return crc


_SAFER_E = [0] * 256
_SAFER_L = [0] * 256
_sv = 1
for _si in range(256):
    _SAFER_E[_si] = _sv & 0xFF
    _SAFER_L[_sv & 0xFF] = _si
    _sv = (_sv * 45) % 257
_SAFER_E[128] = 0
_SAFER_L[0] = 128

_SAFER_B = [[_SAFER_E[_SAFER_E[(17 * r + c) % 256]] for c in range(1, 17)] for r in range(2, 18)]
_SAFER_PERM = (8, 11, 12, 15, 2, 1, 6, 5, 10, 9, 14, 13, 0, 7, 4, 3)
_SAFER_ADD_IDX = {1, 2, 5, 6, 9, 10, 13, 14}
_JL_AUTH_KEY = bytes.fromhex("06775f87918dd423005df1d8cf0c142b")
_JL_AUTH_ADDR = bytes.fromhex("112233332211")
_JL_KT_ADD = bytes.fromhex("e900df00b300950000e500c100a70083")
_JL_KT_XOR = bytes.fromhex("00e500c100a70083e900df00b3009500")
_JL_KT_MASK = bytes.fromhex("ff00ff00ff00ff0000ff00ff00ff00ff")


def _safer_rol8(b: int, n: int) -> int:
    return ((b << n) | (b >> (8 - n))) & 0xFF


def _safer_key_schedule(k16: bytes):
    k = list(k16)
    p = 0
    for b in k:
        p ^= b
    k.append(p)
    sks = [k[:16]]
    for r in range(1, 17):
        k = [_safer_rol8(b, 3) for b in k]
        sks.append([(k[(r + j) % 17] + _SAFER_B[r - 1][j]) & 0xFF for j in range(16)])
    return sks


def _safer_pht4(x):
    a = list(x)
    for layer in range(4):
        b = [0] * 16
        for i in range(0, 16, 2):
            b[i] = (2 * a[i] + a[i + 1]) & 0xFF
            b[i + 1] = (a[i] + a[i + 1]) & 0xFF
        a = [b[p] for p in _SAFER_PERM] if layer < 3 else b
    return a


def _safer_ar(key16: bytes, inp16: bytes, modified: bool = False) -> bytes:
    sks = _safer_key_schedule(key16)
    x = list(inp16)
    orig = list(inp16)
    for r in range(8):
        if modified and r == 2:
            x = [(x[i] + orig[i]) & 0xFF if i in _SAFER_ADD_IDX else (x[i] ^ orig[i]) for i in range(16)]
        k1, k2 = sks[2 * r], sks[2 * r + 1]
        for i in range(16):
            if i in _SAFER_ADD_IDX:
                x[i] = _SAFER_L[(x[i] + k1[i]) & 0xFF] ^ k2[i]
            else:
                x[i] = (_SAFER_E[x[i] ^ k1[i]] + k2[i]) & 0xFF
        x = _safer_pht4(x)
    kl = sks[16]
    return bytes([(x[i] + kl[i]) & 0xFF if i in _SAFER_ADD_IDX else (x[i] ^ kl[i]) for i in range(16)])


def jl_rcsp_encrypt_auth(rand17: bytes) -> bytes:
    """Encrypt 17-byte JieLi RcspAuth challenge (0x00 + rand16 -> 0x01 + enc16) matching libjl_auth.so."""
    if len(rand17) != 17 or rand17[0] != 0x00:
        raise ValueError("Expected 17-byte challenge starting with 0x00")
    rand16 = rand17[1:]
    h1 = _safer_ar(_JL_AUTH_KEY, rand16, modified=False)
    inp2 = bytes([((h1[i] ^ rand16[i]) + _JL_AUTH_ADDR[i % 6]) & 0xFF for i in range(16)])
    kt = bytes([((_JL_AUTH_KEY[i] + _JL_KT_ADD[i]) & 0xFF) if _JL_KT_MASK[i] else (_JL_AUTH_KEY[i] ^ _JL_KT_XOR[i]) for i in range(16)])
    return b"\x01" + _safer_ar(kt, inp2, modified=True)


def br28_rle_encode_row(rgb565_row: bytes) -> bytes:
    """Encode a row of 2-byte big-endian RGB565 pixels using JieLi Rle_Encode (min_run=3, max=127)."""
    n_px = len(rgb565_row) // 2
    out = bytearray()
    i = 0
    while i < n_px:
        # Check for a repeat run of >= 3 identical 2-byte pixels
        px0 = rgb565_row[i * 2:(i + 1) * 2]
        run = 1
        while i + run < n_px and run < 127 and rgb565_row[(i + run) * 2:(i + run + 1) * 2] == px0:
            run += 1
        if run >= 3:
            out.append(0x80 | run)
            out.extend(px0)
            i += run
            continue
        # Otherwise collect literal run until next >=3-pixel repeat or 127 pixels
        lit_start = i
        lit_count = 0
        while i < n_px and lit_count < 127:
            px_cur = rgb565_row[i * 2:(i + 1) * 2]
            if (i + 2 < n_px
                    and rgb565_row[(i + 1) * 2:(i + 2) * 2] == px_cur
                    and rgb565_row[(i + 2) * 2:(i + 3) * 2] == px_cur):
                break
            lit_count += 1
            i += 1
        if lit_count == 0:
            # Edge case if loop exited immediately (shouldn't happen since run < 3)
            out.append(1)
            out.extend(px0)
            i += 1
        else:
            out.append(lit_count)
            out.extend(rgb565_row[lit_start * 2:(lit_start + lit_count) * 2])
    return bytes(out)


_RU30_HEAD_60 = bytes.fromhex(
    "52553330"
    "0003010001000000"
    "00000000"
    "0000000018000000"
    "3000000001005400"
    "000000003c000000"
    "0100500000000000"
    "0001000050000000"
    "00040000"
)


def encode_br28_bmp_to_res(rgba: bytes, width: int, height: int) -> bytes:
    """Encode RGBA buffer into JieLi 701N/BR28 RU30 compressed bitmap matching libjl_bmp_convert.so."""
    if len(rgba) < width * height * 4:
        raise ValueError(f"RGBA buffer too short for {width}x{height}")
    row_table = bytearray(height * 4)
    encoded_rows = bytearray()
    table_size = height * 4
    for y in range(height):
        row_rgb565 = bytearray(width * 2)
        base_in = y * width * 4
        for x in range(width):
            p = base_in + x * 4
            r, g, b = rgba[p], rgba[p + 1], rgba[p + 2]
            row_rgb565[x * 2] = (r & 0xF8) | (g >> 5)
            row_rgb565[x * 2 + 1] = ((g << 3) & 0xE0) | (b >> 3)
        enc = br28_rle_encode_row(bytes(row_rgb565))
        rel_off = (table_size + len(encoded_rows)) & 0x1FFFFF
        entry = ((len(enc) & 0x7FF) << 21) | rel_off
        struct.pack_into("<I", row_table, y * 4, entry)
        encoded_rows.extend(enc)
    payload = bytes(row_table) + bytes(encoded_rows)
    data_crc = jl_crc16(payload)
    meta18 = struct.pack("<HIHHII", data_crc, 0x24010000, width, height, len(payload), 0x450)
    head_crc = jl_crc16(meta18)
    header = _RU30_HEAD_60 + struct.pack("<H", head_crc) + meta18 + bytes(0x400)
    return header + payload


def _extract_res_container_entries(container_bytes: bytes) -> dict:
    """Parse 7-entry JieLi res container into {entry_name: bytes}."""
    entries = {}
    for idx in range(1, 10):
        ent = container_bytes[idx * 32:(idx + 1) * 32]
        if len(ent) < 32:
            break
        off, sz = struct.unpack_from("<II", ent, 4)
        nm = ent[16:32].split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        if not nm or not re.match(r"^[A-Za-z0-9_.-]+$", nm):
            break
        entries[nm] = container_bytes[off:off + sz]
    return entries


def _pack_res_container_entry(offset: int, data: bytes, flags: int, name: str) -> bytes:
    """Build a 32-byte JieLi res container directory record with jl_crc16 CRCs."""
    tail = bytearray(30)
    struct.pack_into("<HIII", tail, 0, jl_crc16(data), offset, len(data), flags)
    nm_b = name.encode("ascii", errors="ignore")[:15]
    tail[14:14 + len(nm_b)] = nm_b
    tail[14 + len(nm_b):30] = b"\x00" * (16 - len(nm_b))
    head_crc = jl_crc16(bytes(tail))
    return struct.pack("<H", head_crc) + bytes(tail)


def build_bfm_watch_binary(
    big_rgba: bytes,
    thumb_rgba: bytes,
    width: int = 240,
    height: int = 284,
    layout_mode: str = "bfm1_digital",
) -> bytes:
    """Build native Shape-50 W002 WATCH129 .watch container for bfm1_digital (HH:MM:SS) or bfm2_chrono (analog+pods)."""
    tpl_watch_path = os.path.join(DIALS_ROOT, "vee_rom_dump", "WATCH337.watch")
    idx_watch_path = os.path.join(CLOUD_DIR, "240X284JL129.watch")
    if not os.path.exists(tpl_watch_path):
        raise FileNotFoundError(f"Base ROM template missing: {tpl_watch_path}")
    if not os.path.exists(idx_watch_path):
        dl_info = ensure_cloud_dial_downloaded("240X284JL129")
        idx_watch_path = dl_info["watch_path"] if isinstance(dl_info, dict) else idx_watch_path

    tpl_entries = _extract_res_container_entries(open(tpl_watch_path, "rb").read())
    idx_entries = _extract_res_container_entries(open(idx_watch_path, "rb").read())
    index_idx = idx_entries["index.idx"]
    sty = bytearray(tpl_entries["watch337.sty"])
    res = bytearray(tpl_entries["watch337.res"])
    str_b = tpl_entries["watch337.str"]

    def _set_css(off: int, x: int, y: int, w: int, h: int):
        c0 = struct.unpack_from("<i", sty, off)[0]
        struct.pack_into("<iiiii", sty, off, c0, x, y, w, h)

    if sty[0x03DC:0x03DE] != b"D\x00":
        raise ValueError(f"Unexpected WATCH337.sty second rtc fmt bytes at 0x03DC: {sty[0x03DC:0x03DE].hex()}")

    old_digits_day = bytes.fromhex("180019001a001b001c001d001e001f0020002100")
    digits_white_28x37 = bytes.fromhex("03000400050006000700080009000a000b000c00")
    digits_white_12x18 = bytes.fromhex("0e000f0010001100120013001400150016001700")

    if layout_mode == "bfm2_chrono":
        # Keep analog hands ACTIVE at native (120, 142); display 12x18 white 'h' and 'm' in 12 o'clock box,
        # live heart (%03d) in 3 o'clock pulse pod, and live step (%05d) in 6 o'clock steps pod.
        if sty[0x0118:0x011C] != b"h:m\x00":
            raise ValueError(f"Unexpected WATCH337.sty first rtc fmt bytes at 0x0118: {sty[0x0118:0x011C].hex()}")
        sty[0x0118:0x011C] = b"h\x00\x00\x00"
        if sty[0x0130:0x0144] != digits_white_28x37:
            raise ValueError("Could not locate first rtc digit glyph table in WATCH337.sty")
        sty[0x0130:0x0144] = digits_white_12x18
        sty[0x03DC] = ord("m")
        g_off = sty.find(old_digits_day, 0x03D0, 0x0430)
        if g_off < 0:
            raise ValueError("Could not locate second rtc digit glyph table in WATCH337.sty")
        sty[g_off:g_off + len(old_digits_day)] = digits_white_12x18

        _set_css(0x0684, 3792, 1831, 1000, 634)   # rtc h     -> px(91,  52, 24, 18)
        _set_css(0x04A8, 5208, 1831, 1000, 634)   # rtc m     -> px(125, 52, 24, 18)
        _set_css(0x05E0, 6750, 4718, 1500, 634)   # heart %03d -> px(162, 134, 36, 18)
        _set_css(0x05B4, 3750, 7465, 2500, 634)   # step %05d  -> px(90, 212, 60, 18)
        for hide_off in (0x064C, 0x060C, 0x0588, 0x055C, 0x0524, 0x04D4, 0x0458):
            _, _, hw, hh = struct.unpack_from("<iiii", sty, hide_off + 4)
            _set_css(hide_off, 12000, 12000, hw, hh)
    else:
        # bfm1_digital: large 28x37 HH:MM:SS + hide all analog hands and stock overlay widgets
        sty[0x03DC] = ord("s")
        g_off = sty.find(old_digits_day, 0x03D0, 0x0430)
        if g_off < 0:
            raise ValueError("Could not locate seconds digit glyph table in WATCH337.sty")
        sty[g_off:g_off + len(old_digits_day)] = digits_white_28x37

        _set_css(0x0684, 750, 1056, 5500, 1303)   # rtc h:m -> px(18, 30, 132, 37)
        _set_css(0x04A8, 6917, 1056, 2417, 1303)  # rtc s   -> px(166, 30, 58, 37)
        for hide_off in (0x064C, 0x060C, 0x05E0, 0x05B4, 0x0588, 0x055C, 0x0524, 0x04D4, 0x0458):
            _, _, hw, hh = struct.unpack_from("<iiii", sty, hide_off + 4)
            _set_css(hide_off, 12000, 12000, hw, hh)
        for hand_css_off in (0x0700, 0x06D8, 0x06B0):
            _set_css(hand_css_off, 12000, 12000, 0, 0)
        for hand_piv_off in (0x00BC, 0x00D8, 0x00F4):
            if sty[hand_piv_off:hand_piv_off + 4] != b"\x78\x00\x8e\x00":
                raise ValueError(
                    f"Unexpected WATCH337.sty hand pivot bytes at 0x{hand_piv_off:04x}: "
                    f"{sty[hand_piv_off:hand_piv_off + 4].hex()}"
                )
            struct.pack_into("<HH", sty, hand_piv_off, 1000, 1000)

    # 2. Replace img[0] (240x284 background) in watch337.res and update all 85 image offsets + CRCs
    bg_res = encode_br28_bmp_to_res(big_rgba, width, height)
    new_bg_payload = bg_res[0x450:]
    img_count = struct.unpack_from("<H", res, 0x28)[0]
    old_plen, old_doff = struct.unpack_from("<II", res, 0x3C + 12)
    new_res = bytearray(res[:old_doff]) + new_bg_payload + res[old_doff + old_plen:]
    delta = len(new_bg_payload) - old_plen
    struct.pack_into("<HIHHII", new_res, 0x3C + 2, jl_crc16(new_bg_payload), 0x24010000, width, height, len(new_bg_payload), old_doff)
    struct.pack_into("<H", new_res, 0x3C, jl_crc16(bytes(new_res[0x3E:0x50])))
    for k in range(1, img_count):
        eoff = 0x3C + k * 20
        cur_doff = struct.unpack_from("<I", new_res, eoff + 16)[0]
        struct.pack_into("<I", new_res, eoff + 16, cur_doff + delta)
        struct.pack_into("<H", new_res, eoff, jl_crc16(bytes(new_res[eoff + 2:eoff + 20])))

    # 3. Encode 172x200 watch129.view thumbnail & watch129.json (SERVICE_DIAL W002)
    view_b = encode_br28_bmp_to_res(thumb_rgba, THUMB_W, THUMB_H)
    json_b = b'{\r\n    "prj_uuid": "22222222-2222-2222-2222-222222222222",\r\n    "version_id": "W002"\r\n}\r\n'

    # 4. Pack 7-entry JieLi res container with 16-byte 0xFF alignment
    subfiles = [
        ("index.idx", index_idx, 0x0000FF02),
        ("watch129.sty", bytes(sty), 0x0000FF02),
        ("watch129.res", bytes(new_res), 0x0000FF02),
        ("watch129.str", str_b, 0x0000FF02),
        ("watch129.view", view_b, 0x0000FF02),
        ("watch129.json", json_b, 0x0001FF02),
    ]
    cursor = 0xE0
    body = bytearray()
    dir_entries = [b""] * 7
    for idx, (nm, data, flags) in enumerate(subfiles, start=1):
        dir_entries[idx] = _pack_res_container_entry(cursor, data, flags, nm)
        body.extend(data)
        cursor += len(data)
        pad_len = (-cursor) & 0x0F
        if pad_len:
            body.extend(b"\xFF" * pad_len)
            cursor += pad_len

    sub_table = b"".join(dir_entries[1:])
    res_body_for_crc = sub_table + bytes(body)
    tail0 = bytearray(30)
    struct.pack_into("<HIII", tail0, 0, jl_crc16(res_body_for_crc), 0x20, 0xE0 + len(body), 0x0000FF03)
    tail0[14:17] = b"res"
    dir_entries[0] = struct.pack("<H", jl_crc16(bytes(tail0))) + bytes(tail0)
    return dir_entries[0] + res_body_for_crc


def build_bfm_hhmmss_watch_binary(big_rgba: bytes, thumb_rgba: bytes, width: int = 240, height: int = 284) -> bytes:
    """Backward-compatible alias for build_bfm_watch_binary(..., layout_mode='bfm1_digital')."""
    return build_bfm_watch_binary(big_rgba, thumb_rgba, width=width, height=height, layout_mode="bfm1_digital")


# ---------------------------------------------------------------------------
# Path 1A: Veepoo 0x50 Layout Builder + PC Bleak JieLi RCSP Direct Uploader
# ---------------------------------------------------------------------------
def build_veepoo_custom_ui_cmd(time_pos=1, up_widget=0, down_widget=0, color_rgb888=0xFFFFFF, is_default=False):
    """Build Veepoo vp_dc.java 0x50 0x03 0x02 20-byte custom widget layout command."""
    cmd = bytearray(20)
    cmd[0] = 0x50
    cmd[1] = 0x03
    cmd[2] = 0x02
    cmd[3] = ((1 if is_default else 0) << 5) | (int(time_pos) & 0x1F)
    cmd[4] = ((int(up_widget) & 0x0F) << 4) | (int(down_widget) & 0x0F)
    cmd[5] = int(color_rgb888) & 0xFF
    cmd[6] = (int(color_rgb888) >> 8) & 0xFF
    cmd[7] = (int(color_rgb888) >> 16) & 0xFF
    return bytes(cmd)


def pack_rcsp_packet(opcode, param_data=b"", sn=1, is_cmd=True, has_resp=True):
    """Pack JieLi RCSP frame per ParseHelper.packSendBasePacket: FE DC BA [flags] [op] [len_be16] [sn] [params] EF."""
    flags = (0x80 if is_cmd else 0x00) | (0x40 if has_resp else 0x00)
    body = bytes([sn & 0xFF]) + (param_data or b"")
    header = struct.pack(">3sBBH", b"\xFE\xDC\xBA", flags, opcode & 0xFF, len(body))
    return header + body + b"\xEF"


def pack_rcsp_response(opcode, status, sn, param_data=b""):
    """Pack JieLi RCSP response frame (flags=0x00, body=[status, sn] + param_data)."""
    body = bytes([status & 0xFF, sn & 0xFF]) + (param_data or b"")
    header = struct.pack(">3sBBH", b"\xFE\xDC\xBA", 0x00, opcode & 0xFF, len(body))
    return header + body + b"\xEF"


def pack_rcsp_data_cmd(sn, xm_opcode, payload):
    """Pack JieLi RCSP DataCmd frame (flags=0x80, opcode=0x01, body=[sn, xm_opcode] + payload)."""
    body = bytes([sn & 0xFF, xm_opcode & 0xFF]) + (payload or b"")
    header = struct.pack(">3sBBH", b"\xFE\xDC\xBA", 0x80, 0x01, len(body))
    return header + body + b"\xEF"


def parse_rcsp_frames(buf):
    """Extract JieLi FE DC BA ... EF frames from RX buffer."""
    frames = []
    i = 0
    while i + 8 <= len(buf):
        if buf[i:i + 3] == b"\xFE\xDC\xBA":
            flags = buf[i + 3]
            opcode = buf[i + 4]
            plen = struct.unpack(">H", buf[i + 5:i + 7])[0]
            end_idx = i + 7 + plen
            if end_idx < len(buf) and buf[end_idx] == 0xEF:
                payload = buf[i + 7:end_idx]
                frames.append({
                    "flags": flags,
                    "is_cmd": bool(flags & 0x80),
                    "has_resp": bool(flags & 0x40),
                    "opcode": f"0x{opcode:02X}",
                    "status": payload[0] if not (flags & 0x80) and len(payload) > 0 else None,
                    "sn": payload[1] if not (flags & 0x80) and len(payload) > 1 else (payload[0] if payload else None),
                    "payload_hex": payload.hex(),
                    "raw_hex": buf[i:end_idx + 1].hex(),
                })
                i = end_idx + 1
                continue
        i += 1
    return frames


class JieLiBleDialUploader:
    """Direct BFM Server Bleak JieLi RCSP (AE00) + Veepoo F008 Dial Uploader (Zero Cell BLE)."""

    def __init__(self, target_mac=None, target_name="vee"):
        self.target_mac = (target_mac or "").upper().strip()
        self.target_name = (target_name or "vee").lower()
        self.trace = []
        self.ae_rx_chunks = []
        self.vp_rx_packets = []
        self._sn = 0
        self._rcsp_authed = False
        self._stream_buf = bytearray()
        self._auth_q = asyncio.Queue()
        self._frame_q = asyncio.Queue()

    def _log(self, msg):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        self.trace.append(line)
        print(f"[JieLi-Server] {line}")

    def _next_sn(self):
        self._sn = (self._sn + 1) & 0xFF
        if self._sn == 0:
            self._sn = 1
        return self._sn

    def _encode_fat_name(self, name: str) -> bytes:
        """Encode file name per LargeFileTransferGetNameCmd (ASCII 8.3 short or \\U + UTF-16LE)."""
        clean = "".join(c for c in name if ord(c) >= 0x20 and c not in '/:<>"\\')
        stem, dot, ext = clean.partition(".")
        if len(stem) < 9 and len((dot + ext) if dot else "") < 5:
            return clean.encode("ascii", errors="replace") + b"\x00\x00"
        return b"\\U" + clean.encode("utf-16le") + b"\x00\x00"

    async def _rcsp_cmd(self, client, opcode: int, payload: bytes = b"", timeout: float = 4.0):
        sn = self._next_sn()
        pkt = pack_rcsp_packet(opcode, payload, sn=sn, is_cmd=True, has_resp=True)
        await client.write_gatt_char(JL_TX_UUID, pkt, response=False)
        deadline = time.time() + timeout
        while time.time() < deadline:
            rem = max(0.05, deadline - time.time())
            try:
                flags, op, pl = await asyncio.wait_for(self._frame_q.get(), timeout=rem)
            except asyncio.TimeoutError:
                break
            if (flags & 0x80) == 0 and op == (opcode & 0xFF) and len(pl) >= 2 and pl[1] == sn:
                return pl[0], pl[2:]
        raise TimeoutError(f"RCSP opcode 0x{opcode:02X} sn={sn} timed out")

    async def _perform_rcsp_auth(self, client) -> bool:
        reset_cmd = bytes.fromhex("FEDCBAC00600020001EF")
        self._log(f"TX AE01 RcspAuth Reset: {reset_cmd.hex(' ')}")
        await client.write_gatt_char(JL_TX_UUID, reset_cmd, response=False)
        await asyncio.sleep(0.45)

        my_rand = b"\x00" + os.urandom(16)
        expected = jl_rcsp_encrypt_auth(my_rand)
        self._log(f"TX AE01 RcspAuth Challenge: {my_rand.hex(' ')}")
        await client.write_gatt_char(JL_TX_UUID, my_rand, response=False)

        deadline = time.time() + 6.0
        while time.time() < deadline:
            try:
                pkt = await asyncio.wait_for(self._auth_q.get(), timeout=max(0.1, deadline - time.time()))
            except asyncio.TimeoutError:
                break
            self._log(f"RX AE02 Auth: {pkt.hex(' ')}")
            if len(pkt) == 17 and pkt[0] == 0x01:
                if pkt != expected:
                    raise RuntimeError("RcspAuth device response mismatch (watch rejected key)")
                await client.write_gatt_char(JL_TX_UUID, b"\x02pass", response=False)
            elif len(pkt) == 17 and pkt[0] == 0x00:
                reply = jl_rcsp_encrypt_auth(pkt)
                await client.write_gatt_char(JL_TX_UUID, reply, response=False)
            elif pkt == b"\x02pass":
                self._rcsp_authed = True
                self._log("RCSP AUTH PASSED 100%")
                return True
        return False

    async def _rcsp_transfer_file(self, client, remote_name: str, file_bytes: bytes):
        """Transfer a file to JieLi RcspWatch flash using 0x1A/0x21/0x27/0x1B/0x20/0x1D/0x01/0x1C."""
        remote_path = "/" + remote_name.lstrip("/")
        size = len(file_bytes)
        file_crc = jl_crc16(file_bytes)
        mtu_raw = getattr(client, "mtu_size", 247) or 247
        self._log(f"Starting RCSP transfer {remote_path} ({size} B, crc=0x{file_crc:04X}, gatt_mtu={mtu_raw})...")

        # 1. InsertNewFileStart (0x1A op=2 flag=1); delete & retry once if existing
        st, pl = await self._rcsp_cmd(client, 0x1A, struct.pack(">BBI", 2, 1, size) + remote_path.encode("ascii"))
        if st != 0 or (len(pl) > 0 and pl[0] != 0):
            await self._rcsp_cmd(client, 0x1A, b"\x05\x01" + remote_path.encode("ascii"))
            await self._rcsp_cmd(client, 0x1A, b"\x05\x00")
            st, pl = await self._rcsp_cmd(client, 0x1A, struct.pack(">BBI", 2, 1, size) + remote_path.encode("ascii"))
            if st != 0 or (len(pl) > 0 and pl[0] != 0):
                raise RuntimeError(f"InsertNewFileStart({remote_path}) failed: status={st} data={pl.hex(' ')}")

        # 2. NotifyPrepareEnv (0x21 env=0)
        st, _ = await self._rcsp_cmd(client, 0x21, b"\x00")
        if st != 0:
            raise RuntimeError(f"NotifyPrepareEnv failed: status={st}")

        # 3. DeviceExtendParam (0x27 op=0 dev=3 hasCrc16=1)
        st, pl = await self._rcsp_cmd(client, 0x27, struct.pack(">BIB", 0, 3, 1))
        use_chunk_crc = (st == 0 and len(pl) >= 2 and pl[1] == 1)

        # 4. StartLargeFileTransfer (0x1B size + crc16 + temp hash name)
        tmp_name = f"{zlib.crc32(remote_name.encode('ascii')) & 0xFFFFFFFF:08x}.tmp\x00".encode("ascii")
        st, pl = await self._rcsp_cmd(client, 0x1B, struct.pack(">IH", size, file_crc) + tmp_name)
        if st != 0 or len(pl) < 2:
            raise RuntimeError(f"StartLargeFileTransfer failed: status={st} data={pl.hex(' ')}")
        dev_mtu = struct.unpack(">H", pl[:2])[0]
        if dev_mtu <= 0:
            raise RuntimeError(f"Invalid device transferMtu={dev_mtu}")
        chunk_mtu = max(16, dev_mtu)
        att_slice = max(20, min(180, (mtu_raw - 3) if mtu_raw > 23 else 180))
        self._log(f"0x1B ready: dev_mtu={dev_mtu}, chunk_mtu={chunk_mtu}, att_slice={att_slice}, chunk_crc={use_chunk_crc}")

        # 5. Drive pull loop (0x20 GetName, 0x1D LargeFileTransferOp -> 0x01 DataCmd, 0x1C Stop)
        last_pct = -1
        deadline = time.time() + 90.0
        while time.time() < deadline:
            flags, op, pl = await asyncio.wait_for(self._frame_q.get(), timeout=12.0)
            if (flags & 0x80) == 0:
                continue
            req_sn = pl[0] if len(pl) > 0 else 0
            if op == 0x20:  # LargeFileTransferGetNameCmd
                name_bytes = self._encode_fat_name(remote_name)
                await client.write_gatt_char(JL_TX_UUID, pack_rcsp_response(0x20, 0, req_sn, name_bytes), response=False)
                self._log(f"Sent GetName({remote_name}) -> {name_bytes.hex(' ')}")
            elif op == 0x1D:  # LargeFileTransferOpCmd
                if len(pl) < 8:
                    raise RuntimeError(f"Malformed 0x1D payload: {pl.hex(' ')}")
                _, buf_sz, offset = struct.unpack(">BHI", pl[1:8])
                window = file_bytes[offset:offset + buf_sz]
                seq = 0
                pos = 0
                while pos < len(window):
                    sub = window[pos:pos + chunk_mtu]
                    if use_chunk_crc:
                        dbody = bytes([seq & 0xFF]) + struct.pack(">H", jl_crc16(sub)) + sub
                    else:
                        dbody = bytes([seq & 0xFF]) + sub
                    pkt = pack_rcsp_data_cmd(self._next_sn(), 0x1D, dbody)
                    for gatt_off in range(0, len(pkt), att_slice):
                        await client.write_gatt_char(JL_TX_UUID, pkt[gatt_off:gatt_off + att_slice], response=False)
                        if len(pkt) > att_slice:
                            await asyncio.sleep(0.005)
                    await asyncio.sleep(0.015)
                    seq += 1
                    pos += len(sub)
                pct = min(100, int(((offset + len(window)) * 100) / max(1, size)))
                if pct >= last_pct + 25 or pct == 100:
                    last_pct = pct
                    self._log(f"  {remote_path}: {pct}% ({offset + len(window)}/{size} B)")
            elif op == 0x1C:  # StopLargeFileTransferCmd
                reason = pl[1] if len(pl) > 1 else 0
                await client.write_gatt_char(JL_TX_UUID, pack_rcsp_response(0x1C, 0, req_sn), response=False)
                if reason != 0:
                    raise RuntimeError(f"Watch aborted StopLargeFileTransfer reason={reason}")
                self._log(f"Transfer completed {remote_path} ({size} B)")
                break
            elif op == 0x1E:  # CancelLargeFileTransferCmd
                await client.write_gatt_char(JL_TX_UUID, pack_rcsp_response(0x1E, 0, req_sn), response=False)
                raise RuntimeError("Watch cancelled large file transfer (0x1E)")
        else:
            raise TimeoutError(f"Timed out transferring {remote_path}")

        # WatchProgressHandler.java L110-114: RcspWatch (system=1) completes on 0x1C without InsertNewFileEnd (0x1A op=2,0).
        await asyncio.sleep(0.15)

    async def probe_and_test_upload(self, mode="probe", dial_name=None, big_png_path=None, thumb_png_path=None, widget_cfg=None):
        """Direct BFM Server BLE upload to Veepoo/JieLi watch over 0000AE00 RCSP + F008."""
        if not BLEAK_OK:
            return {"ok": False, "transport": "pc_rcsp", "error": "Bleak not installed", "trace": self.trace}

        self._log(f"Scanning BLE (6s) for target mac={self.target_mac or 'ANY'} mode={mode}...")
        devices = await BleakScanner.discover(timeout=6.0, return_adv=True)
        found_watches = []
        chosen = None
        for dev, adv in devices.values():
            dname = (dev.name or "").lower()
            dmac = (dev.address or "").upper()
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            mfg = adv.manufacturer_data or {}
            is_vp = (
                any(k in dname for k in ("vee", "fitaos", "h8", "vx01", "vx001"))
                or any("f0080001" in u or "fee7" in u or "ae00" in u for u in uuids)
                or (63736 in mfg)
                or (self.target_mac and dmac == self.target_mac)
            )
            if is_vp:
                found_watches.append(f"{dev.name or 'Unknown'} ({dmac})")
                if self.target_mac:
                    if dmac == self.target_mac:
                        chosen = dev
                        break
                elif chosen is None:
                    chosen = dev

        if not chosen:
            msg = (
                f"Target watch {self.target_mac} not found in BLE scan (found: {found_watches or 'none'}). "
                f"Ensure target watch is disconnected from Beta (:8899)/phone and powered on, or choose an advertising watch in the dropdown."
                if self.target_mac else
                "No Veepoo/JieLi watch found in BLE scan (ensure watch is powered on and disconnected from Beta/phone)."
            )
            self._log(f"SCAN MISS: {msg}")
            return {"ok": False, "transport": "pc_rcsp", "stage": "SCAN", "found_watches": found_watches, "error": msg, "trace": self.trace}

        self._log(f"Connecting to target watch: {chosen.name} ({chosen.address})")
        try:
            async with BleakClient(chosen.address, timeout=16.0) as client:
                svc_map = {s.uuid.lower(): [c.uuid.lower() for c in s.characteristics] for s in client.services}
                has_ae00 = JL_SVC_UUID in svc_map
                has_f008 = VEEPOO_SVC_UUID in svc_map
                self._log(f"Services ({len(svc_map)}): has_AE00={has_ae00}, has_F008={has_f008}, MTU={getattr(client, 'mtu_size', '?')}")
                if not has_ae00:
                    return {"ok": False, "transport": "pc_rcsp", "stage": "SERVICES", "error": "Watch lacks JieLi 0000AE00 RCSP service", "trace": self.trace}

                def on_vp_rx(_sender, data):
                    self.vp_rx_packets.append(bytes(data))

                def on_ae_rx(_sender, data):
                    chunk = bytes(data)
                    self.ae_rx_chunks.append(chunk)
                    if not self._rcsp_authed:
                        self._auth_q.put_nowait(chunk)
                        return
                    self._stream_buf.extend(chunk)
                    while len(self._stream_buf) >= 8:
                        idx = self._stream_buf.find(b"\xFE\xDC\xBA")
                        if idx == -1:
                            if len(self._stream_buf) > 2:
                                del self._stream_buf[:-2]
                            break
                        if idx > 0:
                            del self._stream_buf[:idx]
                        if len(self._stream_buf) < 8:
                            break
                        flags = self._stream_buf[3]
                        op = self._stream_buf[4]
                        plen = struct.unpack(">H", self._stream_buf[5:7])[0]
                        total_len = 8 + plen
                        if len(self._stream_buf) < total_len:
                            break
                        if self._stream_buf[total_len - 1] == 0xEF:
                            pl = bytes(self._stream_buf[7:total_len - 1])
                            self._frame_q.put_nowait((flags, op, pl))
                            del self._stream_buf[:total_len]
                        else:
                            del self._stream_buf[:3]

                if has_f008:
                    await client.start_notify(VEEPOO_RX_UUID, on_vp_rx)
                await client.start_notify(JL_RX_UUID, on_ae_rx)

                # Step 1: Perform full pure-Python JieLi RcspAuth
                if not await self._perform_rcsp_auth(client):
                    return {"ok": False, "transport": "pc_rcsp", "stage": "RCSP_AUTH", "error": "JieLi RcspAuth handshake timed out", "trace": self.trace}

                # Step 2: Query External Flash Geometry (0xD6) & Scan Dial Slots (0x1A)
                st_d6, d6 = await self._rcsp_cmd(client, 0xD6)
                if st_d6 != 0 or len(d6) < 18:
                    return {"ok": False, "transport": "pc_rcsp", "stage": "EXT_FLASH_MSG", "error": f"0xD6 failed st={st_d6}", "trace": self.trace}
                flash_sz, fat_sz, fs_sys, sys_st, watch_ver, blk_sz, clus, mv_len = struct.unpack(">IIBBHHHH", d6[:18])
                match_vers = d6[18:18 + mv_len].decode("utf-8", errors="replace")
                rest = d6[18 + mv_len:]
                recv_mtu, scr_w, scr_h = struct.unpack(">HHH", rest[:6]) if len(rest) >= 6 else (256, BIG_W, BIG_H)
                if scr_w <= 0 or scr_h <= 0:
                    scr_w, scr_h = BIG_W, BIG_H
                flash_info = {
                    "flashSize": flash_sz, "system": fs_sys, "sysStatus": sys_st,
                    "blockSize": blk_sz, "cluster": clus, "matchVersions": match_vers,
                    "receiveMtu": recv_mtu, "screen": f"{scr_w}x{scr_h}",
                }
                self._log(f"0xD6 Geometry: {json.dumps(flash_info)}")
                if fs_sys != 1:
                    return {
                        "ok": False, "transport": "pc_rcsp", "stage": "FATFS_RAW_REQUIRED",
                        "flash_msg": flash_info,
                        "error": f"Watch reports system={fs_sys} (raw FatFsWrite required rather than RcspWatch system=1)",
                        "trace": self.trace,
                    }

                _, cur_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x00")
                cur_watch = cur_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(cur_pl) > 1 else ""
                pic_dial_path = None
                service_dial_path = None
                system_dial_count = 0
                slot_paths = [f"/WATCH{i:03d}" for i in range(8)]
                if cur_watch and cur_watch not in slot_paths:
                    slot_paths.append(cur_watch)
                occupied_slots = set()
                for sp in slot_paths:
                    try:
                        st_v, vpl = await self._rcsp_cmd(client, 0x1A, b"\x03\x03" + sp.encode("ascii"), timeout=1.5)
                        if st_v == 0 and len(vpl) >= 2 and vpl[0] == 0:
                            uuid_txt = vpl[1:].decode("utf-8", errors="replace").strip("\x00 ")
                            occupied_slots.add(sp)
                            self._log(f"  Slot {sp}: {uuid_txt}")
                            if "00000000-0000-0000-0000-000000000000" in uuid_txt:
                                system_dial_count += 1
                            elif "11111111-1111-1111-1111-111111111111" in uuid_txt:
                                pic_dial_path = sp
                            elif "22222222-2222-2222-2222-222222222222" in uuid_txt:
                                service_dial_path = sp
                    except TimeoutError:
                        continue
                if system_dial_count == 0:
                    system_dial_count = 5

                if mode == "probe":
                    return {
                        "ok": True, "stage": "PROBE", "transport": "pc_rcsp",
                        "device": f"{chosen.name} ({chosen.address})",
                        "flash_msg": flash_info, "cur_watch": cur_watch,
                        "pic_dial_path": pic_dial_path, "service_dial_path": service_dial_path,
                        "system_dial_count": system_dial_count,
                        "trace": self.trace,
                    }

                if mode == "upload_custom":
                    manifest = _load_manifest()
                    entry = next((m for m in manifest if m.get("id") == dial_name), None)
                    src_big = big_png_path or (os.path.join(CUSTOM_DIR, entry["big_file"]) if entry else os.path.join(CUSTOM_DIR, f"{dial_name}_bgp_w001.png"))
                    if not os.path.exists(src_big):
                        return {"ok": False, "transport": "pc_rcsp", "stage": "FILE", "error": f"Custom dial image not found: {src_big}", "trace": self.trace}
                    sw, sh, srgba = decode_png_rgba(open(src_big, "rb").read())
                    big_rgba = resize_rgba(sw, sh, srgba, scr_w, scr_h)
                    tw, th = (THUMB_W, THUMB_H) if (scr_w, scr_h) == (BIG_W, BIG_H) else (max(64, int(scr_w * 0.70) & ~1), max(64, int(scr_h * 0.70) & ~1))
                    small_rgba = resize_rgba(scr_w, scr_h, big_rgba, tw, th)

                    res_small = encode_br28_bmp_to_res(small_rgba, tw, th)
                    res_big = encode_br28_bmp_to_res(big_rgba, scr_w, scr_h)
                    self._log(f"Encoded br28_bmp_to_res: BGP_W000({tw}x{th})={len(res_small)} B, BGP_W001({scr_w}x{scr_h})={len(res_big)} B")

                    if pic_dial_path:
                        st_sw, sw_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x01" + pic_dial_path.encode("ascii"))
                        self._log(f"Switch active face to photo slot {pic_dial_path}: st={st_sw} data={sw_pl.hex(' ')}")

                    await self._rcsp_transfer_file(client, "BGP_W000", res_small)
                    st_e0, pl_e0 = await self._rcsp_cmd(client, 0x1A, b"\x03\x04/BGP_W000")
                    self._log(f"Enable /BGP_W000 st={st_e0} data={pl_e0.hex(' ')}")
                    await asyncio.sleep(0.2)

                    await self._rcsp_transfer_file(client, "BGP_W001", res_big)
                    await asyncio.sleep(0.15)
                    st_e1, pl_e1 = await self._rcsp_cmd(client, 0x1A, b"\x03\x04/BGP_W001")
                    self._log(f"Enable /BGP_W001 st={st_e1} data={pl_e1.hex(' ')}")

                    if pic_dial_path:
                        await asyncio.sleep(0.2)
                        st_sw2, sw_pl2 = await self._rcsp_cmd(client, 0x1A, b"\x03\x01" + pic_dial_path.encode("ascii"))
                        self._log(f"Post-enable switch {pic_dial_path}: st={st_sw2} data={sw_pl2.hex(' ')}")
                        _, post_cur_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x00")
                        post_cur = post_cur_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(post_cur_pl) > 1 else ""
                        _, bg_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x05" + pic_dial_path.encode("ascii"))
                        bg_info = bg_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(bg_pl) > 1 else bg_pl.hex(" ")
                        self._log(f"Verify post-flash: cur_watch={post_cur!r}, custom_bg={bg_info!r}")

                    if has_f008:
                        eff_cfg = widget_cfg or (entry.get("widget_cfg") if entry else None) or {"time_pos": 1, "up_widget": 0, "down_widget": 0, "color_rgb888": 0xFFFFFF}
                        layout_pkt = build_veepoo_custom_ui_cmd(
                            time_pos=eff_cfg.get("time_pos", 1),
                            up_widget=eff_cfg.get("up_widget", 0),
                            down_widget=eff_cfg.get("down_widget", 0),
                            color_rgb888=eff_cfg.get("color_rgb888", 0xFFFFFF),
                            is_default=False,
                        )
                        await client.write_gatt_char(VEEPOO_TX_UUID, layout_pkt, response=False)
                        self._log(f"F008 TX 0x50 setCustomWacthUi: {layout_pkt.hex(' ')}")
                        await asyncio.sleep(0.15)
                        c7_set = bytes([0xC7, 0x01, system_dial_count & 0xFF, 0x02]) + bytes(16)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_set, response=False)
                        self._log(f"F008 TX 0xC7 settingScreenStyle(CUSTOM slot={system_dial_count}): {c7_set.hex(' ')}")
                        await asyncio.sleep(0.25)
                        c7_read = bytes([0xC7, 0x02]) + bytes(18)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_read, response=False)
                        self._log("F008 TX 0xC7 0x02 readScreenStyle")

                    return {
                        "ok": True, "stage": "FLASHED", "transport": "pc_rcsp",
                        "device": f"{chosen.name} ({chosen.address})",
                        "dial_id": dial_name, "pic_dial_path": pic_dial_path,
                        "screen": f"{scr_w}x{scr_h}", "bgp_w000_bytes": len(res_small), "bgp_w001_bytes": len(res_big),
                        "trace": self.trace,
                    }

                if mode in ("upload_cloud", "upload_custom_watch"):
                    if mode == "upload_custom_watch":
                        manifest = _load_manifest()
                        entry = next((m for m in manifest if m.get("id") == dial_name), None)
                        src_big = big_png_path or (os.path.join(CUSTOM_DIR, entry["big_file"]) if entry else os.path.join(CUSTOM_DIR, f"{dial_name}_bgp_w001.png"))
                        if not os.path.exists(src_big):
                            return {"ok": False, "transport": "pc_rcsp", "stage": "FILE", "error": f"Custom dial image not found: {src_big}", "trace": self.trace}
                        sw, sh, srgba = decode_png_rgba(open(src_big, "rb").read())
                        big_rgba = resize_rgba(sw, sh, srgba, scr_w, scr_h)
                        tw, th = (THUMB_W, THUMB_H) if (scr_w, scr_h) == (BIG_W, BIG_H) else (max(64, int(scr_w * 0.70) & ~1), max(64, int(scr_h * 0.70) & ~1))
                        small_rgba = resize_rgba(scr_w, scr_h, big_rgba, tw, th)
                        eff_layout = (entry.get("layout_mode") if entry else None) or "bfm1_digital"
                        watch_bytes = build_bfm_watch_binary(big_rgba, small_rgba, scr_w, scr_h, layout_mode=eff_layout)
                        remote_name = "WATCH129"
                        self._log(f"Compiled Slot 6 /WATCH129 ({eff_layout}, {len(watch_bytes)} B)")
                    else:
                        watch_path = os.path.join(CLOUD_DIR, f"{dial_name}.watch")
                        if not os.path.exists(watch_path):
                            dl_info = ensure_cloud_dial_downloaded(dial_name)
                            watch_path = dl_info["watch_path"] if isinstance(dl_info, dict) else dl_info
                        watch_bytes = open(watch_path, "rb").read()
                        if service_dial_path:
                            fallback_name = os.path.basename(service_dial_path).upper()
                        else:
                            free_idx = next((i for i in range(6, 100) if f"/WATCH{i:03d}" not in occupied_slots), 9)
                            fallback_name = f"WATCH{free_idx:03d}"
                        remote_name = extract_watch_container_stem(watch_bytes, fallback=fallback_name)
                    await self._rcsp_transfer_file(client, remote_name, watch_bytes)
                    await asyncio.sleep(0.2)
                    st_act, act_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x01/" + remote_name.encode("ascii"))
                    self._log(f"Activated /{remote_name}: st={st_act} data={act_pl.hex(' ')}")
                    _, post_cur_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x00")
                    post_cur = post_cur_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(post_cur_pl) > 1 else ""
                    self._log(f"Verify post-flash cur_watch={post_cur!r}")
                    if has_f008:
                        srv_slot = (system_dial_count + 1) & 0xFF
                        c7_set = bytes([0xC7, 0x01, srv_slot, 0x01]) + bytes(16)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_set, response=False)
                        self._log(f"F008 TX 0xC7 settingScreenStyle(SERVER slot={srv_slot}): {c7_set.hex(' ')}")
                        await asyncio.sleep(0.25)
                        c7_read = bytes([0xC7, 0x02]) + bytes(18)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_read, response=False)
                        self._log("F008 TX 0xC7 0x02 readScreenStyle")
                    return {
                        "ok": True, "stage": "FLASHED", "transport": "pc_rcsp",
                        "device": f"{chosen.name} ({chosen.address})",
                        "dial_id": dial_name, "remote_path": f"/{remote_name}", "bytes": len(watch_bytes),
                        "trace": self.trace,
                    }

                return {"ok": False, "transport": "pc_rcsp", "error": f"Unknown mode={mode}", "trace": self.trace}
        except Exception as e:
            self._log(f"BLE Upload Error: {e}")
            return {"ok": False, "transport": "pc_rcsp", "error": str(e), "trace": self.trace}
```

#### Complete Server API Dial Routes (`D:\veepoo\Charlie\w11_htm_app\charlie_core.py` L610–L950)

```python
# ---------------------------------------------------------------------------
def handle_charlie_get(handler, clean_path, qs, db_lock):
    """Handle Charlie-exclusive GET endpoints. Returns True if handled, False otherwise."""
    if clean_path == "/api/dials/library":
        handler.send_json_response(jde.get_full_library())
        return True

    if clean_path.startswith("/api/dials/file/"):
        parts = clean_path[len("/api/dials/file/"):].split("/", 1)
        if len(parts) == 2:
            kind, fname = parts[0], os.path.basename(parts[1])
            dir_map = {
                "cloud": jde.CLOUD_DIR,
                "custom": jde.CUSTOM_DIR,
                "thumb": jde.THUMB_DIR,
                "rgb565": jde.JL_OUT_DIR,
            }
            target_dir = dir_map.get(kind)
            if target_dir:
                fp = os.path.join(target_dir, fname)
                if os.path.exists(fp) and os.path.isfile(fp):
                    ctype = "image/png" if fname.endswith(".png") else ("image/bmp" if fname.endswith(".bmp") else "application/octet-stream")
                    data = open(fp, "rb").read()
                    handler.send_response(200)
                    handler.send_header("Content-Type", ctype)
                    handler.send_header("Access-Control-Allow-Origin", "*")
                    handler.send_header("Content-Length", str(len(data)))
                    handler.end_headers()
                    handler.wfile.write(data)
                    return True
        handler.send_json_response({"error": "Dial file not found"}, 404)
        return True

    if clean_path == "/api/dials/rom_dump_status":
        dump_dir = os.path.join(jde.DIALS_ROOT, "vee_rom_dump")
        report_path = os.path.join(dump_dir, "comparison_report.json")
        if os.path.exists(report_path):
            try:
                handler.send_json_response(json.load(open(report_path, "r", encoding="utf-8")))
            except Exception as e:
                print(f"[MIL-SPEC HANDLED FAULT] rom_dump_status: {e}")
                handler.send_json_response({"ok": False, "dials": [], "error": str(e)})
        else:
            handler.send_json_response({"ok": True, "dials": []})
        return True

    if clean_path == "/api/family/profiles":
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            profs = [dict(r) for r in conn.execute("SELECT * FROM user_profiles ORDER BY user_uid").fetchall()]
            watches = [dict(r) for r in conn.execute("SELECT * FROM registered_watches ORDER BY watch_id").fetchall()]
            cells = [dict(r) for r in conn.execute("SELECT cell_id, user_uid, user_callsign, linked_watch_mac, phone_name, status, last_docked_at FROM registered_cells ORDER BY cell_id").fetchall()]
            conn.close()
        handler.send_json_response({"profiles": profs, "watches": watches, "cells": cells})
        return True

    if clean_path == "/api/watches":
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            watches = [dict(r) for r in conn.execute("SELECT * FROM registered_watches ORDER BY watch_id").fetchall()]
            conn.close()
        handler.send_json_response({"watches": watches})
        return True

    if clean_path == "/api/workouts":
        uid = qs.get("user_uid", [None])[0]
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            if uid:
                sess = [dict(r) for r in conn.execute("SELECT * FROM workout_sessions WHERE user_uid=? ORDER BY start_time DESC LIMIT 30", (uid,)).fetchall()]
            else:
                sess = [dict(r) for r in conn.execute("SELECT * FROM workout_sessions ORDER BY start_time DESC LIMIT 30").fetchall()]
            for s in sess:
                s["samples"] = [dict(x) for x in conn.execute("SELECT * FROM workout_samples WHERE session_id=? ORDER BY minute_idx ASC", (s["id"],)).fetchall()]
            conn.close()
        handler.send_json_response({"sessions": sess})
        return True

    return False


def handle_charlie_post(handler, clean_path, payload, db_lock):
    """Handle Charlie-exclusive POST endpoints. Returns True if handled, False otherwise."""
    if clean_path == "/api/dials/cloud/sync":
        res = jde.sync_cloud_catalog(
            dial_shape=int(payload.get("dial_shape", 50)),
            bin_protocol=int(payload.get("bin_protocol", 2)),
            max_length=int(payload.get("max_length", 600960)),
            device_number=str(payload.get("device_number", "5010")),
            device_version=str(payload.get("device_version", "00.16.16")),
        )
        handler.send_json_response(res)
        return True

    if clean_path == "/api/dials/custom/save":
        try:
            entry = jde.save_custom_dial(
                title=payload.get("title") or payload.get("name") or "Custom Dial",
                big_png_b64=payload.get("big_png_base64", ""),
                thumb_png_b64=payload.get("thumb_png_base64"),
                widget_cfg=payload.get("widget_cfg"),
                glucose_mgdl=payload.get("glucose_mgdl"),
                user_uid=payload.get("user_uid", "USR-9482-01"),
                collection_code=payload.get("collection_code"),
                layout_mode=payload.get("layout_mode", "bfm1_digital"),
                theme=payload.get("theme", "clinical_dark"),
                slot_target=payload.get("slot_target", "slot6"),
                upsert_id=payload.get("upsert_id"),
            )
            handler.send_json_response({"ok": True, "dial": entry})
        except Exception as e:
            handler.send_json_response({"ok": False, "error": str(e)}, 400)
        return True

    if clean_path == "/api/dials/custom/delete":
        dial_id = payload.get("id", "")
        ok = jde.delete_custom_dial(dial_id)
        handler.send_json_response({"ok": ok, "deleted_id": dial_id})
        return True

    if clean_path == "/api/dials/upload":
        transport = payload.get("transport", "pc_rcsp")
        dial_kind = payload.get("dial_kind", "custom")
        dial_id = payload.get("dial_id", "")
        watch_mac = payload.get("watch_mac", "8B:DE:40:83:F6:16")
        widget_cfg = payload.get("widget_cfg") or {}

        if transport != "pc_rcsp":
            handler.send_json_response({"ok": False, "error": "BFM Server direct BLE (pc_rcsp) only; Cell watch-face upload is disabled."}, 400)
            return True

        if dial_kind == "cloud" and dial_id:
            try:
                jde.ensure_cloud_dial_downloaded(dial_id)
            except Exception as e:
                handler.send_json_response({"ok": False, "error": f"Cloud dial download error: {e}"}, 400)
                return True
        uploader = jde.JieLiBleDialUploader(target_mac=watch_mac)
        upload_mode = "upload_cloud" if dial_kind == "cloud" else ("upload_custom_watch" if dial_kind == "custom_watch" else "upload_custom")
        res = asyncio.run(uploader.probe_and_test_upload(
            mode=upload_mode,
            dial_name=dial_id,
            widget_cfg=widget_cfg,
        ))
        now_iso = datetime.datetime.now().isoformat()
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                INSERT INTO dial_upload_tasks (transport, dial_kind, dial_id, watch_mac, status, result_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, ("pc_rcsp", dial_kind, dial_id, watch_mac, "FLASHED" if res.get("ok") else "FAILED", json.dumps(res), now_iso, now_iso))
            conn.commit()
            conn.close()
        handler.send_json_response(res)
        return True

    if clean_path == "/api/dials/rcsp_auth_encrypt":
        raw_hex = (payload.get("rand17_hex") or "").strip()
        try:
            raw = bytes.fromhex(raw_hex)
            if len(raw) != 17 or raw[0] != 0x00:
                raise ValueError(f"Expected 17-byte 0x00+rand16 hex, got len={len(raw)}")
            enc = jde.jl_rcsp_encrypt_auth(raw)
            handler.send_json_response({"ok": True, "enc17_hex": enc.hex()})
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] /api/dials/rcsp_auth_encrypt: {e}")
            handler.send_json_response({"ok": False, "error": str(e)}, status=400)
        return True

    if clean_path == "/api/dials/prepare_payload":
        dial_kind = (payload.get("dial_kind") or "cloud").strip()
        dial_id = (payload.get("dial_id") or "").strip()
        screen_w = max(64, int(payload.get("screen_w") or jde.BIG_W))
        screen_h = max(64, int(payload.get("screen_h") or jde.BIG_H))
        try:
            files = []
            widget_cfg = None
            if dial_kind in ("custom", "custom_watch"):
                manifest = jde._load_manifest()
                entry = next((d for d in manifest if d.get("id") == dial_id), None)
                eff_layout = (payload.get("layout_mode") or (entry.get("layout_mode") if entry else None) or "bfm1_digital")
                widget_cfg = (entry.get("widget_cfg") if entry else None) or {
                    "time_pos": 1,
                    "up_widget": 0,
                    "down_widget": 0,
                    "color_rgb888": 0xFFFFFF,
                }
                big_path = os.path.join(jde.CUSTOM_DIR, entry["big_file"]) if (entry and entry.get("big_file")) else os.path.join(jde.CUSTOM_DIR, f"{dial_id}_bgp_w001.png")
                if not os.path.exists(big_path):
                    raise FileNotFoundError(f"Custom dial PNG not found: {dial_id}")
                with open(big_path, "rb") as f:
                    png_bytes = f.read()
                sw, sh, srgba = jde.decode_png_rgba(png_bytes)
                rgba_big = jde.resize_rgba(sw, sh, srgba, screen_w, screen_h)
                tw, th = (jde.THUMB_W, jde.THUMB_H) if (screen_w, screen_h) == (jde.BIG_W, jde.BIG_H) else (max(64, int(screen_w * 0.70) & ~1), max(64, int(screen_h * 0.70) & ~1))
                rgba_thumb = jde.resize_rgba(screen_w, screen_h, rgba_big, tw, th)
                if dial_kind == "custom_watch":
                    watch_bytes = jde.build_bfm_watch_binary(rgba_big, rgba_thumb, screen_w, screen_h, layout_mode=eff_layout)
                    files.append({
                        "name": "WATCH129",
                        "b64": base64.b64encode(watch_bytes).decode("ascii"),
                        "size": len(watch_bytes),
                        "crc16": jde.jl_crc16(watch_bytes),
                    })
                    activate_name = "/WATCH129"
                    activate_flag = 1
                else:
                    eff_layout = "slot5_photo"
                    big_res = jde.encode_br28_bmp_to_res(rgba_big, screen_w, screen_h)
                    thumb_res = jde.encode_br28_bmp_to_res(rgba_thumb, tw, th)
                    files.append({
                        "name": "BGP_W000",
                        "b64": base64.b64encode(thumb_res).decode("ascii"),
                        "size": len(thumb_res),
                        "crc16": jde.jl_crc16(thumb_res),
                        "enable_cmd": "/BGP_W000",
                    })
                    files.append({
                        "name": "BGP_W001",
                        "b64": base64.b64encode(big_res).decode("ascii"),
                        "size": len(big_res),
                        "crc16": jde.jl_crc16(big_res),
                        "enable_cmd": "/BGP_W001",
                    })
                    activate_name = "/BGP_W001"
                    activate_flag = 4
            else:
                eff_layout = "cloud_watch"
                watch_path = os.path.join(jde.CLOUD_DIR, f"{dial_id}.watch")
                if not os.path.exists(watch_path):
                    dl_info = jde.ensure_cloud_dial_downloaded(dial_id)
                    watch_path = dl_info.get("watch_path") if isinstance(dl_info, dict) else dl_info
                if not watch_path or not os.path.exists(watch_path):
                    raise FileNotFoundError(f"Cloud dial not found: {dial_id}")
                with open(watch_path, "rb") as f:
                    dial_bytes = f.read()
                canonical_name = jde.extract_watch_container_stem(dial_bytes, fallback="WATCH009")
                files.append({
                    "name": canonical_name,
                    "b64": base64.b64encode(dial_bytes).decode("ascii"),
                    "size": len(dial_bytes),
                    "crc16": jde.jl_crc16(dial_bytes),
                })
                activate_name = f"/{canonical_name}"
                activate_flag = 1
            handler.send_json_response({
                "ok": True,
                "dial_kind": dial_kind,
                "dial_id": dial_id,
                "slot_target": "slot5" if dial_kind == "custom" else "slot6",
                "layout_mode": eff_layout,
                "screen_w": screen_w,
                "screen_h": screen_h,
                "files": files,
                "widget_cfg": widget_cfg,
                "activate_name": activate_name,
                "activate_flag": activate_flag,
            })
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] /api/dials/prepare_payload: {e}")
            handler.send_json_response({"ok": False, "error": str(e)}, status=400)
        return True

    if clean_path == "/api/dials/log_result":
        dial_kind = (payload.get("dial_kind") or "cloud").strip()
        dial_id = (payload.get("dial_id") or "").strip()
        watch_mac = (payload.get("watch_mac") or "WEBBLE_ACTIVE").strip()
        transport = (payload.get("transport") or "webble_rcsp").strip()
        ok_flag = bool(payload.get("ok"))
        now_iso = datetime.datetime.now().isoformat()
        with db_lock:
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                INSERT INTO dial_upload_tasks (transport, dial_kind, dial_id, watch_mac, status, result_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (transport, dial_kind, dial_id, watch_mac, "FLASHED" if ok_flag else "FAILED", json.dumps(payload), now_iso, now_iso))
            conn.commit()
            conn.close()
        handler.send_json_response({"ok": True})
        return True

    if clean_path == "/api/dials/rom_dump_log":
        dump_dir = os.path.join(jde.DIALS_ROOT, "vee_rom_dump")
        os.makedirs(dump_dir, exist_ok=True)
        log_path = os.path.join(dump_dir, "rom_dump_log.txt")
        mode = "w" if payload.get("reset") else "a"
        txt = payload.get("text")
        if txt is None:
            txt = payload.get("line") or ""
        with open(log_path, mode, encoding="utf-8") as fp:
            if txt:
                fp.write(txt.rstrip("\n") + "\n")
        handler.send_json_response({"ok": True, "log_path": log_path})
        return True

    if clean_path == "/api/dials/save_rom_dump":
        import re as _re
        dump_dir = os.path.join(jde.DIALS_ROOT, "vee_rom_dump")
        os.makedirs(dump_dir, exist_ok=True)
        watch_name = (payload.get("watch_name") or "Vee").strip()
        watch_mac = (payload.get("watch_mac") or "").strip()
        flash_info = payload.get("flash_info") or {}
        directory = payload.get("directory") or []
        in_files = payload.get("files") or []

        def _parse_container_summary(raw_bytes):
            entries = []
            if len(raw_bytes) >= 16 and raw_bytes[12:16] == b"\x03\xff\x00\x00":
                for off in range(0x20, min(len(raw_bytes) - 32, 0x400), 32):
                    _, f_off, f_sz, flags, _ = struct.unpack_from("<IIIHH", raw_bytes, off)
                    raw_nm = raw_bytes[off + 16:off + 32]
                    if all(b == 0xFF for b in raw_nm) or flags == 0xFFFF:
                        break
                    nm = raw_nm.split(b"\x00", 1)[0].split(b"\xff", 1)[0].decode("ascii", errors="replace")
                    if nm and all(0x20 <= ord(c) < 0x7F for c in nm):
                        entries.append({"name": nm, "offset": f_off, "size": f_sz, "flags": hex(flags)})
            ru30_list = []
            for m in _re.finditer(b"RU30", raw_bytes):
                o = m.start()
                if o + 0x50 <= len(raw_bytes):
                    hdr = raw_bytes[o:o + 0x50]
                    w, h = struct.unpack_from("<HH", hdr, 0x44)
                    ru30_list.append({"offset": o, "width": w, "height": h, "hdr_hex": hdr.hex(" ")})
                if len(ru30_list) >= 3:
                    break
            return entries, ru30_list

        dials_report = []
        saved_count = 0
        for item in in_files:
            raw_name = (item.get("name") or "").strip()
            safe_name = "".join(c for c in raw_name if c.isalnum() or c in ("_", "-")) or "UNKNOWN"
            b64_data = item.get("b64") or ""
            raw = base64.b64decode(b64_data) if b64_data else b""
            if len(raw) == 0:
                continue
            ext = ".watch" if safe_name.upper().startswith("WATCH") else ".bin"
            out_path = os.path.join(dump_dir, f"{safe_name}{ext}")
```

#### Complete WebBLE RCSP Flasher, ROM Dumper & Chronometer JS Engine (`D:\veepoo\Charlie\w11_htm_app\index.html` L29950–L31180)

```javascript
        return out;
      }
      const out = new Uint8Array(2 + clean.length * 2 + 2);
      out[0] = 0x5c; out[1] = 0x55; // \U
      for (let i = 0; i < clean.length; i++) {
        const code = clean.charCodeAt(i);
        out[2 + i * 2] = code & 0xff;
        out[2 + i * 2 + 1] = (code >> 8) & 0xff;
      }
      return out;
    }

    function packRcspPacket(opcode, paramBytes = new Uint8Array(0), sn = 1, isCmd = true, hasResp = true) {
      const flags = (isCmd ? 0x80 : 0x00) | (hasResp ? 0x40 : 0x00);
      const p = paramBytes || new Uint8Array(0);
      const bodyLen = 1 + p.length;
      const out = new Uint8Array(8 + p.length + 1);
      out[0] = 0xfe; out[1] = 0xdc; out[2] = 0xba;
      out[3] = flags; out[4] = opcode & 0xff;
      out[5] = (bodyLen >> 8) & 0xff; out[6] = bodyLen & 0xff;
      out[7] = sn & 0xff;
      out.set(p, 8);
      out[out.length - 1] = 0xef;
      return out;
    }

    function packRcspResponse(opcode, status, sn, paramBytes = new Uint8Array(0)) {
      const p = paramBytes || new Uint8Array(0);
      const bodyLen = 2 + p.length;
      const out = new Uint8Array(9 + p.length + 1);
      out[0] = 0xfe; out[1] = 0xdc; out[2] = 0xba;
      out[3] = 0x00; out[4] = opcode & 0xff;
      out[5] = (bodyLen >> 8) & 0xff; out[6] = bodyLen & 0xff;
      out[7] = status & 0xff; out[8] = sn & 0xff;
      out.set(p, 9);
      out[out.length - 1] = 0xef;
      return out;
    }

    function packRcspDataCmd(sn, xmOpcode, payloadBytes = new Uint8Array(0)) {
      const p = payloadBytes || new Uint8Array(0);
      const bodyLen = 2 + p.length;
      const out = new Uint8Array(9 + p.length + 1);
      out[0] = 0xfe; out[1] = 0xdc; out[2] = 0xba;
      out[3] = 0x80; out[4] = 0x01;
      out[5] = (bodyLen >> 8) & 0xff; out[6] = bodyLen & 0xff;
      out[7] = sn & 0xff; out[8] = xmOpcode & 0xff;
      out.set(p, 9);
      out[out.length - 1] = 0xef;
      return out;
    }

    window._jlRcspState = window._jlRcspState || {
      active: false, authed: false, sn: 0,
      authQ: [], authWaiters: [],
      streamBuf: [], frameQ: [], frameWaiters: [],
      dataQ: [], dataWaiters: []
    };

    function onCharlieJieLiAe02Notify(ev) {
      const st = window._jlRcspState;
      if (!st || !st.active || !ev || !ev.target || !ev.target.value) return;
      const dv = ev.target.value;
      const chunk = new Uint8Array(dv.buffer, dv.byteOffset, dv.byteLength);
      if (!st.authed) {
        const copy = new Uint8Array(chunk);
        if (st.authWaiters.length > 0) st.authWaiters.shift()(copy);
        else st.authQ.push(copy);
        return;
      }
      for (let i = 0; i < chunk.length; i++) st.streamBuf.push(chunk[i]);
      while (st.streamBuf.length >= 8) {
        let idx = -1;
        for (let i = 0; i <= st.streamBuf.length - 3; i++) {
          if (st.streamBuf[i] === 0xfe && st.streamBuf[i + 1] === 0xdc && st.streamBuf[i + 2] === 0xba) {
            idx = i; break;
          }
        }
        if (idx === -1) {
          if (st.streamBuf.length > 2) st.streamBuf.splice(0, st.streamBuf.length - 2);
          break;
        }
        if (idx > 0) st.streamBuf.splice(0, idx);
        if (st.streamBuf.length < 8) break;
        const flags = st.streamBuf[3];
        const op = st.streamBuf[4];
        const plen = (st.streamBuf[5] << 8) | st.streamBuf[6];
        const totalLen = 8 + plen;
        if (st.streamBuf.length < totalLen) break;
        if (st.streamBuf[totalLen - 1] === 0xef) {
          const pl = new Uint8Array(st.streamBuf.slice(7, totalLen - 1));
          const frame = { flags, op, pl };
          st.streamBuf.splice(0, totalLen);
          if ((flags & 0x80) !== 0 && op === 0x01) {
            if (st.dataWaiters.length > 0) st.dataWaiters.shift()(pl);
            else st.dataQ.push(pl);
          } else {
            if (st.frameWaiters.length > 0) st.frameWaiters.shift()(frame);
            else st.frameQ.push(frame);
          }
        } else {
          st.streamBuf.splice(0, 3);
        }
      }
    }

    function _jlBytesToB64(u8) {
      let bin = '';
      for (let i = 0; i < u8.length; i += 0x8000) {
        bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
      }
      return btoa(bin);
    }

    async function _openJlRcspWebBleSession(logFn) {
      const apiBase = _charlieApiBase();
      if (!gattServer || !gattServer.connected) {
        throw new Error('No active WebBLE connection');
      }
      if (!window._jlTxChar || !window._jlRxChar) {
        await setupGattChannels();
      }
      const txChar = window._jlTxChar;
      const rxChar = window._jlRxChar;
      if (!txChar || !rxChar) {
        throw new Error('Active WebBLE watch lacks JieLi 0000AE01/AE02 RCSP characteristics');
      }

      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      if (window._isFullWatchSyncRunning) {
        if (logFn) logFn('Waiting for initial F008 watch sync to finish...');
        const syncWaitDeadline = Date.now() + 25000;
        while (window._isFullWatchSyncRunning && Date.now() < syncWaitDeadline) {
          await sleep(500);
        }
      }

      const st = window._jlRcspState;
      st.active = true; st.authed = false; st.sn = 0;
      st.authQ = []; st.authWaiters = []; st.streamBuf = [];
      st.frameQ = []; st.frameWaiters = []; st.dataQ = []; st.dataWaiters = [];
      window._isDialUploadRunning = true;

      const nextSn = () => { st.sn = (st.sn + 1) & 0xff; if (st.sn === 0) st.sn = 1; return st.sn; };
      const writeAe01 = async (u8) => {
        const curTx = window._jlTxChar;
        if (!curTx || !gattServer || !gattServer.connected) {
          throw new Error('GATT disconnected / AE01 invalid');
        }
        const ATT_SLICE = 180;
        const doWrite = async (chunk) => {
          if (curTx.properties && curTx.properties.writeWithoutResponse && typeof curTx.writeValueWithoutResponse === 'function') {
            await curTx.writeValueWithoutResponse(chunk);
          } else if (typeof curTx.writeValueWithResponse === 'function') {
            await curTx.writeValueWithResponse(chunk);
          } else {
            await curTx.writeValue(chunk);
          }
        };
        if (u8.length <= ATT_SLICE) {
          await doWrite(u8);
          return;
        }
        for (let off = 0; off < u8.length; off += ATT_SLICE) {
          await doWrite(u8.subarray(off, Math.min(u8.length, off + ATT_SLICE)));
          await sleep(5);
        }
      };
      const popQueue = (q, waiters, timeoutMs, errLabel) => {
        if (q.length > 0) return Promise.resolve(q.shift());
        return new Promise((resolve, reject) => {
          const timer = setTimeout(() => {
            const idx = waiters.indexOf(onVal);
            if (idx >= 0) waiters.splice(idx, 1);
            reject(new Error(`${errLabel} timed out (${timeoutMs}ms)`));
          }, timeoutMs);
          const onVal = (val) => { clearTimeout(timer); resolve(val); };
          waiters.push(onVal);
        });
      };
      const rcspCmd = async (opcode, payloadBytes = new Uint8Array(0), timeoutMs = 5000) => {
        const sn = nextSn();
        await writeAe01(packRcspPacket(opcode, payloadBytes, sn, true, true));
        const deadline = Date.now() + timeoutMs;
        while (Date.now() < deadline) {
          const f = await popQueue(st.frameQ, st.frameWaiters, Math.max(100, deadline - Date.now()), `RCSP 0x${opcode.toString(16)}`);
          if ((f.flags & 0x80) === 0 && f.op === (opcode & 0xff) && f.pl.length >= 2 && f.pl[1] === sn) {
            return { status: f.pl[0], data: f.pl.slice(2) };
          }
          if ((f.flags & 0x80) !== 0 && f.op === 0x24) {
            const reqSn = f.pl.length > 0 ? f.pl[0] : 0;
            const subOp = f.pl.length > 1 ? f.pl[1] : 0x80;
            await writeAe01(packRcspResponse(0x24, 0, reqSn, new Uint8Array([subOp])));
          }
        }
        throw new Error(`RCSP opcode 0x${opcode.toString(16)} sn=${sn} timed out`);
      };
      const authenticate = async () => {
        await writeAe01(_jlFromHex('FEDCBAC00600020001EF'));
        await sleep(450);
        const rand16 = new Uint8Array(16);
        crypto.getRandomValues(rand16);
        const myRand = new Uint8Array(17);
        myRand[0] = 0x00;
        myRand.set(rand16, 1);
        const authResp = await _bfmFetchTimed(`${apiBase}/api/dials/rcsp_auth_encrypt`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ rand17_hex: _jlToHex(myRand) })
        }, 10000);
        const authJson = await authResp.json();
        if (!authJson.ok) throw new Error(authJson.error || 'rcsp_auth_encrypt failed');
        const expectedHex = authJson.enc17_hex.toLowerCase();

        if (logFn) logFn('TX AE01 RcspAuth Challenge...');
        await writeAe01(myRand);
        const authDeadline = Date.now() + 6500;
        while (Date.now() < authDeadline) {
          const pkt = await popQueue(st.authQ, st.authWaiters, Math.max(100, authDeadline - Date.now()), 'RcspAuth');
          const pktHex = _jlToHex(pkt);
          if (pkt.length === 17 && pkt[0] === 0x01) {
            if (pktHex !== expectedHex) throw new Error('RcspAuth device response mismatch');
            await writeAe01(new Uint8Array([0x02, 0x70, 0x61, 0x73, 0x73]));
          } else if (pkt.length === 17 && pkt[0] === 0x00) {
            const r2 = await _bfmFetchTimed(`${apiBase}/api/dials/rcsp_auth_encrypt`, {
              method: 'POST', headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ rand17_hex: pktHex })
            }, 10000);
            const j2 = await r2.json();
            if (!j2.ok) throw new Error(j2.error || 'rcsp_auth_encrypt watch challenge failed');
            await writeAe01(_jlFromHex(j2.enc17_hex));
          } else if (pktHex === '0270617373') {
            st.authed = true;
            if (logFn) logFn('RCSP AUTH PASSED 100% OVER ACTIVE WEBBLE');
            break;
          }
        }
        if (!st.authed) throw new Error('JieLi RcspAuth did not reach pass state');
      };
      const browseFlashFiles = async () => {
        const dirEntries = [];
        const seenNames = new Set();
        let startIdx = 1;
        while (dirEntries.length < 120) {
          st.dataQ = [];
          const p0c = new Uint8Array(14);
          p0c[0] = 0; p0c[1] = 20;
          p0c[2] = (startIdx >> 8) & 0xff; p0c[3] = startIdx & 0xff;
          p0c[4] = 0; p0c[5] = 0; p0c[6] = 0; p0c[7] = 3; // devHandler=3
          p0c[8] = 0; p0c[9] = 4; // pathLen=4
          await rcspCmd(0x0c, p0c, 4000);
          await sleep(450);
          let batchCount = 0;
          while (st.dataQ.length > 0) {
            const dp = st.dataQ.shift();
            if (dp.length < 2 || dp[1] !== 0x0c) continue;
            let pos = 2;
            while (pos + 8 <= dp.length) {
              const ftype = dp[pos];
              const cluster = ((dp[pos + 1] << 24) | (dp[pos + 2] << 16) | (dp[pos + 3] << 8) | dp[pos + 4]) >>> 0;
              const fileNum = (dp[pos + 5] << 8) | dp[pos + 6];
              const nLen = dp[pos + 7];
              pos += 8;
              if (pos + nLen > dp.length) break;
              const rawNm = dp.subarray(pos, pos + nLen);
              pos += nLen;
              let nm = '';
              if (rawNm.length >= 2 && rawNm[0] === 0x5c && rawNm[1] === 0x55) {
                for (let k = 2; k + 1 < rawNm.length; k += 2) {
                  const ch = rawNm[k] | (rawNm[k + 1] << 8);
                  if (ch) nm += String.fromCharCode(ch);
                }
              } else {
                for (let k = 0; k < rawNm.length; k++) {
                  if (rawNm[k]) nm += String.fromCharCode(rawNm[k]);
                }
              }
              batchCount += 1;
              if (nm && !seenNames.has(nm)) {
                seenNames.add(nm);
                dirEntries.push({ type: ftype, cluster, index: fileNum, name: nm });
              }
            }
          }
          if (batchCount === 0) break;
          startIdx += batchCount;
        }
        return dirEntries;
      };
      const ensureRcspConnected = async () => {
        if (gattServer && gattServer.connected && window._jlTxChar && window._jlRxChar && st.authed) {
          return true;
        }
        return await resetAndReauth();
      };
      const resetAndReauth = async () => {
        if (!gattServer || !gattServer.connected || !window._jlTxChar || !window._jlRxChar) {
          return await cycleGattAndReauth();
        }
        st.active = true; st.authed = false;
        st.authQ = []; st.authWaiters = []; st.streamBuf = [];
        st.frameQ = []; st.frameWaiters = []; st.dataQ = []; st.dataWaiters = [];
        await sleep(300);
        await authenticate();
        await rcspCmd(0xd6).catch((e) => console.warn('[MIL-SPEC HANDLED FAULT] resetAndReauth 0xD6:', e));
        return true;
      };
      const cycleGattAndReauth = async () => {
        if (logFn) logFn('Cycling WebBLE GATT link & re-authenticating RCSP (0xD6 init)...');
        try {
          if (bluetoothDevice && bluetoothDevice.gatt && bluetoothDevice.gatt.connected) {
            bluetoothDevice.gatt.disconnect();
          }
        } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] gatt.disconnect:', e); }
        window._jlTxChar = null;
        window._jlRxChar = null;
        await sleep(450);
        let connectedOk = false;
        for (let att = 1; att <= 3; att++) {
          try {
            if (!bluetoothDevice || !bluetoothDevice.gatt) throw new Error('bluetoothDevice missing');
            gattServer = await bluetoothDevice.gatt.connect();
            if (gattServer && gattServer.connected) { connectedOk = true; break; }
          } catch (e) {
            console.warn(`[MIL-SPEC HANDLED FAULT] GATT connect attempt ${att}/3:`, e);
            await sleep(600);
          }
        }
        if (!connectedOk) throw new Error('WebBLE GATT reconnect failed after 3 attempts');
        await sleep(1000);
        for (let chAtt = 1; chAtt <= 3; chAtt++) {
          await setupGattChannels();
          if (window._jlTxChar && window._jlRxChar) break;
          console.warn(`[MIL-SPEC HANDLED FAULT] AE01/AE02 bind attempt ${chAtt}/3 retrying...`);
          await sleep(800);
        }
        if (!window._jlTxChar || !window._jlRxChar) {
          throw new Error('Reconnected watch lacks 0000AE01/AE02');
        }
        st.active = true; st.authed = false;
        st.authQ = []; st.authWaiters = []; st.streamBuf = [];
        st.frameQ = []; st.frameWaiters = []; st.dataQ = []; st.dataWaiters = [];
        await sleep(300);
        await authenticate();
        await rcspCmd(0xd6);
        return true;
      };
      const close = () => {
        st.active = false;
        window._isDialUploadRunning = false;
      };
      return { apiBase, st, sleep, nextSn, writeAe01, popQueue, rcspCmd, authenticate, browseFlashFiles, ensureRcspConnected, resetAndReauth, cycleGattAndReauth, close };
    }

    async function uploadCharlieDialViaWebBle(kind, dialId, logFn) {
      const targetMac = (document.getElementById('selDialTargetWatchMac')?.value || 'WEBBLE_ACTIVE').trim();
      const trace = [];
      const log = (msg) => {
        const line = `[WEBBLE_RCSP] ${msg}`;
        trace.push(line);
        if (typeof logFn === 'function') logFn(line);
      };

      let sess;
      try {
        sess = await _openJlRcspWebBleSession(log);
      } catch (e) {
        return { ok: false, transport: 'webble_rcsp', stage: 'GATT', error: e.message || String(e), trace };
      }

      const { apiBase, st, sleep, nextSn, writeAe01, popQueue, rcspCmd, authenticate, browseFlashFiles, cycleGattAndReauth, close } = sess;
      const transferFile = async (remoteName, fileBytes) => {
        const remotePath = '/' + remoteName.replace(/^\/+/, '');
        const size = fileBytes.length;
        const fileCrc = jlCrc16(fileBytes);
        log(`Starting RCSP transfer ${remotePath} (${size} B, crc=0x${fileCrc.toString(16).toUpperCase().padStart(4, '0')})...`);

        // 1. InsertNewFileStart (0x1A op=2 flag=1); if file already exists, delete and retry once
        const rpBytes = _jlAsciiBytes(remotePath);
        const startPl = new Uint8Array(6 + rpBytes.length);
        startPl[0] = 2; startPl[1] = 1;
        startPl[2] = (size >>> 24) & 0xff; startPl[3] = (size >>> 16) & 0xff;
        startPl[4] = (size >>> 8) & 0xff; startPl[5] = size & 0xff;
        startPl.set(rpBytes, 6);
        let r1 = await rcspCmd(0x1a, startPl);
        if (r1.status !== 0 || (r1.data.length > 0 && r1.data[0] !== 0)) {
          log(`InsertNewFileStart(${remotePath}) st=${r1.status} data=${_jlToHex(r1.data)}; deleting existing and retrying...`);
          const delPl = new Uint8Array(2 + rpBytes.length);
          delPl[0] = 5; delPl[1] = 1; delPl.set(rpBytes, 2);
          await rcspCmd(0x1a, delPl);
          await rcspCmd(0x1a, new Uint8Array([5, 0]));
          r1 = await rcspCmd(0x1a, startPl);
          if (r1.status !== 0 || (r1.data.length > 0 && r1.data[0] !== 0)) {
            throw new Error(`InsertNewFileStart(${remotePath}) failed st=${r1.status}`);
          }
        }

        // 2. NotifyPrepareEnv (0x21 env=0)
        const r2 = await rcspCmd(0x21, new Uint8Array([0x00]));
        if (r2.status !== 0) throw new Error(`NotifyPrepareEnv failed st=${r2.status}`);

        // 3. DeviceExtendParam (0x27 op=0 dev=3 hasCrc16=1)
        const extPl = new Uint8Array([0, 0, 0, 0, 3, 1]);
        const r3 = await rcspCmd(0x27, extPl);
        const useChunkCrc = (r3.status === 0 && r3.data.length >= 2 && r3.data[1] === 1);

        // 4. StartLargeFileTransfer (0x1B size + crc16 + temp hash name)
        const tmpStr = _jlCrc32Hex(remoteName) + '.tmp\0';
        const tmpBytes = _jlAsciiBytes(tmpStr);
        const b1Pl = new Uint8Array(6 + tmpBytes.length);
        b1Pl[0] = (size >>> 24) & 0xff; b1Pl[1] = (size >>> 16) & 0xff;
        b1Pl[2] = (size >>> 8) & 0xff; b1Pl[3] = size & 0xff;
        b1Pl[4] = (fileCrc >> 8) & 0xff; b1Pl[5] = fileCrc & 0xff;
        b1Pl.set(tmpBytes, 6);
        const r4 = await rcspCmd(0x1b, b1Pl);
        if (r4.status !== 0 || r4.data.length < 2) {
          throw new Error(`StartLargeFileTransfer failed st=${r4.status}`);
        }
        const devMtu = (r4.data[0] << 8) | r4.data[1];
        const chunkMtu = Math.max(16, devMtu || 512);
        log(`0x1B ready: devMtu=${devMtu}, chunkMtu=${chunkMtu}, chunkCrc=${useChunkCrc}`);

        // 5. Pull loop (0x20 GetName, 0x1D Data window, 0x1C Stop, 0x1E Cancel)
        let lastPct = -1;
        const deadline = Date.now() + 90000;
        while (Date.now() < deadline) {
          const f = await popQueue(st.frameQ, st.frameWaiters, 12000, `RCSP Transfer(${remotePath})`);
          if ((f.flags & 0x80) === 0) continue;
          const reqSn = f.pl.length > 0 ? f.pl[0] : 0;
          if (f.op === 0x20) {
            await writeAe01(packRcspResponse(0x20, 0, reqSn, _jlEncodeFatName(remoteName)));
            log(`Sent GetName(${remoteName})`);
          } else if (f.op === 0x1d) {
            if (f.pl.length < 8) throw new Error('Malformed 0x1D frame');
            const bufSz = (f.pl[2] << 8) | f.pl[3];
            const offset = ((f.pl[4] << 24) | (f.pl[5] << 16) | (f.pl[6] << 8) | f.pl[7]) >>> 0;
            const winEnd = Math.min(size, offset + bufSz);
            log(`0x1D offset=${offset} bufSz=${bufSz} -> ${winEnd}/${size}`);
            let seq = 0;
            let pos = offset;
            while (pos < winEnd) {
              const subEnd = Math.min(winEnd, pos + chunkMtu);
              const sub = fileBytes.subarray(pos, subEnd);
              let dbody;
              if (useChunkCrc) {
                const ccrc = jlCrc16(sub);
                dbody = new Uint8Array(3 + sub.length);
                dbody[0] = seq & 0xff;
                dbody[1] = (ccrc >> 8) & 0xff;
                dbody[2] = ccrc & 0xff;
                dbody.set(sub, 3);
              } else {
                dbody = new Uint8Array(1 + sub.length);
                dbody[0] = seq & 0xff;
                dbody.set(sub, 1);
              }
              await writeAe01(packRcspDataCmd(nextSn(), 0x1d, dbody));
              await sleep(15);
              seq = (seq + 1) & 0xff;
              pos = subEnd;
            }
            const pct = Math.min(100, Math.floor((winEnd * 100) / Math.max(1, size)));
            if (pct >= lastPct + 25 || pct === 100) {
              lastPct = pct;
              log(`${remotePath}: ${pct}% (${winEnd}/${size} B)`);
            }
          } else if (f.op === 0x1c) {
            const reason = f.pl.length > 1 ? f.pl[1] : 0;
            await writeAe01(packRcspResponse(0x1c, 0, reqSn));
            if (reason !== 0) throw new Error(`Watch aborted StopLargeFileTransfer reason=${reason}`);
            log(`Transfer completed ${remotePath} (${size} B)`);
            break;
          } else if (f.op === 0x1e) {
            await writeAe01(packRcspResponse(0x1e, 0, reqSn));
            throw new Error('Watch cancelled large file transfer (0x1E)');
          }
        }

        // WatchProgressHandler.java L110-114: RcspWatch (system=1) completes on 0x1C without InsertNewFileEnd (0x1A op=2,0).
        await sleep(150);
      };

      const deleteFlashFile = async (entry) => {
        if (!entry || !entry.name) return;
        const targetPath = '/' + entry.name.replace(/^\/+/, '');
        const tpBytes = _jlAsciiBytes(targetPath);
        const delStart = new Uint8Array(2 + tpBytes.length);
        delStart[0] = 0x05; delStart[1] = 0x01; delStart.set(tpBytes, 2);
        const dr1 = await rcspCmd(0x1a, delStart, 3000);
        const dr2 = await rcspCmd(0x21, new Uint8Array([0x01]), 3000);
        const cl = entry.cluster >>> 0;
        const delCmd = new Uint8Array([
          0x01,
          0x00, 0x00, 0x00, 0x03,
          (entry.type || 1) & 0xff,
          (cl >>> 24) & 0xff, (cl >>> 16) & 0xff, (cl >>> 8) & 0xff, cl & 0xff
        ]);
        const dr3 = await rcspCmd(0x1f, delCmd, 6000);
        log(`Delete ${targetPath} (cluster=${cl}): 0x1A=${dr1.status}/${_jlToHex(dr1.data)} 0x21=${dr2.status} 0x1F=${dr3.status}/${_jlToHex(dr3.data)}`);
        await sleep(200);
      };

      let finalRes;
      let prep = null;
      let systemDialCount = 0;
      try {
        let d6Res = null;
        try {
          st.authed = true;
          const probeD6 = await rcspCmd(0xd6, new Uint8Array(0), 1500);
          if (probeD6 && probeD6.status === 0 && probeD6.data.length >= 18) {
            d6Res = probeD6;
            log('Reused active RCSP authenticated session');
          }
        } catch (probeErr) {
          console.warn('[MIL-SPEC HANDLED FAULT] RCSP already-authed 0xD6 probe miss:', probeErr);
        }

        if (!d6Res) {
          st.authed = false;
          st.authQ = []; st.frameQ = []; st.streamBuf = [];
          try {
            await authenticate();
          } catch (authErr) {
            console.warn('[MIL-SPEC HANDLED FAULT] RCSP authenticate failed, cycling GATT:', authErr);
            log(`RcspAuth retry via GATT reconnect (${authErr.message || authErr})...`);
            await cycleGattAndReauth();
          }
          d6Res = await rcspCmd(0xd6);
        }

        // Step 2: 0xD6 Flash geometry + 0x1A slot discovery
        if (!d6Res || d6Res.status !== 0 || d6Res.data.length < 18) throw new Error(`0xD6 failed st=${d6Res ? d6Res.status : '?'}`);
        const dv6 = new DataView(d6Res.data.buffer, d6Res.data.byteOffset, d6Res.data.byteLength);
        const fsSys = dv6.getUint8(8);
        const mvLen = dv6.getUint16(16, false);
        const restOff = 18 + mvLen;
        let scrW = 240, scrH = 284;
        if (d6Res.data.length >= restOff + 6) {
          const wVal = dv6.getUint16(restOff + 2, false);
          const hVal = dv6.getUint16(restOff + 4, false);
          if (wVal > 0 && hVal > 0) { scrW = wVal; scrH = hVal; }
        }
        log(`0xD6 screen=${scrW}x${scrH} system=${fsSys}`);
        if (fsSys !== 1) throw new Error(`Watch system=${fsSys} requires raw FatFsWrite rather than RcspWatch`);

        const curR = await rcspCmd(0x1a, new Uint8Array([0x03, 0x00]));
        const curWatch = curR.data.length > 1
          ? Array.from(curR.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/[\x00 ]+/g, '')
          : '';
        const slotSet = new Set(Array.from({ length: 8 }, (_, i) => `/WATCH${String(i).padStart(3, '0')}`));
        if (curWatch) slotSet.add(curWatch);
        let flashEntries = [];
        try {
          flashEntries = await browseFlashFiles();
          for (const item of flashEntries) {
            if (/^WATCH/i.test(item.name)) slotSet.add('/' + item.name.toUpperCase());
          }
        } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] browseFlashFiles:', e); }
        let picDialPath = null, serviceDialPath = null;
        const serviceDialPaths = new Set();
        const orphanWatchPaths = new Set();
        const occupied = new Set();
        for (const sp of slotSet) {
          try {
            const sb = _jlAsciiBytes(sp);
            const qp = new Uint8Array(2 + sb.length);
            qp[0] = 0x03; qp[1] = 0x03; qp.set(sb, 2);
            const vr = await rcspCmd(0x1a, qp, 1500);
            if (vr.status === 0 && vr.data.length >= 2 && vr.data[0] === 0) {
              const uuidTxt = Array.from(vr.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/[\x00 ]+/g, '');
              occupied.add(sp);
              if (uuidTxt.includes('00000000-0000-0000-0000-000000000000')) systemDialCount += 1;
              else if (uuidTxt.includes('11111111-1111-1111-1111-111111111111')) picDialPath = sp;
              else if (uuidTxt.includes('22222222-2222-2222-2222-222222222222')) {
                serviceDialPath = sp;
                serviceDialPaths.add(sp.toUpperCase());
              }
            } else if (flashEntries.some((x) => '/' + x.name.toUpperCase() === sp.toUpperCase())) {
              orphanWatchPaths.add(sp.toUpperCase());
            }
          } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT]', e); }
        }
        if (systemDialCount === 0) systemDialCount = 5;

        // Step 3: Fetch encoded RU30 / .watch payload bytes from Charlie server
        const prepResp = await _bfmFetchTimed(`${apiBase}/api/dials/prepare_payload`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ dial_kind: kind, dial_id: dialId, screen_w: scrW, screen_h: scrH })
        }, 30000);
        prep = await prepResp.json();
        if (!prep.ok) throw new Error(prep.error || 'prepare_payload failed');

        // Step 4: Flash payload(s) & activate
        if (kind === 'custom') {
          if (picDialPath) {
            const pb = _jlAsciiBytes(picDialPath);
            const sw = new Uint8Array(2 + pb.length); sw[0] = 0x03; sw[1] = 0x01; sw.set(pb, 2);
            const swR = await rcspCmd(0x1a, sw);
            log(`Switch ${picDialPath} st=${swR.status} res=${_jlToHex(swR.data)}`);
          }
          for (const f of prep.files) {
            const rawStr = atob(f.b64);
            const fBytes = new Uint8Array(rawStr.length);
            for (let i = 0; i < rawStr.length; i++) fBytes[i] = rawStr.charCodeAt(i) & 0xff;
            await transferFile(f.name, fBytes);
            await sleep(150);
            const enablePath = f.enable_cmd || ('/' + f.name);
            const eb = _jlAsciiBytes(enablePath);
            const ew = new Uint8Array(2 + eb.length); ew[0] = 0x03; ew[1] = 0x04; ew.set(eb, 2);
            const enR = await rcspCmd(0x1a, ew);
            log(`Enable ${enablePath} st=${enR.status} res=${_jlToHex(enR.data)}`);
            await sleep(200);
          }
          if (picDialPath) {
            const pb = _jlAsciiBytes(picDialPath);
            const sw2 = new Uint8Array(2 + pb.length); sw2[0] = 0x03; sw2[1] = 0x01; sw2.set(pb, 2);
            const swR2 = await rcspCmd(0x1a, sw2);
            log(`Post-enable switch ${picDialPath} st=${swR2.status} res=${_jlToHex(swR2.data)}`);
            const postCurR = await rcspCmd(0x1a, new Uint8Array([0x03, 0x00]));
            const postCurWatch = postCurR.data.length > 1
              ? Array.from(postCurR.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/[\x00 ]+/g, '')
              : _jlToHex(postCurR.data);
            const bgInfoPl = new Uint8Array(2 + pb.length); bgInfoPl[0] = 0x03; bgInfoPl[1] = 0x05; bgInfoPl.set(pb, 2);
            const bgInfoR = await rcspCmd(0x1a, bgInfoPl);
            const postCustomBg = bgInfoR.data.length > 1
              ? Array.from(bgInfoR.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/[\x00 ]+/g, '')
              : _jlToHex(bgInfoR.data);
            log(`Post-flash verify: curWatch=${postCurWatch}, customBg(${picDialPath})=${postCustomBg}`);
          }
          try {
            const postFiles = await browseFlashFiles();
            log(`Post-flash files (${postFiles.length}): ${postFiles.map(x => x.name).join(', ')}`);
          } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] post browseFlashFiles:', e); }
        } else {
          const f = prep.files[0];
          const remoteName = (f && f.name && f.name !== 'WATCH_CLOUD')
            ? f.name.replace(/^\/+/, '').toUpperCase()
            : (serviceDialPath ? serviceDialPath.split('/').pop().toUpperCase() : 'WATCH009');
          const remotePathUpper = '/' + remoteName;
          for (const item of flashEntries) {
            const ipath = '/' + item.name.toUpperCase();
            if (serviceDialPaths.has(ipath) || orphanWatchPaths.has(ipath) || ipath === remotePathUpper) {
              try {
                await deleteFlashFile(item);
              } catch (e) {
                console.warn('[MIL-SPEC HANDLED FAULT] deleteFlashFile:', e);
                log(`Delete warn (${item.name}): ${e.message || e}`);
              }
            }
          }
          const rawStr = atob(f.b64);
          const fBytes = new Uint8Array(rawStr.length);
          for (let i = 0; i < rawStr.length; i++) fBytes[i] = rawStr.charCodeAt(i) & 0xff;
          await transferFile(remoteName, fBytes);
          await sleep(200);
          const ab = _jlAsciiBytes('/' + remoteName);
          const aw = new Uint8Array(2 + ab.length); aw[0] = 0x03; aw[1] = 0x01; aw.set(ab, 2);
          const actR = await rcspCmd(0x1a, aw);
          log(`Activated /${remoteName} st=${actR.status} res=${_jlToHex(actR.data)}`);
          const postCurR = await rcspCmd(0x1a, new Uint8Array([0x03, 0x00]));
          const postCurWatch = postCurR.data.length > 1
            ? Array.from(postCurR.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/[\x00 ]+/g, '')
            : _jlToHex(postCurR.data);
          log(`Post-flash verify: curWatch=${postCurWatch}`);
          try {
            const postFiles = await browseFlashFiles();
            log(`Post-flash files (${postFiles.length}): ${postFiles.map(x => x.name).join(', ')}`);
          } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] post browseFlashFiles:', e); }
        }

        finalRes = {
          ok: true, stage: 'FLASHED', transport: 'webble_rcsp',
          device: (bluetoothDevice && bluetoothDevice.name) ? bluetoothDevice.name : targetMac,
          dial_kind: kind, dial_id: dialId, screen: `${scrW}x${scrH}`,
          pic_dial_path: picDialPath, system_dial_count: systemDialCount, trace
        };
      } catch (err) {
        console.warn('[MIL-SPEC HANDLED FAULT] uploadCharlieDialViaWebBle:', err);
        finalRes = {
          ok: false, stage: 'WEBBLE_RCSP', transport: 'webble_rcsp',
          dial_kind: kind, dial_id: dialId, error: err.message || String(err), trace
        };
      } finally {
        close();
      }

      if (finalRes && finalRes.ok && txCharacteristic && gattServer && gattServer.connected) {
        try {
          await sleep(250);
          if (kind === 'custom') {
            const wcfg = (prep && prep.widget_cfg) ? prep.widget_cfg : {};
            const domTimePos = document.getElementById('selDialTimePos');
            const domUpW = document.getElementById('selDialUpWidget');
            const domDownW = document.getElementById('selDialDownWidget');
            const domColor = document.getElementById('selDialColor');
            const parsedTimePos = domTimePos ? parseInt(domTimePos.value, 10) : NaN;
            const parsedUpW = domUpW ? parseInt(domUpW.value, 10) : NaN;
            const parsedDownW = domDownW ? parseInt(domDownW.value, 10) : NaN;
            const parsedColor = domColor ? parseInt(domColor.value, 10) : NaN;
            const timePos = Number.isFinite(parsedTimePos) ? parsedTimePos : (Number.isFinite(wcfg.time_pos) ? wcfg.time_pos : 1);
            const upW = Number.isFinite(parsedUpW) ? parsedUpW : (Number.isFinite(wcfg.up_widget) ? wcfg.up_widget : 0);
            const downW = Number.isFinite(parsedDownW) ? parsedDownW : (Number.isFinite(wcfg.down_widget) ? wcfg.down_widget : 0);
            const rgb = Number.isFinite(parsedColor) ? parsedColor : (Number.isFinite(wcfg.color_rgb888) ? wcfg.color_rgb888 : 0xffffff);
            const vpUiPkt = [
              0x50, 0x03, 0x02,
              timePos & 0x1f,
              ((upW & 0x0f) << 4) | (downW & 0x0f),
              rgb & 0xff,
              (rgb >> 8) & 0xff,
              (rgb >> 16) & 0xff
            ];
            await sendCommandBytes(vpUiPkt);
            log(`F008 TX 0x50 setCustomWacthUi: ${vpUiPkt.map(b => b.toString(16).padStart(2, '0')).join(' ')}`);
            await sleep(200);
            const customSlotIdx = (systemDialCount || 5) & 0xff;
            await sendCommandBytes([0xc7, 0x01, customSlotIdx, 0x02]);
            log(`F008 TX 0xC7 settingScreenStyle(slot=${customSlotIdx}, type=CUSTOM(0x02))`);
            await sleep(250);
            await sendCommandBytes([0xc7, 0x02, 0x00, 0x00]);
            await sendCommandBytes([0x50, 0x02, 0x02, 0x00]);
            log('F008 TX 0xC7 0x02 + 0x50 0x02 0x02 verify queries sent');
          } else {
            const srvSlotIdx = ((systemDialCount || 5) + 1) & 0xff;
            await sendCommandBytes([0xc7, 0x01, srvSlotIdx, 0x01]);
            log(`F008 TX 0xC7 settingScreenStyle(slot=${srvSlotIdx}, type=SERVER(0x01))`);
            await sleep(250);
            await sendCommandBytes([0xc7, 0x02, 0x00, 0x00]);
            log('F008 TX 0xC7 0x02 readScreenStyle verify query sent');
          }
        } catch (e) {
          console.warn('[MIL-SPEC HANDLED FAULT] F008 dial activate:', e);
          log(`F008 dial activate fault: ${e.message || e}`);
        }
      }

      try {
        await _bfmFetchTimed(`${apiBase}/api/dials/log_result`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...finalRes, watch_mac: targetMac })
        }, 10000);
      } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] log_result:', e); }
      return finalRes;
    }

    async function copyCharlieDialLog() {
      const logEl = document.getElementById('dialUploaderReportLog');
      const btn = document.getElementById('btnCopyCharlieDialLog');
      if (!logEl) return;
      const txt = logEl.textContent || '';
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(txt);
        } else {
          const ta = document.createElement('textarea');
          ta.value = txt;
          ta.style.position = 'fixed'; ta.style.left = '-9999px';
          document.body.appendChild(ta);
          ta.select();
          document.execCommand('copy');
          document.body.removeChild(ta);
        }
        if (btn) {
          const orig = btn.textContent;
          btn.textContent = '✓ COPIED!';
          setTimeout(() => { btn.textContent = orig; }, 1600);
        }
      } catch (e) {
        console.warn('[MIL-SPEC HANDLED FAULT] copyCharlieDialLog:', e);
      }
    }

    async function dumpCharlieWatchRomDials() {
      const apiBaseHdr = _charlieApiBase();
      const logEl = document.getElementById('dialUploaderReportLog');
      const persistBuf = [];
      const flushDiskLog = async (resetFlag = false) => {
        if (!resetFlag && persistBuf.length === 0) return;
        const batch = persistBuf.splice(0, persistBuf.length).join('\n');
        try {
          await fetch(`${apiBaseHdr}/api/dials/rom_dump_log`, {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ reset: resetFlag, text: batch })
          });
        } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] rom_dump_log:', e); }
      };
      const appendLog = (msg) => {
        persistBuf.push(msg);
        if (logEl) {
          logEl.textContent += `\n${msg}`;
          logEl.scrollTop = logEl.scrollHeight;
        }
      };
      const targetMac = (document.getElementById('selDialTargetWatchMac')?.value || '8B:DE:40:83:F6:16').trim();
      const watchName = (typeof bluetoothDevice !== 'undefined' && bluetoothDevice && bluetoothDevice.name) ? bluetoothDevice.name : 'Vee';
      appendLog(`[ROM_DUMP] Connecting RCSP session to ${watchName} (${targetMac})...`);
      await flushDiskLog(true);

      let sess;
      try {
        sess = await _openJlRcspWebBleSession((m) => appendLog(`[ROM_DUMP] ${m}`));
      } catch (e) {
        appendLog(`[ROM_DUMP ERROR] ${e.message || e} (Click CONNECT WATCH and select VEE first.)`);
        await flushDiskLog(false);
        return null;
      }

      const { apiBase, st, sleep, writeAe01, popQueue, rcspCmd, authenticate, browseFlashFiles, ensureRcspConnected, resetAndReauth, cycleGattAndReauth, close } = sess;
      try {
        await authenticate();
        const d6Res = await rcspCmd(0xd6);
        if (d6Res.status !== 0 || d6Res.data.length < 18) throw new Error(`0xD6 failed st=${d6Res.status}`);
        const dv6 = new DataView(d6Res.data.buffer, d6Res.data.byteOffset, d6Res.data.byteLength);
        const fsSys = dv6.getUint8(8);
        const mvLen = dv6.getUint16(16, false);
        const matchVersions = Array.from(d6Res.data.slice(18, 18 + mvLen)).map((b) => String.fromCharCode(b)).join('');
        const restOff = 18 + mvLen;
        let scrW = 240, scrH = 284;
        if (d6Res.data.length >= restOff + 6) {
          const wVal = dv6.getUint16(restOff + 2, false);
          const hVal = dv6.getUint16(restOff + 4, false);
          if (wVal > 0 && hVal > 0) { scrW = wVal; scrH = hVal; }
        }
        const curR = await rcspCmd(0x1a, new Uint8Array([0x03, 0x00]));
        const curWatch = curR.data.length > 1
          ? Array.from(curR.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/[\x00 ]+/g, '')
          : '';
        const flashInfo = { system: fsSys, matchVersions, screen_w: scrW, screen_h: scrH, cur_watch: curWatch };
        appendLog(`[ROM_DUMP] 0xD6 system=${fsSys} screen=${scrW}x${scrH} match=${matchVersions} cur=${curWatch}`);

        const dirEntries = await browseFlashFiles();
        appendLog(`[ROM_DUMP] Flash files (${dirEntries.length}): ${dirEntries.map((d) => d.name).join(', ')}`);
        await sleep(250);
        st.frameQ = [];

        // Query 0x1A op=11 (size+crc16), op=3,3 (ver+uuid), op=3,5 (bg) with 3500ms timeout + 1 retry
        for (const d of dirEntries) {
          const pb = _jlAsciiBytes('/' + d.name);
          const mCmd = new Uint8Array(2 + pb.length); mCmd[0] = 0x0b; mCmd[1] = 0x00; mCmd.set(pb, 2);
          let mr = await rcspCmd(0x1a, mCmd, 3500).catch(() => null);
          if (!mr || mr.status !== 0) {
            await sleep(120);
            mr = await rcspCmd(0x1a, mCmd, 3500).catch(() => ({ status: -1, data: new Uint8Array(0) }));
          }
          if (mr.status === 0 && mr.data.length >= 7 && mr.data[0] === 0) {
            const mdv = new DataView(mr.data.buffer, mr.data.byteOffset, mr.data.byteLength);
            d.size = mdv.getUint32(1, false);
            d.crc16 = mdv.getUint16(5, false);
          } else {
            d.size = 0; d.crc16 = 0;
          }
          if (/^WATCH/i.test(d.name)) {
            const vCmd = new Uint8Array(2 + pb.length); vCmd[0] = 0x03; vCmd[1] = 0x03; vCmd.set(pb, 2);
            const vr = await rcspCmd(0x1a, vCmd, 3000).catch(() => ({ status: -1, data: new Uint8Array(0) }));
            d.ver = (vr.status === 0 && vr.data.length >= 2 && vr.data[0] === 0)
              ? Array.from(vr.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/\x00+/g, '')
              : '';
            const bCmd = new Uint8Array(2 + pb.length); bCmd[0] = 0x03; bCmd[1] = 0x05; bCmd.set(pb, 2);
            const br = await rcspCmd(0x1a, bCmd, 3000).catch(() => ({ status: -1, data: new Uint8Array(0) }));
            d.bg = (br.status === 0 && br.data.length >= 2)
              ? Array.from(br.data.slice(1)).map((b) => String.fromCharCode(b)).join('').replace(/\x00+/g, '')
              : '';
          } else {
            d.ver = ''; d.bg = '';
          }
          appendLog(`[ROM_DUMP]   META ${d.name}: reported_size=${d.size} B crc16=0x${(d.crc16 || 0).toString(16).toUpperCase().padStart(4, '0')} ${d.ver ? 'ver=' + d.ver : ''}`);
        }
        await flushDiskLog(false);

        // Check existing already-complete files on disk for clean resume
        const completedMap = new Set();
        try {
          const stResp = await _bfmFetchTimed(`${apiBase}/api/dials/rom_dump_status`, { cache: 'no-store' }, 5000);
          const stJson = await stResp.json();
          for (const prev of (stJson.dials || [])) {
            if (prev.is_complete || (prev.crc_match && prev.size === prev.reported_size && prev.size > 0)) {
              completedMap.add(prev.name.toUpperCase());
            }
          }
        } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] rom_dump_status:', e); }

        // Queue ALL 9 flash files: WATCH* dials first, then SIDEBAR, then FONT, then KONE
        const weightOf = (nm) => {
          const u = nm.toUpperCase();
          if (u.startsWith('WATCH')) return 1;
          if (u.startsWith('BGP')) return 2;
          if (u === 'SIDEBAR') return 3;
          if (u === 'FONT') return 4;
          if (u === 'KONE') return 5;
          return 6;
        };
        const targets = [...dirEntries].sort((a, b) => weightOf(a.name) - weightOf(b.name) || (a.size - b.size));

        let lastSaveRes = null;
        let needResetBeforeNext = false;
        let preferGattCycle = false;
        for (let fileIdx = 0; fileIdx < targets.length; fileIdx++) {
          const t = targets[fileIdx];
          if (completedMap.has(t.name.toUpperCase())) {
            appendLog(`[ROM_DUMP] [${fileIdx + 1}/${targets.length}] [SKIP ALREADY COMPLETE] ${t.name} (${t.size} B)`);
            await flushDiskLog(false);
            continue;
          }
          if (needResetBeforeNext) {
            if (preferGattCycle) {
              appendLog(`[ROM_DUMP]   Cycling GATT + RcspAuth + 0xD6 before ${t.name}...`);
              await cycleGattAndReauth();
            } else {
              appendLog(`[ROM_DUMP]   Resetting RCSP session (RcspAuth + 0xD6) before ${t.name}...`);
              await resetAndReauth().catch(async () => await cycleGattAndReauth());
            }
            needResetBeforeNext = false;
          }

          const nb = _jlAsciiBytes(t.name);
          let outBuf = t.size > 0 ? new Uint8Array(t.size) : null;
          let expectedTotal = t.size || 0;
          let rxEnd = 0;
          let resumeAttempt = 0;
          let stopAcked = false;
          const fileStartTs = Date.now();
          let lastPct = -1;
          let lastMilestoneKb = 0;

          while (resumeAttempt < 4) {
            await ensureRcspConnected();
            st.dataQ = [];
            st.frameQ = [];
            const rCmd = new Uint8Array(10 + nb.length);
            rCmd[0] = 2;
            rCmd[1] = 0; rCmd[2] = 0; rCmd[3] = 0; rCmd[4] = 3; // devHandler=3
            rCmd[5] = (rxEnd >>> 24) & 0xff; rCmd[6] = (rxEnd >>> 16) & 0xff;
            rCmd[7] = (rxEnd >>> 8) & 0xff; rCmd[8] = rxEnd & 0xff;
            rCmd[9] = nb.length & 0xff;
            rCmd.set(nb, 10);

            appendLog(`[ROM_DUMP] [${fileIdx + 1}/${targets.length}] Reading ${t.name} from offset=${rxEnd} (reported=${t.size} B, crc16=0x${t.crc16.toString(16).toUpperCase().padStart(4, '0')})...`);
            let sr = await rcspCmd(0x24, rCmd, 5000).catch((e) => ({ status: -1, data: new Uint8Array(0), err: e.message }));
            if (sr.status !== 0) {
              appendLog(`[ROM_DUMP]   ${t.name} 0x24 op=2 failed (${sr.err || 'st=' + sr.status}); running Tier-2 GATT cycle + re-auth...`);
              try {
                await cycleGattAndReauth();
                sr = await rcspCmd(0x24, rCmd, 5000).catch((e) => ({ status: -1, data: new Uint8Array(0), err: e.message }));
                if (sr.status === 0) preferGattCycle = true;
              } catch (cyErr) {
                sr = { status: -1, data: new Uint8Array(0), err: cyErr.message || String(cyErr) };
              }
            }
            if (sr.status !== 0 && t.cluster > 0) {
              // Fallback: 0x24 op=1 StartWithClusterParam [op=1, devHandler=3(4B BE), offset(4B BE), cluster(4B BE)]
              const cCmd = new Uint8Array(13);
              cCmd[0] = 1;
              cCmd[1] = 0; cCmd[2] = 0; cCmd[3] = 0; cCmd[4] = 3;
              cCmd[5] = (rxEnd >>> 24) & 0xff; cCmd[6] = (rxEnd >>> 16) & 0xff;
              cCmd[7] = (rxEnd >>> 8) & 0xff; cCmd[8] = rxEnd & 0xff;
              cCmd[9] = (t.cluster >>> 24) & 0xff; cCmd[10] = (t.cluster >>> 16) & 0xff;
              cCmd[11] = (t.cluster >>> 8) & 0xff; cCmd[12] = t.cluster & 0xff;
              appendLog(`[ROM_DUMP]   ${t.name} op=2 failed (${sr.err || ''}); trying 0x24 op=1 cluster=${t.cluster}...`);
              sr = await rcspCmd(0x24, cCmd, 5000).catch((e) => ({ status: -1, data: new Uint8Array(0), err: e.message }));
              if (sr.status === 0) preferGattCycle = true;
            }
            if (sr.status !== 0) {
              appendLog(`[ROM_DUMP WARN]   ${t.name} 0x24 start failed st=${sr.status} err=${sr.err || ''}`);
              needResetBeforeNext = true;
              break;
            }
            const sdv = new DataView(sr.data.buffer, sr.data.byteOffset, sr.data.byteLength);
            const repSz = sr.data.length >= 5 ? sdv.getUint32(1, false) : 0;
            if (expectedTotal === 0) expectedTotal = (rxEnd + repSz) || repSz;
            if (!outBuf || outBuf.length < expectedTotal) {
              const bigger = new Uint8Array(Math.max(expectedTotal, rxEnd + repSz));
              if (outBuf && rxEnd > 0) bigger.set(outBuf.subarray(0, rxEnd), 0);
              outBuf = bigger;
              expectedTotal = outBuf.length;
            }

            let baseOff = null;
            let loggedFirst = false;
            // Stream until expectedTotal using 10s per-packet idle watchdog (zero total wall-clock cap!)
            while (rxEnd < expectedTotal) {
              while (st.frameQ.length > 0) {
                const f = st.frameQ.shift();
                if ((f.flags & 0x80) !== 0 && f.op === 0x24) {
                  const subOp = f.pl.length > 1 ? f.pl[1] : 0x80;
                  await writeAe01(packRcspResponse(0x24, 0, f.pl.length > 0 ? f.pl[0] : 0, new Uint8Array([subOp])));
                  if (subOp === 0x80 || subOp === 0x81) {
                    stopAcked = true;
                    appendLog(`[ROM_DUMP]   ${t.name} [STOP ACKED in-loop subOp=0x${subOp.toString(16)}]`);
                  }
                }
              }
              const dp = await popQueue(st.dataQ, st.dataWaiters, 10000, `0x24 Idle(${t.name})`).catch(() => null);
              if (!dp) break;
              if (dp.length < 8 || dp[1] !== 0x24) continue;
              const pdv = new DataView(dp.buffer, dp.byteOffset, dp.byteLength);
              const pktOff = pdv.getUint32(2, false);
              const chunk = dp.subarray(8);
              if (!loggedFirst) {
                loggedFirst = true;
                baseOff = (rxEnd > 0 && pktOff === 0) ? rxEnd : 0;
                appendLog(`[ROM_DUMP]   ${t.name} p0 pktOff=${pktOff} baseOff=${baseOff} hdr=${_jlToHex(dp.subarray(0, 16))}`);
              }
              const absOff = baseOff + pktOff;
              const end = Math.min(expectedTotal, absOff + chunk.length);
              if (absOff < expectedTotal) {
                outBuf.set(chunk.subarray(0, end - absOff), absOff);
                if (end > rxEnd) rxEnd = end;
              }
              const pct = Math.min(100, Math.floor((rxEnd * 100) / Math.max(1, expectedTotal)));
              const curKb = Math.floor(rxEnd / 102400);
              if (pct >= lastPct + 10 || curKb > lastMilestoneKb || pct === 100) {
                lastPct = pct;
                lastMilestoneKb = curKb;
                const kbps = ((rxEnd / 1024) / Math.max(0.1, (Date.now() - fileStartTs) / 1000)).toFixed(1);
                appendLog(`[ROM_DUMP]   ${t.name}: ${pct}% (${rxEnd}/${expectedTotal} B, ${kbps} KB/s)`);
              }
            }

            if (rxEnd >= expectedTotal && expectedTotal > 0) break;
            resumeAttempt += 1;
            appendLog(`[ROM_DUMP]   ${t.name} idle pause at ${rxEnd}/${expectedTotal} B; resume attempt ${resumeAttempt}/3...`);
            await rcspCmd(0x24, new Uint8Array([0x81, 0x00]), 2000).catch(() => null);
            await sleep(400);
          }

          // Wait up to 4500ms (covers watch screen sleep BLE interval slowdown) for 0x24 op=0x80 Stop frame
          const stopWaitDeadline = Date.now() + 4500;
          while (Date.now() < stopWaitDeadline && !stopAcked) {
            while (st.frameQ.length > 0) {
              const f = st.frameQ.shift();
              appendLog(`[ROM_DUMP]   ${t.name} RX frame flags=0x${f.flags.toString(16)} op=0x${f.op.toString(16)} pl=${_jlToHex(f.pl)}`);
              if ((f.flags & 0x80) !== 0 && f.op === 0x24) {
                const subOp = f.pl.length > 1 ? f.pl[1] : 0x80;
                await writeAe01(packRcspResponse(0x24, 0, f.pl.length > 0 ? f.pl[0] : 0, new Uint8Array([subOp])));
                if (subOp === 0x80 || subOp === 0x81) {
                  stopAcked = true;
                  appendLog(`[ROM_DUMP]   ${t.name} [STOP ACKED subOp=0x${subOp.toString(16)}]`);
                }
              }
            }
            if (!stopAcked) await sleep(100);
          }
          if (st.streamBuf.length > 0) {
            appendLog(`[ROM_DUMP]   ${t.name} trailing streamBuf (${st.streamBuf.length} B): ${_jlToHex(new Uint8Array(st.streamBuf.slice(0, 32)))}`);
          }
          if (rxEnd > 0 && rxEnd < expectedTotal && !stopAcked) {
            await rcspCmd(0x24, new Uint8Array([0x81, 0x00]), 2000).catch(() => null);
          }

          const finalBytes = outBuf ? outBuf.subarray(0, rxEnd) : new Uint8Array(0);
          const calcCrc = jlCrc16(finalBytes);
          const crcOk = (rxEnd > 0 && (t.crc16 === 0 || calcCrc === t.crc16));
          appendLog(`[ROM_DUMP]   ${t.name} DONE: ${rxEnd}/${expectedTotal} B | crc=0x${calcCrc.toString(16).toUpperCase().padStart(4, '0')} expected=0x${t.crc16.toString(16).toUpperCase().padStart(4, '0')} match=${crcOk}`);

          if (rxEnd > 0) {
            needResetBeforeNext = true;
            const saveResp = await _bfmFetchTimed(`${apiBase}/api/dials/save_rom_dump`, {
              method: 'POST', headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                watch_name: watchName, watch_mac: targetMac, merge: true,
                flash_info: flashInfo, directory: dirEntries,
                files: [{
                  name: t.name, size: expectedTotal || t.size, crc16: t.crc16, ver: t.ver, bg: t.bg,
                  b64: _jlBytesToB64(finalBytes)
                }]
              })
            }, 60000);
            lastSaveRes = await saveResp.json();
          } else {
            appendLog(`[ROM_DUMP]   Skip saving 0-byte failed read for ${t.name}`);
          }
          await flushDiskLog(false);
        }

        appendLog(`[ROM_DUMP ALL DONE] Saved count=${lastSaveRes?.saved_count ?? '?'} -> D:\\veepoo\\Charlie\\dials_library\\vee_rom_dump\\`);
        await flushDiskLog(false);
        return lastSaveRes;
      } catch (err) {
        console.warn('[MIL-SPEC HANDLED FAULT] dumpCharlieWatchRomDials:', err);
        appendLog(`[ROM_DUMP ERROR] ${err.message || err}`);
        await flushDiskLog(false);
        return { ok: false, error: err.message || String(err) };
      } finally {
        close();
      }
    }

    async function uploadCharlieDial(kind, dialId, transport) {
      const logEl = document.getElementById('dialUploaderReportLog');
      const appendLog = (msg) => {
        if (logEl) {
          logEl.textContent += `\n${msg}`;
          logEl.scrollTop = logEl.scrollHeight;
        }
      };
      if (window._isDialUploadRunning) {
        appendLog('[BUSY] Dial transfer already in progress...');
        return;
      }
      const targetMac = (document.getElementById('selDialTargetWatchMac')?.value || '8B:DE:40:83:F6:16').trim();
      const effectiveKind = kind;
      const slotDesc = (effectiveKind === 'custom') ? 'SLOT 5 PHOTO (/WATCH000)' : ((effectiveKind === 'custom_watch') ? 'SLOT 6 CUSTOM .WATCH (/WATCH129)' : 'SLOT 6 CLOUD .WATCH');
      const useWebBle = (typeof gattServer !== 'undefined' && gattServer && gattServer.connected);
      if (useWebBle) {
        appendLog(`[WEBBLE_RCSP] Flashing ${slotDesc} dial ${dialId} over active WebBLE (${bluetoothDevice?.name || targetMac})...`);
        if (!window._jlTxChar || !window._jlRxChar) {
          try { await setupGattChannels(); } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] setupGattChannels:', e); }
        }
        const res = await uploadCharlieDialViaWebBle(effectiveKind, dialId, appendLog);
        appendLog(`[RESULT] ${JSON.stringify(res)}`);
        return;
      }
      appendLog(`[${transport.toUpperCase()}] Dispatching ${slotDesc} dial ${dialId} -> ${targetMac}...`);
      try {
        const resp = await _bfmFetchTimed(`${_charlieApiBase()}/api/dials/upload`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ dial_kind: effectiveKind, dial_id: dialId, transport: transport, watch_mac: targetMac })
        }, 120000);
        const res = await resp.json();
        appendLog(`[RESULT] ${JSON.stringify(res)}`);
      } catch (e) {
        console.warn('[MIL-SPEC HANDLED FAULT] uploadCharlieDial:', e);
        appendLog(`[ERROR] ${e.message}`);
      }
    }

    async function deleteCharlieCustomDial(dialId) {
      try {
        await fetch(`${_charlieApiBase()}/api/dials/custom/delete`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id: dialId })
        });
        await loadCharlieDialLibrary();
      } catch (e) {
        console.warn('[MIL-SPEC HANDLED FAULT] deleteCharlieCustomDial:', e);
      }
    }

    async function syncWatchWorkouts0xD3D4(silent = false) {
      if (txCharacteristic && gattServer && gattServer.connected) {
        window._d4WorkoutBuffer = [];
        const waitD4 = _waitForBleStream('_d4WorkoutResolve', 12000, 1800);
        const cmd = new Uint8Array(20);
        cmd[0] = 0xD3; cmd[1] = 0x01; cmd[2] = 0x00;
        await sendCommandBytes(cmd);
        await waitD4;
        if (window._d4WorkoutBuffer.length > 0) {
          try {
            await fetch(`${_charlieApiBase()}/api/workouts/ingest`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                frames_hex: window._d4WorkoutBuffer,
                user_uid: window.activeUserUid || 'USR-9482-01',
                device_id: window._connectedWatchId || 'VEE_5010'
              })
            });
          } catch (e) { console.warn('[MIL-SPEC HANDLED FAULT] 0xD4 ingest:', e); }
        }
      } else if (!silent) {
        logLCARS('[WALK MODE 0xD3/0xD4] Watch not connected via WebBLE; refreshing stored workout sessions from SQLite.', 'sys');
      }
      await loadWorkoutSessions();
    }

    async function loadWorkoutSessions() {
      const tbody = document.getElementById('tbodyWorkoutSessions');
      if (!tbody) return;
      try {
        const uidW = encodeURIComponent(window.activeUserUid || localStorage.getItem('bfm_active_user_uid') || 'USR-9482-01');
        const resp = await _bfmFetchTimed(`${_charlieApiBase()}/api/workouts?user_uid=${uidW}&_t=${Date.now()}`, { cache: 'no-store' }, 2500);
        if (!resp.ok) return;
        const data = await resp.json();
        const sessions = Array.isArray(data.sessions) ? data.sessions : [];
        if (sessions.length === 0) {
          tbody.innerHTML = '<tr><td colspan="7" style="padding: 10px; text-align: center; color: #64748b;">[NO WORKOUT SESSIONS RECORDED]</td></tr>';
          return;
        }
        tbody.innerHTML = sessions.map(s => {
          const mins = Math.round((s.duration_sec || 0) / 60);
          return `<tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 6px 8px; font-weight: 800; color: #059669;">${_escapeHtml(s.sport_name || 'Walk')}</td>
            <td style="padding: 6px 8px; font-family: monospace;">${_escapeHtml(String(s.start_time || '').replace('T', ' ').slice(0, 16))}</td>
            <td style="padding: 6px 8px;">${mins} min</td>
            <td style="padding: 6px 8px; font-weight: bold;">${(s.steps || 0).toLocaleString()}</td>
            <td style="padding: 6px 8px;">${Number(s.distance_km || 0).toFixed(2)} km • ${Math.round(s.kcals || 0)} kcal</td>
            <td style="padding: 6px 8px;">${s.avg_hr || 0} bpm • ${s.sample_count || s.record_count || 0} samples (60/hr)</td>
            <td style="padding: 6px 8px;"><button class="lcars-btn btn-ice" style="padding: 2px 8px; font-size: 0.72rem;" onclick="inspectWorkoutInHourExpand('${_escapeHtml(s.start_time)}')">🔍 1-HR ZOOM</button></td>
          </tr>`;
        }).join('');
      } catch (e) {
        console.warn('[MIL-SPEC HANDLED FAULT] loadWorkoutSessions:', e);
      }
    }

    async function inspectWorkoutInHourExpand(startIso) {
      if (!startIso) return;
      const clean = String(startIso).replace(' ', 'T');
      const dPart = clean.slice(0, 10);
      const tPart = clean.slice(11, 16) || '12:00';
      switchTab('reports');
      await toggleTallChartHourExpand({ date: dPart, time: tPart });
    }

    if (typeof document !== 'undefined') {
      document.addEventListener('DOMContentLoaded', () => {
        loadCharlieFamilyProfiles();
        loadWorkoutSessions();
        renderCharlieDialCanvas();
      });
    }

</script>


    <!-- POINT-IN-TIME INTAKE & MEDICATION DRILL-DOWN CARD MODAL -->
    <div id="modalIntakePointCard" style="display: none; position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: rgba(0,0,0,0.65); z-index: 10000; align-items: center; justify-content: center;">
      <div style="background: #ffffff; border-radius: 8px; width: 92%; max-width: 480px; padding: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); border: 2px solid #0284c7; color: #0f172a; font-family: inherit;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 12px;">
          <div style="display: flex; align-items: center; gap: 8px;">
            <span id="intakeCardIcon" style="font-size: 1.4rem;">■</span>
            <strong id="intakeCardTitle" style="font-size: 1.1rem; color: #0f172a;">MEAL INTAKE DETAIL</strong>
          </div>
          <button onclick="closeIntakePointCard()" style="background: none; border: none; font-size: 1.4rem; cursor: pointer; color: #64748b;">&times;</button>
        </div>
        <div id="intakeCardBody" style="font-size: 0.9rem; line-height: 1.5; color: #334155;">
          <!-- Dynamically populated -->
        </div>
        <div style="margin-top: 16px; display: flex; justify-content: flex-end;">
```

---

## Appendix D: `BFM2` & `BFM3` Unified Chronometer Geometry & Color Specifications

### D.1 Mathematical Mapping of the 330-Degree Perimeter Glucose Arc

Let canvas center be $(C_x, C_y) = (120, 142)$ and groove radius $R = 105\text{ px}$ (spanning $r=96\text{ px}$ inner border to $r=114\text{ px}$ outer border). Glucose $g$ is clamped to $[60, 200]\text{ mg/dL}$ and mapped clockwise from bottom-left ($195^\circ$, i.e. 6:30 position) through 9, 12, and 3 o'clock to bottom-right ($525^\circ$, i.e. 5:30 position):

$$
\theta(g) = 195^\circ + \left(\frac{\operatorname{clamp}(g, 60, 200) - 60}{140}\right) \cdot 330^\circ
$$

| Clinical Zone | Range (`mg/dL`) | Angular Span | Polar End Angles | Active Color (`BFM2` / `BFM3`) |
| :--- | :---: | :---: | :---: | :--- |
| **Zone 0 (Hypo)** | `60 – 70` | `23.57°` | `195.0° -> 218.6°` | `#ef4444` (`#dc2626` text on BFM3) |
| **Zone 1 (Target)** | `70 – 160` | `212.14°` | `218.6° -> 430.7°` | `#22c55e` (`#15803d` text on BFM3) |
| **Zone 2 (Elevated)** | `160 – 180` | `47.14°` | `430.7° -> 477.9°` | `#facc15` (`#b45309` text on BFM3) |
| **Zone 3 (High Spike)** | `180 – 200` | `47.14°` | `477.9° -> 525.0°` | `#ef4444` (`#dc2626` text on BFM3) |

### D.2 Exact `BFM2` vs `BFM3` Palette & Firmware Sprite Cutout Map

| Element / Layer | `BFM2` (Dark Clinical Blue) | `BFM3` (Inverted Clinical White) | Firmware Slot 6 Live Binding |
| :--- | :--- | :--- | :--- |
| **Canvas Background** | `#07152b` | `#f8fafc` | Static `img[0]` |
| **Bezel & Ring Borders** | `#091b36` / `#1d4ed8` / `#00d2ff` | `#e2e8f0` / `#0369a1` | Static `img[0]` |
| **Groove Channel** | `#0d2346` | `#cbd5e1` | Static `img[0]` |
| **Top 12h Time Pod** | `#091c38` (`#38bdf8` stroke) | `#091c38` (`#0369a1` stroke — dark glyph cutout!) | `rtc[0]` `'h'` `(91,52)` + `:` + `rtc[1]` `'m'` `(125,52)` (`12x18` white) |
| **Glucose Hub (9h)** | `#091c38` (`#00e5ff` stroke) | `#ffffff` (`#0369a1` stroke, `#b45309`/`#15803d`/`#dc2626`) | Host-rendered calibrated value |
| **Pulse Hub (3h)** | `#091c38` (`#fb923c` stroke) | `#ffffff` (`#c2410c` stroke) + `#0f172a` glyph pill | `heart` `%03d` `(162, 134, 36, 18)` (`12x18` white) |
| **Steps Pod (6h)** | `#091c38` (`#38bdf8` stroke) | `#ffffff` (`#0369a1` stroke) + `#0f172a` glyph pill | `step` `%05d` `(90, 212, 60, 18)` (`12x18` white) |
| **Analog Hands** | Yellow/White/Orange `(120,142)` | Black/Slate/Orange `(120,142)` | Native `WATCH337.sty` `0x19/0x1A/0x1B` untouched! |
