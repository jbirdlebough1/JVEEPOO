# Release Walkthrough: `beta.00.01.0083` — 14-Tab DOM Parity, Dedup, Biometric Naps & 1-Tap APK UX

## 1. Defects Resolved

| Defect Area | Root Cause | Resolution | Verification |
| :--- | :--- | :--- | :--- |
| **14-Tab Card Drift & Fake Static Defaults** | Static placeholders (`NOV 20, 2026`, `1.9h (25.7%)`, `4.1h (55.4%)`, `1.4h (18.9%)`, `12 min`, `-34 mg/dL`, `72 BPM / 62 ms`) remained in `BFM.HTM`; `tile360HrHrv`, `tile360Spo2`, `lblSleepSubTitle`, `valLightSleep`, `valRemSleep`, `valWakeSleep`, `lblLinkedGlucose`, and `ribbonComm` used inconsistent writers and formats across tabs. | Purged all static fake defaults; added canonical `syncAllVitalAndSleepCards()` called on `switchTab`, `render360HealthView`, `pollLiveTelemetryChanges`, `fetchTodaySleepSessions`, and `runFullPipelineAndRefreshAllScreens`; harmonized `BLOOD_OXYGEN`/`SPO2` and `HRV_STRESS`/`HRV` newest-timestamp alias resolution in [server.py](../../w11_htm_app/server.py). | Verified `0` drifts across all 14 tabs in Playwright, Puppeteer-Core, and Chrome CDP ([verify_gui_3tools.py](../../verify_gui_3tools.py)). |
| **Previous Night Sleep Switch Clobber** | `switchSleepView(1)` called `soundButtonPress()`, triggering `pollLiveTelemetryChanges` which overwrote `window.lastDailySleepData` with Day 0 `SLEEP_SUMMARY`. | Passed `soundButtonPress(true)` inside `switchSleepView`, added `?day_offset=0|1|2` to `/api/sleep/today`, and guarded `pollLiveTelemetryChanges` to only overwrite Day 0 sleep when `_currentSleepQueryDay === 0`. | Puppeteer-Core verified `btnSleepPrevNight` switches cleanly to Day 1 (`9.0h`, `6` sessions, `2` naps) and `btnSleepLastNight` restores Day 0 (`6.9h`). |
| **Watch Sync Depth & Record Deduplication** | `server.py` and WebBLE only synced Day 0/1 and lacked startup dedup / single-row `SLEEP` replacement. | Expanded `0xDF`/`0x88` (and daemon `0xE0`) to Day 0/1/2; added `deduplicate_vital_records()` (removed 64,353 duplicate rows on startup) and per-day `SLEEP` replace on `POST /api/telemetry`. | Confirmed live SQLite dedup log and `/api/telemetry/latest` clean values. |
| **Daytime Nap Detection** | Short/restless daytime naps not emitted as `0xE0` blocks were missed. | Added `_detect_biometric_daytime_naps()` in [server.py](../../w11_htm_app/server.py) strictly from real on-wrist `0xDF` telemetry (zero steps, sustained >=35 min quiescence with >=6 BPM HR suppression vs daytime median) plus explicit `NAP` header pill in `renderNocturnalSleepHypnogram()`. | Detected Day 1 genuine afternoon nap (`14:05-15:25`, 80m) + `10:00-10:35` (35m) with zero false desk-sitting naps on Day 0. |
| **Android Lens QR -> APK Install** | Programmatic `setTimeout(...click())` in `/install/cell` suppressed Android Chrome's "Open" banner inside Lens Custom Tabs. | Removed silent auto-click; served versioned `/download/BFM-Cell-v0.1.83.apk` with 1-tap gesture button plus `/cell.html` zero-install fallback; rebuilt signed `v0.1.83` APK ([build_cell_apk.py](../../tools/build_cell_apk.py)). | Verified via CDP `/install/cell` check, APK MIME/ZIP check, and `apksigner verify` (v2+v3 PASS). Note: Android OS enforces 1 confirmation tap (`Open -> Install`). |

## 2. Modified Files

- [w11_htm_app/server.py](../../w11_htm_app/server.py)
- [BFM.HTM](../../BFM.HTM), [index.html](../../index.html), [w11_htm_app/index.html](../../w11_htm_app/index.html)
- [tools/build_cell_apk.py](../../tools/build_cell_apk.py), [w11_htm_app/BFM-Cell.apk](../../w11_htm_app/BFM-Cell.apk)
- [verify_gui_3tools.py](../../verify_gui_3tools.py), [strict_gate_v2.py](../../strict_gate_v2.py)
