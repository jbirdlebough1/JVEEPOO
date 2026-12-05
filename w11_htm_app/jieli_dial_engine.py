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
            return json.load(open(MANIFEST_PATH, "r", encoding="utf-8"))
        except Exception:
            return []
    return []


def _save_manifest(items):
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def save_custom_dial(title, big_png_b64, thumb_png_b64=None, widget_cfg=None, glucose_mgdl=None, user_uid="USR-9482-01"):
    """Save a custom 240x284 watch face + 172x200 thumbnail into unlimited server library."""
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

    slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in (title or "dial")).strip("_") or "dial"
    dial_id = f"{slug}_{int(time.time())}"
    big_fn = f"{dial_id}_bgp_w001.png"
    thumb_fn = f"{dial_id}_bgp_w000.png"
    rgb_fn = f"{dial_id}_bgp_w001.rgb565"

    with open(os.path.join(CUSTOM_DIR, big_fn), "wb") as f:
        f.write(big_png)
    with open(os.path.join(THUMB_DIR, thumb_fn), "wb") as f:
        f.write(thumb_png)
    with open(os.path.join(JL_OUT_DIR, rgb_fn), "wb") as f:
        f.write(encode_rgb565_le(big_rgba))

    entry = {
        "id": dial_id,
        "title": title or dial_id,
        "user_uid": user_uid,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "big_file": big_fn,
        "thumb_file": thumb_fn,
        "rgb565_file": rgb_fn,
        "big_size": len(big_png),
        "thumb_size": len(thumb_png),
        "widget_cfg": widget_cfg or {"time_pos": 1, "up_widget": 5, "down_widget": 3, "color_rgb888": 0x38BDF8},
        "glucose_mgdl": glucose_mgdl,
        "shape": 50,
        "resolution": "240x284",
        "thumb_resolution": "172x200",
    }
    items = _load_manifest()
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
# Path 1A: Veepoo 0x50 Layout Builder + PC Bleak JieLi RCSP Protocol Tester
# ---------------------------------------------------------------------------
def build_veepoo_custom_ui_cmd(time_pos=1, up_widget=5, down_widget=3, color_rgb888=0x38BDF8, is_default=False):
    """Build Veepoo vp_dc.java 0x50 0x03 0x02 20-byte custom widget layout command."""
    cmd = bytearray(20)
    cmd[0] = 0x50
    cmd[1] = 0x03
    cmd[2] = 0x02
    cmd[3] = ((1 if is_default else 0) << 5) | (int(time_pos) & 0x1F)
    cmd[4] = ((int(up_widget) & 0x0F) << 4) | (int(down_widget) & 0x0F)
    cmd[5] = (int(color_rgb888) >> 16) & 0xFF
    cmd[6] = (int(color_rgb888) >> 8) & 0xFF
    cmd[7] = int(color_rgb888) & 0xFF
    return bytes(cmd)


def pack_rcsp_packet(opcode, param_data=b"", sn=1, is_cmd=True, has_resp=True):
    """Pack JieLi RCSP frame per ParseHelper.packSendBasePacket: FE DC BA [flags] [op] [len_be16] [sn] [params] EF."""
    flags = (0x80 if is_cmd else 0x00) | (0x40 if has_resp else 0x00)
    body = bytes([sn & 0xFF]) + (param_data or b"")
    header = struct.pack(">3sBBH", b"\xFE\xDC\xBA", flags, opcode & 0xFF, len(body))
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
    """Path 1A: Direct PC-to-5010 Bleak JieLi RCSP (AE00) + Veepoo F008 Dial Uploader & Empirical Tester."""

    def __init__(self, target_mac=None, target_name="vee"):
        self.target_mac = (target_mac or "").upper()
        self.target_name = (target_name or "vee").lower()
        self.trace = []
        self.ae_rx_chunks = []
        self.vp_rx_packets = []

    def _log(self, msg):
        ts = time.strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        self.trace.append(line)
        print(f"[JieLi-1A] {line}")

    async def probe_and_test_upload(self, mode="probe", dial_name=None, big_png_path=None, thumb_png_path=None, widget_cfg=None):
        """Run Path 1A BLE test on real watch:
        mode='probe': Auth F008 + read 0x50 + test JieLi RCSP (0xD6 / 0x02 / 0x1A) on AE01/AE02.
        mode='upload_custom': Apply Veepoo 0x50 0x03 0x02 layout + probe RCSP FatFS write readiness.
        mode='upload_cloud': Download Shape-50 .watch + probe RCSP FatFS write readiness.
        """
        if not BLEAK_OK:
            return {"ok": False, "transport": "pc_rcsp", "error": "Bleak not installed", "trace": self.trace}

        self._log(f"Scanning BLE for target mac={self.target_mac or 'ANY'} name={self.target_name}...")
        devices = await BleakScanner.discover(timeout=5.0, return_adv=True)
        chosen = None
        for dev, adv in devices.values():
            dname = (dev.name or "").lower()
            dmac = (dev.address or "").upper()
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            mfg = adv.manufacturer_data or {}
            is_vp = (
                (self.target_mac and dmac == self.target_mac)
                or (self.target_name in dname)
                or any(k in dname for k in ("vee", "fitaos", "h8", "vx01", "vx001"))
                or any("f0080001" in u or "fee7" in u or "ae00" in u for u in uuids)
                or (63736 in mfg)
            )
            if is_vp:
                chosen = dev
                break

        if not chosen:
            return {
                "ok": False,
                "transport": "pc_rcsp",
                "stage": "SCAN",
                "error": "No Veepoo/JieLi watch found in BLE scan (ensure watch is powered on and disconnected from phone/Beta).",
                "trace": self.trace,
            }

        self._log(f"Found watch: {chosen.name} ({chosen.address})")
        try:
            async with BleakClient(chosen.address, timeout=14.0) as client:
                svc_map = {}
                for svc in client.services:
                    svc_map[svc.uuid.lower()] = [c.uuid.lower() for c in svc.characteristics]
                has_ae00 = JL_SVC_UUID in svc_map
                has_f008 = VEEPOO_SVC_UUID in svc_map
                self._log(f"Services discovered ({len(svc_map)}): has_AE00={has_ae00}, has_F008={has_f008}")

                def on_vp_rx(_sender, data):
                    self.vp_rx_packets.append(bytes(data))
                    self._log(f"RX F0080002: {bytes(data).hex(' ')}")

                def on_ae_rx(_sender, data):
                    self.ae_rx_chunks.append(bytes(data))
                    self._log(f"RX AE02: {bytes(data).hex(' ')}")

                if has_f008:
                    await client.start_notify(VEEPOO_RX_UUID, on_vp_rx)
                if has_ae00:
                    await client.start_notify(JL_RX_UUID, on_ae_rx)

                # Step 1: Veepoo 0xA1 Auth + 0x50 0x02 0x01 / 0x02 partition query
                if has_f008:
                    now = time.localtime()
                    a1_cmd = bytearray(20)
                    a1_cmd[0] = 0xA1
                    a1_cmd[4], a1_cmd[5] = (now.tm_year >> 8) & 0xFF, now.tm_year & 0xFF
                    a1_cmd[6], a1_cmd[7] = now.tm_mon, now.tm_mday
                    a1_cmd[8], a1_cmd[9], a1_cmd[10] = now.tm_hour, now.tm_min, now.tm_sec
                    a1_cmd[12] = 0x01
                    a1_cmd[13] = 0xE0
                    await client.write_gatt_char(VEEPOO_TX_UUID, bytes(a1_cmd), response=False)
                    await asyncio.sleep(0.4)
                    for ui_kind in (0x01, 0x02):
                        q50 = bytes([0x50, 0x02, ui_kind] + [0] * 17)
                        await client.write_gatt_char(VEEPOO_TX_UUID, q50, response=False)
                        await asyncio.sleep(0.35)

                # Step 2: JieLi RCSP probes on AE01/AE02
                rcsp_auth_required = False
                if has_ae00:
                    # CMD_GET_TARGET_FEATURE_MAP (0x02) & CMD_GET_EXTERNAL_FLASH_MSG (0xD6)
                    for label, pkt in [
                        ("RCSP_CMD_TARGET_FEATURE (0x02)", pack_rcsp_packet(0x02, b"\xff\xff\xff\xff", sn=1)),
                        ("RCSP_CMD_EXT_FLASH_MSG (0xD6)", pack_rcsp_packet(0xD6, b"", sn=2)),
                        ("RCSP_CMD_CUR_WATCH (0x1A op=3 flag=0)", pack_rcsp_packet(0x1A, b"\x03\x00", sn=3)),
                    ]:
                        self._log(f"TX AE01 {label}: {pkt.hex(' ')}")
                        await client.write_gatt_char(JL_TX_UUID, pkt, response=False)
                        await asyncio.sleep(0.6)

                    if not self.ae_rx_chunks:
                        rcsp_auth_required = True
                        self._log("DIAGNOSIS: 0000AE02 returned 0 bytes to unauthenticated RCSP frames — 5010 enforces JieLi libjl_auth.so RcspAuth challenge/response before RCSP/FatFS commands!")

                # Step 3: If custom layout requested, test Veepoo 0x50 0x03 0x02 widget layout
                if mode == "upload_custom" and has_f008 and widget_cfg:
                    layout_pkt = build_veepoo_custom_ui_cmd(
                        time_pos=widget_cfg.get("time_pos", 1),
                        up_widget=widget_cfg.get("up_widget", 5),
                        down_widget=widget_cfg.get("down_widget", 3),
                        color_rgb888=widget_cfg.get("color_rgb888", 0x38BDF8),
                    )
                    self._log(f"TX F0080003 Veepoo Custom UI Layout (0x50 0x03 0x02): {layout_pkt.hex(' ')}")
                    await client.write_gatt_char(VEEPOO_TX_UUID, layout_pkt, response=False)
                    await asyncio.sleep(0.5)

                parsed_frames = parse_rcsp_frames(b"".join(self.ae_rx_chunks))
                return {
                    "ok": len(self.ae_rx_chunks) > 0,
                    "transport": "pc_rcsp",
                    "device": f"{chosen.name} ({chosen.address})",
                    "has_ae00": has_ae00,
                    "has_f008": has_f008,
                    "vp_rx_count": len(self.vp_rx_packets),
                    "ae_rx_count": len(self.ae_rx_chunks),
                    "parsed_rcsp_frames": parsed_frames,
                    "rcsp_auth_required": rcsp_auth_required,
                    "recommendation": (
                        "5010 enforces proprietary JieLi libjl_auth.so + libjl_fatfs.so JNI binary auth/FatFS on AE00. Use Path 1B (BFM-Cell-Charlie.apk OEM AAR bridge) for full bgp_w000/bgp_w001 & .watch flashing!"
                        if rcsp_auth_required else
                        "AE02 RCSP channel responded! Ready for PC FatFS streaming."
                    ),
                    "trace": self.trace,
                }
        except Exception as e:
            self._log(f"BLE Error: {e}")
            return {"ok": False, "transport": "pc_rcsp", "error": str(e), "trace": self.trace}
