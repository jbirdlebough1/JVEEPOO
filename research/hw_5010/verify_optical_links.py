"""Verify canonical external datasheets, peer-reviewed papers, and open-source dev group URLs.

Probes official vendor portals/PDFs, DOI/PubMed/PMC resolvers, FDA safety advisories, and
active global smartwatch/PPG/diabetes developer group repositories read-only, writing
optical_sensor_sources_verified.json inside D:\\veepoo\\Charlie\\research\\hw_5010\\.
"""

import json
import pathlib
import urllib.error
import urllib.request

OUT_JSON = pathlib.Path(__file__).resolve().parent / "optical_sensor_sources_verified.json"

CANDIDATE_URLS = [
    # Official Silicon & Datasheet Portals
    ("ams-OSRAM Official Corporate & Opto Portal", "https://ams-osram.com/"),
    ("ams-OSRAM SFH 2703 Mouser Portal", "https://www.mouser.com/ProductDetail/ams-OSRAM/SFH-2703"),
    ("TI AFE4404 Datasheet PDF", "https://www.ti.com/lit/ds/symlink/afe4404.pdf"),
    ("TI AFE4490 Datasheet PDF", "https://www.ti.com/lit/ds/symlink/afe4490.pdf"),
    ("Goodix Official Developer Portal", "https://www.goodix.com/en"),
    ("Tianyi Hexin (TYHX) Official Portal", "https://www.tianyihexin.com/"),
    # Peer-Reviewed Literature & Regulatory Advisories
    ("Allen (2007) Physiological Measurement Review (PubMed 17322588)", "https://pubmed.ncbi.nlm.nih.gov/17322588/"),
    ("Charlton et al. (2023) Wearable PPG Roadmap (PMC10686289)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10686289/"),
    ("Bent et al. (2020) npj Digital Medicine PPG Accuracy", "https://doi.org/10.1038/s41746-020-0226-6"),
    ("Zeynali et al. (2025) Scientific Reports TinyML PPG Glucose", "https://doi.org/10.1038/s41598-024-84265-8"),
    ("Hina & Saadeh (2022) Sensors NIR Glucose Review (DOI)", "https://doi.org/10.3390/s22134855"),
    ("MDPI Sensors (2022) Dual-Wavelength PPG + BIA Glucose (DOI)", "https://doi.org/10.3390/s22124452"),
    ("Ahmed & Noury (2026) Sensors Systematic Optical NIBGM Review (DOI)", "https://doi.org/10.3390/s26206572"),
    ("IEEE ICACSIS (2022) AI-PPG Glucose Review (DOI)", "https://doi.org/10.1109/ICACSIS56558.2022.9923513"),
    ("U.S. FDA Safety Communication (Feb 21, 2024)", "https://www.fda.gov/medical-devices/safety-communications/do-not-use-smartwatches-or-smart-rings-measure-blood-glucose-levels-fda-safety-communication"),
    # Active Open-Source Smartwatch, JieLi RE, PPG & Diabetes Developer Groups
    ("Gadgetbridge (Codeberg)", "https://codeberg.org/Freeyourgadget/Gadgetbridge"),
    ("Espruino Open-Source Watch Firmware", "https://github.com/espruino/Espruino"),
    ("Espruino BangleApps Ecosystem", "https://github.com/espruino/BangleApps"),
    ("Espruino Bangle.js Official Portal", "https://www.espruino.com/Bangle.js"),
    ("Espruino Bangle.js VC31 PPG Driver Source", "https://github.com/espruino/Espruino/blob/master/libs/banglejs/jswrap_bangle.c"),
    ("kagaimiq jl-uboot-tool (JieLi pi32v2 Flash Dumper)", "https://github.com/kagaimiq/jl-uboot-tool"),
    ("kagaimiq JieLi Silicon RE Docs", "https://kagaimiq.github.io/jielie/"),
    ("Electronic Cats JieLi BLE Badge Research", "https://github.com/ElectronicCats/jieli-ble-badge-research"),
    ("atc1441 ATC_RF03_Ring (VC30F/VC31 Optical RE)", "https://github.com/atc1441/ATC_RF03_Ring"),
    ("ZSWatch Open Zephyr Smartwatch", "https://github.com/ZSWatch/ZSWatch"),
    ("InfiniTime Open PineTime Firmware", "https://github.com/InfiniTimeOrg/InfiniTime"),
    ("Peter Charlton ppg-beats Toolbox", "https://github.com/peterhcharlton/ppg-beats"),
    ("GODA_pyPPG Open PPG Biomarker Toolbox", "https://github.com/godamartonaron/GODA_pyPPG"),
    ("ProtoCentral Open Hardware PPG & ECG", "https://github.com/Protocentral"),
    ("NeuroKit2 Physiological DSP Suite", "https://github.com/neuropsychology/NeuroKit"),
    ("HeartPy PPG Heart Rate Toolkit", "https://github.com/paulvangentcom/heartrate_analysis_python"),
    ("Nightscout cgm-remote-monitor", "https://github.com/nightscout/cgm-remote-monitor"),
    ("NightscoutFoundation xDrip", "https://github.com/NightscoutFoundation/xDrip"),
    ("OpenAPS Organization", "https://github.com/openaps"),
    ("Customize5773 Non-Invasive PPG Glucose ML", "https://github.com/Customize5773/Non-Invasive-Glucose-Monitoring-System"),
    ("yasirsaleem502 Predict Glucose from PPG", "https://github.com/yasirsaleem502/Predict-Blood-Glucose-Level-Based-on-PPG-Signals"),
    ("Thunderclap-ui Non-Invasive Glucose Tool", "https://github.com/Thunderclap-ui/Non-Invasive_Glucose_Monitoring_Tool"),
]

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def probe_url(name: str, url: str):
    """Probe URL safely via HEAD/GET Range=0-1023 and return status and resolved final URL."""
    headers = {"User-Agent": UA, "Accept": "text/html,application/pdf,*/*"}
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers=headers, method=method)
            if method == "GET":
                req.add_header("Range", "bytes=0-1023")
            with urllib.request.urlopen(req, timeout=10) as resp:
                return {
                    "name": name,
                    "url": url,
                    "status": resp.status,
                    "final_url": resp.geturl(),
                    "content_type": resp.headers.get("Content-Type", ""),
                    "reachable": True,
                }
        except urllib.error.HTTPError as he:
            if method == "HEAD" and he.code in (403, 405, 501):
                continue
            print(f"[MIL-SPEC HANDLED FAULT] HTTP probe {name} ({url}): {he.code}")
            return {
                "name": name,
                "url": url,
                "status": he.code,
                "final_url": he.geturl() if hasattr(he, "geturl") else url,
                "reachable": he.code in (200, 206, 301, 302, 403),
                "note": f"HTTP {he.code}",
            }
        except Exception as exc:
            if method == "HEAD":
                continue
            print(f"[MIL-SPEC HANDLED FAULT] Network probe {name} ({url}): {exc}")
            return {
                "name": name,
                "url": url,
                "status": 0,
                "final_url": url,
                "reachable": False,
                "error": str(exc)[:180],
            }


def main():
    """Verify all candidate URLs and persist optical_sensor_sources_verified.json."""
    results = [probe_url(nm, u) for nm, u in CANDIDATE_URLS]
    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    ok = sum(1 for r in results if r.get("status") in (200, 202, 203, 206))
    waf = sum(1 for r in results if r.get("status") == 403)
    bad = [r["name"] for r in results if not r.get("reachable")]
    print(f"[OK] Probed {len(results)} URLs: OK={ok}, WAF-403={waf}, unreachable={len(bad)} -> {bad}")


if __name__ == "__main__":
    main()
