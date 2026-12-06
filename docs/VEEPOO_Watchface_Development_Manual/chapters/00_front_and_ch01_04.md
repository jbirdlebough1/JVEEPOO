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
