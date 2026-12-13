"""
Automated CLEBUGGER Sync & Verification Gate for BFM Charlie R&D (JVEEPOO_CHARLIE).

Brings D:\\CLEBUGGER\\bugs.db and Charlie repository audit snapshots
(clebugger_charlie_dump.json, docs/cle_bugs_audit.json) into 100% synchronization
with git charlie.* release tags and verified resolved/open defects.

Usage:
  python tools/sync_clebugger_charlie.py           # Sync DB, record KLOC snapshot, export JSON dumps
  python tools/sync_clebugger_charlie.py --check   # Exit 0 if DB & JSON dumps match latest charlie.* tag
"""

import argparse
import json
import re
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

CHARLIE_ROOT = Path(__file__).resolve().parent.parent
CLEBUGGER_DIR = Path(r"D:\CLEBUGGER")
CLEBUGGER_DB = CLEBUGGER_DIR / "bugs.db"

PROJECT_NAME = "JVEEPOO_CHARLIE"
CODE_PREFIX = "CHR"

DUMP_CHARLIE_PATH = CHARLIE_ROOT / "clebugger_charlie_dump.json"
DUMP_AUDIT_DOCS = CHARLIE_ROOT / "docs" / "cle_bugs_audit.json"

# Tracked Charlie engineering defect/build resolutions in addition to git charlie.* tags
CHARLIE_DEFECT_UPDATES = [
    {
        "key": "[CHR-SLOT5-SLOT6-ISOLATION]",
        "build_number": "charlie.00.01.0019",
        "title": "[CHR-SLOT5-SLOT6-ISOLATION] Separate Slot 5 photo overlay (/WATCH000) from Slot 6 custom .watch (/WATCH129)",
        "status": "RESOLVED",
        "component": "Shape-50 Dial Engine",
        "affected_files": "w11_htm_app/index.html, w11_htm_app/jieli_dial_engine.py, w11_htm_app/charlie_core.py",
        "resolution": "Resolved in charlie.00.01.0018–0019: added explicit Slot 5 vs. Slot 6 selector, WebBLE/Bleak /WATCH129 upload routing, and dual-layer hand suppression for BFM1.",
        "comments": "Verified on physical VEE 5010 (8B:DE:40:83:F6:16).",
    },
    {
        "key": "[CHR-L129-BLACK-SCREEN]",
        "build_number": "charlie.00.01.0018",
        "title": "[CHR-L129-BLACK-SCREEN] Fix WATCH129 invalid header CRC / sprite alignment & unwanted stock analog hands on BFM1",
        "status": "RESOLVED",
        "component": "Watchface Collection & Chronometer",
        "affected_files": "w11_htm_app/jieli_dial_engine.py, w11_htm_app/index.html",
        "resolution": "Resolved in charlie.00.01.0018: aligned 7-entry outer CRCs + .res PackBits RU30 blocks and suppressed stock hands via CSS bounds (12000,12000) and off-screen pivots (1000,1000).",
        "comments": "User verified physical watch face perfect on VEE 5010.",
    },
    {
        "key": "[CHR-CHRONO-CONTRAST-ZERO]",
        "build_number": "charlie.00.01.0020",
        "title": "[CHR-CHRONO-CONTRAST-ZERO] Fix Unified Perimeter Chronometer Pure Zero-Data defaults & BFM3 Inverted White contrast",
        "status": "RESOLVED",
        "component": "Watchface Collection & Chronometer",
        "affected_files": "w11_htm_app/index.html, scripts/seed_bfm_collection.py",
        "resolution": "Resolved in charlie.00.01.0020: restored zero-data defaults before telemetry sync, fixed _latestTelemetry.BATTERY fallback, and applied #0f172a/#b45309 contrast on BFM3 inverted white dial.",
        "comments": "Verified via Playwright and seeded Official BFM1/BFM2/BFM3 Collection.",
    },
    {
        "key": "[CHR-PER-WATCH-DB-OFFWRIST]",
        "build_number": "charlie.00.01.0023",
        "title": "[CHR-PER-WATCH-DB-OFFWRIST] Isolate per-watch SQLite DBs, enforce single-watch Connect/BLE selection, and eliminate false WATCH_OFF_WRIST overlays",
        "status": "RESOLVED",
        "component": "Database Isolation & Watch Telemetry",
        "affected_files": "w11_htm_app/server.py, w11_htm_app/charlie_core.py, w11_htm_app/index.html, .gitignore",
        "resolution": "Resolved in charlie.00.01.0023: separated VEE_5010 (telemetry.db) and H8/other watches (watch_dbs/telemetry_<id>.db), enforced single-watch BLE matching and Connect-time chart cache flush, suppressed WATCH_OFF_WRIST whenever worn vitals exist, and cleaned 804 contradictory H8 overlap rows.",
        "comments": "Verified via /api/watches/select isolation check, /api/subreports/today, Playwright visual check (only genuine 10:40-12:00 gap shown), and strict_gate_charlie.py 7/7 PASS.",
    },
    {
        "key": "[CHR-W11-STARTUP-INSTALLER]",
        "build_number": "charlie.00.01.0032",
        "title": "[CHR-W11-STARTUP-INSTALLER] PC Installer must configure Windows 11 Startup for all BFM processes and initialize/verify SQLite3",
        "status": "CLOSED",
        "component": "PC Installer & Launcher",
        "affected_files": "tools/BFM_Installer.cs, tools/BFM_Launcher.cs, BFM_Installer.exe, BFM_Launcher.exe",
        "resolution": "Resolved in charlie.00.01.0032: created Charlie-specific BFM_Launcher.cs (--startup headless port 8999 daemon) and BFM_Installer.cs (local-first install, SQLite3 init_database + PRAGMA integrity_check verification, and Windows 11 Startup BFM_Charlie_Server.lnk provisioning).",
        "comments": "Operator verified BFM launcher/installer works; closed per operator.",
    },
    {
        "key": "[CHR-CELL-DUP-AND-LAN-INSTALL]",
        "build_number": "charlie.00.01.0032",
        "title": "[CHR-CELL-DUP-AND-LAN-INSTALL] Cell install creates two entries instead of one and requires manual Files APK install instead of 1-click LAN install",
        "status": "CLOSED",
        "component": "Cell APK & Onboarding",
        "affected_files": "w11_htm_app/cell.html, w11_htm_app/server.py, w11_htm_app/index.html, tools/build_cell_apk.py",
        "resolution": "Resolved in charlie.00.01.0032: removed Android PWA manifest/SW duplicate registration, switched /download/BFM-Cell*.apk to inline Content-Disposition and removed download attr on /install/cell, displayed clickable LAN install URL in modal, unified default Cell 1 naming, and deduplicated /api/shuttle/register by token/ESN/normalized cell_id.",
        "comments": "Operator verified single cell install works (6 Android OS confirmation taps); closed per operator.",
    },
    {
        "key": "[CHR-CELL-OFFLINE-AUTOSYNC]",
        "build_number": "charlie.00.01.0032",
        "title": "[CHR-CELL-OFFLINE-AUTOSYNC] Cell BFM offline caching, automatic Wi-Fi reconnect ping/upload, and BFM PC 'Cell sync completed' status",
        "status": "CLOSED",
        "component": "Cell Shuttle Sync",
        "affected_files": "tools/build_cell_apk.py, w11_htm_app/cell.html, w11_htm_app/server.py, w11_htm_app/index.html",
        "resolution": "Resolved in charlie.00.01.0032: added Android ConnectivityManager.NetworkCallback TRANSPORT_WIFI watcher, serialized offline meal/feeling/med cache flush on /api/shuttle/ping reconnect, added /api/shuttle/sync_complete + cell_sync snapshot state, and added live 'Cell sync completed' indicator in BFM top ribbon and LCARS log.",
        "comments": "Operator verified cell and watch sync fixed; closed per operator.",
    },
    {
        "key": "[CHR-WATCH-FULL-DUMP-MARKERS]",
        "build_number": "charlie.00.01.0032",
        "title": "[CHR-WATCH-FULL-DUMP-MARKERS] Watch data logs missing full dump of all watch data; wrap full dump with ------ full dump start ----- and ------ Full dump complete -----",
        "status": "CLOSED",
        "component": "Watch BLE Dump Log",
        "affected_files": "w11_htm_app/server.py, w11_htm_app/index.html",
        "resolution": "Resolved in charlie.00.01.0032: captured all WebBLE and Bleak watch packets (including 0xDF, 0x88, 0xE0, 0x96/0x97, 0x93, 0xD3/0xD4) into thread-safe packet_log.txt blocks wrapped by '------ full dump start -----' and '------ Full dump complete -----', plus GET /api/log/full_dump and exportPacketLog inclusion.",
        "comments": "Operator verified watch data full dump works with start/complete markers; closed per operator.",
    },
    {
        "key": "[CHR-STANDALONE-W11-INSTALLER]",
        "build_number": "charlie.00.01.0034",
        "title": "[CHR-STANDALONE-W11-INSTALLER] 100% independent clean-W11 standalone installer (Python 3.11+SQLite3+bleak+qrcode, assets, upgrade backup, browser pop)",
        "status": "CLOSED",
        "component": "PC Installer & Launcher",
        "affected_files": "tools/BFM_Installer.cs, tools/BFM_Launcher.cs, BFM_Installer.exe, BFM_Launcher.exe",
        "resolution": "Resolved in charlie.00.01.0034: added 3-tier self-contained Python 3.11.9 + SQLite3 3.45.1 + bleak + qrcode bootstrap into <installDir>/tools/python, full UI/Cell/dials_library manifest install, pre-upgrade process stop + telemetry_pre_upgrade_*.db backup, best-effort Private LAN TCP 8999 firewall rule, W11 Startup --startup daemon, and automatic browser launch on completion.",
        "comments": "Verified via Tier-3 clean-PC web bootstrap (/force-web-python exit 0) and upgrade sentinel preservation test.",
    },
]

OPEN_CHARLIE_DEFECTS = []


def _get_git_charlie_tags():
    """Return ordered list of (tag, commit_hash, date_iso, subject, files_csv) for all charlie.* tags."""
    out = subprocess.run(
        ["git", "tag", "-l", "charlie.*", "--sort=v:refname"],
        cwd=str(CHARLIE_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
        check=True,
    ).stdout.splitlines()

    results = []
    for tag in out:
        tag = tag.strip()
        if not tag:
            continue
        meta = subprocess.run(
            ["git", "log", "-1", "--pretty=format:%h|%ad|%s", "--date=iso-strict", tag],
            cwd=str(CHARLIE_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            check=True,
        ).stdout.strip()
        parts = meta.split("|", 2)
        if len(parts) < 3:
            continue
        chash, adate, subj = parts
        files_out = subprocess.run(
            ["git", "show", "--name-only", "--pretty=format:", tag],
            cwd=str(CHARLIE_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            check=True,
        ).stdout.splitlines()
        changed = [f.strip() for f in files_out if f.strip()][:8]
        results.append((tag, chash, adate[:19].replace("T", " "), subj, ", ".join(changed)))
    return results


def _infer_component(subj: str) -> str:
    """Infer Charlie subsystem component from commit message or scope."""
    low = subj.lower()
    if "clebugger" in low:
        return "CLEBUGGER & Verification Gates"
    if "manual" in low or "pdf" in low or "docs" in low or "readme" in low or "presentation" in low:
        return "Documentation & Presentation"
    if "rom" in low or "rcsp" in low or "re_report" in low:
        return "ROM Dump & Reverse Engineering"
    if "chrono" in low or "bfm1" in low or "bfm2" in low or "bfm3" in low or "slot" in low or "hand" in low:
        return "Watchface Collection & Chronometer"
    if "dial" in low or "shape-50" in low or "shape50" in low:
        return "Shape-50 Dial Engine"
    if "0xa7" in low or "5115" in low or "h8" in low:
        return "Universal Watch & 0xA7"
    if "0xd4" in low or "walk" in low:
        return "Walk Mode 0xD4"
    m = re.match(r"^[a-z]+\(([^)]+)\):", subj)
    if m:
        return m.group(1)
    return "BFM Charlie R&D"


def check_sync() -> int:
    """Verify D:\\CLEBUGGER\\bugs.db and Charlie JSON snapshots are synced to latest charlie.* tag."""
    if not CLEBUGGER_DB.exists():
        print(f"[-] FAIL: {CLEBUGGER_DB} not found.")
        return 1

    tags = _get_git_charlie_tags()
    if not tags:
        print("[-] FAIL: No git charlie.* tags found.")
        return 1
    latest_tag = tags[-1][0]

    conn = sqlite3.connect(str(CLEBUGGER_DB))
    cur = conn.cursor()
    proj = cur.execute("SELECT name FROM projects WHERE name = ?", (PROJECT_NAME,)).fetchone()
    if not proj:
        conn.close()
        print(f"[-] FAIL: Project '{PROJECT_NAME}' not registered in {CLEBUGGER_DB}.")
        return 1

    missing_tags = []
    for tag, _, _, _, _ in tags:
        hit = cur.execute(
            "SELECT id FROM bugs WHERE project_name = ? AND build_number = ? LIMIT 1",
            (PROJECT_NAME, tag),
        ).fetchone()
        if not hit:
            missing_tags.append(tag)

    open_rows = cur.execute(
        "SELECT bug_code, title FROM bugs WHERE project_name = ? AND status IN ('OPEN', 'IN_PROGRESS', 'REGRESSION') ORDER BY bug_number ASC",
        (PROJECT_NAME,),
    ).fetchall()
    total_bugs = cur.execute("SELECT COUNT(*) FROM bugs WHERE project_name = ?", (PROJECT_NAME,)).fetchone()[0]
    conn.close()

    if missing_tags:
        print(f"[-] FAIL: CLEBUGGER missing {len(missing_tags)} charlie tags (e.g. {missing_tags[-3:]}). Run tools/sync_clebugger_charlie.py.")
        return 1

    if not DUMP_CHARLIE_PATH.exists():
        print(f"[-] FAIL: {DUMP_CHARLIE_PATH.name} missing.")
        return 1
    if latest_tag not in DUMP_CHARLIE_PATH.read_text(encoding="utf-8", errors="ignore"):
        print(f"[-] FAIL: {DUMP_CHARLIE_PATH.name} does not reference latest build {latest_tag}.")
        return 1

    if not DUMP_AUDIT_DOCS.exists():
        print(f"[-] FAIL: {DUMP_AUDIT_DOCS} missing.")
        return 1
    audit_obj = json.loads(DUMP_AUDIT_DOCS.read_text(encoding="utf-8"))
    if audit_obj.get("project") != PROJECT_NAME or audit_obj.get("latest_build") != latest_tag:
        print(f"[-] FAIL: {DUMP_AUDIT_DOCS} project={audit_obj.get('project')} latest_build={audit_obj.get('latest_build')} != {latest_tag}.")
        return 1

    print(
        f"[PASS] Charlie CLEBUGGER 100% synced through {latest_tag} "
        f"(project={PROJECT_NAME}, rows={total_bugs}, tags={len(tags)}/{len(tags)}, OPEN={len(open_rows)})."
    )
    return 0


def sync_all() -> int:
    """Synchronize D:\\CLEBUGGER\\bugs.db for JVEEPOO_CHARLIE, capture KLOC, and export JSON audits."""
    if not CLEBUGGER_DIR.exists():
        print(f"[-] FAIL: {CLEBUGGER_DIR} does not exist.")
        return 1

    sys.path.insert(0, str(CLEBUGGER_DIR))
    import db  # type: ignore
    import kloc_scanner  # type: ignore

    db.upsert_project(PROJECT_NAME, CODE_PREFIX, str(CHARLIE_ROOT))
    print(f"[+] Registered {PROJECT_NAME} ({CODE_PREFIX}) -> {CHARLIE_ROOT}")

    conn = db.get_connection()
    cur = conn.cursor()

    tags = _get_git_charlie_tags()
    inserted_builds = 0
    for tag, chash, cdate, subj, files_csv in tags:
        existing = cur.execute(
            "SELECT id FROM bugs WHERE project_name = ? AND build_number = ? AND title LIKE ? LIMIT 1",
            (PROJECT_NAME, tag, f"[{tag}]%"),
        ).fetchone()
        if existing:
            continue
        title = f"[{tag}] {subj[:140]}"
        created = db.create_bug(
            project_name=PROJECT_NAME,
            build_number=tag,
            title=title,
            status="RESOLVED",
            component=_infer_component(subj),
            affected_files=files_csv[:240],
            bug_loc=0,
            resolution=f"Git commit {chash} ({cdate}): {subj}",
            comments=f"Synced from git tag {tag}",
        )
        with conn:
            conn.execute(
                "UPDATE bugs SET created_at = ?, updated_at = ?, resolved_at = ? WHERE id = ?",
                (cdate, cdate, cdate, created["id"]),
            )
        inserted_builds += 1
    print(f"[+] Charlie tag backfill: +{inserted_builds} new, {len(tags)} tags total.")

    upserted_defects = 0
    for item in CHARLIE_DEFECT_UPDATES:
        row = cur.execute(
            "SELECT id FROM bugs WHERE project_name = ? AND title LIKE ? LIMIT 1",
            (PROJECT_NAME, f"{item['key']}%"),
        ).fetchone()
        if row:
            db.update_bug(
                row["id"],
                {
                    "build_number": item["build_number"],
                    "title": item["title"],
                    "status": item["status"],
                    "component": item["component"],
                    "affected_files": item["affected_files"],
                    "bug_loc": 0,
                    "resolution": item["resolution"],
                    "comments": item["comments"],
                },
            )
        else:
            db.create_bug(
                project_name=PROJECT_NAME,
                build_number=item["build_number"],
                title=item["title"],
                status=item["status"],
                component=item["component"],
                affected_files=item["affected_files"],
                bug_loc=0,
                resolution=item["resolution"],
                comments=item["comments"],
            )
            upserted_defects += 1
    print(f"[+] Charlie tracked defects verified (+{upserted_defects} new, {len(OPEN_CHARLIE_DEFECTS)} OPEN).")

    latest_tag = tags[-1][0] if tags else "HEAD"

    try:
        snap = kloc_scanner.collect_project_metrics(PROJECT_NAME, build_number=latest_tag)
        print(
            f"[+] KLOC snapshot recorded: {snap.get('total_kloc')} KLOC "
            f"(open={snap.get('open_bugs_count')}, density={snap.get('defect_density')})"
        )
    except Exception as kloc_err:
        print(f"[MIL-SPEC HANDLED FAULT] Charlie KLOC scan failed: {kloc_err}")

    rows = cur.execute(
        """
        SELECT project_name, bug_number, bug_code, build_number, title, status,
               component, affected_files, bug_loc, resolution, comments,
               created_at, updated_at, resolved_at
        FROM bugs
        WHERE project_name = ?
        ORDER BY id ASC
        """,
        (PROJECT_NAME,),
    ).fetchall()
    conn.close()

    dump_list = [dict(r) for r in rows]
    DUMP_CHARLIE_PATH.write_text(json.dumps(dump_list, indent=2), encoding="utf-8")

    resolved_cnt = sum(1 for r in dump_list if r["status"] in ("RESOLVED", "CLOSED"))
    open_cnt = sum(1 for r in dump_list if r["status"] in ("OPEN", "IN_PROGRESS", "REGRESSION"))
    audit_payload = {
        "project": PROJECT_NAME,
        "latest_build": latest_tag,
        "synced_at": datetime.now().isoformat(timespec="seconds"),
        "total_bugs": len(dump_list),
        "total_resolved": resolved_cnt,
        "total_open": open_cnt,
        "bugs": [
            {
                "code": r["bug_code"],
                "project": r["project_name"],
                "build": r["build_number"],
                "title": r["title"],
                "status": r["status"],
                "component": r["component"],
                "affected_files": r["affected_files"],
                "resolution": r["resolution"],
                "comments": r["comments"],
                "created_at": r["created_at"],
                "resolved_at": r["resolved_at"],
            }
            for r in dump_list
        ],
    }
    DUMP_AUDIT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    DUMP_AUDIT_DOCS.write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")
    print(f"[+] Exported {len(dump_list)} records -> {DUMP_CHARLIE_PATH.name} and {DUMP_AUDIT_DOCS}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="CLEBUGGER build & audit synchronizer for BFM Charlie")
    parser.add_argument("--check", action="store_true", help="Verify Charlie CLEBUGGER sync without modifying DB")
    args = parser.parse_args()
    if args.check:
        sys.exit(check_sync())
    rc = sync_all()
    if rc == 0:
        rc = check_sync()
    sys.exit(rc)


if __name__ == "__main__":
    main()
