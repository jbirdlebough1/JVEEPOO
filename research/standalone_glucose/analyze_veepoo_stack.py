"""Deep static analyzer for Veepoo vpprotocol, vpbluetooth, libnative-lib.so, and third-party SDK artifacts.

Outputs veepoo_sdk_native_audit.json in D:\\veepoo\\Charlie\\research\\standalone_glucose\\.
"""

import io
import json
import pathlib
import re
import struct
import zipfile

ROOT = pathlib.Path(r"D:\veepoo")
VPPROTO_SRC = ROOT / "opt2_decompiled" / "vpprotocol" / "sources"
VPBT_SRC = ROOT / "opt2_decompiled" / "vpbluetooth" / "sources"
JNI_ARM64 = ROOT / "opt1_sdk_official" / "android_sdk_source" / "jniLibs" / "arm64-v8a"
JAR_CORE = ROOT / "opt1_sdk_official" / "android_sdk_source" / "jar_core"
JAR_BASE = ROOT / "opt1_sdk_official" / "android_sdk_source" / "jar_base"
OUT_JSON = pathlib.Path(__file__).resolve().parent / "veepoo_sdk_native_audit.json"


def parse_elf64_dynsym(blob: bytes):
    """Minimal pure-Python ELF64 .dynsym + .dynstr parser for exported/imported C/JNI symbols."""
    if blob[:4] != b"\x7fELF" or blob[4] != 2:
        return {"error": "Not ELF64"}
    e_shoff = struct.unpack_from("<Q", blob, 40)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", blob, 58)
    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link, sh_info, sh_addralign, sh_entsize = struct.unpack_from(
            "<IIQQQQIIQQ", blob, off
        )
        sections.append({
            "idx": i,
            "sh_name": sh_name,
            "sh_type": sh_type,
            "sh_offset": sh_offset,
            "sh_size": sh_size,
            "sh_link": sh_link,
            "sh_entsize": sh_entsize,
        })
    shstr = sections[e_shstrndx]
    shstr_bytes = blob[shstr["sh_offset"]:shstr["sh_offset"] + shstr["sh_size"]]

    def cstr(buf, pos):
        end = buf.find(b"\x00", pos)
        if end == -1:
            end = len(buf)
        return buf[pos:end].decode("utf-8", errors="ignore")

    syms = []
    sec_names = []
    for s in sections:
        sname = cstr(shstr_bytes, s["sh_name"])
        sec_names.append(sname)
        if s["sh_type"] == 11 and s["sh_link"] < len(sections) and s["sh_entsize"] >= 24:  # SHT_DYNSYM
            strsec = sections[s["sh_link"]]
            strtab = blob[strsec["sh_offset"]:strsec["sh_offset"] + strsec["sh_size"]]
            count = s["sh_size"] // s["sh_entsize"]
            for idx in range(count):
                soff = s["sh_offset"] + idx * s["sh_entsize"]
                st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from("<IBBHQQ", blob, soff)
                name = cstr(strtab, st_name)
                if name:
                    syms.append({"name": name, "defined": st_shndx != 0, "size": st_size})
    defined = [x["name"] for x in syms if x["defined"]]
    undefined = [x["name"] for x in syms if not x["defined"]]
    return {"sections": sec_names, "defined_count": len(defined), "defined_symbols": defined, "undefined_count": len(undefined)}


def scan_java_tree(base_dir: pathlib.Path, keywords):
    """Collect Java file hits matching keywords plus top-level package distribution."""
    packages = {}
    hits = {}
    for kw in keywords:
        hits[kw] = []
    for jf in base_dir.rglob("*.java"):
        rel = jf.relative_to(base_dir).as_posix()
        parts = rel.split("/")
        pkg = "/".join(parts[:-1])
        packages[pkg] = packages.get(pkg, 0) + 1
        txt = jf.read_text(encoding="utf-8", errors="ignore")
        low = txt.lower()
        for kw in keywords:
            if kw in low:
                # Extract first 3 matching lines for compact inspection
                lines = [ln.strip() for ln in txt.splitlines() if kw in ln.lower()][:4]
                hits[kw].append({"file": rel, "sample_lines": lines})
    return {"total_java_files": sum(packages.values()), "packages": dict(sorted(packages.items())), "keyword_hits": hits}


def inspect_third_party_archives():
    """Inventory all packages, licenses, and provenance markers across jar_core + jar_base."""
    archives = {}
    for folder in (JAR_CORE, JAR_BASE):
        for p in sorted(folder.glob("*")):
            if p.suffix not in (".aar", ".jar"):
                continue
            entry = {"path": str(p), "bytes": p.stat().st_size, "top_packages": {}, "manifest": "", "manifests_licenses": []}
            try:
                with zipfile.ZipFile(p, "r") as zf:
                    names = zf.namelist()
                    for n in names:
                        if any(k in n.lower() for k in ("manifest.mf", "license", "notice", "copyright", "aar-metadata")):
                            try:
                                entry["manifests_licenses"].append({"file": n, "text": zf.read(n).decode("utf-8", errors="ignore")[:800]})
                            except Exception as e:
                                print(f"[MIL-SPEC HANDLED FAULT] {p.name}/{n}: {e}")
                    jar_bytes = zf.read("classes.jar") if p.suffix == ".aar" and "classes.jar" in names else (p.read_bytes() if p.suffix == ".jar" else None)
                    if jar_bytes:
                        with zipfile.ZipFile(io.BytesIO(jar_bytes), "r") as jf:
                            for cn in jf.namelist():
                                if cn.endswith(".class"):
                                    segs = cn.split("/")
                                    prefix = "/".join(segs[:min(4, len(segs) - 1)])
                                    entry["top_packages"][prefix] = entry["top_packages"].get(prefix, 0) + 1
            except Exception as e:
                print(f"[MIL-SPEC HANDLED FAULT] inspect archive {p.name}: {e}")
            archives[p.name] = entry
    return archives


def main():
    """Run ELF, decompiled Java, and archive provenance audit."""
    so_audit = {}
    for so in sorted(JNI_ARM64.glob("*.so")):
        blob = so.read_bytes()
        elf_info = parse_elf64_dynsym(blob)
        strs = sorted(set(m.decode("ascii", errors="ignore") for m in re.findall(rb"[ -~]{6,}", blob)))
        kw_strs = [
            s for s in strs
            if any(k in s.lower() for k in (
                "glucose", "glu", "sugar", "blood", "ecg", "spo2", "hrv", "bp", "uric", "lipid",
                "opus", "xiph", "ietf", "copyright", "clang", "llvm", "android", "veepoo", "goodix",
                "vcare", "jieli", "safer", "calib", "polyfit", "fft", "filter", "jni_"
            ))
        ]
        jni_syms = [s for s in elf_info.get("defined_symbols", []) if "Java_" in s or "glucose" in s.lower() or "sugar" in s.lower() or "blood" in s.lower() or "veepoo" in s.lower() or "opus" in s.lower()]
        so_audit[so.name] = {
            "bytes": len(blob),
            "sections": elf_info.get("sections", []),
            "defined_symbol_count": elf_info.get("defined_count", 0),
            "defined_symbols_sample": elf_info.get("defined_symbols", [])[:120],
            "jni_and_bio_symbols": jni_syms,
            "keyword_strings": kw_strs[:250],
        }

    vp_java = scan_java_tree(VPPROTO_SRC, [
        "glucose", "bloodcomp", "weather", "jieli", "rcsp", "oad", "checkversion",
        "vphband", "120.79.208.77", "nordic", "mcumgr", "bluetrum", "native-lib",
        "system.loadlibrary", "opus", "safer", "5010", "w002"
    ])
    bt_java = scan_java_tree(VPBT_SRC, ["inuker", "dingjikerbo", "bluetrum", "jieli", "nordic", "realtek"])
    archives = inspect_third_party_archives()

    # Load exact contents of key Veepoo http/OTA and JL weather/dial Java files (truncated cleanly)
    key_java_snippets = {}
    for rel in [
        "com/veepoo/protocol/http/vp_a.java",
        "com/veepoo/protocol/util/UiServerHttpUtil.java",
        "com/veepoo/protocol/jl/watchface/WatchfaceManager.java",
        "com/veepoo/protocol/operate/parse/weather/vp_a.java",
    ]:
        p = VPPROTO_SRC / rel
        if p.exists():
            key_java_snippets[rel] = p.read_text(encoding="utf-8", errors="ignore")[:6000]

    # Auto-grab any JL or BloodGlucose or Oad files found in vpprotocol
    for jf in VPPROTO_SRC.rglob("*.java"):
        rel = jf.relative_to(VPPROTO_SRC).as_posix()
        rl = rel.lower()
        if ("bloodglucose" in rl or "weather" in rl or "/jl/" in rl or "/http/" in rl or "oad" in rl) and rel not in key_java_snippets:
            if len(key_java_snippets) < 40:
                key_java_snippets[rel] = jf.read_text(encoding="utf-8", errors="ignore")[:4000]

    result = {
        "native_so_arm64": so_audit,
        "vpprotocol_java": vp_java,
        "vpbluetooth_java": bt_java,
        "archives": archives,
        "key_java_snippets": key_java_snippets,
    }
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {OUT_JSON} (so_libs={len(so_audit)}, vp_files={vp_java['total_java_files']}, bt_files={bt_java['total_java_files']}, archives={len(archives)}, snippets={len(key_java_snippets)})")


if __name__ == "__main__":
    main()
