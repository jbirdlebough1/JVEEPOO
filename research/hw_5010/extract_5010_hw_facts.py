"""Extract all verified Model 5010 hardware, pinout, register, and memory facts from local binaries.

Reads exclusively from existing extracted firmware/ROM/DB artifacts:
  - D:\\veepoo\\Charlie\\research\\standalone_glucose\\ota_5010\\extracted\\flash.bin
  - D:\\veepoo\\Charlie\\research\\standalone_glucose\\ota_5010\\extracted\\flash2.bin
  - D:\\veepoo\\Charlie\\dials_library\\vee_rom_dump\\comparison_report.json
  - D:\\veepoo\\Charlie\\w11_htm_app\\telemetry.db (read-only query on registered_watches)

Outputs hw_5010_facts.json inside D:\\veepoo\\Charlie\\research\\hw_5010\\.
"""

import json
import pathlib
import sqlite3
import struct

CHARLIE_ROOT = pathlib.Path(r"D:\veepoo\Charlie")
EXT_DIR = CHARLIE_ROOT / "research" / "standalone_glucose" / "ota_5010" / "extracted"
CMP_PATH = CHARLIE_ROOT / "dials_library" / "vee_rom_dump" / "comparison_report.json"
DB_PATH = CHARLIE_ROOT / "w11_htm_app" / "telemetry.db"
OUT_JSON = pathlib.Path(__file__).resolve().parent / "hw_5010_facts.json"

GC9307_REG_NAMES = {
    0x11: ("SLPOUT", "Exit Sleep Mode"),
    0x21: ("INVON", "Display Inversion On (IPS Black/Contrast)"),
    0x29: ("DISPON", "Display On"),
    0x2C: ("RAMWR", "Memory Write (GRAM Stream)"),
    0x35: ("TEON", "Tearing Effect Line On (V-Blank Sync)"),
    0x36: ("MADCTL", "Memory Data Access Control (Orientation/BGR)"),
    0x3A: ("COLMOD", "Pixel Format Set (0x05 = 16-bit RGB565)"),
    0xB2: ("PORCTRL", "Porch Setting (Front/Back Porch Clocks)"),
    0xB7: ("GCTRL", "Gate Control (VGH / VGL Levels)"),
    0xBB: ("VCOMS", "VCOM Voltage Setting"),
    0xC0: ("LCMCTRL", "LCM Control (XOR RGB/BGR/GS/SM)"),
    0xC2: ("VDVVRHEN", "VDV and VRH Command Enable"),
    0xC3: ("VRHS", "VRH Set (GVDD / Analog Gamma Ref)"),
    0xC6: ("FRCTRL2", "Frame Rate Control in Normal Mode (0x0F = 60 Hz)"),
    0xD0: ("PWCTRL1", "Power Control 1 (AVDD/AVCL/VDS)"),
    0xD6: ("GATE_SCAN_OPT", "Panel Gate Timing / Scan Option"),
    0xE0: ("PVGAMCTRL", "Positive Voltage Gamma Control (14-Point Curve)"),
    0xE1: ("NVGAMCTRL", "Negative Voltage Gamma Control (14-Point Curve)"),
    0xE4: ("GATECTRL", "Gate Line / Scan Count Control"),
    0xFF: ("INTER_REG_EN", "Vendor Inner Register Enable (5A A5 FF 78)"),
}


def decode_isd_tlv(blob: bytes):
    """Parse key-value TLV records inside flash.bin isd_config.ini region."""
    records = []
    # Header is 32 bytes (tail verification block) + 2 bytes total/magic (\x95\x2d)
    pos = 34
    while pos < len(blob):
        val_or_len = blob[pos]
        pos += 1
        zero = blob.find(b"\x00", pos)
        if zero == -1:
            break
        key = blob[pos:zero].decode("ascii", errors="replace")
        pos = zero + 1
        # Scan until next length+ASCII key prefix or end
        # Exact TLV record size: known ASCII vs binary fields
        if key in ("SPI", "UTTX", "EX_FLASH", "EX_FLASH_IO", "FORCE_4K_ALIGN"):
            # Read until next known key boundary
            nxt = pos
            while nxt < len(blob):
                if nxt + 1 < len(blob) and blob[nxt] in (3, 4, 0x0C, 0x1A) and 65 <= blob[nxt + 1] <= 90:
                    break
                nxt += 1
            raw_val = blob[pos:nxt]
            val_repr = raw_val.decode("ascii", errors="replace")
            pos = nxt
        elif key in ("UTBD", "SDK_UP_TO"):
            raw_val = blob[pos : pos + 4]
            val_repr = f"{struct.unpack('<I', raw_val)[0]} (0x{raw_val.hex()})"
            pos += 4
        else:
            raw_val = blob[pos : pos + 4]
            val_repr = f"0x{raw_val.hex()}"
            pos += 4
        records.append({"key": key, "len_hint": val_or_len, "value": val_repr})
    return records


def decode_gc9307_init_seq(uapi: bytes):
    """Parse 55 55 55 55 ... AA AA AA AA command packets in user_api.bin (0x4480..0x4580)."""
    seq = []
    chunk = uapi[0x4480:0x4580]
    parts = chunk.split(b"\xaa\xaa\xaa\xaa")
    for p in parts:
        idx = p.find(b"\x55\x55\x55\x55")
        if idx == -1:
            continue
        payload = p[idx + 4 :]
        if not payload:
            continue
        cmd = payload[0]
        params = list(payload[1:])
        reg_name, desc = GC9307_REG_NAMES.get(cmd, (f"CMD_0x{cmd:02X}", "Panel Vendor Register"))
        seq.append({
            "cmd_hex": f"0x{cmd:02X}",
            "reg_name": reg_name,
            "description": desc,
            "params_hex": " ".join(f"{b:02X}" for b in params),
            "param_count": len(params),
        })
    return seq


def decode_mmio_and_imd_pins(uapi: bytes):
    """Extract JL701N GPIO MMIO register base table and lcd_imd_param / lcd_driver fields."""
    mmio_bases = []
    # Table at 0x45AC..0x45C8: 7 non-zero MMIO bases (0x00FD5000..0x00FD5700)
    port_names = ["JL_PORTA", "JL_PORTB", "JL_PORTC", "JL_PORTD", "JL_PORTE", "JL_PORTG", "JL_PORTP"]
    for i, pname in enumerate(port_names):
        addr = struct.unpack_from("<I", uapi, 0x45AC + i * 4)[0]
        mmio_bases.append({"port": pname, "mmio_base_hex": f"0x{addr:08X}"})

    # lcd_imd_param at 0x4DF8..0x4E44
    u32_4df8 = struct.unpack_from("<10I", uapi, 0x4DF8)
    # Pin config array at 0x4580..0x4598
    pin_cfg_u32 = list(struct.unpack_from("<6I", uapi, 0x4580))

    # Map code constants in veepoo lcd_drv_init / lcd_power_ctrl (0x2D00..0x2DF0) using IO_GROUP_NUM=16
    def idx_to_io(idx: int):
        groups = ["PA", "PB", "PC", "PD", "PE", "PG", "PP"]
        g = idx // 16
        p = idx % 16
        return f"{groups[g]}{p:02d}" if g < len(groups) else f"GRP{g}_{p:02d}"

    return {
        "mmio_port_bases": mmio_bases,
        "lcd_imd_param": {
            "lcd_width": u32_4df8[0],
            "lcd_height": u32_4df8[1],
            "bpp_bytes": u32_4df8[5],  # 2 bytes per pixel (RGB565)
            "dma_line_buffer_bytes": u32_4df8[6],  # 19200 B = 40 lines * 240 px * 2 BPP RGB565
            "target_fps": struct.unpack_from("<I", uapi, 0x4E34)[0],
            "drive_clock_or_div_param": struct.unpack_from("<I", uapi, 0x4E3C)[0],
        },
        "lcd_driver_struct": {
            "name": "gc9307",
            "name_ptr": hex(struct.unpack_from("<I", uapi, 0x4EF0)[0]),
            "init_cmd_ptr": hex(struct.unpack_from("<I", uapi, 0x4EF8)[0]),
            "imd_param_ptr": hex(struct.unpack_from("<I", uapi, 0x4F00)[0]),
            "init_fn_ptr": hex(struct.unpack_from("<I", uapi, 0x4F10)[0]),
            "power_ctrl_fn_ptr": hex(struct.unpack_from("<I", uapi, 0x4F14)[0]),
        },
        "imd_spi_table_0x4580": {
            "raw_u32": pin_cfg_u32,
            "hex_u32": [hex(x) for x in pin_cfg_u32],
        },
        "veepoo_drv_candidate_pin_indices_note": {
            "0x4828_low_byte_0x28_40": idx_to_io(0x28),
            "0x4030_low_byte_0x30_48": idx_to_io(0x30),
            "0x4031_low_byte_0x31_49": idx_to_io(0x31),
            "0x4039_low_byte_0x39_57": idx_to_io(0x39),
            "0x483c_low_byte_0x3c_60": idx_to_io(0x3C),
            "0x4829_low_byte_0x29_41": idx_to_io(0x29),
        },
    }


def load_live_capabilities():
    """Read live 0xA7 hardware capabilities for VEE_5010 from telemetry.db (read-only)."""
    if not DB_PATH.exists():
        return {}
    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
        row = conn.execute(
            "SELECT watch_id, ble_name, model_number, firmware_version, soc_platform, capabilities_json "
            "FROM registered_watches WHERE model_number = 5010 LIMIT 1"
        ).fetchone()
        conn.close()
        if not row:
            return {}
        return {
            "watch_id": row[0],
            "ble_name": row[1],
            "model_number": row[2],
            "firmware_version": row[3],
            "soc_platform": row[4],
            "capabilities": json.loads(row[5]),
        }
    except Exception as exc:
        print(f"[MIL-SPEC HANDLED FAULT] DB capability read failed: {exc}")
        return {}


def main():
    """Extract all Model 5010 binary hardware facts into hw_5010_facts.json."""
    fl = (EXT_DIR / "flash.bin").read_bytes()
    fl2 = (EXT_DIR / "flash2.bin").read_bytes()
    uapi = fl[4165:25805]
    isd_tlv = decode_isd_tlv(fl[3987:4165])
    gc9307_seq = decode_gc9307_init_seq(uapi)
    mmio_lcd = decode_mmio_and_imd_pins(uapi)

    cmp_data = json.loads(CMP_PATH.read_text(encoding="utf-8")) if CMP_PATH.exists() else {}
    rom_files = cmp_data.get("directory", [])
    total_rom_bytes = sum(int(f.get("size", 0)) for f in rom_files)

    facts = {
        "flash_geometry": {
            "internal_flash_bank_a_bytes": len(fl),
            "internal_flash_bank_b_bytes": len(fl2),
            "key_mac_offset_hex": "0x200000_alias_0x1ff000",
            "estimated_internal_sip_flash": "2 MB (16 Mbit) Dual-Bank NOR",
            "external_fatfs_used_bytes": total_rom_bytes,
            "external_fatfs_files_count": len(rom_files),
            "external_fatfs_files": rom_files,
        },
        "isd_config_tlv": isd_tlv,
        "gc9307_init_sequence": gc9307_seq,
        "mmio_and_lcd": mmio_lcd,
        "live_ble_0xA7_profile": load_live_capabilities(),
    }
    OUT_JSON.write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {OUT_JSON} (TLV={len(isd_tlv)}, GC9307_cmds={len(gc9307_seq)}, MMIO_ports={len(mmio_lcd['mmio_port_bases'])}, ROM_files={len(rom_files)})")


if __name__ == "__main__":
    main()
