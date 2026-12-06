# Veepoo Model 5010 Optical PPG Sensor Deep-Dive, Official Datasheets, Literature & Global Dev Groups

> [!IMPORTANT]
> **BFM Biometric Function Monitor — Executive Governance & Evidence Attribution:** The **BFM Biometric Function Monitor** (`JVEEPOO`, Charlie R&D Release `charlie.00.01.0028`) was conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), with Corporate and Technology Sponsor **Google** (powering solutions via **Google Gemini AI**). This monograph isolates and documents the **optical photoplethysmography (PPG) sensor subsystem** inside the Veepoo Model `5010` smartwatch ecosystem—identifying the true semiconductor designers, official datasheets, Beer-Lambert optical physics, peer-reviewed clinical literature (2007–2026), and all active global developer groups working on compatible wearable optical systems.

---

## 1. Executive Designer Attribution: Who Actually Designed the Optical Sensor?

Although the Veepoo Model `5010` exposes optical health features through Shenzhen Veepoo Technology's `0xF008` BLE protocol (`blood_glucose_tag = 4`, `spo2_type = 1`, `hrv_type = 1`, `blood_comp = true`, `bp_support = true`, `hr_continuous = true`), **Veepoo did not design the underlying silicon Analog Front-End (AFE) or optoelectronic dies**. Like most Shenzhen ODM smartwatches, the optical subsystem separates cleanly into three independent design layers:

| Optical Stack Layer | True Silicon / Physics Designers | Part Numbers & Ecosystem Evidence | Epistemic Classification |
| :--- | :--- | :--- | :--- |
| **1. Ultra-Low-Power PPG AFE + Companion Optical Package** | **Chengdu Weikexin Microelectronics Co., Ltd.** (**Vcare / 维客昕微**, Chengdu, China — founded Dec 11, 2013; Chairman **Li Bo / 李波**) | **`VC9201`** (`QFN-16` AFE, I2C `0x33`) + **`VP60A` / `VP60A2`** multi-LED optical module; earlier **`VC31`/`VC31B`** & **`VC30F`** | Primary Veepoo Ecosystem Silicon (`vc9201+vp60a2` & Bangle.js 2 lineage) |
| **2. Broadband PIN Photodiodes & Integrated Biometric Emitters** | **ams-OSRAM AG** (Premstätten, Austria / Regensburg, Germany) | **`SFH 2703`** (`400–1100 nm` broadband silicon PIN PD) and **`BIOFY SFH 7072`** (Green/Red/IR LEDs + Dual PDs + optical barrier) | Primary Optoelectronic Component Supply (`AN147` architecture) |
| **3. Co-Deployed Veepoo Ecosystem Multi-Modal AFEs** | **Shenzhen Goodix Technology** (**汇顶科技**), **Jiangsu Tianyi Hexin Electronics** (**TYHX / 天易合芯**), & **Texas Instruments** (open benchmark) | Goodix **`GH3220`** / **`GH3026`** / **`GH3018`**, TYHX **`HX3690Q`**, TI **`AFE4404` / `AFE4490`** (`vpprotocol` `ECPUPlatform.GOODIX("汇顶")`) | Co-Deployed ODM AFEs & Open Reference Silicon |
| **4. Dual-PD Watch Backplate Module Integration** | **Shenzhen Veepoo Technology Co., Ltd.** & lens molders | **`Dual PD-VP555ER`** / OEM watch backplate (multi-LED + Fresnel lens + `0xF008` empirical glucose/lipid calibration wrapper) | OEM Packaging & Firmware Calibration Layer *(requires physical teardown to read bare-die laser marking on individual unit)* |

---

## 2. Primary Veepoo Optical PPG Designer: Chengdu Weikexin (`Vcare`) `VC9201` + `VP60A2`

**Chengdu Weikexin Microelectronics Co., Ltd. (`成都维客昕微电子有限公司`, brand Vcare)** was founded on **December 11, 2013** in Chengdu, China (legal representative/chairman **Li Bo / 李波**) specifically to build ultra-low-power mixed-signal PPG AFEs for wearable wrist and ring biometrics. Their sensor progression runs from **`VC31` / `VC31B`** (famously adopted by the open-source **Espruino Bangle.js 2**) and **`VC30F`** (common in BLE health rings) to **`VC9201` + `VP60A2`** (widely deployed in Veepoo/`H Band` and rugged health smartwatches).

### 2.1 Electrical & Architectural Specifications (`VC9201` + `VP60A2`)

| Parameter | Verified Datasheet Specification | Clinical / Firmware Significance |
| :--- | :--- | :--- |
| **IC Package** | `QFN-16` (`3.0 mm x 3.0 mm x 0.55 mm`, exposed GND pad) | Ultra-compact footprint for wrist caseback flex PCB |
| **Supply Domains** | `AVDD = 3.0V – 3.6V`; `DVDD / VDDIO = 1.8V – 3.6V` | Compatible with `JL701N` `IOVDD` (`2.2V – 3.6V`) |
| **Power Profile** | `~10 uA @ 25 Hz` (AFE only); `~2 uA @ 1 Hz` wear-detect; `~400 nA` deep sleep | Enables 24/7 5-minute automated monitoring (`288` epochs/day) |
| **Host Interface** | `I2C` up to `400 kHz`, fixed **7-bit address `0x33`** + hardware `INT` & `RSTN` | Zero I2C conflict with `CST816D` touch (`0x15`) & IMU (`0x18/19`) |
| **Data Buffering** | Integrated **`128-byte` hardware FIFO** | Allows `JL701N` MCU to sleep between DMA/FIFO bursts |
| **Sampling Rate** | `10 Hz` to `1,000 Hz` programmable phases (`3` physical / `2` adjustable logical channels) | Supports standard HR (`25 Hz`) and fast PWV/HRV (`100–250 Hz`) |
| **LED Driver Range** | Programmable cathode sinks **`1.25 mA – 155 mA`** across Green, Red, and IR | Auto-AGC adapts across `13.5` HR / `15` SpO2 Pantone skin-tone tiers |

### 2.2 Complete `VC9201` `QFN-16` Pinout & Companion `VP60A2` Optical Mapping

| Pin No. | Signal Name | Functional Description | Companion `VP60A2` Connection / Passive Requirement |
| :---: | :--- | :--- | :--- |
| **`1`** | **`RLED`** | Red LED cathode sink (`655–660 nm` SpO2 & glucose-proxy absorption) | Driven via `1.25–155 mA` constant-current DAC |
| **`2`** | **`ILED`** | Infrared LED cathode sink (`880–940 nm` deep dermal & wear proximity) | Driven at `1 Hz` (`~2 uA`) during wrist-off detection |
| **`3`** | **`EPDN`** | External Photodiode (`PD`) cathode input | Connects to shared high-speed PIN photodiode cathode (`VP60A2`) |
| **`4, 5`** | **`AVDD`** | Analog core & TIA supply (`3.0V – 3.6V`) | Mandatory `100 nF` decoupling capacitor to `GND` |
| **`6`** | **`VDDIO`** | Digital I/O logic supply (`1.8V – 3.6V`) | Matched to `JL701N` `IOVDD`; `100 nF` decouple |
| **`7`** | **`RSTN`** | Active-low hardware reset | Tied to `VDDIO` or host MCU GPIO |
| **`8`** | **`INT`** | Interrupt output to host MCU (`FIFO watermark` / wear-state alert) | Wakes `JL701N` from `<2 uA` deep sleep |
| **`9`** | **`SCL`** | `I2C` serial clock (up to `400 kHz`) | `IOVDD` pull-up (`2.2k–4.7k ohm`) |
| **`10`** | **`SDA`** | `I2C` bidirectional data (7-bit address **`0x33`**) | `IOVDD` pull-up (`2.2k–4.7k ohm`) |
| **`11, EPAD`** | **`GND`** | Analog & power ground + exposed thermal center pad | Solid via stitching to PCB ground plane |
| **`12, 13`** | **`DVDD`** | Internal digital logic core supply | `100 nF` decoupling capacitor to `GND` |
| **`14`** | **`VCP`** | Green LED supply / charge-pump boost node | Supports higher forward voltage (`~3.1V`) of InGaN Green LEDs |
| **`15`** | **`VCH`** | Internal analog bias reference | External bypass cap per reference schematic |
| **`16`** | **`GLED`** | Green LED cathode sink (`525–535 nm` primary wrist HR/HRV emitter) | Primary waveform source for beat-to-beat PPI & stress/glucose models |

{{SVG:OPT_VC9201_PINOUT}}

---

## 3. Optoelectronic Emitter & Photodiode Window: ams-OSRAM (`SFH 2703` & `SFH 7072`)

Whether paired with a discrete AFE like Weikexin `VC9201` / TI `AFE4404` or assembled inside custom ODM modules (`VP60A2`, `VP555ER`), **ams-OSRAM AG** (resulting from the merger of ams AG and OSRAM Opto Semiconductors) supplies the benchmark optoelectronic diodes across the Shenzhen wearable supply chain:

| Part / Application Note | Category | Verified Optoelectronic Specifications | Design Significance |
| :--- | :--- | :--- | :--- |
| **`SFH 2703`** | Broadband Silicon PIN Photodiode | `400–1100 nm` spectral band; **`3.27 mm²`** radiant sensitive area (`3.2 x 2.0 x 0.6 mm` SMD); peak **`940 nm`**; responsivity `1.1 uA @ 530 nm`, `1.6 uA @ 655 nm`, `2.3 uA @ 940 nm` (`0.1 mW/cm²`, `Vr=5V`); **`0.1 nA`** typical dark current; `0.06–3.6 us` rise/fall; `2 kV` HBM ESD | High green/red/IR linearity with ultra-low dark current allows detection of micro-amp AC pulsatile PPG (`<1%` perfusion index) under melanin attenuation. |
| **`BIOFY SFH 7072`** | Integrated Multi-Chip Biomonitoring Sensor | Co-packaged Green (`~530 nm`), Red (`~660 nm`), and IR (`~940 nm`) LEDs alongside dual photodiodes and an opaque internal **optical light-barrier** | Eliminates direct internal LED-to-PD optical shunting ("crosstalk DC offset") inside low-profile wrist housings. |
| **ams-OSRAM `AN147`** (*Health Monitoring*) | Application Note Architecture | Defines **Optical Front End (OFE)** -> **Analog Front End (AFE)** -> **MCU & Motion DSP** pipeline; highlights emitter-to-PD separation distance, black optical aperture baffles, and skin-contact pressure | Directly mirrors the multi-wavelength optical chamber geometry used in Veepoo `5010` and comparable consumer PPG watches. |

{{SVG:OPT_SIGNAL_CHAIN}}

---

## 4. Co-Deployed Veepoo & Benchmark AFE Silicon Comparison

Inside `D:\veepoo\opt1_sdk_official\android_sdk_source\jar_base\`, Veepoo's SDK explicitly ships **Goodix** libraries (`libble-0.5.aar`, `libdfu-1.5.aar`, `libfastdfu-0.5.aar`) and `ECPUPlatform.GOODIX("汇顶")`, while Shenzhen ODM BOMs in the Veepoo/JieLi class also deploy **Jiangsu Tianyi Hexin (`TYHX`)** and **Texas Instruments** reference AFEs:

| Silicon Vendor & Part | Modalities | ADC / Dynamic Range | LED Driver & Power | Interface & Package | Key Technical Differentiator |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Weikexin (Vcare) `VC9201` + `VP60A2`** | Multi-LED PPG (HR, SpO2, wear-detect) | Multi-phase TIA + `128-B` FIFO | `1.25–155 mA`; `10 uA @ 25 Hz` | `I2C` (`0x33`, `400 kHz`); `QFN-16` (`3x3 mm`) | Dominant ultra-low-cost/low-power wrist AFE; Pantone skin-tone AGC |
| **Goodix `GH3220`** | **Single-Lead ECG + Multi-ch PPG + PWTT** | `24-bit` ADC; **`110 dB` PPG DR**; **`100 dB` ECG CMRR** | Programmable multi-LED + `>2 GΩ` dry ECG input | `I2C` (`1 MHz`, `0x28`) / `SPI` (`12 MHz`); `WLCSP-42` (`2.6x2.9 mm`) | True single-chip synchronous **ECG + PPG** enabling pulse-wave transit time (PWTT) cuffless BP |
| **Goodix `GH3026`** | High-sensitivity multi-ch PPG | `24-bit` ADC, dual independent sync AFEs | Dual `8-bit` DAC up to `8` LEDs (`200 mA`); `59 uA` HR / `230 uA` SpO2 | `I2C` / `SPI` | Sub-`60 uA` continuous HR & multi-PD diversity |
| **TYHX `HX3690Q`** *(Jiangsu Tianyi Hexin)* | Multi-ch PPG (HR, HRV, SpO2, wear) | **`21-bit` ADC**; **`>100 dB` DR**; `±64 uA` IDAC DC cancel; `10k–1MΩ` TIA | `3` LED ports (`8-bit`, up to `200 mA`, `8–1024 us`); `~65 uA` total @ `25 Hz`; `1.5 uA` sleep | `I2C` + `64`-sample FIFO; `QFN-16` (`3x3 mm`) | High DC ambient rejection (`±64 uA` IDAC) & open circulating v1.0 PDF datasheet |
| **Texas Instruments `AFE4404` / `AFE4490`** | Clinical Pulse Ox & Wearable PPG | `22-bit` (4404) / `22-bit` (4490) ADC with ambient DAC | `3`-LED programmable bridge/sink up to `100 mA` | `I2C` (`AFE4404`) / `SPI` (`AFE4490`) | Fully open Tier-1 TI datasheets used as academic/benchmark PPG reference designs |

---

## 5. Optical PPG Physics & Non-Invasive Glucose Signal Boundaries

Reflection-mode wrist PPG operates by injecting narrowband photons into the dermis/subcutis and sampling the back-scattered photocurrent governed by the modified **Beer-Lambert Law**:

```text
I(lambda, t) = I_0(lambda) * exp(-mu_eff(lambda) * d)
PPG(t)       = DC_static [tissue, bone, melanin, venous: 98.0% - 99.8%]
             + AC_arterial(t) [pulsatile capillary pulse: 0.2% - 2.0%]
```

| Wavelength Band | Typical Emitter | Tissue Penetration Depth | Primary Optical Absorber | Physiological Role on Model 5010 |
| :---: | :---: | :---: | :--- | :--- |
| **Green (`525–535 nm`)** | InGaN LED (`GLED`) | **`0.5 – 1.0 mm`** (superficial capillary plexus) | Oxy- & deoxy-hemoglobin (`HbO2`/`Hb`) | High SNR beat-to-beat heart rate, **HRV (`SDNN`/`RMSSD`/Lorenz)**, and pulse-morphology trend extraction; sensitive to epidermal melanin & motion shear. |
| **Red (`655–660 nm`)** | AlGaInP LED (`RLED`) | **`1.5 – 2.5 mm`** (deep dermal arterioles) | High differential `Hb` vs. `HbO2` absorption | Paired with IR to compute **Ratio-of-Ratios `R = (AC_Red/DC_Red)/(AC_IR/DC_IR)`** for **`SpO2`%**. |
| **Near-Infrared (`880–940 nm`)** | GaAs/AlGaAs LED (`ILED`) | **`2.5 – 4.0 mm`** (subcutaneous microvasculature) | `HbO2` (`>805 nm` isosbestic) + water overtone | Deep perfusion reference, wear proximity (`1 Hz` off-wrist gate), and empirical multi-wavelength regression inputs. |

**Physical Reality of Non-Invasive Glucose on Consumer `525/660/940 nm` PPG:** Weak glucose molecular overtone absorption bands sit at **`~1500–2400 nm` (SWIR/NIR)** where **`Si` PIN photodiodes (`400–1100 nm`) are blind** and water dominates absorption by orders of magnitude. Consequently, **consumer PPG watches—including Model `5010`—do not measure glucose molecules directly**. Instead, the watch's MCU (`fiveMinuteData` in `OriginData3`) combines **indirect autonomic/hemodynamic PPG surrogates** (heart rate, HRV sympathetic/parasympathetic shift, pulse-wave contour/stiffness, skin temperature, circadian time, and optional user fingerstick calibration via `0x89`) inside an empirical regression heuristic to estimate glucose trends—which aligns with why **U.S. FDA Safety Communication (Feb 21, 2024)** prohibits relying on standalone consumer smartwatches/rings for insulin dosing or clinical glucose diagnosis.

{{SVG:OPT_PHYSICS_BUDGET}}

---

## 6. Global Peer-Reviewed Scientific Literature & Regulatory Advisories (2007–2026)

| Reference | Authors / Issuer & Year | Journal / Venue | Core Contribution & Direct Relevance to Model 5010 Optical Sensing |
| :--- | :--- | :--- | :--- |
| **Classic PPG Review** *(PMID `17322588`)* | **John Allen** (2007) | *Physiological Measurement* (`28(3):R1–R39`) | Foundational mathematical & clinical reference for Beer-Lambert PPG, second-derivative contour (`SDPPG`), arterial stiffness, and autonomic pulse-wave analysis. |
| **Wearable PPG Roadmap** *(`PMC10686289`)* | **Peter H. Charlton, John Allen** et al. (2023) | *Physiological Measurement* (`44(11)`) | Global consensus roadmap covering motion artifact mitigation, multi-wavelength LED-PD geometry, contact-pressure drift, skin-tone equity, and regulatory validation. |
| **Inaccuracy Audit** *(`10.1038/s41746-020-0226-6`)* | **B. Bent, B. A. Goldstein, W. A. Kibbe, J. P. Dunn** (2020) | *npj Digital Medicine* (`3:18`) | Empirical comparison across consumer/research wearables proving motion during physical activity degrades optical PPG error by `~30%` relative to rest, while resting skin-tone differences were statistically non-significant in the tested cohort. |
| **NIR/PPG Glucose Review** *(`10.3390/s22134855`)* | **Aminah Hina & Wala Saadeh** (2022) | *Sensors* (`22(13):4855`) | Systematic survey of NIR and NIR-PPG optical glucose prototypes plus ML regression pipelines; documents why SNR, sweating, motion, and hydration confound uncalibrated optical glucose models. |
| **Dual-PPG + BIA Glucose** *(`10.3390/s22124452`)* | *Sensors* (2022) | *Sensors* (`22(12):4452`) | Demonstrates combining dual-wavelength optical PPG with **bioelectrical impedance analysis (BIA)**—matching the exact multimodal hardware capability (`blood_comp` + `body_comp`) reported by Model `5010`. |
| **AI-PPG Glucose Review** *(`10.1109/ICACSIS56558.2022.9923513`)* | IEEE ICACSIS (2022) | *IEEE ICACSIS Proceedings* | Benchmarks SVM, Random Forest, and CNN models extracting morphological PPG features for non-invasive glycemic trend classification. |
| **TinyML PPG Glucose** *(`10.1038/s41598-024-84265-8`)* | **M. Zeynali, K. Alipour, B. Tarvirdizadeh, M. Ghamari** (2025) | *Scientific Reports* (`15:581`) | Evaluates lightweight deep neural networks mapping raw PPG waveforms on resource-constrained MCU edge hardware (analogous to `JL701N` on-watch compute). |
| **Systematic NIBGM Audit** *(`10.3390/s26206572`)* | **Syed Saim Ahmed & Norbert Noury** (2026) | *Sensors* (`26(20):6572`) | PRISMA audit screening `1,143` records down to `37` studies; exposes **"shortcut learning"** (time-of-day / subject-ID memorization masquerading as glucose correlation) and proposes a `15`-point clinical reproducibility rubric. |
| **FDA Safety Warning** *(Feb 21, 2024)* | **U.S. Food & Drug Administration (FDA)** | *FDA Medical Device Safety Communication* | States explicitly **"Do Not Use Smartwatches or Smart Rings to Measure Blood Glucose Levels"**—confirming zero standalone non-invasive glucose watches hold FDA clearance (separately affirming FDA-cleared CGM watch companion displays). |

---

## 7. Global Active Developer Groups, Open-Source Repos & Engineering Discussions

Extensive cross-indexing identified **four distinct global engineering communities** actively working on identical JieLi silicon, Vcare/TYHX/Goodix PPG sensors, open smartwatch DSP, and diabetes telemetry interoperability:

### 7.1 Smartwatch Firmware, BLE Interoperability & JieLi Reverse-Engineering Groups

| Developer Group / Org | Primary Focus | Key Hardware / Sensor Targets | Direct Collaboration / Technical Relevance to `BFM` (`5010`) |
| :--- | :--- | :--- | :--- |
| **Gadgetbridge (`Freeyourgadget`)** | Open-source Android companion liberating proprietary watches from vendor clouds | Multiple BLE protocols, local SQLite storage, Zepp/Fit/HryFine/etc. | Aligned mission with **BFM Biometric Function Monitor**: zero-cloud local telemetry & BLE protocol reverse-engineering. |
| **Espruino / Bangle.js (`espruino`)** | Open-source JS/C smartwatch firmware (`BangleApps` + C HAL) | **`Vcare VC31` / `VC31B`** PPG (`jswrap_bangle.c`), `KX023` IMU, SPI TFT | Active GitHub threads documenting `VC31` register-level sample-rate overclocking (`25 -> 50+ Hz`), dark-skin AGC workarounds, and bypassing proprietary closed `Algo_Input` blobs. |
| **`kagaimiq` JieLi RE Community** | Reverse engineering **Zhuhai JieLi** MCUs, `pi32`/`pi32v2` ISA & USB UBOOT protocol | **`AC701N` / `JL701N` (`BR28`)**, `AC695X/6X`, `jl-uboot-tool`, Ghidra `pi32` | Maintains `jl-uboot-tool` and `kagaimiq.github.io/jielie` mapping JieLi chip IDs, SDFile layout, and SPI NOR flash dumping/flashing over USB DP/DM. |
| **Electronic Cats (`jieli-ble-badge-research`)** | Hardware/BLE security & OTA analysis of JieLi wearable/badge boards | JieLi BLE SoCs & vendor OTA paths | Documents SPI NOR extraction (`oem-dump.bin`) and JieLi bootloader recovery tooling. |
| **`atc1441` (`ATC_RF03_Ring`)** | BLE reverse engineering of compact **Vcare `VC30F`** optical wearables | **`Vcare VC30F`** optical PPG + RF03 smart ring GATT | Documents custom optical raw-data GATT streaming and accelerometer/PPG multiplexing on Vcare consumer hardware. |
| **`ZSWatch` & `InfiniTimeOrg`** | Complete open-source Zephyr/FreeRTOS smartwatch firmware stacks | Nordic `nRF52/53` + `MAX86141` / `HRS3300` optical PPG | Open reference code for SPI DMA LCD tearing control, I2C PPG FIFO handling, and LVGL/UI dial rendering. |

### 7.2 Open-Source Optical PPG Signal-Processing & Open-Hardware Consortia

| Project / Maintainer Group | Stack | What Their Toolboxes Provide |
| :--- | :--- | :--- |
| **Charlton PPG Group (`peterhcharlton/ppg-beats`)** | MATLAB / Open Datasets | Reference beat detectors and clinical benchmark validation across wearable PPG sensors (companion to the *2023 Wearable PPG Roadmap*). |
| **`pyPPG` (`godamartonaron/GODA_pyPPG`)** | Python | Open-source extraction of `PPG`, `PPG'`, `PPG''`, and `PPG'''` fiducial biomarkers (systolic/dicrotic notch, stiffness indices)—ideal for analyzing raw optical morphology if exposed. |
| **ProtoCentral (`HealthyPi` v4 / Move / v6)** | Open Hardware + Firmware | Open schematics & firmware combining `AFE44xx` / `MAX30001` optical PPG + ECG + skin temperature on wearable wrist/patch form factors. |
| **`NeuroKit2` & `HeartPy`** | Python (`neuropsychology/NeuroKit`, `paulvangentcom`) | Production-tested bandpass/Chebyshev filtering, artifact rejection, and Poincaré/Lorenz HRV metrics matching BFM's HRV/perfusion analytics. |

### 7.3 Open-Source Diabetes Telemetry & Experimental Optical Glucose Repos

- **Clinical CGM Interoperability Leaders:** **Nightscout Foundation (`cgm-remote-monitor`)**, **NightscoutFoundation (`xDrip`)**, and **OpenAPS (`openaps`)** maintain the global open-source diabetes telemetry ecosystem. *(Critical Engineering Consensus: Nightscout, xDrip+, and OpenAPS strictly support FDA/CE-cleared minimally invasive CGMs and publicly reject non-calibrated wrist PPG readings for automated insulin dosing due to FDA safety advisories.)*
- **Experimental Optical PPG Glucose ML Prototypes (GitHub):** Independent researchers share raw PPG + ML regression pipelines (mostly built around Maxim `MAX30102` dual Red/IR modules and scikit-learn/TensorFlow), including `Customize5773/Non-Invasive-Glucose-Monitoring-System`, `yasirsaleem502/Predict-Blood-Glucose-Level-Based-on-PPG-Signals`, and `Thunderclap-ui/Non-Invasive_Glucose_Monitoring_Tool`.

### 7.4 Consensus Findings from Developer Discussions (GitHub, Reddit, Hackaday, Hardware Forums)

1. **Closed Vendor DSP Blobs Are the Primary Bottleneck:** Across Bangle.js 2 (`VC31`), TYHX (`HX3690Q`), and Goodix (`GH3220`/`GH3026`) discussions, hardware developers consistently note that silicon vendors supply open `I2C`/`SPI` register tables or basic Arduino wrappers, but gate proprietary HR/SpO2/BP C libraries behind NDAs—pushing open firmware authors toward `NeuroKit2`/`HeartPy`/`pyPPG` bandpass + FFT peak detection.
2. **Dark-Skin & Motion Compensation Requires Multi-Channel AGC:** Forum teardowns of `VC9201 + VP60A2` rugged smartwatches and `Espruino` `VC31` discussions confirm LED drive must dynamically scale (`1.25–155 mA`) alongside a **1 Hz IR wear-detection loop** so air-gap saturation never reports phantom pulses.

---

## 8. Master Verified Technical Documentation & Source Link Directory

All external links below were probed and logged in [`optical_sensor_sources_verified.json`](file:///D:/veepoo/Charlie/research/hw_5010/optical_sensor_sources_verified.json) (direct HTTP `200`/`202`/`203` responses, canonical DOI resolvers, or browser-gated publisher DOIs marked `[DOI]`).

### 8.1 Official Silicon Datasheets & Vendor Technical Portals

- **Texas Instruments `AFE4404` Official Datasheet PDF (Rev. D):** [https://www.ti.com/lit/ds/symlink/afe4404.pdf](https://www.ti.com/lit/ds/symlink/afe4404.pdf)
- **Texas Instruments `AFE4490` Official Datasheet PDF (Rev. H):** [https://www.ti.com/lit/ds/symlink/afe4490.pdf](https://www.ti.com/lit/ds/symlink/afe4490.pdf)
- **ams-OSRAM Corporate & Optoelectronic Portal (`SFH 2703` / `SFH 7072` / `AN147`):** [https://ams-osram.com/](https://ams-osram.com/)
- **ams-OSRAM `SFH 2703` Broadband PIN Photodiode (Mouser Specs & Datasheet Portal):** [https://www.mouser.com/ProductDetail/ams-OSRAM/SFH-2703](https://www.mouser.com/ProductDetail/ams-OSRAM/SFH-2703)
- **Shenzhen Goodix Technology Official Developer Portal (`GH3220` / `GH3026`):** [https://www.goodix.com/en](https://www.goodix.com/en)
- **Jiangsu Tianyi Hexin (`TYHX`) Official Portal (`HX3690Q`):** [https://www.tianyihexin.com/](https://www.tianyihexin.com/)

### 8.2 Peer-Reviewed Scientific Papers & FDA Safety Communication

- **John Allen (2007) — *Photoplethysmography and its application in clinical physiological measurement* (PubMed `17322588`):** [https://pubmed.ncbi.nlm.nih.gov/17322588/](https://pubmed.ncbi.nlm.nih.gov/17322588/)
- **Charlton, Allen et al. (2023) — *The 2023 wearable photoplethysmography roadmap* (Open-Access `PMC10686289`):** [https://pmc.ncbi.nlm.nih.gov/articles/PMC10686289/](https://pmc.ncbi.nlm.nih.gov/articles/PMC10686289/)
- **Bent et al. (2020) — *Investigating sources of inaccuracy in wearable optical heart rate sensors* (*npj Digital Medicine*):** [https://doi.org/10.1038/s41746-020-0226-6](https://doi.org/10.1038/s41746-020-0226-6)
- **Zeynali et al. (2025) — *Non-invasive blood glucose monitoring using PPG signals with various deep learning models and implementation using TinyML* (*Scientific Reports*):** [https://doi.org/10.1038/s41598-024-84265-8](https://doi.org/10.1038/s41598-024-84265-8)
- **Hina & Saadeh (2022) — *Noninvasive Blood Glucose Monitoring Systems Using Near-Infrared Technology—A Review* (*Sensors* DOI):** [https://doi.org/10.3390/s22134855](https://doi.org/10.3390/s22134855)
- **Dual-Wavelength PPG & Bioelectrical Impedance Glucose Estimation (2022, *Sensors* DOI):** [https://doi.org/10.3390/s22124452](https://doi.org/10.3390/s22124452)
- **Ahmed & Noury (2026) — *Non-Invasive Blood Glucose Monitoring Using Machine Learning and Optical Approaches: A Systematic Literature Review* (*Sensors* DOI):** [https://doi.org/10.3390/s26206572](https://doi.org/10.3390/s26206572)
- **IEEE ICACSIS (2022) — *A Review of Non-Invasive Monitoring of Blood Glucose Levels Based on PPG Using AI* (DOI):** [https://doi.org/10.1109/ICACSIS56558.2022.9923513](https://doi.org/10.1109/ICACSIS56558.2022.9923513)
- **U.S. FDA Safety Communication (Feb 21, 2024) — *Do Not Use Smartwatches or Smart Rings to Measure Blood Glucose Levels*:** [https://www.fda.gov/medical-devices/safety-communications/do-not-use-smartwatches-or-smart-rings-measure-blood-glucose-levels-fda-safety-communication](https://www.fda.gov/medical-devices/safety-communications/do-not-use-smartwatches-or-smart-rings-measure-blood-glucose-levels-fda-safety-communication)

### 8.3 Active Open-Source Developer Group Repositories

- **Gadgetbridge (Codeberg):** [https://codeberg.org/Freeyourgadget/Gadgetbridge](https://codeberg.org/Freeyourgadget/Gadgetbridge)
- **Espruino Firmware Repository (`VC31` / Bangle.js 2):** [https://github.com/espruino/Espruino](https://github.com/espruino/Espruino)
- **Espruino Bangle.js `VC31` C Driver Source (`jswrap_bangle.c`):** [https://github.com/espruino/Espruino/blob/master/libs/banglejs/jswrap_bangle.c](https://github.com/espruino/Espruino/blob/master/libs/banglejs/jswrap_bangle.c)
- **Espruino `BangleApps` Ecosystem & Official Docs:** [https://github.com/espruino/BangleApps](https://github.com/espruino/BangleApps) | [https://www.espruino.com/Bangle.js](https://www.espruino.com/Bangle.js)
- **`kagaimiq` JieLi `pi32v2` Flasher (`jl-uboot-tool`) & Silicon Wiki:** [https://github.com/kagaimiq/jl-uboot-tool](https://github.com/kagaimiq/jl-uboot-tool) | [https://kagaimiq.github.io/jielie/](https://kagaimiq.github.io/jielie/)
- **Electronic Cats JieLi BLE Research:** [https://github.com/ElectronicCats/jieli-ble-badge-research](https://github.com/ElectronicCats/jieli-ble-badge-research)
- **`atc1441` Optical Ring Reverse Engineering (`VC30F`):** [https://github.com/atc1441/ATC_RF03_Ring](https://github.com/atc1441/ATC_RF03_Ring)
- **ZSWatch Open Zephyr Smartwatch & InfiniTime PineTime Firmware:** [https://github.com/ZSWatch/ZSWatch](https://github.com/ZSWatch/ZSWatch) | [https://github.com/InfiniTimeOrg/InfiniTime](https://github.com/InfiniTimeOrg/InfiniTime)
- **Peter Charlton `ppg-beats` & `GODA_pyPPG` Toolboxes:** [https://github.com/peterhcharlton/ppg-beats](https://github.com/peterhcharlton/ppg-beats) | [https://github.com/godamartonaron/GODA_pyPPG](https://github.com/godamartonaron/GODA_pyPPG)
- **ProtoCentral Open Biometric Hardware (`HealthyPi`):** [https://github.com/Protocentral](https://github.com/Protocentral)
- **`NeuroKit2` & `HeartPy` Signal Processing:** [https://github.com/neuropsychology/NeuroKit](https://github.com/neuropsychology/NeuroKit) | [https://github.com/paulvangentcom/heartrate_analysis_python](https://github.com/paulvangentcom/heartrate_analysis_python)
- **Nightscout, `xDrip+` & OpenAPS:** [https://github.com/nightscout/cgm-remote-monitor](https://github.com/nightscout/cgm-remote-monitor) | [https://github.com/NightscoutFoundation/xDrip](https://github.com/NightscoutFoundation/xDrip) | [https://github.com/openaps](https://github.com/openaps)
- **Independent Open-Source Optical PPG-Glucose ML Prototypes:** [https://github.com/Customize5773/Non-Invasive-Glucose-Monitoring-System](https://github.com/Customize5773/Non-Invasive-Glucose-Monitoring-System) | [https://github.com/yasirsaleem502/Predict-Blood-Glucose-Level-Based-on-PPG-Signals](https://github.com/yasirsaleem502/Predict-Blood-Glucose-Level-Based-on-PPG-Signals) | [https://github.com/Thunderclap-ui/Non-Invasive_Glucose_Monitoring_Tool](https://github.com/Thunderclap-ui/Non-Invasive_Glucose_Monitoring_Tool)

### 8.4 Companion Project Documents

- [`VEEPOO_5010_MARKET_REMARKETER_AND_CLINICAL_TRIALS_REPORT.pdf`](file:///D:/veepoo/Charlie/docs/VEEPOO_5010_MARKET_REMARKETER_AND_CLINICAL_TRIALS_REPORT.pdf)
- [`VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL.pdf`](file:///D:/veepoo/Charlie/docs/VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL.pdf)
- [`5010_STANDALONE_GLUCOSE_RE_REPORT.pdf`](file:///D:/veepoo/Charlie/docs/5010_STANDALONE_GLUCOSE_RE_REPORT.pdf)
- [`5010_ORIGINAL_INVENTORS_PROVENANCE_REPORT.pdf`](file:///D:/veepoo/Charlie/docs/5010_ORIGINAL_INVENTORS_PROVENANCE_REPORT.pdf)
- [`optical_sensor_sources_verified.json`](file:///D:/veepoo/Charlie/research/hw_5010/optical_sensor_sources_verified.json)

---

## 9. Parametric Silicon BOM & `JL701N` Host MCU/DSP Reference (`charlie.00.01.0028` Addendum)

This addendum consolidates verified bare-part parametric specifications for the six semiconductor subsystems most frequently encountered across Model `5010`, `VP60A2` rugged OEMs (`KOSPET`/`Dido`), `HealthWear`, and Goodix-enabled Veepoo SKUs:

| Silicon / Optical Part | Verified Core Specifications & Limits | System Integration & Design Notes |
| :--- | :--- | :--- |
| **Vcare / Weikexin `VP60A2`** *(Dual-PD OFE)* | Dual-photodetector (**Dual-PD**) array + multi-wavelength LEDs (**Green `~525–535 nm`**, **Red `~655–660 nm`**, **IR `~940–950 nm`**); Fresnel optical window + crosstalk baffle; hardware skin/liveness detection | Paired with `VC9201`/`VC9202` AFE (`I2C`/`UART` to MCU). Full bare-die optical curves remain NDA-restricted to Tier-1 ODMs. |
| **ams-OSRAM `SFH 2703`** *(Broadband Si PIN PD)* | **`3.27 mm²`** radiant sensitive area (chip `~2.8 x 1.4 mm`); **`400–1100 nm`** (`10%` spectral band); **`940 nm`** peak sensitivity; **`0.1 nA`** typ / **`5 nA`** max dark current (`V_R = 5 V`, `25 C`); **`3.2 x 2.0 x 0.6 mm`** SMD ChipLED | Industry reference discrete photodiode; sub-nanoamp dark current preserves `0.2%–2.0%` AC perfusion SNR across darker skin tones. |
| **Weikexin `VC9201`** *(PPG AFE)* | **`QFN-16` (`3 x 3 x 0.55 mm`)**; **`I2C 0x33`** (`400 kHz`); `3` LED drivers (`1.25–155 mA`); **`EPDN`** external PD; `128-B` FIFO; `10–1000 Hz`; `AVDD 3.0–3.6 V`, `VDDIO 1.8–3.6 V`; **`~10 uA @ 25 Hz`** | Dominant ultra-low-power wrist PPG front-end driving `VP60A2` dual-PD optical chambers via `INT` wakeups to `JL701N`. |
| **Goodix `GH3220` / `GH3220T`** *(BOM Alias: `GH3320`)* | **4 synchronous PPG RX channels** (~75% LED on-time savings); up to **8 SE / 4 diff PD inputs**; **2 LED drivers** (muxed up to 8 LEDs, 8-bit, **200 mA**); **1 ECG channel** (`>2 GΩ`, `1.36 uVrms` RTI, RLD, YY-0885/IEC 60601-2-47 class); **`24-bit` ADCs**; **`>110 dB` SNR**; **`800 x 4-byte` FIFO**; **`~590 uA @ 500 SPS`**; `I2C 1 MHz` / `SPI 12 MHz`; **`WLCSP-42`** (`2.605 x 2.905 x 0.468 mm`) | Official Goodix part number is **`GH3220` / `GH3220T`**; third-party BOM shorthand sometimes prints **`GH3320`** as a variant/typo alias (no separate `GH3320` Goodix datasheet exists). |
| **TYHX `HX3690` (`Q/S`)** *(PPG AFE)* | **`QFN-16` (`3.0 x 3.0 x 0.55 mm`)**; **`I2C`** + `64-sample` FIFO; **`21-bit` unipolar ADC**; **2-way TDM PD** across **4 dynamic conversion phases**; **3 LED drivers** (8-bit, **200 mA** peak, `8–1024 us` pulse); per-phase **`±64 uA` (6-bit) IDAC** DC cancel; `10 kΩ – 1 MΩ` TIA; **`100 dB` DR**; `TX_SUP 3.0–5.25 V`, `VDDA 2.7–3.6 V`; **`~20 uA` LED @ 25 Hz/32 us/25 mA**, `1.5 uA` sleep | Widely used in `HealthWear` (`Yucheng E400/E500/E600`) and mid-tier optical health watches for strong ambient sunlight DC rejection. |
| **Zhuhai JieLi `JL701N / JL7012F`** *(`AC701N` / `BR28` Host SoC)* | **32-bit Dual-Core DSP (`Pi32V2`) up to `160 MHz`**; **`32 KB` ICache + `16 KB` DCache**; **IEEE 754 single-precision FPU** + math accel + MMU; **`640 KB` SRAM**; `2 MB` int + `7.49 MB` ext QSPI Flash *(5010 verified)*; **BT 5.3 + BR/EDR + BLE + LE Audio (BIS/CIS) + AoA/AoD**; dual 24-bit DAC (`>=98 dB`) & 4-ch 24-bit ADC (`>=95 dB`); *no 3D GPU on base AC701N* | Executes IIR bandpass, accelerometer motion cancellation, `SDNN`/`SpO2`/`g_glucose` (`0x89`/`0xF008`) estimation, and `GC9307` (`240x284`) QSPI DMA dial rendering (`JL7013A` adds 2D graphics engine). |
