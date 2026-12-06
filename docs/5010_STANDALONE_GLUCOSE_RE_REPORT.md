# Model 5010 Standalone 15-Minute Glucose (`mg/dL`) Watchface Reverse-Engineering & Firmware Analysis Report

> [!IMPORTANT]
> **BFM Biometric Function Monitor — Executive Governance & Provenance Notice:** The **BFM Biometric Function Monitor** (`JVEEPOO`, Charlie R&D Release `charlie.00.01.0025`) was conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), with Corporate and Technology Sponsor **Google** (powering solutions via **Google Gemini AI**). This investigation was executed under strict non-disturbance isolation inside `D:\veepoo\Charlie\research\standalone_glucose\` while keeping Production Beta (`:8899`) and Charlie Current Release (`:8999`) `100%` untouched.

## 1. Executive Technical Verdict

**Core Question:** *Can the Veepoo Model 5010 watch (`VEE 5010`, JieLi `JL701N` / `AC701N` SoC, firmware `00.16.16.00`) compute and update an on-watchface `mg/dL` blood glucose readout every 15 minutes while running standalone (disconnected from a phone or PC)?*

**Empirically Verified Verdict:**

| Engineering Layer | Empirical Finding | Implication for 15-Min Watchface `mg/dL` |
| :--- | :--- | :--- |
| **On-Watch Glucose Estimation MCU** | Confirmed inside `vpprotocol` (`vp_bu.java`, `vp_j.java`, `vp_ar.java`): the Model 5010 MCU **computes blood glucose locally every 5 minutes** inside `fiveMinuteData` (`uint16`: lower `13` bits `/ 100.0` = `mmol/L`, upper `3` bits = risk level; converted to `mg/dL` via `mmol/L * 18.0182`). | Raw glucose estimation already runs autonomously on the watch MCU without phone-side JNI processing. |
| **Android `libnative-lib.so`** | Audited all `535` defined ELF64 symbols in `jniLibs/arm64-v8a/libnative-lib.so` (`2,011,512 B`) and `JNIChange.java`. Only `4` JNI functions exist (`hrvAnalysisReport`, `ecgDetectEntry`, `ecgFilter`, `stringFromJNI` from `/Users/veepoo/Documents/SVN/Public_resorces/Android_SO/CSO/...`). | Android native C++ handles **only** Lead-I ECG filtering and HRV Lorenz analysis; it performs zero glucose math. |
| **JieLi Official SDK AARs** | Audited all `4` AARs via `javap` (`JL_Watch_V1.13.1`, `jl_rcsp_V0.7.2`, `jl_bt_ota_V1.10.0`, `BmpConvert_V1.6.0` — `51` classes inspected). Found `0` blood-glucose RCSP commands or watchface widget APIs. | Zhuhai JieLi's upstream RCSP protocol (`0000AE00`) does not define a glucose `.sty` binding. |
| **`.watch` / `.sty` Corpus (`11` Dials + `SIDEBAR.bin`)** | Audited all `11` `.watch` containers and `SIDEBAR.bin`. Discovered `btn_bg` (`0x08` UI button in `240X284JL175.watch`) and `blood` (`0x0f` UI number `%d` in `284JL334.watch`). Visual verification against `284JL334_preview.png` proves **`blood` renders SpO2 (`98%`), NOT blood glucose**. | Stock `.watch` `.sty` widgets bind only a fixed C lookup table (`rtc`, `step`, `heart`, `cal`, `dist`, `bat`, `bat_pre`, `ble`, `weather`, `u_weath`, `wea_map`, `week`, `sprg`, `ampm`, `blood` [SpO2], `btn_hr`, `btn_spt`, `btn_bg`, `strpic`, `text`, `none`). |
| **Model 5010 `update.ufw` (`00.10.03`) Firmware & Bootloader** | Retrieved official Veepoo OTA+UI package `J10W_5010_00100300_OTA_UI_230421_22.zip` (`10,115,304 B`, MD5 verified) from `https://www.vphband.com:9001/api/Version/GetVersionForSport`. Unpacked all `12` JieLi `JL701N` UFW v4 sections and `flash.bin` SDFile directory (`uboot.boot`, `isd_config.ini`, plaintext `21,640 B` `pi32v2` `user_api.bin`, plus vendor-key-encrypted `app_dir_head` & `new_res.bin`). | Because `app_dir_head` (`flags=0x0000ff81`) uses a non-public JieLi `enc_key` enforced by `ota.bin`, unauthorized `.ufw` flashing via BLE is blocked and full standalone MCU patching requires either OEM firmware rebuild or physical external Quad-SPI flash inspection (`PC01..PC08`). |
| **Fastest Zero-Reflash Dynamic Channel (BLE-Assisted)** | Inspected `vp_f.vp_c` & `operate/parse/weather/vp_a.java`: Veepoo's `0xC8` Weather protocol encodes `temperatureF` as `(sign_byte, uint8 |val|)` (`0..255`), which maps losslessly to integer `40..255 mg/dL` and drives `u_weath` widgets on `.watch` dials (`WATCH337.watch`). | Enables **~20-byte, 15-minute `mg/dL` dial updates without reflashing `20 KB–150 KB` `.watch` files**, though it requires a periodic phone/BFM BLE weather packet rather than running purely phone-less. |

---

## 2. Reverse-Engineered Watch Architecture & Execution Stack

### 2.1 Dual-Stack BLE Architecture on Model 5010

The Model 5010 exposes two independent GATT services over BLE:

| Service UUID Layer | Owner & Codebase | Characteristics & Auth | Responsibilities |
| :--- | :--- | :--- | :--- |
| **`F0080001-0451-4000-B000-000000000000`** | Shenzhen Veepoo Custom Wrapper (`vpprotocol-2.3.96.15.aar`) | Write `F0080002` / Notify `F0080003` (Device password auth) | Biometric sync (`0xDF` / `OriginData3` 5-min records, `0x89` manual glucose & calibration, `0x9E` / `0xA7` multi-channel vitals, `0xC8` weather push, device function flags). |
| **`0000AE00-0000-1000-8000-00805F9B34FB`** | Zhuhai JieLi RCSP (`jl_rcsp_V0.7.2`, `JL_Watch_V1.13.1`) | Write `AE01` / Notify `AE02` (`SAFER+` 16-byte challenge-response) | External SPI FatFS browse/read/write (`0x24`), `.watch` custom dial slots (`/WATCH*`, `/BGP_W000`, `/BGP_W001`), active dial switch (`0xD6`), OTA transport (`CMD_OTA_* = 0xE1..0xE8`). |

### 2.2 JieLi `JL701N` Bootloader, Pinout, and `pi32v2` Code Analysis (`update.ufw`)

Querying Veepoo's OTA endpoint discovered inside `com/veepoo/protocol/operate/vp_bt.java`:

`GET https://www.vphband.com:9001/api/Version/GetVersionForSport?type=android&devicetype=5010&testVersion=00.16.16.00`

returned the official Model 5010 `OTA_UI` bundle **`J10W_5010_00100300_OTA_UI_230421_22.zip`** (`10,115,304 B`, `MD5 = 9baf8af19fdbacdfe129b9a879acd37a`). Unpacking the outer Zhuhai JieLi UFW v4 header (`0x40`-byte header + twelve `80`-byte records XOR-decoded via JieLi's `0xFFFF` CRC-16/CCITT polynomial `0x1021` stream) yielded all `12` firmware container entries:

| Index | Entry Name | Offset (Hex) | Size (Bytes) | Decodability & Structural Role |
| :---: | :--- | :--- | ---: | :--- |
| `0` | `info.log` | `0x0000400` | `0` | Empty build log placeholder |
| `1` | `uboot.version` | `0x0000400` | `32` | Bootloader version descriptor |
| `2` | `res.bin` | `0x0000420` | `7,513,664` | SDFile container holding `new_res.bin` (`7,513,600 B`, `flags=0x1ff02`, vendor stream-scrambled UI pack: `KONE`, `FONT`, `SIDEBAR`, `WATCH*`) |
| `3` | `isd_config.ini` | `0x072AA60` | `1,154` | JieLi Download Tool board pinout/flash configuration (encrypted copy; plaintext TLV copy embedded inside `flash.bin[0xF93..0x1045]`) |
| `4` | `v_ota.bin` | `0x072AF00` | `64` | OTA descriptor header |
| `5` | `ota.bin` | `0x072AF40` | `83,298` | `ble_app_ota.bin` recovery/OTA loader (`flags=0x41`) |
| `6` | `script.ver` | `0x073F4C0` | `27` | Build verification token |
| `7` | `flash.bin` | `0x073F4E0` | `1,556,480` | Dual-bank primary flash image (`JL701N` SDFile root + bootloader + `user_api.bin` + `app_dir_head`) |
| `8` | `flash2.bin` | `0x08BB4E0` | `1,552,384` | Dual-bank secondary flash image (A/B failsafe OTA slot) |
| `9` | `farg.cfg` | `0x0A364E0` | `5` | Flash argument configuration |
| `10` | `blimit.bin` | `0x0A36500` | `144` | Burn-limit/protection region descriptor |
| `11` | `tail.bin` | `0x0A365A0` | `64` | Footer/tail verification block (32-byte key/signature echoed ahead of `isd_config.ini` TLV) |

#### Plaintext Hardware & Bootloader `pi32v2` Disassembly Results

Decoding `flash.bin` via JieLi's `0xFFFF` SDFile directory parser exposes five root entries (`uboot.boot`, `isd_config.ini`, `user_api.bin`, `app_dir_head`, `key_mac`), from which the **plaintext** `isd_config.ini` TLV and **`user_api.bin` (`21,640 B`, magic header `0x45584150` `"EXAP"`)** reveal exact Model 5010 hardware wiring and MCU machine code:

| Artifact Source | Extracted Evidence | Verified Hardware / Firmware Fact |
| :--- | :--- | :--- |
| `flash.bin[0x0F93]` (`isd_config.ini` TLV) | `SPI=4_3_0_0`, `UTTX=PA04`, `UTBD=0x000F4240` (`1,000,000` bps) | Hardware UART debug console on pin **`PA04`** at **`1 Mbaud`**. |
| `flash.bin[0x0F93]` (`isd_config.ini` TLV) | `EX_FLASH=PC03_1A_PC08`, `EX_FLASH_IO=4_PC01_PC02_PC04_PC05_PC00`, `FORCE_4K_ALIGN=YES` | External NOR flash mapped to **`PC00..PC05, PC08`** in 4-bit Quad-SPI mode (stores FatFS `/KONE`, `/FONT`, `/SIDEBAR`, `/WATCH*`). |
| `user_api.bin` (`0x0000..0x5488`) | Header `45584150 00000000 0e2e1700 702f1700` (`EXAP`), entry vector `04820000 f83ff05d ...` (`pi32v2` `q32s` prologues `c0 ff 30 4f` / register push-pop) | Executes in **`JL701N` (`BR28`) `pi32v2` 32-bit RISC ISA** linked at flash alias `0x172E0E` / `0x172F70`. |
| `user_api.bin` (`0x42CA..0x4A65`) | `gc9307`, `veepoo lcd_drv_init ...`, `veepoo spi pin rest:%d, cs:%d, dc:%d, en:%d`, `E:\jl\codeblock\cpu\br28\ui_entry.c`, `E:\jl\codeblock\cpu\br28\ui_driver\lcd_drive\lcd_drive.c`, `E:\sdk-ui\ac701_uboot_lcd_ui_0.0.1_release\...` | Display IC is **GalaxyCore `GC9307`** (`240x284` SPI TFT). Built in **Windows Code::Blocks** on Zhuhai JieLi's `ac701_uboot_lcd_ui_0.0.1_release` SDK; Veepoo hooked `veepoo lcd_drv_init` cleanly into JieLi's `lcd_drive.c`. |
| `flash.bin` `app_dir_head` (`0x7000`) & `res.bin/new_res.bin` (`0x40`) | `flags=0x0000ff81` (bit 0 encrypted), `flags=0x0001ff02`, non-zero random-looking stream after `0xFFFF` decode | Protected by non-public Zhuhai JieLi/OEM chip `enc_key` (`key_mac` at `0x1FF000`). Full `app.bin` disassembly is cryptographically bounded in OTA distribution without OEM `enc_key` or external SPI flash dump. |

---

## 3. Glucose Calculation & `.sty` Watchface Binding Deep Dive

### 3.1 How Model 5010 Computes and Transports Glucose (`vp_j.java`, `vp_bu.java`)

Audit of `D:\veepoo\opt2_decompiled\vpprotocol\sources\com\veepoo\protocol\operate\vp_j.java` and `vp_bu.java` confirms:

1. **MCU-Resident Computation (Standalone Sensor -> Estimator):** Every 5 minutes (configurable in OEM health settings), the watch PPG sensor subsystem estimates glucose internally and writes a 16-bit packed word into `fiveMinuteData` (`OriginData3` / `0xDF` telemetry):
   - Lower 13 bits (`val & 0x1FFF`) store glucose scaled as `mmol/L * 100` (e.g., `555` = `5.55 mmol/L` = `100 mg/dL`).
   - Upper 3 bits (`(val & 0xE000) >> 13`) store `EBloodGlucoseRiskLevel` (`0 = NONE`, `1 = LOW`, `2 = MIDDLE`, `3 = HIGH`).
   - Calibration targets (single-point `vp_a(f, z)` or 3-meal fasting/post-prandial calibration `0x89 / 0x03`) are written **to the watch** via `0x89` packets so the watch MCU adjusts its own output locally.
2. **Android Native Library Verification (`libnative-lib.so`):** ELF64 dynamic symbol inspection across `arm64-v8a` and `x86_64` confirms `libnative-lib.so` exports strictly `4` JNI entry points under `com.vp.cso.hrvreport.JNIChange`: `hrvAnalysisReport`, `ecgDetectEntry`, `ecgFilter`, and `stringFromJNI` (not blood glucose).

### 3.2 Complete Watchface `.sty` `data_source` Inventory

Across all `11` `.watch` containers (`6` stock ROM dials + `5` Shape-50 cloud dials) and `SIDEBAR.bin`, `31` meaningful `.sty` widget tokens were extracted and verified:

| Category | Extracted `.sty` Tokens | Bound Hardware / Protocol Variable | Observed Units / Notes |
| :--- | :--- | :--- | :--- |
| **Time & Calendar** | `rtc`, `use_rtc`, `week`, `ampm` | RTC year/month/day/hour/min/sec & weekday | Verified in `WATCH000..337`, `SIDEBAR.bin` |
| **Ambulation & Fitness** | `step`, `cal`, `dist`, `sprg` | Pedometer steps, kcal, distance, goal progress bar | `0x07/0x00` & `fiveMinuteData` |
| **Vitals & Optical PPG** | `heart`, **`blood`** | Heart rate (`bpm`) and **SpO2% (`98%` confirmed on `284JL334_preview.png`)** | **`blood` is SpO2, NOT Blood Glucose** |
| **System & Connectivity** | `bat`, `bat_pre`, `ble`, `none`, `strpic`, `text` | Battery percent (`%d`), BLE link icon, static image/text | Verified across `WATCH012..337`, `SIDEBAR` |
| **Weather Push Channel** | `weather`, `u_weath`, `wea_map` | Veepoo `0xC8` weather payload (`WeatherEvery3Hour.temperatureF` / `temperatureC`) | `temperatureF` wire byte holds unsigned `0..255` integer |
| **Interactive Touch Buttons** | `btn_hr`, `btn_spt`, **`btn_bg`** | Launches built-in Heart Rate, Sport, or **Blood Glucose app page** inside `KONE` | Tapping `btn_bg` opens built-in Glucose UI; does not display `mg/dL` on idle dial |
| **Photo Dial Regions** | `up_pic`, `up_num`, `up_bt`, `up_bat`, `lo_pic`, `lo_num`, `lo_bt`, `lo_bat` | Slot 5 dual-position time/battery overlay widgets (`WATCH000.watch`) | Confirmed in `WATCH000` (`11111111-...` UUID) |

---

## 4. Definitive 4-Vector Matrix for 15-Minute `mg/dL` on Watchface

| Vector | Mechanism | Standalone (No Phone)? | Requires Firmware/OTA? | Zero-Reflash Dial Updates? | Engineering Verdict & Boundary |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **Vector A: Native `.sty` Glucose Binding** | Put a `.sty` `UI_NUMBER` (`0x0f`) bound to a native MCU glucose `data_source` in Slot 6 `.watch` | **Yes** | Yes (unless hidden string exists in `00.16.16.00` `KONE`) | Yes | **Blocked in stock `00.10.03`**, because neither JieLi AARs (`51` classes) nor all `11` `.watch` dials expose a glucose numeric `data_source` (`blood` = SpO2%, `btn_bg` = launcher button). Optional next check: run read-only `dump_kone_readonly.py` on live `00.16.16.00` watch `/KONE` when `:8999` is disconnected to verify whether `00.16.16.00` added a new `.sty` token. |
| **Vector B: Dynamic Weather Numeric Channel (`u_weath` via `0xC8`)** | Bake a Slot 6 `.watch` dial replacing the weather number label with `MG/DL` using **`u_weath`**, and push integer `round(mg/dL)` every 15 min as `temperatureF` over `0xC8` | No (needs periodic BLE packet) | **No** | **Yes (`~20 B` packet!)** | **Fastest Zero-Reflash Dynamic Path.** `vp_f.vp_c` sends `loUint16(\|tempF\|)` as unsigned byte `0..255`, spanning the clinical `40..255 mg/dL` band without erasing SPI NOR sectors or rewriting `150 KB` `.watch` containers. Weather page/temp °F display repurposes to glucose `mg/dL`. |
| **Vector C: Custom `JL701N` Firmware Patch (`app.bin` mod)** | Patch C `data_source` table in `app.bin` to map a new token (e.g., `glumg`) to `round(fiveMinuteData.bloodGlucose / 100.0 * 18.0182)` | **Yes** | **Yes (invasive)** | Yes | **Cryptographically & Hardware Bounded.** `update.ufw` `app_dir_head` (`flags=0x0000ff81`) is protected by OEM `enc_key`; unsigned BLE OTA images are rejected by `ota.bin`. Physical modification requires SOIC-8 SPI clip on `PC00..PC08` + JieLi `pi32v2` toolchain + checksums, carrying brick risk. |
| **Vector D: 15-Min Autonomous BFM Re-Bake (`Slot 5/6`)** | BFM/Android scheduler renders fresh Chrono PNG (`BFM2/3`) + `mg/dL` every 15 min and writes Slot 5/6 over RCSP `0x24` | No (needs BLE link) | **No** | No (rewrites dial) | **Already Operational Baseline (`charlie.00.01.0020+`)** for clean visual chronometer rendering while BLE is within range; wears SPI NOR marginally more (~96 writes/day vs Vector B's zero flash writes). |

---

## 5. Verification Matrix & Preserved Read-Only Tooling

All Phase 2 scripts and audit dumps reside exclusively in `D:\veepoo\Charlie\research\standalone_glucose\`:

| Artifact | Path | Purpose & Empirical Status |
| :--- | :--- | :--- |
| JieLi AAR Bytecode Audit | [`analyze_jieli_aars.py`](file:///D:/veepoo/Charlie/research/standalone_glucose/analyze_jieli_aars.py) / `jieli_sdk_audit.json` | Audited `51` JieLi `javap` classes + `.so` strings (`0` glucose APIs, `23` weather hits). |
| Veepoo SDK & ELF Audit | [`analyze_veepoo_stack.py`](file:///D:/veepoo/Charlie/research/standalone_glucose/analyze_veepoo_stack.py) / `veepoo_sdk_native_audit.json` | Audited `866` `vpprotocol` + `191` `vpbluetooth` Java files + `libnative-lib.so` ELF symbols (`535` symbols). |
| `.watch` & `SIDEBAR` Audit | [`analyze_watch_sty_corpus.py`](file:///D:/veepoo/Charlie/research/standalone_glucose/analyze_watch_sty_corpus.py) / `sty_datasource_corpus.json` | Parsed all `11` `.watch` containers + `SIDEBAR.bin` (`52` raw tokens; `31` meaningful `.sty` bindings). |
| Firmware `update.ufw` Unpacker | [`analyze_5010_firmware.py`](file:///D:/veepoo/Charlie/research/standalone_glucose/analyze_5010_firmware.py) / `firmware_5010_re_audit.json` | Unpacked all `12` UFW v4 sections, decoded `flash.bin` SDFile + `isd_config.ini` + `user_api.bin`, probed Veepoo OTA API. |
| Read-Only Live `KONE` Dumper | [`dump_kone_readonly.py`](file:///D:/veepoo/Charlie/research/standalone_glucose/dump_kone_readonly.py) | Ready-to-run standalone Bleak RCSP `/KONE` capture utility for `00.16.16.00` live watch comparison when `:8999` is idle. |

**Optional Next Read-Only Check (Live `00.16.16.00` `KONE` Inspection):** Once finished monitoring on Charlie (`:8999`) so BLE is free, run `D:\veepoo\tools\python\python.exe D:\veepoo\Charlie\research\standalone_glucose\dump_kone_readonly.py` to pull `/KONE` (`4,058,592 B`) read-only and verify whether firmware `00.16.16.00` exposed any `.sty` string beyond `00.10.03`.
