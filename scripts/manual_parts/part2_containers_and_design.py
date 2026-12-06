"""Part 2: Chapters 5-10 (.watch Container, RU30 Codecs, .sty Widget Trees, Sensors, Slot 5 & Slot 6 Pipelines)."""


def build_part2(ctx: dict) -> str:
    txt = """## Chapter 5: Anatomy of the `.watch` Resource Container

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

{{SVG:diagram_08_watch_container}}

### 5.2 Exact 32-Byte Directory Record Structure

Every 32-byte entry (`dir_entries[0..6]`) uses little-endian byte order and dual CRC-16 protection:

| Relative Offset | Size | C Type | Field Name | Computation / Rule |
| :---: | :---: | :--- | :--- | :--- |
| `+0x00` | `2 B` | `uint16 LE` | `head_crc` | `jl_crc16(entry[0x02 : 0x20])` — Protects the 30-byte descriptor itself! |
| `+0x02` | `2 B` | `uint16 LE` | `data_crc` | `jl_crc16(payload)` (for `idx 0`: `jl_crc16(file[0x20:])`) |
| `+0x04` | `4 B` | `uint32 LE` | `offset` | Byte offset from start of `.watch` file (`0x20` for entry `0`, `0xE0` for entry `1`, `16`-byte aligned thereafter) |
| `+0x08` | `4 B` | `uint32 LE` | `length` | Exact unpadded byte length of payload |
| `+0x0C` | `4 B` | `uint32 LE` | `flags` | `0x0000FF03` for `res` root, `0x0000FF02` for binary subfiles, `0x0001FF02` for JSON |
| `+0x10` | `16 B` | `char[16]` | `name` | Null-padded ASCII filename (max 15 chars + `\x00`) |

### 5.3 Why 16-Byte `0xFF` Alignment & Composite Root CRC Matter

1. **16-Byte `0xFF` Padding:** JieLi's SPI DMA flash controller fetches glyph blocks and resource tables on 16-byte boundaries (`pad_len = (-cursor) & 0x0F`). NOR flash erased state is `0xFF`; padding gaps with `0xFF` avoids programming zeros unnecessarily and maintains exact hardware alignment between every subfile.
2. **Header + Payload CRC Coupling:** Because `entry[0]` (`res`) hashes **the entire byte stream from `0x0020` to EOF** (including subfile directory entries `1..6` and all `0xFF` padding!), modifying even **one single bit** inside `watch129.sty` or `watch129.res` invalidates:
   - The inner `RU30` entry CRCs (if inside `.res`),
   - The corresponding outer directory `data_crc` and `head_crc`, AND
   - Master entry `0` `res` `data_crc` and `head_crc`!

### 5.4 Live Empirical Comparison of All 6 Dumped `VEE` ROM Containers

{ctx['rom_dial_summary_md']}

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

{{SVG:diagram_09_ru30_atlas}}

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

{{SVG:diagram_10_sty_tree}}

### 7.2 Normalized `0..10000` Fixed-Point CSS Coordinate Mathematics

JieLi `.sty` files make UI layouts resolution-independent by storing every CSS bounding box in **ten-thousandths of screen width/height (`0..10000`)** inside a 20-byte CSS block `[flags_c0, css_x, css_y, css_w, css_h]` (`<iiiii>`):

$$
\\text{{css\\_x}} = \\operatorname{{round}}\\left(\\frac{{px_x \\cdot 10000}}{{W_{{\\text{{screen}}}}}}\\right), \\qquad
\\text{{css\\_y}} = \\operatorname{{round}}\\left(\\frac{{px_y \\cdot 10000}}{{H_{{\\text{{screen}}}}}}\\right)
$$

$$
\\text{{css\\_w}} = \\operatorname{{round}}\\left(\\frac{{px_w \\cdot 10000}}{{W_{{\\text{{screen}}}}}}\\right), \\qquad
\\text{{css\\_h}} = \\operatorname{{round}}\\left(\\frac{{px_h \\cdot 10000}}{{H_{{\\text{{screen}}}}}}\\right)
$$

On `VEE` ($W=240,\\; H=284$), setting **`BFM1` `HH:MM:SS`** places `rtc h:m` (`5` chars wide: `28+28+19+28+28 + padding = 132 px`) and `rtc s` (`2` chars wide: `28+28+2 = 58 px`) horizontally centered on $y = 30$:
- `h:m`: $px = (18, 30, 132, 37) \\implies css = (750, 1056, 5500, 1303)$ (sum check: $18 + 132 = 150$).
- `:` canvas divider: drawn statically onto `img[0]` at $x = 156\\text{..}161, y = 40\\text{..}59$!
- `s`: $px = (166, 30, 58, 37) \\implies css = (6917, 1056, 2417, 1303)$ ($166 + 58 = 224$, symmetric $18\\text{ px}$ left and $16\\text{ px}$ right margin!).

And moving unused widgets off-screen (`css_x = 12000, css_y = 12000`) pushes them past $x = 288\\text{ px},\\; y = 341\\text{ px}$, completely outside the `240x284` framebuffer clip region without altering `watch/slow` child count (`0x0E = 14`), preserving every byte pointer in the binary!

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
"""
    return txt.replace("{ctx['rom_dial_summary_md']}", ctx["rom_dial_summary_md"])
