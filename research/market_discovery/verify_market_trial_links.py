"""Verify canonical external URLs for Market Discovery & Clinical Trials Report.

Probes every ClinicalTrials.gov study, FDA/international regulatory authority,
FHIR/CMS/EHR endpoint, ODM/remarketer portal, silicon vendor portal, and peer-reviewed
journal link before embedding in deliverables. Zero silent exceptions (MIL-SPEC).
"""

import json
import pathlib
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

OUT_PATH = (
    pathlib.Path(r"D:\veepoo\Charlie\research\market_discovery")
    / "market_and_trials_sources_verified.json"
)

CANDIDATE_URLS = [
    # ClinicalTrials.gov
    ("NCT05904769 (LifeLeaf PPG Glucose/BP/QRS)", "https://clinicaltrials.gov/study/NCT05904769"),
    ("NCT05504096 (Green PPG + AI Glucose)", "https://clinicaltrials.gov/study/NCT05504096"),
    ("NCT06717646 (Laser Spatiotemporal PPG)", "https://clinicaltrials.gov/study/NCT06717646"),
    ("NCT06088615 (DiaMonTech Mid-IR QCL Ulm)", "https://clinicaltrials.gov/study/NCT06088615"),
    ("NCT02800044 (Non-Invasive Glucose Sensors)", "https://clinicaltrials.gov/study/NCT02800044"),
    ("NCT03335800 (Apple Heart Study PPG AFib)", "https://clinicaltrials.gov/study/NCT03335800"),
    ("NCT04380415 (Fitbit Heart Study PPG AFib)", "https://clinicaltrials.gov/study/NCT04380415"),
    # Regulatory & US RPM Interoperability
    (
        "U.S. FDA Feb 2024 Smartwatch Glucose Warning",
        "https://www.fda.gov/medical-devices/safety-communications/"
        "do-not-use-smartwatches-or-smart-rings-measure-blood-glucose-levels-fda-safety-communication",
    ),
    ("Health Canada Recalls & Safety Alerts", "https://recalls-rappels.canada.ca/en"),
    (
        "UK MHRA Official Portal",
        "https://www.gov.uk/government/organisations/medicines-and-healthcare-products-regulatory-agency",
    ),
    ("Australia TGA Official Portal", "https://www.tga.gov.au/"),
    ("China NMPA English Portal", "https://english.nmpa.gov.cn/"),
    ("HL7 FHIR R4 Specification", "https://hl7.org/fhir/R4/"),
    ("CMS Medicare Portal (CPT RPM)", "https://www.cms.gov/"),
    ("Epic on FHIR Portal", "https://fhir.epic.com/"),
    # OEMs, Remarketers & Clinical R&D
    ("Veepoo Global B2B Portal", "https://www.veepoo.net/"),
    ("Veepoo China Portal", "https://www.veepoo.cn/"),
    ("FITAOS Remarketer Portal", "https://www.fitaos.com/"),
    ("JointCorp / J-Style ODM", "https://www.jointcorp.com/"),
    ("Fitvii Remarketer Portal", "https://www.fitvii.com/"),
    ("KOSPET Wearable Portal", "https://www.kospet.com/"),
    ("DiaMonTech (Germany/US)", "https://www.diamontech.com/"),
    ("Afon Technology (Glucowear UK)", "https://afontechnology.com/"),
    ("Know Labs (Bio-RFID US)", "https://www.knowlabs.co/"),
    ("Glucotrack (CBGM US)", "https://glucotrack.com/"),
    # Silicon & Optical Vendors
    ("ams-OSRAM Corporate Portal", "https://ams-osram.com/"),
    (
        "ams-OSRAM SFH 2703 Mouser Datasheet Portal",
        "https://www.mouser.com/ProductDetail/ams-OSRAM/SFH-2703",
    ),
    ("Goodix Developer Portal (GH3220)", "https://www.goodix.com/en"),
    ("Tianyi Hexin TYHX Portal (HX3690)", "https://www.tianyihexin.com/"),
    ("Zhuhai JieLi Tech Portal (AC701N/JL701N)", "https://www.zh-jieli.com/"),
    # Peer-Reviewed Papers
    ("John Allen (2007) PPG Clinical Measurement", "https://pubmed.ncbi.nlm.nih.gov/17322588/"),
    ("Charlton & Allen (2023) Wearable PPG Roadmap", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10686289/"),
]


def probe_url(label: str, url: str) -> dict:
    """Perform bounded HTTP HEAD/GET verification of a canonical URL."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = getattr(resp, "status", 200)
            ctype = resp.headers.get("Content-Type", "")
            final_url = resp.geturl()
            return {
                "label": label,
                "url": url,
                "final_url": final_url,
                "status": int(status),
                "content_type": ctype,
                "reachable": 200 <= int(status) < 400,
                "note": "OK",
            }
    except urllib.error.HTTPError as exc:
        print(f"[MIL-SPEC HANDLED FAULT] HTTP {exc.code} for {url}: {exc.reason}", file=sys.stderr)
        return {
            "label": label,
            "url": url,
            "final_url": url,
            "status": int(exc.code),
            "content_type": "",
            "reachable": exc.code in (403, 405, 429),
            "note": f"HTTP {exc.code}: {exc.reason}",
        }
    except Exception as exc:
        print(f"[MIL-SPEC HANDLED FAULT] Request failed for {url}: {exc}", file=sys.stderr)
        return {
            "label": label,
            "url": url,
            "final_url": url,
            "status": 0,
            "content_type": "",
            "reachable": False,
            "note": str(exc),
        }


def main() -> int:
    """Verify all candidate URLs and persist JSON audit artifact."""
    results = []
    for label, url in CANDIDATE_URLS:
        row = probe_url(label, url)
        results.append(row)
        print(f"[{row['status']:>3}] {label} -> {row['note']}")

    not_found = [r for r in results if r["status"] == 404]
    unreachable = [r for r in results if not r["reachable"]]
    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "total_checked": len(results),
        "http_404_count": len(not_found),
        "unreachable_count": len(unreachable),
        "sources": results,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"SAVED: {OUT_PATH} total={len(results)} 404={len(not_found)} unreachable={len(unreachable)}")
    return 1 if not_found else 0


if __name__ == "__main__":
    raise SystemExit(main())
