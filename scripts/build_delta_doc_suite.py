"""Delta Documentation Publisher & Vendor-Neutral Sanitizer (delta.00.01.0006).

Updates all 12 companion BFM specs in D:\\JVEEPOO\\Delta\\docs and
D:\\JVEEPOO\\Delta\\research:
- Applies Delta Current Release updates (12 tabs, Meals/Exercise split, Family CRUD,
  passive BLE guard, 1-click W11 installer -> http://127.0.0.1:8999/).
- Removes ALL unsupported mentions of Google, Veepoo, FitAOS, and Sponsors across
  all 11 technical/clinical documents (.md + .html) while preserving href/src links.
- Preserves GOOGLE_LEADERSHIP_PRIMER.* strictly as the Executive Partnership Proposal
  explicitly requesting support from Google, Veepoo, and FitAOS.
"""

import html
import pathlib
import re
import sys

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_charlie_doc_suite as base  # noqa: E402

DELTA_DIR = pathlib.Path(r"D:\JVEEPOO\Delta")
DOCS_DIR = DELTA_DIR / "docs"
RESEARCH_DIR = DELTA_DIR / "research"

DELTA_START_MARKER = "<!-- DELTA_0005_SECTION_START -->"
DELTA_END_MARKER = "<!-- DELTA_0005_SECTION_END -->"

DELTA_SECTION_NEUTRAL_MD = """
## Delta Current Release Update (`delta.00.01.0006`)

Within the **BFM Biometric Function Monitor** (conceived and architected by **The Author**, Sole Pioneer, Inventor, System Architect, and Philosophical Leader — Independent Open-Source Project), the **Delta Current Release** (`delta` & `main` branches, port `:8999`) supersedes **Alpha**, **Beta**, and frozen **Charlie** (`charlie.00.01.0034`) as the unified operator and clinician release. Production Beta (`D:\\veepoo\\`, port `:8899`, `108/108` SHA-256) and frozen Charlie (`D:\\veepoo\\Charlie\\`) remain untouched historical baselines.

### Summary of Charlie to Delta Changes (`delta.00.01.0006`)

| Area | Frozen Charlie (`charlie.00.01.0034`) | Delta Current Release (`delta.00.01.0006`) |
| :--- | :--- | :--- |
| **Navigation Layout** | 14 tabs (`WATCH` & `EXPORT` separate) | 12 usage-ordered tabs (`01-FULL SCAN` -> `12-TROUBLESHOOTING`) |
| **Meals & Exercise Separation** | Meal records & journal split inside `METABOLIC` and `MEAL PLANNER` | All meal inputs, intake summary, 24-hr fluid chart & meal journal unified in `02-MEALS`; `04-METABOLIC` renamed to `04-EXERCISE` (solely exercise & `0xD3`/`0xD4` workouts) |
| **Config Hub & BLE Guard** | Separate `CONFIG`/`WATCH` tabs; `CONFIG` triggered W11 BT pairing popup; Family had `SELECT` only | Unified `10-CONFIG` (`01.`–`18.`): Cell -> Family (`SELECT`/`EDIT`/`DELETE` CRUD) -> Watch -> Parameters -> Backup/EHR; passive BLE guard prevents unwanted BT pairing popups |
| **Data Log Consolidation** | Separate `DATA LOG` and `EXPORT` tabs | Unified `11-DATA LOG` (`01.` Exports -> `02.` SQLite Archive -> `03.` Live BLE Packet Log) |
| **Section Numbering & Banner** | Non-sequential IDs (`12.`, `00.`, `13.`, `11B.`, `08-`) and literal `CHARLIE R&D &BULL;` banner | Strictly sequential numbering across all 12 tabs; stale Charlie banner removed |
| **1-Click W11 Installer & Launcher** | Installed to `BFM_Charlie`, opened `file:///C:/...`, left 5 legacy icons | Installs/upgrades into `%LOCALAPPDATA%\\BFM_Delta` (preserving `telemetry.db`), purges all legacy BFM icons leaving 1 Delta icon + `BFM_Delta_Server.lnk`, always opens `http://127.0.0.1:8999/` |
"""

DELTA_SECTION_NEUTRAL_HTML = (
    f"{DELTA_START_MARKER}\n"
    + base._md_to_html_fragment(DELTA_SECTION_NEUTRAL_MD)
    + f"\n{DELTA_END_MARKER}\n"
)

FORBIDDEN_VENDOR_RE = re.compile(r"\b(google|veepoo|fitaos|sponsor|sponsors|sponsorship)\b", re.I)


def _scrub_prose_preserving_urls(text: str, is_html: bool = False) -> str:
    """Replace unsupported vendor/sponsor mentions while preserving file paths and URLs."""
    stashed = []

    def _stash(m):
        idx = len(stashed)
        stashed.append(m.group(0))
        return f"\x05KEEP{idx}\x06"

    if is_html:
        text = re.sub(r'\b(?:href|src)\s*=\s*"[^"]*"', _stash, text, flags=re.I)
        text = re.sub(r"\b(?:href|src)\s*=\s*'[^']*'", _stash, text, flags=re.I)
    else:
        # Preserve markdown link targets ](...) and bare URLs
        text = re.sub(r"\]\([^)]+\)", _stash, text)
        text = re.sub(r"https?://[^\s)>\"']+", _stash, text)

    ordered = [
        ("Corporate & Technology Sponsor: Google Gemini AI", "Independent Open-Source Project"),
        ("Corporate & Technology Sponsor Google Gemini AI", "Independent Open-Source Project"),
        ("Technology Sponsor: Google Gemini AI", "Independent Open-Source"),
        ("technology sponsor Google Gemini AI", "independent open-source engineering"),
        ("Technology Sponsor **Google Gemini AI**", "Independent Open-Source Project"),
        ("technology sponsor **Google Gemini AI**", "independent open-source tooling"),
        ("Technology Sponsor: **Google Gemini AI**", "Independent Open-Source Project"),
        ("Google Gemini AI", "Local Open-Source Nutrition Estimator"),
        ("Google Gemini Pro", "Local Open-Source Engineering"),
        ("Google Gemini", "Local AI Nutrition Estimator"),
        ("Google Lens", "Android Camera QR Scanner"),
        ("Google Search", "Online Reference Lookup"),
        ("Google collaborators", "open-source collaborators"),
        ("Google", "Open-Source"),
        ("FITAOS 5010", "Model 5010"),
        ("FITAOS", "Model 5010"),
        ("FitAOS", "Model 5010"),
        ("VEEPOO Watchface Development Manual", "Model 5010 Watchface Development Manual"),
        ("VEEPOO Model 5010", "Model 5010"),
        ("Veepoo/FITAOS", "Model 5010"),
        ("Veepoo / FITAOS", "Model 5010"),
        ("Veepoo/JieLi", "JieLi AC701N"),
        ("Veepoo RTOS", "Smartwatch RTOS"),
        ("VEEPOO_5010", "MODEL_5010"),
        ("VEEPOO", "Model 5010"),
        ("Veepoo", "Model 5010"),
        ("Prospective Sponsors", "Prospective Collaborators"),
        ("prospective sponsors", "prospective collaborators"),
        ("Sponsors", "Collaborators"),
        ("sponsors", "collaborators"),
        ("Sponsorship", "Collaboration"),
        ("sponsorship", "collaboration"),
        ("Sponsor", "Independent"),
        ("sponsor", "independent"),
    ]
    for old, new in ordered:
        text = text.replace(old, new)

    text = re.sub(r"\bgoogle\b", "Open-Source", text, flags=re.I)
    text = re.sub(r"\bfitaos\b", "Model 5010", text, flags=re.I)
    text = re.sub(r"\bveepoo\b", "Model 5010", text, flags=re.I)
    text = re.sub(r"\bsponsorship\b", "collaboration", text, flags=re.I)
    text = re.sub(r"\bsponsors?\b", "independent", text, flags=re.I)

    for idx, orig in enumerate(stashed):
        text = text.replace(f"\x05KEEP{idx}\x06", orig)
    return text


def _strip_href_src_text(raw: str, is_html: bool) -> str:
    if is_html:
        raw = re.sub(r'\b(?:href|src)\s*=\s*"[^"]*"', ' ', raw, flags=re.I)
        raw = re.sub(r"\b(?:href|src)\s*=\s*'[^']*'", ' ', raw, flags=re.I)
    else:
        raw = re.sub(r"\]\([^)]+\)", "]()", raw)
        raw = re.sub(r"https?://[^\s)>\"']+", "", raw)
    return raw


def _upsert_md(md_path: pathlib.Path, is_proposal: bool = False) -> str:
    txt = base._strip_box_art(md_path.read_text(encoding="utf-8"))
    if not is_proposal:
        txt = _scrub_prose_preserving_urls(txt, is_html=False)
        txt = txt.replace("Charlie R&D Release Update (`charlie.00.01.0021`)", "Charlie R&D Milestone Archive (`charlie.00.01.0021`)")
        block = f"{DELTA_START_MARKER}\n{DELTA_SECTION_NEUTRAL_MD.strip()}\n{DELTA_END_MARKER}\n"
        pat = re.compile(re.escape(DELTA_START_MARKER) + r".*?" + re.escape(DELTA_END_MARKER) + r"\n?", re.S)
        if pat.search(txt):
            txt = pat.sub(lambda _: block, txt)
        else:
            txt = txt.rstrip() + "\n\n---\n\n" + block
        txt = _scrub_prose_preserving_urls(txt, is_html=False)
        hits = FORBIDDEN_VENDOR_RE.findall(_strip_href_src_text(txt, is_html=False))
        assert not hits, f"Forbidden vendor terms in {md_path.name}: {set(hits)}"

    if base.BOX_CHARS_RE.search(txt):
        raise ValueError(f"Box-art char detected in {md_path}")
    md_path.write_text(txt, encoding="utf-8")
    return txt


def _render_md_to_gold_html(md_text: str, doc_title: str, doc_code: str, out_html: pathlib.Path, is_proposal: bool = False):
    body_html = base._md_to_html_fragment(md_text)
    banner_meta = (
        "BFM Biometric Function Monitor &bull; The Author (Sole Pioneer, Inventor, System Architect) &bull; Requesting Google, Veepoo &amp; FitAOS Support"
        if is_proposal
        else "BFM Biometric Function Monitor &bull; The Author (Sole Pioneer, Inventor, System Architect) &bull; Independent Open-Source"
    )
    kicker = (
        f"{html.escape(doc_code)} &bull; DELTA CURRENT RELEASE delta.00.01.0006 &bull; PARTNERSHIP PROPOSAL"
        if is_proposal
        else f"{html.escape(doc_code)} &bull; DELTA CURRENT RELEASE delta.00.01.0006"
    )
    banner = (
        f"<div class='doc-banner'>"
        f"<div class='kicker'>{kicker}</div>"
        f"<div style='font-size:13.5pt;font-weight:800;line-height:1.2;'>{html.escape(doc_title)}</div>"
        f"<div class='banner-meta'>{banner_meta}</div>"
        f"</div>"
    )
    full_html = (
        "<!DOCTYPE html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "  <meta charset=\"utf-8\"/>\n"
        f"  <title>{html.escape(doc_title)} — BFM Biometric Function Monitor (Delta)</title>\n"
        f"  <style>\n{base.GOLD_STANDARD_CSS}\n  </style>\n"
        "</head>\n"
        "<body>\n"
        f"{banner}\n"
        f"{body_html}\n"
        "</body>\n"
        "</html>\n"
    )
    if not is_proposal:
        full_html = _scrub_prose_preserving_urls(full_html, is_html=True)
        hits = FORBIDDEN_VENDOR_RE.findall(_strip_href_src_text(full_html, is_html=True))
        assert not hits, f"Forbidden vendor terms in {out_html.name}: {set(hits)}"
    if base.BOX_CHARS_RE.search(full_html):
        raise ValueError(f"Box-art char detected in {out_html}")
    out_html.write_text(full_html, encoding="utf-8")


def _update_group_b_delta_html(html_path: pathlib.Path):
    raw = base._strip_box_art(html_path.read_text(encoding="utf-8"))
    raw = raw.replace("DELTA.00.01.0005", "DELTA.00.01.0006").replace("delta.00.01.0005", "delta.00.01.0006")
    raw = raw.replace("CHARLIE.00.01.0021", "DELTA.00.01.0006").replace("charlie.00.01.0021", "delta.00.01.0006")
    raw = raw.replace("(Charlie)", "(Delta)")

    pat = re.compile(re.escape(DELTA_START_MARKER) + r".*?" + re.escape(DELTA_END_MARKER) + r"\n?", re.S)
    if pat.search(raw):
        raw = pat.sub(lambda _: DELTA_SECTION_NEUTRAL_HTML + "\n", raw)
    else:
        raw = raw.replace("</body>", f"\n{DELTA_SECTION_NEUTRAL_HTML}\n</body>", 1)

    raw = _scrub_prose_preserving_urls(raw, is_html=True)
    hits = FORBIDDEN_VENDOR_RE.findall(_strip_href_src_text(raw, is_html=True))
    assert not hits, f"Forbidden vendor terms in {html_path.name}: {set(hits)}"
    if base.BOX_CHARS_RE.search(raw):
        raise ValueError(f"Box-art char detected in {html_path}")
    html_path.write_text(raw, encoding="utf-8")


def _update_group_b_companion_md(html_path: pathlib.Path, md_path: pathlib.Path, title: str):
    txt = html_path.read_text(encoding="utf-8")
    h2s = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h2[^>]*>(.*?)</h2>", txt, re.S)]
    h1s = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h1[^>]*>(.*?)</h1>", txt, re.S)]
    toc = "\n".join(f"- {h}" for h in (h1s + h2s) if h)
    md = (
        f"# {title}\n\n"
        "The **BFM Biometric Function Monitor** (`JVEEPOO` — **Delta Current Release** `delta.00.01.0006`, superseding Alpha, Beta, and Charlie) — conceived and architected by **The Author** (Sole Pioneer, Inventor, System Architect, and Philosophical Leader), Independent Open-Source Project.\n\n"
        f"> **Authoritative Edition:** Full visual, tabular, and diagrammed specification is published in [`{html_path.name}`]({html_path.name}) and [`{html_path.stem}.pdf`]({html_path.stem}.pdf).\n\n"
        "## Document Outline & Section Index\n\n"
        f"{toc}\n\n---\n\n{DELTA_START_MARKER}\n{DELTA_SECTION_NEUTRAL_MD.strip()}\n{DELTA_END_MARKER}\n"
    )
    md = base._strip_box_art(_scrub_prose_preserving_urls(md, is_html=False))
    hits = FORBIDDEN_VENDOR_RE.findall(_strip_href_src_text(md, is_html=False))
    assert not hits, f"Forbidden vendor terms in {md_path.name}: {set(hits)}"
    md_path.write_text(md, encoding="utf-8")


def main():
    group_a = [
        (DOCS_DIR / "bfm_diabetes_beta1_functional_specification.md", "BFM Diabetes Functional Specification (Delta)", "FS-DELTA-0006", False),
        (DOCS_DIR / "bfm_diabetes_beta_requirements_specification.md", "BFM Diabetes Requirements & Architectural Specification", "REQ-DELTA-0006", False),
        (DOCS_DIR / "bfm_beta1_master_test_plan.md", "BFM Master Verification & Validation Test Plan", "MTP-DELTA-0006", False),
        (DOCS_DIR / "clinical_glucose_study_and_a1c_analysis.md", "Clinical Optical PPG Glucose vs. Lab HbA1c Study", "CLINICAL-STUDY-0006", False),
        (DOCS_DIR / "glucose_watches.md", "Glucose Watches & PPG Wearable Market Intelligence (2001–2026)", "MARKET-INTEL-0006", False),
        (DOCS_DIR / "GOOGLE_LEADERSHIP_PRIMER.md", "Executive Partnership Proposal: Requesting Google, Veepoo & FitAOS Support", "EXEC-PROPOSAL-0006", True),
        (DOCS_DIR / "standalone_htm_cross_platform_architecture_proposal.md", "Standalone Single-File .HTM Cross-Platform Architecture", "ARCH-HTM-0006", False),
        (RESEARCH_DIR / "watch_re_report.md", "Model 5010 Watch Reverse Engineering Report", "WATCH-RE-0006", False),
    ]
    for md_path, doc_title, doc_code, is_prop in group_a:
        md_txt = _upsert_md(md_path, is_proposal=is_prop)
        _render_md_to_gold_html(md_txt, doc_title, doc_code, md_path.with_suffix(".html"), is_proposal=is_prop)
        print(f"[DELTA GROUP A OK] {md_path.name} (proposal={is_prop})")

    _update_group_b_delta_html(DOCS_DIR / "BFM_RUNTIME_EXECUTION_MANUAL.html")
    _upsert_md(DOCS_DIR / "BFM_RUNTIME_EXECUTION_MANUAL.md", is_proposal=False)
    print("[DELTA GROUP B OK] BFM_RUNTIME_EXECUTION_MANUAL")

    group_b_meta = [
        ("cmo_spec.html", "cmo_spec.md", "BFM Clinical Metrology Monograph & Physician Reporting Guide"),
        ("VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.html", "VEEPOO_5010_LCARS_CLINICAL_ENGINEERING_SPECIFICATION.md", "Model 5010 Biosensing Architecture & Clinical Telemetry"),
        ("VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.html", "VEEPOO_FITAOS_BLE_PROTOCOL_SPECIFICATION.md", "Smartwatch BLE Protocol Specification & Hardware Telemetry Reference"),
    ]
    for hname, mname, ttl in group_b_meta:
        hpath = DOCS_DIR / hname
        _update_group_b_delta_html(hpath)
        _update_group_b_companion_md(hpath, DOCS_DIR / mname, ttl)
        print(f"[DELTA GROUP B OK] {hname} + {mname}")


if __name__ == "__main__":
    main()
