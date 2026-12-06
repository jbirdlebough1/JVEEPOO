# Model 5010 Core Flash `pi32v2` Disassembly, Dual-Bank Layout & Live `/KONE` Audit Report

> [!IMPORTANT]
> **BFM Biometric Function Monitor — Executive Governance & Evidence Attribution:** The **BFM Biometric Function Monitor** (`JVEEPOO`, Charlie R&D Release `charlie.00.01.0029`) was conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), with Corporate and Technology Sponsor **Google** (powering solutions via **Google Gemini AI**). Strictly adhering to non-disturbance and ethical security boundaries, this report documents the structural disassembly of all plaintext Zhuhai JieLi `JL701N` (`BR28` / `pi32v2`) binaries in Model `5010` Core Flash (`user_api.bin`, `ota.bin`, `uboot.boot`, `isd_config.ini`), external flash Index `9` (`FONT.bin`), live `00.16.16.00` `/KONE`, and the cryptographic entropy bounds of `app_dir_head`—without attempting any key cracking or firmware modification.

---

## 1. Executive Disassembly Verdict & Evidence Summary

Disassembling the plaintext segments inside Model `5010`'s official `update.ufw` (`J10W_5010_00100300_OTA_UI_230421_22.zip`) alongside our live read-only BLE capture of `00.16.16.00` `/KONE` and external flash Index `9` (`FONT.bin`) establishes the complete execution boundary of the watch:

| Firmware / ROM Artifact | Byte Size | Plaintext vs. Encrypted | Verified Findings from Disassembly & Binary Audit |
| :--- | ---: | :--- | :--- |
| **`user_api.bin`** (`EXAP`) | `21,640 B` | **Plaintext (`100%`)** | Linked at **`0x00170000`** (`17,082 B` code + `4,542 B` `.rodata`); **`5,784`** decoded `pi32v2` instructions (`66` prologues), **`33`** exact string XRefs (`veepoo lcd_drv_init ...`, `gc9307`, `ui_disp`, `MEM_HEAP`, `lcd_pap_draw`, `lcd_rgb_draw`), OS BootROM jump table at **`0x0001FDxx–0x0001FExx`**. |
| **`ota.bin`** (`ble_app_ota.bin`) | `83,298 B` | **Plaintext Code + Packed Data** | Linked at **`0x00140000`** (`66,112 B` uncompressed `pi32v2` code + `17,122 B` packed `.data`/`.rodata`); **`27,539`** instructions (`94` prologues), **`16` MMIO blocks** (`SPI0/1`, `UART0`, `IIC`, `WDT`, `IMD`, `PORTD`, `IOMAP`), `RCSP_BLE` (`-ae01_rx`), built **`Dec 8 2022`**, **`Ota loader Version: 0003`**. |
| **`uboot.boot` & `isd_config.ini`** | `3,795 B` / `178 B` | **Standard `0xFFFF` Unpacked** | `isd_config.ini` exposes `PA04` `1 Mbaud` UART (`UTTX=PA04`), Quad-SPI Ext Flash (`PC00..05, PC08`), `FORCE_4K_ALIGN=YES`; `uboot.boot` (`H = 7.954`) drives initial SPI flash bring-up. |
| **`app_dir_head`** (`flash.bin` / `flash2.bin`) | `~1.52 MB` | **Vendor `enc_key` Encrypted** | `flags = 0xFF81` (bit `0` encrypted); `23` consecutive `64 KB` sectors measure **`H = 7.928–7.996 bits/B`** (`0.35%–0.65%` `0xFF`), bound to `key_mac` (`0x1FF000` / `0x1FFF00`). Main RTOS app & glucose estimator cannot be statically disassembled from OTA alone. |
| **Live `00.16.16.00` `/KONE`** | `4,058,592 B` | **Plaintext PackRes (`CRC16 = 0x1BEA`)** | Read-only BLE dump verified `100%`; `KONE.sty` (`367,214 B`) proves `btn_bs` (`8`) launches Blood Sugar page whose **`142` numeric fields bind `data_source = "none"`** (page-local C callbacks in `app.bin`, **Outcome B**). |
| **External Index `9`: `FONT.bin`** | `2,089,984 B` | **Plaintext PackRes (`CRC16 = 0x6E4D`)** | Unpacks to `4` entries: `index.idx` (`61 B`), **`F_UNIC_20.PIX` (`2,077,548 B`)**, `gpos.bin` (`10,126 B`), `ascii.res` (`2,074 B`). |

---

## 2. Core Flash Dual-Bank Layout & Entropy Profile (`flash.bin` vs. `flash2.bin`)

Official `update.ufw` ships two `~1.55 MB` internal flash images (**Bank A `flash.bin` = `1,556,480 B`** and **Bank B `flash2.bin` = `1,552,384 B`**, delta `4,096 B`) to support A/B failsafe OTA recovery on `JL701N`. Both share identical `uboot.boot`, `isd_config.ini`, and `user_api.bin`, while staggering `app_dir_head` and `key_mac` offsets cleanly.

{{SVG:FLASH_DUAL_BANK_MAP}}

| SDFile Entry | `flash.bin` (Bank A) Addr & Size | `flash2.bin` (Bank B) Addr & Size | Flags | Technical Role |
| :--- | :--- | :--- | :---: | :--- |
| **`uboot.boot`** | `0x0000C0` (`3,795 B`) | `0x0000C0` (`3,795 B`) | `0x40` | Stage-1 bootloader (`0xFFFF` stream decoded header `01 00 C3 0E 00 00 10 00`) |
| **`isd_config.ini`** | `0x000F93` (`178 B`) | `0x000F93` (`178 B`) | `0xFF02` | Pin & flash TLV table (`SPI=4_3_0_0`, `UTTX=PA04`, `UTBD=1M`, `EX_FLASH=PC00..08`) |
| **`user_api.bin`** | `0x001045` (`21,640 B`) | `0x001045` (`21,640 B`) | `0x1FF04` | Plaintext **`EXAP`** UI/LCD HAL plugin (`0x00170000..0x00175488`) |
| **`app_dir_head`** | `0x007000` (`4294967295` sentinel) | `0x006500` (`4294967295` sentinel) | `0xFF81` | **Encrypted RTOS/BLE/Sensor core firmware (`H = 7.991–7.996 bits/B`)** |
| **`key_mac`** | `0x1FF000` (`4,096 B`) | `0x1FFF00` (`256 B`) | `0x112` | Chip pairing/encryption & BLE MAC parameter sector |

---

## 3. `user_api.bin` (`EXAP`) `pi32v2` Disassembly (`0x00170000..0x00175488`)

Decoding `user_api.bin` (`21,640 B`) using JieLi `pi32v2` variable-length instruction framing (`16-bit`, `32-bit` where `hw[1] >= 0xE0`, and `48-bit` escapes `c0..cf/80/e0/ed/ee ff <imm32>`) yielded **zero leftover misaligned bytes** (`3,373` `16-bit` + `2,065` `32-bit` + `346` `48-bit` = **`5,784` instructions** across `17,082 B`).

{{SVG:PI32V2_EXEC_MMIO_MAP}}

### 3.1 `EXAP` Entry Header & Verified Subroutines

- **Magic Header (`0x0000..0x000F`):** `EXAP` (`0x50415845`), `ver=0`, **`init_fn = 0x00172E0E`**, **`disp_fn = 0x00172F70` (`"ui_disp"`)**.
- **Veepoo LCD Initialization (`0x00172358`):** Prologue `push r15..lr` (`7f 04`) loads `"veepoo lcd_drv_init ..."` (`0x001743A0`) into `r0`, invokes the OS print/log trampoline via `call_rel`, loads `cmd:%s` (`0x001745D8`) into `r8`, and drives the `GalaxyCore GC9307` (`240x284`) initialization packet table (`0x001745D0+`) over `JL_SPI0` (`0x00FD1800`) and `JL_IMD` (`0x00FD6000`).
- **Heap Allocator & Angle Guard (`0x00171F72`, `0x00172050`, `0x00170936`):** Implements `sbrk_malloc` (`"MEM_HEAP"`, `"1sbrk ret == NULL..."`), `mem_realloc`, and arc-drawing bounds (`"Unexpected end_angle = %d\n"`).
- **IMD PAP/RGB DMA Rendering (`0x001733C0`, `0x00173700`):** Drives hardware screen updates (`"lcd_pap_set_draw_area"`, `"lcd_pap_draw begin/end"`, `"imd pap pnd"`, `"lcd_rgb_draw begin/end"`, `"imd rgb pnd"`).

### 3.2 Annotated `user_api.bin` `pi32v2` Disassembly Excerpt (`0x00172F70` `"ui_disp"`)

```asm
; === ENTRY SYMBOL: exap_ui_disp_entry (EXAP+0x0C) @ 0x00172F70 ===
00172F70:  76 04               push    r6..lr
00172F72:  14 16               mov     r1, r4
00172F74:  06 16               mov     r0, r6
00172F76:  c5 ff df 45 17 00   mov     r5, 0x001745DF       ; STR:"ui_disp"
00172F7C:  00 e1 c1 51         op32    0x51C1E100
00172F80:  51 16               mov     r5, r1
00172F82:  62 16               mov     r6, r2
00172F84:  43 16               mov     r4, r3
00172F86:  80 ff 78 ce ea ff   call_rel 0x0001FDFE          ; OS Jump Table Trampoline
00172F96:  c1 ff a0 4e 17 00   mov     r1, 0x00174EA0       ; .data struct (__this)
00172FB0:  56 04               pop     r6..lr
00172FB2:  04 46               rets
```

---

## 4. `ota.bin` (`ble_app_ota.bin`) `pi32v2` Disassembly (`0x00140000`)

Unpacked UFW entry `5` (`ota.bin`, `83,298 B`, `flags = 0x41`) contains the standalone BLE OTA recovery firmware (`"ble_app_ota.bin"`, `"Hello Ota loader"`, `"Ota loader Version: 0003"`, built **`Dec 8 2022`**). Its first `66,112 B` (`0x00040..0x10280`) are uncompressed `pi32v2` machine code (**`27,539` instructions**, `94` function prologues), followed by `17,122 B` of packed `.data`/`.rodata` containing `RCSP_BLE`, `-ae01_rx`, `JL_ble_status_callback`, `Classic/lmp_hci.c`, `port/br28/baseband/ble/RF_ble`, `common/hw_dma.c`, and `bveepoo`.

### 4.1 Reset Vector & Memory Initialization (`0x00140000`)

```asm
00140012:  ed ff 00 50 12 00   mov     sp, 0x00125000       ; Supervisor Stack Top
00140018:  ee ff 00 60 12 00   mov     usp, 0x00126000      ; User Stack Top
0014001E:  c0 ff 60 a5 15 00   mov     r0, 0x0015A560       ; .bss Zero-Init Start
00140024:  41 20               op16    0x2041               ; r1 = 0
00140026:  c2 ff 00 c0 00 00   mov     r2, 0x0000C000       ; Clear 48 KB .bss
00140030:  e0 ff 96 5a 14 00   call    0x00145A96           ; -> ota_runtime_unpack_and_main
0014005A:  c2 ff 00 20 fd 00   mov     r2, 0x00FD2000       ; MMIO:JL_UART0 / DEBUG (PA04)
```

### 4.2 Consolidated Hardware MMIO Registers Accessed by Plaintext Core Flash

| MMIO Address | Peripheral Subsystem | Accessed By | Functional Role in Model 5010 |
| :--- | :--- | :--- | :--- |
| **`0x00FD0024`, `0x00FD0314`, `0x00FD0500`** | `JL_SYSTEM / CMU / PMU` | Both | Clock multiplexing, PLL & PMU domain gating |
| **`0x00FD1800`, `0x00FD1950`, `0x00FD1958`** | `JL_SPI0 / Display Controller` | Both | `GC9307` 4-wire SPI display bus |
| **`0x00FD1C00`** | `JL_SPI1 / FLASH_IF` | `ota.bin` | Internal & Quad-SPI NOR Flash page read/erase/program during OTA |
| **`0x00FD2000`** | `JL_UART0` | `ota.bin` | `PA04` `1 Mbaud` serial bootloader console |
| **`0x00FD3500`** | `JL_IIC / PERIPH_MUX` | `ota.bin` | Hardware I2C peripheral setup |
| **`0x00FD3B00`** | `JL_WDT / SYSTIMER` | `ota.bin` | Hardware watchdog feed & timeout reset (`"watchdog time out"`) |
| **`0x00FD5008`, `0x00FD5300`, `0x00FD5508`, `0x00FD58B8`** | `JL_PORTA/D/G` & `JL_IOMAP` | Both | LCD `rst/cs/dc/en` GPIO lines & crossbar pin mux |
| **`0x00FD6000`, `0x00FD6014`** | `JL_IMD / LCD PAP/RGB DMA` | Both | Direct `240x284` framebuffer & watchface DMA blitting |
| **`0x00FE2D00..0x00FE2D34`, `0x00FE0004..0x00FE2200`** | Shared BLE/System RAM & RF | Both | Sync flags, ISR locks, BLE controller state |

---

## 5. Live `00.16.16.00` `/KONE` & External ROM Index `9` (`FONT.bin`) Audit

### 5.1 Live `/KONE` Capture Verification & Glucose `.sty` Outcome B

Connecting strictly read-only over RCSP `0x24` to live `VEE 5010` (`8B:DE:40:83:F6:16`, firmware `00.16.16.00`) downloaded **`/KONE` (`4,058,592 B`)** with **exact CRC-16 match `0x1BEA`**:
- **Contained Files (`4`):** `index.idx` (`55 B`), `KONE.sty` (`367,214 B`), `KONE.res` (`2,058,627 B`), and `KONE.str` (`1,632,498 B`).
- **Complete `UI_NUMBER` (`0x0f`) Audit across all `367,214 B` of `KONE.sty`:**
  - Named biometric `UI_NUMBER` tokens exist **only** for `Rheart`, `RheartH`, `RheartL`, `RheartS`, `Roxygen`, `Spstep`, and `Rsfreq`.
  - The menu button `btn_bs` (`8` instances) launches the built-in Blood Sugar app, but **all `142` remaining health-screen numeric fields (`%d`, `%02d`, `%03d`, `%d.%d`, `%d/%d`) carry `data_source = "none"`** — confirming **Outcome B**: the Blood Sugar screen is driven strictly by a **page-local C callback inside encrypted `app.bin`**, not by a global `.sty` watchface variable.

### 5.2 External Flash Index `9`: `FONT.bin` (`2,089,984 B`, `CRC16 = 0x6E4D`)

Unpacking [`FONT.bin`](file:///D:/veepoo/Charlie/dials_library/vee_rom_dump/FONT.bin) (`cluster = 1323`, `index = 9` in external Quad-SPI NOR Flash) reveals `4` unencrypted PackRes font tables shared across `KONE` UI pages and dial overlays:
- `index.idx` (`61 B`, `crc32 = 0xE75E20A1`)
- **`F_UNIC_20.PIX`** (`2,077,548 B`, `flags = 0xFF02`, `crc32 = 0xE86711C1`) — 20px unified Unicode raster glyph atlas
- **`gpos.bin`** (`10,126 B`, `flags = 0xFF02`, `crc32 = 0x447007D9`) — glyph kerning / positioning table
- **`ascii.res`** (`2,074 B`, `flags = 0x1FF02`, `crc32 = 0x44E2A77E`) — ASCII bitmap fallback table

---

## 6. Standalone Watchface Actionability & Companion Artifacts

Because **Outcome B** (`0` global `.sty` glucose tokens in live `00.16.16.00` `/KONE`) is proved alongside **`H = 7.99+ bits/B` encryption on `app_dir_head`**, standalone phone-less `mg/dL` on wrist-flip wake requires modifying C code inside `app.bin`. The three viable engineering paths are: **(1) Request Veepoo/FITAOS (`global@veepoo.cn`) to add ~10 lines of C exposing `glumg` (`round(fiveMinuteData.bloodGlucose / 100.0 * 18.0182)`) in a signed OTA `.ufw`**, **(2) Sacrificial `$40` donor hardware SPI/UBOOT RE (`PC00..08` / `jl-uboot-tool`)**, or **(3) Open-firmware smartwatch hardware (e.g., Bangle.js 2 / ZSWatch)**.

### Preserved Research & Disassembly Artifacts

- [`disassemble_5010_core_flash.py`](file:///D:/veepoo/Charlie/research/standalone_glucose/disassemble_5010_core_flash.py)
- [`core_flash_disasm_audit.json`](file:///D:/veepoo/Charlie/research/standalone_glucose/core_flash_disasm_audit.json)
- [`disasm_user_api_pi32v2.asm`](file:///D:/veepoo/Charlie/research/standalone_glucose/disasm_user_api_pi32v2.asm)
- [`disasm_ota_bin_pi32v2.asm`](file:///D:/veepoo/Charlie/research/standalone_glucose/disasm_ota_bin_pi32v2.asm)
- [`kone_live_00161600_audit.json`](file:///D:/veepoo/Charlie/research/standalone_glucose/kone_live_00161600_audit.json)
- [`5010_STANDALONE_GLUCOSE_RE_REPORT.pdf`](file:///D:/veepoo/Charlie/docs/5010_STANDALONE_GLUCOSE_RE_REPORT.pdf)
- [`VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL.pdf`](file:///D:/veepoo/Charlie/docs/VEEPOO_5010_HARDWARE_ARCHITECTURE_AND_PINOUT_MANUAL.pdf)
