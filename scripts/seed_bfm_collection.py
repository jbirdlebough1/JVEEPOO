"""Seed the official BFM custom watch face collection (BFM1, BFM2, BFM3) via live Charlie Chrome renderer."""

import json
import pathlib
import subprocess
import sys

CHARLIE_DIR = pathlib.Path(r"D:\veepoo\Charlie")
sys.path.insert(0, str(CHARLIE_DIR / "w11_htm_app"))
import jieli_dial_engine as jde


def clean_stale_entries():
    """Remove uncoded legacy BFM_Live_Glucose_Dial_* entries before canonical seeding."""
    items = jde._load_manifest()
    stale_ids = [
        it.get("id")
        for it in items
        if str(it.get("id") or "").startswith("BFM_Live_Glucose_Dial_")
    ]
    for did in stale_ids:
        jde.delete_custom_dial(did)


def main():
    clean_stale_entries()
    js_path = CHARLIE_DIR / "scripts" / "seed_bfm_collection.js"
    res = subprocess.run(["node", str(js_path)], capture_output=True, text=True, timeout=60)
    print(res.stdout.strip())
    if res.returncode != 0:
        print(res.stderr.strip(), file=sys.stderr)
        sys.exit(res.returncode)
    manifest = jde._load_manifest()
    codes = [it.get("collection_code") for it in manifest]
    print("Manifest order:", json.dumps([(it.get("collection_code"), it.get("id"), it.get("layout_mode"), it.get("theme")) for it in manifest]))
    for req in ("BFM1", "BFM2", "BFM3"):
        if req not in codes:
            raise RuntimeError(f"Missing seeded collection face: {req}")


if __name__ == "__main__":
    main()
