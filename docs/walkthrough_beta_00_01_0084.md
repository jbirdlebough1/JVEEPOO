# Release Walkthrough: `beta.00.01.0084` — Thermodynamic Nutrition Sanity & Estimator Fix

## 1. Forensic Root Cause (3,927 kcal Bagel Bug)

Live reproduction against [packet_log.txt](../../w11_htm_app/packet_log.txt#L363758-L363844) and `call_public_usda_nutrition()` proved two compounding flaws:
1. `"Whole wheat bagle with butter"` and `"one whole whear bagle"` returned `0 kcal` because `_parse_meal_query_and_venue()` did not split on `with` and did not normalize food typos (`bagle` -> `bagel`, `whear` -> `wheat`) or strip leading quantity words (`one`, `a`, `an`).
2. `"bagel whole wheat, butter"` hit USDA FoodData Central `HTTP 429` (`DEMO_KEY`), fell back to Open Food Facts, and matched `"butter"` to a corrupted crowdsourced OFF item `"Spread"` claiming `serving = 14 g`, **`fat = 408.0 g`**, and **`calories = 3,670 kcal`** (`257 + 3,670 = 3,927 kcal`), with no thermodynamic sanity guard or product-name relevance check.

## 2. Fixes Applied

| Component | Fix | Location |
| :--- | :--- | :--- |
| **Thermodynamic Food Validator** | Rejects `k_100 > 920`, `(carbs + pro + fat) > grams * 1.15`, `kcal > grams * 9.3`, and Atwater divergence; requires query-token relevance in product name; allows small condiment servings (`5g..450g`); guards Gemini live calories via Atwater check. | [w11_htm_app/server.py](../../w11_htm_app/server.py), [w11_htm_app/cell.html](../../w11_htm_app/cell.html) |
| **Typo & Connector Normalization** | Splits `,`, `;`, `+`, `and`, `with`, `plus` while keeping paired dishes intact; normalizes `bagle` -> `bagel`, `whear`/`whet` -> `wheat`, `buter` -> `butter`; scales `half`, `two`, `tbsp`, `tsp`, `oz`; excludes `cream cheese`/`bagel` from string-cheese heuristic. | [w11_htm_app/server.py](../../w11_htm_app/server.py), [w11_htm_app/cell.html](../../w11_htm_app/cell.html), [BFM.HTM](../../BFM.HTM) |
| **USDA SR Legacy Reference Fallback** | Verified USDA SR Legacy staple values (`whole wheat bagel 245 kcal / 44.0g net`, `butter 1 tbsp 102 kcal`, `cream cheese 1 tbsp 51 kcal`) prevent `0` or corrupted third-party spikes when live USDA FDC throttles (`429`), reporting exact source (`USDA FoodData Central`, `Open Food Facts`, or `USDA SR Legacy Reference`). | [w11_htm_app/server.py](../../w11_htm_app/server.py), [w11_htm_app/cell.html](../../w11_htm_app/cell.html) |
| **Regression Gate & Signed APK `v0.1.84`** | Added Check 22 in [strict_gate_v2.py](../../strict_gate_v2.py) asserting corrupt `Spread` rejection + real bagel/butter caloric bounds; rebuilt signed `BFM-Cell.apk` (`v0.1.84`). | [strict_gate_v2.py](../../strict_gate_v2.py), [tools/build_cell_apk.py](../../tools/build_cell_apk.py), [w11_htm_app/BFM-Cell.apk](../../w11_htm_app/BFM-Cell.apk) |
