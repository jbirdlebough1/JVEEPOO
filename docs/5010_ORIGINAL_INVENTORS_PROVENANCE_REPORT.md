# Model 5010 Original Code & Technology Inventors Provenance Report

> [!IMPORTANT]
> **BFM Biometric Function Monitor — Executive Governance & Provenance Notice:** The **BFM Biometric Function Monitor** (`JVEEPOO`, Charlie R&D Release `charlie.00.01.0025`) was conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), with Corporate and Technology Sponsor **Google** (powering solutions via **Google Gemini AI**). This report establishes with direct binary, symbol, package, and literature evidence who actually invented every software, hardware, cryptographic, compression, and physiological layer inside the Veepoo Model 5010 smartwatch ecosystem—proving empirically that **Shenzhen Veepoo Technology Co., Ltd.** integrated third-party platforms rather than inventing the underlying technologies.

## 1. Executive Provenance Summary

Auditing all `12` JAR/AAR archives (`D:\veepoo\opt1_sdk_official\android_sdk_source\`), `3` arm64 native `.so` binaries (`libnative-lib.so`, `libopus.so`, `libopusJni.so`), `4` JieLi native `.so` libraries, `1,057` decompiled Java sources (`vpprotocol` + `vpbluetooth`), and the official Model 5010 `JL701N` firmware bundle (`update.ufw` -> `flash.bin` + `user_api.bin`) proves that Model 5010 is a **multi-vendor stack assembled from at least 14 distinct external inventors, silicon vendors, standards bodies, and academic researchers**.

| Technology Layer | True Original Inventor(s) / Upstream Owner | Empirical Proof in Project Artifacts | Veepoo's Role |
| :--- | :--- | :--- | :--- |
| **Watch MCU Silicon, ISA & UI/BLE OS** | **Zhuhai JieLi Technology Co., Ltd.** (珠海杰理科技) | `update.ufw` header `JL701N`, `flash.bin` paths `E:\jl\codeblock\cpu\br28\...`, `E:\sdk-ui\ac701_uboot_lcd_ui_0.0.1_release`, `JL_Watch_V1.13.1`, `jl_rcsp_V0.7.2`, `jl_bt_ota_V1.10.0` | Licensed SDK customer hooking `veepoo lcd_drv_init` |
| **Texture Compression Engine (`etcpack`)** | **Ericsson AB** (Ericsson Research / Media Technologies) | `BmpConvert_V1.6.0` -> `libjl_bmp_convert.so` embeds verbatim `etcpack` (`Ericsson Texture Compression (ETC) version 1.0 and 2.0`) | Bundled via JieLi AAR |
| **PackBits RLE Bitmap Compression (`RU30`)** | **Bill Atkinson / Apple Computer** (1984 MacPaint; TIFF 6.0) | Observed in `WATCH000..337` `.res` (`RU30` control-byte signed run-length encoding) | Used verbatim inside JieLi `.res` dials |
| **Embedded Watch Flash Filesystem** | **ChaN (Elm-Chan)** — Open-Source **FatFS** | `JL_Watch` -> `com.jieli.jl_fatfs.*` + `libjl_fatfs.so` managing `/WATCH*`, `/BGP_W000`, `/KONE` | Bundled via JieLi AAR |
| **TFT LCD Display Controller** | **GalaxyCore Inc.** (`GC9307` `240x284` TFT IC) | Plaintext string `gc9307` inside `flash.bin` `user_api.bin` at `0x42CA` alongside `veepoo lcd_drv_init` | Board driver pin config |
| **Android BLE Transport Stack** | **Dingjikerbo (Inuker)** — Open-Source **BluetoothKit** | `vpbluetooth-1.20.aar` runs verbatim under `com.inuker.bluetooth.library.*` (`360` classes) | Renamed/bundled as `vpbluetooth` |
| **Goodix BLE & GR551x DFU SDK** | **Shenzhen Goodix Technology Co., Ltd.** (汇顶科技) | `libble-0.5.aar`, `libcomx-0.5.jar`, `libdfu-1.5.aar`, `libfastdfu-0.5.aar` carry `com.goodix.ble.*`; `ECPUPlatform.GOODIX("汇顶")` | Bundled SDK JARs/AARs |
| **Nordic BLE DFU & McuMgr OTA** | **Nordic Semiconductor ASA** & **Apache Mynewt** | `vpno.nordicsemi.android.dfu` (`51` classes) + `com.veepoo.protocol.nordic.McuMgrOtaManager` inside `vpprotocol` | Repackaged (`no.` -> `vpno.`) |
| **Bluetrum Audio/OTA Tooling** | **Shenzhen Bluetrum Technology Co., Ltd.** (中科蓝讯) | `abpartool-release.aar` (`com.bluetrum.abpartool`) + `com.inuker...bluetrum.abota` + `ZkOtaManager` | Bundled SDK AAR |
| **Opus Audio Codec & JNI Wrapper** | **Xiph.Org Foundation / IETF RFC 6716** (Jean-Marc Valin et al.) & `vip.inode.demo` | `libopus.so` (`405` exported `opus_*` C symbols) + `libopusJni.so` (`Java_vip_inode_demo_opusaudiodemo_utils_OpusUtils_*`) | Unmodified open-source `.so` + demo JNI |
| **JSON Serialization** | **Google Inc.** (`Gson 2.2.4`) | `gson-2.2.4.jar` (`153` classes under `com.google.gson.*`) | Unmodified Google library |
| **SAFER+ RCSP Auth Cipher** | **James L. Massey, Gurgen H. Khachatrian, Melsik K. Kuregian** (1998) / Bluetooth SIG E1 | `libjl_auth.so` & `libjl_ota_auth.so` (`RcspAuth` 16-byte challenge-response on `AE01/AE02`) | Executed via JieLi auth blob |
| **CRC-16 / XMODEM & Modbus** | **Ward Christensen & Chuck Forsberg** (XMODEM/CRC-16) | `_Z5CRC16PKvjt` in `libjl_crc.so`, `0x1021` CCITT UFW stream XOR, JieLi `.watch` `crc16` headers | Standard checksum primitives |
| **PPG, SpO2, ECG, QTc, PWTT & eA1C** | **Hertzman** (1937), **Aoyagi** (1974), **Einthoven** (1901), **Bazett** (1920), **Geddes/Payne**, **Nathan et al.** (2008 ADAG) | Optical multi-wavelength PPG + Lead-I ECG (`App_EcgNotchFilter.cpp`, `HRV_lorenz_detection.cpp`) | Empirical regression calibration & `0xF008` mobile app |

---

## 2. Layer-by-Layer Empirical Provenance Analysis

### 2.1 Smartwatch Silicon, RTOS, and Display Stack (Zhuhai JieLi & GalaxyCore)

Inspection of `D:\veepoo\Charlie\research\standalone_glucose\ota_5010\extracted\flash.bin` (from Veepoo's official OTA archive `J10W_5010_00100300_OTA_UI_230421_22.zip`) proves directly from plaintext firmware strings:

1. **Zhuhai JieLi `JL701N` (`AC701N` / `BR28`) Platform:** The UFW header identifies the MCU silicon as `JL701N`, powered by JieLi's `pi32v2` (`q32s`) 32-bit RISC architecture.
2. **Upstream JieLi Source Tree Paths in Binary:** Unencrypted `user_api.bin` (`21,640 B`, `EXAP` header) retains literal Windows Code::Blocks compilation paths:
   - `E:\jl\codeblock\cpu\br28\ui_entry.c`
   - `E:\jl\codeblock\cpu\br28\ui_driver\lcd_drive\lcd_drive.c`
   - `E:\jl\codeblock\lib\ui\ui_draw_arc.c`
   - `E:\sdk-ui\ac701_uboot_lcd_ui_0.0.1_release\ac701_uboot_lcd_ui_0.0.1\cbp_out\lib\imd\imd.c` (plus `imd_mcu.c`, `imd_rgb.c`, `imd_spi.c`)
3. **GalaxyCore Display Driver Hook:** At `user_api.bin` offset `0x42CA..0x43A0`, Veepoo's board integration calls `veepoo lcd_drv_init ...` to initialize the **GalaxyCore `GC9307`** LCD controller over Quad-SPI (`PC00..PC08`), plugging into JieLi's `imd` display engine.
4. **Upstream JieLi Android & Native Libraries:** The Veepoo SDK redistributes four unmodified Zhuhai JieLi AAR modules: `JL_Watch_V1.13.1_11214-release.aar`, `jl_rcsp_V0.7.2_527-release.aar`, `jl_bt_ota_V1.10.0_10931-release.aar`, and `BmpConvert_V1.6.0_10604-release.aar` (containing native C++ `libjl_fatfs.so`, `libjl_pack_format.so`, `libjl_auth.so`, `libjl_crc.so`, `libjl_ota_auth.so`, and `libjl_bmp_convert.so`).

### 2.2 Texture Compression, Filesystem, Cryptography & Checksums

| Upstream Algorithm / Standard | Year / Originators | Exact Binary / Code Footprint in Veepoo Stack |
| :--- | :--- | :--- |
| **Ericsson Texture Compression (`etcpack` ETC1 / ETC2)** | Ericsson AB (Jacob Ström, Tomas Akenine-Möller et al.) | `libjl_bmp_convert.so` embeds verbatim `etcpack` CLI help (`etcpack -f RGBA8 img.tga img.pkm`, `ETC2CompressRawData`, `Compresses and decompresses images using the Ericsson Texture Compression (ETC) version 1.0 and 2.0`). |
| **PackBits RLE (`RU30`)** | Bill Atkinson / Apple Computer (MacPaint, 1984); Aldus/Adobe TIFF 6.0 | `.res` sprite blocks in all `.watch` files begin with `"RU30"` headers and decode using standard signed-control-byte PackBits (`0..127` literal run, negative `-n` repeat run). |
| **FatFS Embedded Filesystem** | ChaN (Elm-Chan, Japan, open-source BSD-style) | Managed on-watch external SPI NOR flash (`/WATCH000..337`, `/SIDEBAR`, `/FONT`, `/KONE`, `/BGP_W000`, `/BGP_W001`) and wrapped via `com.jieli.jl_fatfs.FatFileSystem` + `libjl_fatfs.so`. |
| **SAFER+ Block Cipher / Bluetooth E1** | James L. Massey, Gurgen H. Khachatrian, Melsik K. Kuregian (1998, Cylink / Armenian Academy of Sciences) | `RcspAuth` (`libjl_auth.so` & `libjl_ota_auth.so`) challenges BLE peers over `0000AE01/AE02` using SAFER+ (`E1`-equivalent 128-bit challenge encryption). |
| **CRC-16/XMODEM & CRC-16/CCITT (`0x1021`)** | Ward Christensen / Chuck Forsberg (1977–1986) | Used in JieLi UFW `0xFFFF` stream decoding, `libjl_crc.so` (`_Z5CRC16PKvjt`), and `.watch` / `.res` block verification. |

### 2.3 Android BLE Stack & Multi-Vendor Silicon Libraries (`vpbluetooth` & `jar_base`)

Decompiling `D:\veepoo\opt1_sdk_official\android_sdk_source\` proves `vpbluetooth-1.20.aar` and `jar_base` rely heavily on open-source and competitor chip SDKs:

1. **Dingjikerbo (`Inuker`) `BluetoothKit`:** `vpbluetooth-1.20.aar` contains **`360` classes under `com.inuker.bluetooth.library.*`**, originally authored as the open-source Android **BluetoothKit** library by developer Dingjikerbo (`inuker`). Veepoo appended JieLi and Bluetrum subpackages (`com.inuker.bluetooth.library.jieli.*`, `com.inuker.bluetooth.library.bluetrum.abota.*`) inside `inuker`'s package namespace.
2. **Nordic Semiconductor ASA (`vpno.nordicsemi.android.dfu` & `McuMgr`):** `vpprotocol-2.3.96.15.aar` embeds **`51` classes** from Nordic Semiconductor's open-source Android-DFU-Library (`no.nordicsemi.android.dfu` -> `vpno.nordicsemi.android.dfu`, BSD 3-Clause) alongside `McuMgrOtaManager` (Apache Mynewt SMP/McuMgr).
3. **Shenzhen Goodix Technology (`com.goodix.ble.*`):** `jar_base` ships four Goodix SDK libraries (`libble-0.5.aar` `83` classes, `libcomx-0.5.jar` `88` classes, `libdfu-1.5.aar` `87` classes, `libfastdfu-0.5.aar` `24` classes) corresponding to `ECPUPlatform.GOODIX("汇顶")`.
4. **Shenzhen Bluetrum (`abpartool` & `ZkOtaManager`):** `jar_core` includes `abpartool-release.aar` (`com.bluetrum.abpartool`) paired with `com.veepoo.protocol.zk.ZkOtaManager` for Bluetrum-based wearables.
5. **Xiph.Org Foundation `libopus.so` & Google `Gson`:** Audio voice features embed unmodified **Opus** (`RFC 6716`, invented by Jean-Marc Valin, Koen Vos, Timothy B. Terriberry, Xiph.Org/IETF, `405` C symbols in `libopus.so`) paired with an unaltered GitHub demo JNI wrapper (`Java_vip_inode_demo_opusaudiodemo_utils_OpusUtils_*` inside `libopusJni.so`), plus **`gson-2.2.4.jar`** by Google (`153` classes).

### 2.4 Physiological Sensing & Clinical Equations

Every physiological modality displayed by Model 5010 and **BFM Biometric Function Monitor** traces to peer-reviewed biomedical physics and cardiology discoveries—not proprietary smartwatch algorithms:

| Physiological Modality | Foundational Inventors & Year | Clinical Standard / Equation |
| :--- | :--- | :--- |
| **Reflective Photoplethysmography (PPG)** | **Alrick B. Hertzman** (1937–1938, St. Louis University) | Optical Beer-Lambert pulsatile capillary volume absorption |
| **Pulse Oximetry (SpO2%)** | **Takuo Aoyagi** (1974, Nihon Kohden) | Dual-wavelength Red/IR AC/DC ratio-of-ratios (`R`) calibration |
| **Lead-I Electrocardiography (ECG)** | **Willem Einthoven** (1901–1903, Nobel Prize 1924) | Differential bipolar limb biopotential waveform (`P-QRS-T`) |
| **Corrected QT Interval (QTc)** | **Henry Cuthbert Bazett** (1920) | `QTc = QT / sqrt(RR)` cardiac repolarization normalization |
| **Optical Pulse Transit / PWTT BP** | **L. A. Geddes, B. Gribbin, R. A. Payne** (late 20th century) | Empirical arterial pulse wave velocity vs. cuff-less SBP/DBP regression |
| **Estimated Average Glucose / eA1C** | **David M. Nathan et al.** (ADAG Study Group, *Diabetes Care*, 2008) | `eAG (mg/dL) = 28.7 * A1C - 46.7` |
| **HRV Poincaré / Lorenz Plot** | **Henri Poincaré** (nonlinear state space) & modern clinical HRV task force (1996) | `SD1`, `SD2`, `R-R(n)` vs. `R-R(n+1)` autonomic balance geometry |

---

## 3. Exact Scope of Shenzhen Veepoo Technology Co., Ltd.

Empirical code and binary analysis cleanly bounds **what Shenzhen Veepoo Technology Co., Ltd. actually authored** atop the upstream foundations above:

1. **Custom `0xF008` BLE Protocol Framing (`com.veepoo.protocol.*`):** Defined the 20-byte proprietary GATT command/notification grammar (`0xF0080001..0003`) wrapping step, sleep, HR, BP, SpO2, temperature, 5-minute `OriginData3`, `0x89` glucose calibration/detection, and `0xA7` multi-channel packets.
2. **Android ECG / HRV C++ Library (`libnative-lib.so`):** Authored `App_EcgNotchFilter.cpp`, `ECGNotchFilter.cpp`, `HRV_lorenz_detection.cpp`, and `ecg_detect.cpp` (compiled under `/Users/veepoo/Documents/SVN/Public_resorces/Android_SO/CSO/app/src/main/cpp/` with Android NDK r23 Clang 12.0.8) exposed via `com.vp.cso.hrvreport.JNIChange`.
3. **OEM Hardware Bring-Up & Empirical PPG Glucose Heuristics:** Integrated off-the-shelf optical AFEs, GalaxyCore `GC9307` displays (`veepoo lcd_drv_init` in `user_api.bin`), and Zhuhai JieLi `JL701N` SoCs into consumer wrist-worn enclosures running empirical optical-to-metabolic regression tables calibrated against user fingerstick entries.

---

## 4. Verification Sources Audited

All claims in this report were verified directly against repository binaries and decompiled sources in `D:\veepoo\`:

- [`veepoo_sdk_native_audit.json`](file:///D:/veepoo/Charlie/research/standalone_glucose/veepoo_sdk_native_audit.json) (`libnative-lib.so`, `libopus.so`, `libopusJni.so`, `12` JAR/AAR manifests, `1,057` Java files)
- [`jieli_sdk_audit.json`](file:///D:/veepoo/Charlie/research/standalone_glucose/jieli_sdk_audit.json) (`JL_Watch`, `jl_rcsp`, `jl_bt_ota`, `BmpConvert` + `etcpack` strings)
- [`firmware_5010_re_audit.json`](file:///D:/veepoo/Charlie/research/standalone_glucose/firmware_5010_re_audit.json) (`update.ufw`, `flash.bin` `isd_config.ini`, `user_api.bin` `gc9307` / `veepoo lcd_drv_init` / JieLi paths)
