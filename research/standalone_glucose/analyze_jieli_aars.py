"""Deep static analyzer for Zhuhai JieLi Android AARs (JL_Watch, jl_rcsp, jl_bt_ota, BmpConvert).

Extracts every RCSP command opcode, Watch/Health attribute code, PushInfoDataToDevice payload
(including Weather/Health/Custom), FatFS constants, and native .so attribution/symbol strings
into jieli_sdk_audit.json inside D:\\veepoo\\Charlie\\research\\standalone_glucose\\.
"""

import io
import json
import pathlib
import re
import subprocess
import tempfile
import zipfile

JAR_CORE = pathlib.Path(r"D:\veepoo\opt1_sdk_official\android_sdk_source\jar_core")
JAVAP = pathlib.Path(r"D:\veepoo\tools\jdk17\bin\javap.exe")
OUT_JSON = pathlib.Path(__file__).resolve().parent / "jieli_sdk_audit.json"

AAR_NAMES = [
    "JL_Watch_V1.13.1_11214-release.aar",
    "jl_rcsp_V0.7.2_527-release.aar",
    "jl_bt_ota_V1.10.0_10931-release.aar",
    "BmpConvert_V1.6.0_10604-release.aar",
]

TARGET_CLASSES = [
    "com.jieli.jl_rcsp.constant.Command",
    "com.jieli.jl_rcsp.constant.AttrAndFunCode",
    "com.jieli.jl_rcsp.constant.WatchConstant",
    "com.jieli.jl_rcsp.constant.JLChipFlag",
    "com.jieli.jl_rcsp.constant.RcspConstant",
    "com.jieli.jl_rcsp.model.command.watch.PushInfoDataToDeviceCmd",
    "com.jieli.jl_rcsp.model.command.watch.PushInfoDataToDeviceCmd$Weather",
    "com.jieli.jl_rcsp.model.command.watch.PushInfoDataToDeviceCmd$Param",
    "com.jieli.jl_rcsp.model.command.watch.HealthSettingCmd",
    "com.jieli.jl_rcsp.model.command.watch.RequestHealthDataCmd",
    "com.jieli.jl_rcsp.model.command.watch.ReceiveHealthDataCmd",
    "com.jieli.jl_rcsp.model.command.watch.SportsInfoStatusSyncCmd",
    "com.jieli.jl_rcsp.model.command.watch.SensorLogCmd",
    "com.jieli.jl_rcsp.model.device.health.HealthData",
    "com.jieli.jl_rcsp.model.device.health.HealthSettingInfo",
    "com.jieli.jl_rcsp.model.WatchConfigure",
    "com.jieli.jl_rcsp.model.SportHealthConfigure",
    "com.jieli.jl_rcsp.impl.WatchOpImpl",
    "com.jieli.jl_rcsp.impl.HealthOpImpl",
    "com.jieli.jl_fatfs.FatFileSystem",
    "com.jieli.jl_fatfs.tool.PackResFormat",
    "com.jieli.bmp_convert.BmpConvert",
    "com.jieli.jl_bt_ota.tool.RcspOTA",
]


def extract_ascii_strings(blob: bytes, min_len: int = 5):
    """Return distinct ASCII printable strings from a binary blob."""
    return sorted(set(m.decode("ascii", errors="ignore") for m in re.findall(rb"[ -~]{" + str(min_len).encode() + rb",}", blob)))


def run_javap_on_jars(jar_paths, class_names):
    """Run javap -p -constants on selected classes across extracted classes.jar files."""
    cp = ";".join(str(p) for p in jar_paths)
    results = {}
    for cls in class_names:
        try:
            res = subprocess.run(
                [str(JAVAP), "-p", "-constants", "-cp", cp, cls],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="ignore",
                timeout=15,
            )
            if res.returncode == 0 and res.stdout.strip():
                results[cls] = res.stdout.strip()
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] javap failed for {cls}: {e}")
    return results


def main():
    """Analyze all 4 JieLi AARs and emit jieli_sdk_audit.json."""
    audit = {"aars": {}, "javap_classes": {}, "glucose_keyword_hits": [], "weather_push_hits": []}
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = pathlib.Path(tmpdir)
        jar_paths = []
        all_class_lists = {}
        for name in AAR_NAMES:
            aar_path = JAR_CORE / name
            if not aar_path.exists():
                raise FileNotFoundError(f"Missing AAR: {aar_path}")
            aar_info = {"size_bytes": aar_path.stat().st_size, "native_libs": {}, "aar_metadata": "", "classes_count": 0, "matching_classes": []}
            with zipfile.ZipFile(aar_path, "r") as zf:
                for zn in zf.namelist():
                    if zn.endswith("aar-metadata.properties") or zn == "AndroidManifest.xml":
                        aar_info[zn.replace("/", "_")] = zf.read(zn).decode("utf-8", errors="ignore")
                    elif zn.startswith("jni/arm64-v8a/") and zn.endswith(".so"):
                        so_bytes = zf.read(zn)
                        strs = extract_ascii_strings(so_bytes, 6)
                        kw_strs = [
                            s for s in strs
                            if any(k in s.lower() for k in ("jieli", "fatfs", "elm-chan", "ff.c", "pack", "sty", "res", "bmp", "ru30", "crc", "watch", "glu", "sugar", "weath", "ota", "rcsp"))
                        ]
                        aar_info["native_libs"][pathlib.Path(zn).name] = {
                            "bytes": len(so_bytes),
                            "total_strings": len(strs),
                            "key_strings": kw_strs[:180],
                        }
                if "classes.jar" in zf.namelist():
                    jar_out = tmp / f"{name}.jar"
                    jar_bytes = zf.read("classes.jar")
                    jar_out.write_bytes(jar_bytes)
                    jar_paths.append(jar_out)
                    with zipfile.ZipFile(io.BytesIO(jar_bytes), "r") as jf:
                        cnames = sorted(c[:-6].replace("/", ".") for c in jf.namelist() if c.endswith(".class"))
                        aar_info["classes_count"] = len(cnames)
                        all_class_lists[name] = cnames
                        for c in cnames:
                            cl = c.lower()
                            if any(k in cl for k in ("glucose", "sugar", "pushinfo", "weather", "health", "watch", "fat", "pack", "ota")):
                                aar_info["matching_classes"].append(c)
            audit["aars"][name] = aar_info

        # Also inspect any inner PushInfoDataToDeviceCmd$* classes dynamically
        extra_classes = list(TARGET_CLASSES)
        for cnames in all_class_lists.values():
            for c in cnames:
                if c.startswith("com.jieli.jl_rcsp.model.command.watch.PushInfoDataToDeviceCmd") or c.startswith("com.jieli.jl_rcsp.model.device.health."):
                    if c not in extra_classes:
                        extra_classes.append(c)

        audit["javap_classes"] = run_javap_on_jars(jar_paths, extra_classes)

        for cls, txt in audit["javap_classes"].items():
            for ln in txt.splitlines():
                ll = ln.lower()
                if any(k in ll for k in ("glucose", "sugar", "glyc", "mgdl")):
                    audit["glucose_keyword_hits"].append({"class": cls, "line": ln.strip()})
                if any(k in ll for k in ("weather", "temp", "pushinfo")):
                    audit["weather_push_hits"].append({"class": cls, "line": ln.strip()})

    OUT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {OUT_JSON} (classes dumped={len(audit['javap_classes'])}, glucose hits={len(audit['glucose_keyword_hits'])}, weather hits={len(audit['weather_push_hits'])})")


if __name__ == "__main__":
    main()
