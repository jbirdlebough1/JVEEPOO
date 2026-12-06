"""Veepoo Model 5010 / JieLi Shape-50 (240x284) Watch Face Library & Path 1A Bleak RCSP Uploader.

Isolated exclusively to D:\\veepoo\\Charlie\\ — zero writes to production Beta.
Provides:
  1. Official Veepoo Shape-50 Cloud Dial catalog sync & caching (GET /api/system/getthemes).
  2. Unlimited server-side Custom Photo + Thumbnail (bgp_w001 240x284 & bgp_w000 172x200)
     dial storage, bilinear scaler, and JieLi RGB565 raw encoder.
  3. Path 1A PC Bleak JieLi RCSP (0000AE00 / AE01 / AE02) + Veepoo F0080001 transporter.
"""

import asyncio
import base64
import json
import os
import re
import ssl
import struct
import time
import urllib.parse
import urllib.request
import zlib

try:
    from bleak import BleakClient, BleakScanner
    BLEAK_OK = True
except Exception:
    BLEAK_OK = False

W11_DIR = os.path.dirname(os.path.abspath(__file__))
CHARLIE_ROOT = os.path.dirname(W11_DIR)
DIALS_ROOT = os.path.join(CHARLIE_ROOT, "dials_library")
CLOUD_DIR = os.path.join(DIALS_ROOT, "cloud_shape50")
CUSTOM_DIR = os.path.join(DIALS_ROOT, "custom_designs")
THUMB_DIR = os.path.join(DIALS_ROOT, "thumbnails")
JL_OUT_DIR = os.path.join(DIALS_ROOT, "jl_converted")
MANIFEST_PATH = os.path.join(DIALS_ROOT, "manifest.json")
CLOUD_CATALOG_PATH = os.path.join(CLOUD_DIR, "shape50_catalog.json")

for _d in (DIALS_ROOT, CLOUD_DIR, CUSTOM_DIR, THUMB_DIR, JL_OUT_DIR):
    os.makedirs(_d, exist_ok=True)

VEEPOO_SVC_UUID = "f0080001-0451-4000-b000-000000000000"
VEEPOO_RX_UUID = "f0080002-0451-4000-b000-000000000000"
VEEPOO_TX_UUID = "f0080003-0451-4000-b000-000000000000"

JL_SVC_UUID = "0000ae00-0000-1000-8000-00805f9b34fb"
JL_TX_UUID = "0000ae01-0000-1000-8000-00805f9b34fb"
JL_RX_UUID = "0000ae02-0000-1000-8000-00805f9b34fb"

BIG_W, BIG_H = 240, 284
THUMB_W, THUMB_H = 172, 200
THUMB_PAD = 10
THUMB_INNER_W, THUMB_INNER_H = 152, 180


# ---------------------------------------------------------------------------
# Pure-Python PNG Decoder / Encoder + Bilinear Resizer (Zero external deps)
# ---------------------------------------------------------------------------
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png_rgba(png_bytes):
    """Decode an 8-bit PNG (RGB/RGBA/Gray/Gray+Alpha) into (width, height, bytearray RGBA)."""
    if png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Input is not a valid PNG signature")
    pos = 8
    width = height = bit_depth = color_type = 0
    idat_chunks = []
    palette = None
    while pos + 8 <= len(png_bytes):
        length = struct.unpack(">I", png_bytes[pos:pos + 4])[0]
        ctype = png_bytes[pos + 4:pos + 8]
        cdata = png_bytes[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", cdata)
            if bit_depth != 8 or interlace != 0:
                raise ValueError(f"Unsupported PNG bit_depth={bit_depth} interlace={interlace}")
        elif ctype == b"PLTE":
            palette = cdata
        elif ctype == b"IDAT":
            idat_chunks.append(cdata)
        elif ctype == b"IEND":
            break

    raw = zlib.decompress(b"".join(idat_chunks))
    bpp_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    bpp = bpp_map.get(color_type)
    if not bpp:
        raise ValueError(f"Unsupported PNG color_type={color_type}")
    stride = width * bpp
    recon = bytearray(height * stride)
    idx = 0
    for y in range(height):
        ftype = raw[idx]
        idx += 1
        row_start = y * stride
        prev_start = (y - 1) * stride
        for x in range(stride):
            val = raw[idx]
            idx += 1
            a = recon[row_start + x - bpp] if x >= bpp else 0
            b = recon[prev_start + x] if y > 0 else 0
            c = recon[prev_start + x - bpp] if (x >= bpp and y > 0) else 0
            if ftype == 0:
                recon[row_start + x] = val
            elif ftype == 1:
                recon[row_start + x] = (val + a) & 0xFF
            elif ftype == 2:
                recon[row_start + x] = (val + b) & 0xFF
            elif ftype == 3:
                recon[row_start + x] = (val + ((a + b) >> 1)) & 0xFF
            elif ftype == 4:
                recon[row_start + x] = (val + _paeth(a, b, c)) & 0xFF
            else:
                raise ValueError(f"Unknown PNG filter type={ftype}")

    rgba = bytearray(width * height * 4)
    if color_type == 6:
        rgba[:] = recon
    elif color_type == 2:
        for i in range(width * height):
            s = i * 3
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = recon[s], recon[s + 1], recon[s + 2], 255
    elif color_type == 0:
        for i in range(width * height):
            v = recon[i]
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = v, v, v, 255
    elif color_type == 4:
        for i in range(width * height):
            v, a = recon[i * 2], recon[i * 2 + 1]
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = v, v, v, a
    elif color_type == 3 and palette:
        for i in range(width * height):
            p = recon[i] * 3
            d = i * 4
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = palette[p], palette[p + 1], palette[p + 2], 255
    return width, height, rgba


def encode_png_rgba(width, height, rgba):
    """Encode RGBA buffer to PNG bytes."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(rgba[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def resize_rgba(src_w, src_h, src_rgba, dst_w, dst_h):
    """Center-crop + bilinear resize to exact target dimensions."""
    if src_w == dst_w and src_h == dst_h:
        return bytearray(src_rgba)
    target_ratio = dst_w / dst_h
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        crop_h = src_h
        crop_w = max(1, int(round(src_h * target_ratio)))
    else:
        crop_w = src_w
        crop_h = max(1, int(round(src_w / target_ratio)))
    off_x = (src_w - crop_w) // 2
    off_y = (src_h - crop_h) // 2

    out = bytearray(dst_w * dst_h * 4)
    sx_scale = (crop_w - 1) / max(1, dst_w - 1)
    sy_scale = (crop_h - 1) / max(1, dst_h - 1)
    for dy in range(dst_h):
        fy = off_y + dy * sy_scale
        y0 = min(src_h - 1, int(fy))
        y1 = min(src_h - 1, y0 + 1)
        wy = fy - y0
        for dx in range(dst_w):
            fx = off_x + dx * sx_scale
            x0 = min(src_w - 1, int(fx))
            x1 = min(src_w - 1, x0 + 1)
            wx = fx - x0
            i00 = (y0 * src_w + x0) * 4
            i10 = (y0 * src_w + x1) * 4
            i01 = (y1 * src_w + x0) * 4
            i11 = (y1 * src_w + x1) * 4
            oi = (dy * dst_w + dx) * 4
            for ch in range(4):
                v = (
                    src_rgba[i00 + ch] * (1 - wx) * (1 - wy)
                    + src_rgba[i10 + ch] * wx * (1 - wy)
                    + src_rgba[i01 + ch] * (1 - wx) * wy
                    + src_rgba[i11 + ch] * wx * wy
                )
                out[oi + ch] = int(round(v)) & 0xFF
    return out


def compose_thumbnail_172x200(big_rgba):
    """Create 172x200 bgp_w000 thumbnail matching Rect240284QFNWatchUIType (10px frame + 152x180 inset)."""
    inner = resize_rgba(BIG_W, BIG_H, big_rgba, THUMB_INNER_W, THUMB_INNER_H)
    thumb = bytearray(THUMB_W * THUMB_H * 4)
    # Fill sleek dark slate frame with subtle cyan bezel outline
    for y in range(THUMB_H):
        for x in range(THUMB_W):
            oi = (y * THUMB_W + x) * 4
            is_border = (x in (2, 3, THUMB_W - 3, THUMB_W - 4)) or (y in (2, 3, THUMB_H - 3, THUMB_H - 4))
            if THUMB_PAD <= x < THUMB_PAD + THUMB_INNER_W and THUMB_PAD <= y < THUMB_PAD + THUMB_INNER_H:
                ix = x - THUMB_PAD
                iy = y - THUMB_PAD
                ii = (iy * THUMB_INNER_W + ix) * 4
                thumb[oi:oi + 4] = inner[ii:ii + 4]
            elif is_border:
                thumb[oi:oi + 4] = b"\x38\xbd\xf8\xff"
            else:
                thumb[oi:oi + 4] = b"\x0f\x17\x2a\xff"
    return thumb


def encode_rgb565_le(rgba):
    """Convert RGBA bytes to RGB565 little-endian buffer for JieLi raw bitmap testing."""
    out = bytearray(len(rgba) // 2)
    for i in range(0, len(rgba), 4):
        r, g, b = rgba[i], rgba[i + 1], rgba[i + 2]
        rgb565 = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
        idx = i >> 1
        out[idx] = rgb565 & 0xFF
        out[idx + 1] = (rgb565 >> 8) & 0xFF
    return bytes(out)


# ---------------------------------------------------------------------------
# Cloud Catalog & Unlimited Custom Library Management
# ---------------------------------------------------------------------------
def _ssl_ctx():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def sync_cloud_catalog(dial_shape=50, bin_protocol=2, max_length=600960, device_number="5010", device_version="00.16.16"):
    """Fetch official Veepoo cloud dial catalog for Shape-50 (240x284 JieLi)."""
    qs = urllib.parse.urlencode({
        "dialShape": str(dial_shape),
        "binProtocol": str(bin_protocol),
        "maxLength": str(max_length),
        "deviceNumber": str(device_number),
        "deviceVersion": str(device_version),
        "appType": "1",
        "appVersion": "5.0.0",
    })
    urls = [
        f"https://www.vphband.com:9001/api/system/getthemes?{qs}",
        f"http://120.79.208.77:88/api/system/getthemes?{qs}",
    ]
    last_err = None
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Dalvik/2.1.0"})
            with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data, list):
                for entry in data:
                    nm = entry.get("name", "")
                    local_bin = os.path.join(CLOUD_DIR, f"{nm}.watch")
                    local_prev = os.path.join(CLOUD_DIR, f"{nm}_preview.png")
                    entry["local_cached"] = os.path.exists(local_bin) and os.path.getsize(local_bin) > 0
                    entry["preview_cached"] = os.path.exists(local_prev) and os.path.getsize(local_prev) > 0
                with open(CLOUD_CATALOG_PATH, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
                return {"ok": True, "count": len(data), "catalog": data, "source": url}
        except Exception as e:
            last_err = str(e)
    return {"ok": False, "error": last_err or "Cloud catalog fetch failed", "catalog": load_cloud_catalog()}


def load_cloud_catalog():
    if os.path.exists(CLOUD_CATALOG_PATH):
        try:
            data = json.load(open(CLOUD_CATALOG_PATH, "r", encoding="utf-8"))
            for entry in data:
                nm = entry.get("name", "")
                local_bin = os.path.join(CLOUD_DIR, f"{nm}.watch")
                entry["local_cached"] = os.path.exists(local_bin) and os.path.getsize(local_bin) > 0
            return data
        except Exception:
            return []
    return []


def extract_watch_container_stem(watch_bytes: bytes, fallback: str = "WATCH009") -> str:
    """Extract canonical uppercased watch stem (e.g. 'WATCH129') from JieLi res container header entries."""
    if not watch_bytes or len(watch_bytes) < 64:
        return fallback
    max_entries = min(12, len(watch_bytes) // 32)
    for idx in range(1, max_entries):
        entry = watch_bytes[idx * 32:(idx + 1) * 32]
        raw_name = entry[16:32].split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        m = re.match(r"^(watch[0-9a-z_]+)\.(?:sty|json|res)$", raw_name, re.I)
        if m:
            return m.group(1).upper()
    return fallback


def ensure_cloud_dial_downloaded(name):
    """Download .watch binary + preview into Charlie/dials_library/cloud_shape50/."""
    catalog = load_cloud_catalog()
    entry = next((d for d in catalog if d.get("name") == name), None)
    if not entry:
        raise FileNotFoundError(f"Cloud dial '{name}' not found in Shape-50 catalog")

    bin_path = os.path.join(CLOUD_DIR, f"{name}.watch")
    if not os.path.exists(bin_path) or os.path.getsize(bin_path) == 0:
        req = urllib.request.Request(entry["fileUrl"], headers={"User-Agent": "Dalvik/2.1.0"})
        with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=20) as resp:
            raw = resp.read()
        with open(bin_path, "wb") as f:
            f.write(raw)

    prev_path = None
    prev_url = entry.get("previewUrl")
    if prev_url:
        ext = ".bmp" if prev_url.lower().endswith(".bmp") else ".png"
        prev_path = os.path.join(CLOUD_DIR, f"{name}_preview{ext}")
        if not os.path.exists(prev_path) or os.path.getsize(prev_path) == 0:
            try:
                req = urllib.request.Request(prev_url, headers={"User-Agent": "Dalvik/2.1.0"})
                with urllib.request.urlopen(req, context=_ssl_ctx(), timeout=15) as resp:
                    praw = resp.read()
                with open(prev_path, "wb") as f:
                    f.write(praw)
            except Exception:
                prev_path = None

    return {
        "name": name,
        "watch_path": bin_path,
        "watch_size": os.path.getsize(bin_path),
        "preview_path": prev_path,
        "crc": entry.get("crc"),
        "dialShape": entry.get("dialShape"),
    }


def _load_manifest():
    if os.path.exists(MANIFEST_PATH):
        try:
            with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[MIL-SPEC HANDLED FAULT] _load_manifest: {e}")
            return []
    return []


def _save_manifest(items):
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def _next_bfm_collection_code(items):
    used = set()
    for it in items:
        code = str(it.get("collection_code") or "").strip().upper()
        if code.startswith("BFM") and code[3:].isdigit():
            used.add(int(code[3:]))
    idx = 1
    while idx in used:
        idx += 1
    return f"BFM{idx}"


def save_custom_dial(
    title,
    big_png_b64,
    thumb_png_b64=None,
    widget_cfg=None,
    glucose_mgdl=None,
    user_uid="USR-9482-01",
    collection_code=None,
    layout_mode="bfm1_digital",
    theme="clinical_dark",
    slot_target="slot6",
    upsert_id=None,
):
    """Save or update a custom 240x284 watch face + 172x200 thumbnail into unlimited server library."""
    if "," in big_png_b64:
        big_png_b64 = big_png_b64.split(",", 1)[1]
    raw_big = base64.b64decode(big_png_b64)
    sw, sh, srgba = decode_png_rgba(raw_big)
    big_rgba = resize_rgba(sw, sh, srgba, BIG_W, BIG_H)
    big_png = encode_png_rgba(BIG_W, BIG_H, big_rgba)

    if thumb_png_b64:
        if "," in thumb_png_b64:
            thumb_png_b64 = thumb_png_b64.split(",", 1)[1]
        tw, th, trgba = decode_png_rgba(base64.b64decode(thumb_png_b64))
        thumb_rgba = resize_rgba(tw, th, trgba, THUMB_W, THUMB_H)
    else:
        thumb_rgba = compose_thumbnail_172x200(big_rgba)
    thumb_png = encode_png_rgba(THUMB_W, THUMB_H, thumb_rgba)

    items = _load_manifest()
    clean_code = str(collection_code or "").strip().upper() or None
    existing_idx = None
    if upsert_id:
        for i, it in enumerate(items):
            if it.get("id") == upsert_id or (clean_code and str(it.get("collection_code") or "").upper() == clean_code):
                existing_idx = i
                break

    if existing_idx is not None:
        dial_id = items[existing_idx]["id"]
    elif clean_code:
        slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in (title or clean_code)).strip("_") or clean_code
        dial_id = f"{clean_code}_{slug}"
    else:
        slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in (title or "dial")).strip("_") or "dial"
        dial_id = f"{slug}_{int(time.time())}"

    if not clean_code:
        clean_code = (
            str(items[existing_idx].get("collection_code") or "").strip().upper()
            if existing_idx is not None
            else ""
        ) or _next_bfm_collection_code(items)

    big_fn = f"{dial_id}_bgp_w001.png"
    thumb_fn = f"{dial_id}_bgp_w000.png"
    rgb_fn = f"{dial_id}_bgp_w001.rgb565"

    if existing_idx is not None:
        old_it = items[existing_idx]
        for d, k, new_fn in ((CUSTOM_DIR, "big_file", big_fn), (THUMB_DIR, "thumb_file", thumb_fn), (JL_OUT_DIR, "rgb565_file", rgb_fn)):
            old_fn = old_it.get(k)
            if old_fn and old_fn != new_fn:
                old_p = os.path.join(d, old_fn)
                if os.path.exists(old_p):
                    os.remove(old_p)

    with open(os.path.join(CUSTOM_DIR, big_fn), "wb") as f:
        f.write(big_png)
    with open(os.path.join(THUMB_DIR, thumb_fn), "wb") as f:
        f.write(thumb_png)
    with open(os.path.join(JL_OUT_DIR, rgb_fn), "wb") as f:
        f.write(encode_rgb565_le(big_rgba))

    eff_layout = (layout_mode or "bfm1_digital").strip()
    if eff_layout not in ("bfm1_digital", "bfm2_chrono"):
        eff_layout = "bfm1_digital"
    eff_slot = "slot5" if str(slot_target or "slot6").strip().lower() == "slot5" else "slot6"

    entry = {
        "id": dial_id,
        "collection_code": clean_code,
        "title": title or dial_id,
        "layout_mode": eff_layout,
        "theme": (theme or "clinical_dark").strip(),
        "slot_target": eff_slot,
        "user_uid": user_uid,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "big_file": big_fn,
        "thumb_file": thumb_fn,
        "rgb565_file": rgb_fn,
        "big_size": len(big_png),
        "thumb_size": len(thumb_png),
        "widget_cfg": widget_cfg or {"time_pos": 1, "up_widget": 0, "down_widget": 0, "color_rgb888": 0xFFFFFF},
        "glucose_mgdl": glucose_mgdl,
        "shape": 50,
        "resolution": "240x284",
        "thumb_resolution": "172x200",
    }
    if existing_idx is not None:
        items[existing_idx] = entry
    else:
        items.insert(0, entry)
    _save_manifest(items)
    return entry


def delete_custom_dial(dial_id):
    items = _load_manifest()
    kept = []
    removed = False
    for it in items:
        if it.get("id") == dial_id:
            removed = True
            for d, k in ((CUSTOM_DIR, "big_file"), (THUMB_DIR, "thumb_file"), (JL_OUT_DIR, "rgb565_file")):
                fn = it.get(k)
                if fn:
                    p = os.path.join(d, fn)
                    if os.path.exists(p):
                        os.remove(p)
        else:
            kept.append(it)
    _save_manifest(kept)
    return removed


def get_full_library():
    return {
        "custom_dials": _load_manifest(),
        "cloud_dials": load_cloud_catalog(),
        "shape": 50,
        "watch_slots": {"cloud_slots": 1, "custom_photo_slots": 1, "note": "Watch holds 1 cloud + 1 custom dial; Charlie stores unlimited designs."},
    }


# ---------------------------------------------------------------------------
# Pure-Python JieLi Crypto (CRC16 + SAFER+ E1 RcspAuth) & br28_bmp_to_res
# ---------------------------------------------------------------------------
_JL_CRC16_TABLE = (
    0x0000, 0x1021, 0x2042, 0x3063, 0x4084, 0x50A5, 0x60C6, 0x70E7,
    0x8108, 0x9129, 0xA14A, 0xB16B, 0xC18C, 0xD1AD, 0xE1CE, 0xF1EF,
)


def jl_crc16(data: bytes, init: int = 0) -> int:
    """Compute exact 16-bit CRC matching JieLi libjl_crc.so (_Z5CRC16PKvjt)."""
    crc = init & 0xFFFF
    for b in data:
        da = (crc >> 12) & 0x0F
        crc = ((crc << 4) & 0xFFFF) ^ _JL_CRC16_TABLE[da ^ (b >> 4)]
        da = (crc >> 12) & 0x0F
        crc = ((crc << 4) & 0xFFFF) ^ _JL_CRC16_TABLE[da ^ (b & 0x0F)]
    return crc


_SAFER_E = [0] * 256
_SAFER_L = [0] * 256
_sv = 1
for _si in range(256):
    _SAFER_E[_si] = _sv & 0xFF
    _SAFER_L[_sv & 0xFF] = _si
    _sv = (_sv * 45) % 257
_SAFER_E[128] = 0
_SAFER_L[0] = 128

_SAFER_B = [[_SAFER_E[_SAFER_E[(17 * r + c) % 256]] for c in range(1, 17)] for r in range(2, 18)]
_SAFER_PERM = (8, 11, 12, 15, 2, 1, 6, 5, 10, 9, 14, 13, 0, 7, 4, 3)
_SAFER_ADD_IDX = {1, 2, 5, 6, 9, 10, 13, 14}
_JL_AUTH_KEY = bytes.fromhex("06775f87918dd423005df1d8cf0c142b")
_JL_AUTH_ADDR = bytes.fromhex("112233332211")
_JL_KT_ADD = bytes.fromhex("e900df00b300950000e500c100a70083")
_JL_KT_XOR = bytes.fromhex("00e500c100a70083e900df00b3009500")
_JL_KT_MASK = bytes.fromhex("ff00ff00ff00ff0000ff00ff00ff00ff")


def _safer_rol8(b: int, n: int) -> int:
    return ((b << n) | (b >> (8 - n))) & 0xFF


def _safer_key_schedule(k16: bytes):
    k = list(k16)
    p = 0
    for b in k:
        p ^= b
    k.append(p)
    sks = [k[:16]]
    for r in range(1, 17):
        k = [_safer_rol8(b, 3) for b in k]
        sks.append([(k[(r + j) % 17] + _SAFER_B[r - 1][j]) & 0xFF for j in range(16)])
    return sks


def _safer_pht4(x):
    a = list(x)
    for layer in range(4):
        b = [0] * 16
        for i in range(0, 16, 2):
            b[i] = (2 * a[i] + a[i + 1]) & 0xFF
            b[i + 1] = (a[i] + a[i + 1]) & 0xFF
        a = [b[p] for p in _SAFER_PERM] if layer < 3 else b
    return a


def _safer_ar(key16: bytes, inp16: bytes, modified: bool = False) -> bytes:
    sks = _safer_key_schedule(key16)
    x = list(inp16)
    orig = list(inp16)
    for r in range(8):
        if modified and r == 2:
            x = [(x[i] + orig[i]) & 0xFF if i in _SAFER_ADD_IDX else (x[i] ^ orig[i]) for i in range(16)]
        k1, k2 = sks[2 * r], sks[2 * r + 1]
        for i in range(16):
            if i in _SAFER_ADD_IDX:
                x[i] = _SAFER_L[(x[i] + k1[i]) & 0xFF] ^ k2[i]
            else:
                x[i] = (_SAFER_E[x[i] ^ k1[i]] + k2[i]) & 0xFF
        x = _safer_pht4(x)
    kl = sks[16]
    return bytes([(x[i] + kl[i]) & 0xFF if i in _SAFER_ADD_IDX else (x[i] ^ kl[i]) for i in range(16)])


def jl_rcsp_encrypt_auth(rand17: bytes) -> bytes:
    """Encrypt 17-byte JieLi RcspAuth challenge (0x00 + rand16 -> 0x01 + enc16) matching libjl_auth.so."""
    if len(rand17) != 17 or rand17[0] != 0x00:
        raise ValueError("Expected 17-byte challenge starting with 0x00")
    rand16 = rand17[1:]
    h1 = _safer_ar(_JL_AUTH_KEY, rand16, modified=False)
    inp2 = bytes([((h1[i] ^ rand16[i]) + _JL_AUTH_ADDR[i % 6]) & 0xFF for i in range(16)])
    kt = bytes([((_JL_AUTH_KEY[i] + _JL_KT_ADD[i]) & 0xFF) if _JL_KT_MASK[i] else (_JL_AUTH_KEY[i] ^ _JL_KT_XOR[i]) for i in range(16)])
    return b"\x01" + _safer_ar(kt, inp2, modified=True)


def br28_rle_encode_row(rgb565_row: bytes) -> bytes:
    """Encode a row of 2-byte big-endian RGB565 pixels using JieLi Rle_Encode (min_run=3, max=127)."""
    n_px = len(rgb565_row) // 2
    out = bytearray()
    i = 0
    while i < n_px:
        # Check for a repeat run of >= 3 identical 2-byte pixels
        px0 = rgb565_row[i * 2:(i + 1) * 2]
        run = 1
        while i + run < n_px and run < 127 and rgb565_row[(i + run) * 2:(i + run + 1) * 2] == px0:
            run += 1
        if run >= 3:
            out.append(0x80 | run)
            out.extend(px0)
            i += run
            continue
        # Otherwise collect literal run until next >=3-pixel repeat or 127 pixels
        lit_start = i
        lit_count = 0
        while i < n_px and lit_count < 127:
            px_cur = rgb565_row[i * 2:(i + 1) * 2]
            if (i + 2 < n_px
                    and rgb565_row[(i + 1) * 2:(i + 2) * 2] == px_cur
                    and rgb565_row[(i + 2) * 2:(i + 3) * 2] == px_cur):
                break
            lit_count += 1
            i += 1
        if lit_count == 0:
            # Edge case if loop exited immediately (shouldn't happen since run < 3)
            out.append(1)
            out.extend(px0)
            i += 1
        else:
            out.append(lit_count)
            out.extend(rgb565_row[lit_start * 2:(lit_start + lit_count) * 2])
    return bytes(out)


_RU30_HEAD_60 = bytes.fromhex(
    "52553330"
    "0003010001000000"
    "00000000"
    "0000000018000000"
    "3000000001005400"
    "000000003c000000"
    "0100500000000000"
    "0001000050000000"
    "00040000"
)


def encode_br28_bmp_to_res(rgba: bytes, width: int, height: int) -> bytes:
    """Encode RGBA buffer into JieLi 701N/BR28 RU30 compressed bitmap matching libjl_bmp_convert.so."""
    if len(rgba) < width * height * 4:
        raise ValueError(f"RGBA buffer too short for {width}x{height}")
    row_table = bytearray(height * 4)
    encoded_rows = bytearray()
    table_size = height * 4
    for y in range(height):
        row_rgb565 = bytearray(width * 2)
        base_in = y * width * 4
        for x in range(width):
            p = base_in + x * 4
            r, g, b = rgba[p], rgba[p + 1], rgba[p + 2]
            row_rgb565[x * 2] = (r & 0xF8) | (g >> 5)
            row_rgb565[x * 2 + 1] = ((g << 3) & 0xE0) | (b >> 3)
        enc = br28_rle_encode_row(bytes(row_rgb565))
        rel_off = (table_size + len(encoded_rows)) & 0x1FFFFF
        entry = ((len(enc) & 0x7FF) << 21) | rel_off
        struct.pack_into("<I", row_table, y * 4, entry)
        encoded_rows.extend(enc)
    payload = bytes(row_table) + bytes(encoded_rows)
    data_crc = jl_crc16(payload)
    meta18 = struct.pack("<HIHHII", data_crc, 0x24010000, width, height, len(payload), 0x450)
    head_crc = jl_crc16(meta18)
    header = _RU30_HEAD_60 + struct.pack("<H", head_crc) + meta18 + bytes(0x400)
    return header + payload


def _extract_res_container_entries(container_bytes: bytes) -> dict:
    """Parse 7-entry JieLi res container into {entry_name: bytes}."""
    entries = {}
    for idx in range(1, 10):
        ent = container_bytes[idx * 32:(idx + 1) * 32]
        if len(ent) < 32:
            break
        off, sz = struct.unpack_from("<II", ent, 4)
        nm = ent[16:32].split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        if not nm or not re.match(r"^[A-Za-z0-9_.-]+$", nm):
            break
        entries[nm] = container_bytes[off:off + sz]
    return entries


def _pack_res_container_entry(offset: int, data: bytes, flags: int, name: str) -> bytes:
    """Build a 32-byte JieLi res container directory record with jl_crc16 CRCs."""
    tail = bytearray(30)
    struct.pack_into("<HIII", tail, 0, jl_crc16(data), offset, len(data), flags)
    nm_b = name.encode("ascii", errors="ignore")[:15]
    tail[14:14 + len(nm_b)] = nm_b
    tail[14 + len(nm_b):30] = b"\x00" * (16 - len(nm_b))
    head_crc = jl_crc16(bytes(tail))
    return struct.pack("<H", head_crc) + bytes(tail)


def build_bfm_watch_binary(
    big_rgba: bytes,
    thumb_rgba: bytes,
    width: int = 240,
    height: int = 284,
    layout_mode: str = "bfm1_digital",
) -> bytes:
    """Build native Shape-50 W002 WATCH129 .watch container for bfm1_digital (HH:MM:SS) or bfm2_chrono (analog+pods)."""
    tpl_watch_path = os.path.join(DIALS_ROOT, "vee_rom_dump", "WATCH337.watch")
    idx_watch_path = os.path.join(CLOUD_DIR, "240X284JL129.watch")
    if not os.path.exists(tpl_watch_path):
        raise FileNotFoundError(f"Base ROM template missing: {tpl_watch_path}")
    if not os.path.exists(idx_watch_path):
        dl_info = ensure_cloud_dial_downloaded("240X284JL129")
        idx_watch_path = dl_info["watch_path"] if isinstance(dl_info, dict) else idx_watch_path

    tpl_entries = _extract_res_container_entries(open(tpl_watch_path, "rb").read())
    idx_entries = _extract_res_container_entries(open(idx_watch_path, "rb").read())
    index_idx = idx_entries["index.idx"]
    sty = bytearray(tpl_entries["watch337.sty"])
    res = bytearray(tpl_entries["watch337.res"])
    str_b = tpl_entries["watch337.str"]

    def _set_css(off: int, x: int, y: int, w: int, h: int):
        c0 = struct.unpack_from("<i", sty, off)[0]
        struct.pack_into("<iiiii", sty, off, c0, x, y, w, h)

    if sty[0x03DC:0x03DE] != b"D\x00":
        raise ValueError(f"Unexpected WATCH337.sty second rtc fmt bytes at 0x03DC: {sty[0x03DC:0x03DE].hex()}")

    old_digits_day = bytes.fromhex("180019001a001b001c001d001e001f0020002100")
    digits_white_28x37 = bytes.fromhex("03000400050006000700080009000a000b000c00")
    digits_white_12x18 = bytes.fromhex("0e000f0010001100120013001400150016001700")

    if layout_mode == "bfm2_chrono":
        # Keep analog hands ACTIVE at native (120, 142); display 12x18 white 'h' and 'm' in 12 o'clock box,
        # live heart (%03d) in 3 o'clock pulse pod, and live step (%05d) in 6 o'clock steps pod.
        if sty[0x0118:0x011C] != b"h:m\x00":
            raise ValueError(f"Unexpected WATCH337.sty first rtc fmt bytes at 0x0118: {sty[0x0118:0x011C].hex()}")
        sty[0x0118:0x011C] = b"h\x00\x00\x00"
        if sty[0x0130:0x0144] != digits_white_28x37:
            raise ValueError("Could not locate first rtc digit glyph table in WATCH337.sty")
        sty[0x0130:0x0144] = digits_white_12x18
        sty[0x03DC] = ord("m")
        g_off = sty.find(old_digits_day, 0x03D0, 0x0430)
        if g_off < 0:
            raise ValueError("Could not locate second rtc digit glyph table in WATCH337.sty")
        sty[g_off:g_off + len(old_digits_day)] = digits_white_12x18

        _set_css(0x0684, 3792, 1831, 1000, 634)   # rtc h     -> px(91,  52, 24, 18)
        _set_css(0x04A8, 5208, 1831, 1000, 634)   # rtc m     -> px(125, 52, 24, 18)
        _set_css(0x05E0, 6750, 4718, 1500, 634)   # heart %03d -> px(162, 134, 36, 18)
        _set_css(0x05B4, 3750, 7465, 2500, 634)   # step %05d  -> px(90, 212, 60, 18)
        for hide_off in (0x064C, 0x060C, 0x0588, 0x055C, 0x0524, 0x04D4, 0x0458):
            _, _, hw, hh = struct.unpack_from("<iiii", sty, hide_off + 4)
            _set_css(hide_off, 12000, 12000, hw, hh)
    else:
        # bfm1_digital: large 28x37 HH:MM:SS + hide all analog hands and stock overlay widgets
        sty[0x03DC] = ord("s")
        g_off = sty.find(old_digits_day, 0x03D0, 0x0430)
        if g_off < 0:
            raise ValueError("Could not locate seconds digit glyph table in WATCH337.sty")
        sty[g_off:g_off + len(old_digits_day)] = digits_white_28x37

        _set_css(0x0684, 750, 1056, 5500, 1303)   # rtc h:m -> px(18, 30, 132, 37)
        _set_css(0x04A8, 6917, 1056, 2417, 1303)  # rtc s   -> px(166, 30, 58, 37)
        for hide_off in (0x064C, 0x060C, 0x05E0, 0x05B4, 0x0588, 0x055C, 0x0524, 0x04D4, 0x0458):
            _, _, hw, hh = struct.unpack_from("<iiii", sty, hide_off + 4)
            _set_css(hide_off, 12000, 12000, hw, hh)
        for hand_css_off in (0x0700, 0x06D8, 0x06B0):
            _set_css(hand_css_off, 12000, 12000, 0, 0)
        for hand_piv_off in (0x00BC, 0x00D8, 0x00F4):
            if sty[hand_piv_off:hand_piv_off + 4] != b"\x78\x00\x8e\x00":
                raise ValueError(
                    f"Unexpected WATCH337.sty hand pivot bytes at 0x{hand_piv_off:04x}: "
                    f"{sty[hand_piv_off:hand_piv_off + 4].hex()}"
                )
            struct.pack_into("<HH", sty, hand_piv_off, 1000, 1000)

    # 2. Replace img[0] (240x284 background) in watch337.res and update all 85 image offsets + CRCs
    bg_res = encode_br28_bmp_to_res(big_rgba, width, height)
    new_bg_payload = bg_res[0x450:]
    img_count = struct.unpack_from("<H", res, 0x28)[0]
    old_plen, old_doff = struct.unpack_from("<II", res, 0x3C + 12)
    new_res = bytearray(res[:old_doff]) + new_bg_payload + res[old_doff + old_plen:]
    delta = len(new_bg_payload) - old_plen
    struct.pack_into("<HIHHII", new_res, 0x3C + 2, jl_crc16(new_bg_payload), 0x24010000, width, height, len(new_bg_payload), old_doff)
    struct.pack_into("<H", new_res, 0x3C, jl_crc16(bytes(new_res[0x3E:0x50])))
    for k in range(1, img_count):
        eoff = 0x3C + k * 20
        cur_doff = struct.unpack_from("<I", new_res, eoff + 16)[0]
        struct.pack_into("<I", new_res, eoff + 16, cur_doff + delta)
        struct.pack_into("<H", new_res, eoff, jl_crc16(bytes(new_res[eoff + 2:eoff + 20])))

    # 3. Encode 172x200 watch129.view thumbnail & watch129.json (SERVICE_DIAL W002)
    view_b = encode_br28_bmp_to_res(thumb_rgba, THUMB_W, THUMB_H)
    json_b = b'{\r\n    "prj_uuid": "22222222-2222-2222-2222-222222222222",\r\n    "version_id": "W002"\r\n}\r\n'

    # 4. Pack 7-entry JieLi res container with 16-byte 0xFF alignment
    subfiles = [
        ("index.idx", index_idx, 0x0000FF02),
        ("watch129.sty", bytes(sty), 0x0000FF02),
        ("watch129.res", bytes(new_res), 0x0000FF02),
        ("watch129.str", str_b, 0x0000FF02),
        ("watch129.view", view_b, 0x0000FF02),
        ("watch129.json", json_b, 0x0001FF02),
    ]
    cursor = 0xE0
    body = bytearray()
    dir_entries = [b""] * 7
    for idx, (nm, data, flags) in enumerate(subfiles, start=1):
        dir_entries[idx] = _pack_res_container_entry(cursor, data, flags, nm)
        body.extend(data)
        cursor += len(data)
        pad_len = (-cursor) & 0x0F
        if pad_len:
            body.extend(b"\xFF" * pad_len)
            cursor += pad_len

    sub_table = b"".join(dir_entries[1:])
    res_body_for_crc = sub_table + bytes(body)
    tail0 = bytearray(30)
    struct.pack_into("<HIII", tail0, 0, jl_crc16(res_body_for_crc), 0x20, 0xE0 + len(body), 0x0000FF03)
    tail0[14:17] = b"res"
    dir_entries[0] = struct.pack("<H", jl_crc16(bytes(tail0))) + bytes(tail0)
    return dir_entries[0] + res_body_for_crc


def build_bfm_hhmmss_watch_binary(big_rgba: bytes, thumb_rgba: bytes, width: int = 240, height: int = 284) -> bytes:
    """Backward-compatible alias for build_bfm_watch_binary(..., layout_mode='bfm1_digital')."""
    return build_bfm_watch_binary(big_rgba, thumb_rgba, width=width, height=height, layout_mode="bfm1_digital")


# ---------------------------------------------------------------------------
# Path 1A: Veepoo 0x50 Layout Builder + PC Bleak JieLi RCSP Direct Uploader
# ---------------------------------------------------------------------------
def build_veepoo_custom_ui_cmd(time_pos=1, up_widget=0, down_widget=0, color_rgb888=0xFFFFFF, is_default=False):
    """Build Veepoo vp_dc.java 0x50 0x03 0x02 20-byte custom widget layout command."""
    cmd = bytearray(20)
    cmd[0] = 0x50
    cmd[1] = 0x03
    cmd[2] = 0x02
    cmd[3] = ((1 if is_default else 0) << 5) | (int(time_pos) & 0x1F)
    cmd[4] = ((int(up_widget) & 0x0F) << 4) | (int(down_widget) & 0x0F)
    cmd[5] = int(color_rgb888) & 0xFF
    cmd[6] = (int(color_rgb888) >> 8) & 0xFF
    cmd[7] = (int(color_rgb888) >> 16) & 0xFF
    return bytes(cmd)


def pack_rcsp_packet(opcode, param_data=b"", sn=1, is_cmd=True, has_resp=True):
    """Pack JieLi RCSP frame per ParseHelper.packSendBasePacket: FE DC BA [flags] [op] [len_be16] [sn] [params] EF."""
    flags = (0x80 if is_cmd else 0x00) | (0x40 if has_resp else 0x00)
    body = bytes([sn & 0xFF]) + (param_data or b"")
    header = struct.pack(">3sBBH", b"\xFE\xDC\xBA", flags, opcode & 0xFF, len(body))
    return header + body + b"\xEF"


def pack_rcsp_response(opcode, status, sn, param_data=b""):
    """Pack JieLi RCSP response frame (flags=0x00, body=[status, sn] + param_data)."""
    body = bytes([status & 0xFF, sn & 0xFF]) + (param_data or b"")
    header = struct.pack(">3sBBH", b"\xFE\xDC\xBA", 0x00, opcode & 0xFF, len(body))
    return header + body + b"\xEF"


def pack_rcsp_data_cmd(sn, xm_opcode, payload):
    """Pack JieLi RCSP DataCmd frame (flags=0x80, opcode=0x01, body=[sn, xm_opcode] + payload)."""
    body = bytes([sn & 0xFF, xm_opcode & 0xFF]) + (payload or b"")
    header = struct.pack(">3sBBH", b"\xFE\xDC\xBA", 0x80, 0x01, len(body))
    return header + body + b"\xEF"


def parse_rcsp_frames(buf):
    """Extract JieLi FE DC BA ... EF frames from RX buffer."""
    frames = []
    i = 0
    while i + 8 <= len(buf):
        if buf[i:i + 3] == b"\xFE\xDC\xBA":
            flags = buf[i + 3]
            opcode = buf[i + 4]
            plen = struct.unpack(">H", buf[i + 5:i + 7])[0]
            end_idx = i + 7 + plen
            if end_idx < len(buf) and buf[end_idx] == 0xEF:
                payload = buf[i + 7:end_idx]
                frames.append({
                    "flags": flags,
                    "is_cmd": bool(flags & 0x80),
                    "has_resp": bool(flags & 0x40),
                    "opcode": f"0x{opcode:02X}",
                    "status": payload[0] if not (flags & 0x80) and len(payload) > 0 else None,
                    "sn": payload[1] if not (flags & 0x80) and len(payload) > 1 else (payload[0] if payload else None),
                    "payload_hex": payload.hex(),
                    "raw_hex": buf[i:end_idx + 1].hex(),
                })
                i = end_idx + 1
                continue
        i += 1
    return frames


class JieLiBleDialUploader:
    """Direct BFM Server Bleak JieLi RCSP (AE00) + Veepoo F008 Dial Uploader (Zero Cell BLE)."""

    def __init__(self, target_mac=None, target_name="vee"):
        self.target_mac = (target_mac or "").upper().strip()
        self.target_name = (target_name or "vee").lower()
        self.trace = []
        self.ae_rx_chunks = []
        self.vp_rx_packets = []
        self._sn = 0
        self._rcsp_authed = False
        self._stream_buf = bytearray()
        self._auth_q = asyncio.Queue()
        self._frame_q = asyncio.Queue()

    def _log(self, msg):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        self.trace.append(line)
        print(f"[JieLi-Server] {line}")

    def _next_sn(self):
        self._sn = (self._sn + 1) & 0xFF
        if self._sn == 0:
            self._sn = 1
        return self._sn

    def _encode_fat_name(self, name: str) -> bytes:
        """Encode file name per LargeFileTransferGetNameCmd (ASCII 8.3 short or \\U + UTF-16LE)."""
        clean = "".join(c for c in name if ord(c) >= 0x20 and c not in '/:<>"\\')
        stem, dot, ext = clean.partition(".")
        if len(stem) < 9 and len((dot + ext) if dot else "") < 5:
            return clean.encode("ascii", errors="replace") + b"\x00\x00"
        return b"\\U" + clean.encode("utf-16le") + b"\x00\x00"

    async def _rcsp_cmd(self, client, opcode: int, payload: bytes = b"", timeout: float = 4.0):
        sn = self._next_sn()
        pkt = pack_rcsp_packet(opcode, payload, sn=sn, is_cmd=True, has_resp=True)
        await client.write_gatt_char(JL_TX_UUID, pkt, response=False)
        deadline = time.time() + timeout
        while time.time() < deadline:
            rem = max(0.05, deadline - time.time())
            try:
                flags, op, pl = await asyncio.wait_for(self._frame_q.get(), timeout=rem)
            except asyncio.TimeoutError:
                break
            if (flags & 0x80) == 0 and op == (opcode & 0xFF) and len(pl) >= 2 and pl[1] == sn:
                return pl[0], pl[2:]
        raise TimeoutError(f"RCSP opcode 0x{opcode:02X} sn={sn} timed out")

    async def _perform_rcsp_auth(self, client) -> bool:
        reset_cmd = bytes.fromhex("FEDCBAC00600020001EF")
        self._log(f"TX AE01 RcspAuth Reset: {reset_cmd.hex(' ')}")
        await client.write_gatt_char(JL_TX_UUID, reset_cmd, response=False)
        await asyncio.sleep(0.45)

        my_rand = b"\x00" + os.urandom(16)
        expected = jl_rcsp_encrypt_auth(my_rand)
        self._log(f"TX AE01 RcspAuth Challenge: {my_rand.hex(' ')}")
        await client.write_gatt_char(JL_TX_UUID, my_rand, response=False)

        deadline = time.time() + 6.0
        while time.time() < deadline:
            try:
                pkt = await asyncio.wait_for(self._auth_q.get(), timeout=max(0.1, deadline - time.time()))
            except asyncio.TimeoutError:
                break
            self._log(f"RX AE02 Auth: {pkt.hex(' ')}")
            if len(pkt) == 17 and pkt[0] == 0x01:
                if pkt != expected:
                    raise RuntimeError("RcspAuth device response mismatch (watch rejected key)")
                await client.write_gatt_char(JL_TX_UUID, b"\x02pass", response=False)
            elif len(pkt) == 17 and pkt[0] == 0x00:
                reply = jl_rcsp_encrypt_auth(pkt)
                await client.write_gatt_char(JL_TX_UUID, reply, response=False)
            elif pkt == b"\x02pass":
                self._rcsp_authed = True
                self._log("RCSP AUTH PASSED 100%")
                return True
        return False

    async def _rcsp_transfer_file(self, client, remote_name: str, file_bytes: bytes):
        """Transfer a file to JieLi RcspWatch flash using 0x1A/0x21/0x27/0x1B/0x20/0x1D/0x01/0x1C."""
        remote_path = "/" + remote_name.lstrip("/")
        size = len(file_bytes)
        file_crc = jl_crc16(file_bytes)
        mtu_raw = getattr(client, "mtu_size", 247) or 247
        self._log(f"Starting RCSP transfer {remote_path} ({size} B, crc=0x{file_crc:04X}, gatt_mtu={mtu_raw})...")

        # 1. InsertNewFileStart (0x1A op=2 flag=1); delete & retry once if existing
        st, pl = await self._rcsp_cmd(client, 0x1A, struct.pack(">BBI", 2, 1, size) + remote_path.encode("ascii"))
        if st != 0 or (len(pl) > 0 and pl[0] != 0):
            await self._rcsp_cmd(client, 0x1A, b"\x05\x01" + remote_path.encode("ascii"))
            await self._rcsp_cmd(client, 0x1A, b"\x05\x00")
            st, pl = await self._rcsp_cmd(client, 0x1A, struct.pack(">BBI", 2, 1, size) + remote_path.encode("ascii"))
            if st != 0 or (len(pl) > 0 and pl[0] != 0):
                raise RuntimeError(f"InsertNewFileStart({remote_path}) failed: status={st} data={pl.hex(' ')}")

        # 2. NotifyPrepareEnv (0x21 env=0)
        st, _ = await self._rcsp_cmd(client, 0x21, b"\x00")
        if st != 0:
            raise RuntimeError(f"NotifyPrepareEnv failed: status={st}")

        # 3. DeviceExtendParam (0x27 op=0 dev=3 hasCrc16=1)
        st, pl = await self._rcsp_cmd(client, 0x27, struct.pack(">BIB", 0, 3, 1))
        use_chunk_crc = (st == 0 and len(pl) >= 2 and pl[1] == 1)

        # 4. StartLargeFileTransfer (0x1B size + crc16 + temp hash name)
        tmp_name = f"{zlib.crc32(remote_name.encode('ascii')) & 0xFFFFFFFF:08x}.tmp\x00".encode("ascii")
        st, pl = await self._rcsp_cmd(client, 0x1B, struct.pack(">IH", size, file_crc) + tmp_name)
        if st != 0 or len(pl) < 2:
            raise RuntimeError(f"StartLargeFileTransfer failed: status={st} data={pl.hex(' ')}")
        dev_mtu = struct.unpack(">H", pl[:2])[0]
        if dev_mtu <= 0:
            raise RuntimeError(f"Invalid device transferMtu={dev_mtu}")
        chunk_mtu = max(16, dev_mtu)
        att_slice = max(20, min(180, (mtu_raw - 3) if mtu_raw > 23 else 180))
        self._log(f"0x1B ready: dev_mtu={dev_mtu}, chunk_mtu={chunk_mtu}, att_slice={att_slice}, chunk_crc={use_chunk_crc}")

        # 5. Drive pull loop (0x20 GetName, 0x1D LargeFileTransferOp -> 0x01 DataCmd, 0x1C Stop)
        last_pct = -1
        deadline = time.time() + 90.0
        while time.time() < deadline:
            flags, op, pl = await asyncio.wait_for(self._frame_q.get(), timeout=12.0)
            if (flags & 0x80) == 0:
                continue
            req_sn = pl[0] if len(pl) > 0 else 0
            if op == 0x20:  # LargeFileTransferGetNameCmd
                name_bytes = self._encode_fat_name(remote_name)
                await client.write_gatt_char(JL_TX_UUID, pack_rcsp_response(0x20, 0, req_sn, name_bytes), response=False)
                self._log(f"Sent GetName({remote_name}) -> {name_bytes.hex(' ')}")
            elif op == 0x1D:  # LargeFileTransferOpCmd
                if len(pl) < 8:
                    raise RuntimeError(f"Malformed 0x1D payload: {pl.hex(' ')}")
                _, buf_sz, offset = struct.unpack(">BHI", pl[1:8])
                window = file_bytes[offset:offset + buf_sz]
                seq = 0
                pos = 0
                while pos < len(window):
                    sub = window[pos:pos + chunk_mtu]
                    if use_chunk_crc:
                        dbody = bytes([seq & 0xFF]) + struct.pack(">H", jl_crc16(sub)) + sub
                    else:
                        dbody = bytes([seq & 0xFF]) + sub
                    pkt = pack_rcsp_data_cmd(self._next_sn(), 0x1D, dbody)
                    for gatt_off in range(0, len(pkt), att_slice):
                        await client.write_gatt_char(JL_TX_UUID, pkt[gatt_off:gatt_off + att_slice], response=False)
                        if len(pkt) > att_slice:
                            await asyncio.sleep(0.005)
                    await asyncio.sleep(0.015)
                    seq += 1
                    pos += len(sub)
                pct = min(100, int(((offset + len(window)) * 100) / max(1, size)))
                if pct >= last_pct + 25 or pct == 100:
                    last_pct = pct
                    self._log(f"  {remote_path}: {pct}% ({offset + len(window)}/{size} B)")
            elif op == 0x1C:  # StopLargeFileTransferCmd
                reason = pl[1] if len(pl) > 1 else 0
                await client.write_gatt_char(JL_TX_UUID, pack_rcsp_response(0x1C, 0, req_sn), response=False)
                if reason != 0:
                    raise RuntimeError(f"Watch aborted StopLargeFileTransfer reason={reason}")
                self._log(f"Transfer completed {remote_path} ({size} B)")
                break
            elif op == 0x1E:  # CancelLargeFileTransferCmd
                await client.write_gatt_char(JL_TX_UUID, pack_rcsp_response(0x1E, 0, req_sn), response=False)
                raise RuntimeError("Watch cancelled large file transfer (0x1E)")
        else:
            raise TimeoutError(f"Timed out transferring {remote_path}")

        # WatchProgressHandler.java L110-114: RcspWatch (system=1) completes on 0x1C without InsertNewFileEnd (0x1A op=2,0).
        await asyncio.sleep(0.15)

    async def probe_and_test_upload(self, mode="probe", dial_name=None, big_png_path=None, thumb_png_path=None, widget_cfg=None):
        """Direct BFM Server BLE upload to Veepoo/JieLi watch over 0000AE00 RCSP + F008."""
        if not BLEAK_OK:
            return {"ok": False, "transport": "pc_rcsp", "error": "Bleak not installed", "trace": self.trace}

        self._log(f"Scanning BLE (6s) for target mac={self.target_mac or 'ANY'} mode={mode}...")
        devices = await BleakScanner.discover(timeout=6.0, return_adv=True)
        found_watches = []
        chosen = None
        for dev, adv in devices.values():
            dname = (dev.name or "").lower()
            dmac = (dev.address or "").upper()
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            mfg = adv.manufacturer_data or {}
            is_vp = (
                any(k in dname for k in ("vee", "fitaos", "h8", "vx01", "vx001"))
                or any("f0080001" in u or "fee7" in u or "ae00" in u for u in uuids)
                or (63736 in mfg)
                or (self.target_mac and dmac == self.target_mac)
            )
            if is_vp:
                found_watches.append(f"{dev.name or 'Unknown'} ({dmac})")
                if self.target_mac:
                    if dmac == self.target_mac:
                        chosen = dev
                        break
                elif chosen is None:
                    chosen = dev

        if not chosen:
            msg = (
                f"Target watch {self.target_mac} not found in BLE scan (found: {found_watches or 'none'}). "
                f"Ensure target watch is disconnected from Beta (:8899)/phone and powered on, or choose an advertising watch in the dropdown."
                if self.target_mac else
                "No Veepoo/JieLi watch found in BLE scan (ensure watch is powered on and disconnected from Beta/phone)."
            )
            self._log(f"SCAN MISS: {msg}")
            return {"ok": False, "transport": "pc_rcsp", "stage": "SCAN", "found_watches": found_watches, "error": msg, "trace": self.trace}

        self._log(f"Connecting to target watch: {chosen.name} ({chosen.address})")
        try:
            async with BleakClient(chosen.address, timeout=16.0) as client:
                svc_map = {s.uuid.lower(): [c.uuid.lower() for c in s.characteristics] for s in client.services}
                has_ae00 = JL_SVC_UUID in svc_map
                has_f008 = VEEPOO_SVC_UUID in svc_map
                self._log(f"Services ({len(svc_map)}): has_AE00={has_ae00}, has_F008={has_f008}, MTU={getattr(client, 'mtu_size', '?')}")
                if not has_ae00:
                    return {"ok": False, "transport": "pc_rcsp", "stage": "SERVICES", "error": "Watch lacks JieLi 0000AE00 RCSP service", "trace": self.trace}

                def on_vp_rx(_sender, data):
                    self.vp_rx_packets.append(bytes(data))

                def on_ae_rx(_sender, data):
                    chunk = bytes(data)
                    self.ae_rx_chunks.append(chunk)
                    if not self._rcsp_authed:
                        self._auth_q.put_nowait(chunk)
                        return
                    self._stream_buf.extend(chunk)
                    while len(self._stream_buf) >= 8:
                        idx = self._stream_buf.find(b"\xFE\xDC\xBA")
                        if idx == -1:
                            if len(self._stream_buf) > 2:
                                del self._stream_buf[:-2]
                            break
                        if idx > 0:
                            del self._stream_buf[:idx]
                        if len(self._stream_buf) < 8:
                            break
                        flags = self._stream_buf[3]
                        op = self._stream_buf[4]
                        plen = struct.unpack(">H", self._stream_buf[5:7])[0]
                        total_len = 8 + plen
                        if len(self._stream_buf) < total_len:
                            break
                        if self._stream_buf[total_len - 1] == 0xEF:
                            pl = bytes(self._stream_buf[7:total_len - 1])
                            self._frame_q.put_nowait((flags, op, pl))
                            del self._stream_buf[:total_len]
                        else:
                            del self._stream_buf[:3]

                if has_f008:
                    await client.start_notify(VEEPOO_RX_UUID, on_vp_rx)
                await client.start_notify(JL_RX_UUID, on_ae_rx)

                # Step 1: Perform full pure-Python JieLi RcspAuth
                if not await self._perform_rcsp_auth(client):
                    return {"ok": False, "transport": "pc_rcsp", "stage": "RCSP_AUTH", "error": "JieLi RcspAuth handshake timed out", "trace": self.trace}

                # Step 2: Query External Flash Geometry (0xD6) & Scan Dial Slots (0x1A)
                st_d6, d6 = await self._rcsp_cmd(client, 0xD6)
                if st_d6 != 0 or len(d6) < 18:
                    return {"ok": False, "transport": "pc_rcsp", "stage": "EXT_FLASH_MSG", "error": f"0xD6 failed st={st_d6}", "trace": self.trace}
                flash_sz, fat_sz, fs_sys, sys_st, watch_ver, blk_sz, clus, mv_len = struct.unpack(">IIBBHHHH", d6[:18])
                match_vers = d6[18:18 + mv_len].decode("utf-8", errors="replace")
                rest = d6[18 + mv_len:]
                recv_mtu, scr_w, scr_h = struct.unpack(">HHH", rest[:6]) if len(rest) >= 6 else (256, BIG_W, BIG_H)
                if scr_w <= 0 or scr_h <= 0:
                    scr_w, scr_h = BIG_W, BIG_H
                flash_info = {
                    "flashSize": flash_sz, "system": fs_sys, "sysStatus": sys_st,
                    "blockSize": blk_sz, "cluster": clus, "matchVersions": match_vers,
                    "receiveMtu": recv_mtu, "screen": f"{scr_w}x{scr_h}",
                }
                self._log(f"0xD6 Geometry: {json.dumps(flash_info)}")
                if fs_sys != 1:
                    return {
                        "ok": False, "transport": "pc_rcsp", "stage": "FATFS_RAW_REQUIRED",
                        "flash_msg": flash_info,
                        "error": f"Watch reports system={fs_sys} (raw FatFsWrite required rather than RcspWatch system=1)",
                        "trace": self.trace,
                    }

                _, cur_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x00")
                cur_watch = cur_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(cur_pl) > 1 else ""
                pic_dial_path = None
                service_dial_path = None
                system_dial_count = 0
                slot_paths = [f"/WATCH{i:03d}" for i in range(8)]
                if cur_watch and cur_watch not in slot_paths:
                    slot_paths.append(cur_watch)
                occupied_slots = set()
                for sp in slot_paths:
                    try:
                        st_v, vpl = await self._rcsp_cmd(client, 0x1A, b"\x03\x03" + sp.encode("ascii"), timeout=1.5)
                        if st_v == 0 and len(vpl) >= 2 and vpl[0] == 0:
                            uuid_txt = vpl[1:].decode("utf-8", errors="replace").strip("\x00 ")
                            occupied_slots.add(sp)
                            self._log(f"  Slot {sp}: {uuid_txt}")
                            if "00000000-0000-0000-0000-000000000000" in uuid_txt:
                                system_dial_count += 1
                            elif "11111111-1111-1111-1111-111111111111" in uuid_txt:
                                pic_dial_path = sp
                            elif "22222222-2222-2222-2222-222222222222" in uuid_txt:
                                service_dial_path = sp
                    except TimeoutError:
                        continue
                if system_dial_count == 0:
                    system_dial_count = 5

                if mode == "probe":
                    return {
                        "ok": True, "stage": "PROBE", "transport": "pc_rcsp",
                        "device": f"{chosen.name} ({chosen.address})",
                        "flash_msg": flash_info, "cur_watch": cur_watch,
                        "pic_dial_path": pic_dial_path, "service_dial_path": service_dial_path,
                        "system_dial_count": system_dial_count,
                        "trace": self.trace,
                    }

                if mode == "upload_custom":
                    manifest = _load_manifest()
                    entry = next((m for m in manifest if m.get("id") == dial_name), None)
                    src_big = big_png_path or (os.path.join(CUSTOM_DIR, entry["big_file"]) if entry else os.path.join(CUSTOM_DIR, f"{dial_name}_bgp_w001.png"))
                    if not os.path.exists(src_big):
                        return {"ok": False, "transport": "pc_rcsp", "stage": "FILE", "error": f"Custom dial image not found: {src_big}", "trace": self.trace}
                    sw, sh, srgba = decode_png_rgba(open(src_big, "rb").read())
                    big_rgba = resize_rgba(sw, sh, srgba, scr_w, scr_h)
                    tw, th = (THUMB_W, THUMB_H) if (scr_w, scr_h) == (BIG_W, BIG_H) else (max(64, int(scr_w * 0.70) & ~1), max(64, int(scr_h * 0.70) & ~1))
                    small_rgba = resize_rgba(scr_w, scr_h, big_rgba, tw, th)

                    res_small = encode_br28_bmp_to_res(small_rgba, tw, th)
                    res_big = encode_br28_bmp_to_res(big_rgba, scr_w, scr_h)
                    self._log(f"Encoded br28_bmp_to_res: BGP_W000({tw}x{th})={len(res_small)} B, BGP_W001({scr_w}x{scr_h})={len(res_big)} B")

                    if pic_dial_path:
                        st_sw, sw_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x01" + pic_dial_path.encode("ascii"))
                        self._log(f"Switch active face to photo slot {pic_dial_path}: st={st_sw} data={sw_pl.hex(' ')}")

                    await self._rcsp_transfer_file(client, "BGP_W000", res_small)
                    st_e0, pl_e0 = await self._rcsp_cmd(client, 0x1A, b"\x03\x04/BGP_W000")
                    self._log(f"Enable /BGP_W000 st={st_e0} data={pl_e0.hex(' ')}")
                    await asyncio.sleep(0.2)

                    await self._rcsp_transfer_file(client, "BGP_W001", res_big)
                    await asyncio.sleep(0.15)
                    st_e1, pl_e1 = await self._rcsp_cmd(client, 0x1A, b"\x03\x04/BGP_W001")
                    self._log(f"Enable /BGP_W001 st={st_e1} data={pl_e1.hex(' ')}")

                    if pic_dial_path:
                        await asyncio.sleep(0.2)
                        st_sw2, sw_pl2 = await self._rcsp_cmd(client, 0x1A, b"\x03\x01" + pic_dial_path.encode("ascii"))
                        self._log(f"Post-enable switch {pic_dial_path}: st={st_sw2} data={sw_pl2.hex(' ')}")
                        _, post_cur_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x00")
                        post_cur = post_cur_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(post_cur_pl) > 1 else ""
                        _, bg_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x05" + pic_dial_path.encode("ascii"))
                        bg_info = bg_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(bg_pl) > 1 else bg_pl.hex(" ")
                        self._log(f"Verify post-flash: cur_watch={post_cur!r}, custom_bg={bg_info!r}")

                    if has_f008:
                        eff_cfg = widget_cfg or (entry.get("widget_cfg") if entry else None) or {"time_pos": 1, "up_widget": 0, "down_widget": 0, "color_rgb888": 0xFFFFFF}
                        layout_pkt = build_veepoo_custom_ui_cmd(
                            time_pos=eff_cfg.get("time_pos", 1),
                            up_widget=eff_cfg.get("up_widget", 0),
                            down_widget=eff_cfg.get("down_widget", 0),
                            color_rgb888=eff_cfg.get("color_rgb888", 0xFFFFFF),
                            is_default=False,
                        )
                        await client.write_gatt_char(VEEPOO_TX_UUID, layout_pkt, response=False)
                        self._log(f"F008 TX 0x50 setCustomWacthUi: {layout_pkt.hex(' ')}")
                        await asyncio.sleep(0.15)
                        c7_set = bytes([0xC7, 0x01, system_dial_count & 0xFF, 0x02]) + bytes(16)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_set, response=False)
                        self._log(f"F008 TX 0xC7 settingScreenStyle(CUSTOM slot={system_dial_count}): {c7_set.hex(' ')}")
                        await asyncio.sleep(0.25)
                        c7_read = bytes([0xC7, 0x02]) + bytes(18)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_read, response=False)
                        self._log("F008 TX 0xC7 0x02 readScreenStyle")

                    return {
                        "ok": True, "stage": "FLASHED", "transport": "pc_rcsp",
                        "device": f"{chosen.name} ({chosen.address})",
                        "dial_id": dial_name, "pic_dial_path": pic_dial_path,
                        "screen": f"{scr_w}x{scr_h}", "bgp_w000_bytes": len(res_small), "bgp_w001_bytes": len(res_big),
                        "trace": self.trace,
                    }

                if mode in ("upload_cloud", "upload_custom_watch"):
                    if mode == "upload_custom_watch":
                        manifest = _load_manifest()
                        entry = next((m for m in manifest if m.get("id") == dial_name), None)
                        src_big = big_png_path or (os.path.join(CUSTOM_DIR, entry["big_file"]) if entry else os.path.join(CUSTOM_DIR, f"{dial_name}_bgp_w001.png"))
                        if not os.path.exists(src_big):
                            return {"ok": False, "transport": "pc_rcsp", "stage": "FILE", "error": f"Custom dial image not found: {src_big}", "trace": self.trace}
                        sw, sh, srgba = decode_png_rgba(open(src_big, "rb").read())
                        big_rgba = resize_rgba(sw, sh, srgba, scr_w, scr_h)
                        tw, th = (THUMB_W, THUMB_H) if (scr_w, scr_h) == (BIG_W, BIG_H) else (max(64, int(scr_w * 0.70) & ~1), max(64, int(scr_h * 0.70) & ~1))
                        small_rgba = resize_rgba(scr_w, scr_h, big_rgba, tw, th)
                        eff_layout = (entry.get("layout_mode") if entry else None) or "bfm1_digital"
                        watch_bytes = build_bfm_watch_binary(big_rgba, small_rgba, scr_w, scr_h, layout_mode=eff_layout)
                        remote_name = "WATCH129"
                        self._log(f"Compiled Slot 6 /WATCH129 ({eff_layout}, {len(watch_bytes)} B)")
                    else:
                        watch_path = os.path.join(CLOUD_DIR, f"{dial_name}.watch")
                        if not os.path.exists(watch_path):
                            dl_info = ensure_cloud_dial_downloaded(dial_name)
                            watch_path = dl_info["watch_path"] if isinstance(dl_info, dict) else dl_info
                        watch_bytes = open(watch_path, "rb").read()
                        if service_dial_path:
                            fallback_name = os.path.basename(service_dial_path).upper()
                        else:
                            free_idx = next((i for i in range(6, 100) if f"/WATCH{i:03d}" not in occupied_slots), 9)
                            fallback_name = f"WATCH{free_idx:03d}"
                        remote_name = extract_watch_container_stem(watch_bytes, fallback=fallback_name)
                    await self._rcsp_transfer_file(client, remote_name, watch_bytes)
                    await asyncio.sleep(0.2)
                    st_act, act_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x01/" + remote_name.encode("ascii"))
                    self._log(f"Activated /{remote_name}: st={st_act} data={act_pl.hex(' ')}")
                    _, post_cur_pl = await self._rcsp_cmd(client, 0x1A, b"\x03\x00")
                    post_cur = post_cur_pl[1:].decode("utf-8", errors="replace").strip("\x00 ") if len(post_cur_pl) > 1 else ""
                    self._log(f"Verify post-flash cur_watch={post_cur!r}")
                    if has_f008:
                        srv_slot = (system_dial_count + 1) & 0xFF
                        c7_set = bytes([0xC7, 0x01, srv_slot, 0x01]) + bytes(16)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_set, response=False)
                        self._log(f"F008 TX 0xC7 settingScreenStyle(SERVER slot={srv_slot}): {c7_set.hex(' ')}")
                        await asyncio.sleep(0.25)
                        c7_read = bytes([0xC7, 0x02]) + bytes(18)
                        await client.write_gatt_char(VEEPOO_TX_UUID, c7_read, response=False)
                        self._log("F008 TX 0xC7 0x02 readScreenStyle")
                    return {
                        "ok": True, "stage": "FLASHED", "transport": "pc_rcsp",
                        "device": f"{chosen.name} ({chosen.address})",
                        "dial_id": dial_name, "remote_path": f"/{remote_name}", "bytes": len(watch_bytes),
                        "trace": self.trace,
                    }

                return {"ok": False, "transport": "pc_rcsp", "error": f"Unknown mode={mode}", "trace": self.trace}
        except Exception as e:
            self._log(f"BLE Upload Error: {e}")
            return {"ok": False, "transport": "pc_rcsp", "error": str(e), "trace": self.trace}
