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
