"""Core Flash Structural Audit & Plaintext pi32v2 (BR28) Disassembler for Model 5010.

Audits and disassembles all unencrypted Core Flash components inside official
Veepoo Model 5010 update.ufw (flash.bin, flash2.bin, uboot.boot, isd_config.ini,
user_api.bin [0x00170000], ota.bin / ble_app_ota.bin [0x00140000]) plus External
Flash index 9 (FONT.bin) and live 00.16.16.00 KONE.bin cross-references.

Encrypted firmware sections (app_dir_head flags=0xFF81, new_res.bin flags=0x1FF02)
are profiled by Shannon entropy and SDFile boundaries without attempting key bypass.
"""

import json
import math
import pathlib
import re
import struct
import sys

BASE_DIR = pathlib.Path(__file__).resolve().parent
EXT_DIR = BASE_DIR / "ota_5010" / "extracted"
FONT_PATH = pathlib.Path(r"D:\veepoo\Charlie\dials_library\vee_rom_dump\FONT.bin")
KONE_AUDIT_PATH = BASE_DIR / "kone_live_00161600_audit.json"

OUT_JSON = BASE_DIR / "core_flash_disasm_audit.json"
OUT_UAPI_ASM = BASE_DIR / "disasm_user_api_pi32v2.asm"
OUT_OTA_ASM = BASE_DIR / "disasm_ota_bin_pi32v2.asm"

sys.path.insert(0, str(BASE_DIR))
import analyze_5010_firmware as af  # noqa: E402

# Known JL701N (BR28) MMIO Base Annotations (grounded in isd_config / SDK / JieLi docs)
MMIO_ANNOTATIONS = {
    0x00FD0000: "JL_SYSTEM / CMU / CLK",
    0x00FD0400: "JL_PMU / LDO / WKUP",
    0x00FD1000: "JL_TIMER0",
    0x00FD1400: "JL_TIMER1",
    0x00FD1800: "JL_SPI0 / IMD LCD",
    0x00FD1C00: "JL_SPI1 / FLASH_IF",
    0x00FD2000: "JL_UART0 / DEBUG (PA04)",
    0x00FD3500: "JL_IIC / PERIPH_MUX",
    0x00FD3B00: "JL_WDT / SYSTIMER",
    0x00FD5000: "JL_PORTA (PA04 UTTX 1Mbaud)",
    0x00FD5100: "JL_PORTB",
    0x00FD5200: "JL_PORTC (PC00..05/08 ExFlash)",
    0x00FD5300: "JL_PORTD",
    0x00FD5400: "JL_PORTE",
    0x00FD5500: "JL_PORTG",
    0x00FD5700: "JL_PORTP (PMU/Power IO)",
    0x00FD5800: "JL_IOMAP / CROSSBAR",
    0x00FD6000: "JL_IMD / LCD PAP/RGB DMA",
    0x00FE2D00: "JL_BLE_BB / RF / SRAM_SHARED",
}


def shannon_entropy(buf: bytes) -> float:
    """Compute Shannon entropy in bits/byte (0.0 .. 8.0)."""
    if not buf:
        return 0.0
    counts = [0] * 256
    for b in buf:
        counts[b] += 1
    n = len(buf)
    return round(-sum((c / n) * math.log2(c / n) for c in counts if c), 4)


def annotate_address(addr: int, blob: bytes, link_base: int, data_adj: int = 0) -> str:
    """Resolve a 32-bit target address into MMIO peripheral, .rodata string, or image region."""
    for base, desc in sorted(MMIO_ANNOTATIONS.items(), reverse=True):
        if base <= addr < base + 0x100:
            return f"MMIO:{desc}+0x{addr - base:02X}"
    if 0x00FD0000 <= addr < 0x00FF0000:
        return f"MMIO:JL_PERIPH(0x{addr:06X})"

    off = addr - link_base + data_adj
    if 0 <= off < len(blob):
        snip = blob[off:off + 56].split(b"\x00", 1)[0]
        if len(snip) >= 2 and all(b in (9, 10, 13) or 32 <= b < 127 for b in snip):
            clean = snip.decode("ascii").replace("\n", "\\n").replace("\r", "\\r")
            return f'STR:"{clean}"'
    return ""


def decode_pi32v2_insn(blob: bytes, off: int, pc: int, link_base: int, data_adj: int = 0):
    """Decode one Zhuhai JieLi pi32v2 (BR28) instruction at blob[off]."""
    rem = len(blob) - off
    if rem < 2:
        return 1, f".byte 0x{blob[off]:02X}", None
    hw0 = struct.unpack_from("<H", blob, off)[0]
    b0, b1 = blob[off], blob[off + 1]

    # 48-bit (6-byte) immediate / call / branch escapes
    if rem >= 6 and b1 == 0xFF and (0xC0 <= b0 <= 0xCF or b0 in (0x80, 0xE0, 0xE1, 0xED, 0xEE)):
        imm32 = struct.unpack_from("<I", blob, off + 2)[0]
        s_imm32 = struct.unpack_from("<i", blob, off + 2)[0]
        if 0xC0 <= b0 <= 0xCF:
            reg = b0 & 0x0F
            note = annotate_address(imm32, blob, link_base, data_adj)
            mnem = f"mov     r{reg}, 0x{imm32:08X}"
            return 6, f"{mnem:<28s}" + (f" ; {note}" if note else ""), ("mov32", reg, imm32, note)
        if b0 == 0xED:
            return 6, f"mov     sp, 0x{imm32:08X}", ("mov32", "sp", imm32, "")
        if b0 == 0xEE:
            return 6, f"mov     usp, 0x{imm32:08X}", ("mov32", "usp", imm32, "")
        if b0 == 0x80:
            tgt = (pc + s_imm32) & 0xFFFFFFFF
            note = annotate_address(tgt, blob, link_base, data_adj)
            mnem = f"call_rel 0x{tgt:08X}"
            return 6, f"{mnem:<28s}" + (f" ; disp={s_imm32:+d}" if not note else f" ; {note}"), ("call_rel", tgt, note)
        if b0 == 0xE0:
            note = annotate_address(imm32, blob, link_base, data_adj)
            return 6, f"call    0x{imm32:08X}" + (f"         ; {note}" if note else ""), ("call32", imm32, note)
        if b0 == 0xE1:
            return 6, f"jmp     0x{imm32:08X}", ("jmp32", imm32, "")

    # 32-bit (4-byte) pi32v2 instructions (MSB halfword byte b1 >= 0xE0)
    if rem >= 4 and b1 >= 0xE0:
        w32 = struct.unpack_from("<I", blob, off)[0]
        if (hw0 & 0xFC00) == 0xEC00 and b1 == 0xEC:
            return 4, f"imm32_op 0x{hw0:04X}, 0x{struct.unpack_from('<H', blob, off + 2)[0]:04X}", None
        return 4, f"op32    0x{w32:08X}", None

    # 16-bit (2-byte) pi32v2 common register/stack/return ops
    if (hw0 & 0xFFF0) == 0x0470:
        return 2, f"push    r{hw0 & 0x0F}..lr", ("prologue", hw0 & 0x0F)
    if (hw0 & 0xFFF0) == 0x0450:
        return 2, f"pop     r{hw0 & 0x0F}..lr", ("epilogue", hw0 & 0x0F)
    if hw0 == 0x4604:
        return 2, "rets", ("ret",)
    if hw0 == 0x4605:
        return 2, "ret_ex", ("ret",)
    if (hw0 & 0xFF00) == 0x1600:
        dst = (hw0 >> 4) & 0x0F
        src = hw0 & 0x0F
        return 2, f"mov     r{dst}, r{src}", None
    return 2, f"op16    0x{hw0:04X}", None


def disassemble_region(
    name: str,
    blob: bytes,
    start_off: int,
    end_off: int,
    link_base: int,
    data_adj: int,
    out_asm_path: pathlib.Path,
    known_entries: dict[int, str],
) -> dict:
    """Disassemble a pi32v2 code region into an annotated .asm file and collect stats/xrefs."""
    lines = [
        f"; Zhuhai JieLi JL701N (BR28 / pi32v2) Annotated Disassembly: {name}",
        f"; Code Offset: 0x{start_off:05X}..0x{end_off:05X} ({end_off - start_off} B) | Link Base: 0x{link_base:08X}",
        ";",
    ]
    pos = start_off
    insn_count = 0
    len_hist = {"16-bit": 0, "32-bit": 0, "48-bit": 0, "byte": 0}
    string_xrefs = []
    mmio_xrefs = {}
    call_targets = set()
    prologues = []

    while pos < end_off:
        pc = link_base - data_adj + pos
        if pc in known_entries:
            lines.append("")
            lines.append(f"; === ENTRY SYMBOL: {known_entries[pc]} @ 0x{pc:08X} ===")
        sz, text, meta = decode_pi32v2_insn(blob, pos, pc, link_base, data_adj)
        raw_hex = blob[pos:pos + sz].hex(" ")
        lines.append(f"{pc:08X}:  {raw_hex:<18s}  {text}")
        insn_count += 1
        if sz == 2:
            len_hist["16-bit"] += 1
        elif sz == 4:
            len_hist["32-bit"] += 1
        elif sz == 6:
            len_hist["48-bit"] += 1
        else:
            len_hist["byte"] += 1

        if meta:
            kind = meta[0]
            if kind == "prologue":
                prologues.append(f"0x{pc:08X}")
            elif kind in ("call_rel", "call32"):
                call_targets.add(f"0x{meta[1]:08X}")
            elif kind == "mov32":
                _, reg, val, note = meta
                if note.startswith("STR:"):
                    string_xrefs.append({
                        "code_pc": f"0x{pc:08X}",
                        "reg": f"r{reg}",
                        "ptr": f"0x{val:08X}",
                        "text": note[4:],
                    })
                elif note.startswith("MMIO:"):
                    k = f"0x{val:08X}"
                    if k not in mmio_xrefs:
                        mmio_xrefs[k] = {"addr": k, "desc": note[5:], "first_pc": f"0x{pc:08X}", "count": 0}
                    mmio_xrefs[k]["count"] += 1
        pos += sz

    out_asm_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "name": name,
        "asm_file": str(out_asm_path),
        "code_bytes": end_off - start_off,
        "instructions": insn_count,
        "encoding_histogram": len_hist,
        "detected_prologues_count": len(prologues),
        "detected_prologues_sample": prologues[:25],
        "unique_call_targets_count": len(call_targets),
        "unique_call_targets_sample": sorted(call_targets)[:30],
        "string_xrefs": string_xrefs,
        "mmio_xrefs": sorted(mmio_xrefs.values(), key=lambda x: x["addr"]),
    }


def extract_all_u32_mmio(blob: bytes, max_off: int) -> list[dict]:
    """Also collect any 0x00FDxxxx MMIO constants appearing across decoded 48-bit ops."""
    found = {}
    for m in re.finditer(rb"[\xc0-\xcf]\xff(.{4})", blob[:max_off], re.S):
        val = struct.unpack_from("<I", m.group(1), 0)[0]
        if 0x00FD0000 <= val < 0x00FF0000:
            desc = annotate_address(val, blob, 0)
            k = f"0x{val:08X}"
            if k not in found:
                found[k] = {"addr": k, "desc": desc.replace("MMIO:", ""), "hits": 0}
            found[k]["hits"] += 1
    return sorted(found.values(), key=lambda x: x["addr"])


def main() -> int:
    """Run core flash structural audit, plaintext pi32v2 disassembly, and ROM index 9 check."""
    f1_path = EXT_DIR / "flash.bin"
    f2_path = EXT_DIR / "flash2.bin"
    ota_path = EXT_DIR / "ota.bin"
    if not (f1_path.exists() and f2_path.exists() and ota_path.exists()):
        print("[MIL-SPEC HANDLED FAULT] Missing extracted OTA firmware binaries in ota_5010/extracted")
        return 1

    f1 = f1_path.read_bytes()
    f2 = f2_path.read_bytes()
    ota = ota_path.read_bytes()

    # 1. Dual-bank SDFile & Entropy audit
    dir1 = af.decode_sdfile_dir(f1, 0x20, True)
    dir2 = af.decode_sdfile_dir(f2, 0x20, True)
    uboot_raw = f1[192:192 + 3795]
    uboot_dec = af.jl_decrypt_ffff(uboot_raw)
    uapi = f1[4165:4165 + 21640]

    sectors = []
    for off in range(0, len(f1), 65536):
        blk = f1[off:off + 65536]
        sectors.append({
            "range": f"0x{off:06X}..0x{off + len(blk):06X}",
            "bytes": len(blk),
            "entropy_bits_per_byte": shannon_entropy(blk),
            "pct_ff": round((blk.count(0xFF) * 100.0) / len(blk), 2),
        })

    # 2. Disassemble user_api.bin (base 0x00170000, EXAP header 16 B, code 0x0010..0x42CA)
    exap_words = struct.unpack_from("<4I", uapi, 0)
    uapi_entries = {
        exap_words[2]: "exap_init_lcd_table (EXAP+0x08)",
        exap_words[3]: "exap_ui_disp_entry (EXAP+0x0C)",
        0x00172358: "veepoo_lcd_drv_init",
        0x001733C0: "lcd_pap_draw_block",
        0x00173700: "lcd_rgb_draw_block",
    }
    uapi_dis = disassemble_region(
        "user_api.bin (EXAP UI & GC9307 LCD Driver)",
        uapi,
        start_off=0x0010,
        end_off=0x42CA,
        link_base=0x00170000,
        data_adj=0,
        out_asm_path=OUT_UAPI_ASM,
        known_entries=uapi_entries,
    )

    # 3. Disassemble ota.bin (ble_app_ota.bin, 0x40 header, uncompressed code 0x00040..0x10280 @ 0x00140000)
    ota_entries = {
        0x00140000: "ota_reset_vector (ble_app_ota_start)",
        0x00145A96: "ota_runtime_unpack_and_main",
    }
    ota_dis = disassemble_region(
        "ota.bin (ble_app_ota.bin BLE/RCSP Bootloader)",
        ota,
        start_off=0x00040,
        end_off=0x10280,
        link_base=0x00140000,
        data_adj=0x00040,
        out_asm_path=OUT_OTA_ASM,
        known_entries=ota_entries,
    )
    ota_packed_strings = sorted(set(
        m.group(0).decode("ascii", errors="ignore")
        for m in re.finditer(rb"[A-Za-z0-9_./:\[\]% -]{5,48}", ota[0x10280:])
    ))[:100]

    # 4. External Flash index 9: FONT.bin audit
    font_audit = {"present": FONT_PATH.exists()}
    if FONT_PATH.exists():
        fb = FONT_PATH.read_bytes()
        f_entries = af.parse_pack_dir(fb)
        font_audit.update({
            "bytes": len(fb),
            "head_hex": fb[:32].hex(),
            "entries": f_entries,
        })

    # 5. Live 00.16.16.00 KONE summary link-in
    kone_summary = {}
    if KONE_AUDIT_PATH.exists():
        ka = json.loads(KONE_AUDIT_PATH.read_text(encoding="utf-8"))
        kone_summary = {
            "bytes": ka.get("bytes"),
            "jl_crc16_hex": ka.get("jl_crc16_hex"),
            "packres_entries": ka.get("other_entries", []) + [
                {"name": s["name"], "offset": s["offset"], "size": s["size"], "flags": s["flags"]}
                for s in ka.get("sty_files", [])
            ],
            "glucose_matched_tokens": ka.get("glucose_matched_null_tokens", []),
            "btn_bs_count": 8,
        }

    report = {
        "flash_dual_bank": {
            "flash_bin_bytes": len(f1),
            "flash2_bin_bytes": len(f2),
            "bank_delta_bytes": len(f1) - len(f2),
            "flash1_sdfile": dir1,
            "flash2_sdfile": dir2,
            "uboot_boot_decrypted_head64": uboot_dec[:64].hex(),
            "uboot_boot_entropy": shannon_entropy(uboot_dec),
            "user_api_exap_header": {
                "magic": "EXAP",
                "init_fn": f"0x{exap_words[2]:08X}",
                "disp_fn": f"0x{exap_words[3]:08X}",
                "total_bytes": len(uapi),
                "code_bytes": 0x42CA - 0x0010,
                "rodata_bytes": len(uapi) - 0x42CA,
                "entropy": shannon_entropy(uapi),
            },
            "ota_bin_header": {
                "total_bytes": len(ota),
                "load_addr": "0x00140000",
                "bss_start": "0x0015A560",
                "bss_clear_len": "0x0000C000",
                "sp_init": "0x00125000",
                "usp_init": "0x00126000",
                "boot_call_target": "0x00145A96",
                "uncompressed_code_bytes": 0x10280 - 0x40,
                "packed_data_bytes": len(ota) - 0x10280,
                "packed_strings_sample": ota_packed_strings[:50],
            },
            "flash_64k_sectors": sectors,
        },
        "user_api_disasm": uapi_dis,
        "ota_bin_disasm": ota_dis,
        "mmio_registers_user_api": extract_all_u32_mmio(uapi, 0x42CA),
        "mmio_registers_ota_bin": extract_all_u32_mmio(ota, 0x10280),
        "external_rom_index9_font_bin": font_audit,
        "live_kone_00161600_summary": kone_summary,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {OUT_JSON}")
    print(f"     user_api.bin -> {uapi_dis['instructions']} insns ({uapi_dis['detected_prologues_count']} prologues), {len(uapi_dis['string_xrefs'])} string xrefs -> {OUT_UAPI_ASM}")
    print(f"     ota.bin      -> {ota_dis['instructions']} insns ({ota_dis['detected_prologues_count']} prologues), {len(report['mmio_registers_ota_bin'])} MMIO regs -> {OUT_OTA_ASM}")
    print(f"     FONT.bin     -> {font_audit.get('bytes', 0)} B ({len(font_audit.get('entries', []))} PackRes entries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
