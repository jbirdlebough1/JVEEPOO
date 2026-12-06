"""Part 4: Inline SVG Vector Diagrams (16 diagrams) & Appendices A-D (Step-by-Step BFM1 Build, Live ROM Hex Tables, Opcodes/Code, BFM2/BFM3 Geometry)."""


def get_svg_diagrams() -> dict:
    """Return 16 crisp, zero-box-art inline SVG vector diagrams for HTML/PDF print rendering."""
    style_common = "font-family='Segoe UI, Consolas, sans-serif'"
    def _wrap(title: str, w: int, h: int, body: str) -> str:
        return (
            f"<figure class='svg-figure'>"
            f"<svg viewBox='0 0 {w} {h}' width='100%' style='max-width:{w}px;height:auto;background:#f8fafc;border:1.5px solid #cbd5e1;border-radius:8px;' {style_common}>"
            f"<rect x='0' y='0' width='{w}' height='30' fill='#0f172a'/>"
            f"<text x='14' y='20' fill='#38bdf8' font-size='12' font-weight='800'>{title}</text>"
            f"{body}</svg>"
            f"<figcaption>{title}</figcaption></figure>"
        )

    svgs = {}
    svgs["diagram_01_system_architecture"] = _wrap(
        "Figure 1.1: BFM Biometric Function Monitor End-to-End Dual-Plane Watchface Architecture", 760, 260,
        """
        <rect x='20' y='50' width='175' height='80' rx='8' fill='#0c4a6e' stroke='#0284c7' stroke-width='2'/>
        <text x='107' y='78' text-anchor='middle' fill='#ffffff' font-size='12' font-weight='800'>BFM Browser Console</text>
        <text x='107' y='96' text-anchor='middle' fill='#bae6fd' font-size='10'>index.html (:8999)</text>
        <text x='107' y='112' text-anchor='middle' fill='#bae6fd' font-size='10'>WebBLE + Canvas Composer</text>

        <rect x='20' y='155' width='175' height='80' rx='8' fill='#1e293b' stroke='#475569' stroke-width='2'/>
        <text x='107' y='182' text-anchor='middle' fill='#ffffff' font-size='12' font-weight='800'>Python Dial Compiler</text>
        <text x='107' y='200' text-anchor='middle' fill='#cbd5e1' font-size='10'>jieli_dial_engine.py</text>
        <text x='107' y='216' text-anchor='middle' fill='#cbd5e1' font-size='10'>WATCH129 + RU30 + Bleak</text>

        <rect x='270' y='50' width='200' height='75' rx='8' fill='#eff6ff' stroke='#2563eb' stroke-width='2'/>
        <text x='370' y='76' text-anchor='middle' fill='#1e3a8a' font-size='12' font-weight='800'>Veepoo Service (F008)</text>
        <text x='370' y='94' text-anchor='middle' fill='#334155' font-size='10'>0xC7 Screen Style / Slot ID</text>
        <text x='370' y='110' text-anchor='middle' fill='#334155' font-size='10'>0x50 Photo Widgets / 0xB8 Time</text>

        <rect x='270' y='155' width='200' height='80' rx='8' fill='#ecfeff' stroke='#0891b2' stroke-width='2'/>
        <text x='370' y='182' text-anchor='middle' fill='#164e63' font-size='12' font-weight='800'>JieLi RCSP (0000AE00)</text>
        <text x='370' y='200' text-anchor='middle' fill='#334155' font-size='10'>RcspAuth SAFER+ E1</text>
        <text x='370' y='216' text-anchor='middle' fill='#334155' font-size='10'>0x1B/0x1D Flash + 0x1A Activate</text>

        <rect x='545' y='65' width='190' height='155' rx='12' fill='#091428' stroke='#f59e0b' stroke-width='2.5'/>
        <text x='640' y='92' text-anchor='middle' fill='#facc15' font-size='13' font-weight='900'>VEE Model 5010</text>
        <text x='640' y='110' text-anchor='middle' fill='#94a3b8' font-size='10'>240x284 BR28 W002</text>
        <rect x='565' y='125' width='150' height='32' rx='5' fill='#0f172a' stroke='#38bdf8'/>
        <text x='640' y='145' text-anchor='middle' fill='#38bdf8' font-size='10' font-weight='700'>Slot 5 (/WATCH000)</text>
        <rect x='565' y='168' width='150' height='32' rx='5' fill='#0f172a' stroke='#22c55e'/>
        <text x='640' y='188' text-anchor='middle' fill='#4ade80' font-size='10' font-weight='700'>Slot 6 (/WATCH129)</text>

        <line x1='195' y1='90' x2='268' y2='90' stroke='#2563eb' stroke-width='2.2'/>
        <line x1='195' y1='195' x2='268' y2='195' stroke='#0891b2' stroke-width='2.2'/>
        <line x1='470' y1='90' x2='543' y2='120' stroke='#2563eb' stroke-width='2.2'/>
        <line x1='470' y1='195' x2='543' y2='170' stroke='#0891b2' stroke-width='2.2'/>
        <line x1='107' y1='130' x2='107' y2='153' stroke='#64748b' stroke-width='1.8' stroke-dasharray='4 2'/>
        """
    )
    svgs["diagram_02_dual_gatt_split"] = _wrap(
        "Figure 1.2: Dual-GATT Characteristic Topology & Android Cell Quarantine", 760, 220,
        """
        <rect x='25' y='50' width='220' height='145' rx='8' fill='#ffffff' stroke='#0284c7' stroke-width='2'/>
        <text x='135' y='74' text-anchor='middle' fill='#0369a1' font-size='12' font-weight='800'>F0080001 (Veepoo Control)</text>
        <text x='40' y='100' fill='#334155' font-size='10'>TX: F0080003 (Write 20B)</text>
        <text x='40' y='120' fill='#334155' font-size='10'>RX: F0080002 (Notify 20B)</text>
        <text x='40' y='145' fill='#0f172a' font-size='10' font-weight='700'>0xC7 Style | 0x50 Photo UI</text>
        <text x='40' y='165' fill='#0f172a' font-size='10' font-weight='700'>0xB8 12/24h | 0xA1/0xA7 Info</text>

        <rect x='270' y='50' width='220' height='145' rx='8' fill='#ffffff' stroke='#0d9488' stroke-width='2'/>
        <text x='380' y='74' text-anchor='middle' fill='#0f766e' font-size='12' font-weight='800'>0000AE00 (JieLi RCSP)</text>
        <text x='285' y='100' fill='#334155' font-size='10'>TX: 0000AE01 (WriteNoResp 512B)</text>
        <text x='285' y='120' fill='#334155' font-size='10'>RX: 0000AE02 (Notify Stream)</text>
        <text x='285' y='145' fill='#0f172a' font-size='10' font-weight='700'>RcspAuth | 0xD6 | 0x0C Browse</text>
        <text x='285' y='165' fill='#0f172a' font-size='10' font-weight='700'>0x1B/0x1D Write | 0x24 Read</text>

        <rect x='515' y='50' width='220' height='145' rx='8' fill='#fef2f2' stroke='#dc2626' stroke-width='2'/>
        <text x='625' y='74' text-anchor='middle' fill='#991b1b' font-size='12' font-weight='800'>BFM-Cell.apk (Quarantined)</text>
        <text x='530' y='102' fill='#7f1d1d' font-size='10' font-weight='700'>0 BLUETOOTH Permissions</text>
        <text x='530' y='122' fill='#7f1d1d' font-size='10' font-weight='700'>0 libjl_*.so Native Libraries</text>
        <text x='530' y='147' fill='#334155' font-size='10'>HTTP /cell_queue Rejected (404)</text>
        <text x='530' y='167' fill='#334155' font-size='10'>Pure Telemetry Collector Only</text>
        """
    )
    svgs["diagram_03_flash_map"] = _wrap(
        "Figure 1.3: VEE 8 MB External SPI NOR Flash Layout (4 KB Cluster Map)", 760, 210,
        """
        <rect x='20' y='55' width='165' height='75' fill='#1e293b' stroke='#475569'/>
        <text x='102' y='82' text-anchor='middle' fill='#ffffff' font-size='11' font-weight='800'>KONE (c.2)</text>
        <text x='102' y='100' text-anchor='middle' fill='#cbd5e1' font-size='10'>4,058,592 B</text>
        <text x='102' y='116' text-anchor='middle' fill='#38bdf8' font-size='9'>0x1BEA</text>

        <rect x='190' y='55' width='70' height='75' fill='#334155' stroke='#475569'/>
        <text x='225' y='82' text-anchor='middle' fill='#ffffff' font-size='10' font-weight='800'>SIDEBAR</text>
        <text x='225' y='100' text-anchor='middle' fill='#cbd5e1' font-size='9'>250 KB</text>

        <rect x='265' y='55' width='185' height='75' fill='#0369a1' stroke='#0284c7'/>
        <text x='357' y='80' text-anchor='middle' fill='#ffffff' font-size='11' font-weight='800'>5 Factory Dials (0000-...)</text>
        <text x='357' y='98' text-anchor='middle' fill='#e0f2fe' font-size='9.5'>WATCH308 / 012 / 337 / 189 / 187</text>
        <text x='357' y='115' text-anchor='middle' fill='#bae6fd' font-size='9'>Clusters 1055..1277</text>

        <rect x='455' y='55' width='75' height='75' fill='#0f766e' stroke='#14b8a6'/>
        <text x='492' y='80' text-anchor='middle' fill='#ffffff' font-size='10' font-weight='800'>WATCH000</text>
        <text x='492' y='98' text-anchor='middle' fill='#ccfbf1' font-size='9'>Slot 5</text>
        <text x='492' y='115' text-anchor='middle' fill='#99f6e4' font-size='9'>1111-...</text>

        <rect x='535' y='55' width='105' height='75' fill='#4338ca' stroke='#6366f1'/>
        <text x='587' y='80' text-anchor='middle' fill='#ffffff' font-size='10' font-weight='800'>FONT (c.1323)</text>
        <text x='587' y='98' text-anchor='middle' fill='#e0e7ff' font-size='9'>2,089,984 B</text>
        <text x='587' y='115' text-anchor='middle' fill='#c7d2fe' font-size='9'>0x6E4D</text>

        <rect x='645' y='55' width='95' height='75' fill='#15803d' stroke='#22c55e' stroke-width='2'/>
        <text x='692' y='80' text-anchor='middle' fill='#ffffff' font-size='10' font-weight='800'>DYNAMIC</text>
        <text x='692' y='98' text-anchor='middle' fill='#dcfce7' font-size='9'>BGP_W000/1 +</text>
        <text x='692' y='114' text-anchor='middle' fill='#bbf7d0' font-size='9'>WATCH129 (Sl.6)</text>

        <text x='20' y='162' fill='#0f172a' font-size='11' font-weight='700'>Cluster Size = 4,096 B (NOR 4 KB Erase Sector) | Factory ROM Faces Never Touched by Slot 5/6 Writes</text>
        """
    )
    svgs["diagram_04_slot_state_machine"] = _wrap(
        "Figure 2.1: Hardware Dial Carousel Slots (0-4 Factory vs Slot 5 Photo vs Slot 6 .watch)", 760, 230,
        """
        <rect x='20' y='55' width='215' height='145' rx='8' fill='#f1f5f9' stroke='#475569' stroke-width='2'/>
        <text x='127' y='78' text-anchor='middle' fill='#0f172a' font-size='12' font-weight='800'>SLOTS 0..4: FACTORY ROM</text>
        <text x='127' y='98' text-anchor='middle' fill='#475569' font-size='10'>UUID: 00000000-0000-...</text>
        <text x='127' y='118' text-anchor='middle' fill='#334155' font-size='10'>WATCH012, 187, 189, 308, 337</text>
        <text x='127' y='140' text-anchor='middle' fill='#334155' font-size='10'>F008: 0xC7 0x01 slot [0x00]</text>
        <rect x='45' y='158' width='165' height='26' rx='4' fill='#cbd5e1'/>
        <text x='127' y='175' text-anchor='middle' fill='#0f172a' font-size='10' font-weight='800'>IMMUTABLE / SAFE REVERT</text>

        <rect x='272' y='55' width='215' height='145' rx='8' fill='#eff6ff' stroke='#0284c7' stroke-width='2'/>
        <text x='379' y='78' text-anchor='middle' fill='#0369a1' font-size='12' font-weight='800'>SLOT 5: PHOTO (/WATCH000)</text>
        <text x='379' y='98' text-anchor='middle' fill='#0284c7' font-size='10'>UUID: 11111111-1111-...</text>
        <text x='379' y='118' text-anchor='middle' fill='#1e293b' font-size='10'>Writes /BGP_W000 + /BGP_W001</text>
        <text x='379' y='140' text-anchor='middle' fill='#1e293b' font-size='10'>F008: 0x50 + 0xC7 01 05 02</text>
        <rect x='297' y='158' width='165' height='26' rx='4' fill='#0284c7'/>
        <text x='379' y='175' text-anchor='middle' fill='#ffffff' font-size='10' font-weight='800'>HH:MM + 0x50 WIDGETS</text>

        <rect x='524' y='55' width='215' height='145' rx='8' fill='#fefce8' stroke='#ca8a04' stroke-width='2.5'/>
        <text x='631' y='78' text-anchor='middle' fill='#854d0e' font-size='12' font-weight='800'>SLOT 6: CUSTOM (/WATCH129)</text>
        <text x='631' y='98' text-anchor='middle' fill='#a16207' font-size='10'>UUID: 22222222-2222-...</text>
        <text x='631' y='118' text-anchor='middle' fill='#1e293b' font-size='10'>Writes 7-entry .watch (184 KB)</text>
        <text x='631' y='140' text-anchor='middle' fill='#1e293b' font-size='10'>F008: 0xC7 01 06 01 (SERVER)</text>
        <rect x='549' y='158' width='165' height='26' rx='4' fill='#ca8a04'/>
        <text x='631' y='175' text-anchor='middle' fill='#ffffff' font-size='10' font-weight='800'>HH:MM:SS + HANDS + PODS</text>
        """
    )
    svgs["diagram_05_rcsp_frame"] = _wrap(
        "Figure 3.1: JieLi RCSP Wire Packet Anatomy (FE DC BA ... EF)", 760, 175,
        """
        <rect x='20' y='55' width='120' height='65' fill='#0f172a' stroke='#38bdf8'/>
        <text x='80' y='82' text-anchor='middle' fill='#facc15' font-size='12' font-weight='800'>FE DC BA</text>
        <text x='80' y='102' text-anchor='middle' fill='#cbd5e1' font-size='10'>Magic [0..2]</text>
        <rect x='145' y='55' width='90' height='65' fill='#1e293b' stroke='#38bdf8'/>
        <text x='190' y='82' text-anchor='middle' fill='#ffffff' font-size='12' font-weight='800'>Flags [3]</text>
        <text x='190' y='102' text-anchor='middle' fill='#cbd5e1' font-size='10'>0xC0 / 0x80</text>
        <rect x='240' y='55' width='95' height='65' fill='#1e3a8a' stroke='#38bdf8'/>
        <text x='287' y='82' text-anchor='middle' fill='#ffffff' font-size='12' font-weight='800'>Opcode [4]</text>
        <text x='287' y='102' text-anchor='middle' fill='#bfdbfe' font-size='10'>e.g. 0x1A, 0x1D</text>
        <rect x='340' y='55' width='115' height='65' fill='#0f766e' stroke='#14b8a6'/>
        <text x='397' y='82' text-anchor='middle' fill='#ffffff' font-size='12' font-weight='800'>Len u16BE [5..6]</text>
        <text x='397' y='102' text-anchor='middle' fill='#ccfbf1' font-size='10'>1 + len(params)</text>
        <rect x='460' y='55' width='75' height='65' fill='#334155' stroke='#64748b'/>
        <text x='497' y='82' text-anchor='middle' fill='#ffffff' font-size='12' font-weight='800'>SN [7]</text>
        <text x='497' y='102' text-anchor='middle' fill='#cbd5e1' font-size='10'>1..255</text>
        <rect x='540' y='55' width='125' height='65' fill='#eff6ff' stroke='#0284c7'/>
        <text x='602' y='82' text-anchor='middle' fill='#0369a1' font-size='12' font-weight='800'>Params [8..N]</text>
        <text x='602' y='102' text-anchor='middle' fill='#334155' font-size='10'>Payload Bytes</text>
        <rect x='670' y='55' width='70' height='65' fill='#0f172a' stroke='#ef4444'/>
        <text x='705' y='82' text-anchor='middle' fill='#f87171' font-size='12' font-weight='800'>0xEF</text>
        <text x='705' y='102' text-anchor='middle' fill='#cbd5e1' font-size='10'>End Byte</text>
        <text x='20' y='148' fill='#334155' font-size='11' font-weight='700'>Total Frame Bytes = 8 + plen = 9 + len(params)</text>
        """
    )
    svgs["diagram_06_rcsp_auth_seq"] = _wrap(
        "Figure 3.2: RcspAuth Mutual SAFER+ E1 Handshake & Active Session Reuse", 760, 210,
        """
        <rect x='30' y='45' width='130' height='30' rx='5' fill='#0284c7'/><text x='95' y='64' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>HOST</text>
        <rect x='600' y='45' width='130' height='30' rx='5' fill='#0f172a'/><text x='665' y='64' text-anchor='middle' fill='#38bdf8' font-size='11' font-weight='800'>VEE WATCH</text>
        <line x1='95' y1='75' x2='95' y2='190' stroke='#94a3b8' stroke-width='2'/>
        <line x1='665' y1='75' x2='665' y2='190' stroke='#94a3b8' stroke-width='2'/>
        <line x1='95' y1='95' x2='660' y2='95' stroke='#0284c7' stroke-width='2'/><text x='380' y='90' text-anchor='middle' fill='#0f172a' font-size='10' font-weight='700'>1. Probe 0xD6 First (if active session -> Skip Auth immediately!)</text>
        <line x1='95' y1='120' x2='660' y2='120' stroke='#2563eb' stroke-width='2'/><text x='380' y='115' text-anchor='middle' fill='#1e3a8a' font-size='10' font-weight='700'>2. TX 0x00 + rand16 (Raw AE01 Challenge)</text>
        <line x1='665' y1='145' x2='100' y2='145' stroke='#0f766e' stroke-width='2'/><text x='380' y='140' text-anchor='middle' fill='#0f766e' font-size='10' font-weight='700'>3. RX 0x01 + E1(rand16) &amp; 0x00 + watch_rand16</text>
        <line x1='95' y1='170' x2='660' y2='170' stroke='#2563eb' stroke-width='2'/><text x='380' y='165' text-anchor='middle' fill='#1e3a8a' font-size='10' font-weight='700'>4. TX 0x01 + E1(watch_rand16) -> RX 0x02 "pass" (Auth Complete)</text>
        """
    )
    svgs["diagram_07_write_sequence"] = _wrap(
        "Figure 4.1: JieLi 0x1B Init + Watch-Pulled 4 KB Windowed 0x1D Write Flow (No InsertNewFileEnd on system=1)", 760, 215,
        """
        <rect x='20' y='50' width='135' height='55' rx='6' fill='#0369a1'/><text x='87' y='74' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>0x1B Start Transfer</text><text x='87' y='92' text-anchor='middle' fill='#e0f2fe' font-size='9.5'>Size + CRC16 + /WATCH129</text>
        <rect x='185' y='50' width='140' height='55' rx='6' fill='#0f766e'/><text x='255' y='74' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>Watch Pulls 0x1D</text><text x='255' y='92' text-anchor='middle' fill='#ccfbf1' font-size='9.5'>off=512, bufSz=4096</text>
        <rect x='355' y='50' width='135' height='55' rx='6' fill='#1d4ed8'/><text x='422' y='74' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>Tail Check 0x1D</text><text x='422' y='92' text-anchor='middle' fill='#dbeafe' font-size='9.5'>off=0, bufSz=512</text>
        <rect x='520' y='50' width='105' height='55' rx='6' fill='#0f172a'/><text x='572' y='74' text-anchor='middle' fill='#facc15' font-size='11' font-weight='800'>0x1A op=3,1</text><text x='572' y='92' text-anchor='middle' fill='#cbd5e1' font-size='9.5'>Activate /WATCH129</text>
        <rect x='645' y='50' width='95' height='55' rx='6' fill='#ca8a04'/><text x='692' y='74' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>F008 0xC7</text><text x='692' y='92' text-anchor='middle' fill='#fef9c3' font-size='9.5'>Slot 6 Persist</text>
        <line x1='155' y1='78' x2='183' y2='78' stroke='#334155' stroke-width='2'/>
        <line x1='325' y1='78' x2='353' y2='78' stroke='#334155' stroke-width='2'/>
        <line x1='490' y1='78' x2='518' y2='78' stroke='#334155' stroke-width='2'/>
        <line x1='625' y1='78' x2='643' y2='78' stroke='#334155' stroke-width='2'/>
        <rect x='20' y='130' width='720' height='60' rx='6' fill='#fef2f2' stroke='#ef4444'/>
        <text x='35' y='155' fill='#991b1b' font-size='11' font-weight='800'>CRITICAL HARDWARE RULE (WatchProgressHandler.java L110-114):</text>
        <text x='35' y='175' fill='#7f1d1d' font-size='10.5'>On system=1 (RcspWatch), NEVER transmit InsertNewFileEnd (0x1A op=2,0). Delete stale Slot 6 files via 0x1A(5,1)->0x21(1)->0x1F first.</text>
        """
    )
    svgs["diagram_08_watch_container"] = _wrap(
        "Figure 5.1: Seven-Entry JieLi .watch Resource Archive Byte Layout (16-Byte 0xFF Aligned)", 760, 200,
        """
        <rect x='20' y='50' width='224' height='80' fill='#0f172a' stroke='#38bdf8' stroke-width='2'/>
        <text x='132' y='78' text-anchor='middle' fill='#38bdf8' font-size='11' font-weight='800'>Directory Table (0x000..0x0DF)</text>
        <text x='132' y='96' text-anchor='middle' fill='#ffffff' font-size='10'>7 x 32 B = 224 Bytes</text>
        <text x='132' y='112' text-anchor='middle' fill='#facc15' font-size='9.5'>entry[0]='res' wraps [0x020..EOF]</text>

        <rect x='249' y='50' width='70' height='80' fill='#334155' stroke='#64748b'/><text x='284' y='88' text-anchor='middle' fill='#fff' font-size='10' font-weight='700'>idx</text><text x='284' y='105' text-anchor='middle' fill='#cbd5e1' font-size='9'>103 B</text>
        <rect x='324' y='50' width='80' height='80' fill='#0284c7' stroke='#0369a1'/><text x='364' y='88' text-anchor='middle' fill='#fff' font-size='10' font-weight='700'>.sty</text><text x='364' y='105' text-anchor='middle' fill='#e0f2fe' font-size='9'>2,088 B</text>
        <rect x='409' y='50' width='135' height='80' fill='#0f766e' stroke='#14b8a6'/><text x='476' y='88' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>.res (85 imgs)</text><text x='476' y='105' text-anchor='middle' fill='#ccfbf1' font-size='9'>~166 KB RU30</text>
        <rect x='549' y='50' width='50' height='80' fill='#475569' stroke='#64748b'/><text x='574' y='88' text-anchor='middle' fill='#fff' font-size='10' font-weight='700'>.str</text><text x='574' y='105' text-anchor='middle' fill='#cbd5e1' font-size='9'>28 B</text>
        <rect x='604' y='50' width='76' height='80' fill='#4338ca' stroke='#6366f1'/><text x='642' y='88' text-anchor='middle' fill='#fff' font-size='10' font-weight='700'>.view</text><text x='642' y='105' text-anchor='middle' fill='#e0e7ff' font-size='9'>172x200</text>
        <rect x='685' y='50' width='55' height='80' fill='#ca8a04' stroke='#a16207'/><text x='712' y='88' text-anchor='middle' fill='#fff' font-size='10' font-weight='700'>.json</text><text x='712' y='105' text-anchor='middle' fill='#fef9c3' font-size='9'>89 B</text>

        <text x='20' y='160' fill='#0f172a' font-size='10.5' font-weight='700'>Every subfile starts on exact 16-byte boundary (cursor &amp; 0x0F == 0) with 0xFF padding and per-entry head_crc + data_crc.</text>
        """
    )
    svgs["diagram_09_ru30_atlas"] = _wrap(
        "Figure 6.1: RU30 Atlas Binary Map & img[0] Swap Cascade Shift", 760, 200,
        """
        <rect x='20' y='48' width='140' height='65' fill='#0f172a' stroke='#38bdf8'/><text x='90' y='75' text-anchor='middle' fill='#facc15' font-size='11' font-weight='800'>RU30 Header</text><text x='90' y='95' text-anchor='middle' fill='#cbd5e1' font-size='9.5'>0x28: img_count=85</text>
        <rect x='165' y='48' width='175' height='65' fill='#1e3a8a' stroke='#3b82f6'/><text x='252' y='75' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>Table (85 x 20 B)</text><text x='252' y='95' text-anchor='middle' fill='#bfdbfe' font-size='9.5'>0x3C..0x6DF (hcrc+dcrc+doff)</text>
        <rect x='345' y='48' width='180' height='65' fill='#15803d' stroke='#22c55e'/><text x='435' y='75' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>NEW img[0] (240x284)</text><text x='435' y='95' text-anchor='middle' fill='#dcfce7' font-size='9.5'>fmt=0x24010000 (+delta B)</text>
        <rect x='530' y='48' width='210' height='65' fill='#0f766e' stroke='#14b8a6'/><text x='635' y='75' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>img[1..84] (Digits + Hands)</text><text x='635' y='95' text-anchor='middle' fill='#ccfbf1' font-size='9.5'>Each doff += delta; hcrc recomputed</text>
        <text x='20' y='145' fill='#0f172a' font-size='11' font-weight='700'>delta = len(new_bg_payload) - old_plen  --> Shift all 84 remaining sprite offsets in one pass + recompute head_crc!</text>
        """
    )
    svgs["diagram_10_sty_tree"] = _wrap(
        "Figure 7.1: WATCH337.sty Widget Hierarchy, 0..10000 CSS Scale & Hand Pivot Layout", 760, 220,
        """
        <rect x='20' y='48' width='135' height='145' rx='6' fill='#0f172a' stroke='#38bdf8' stroke-width='2'/>
        <text x='87' y='74' text-anchor='middle' fill='#facc15' font-size='11' font-weight='800'>watch/slow</text>
        <text x='87' y='92' text-anchor='middle' fill='#94a3b8' font-size='9.5'>@0x0084 (14 children)</text>
        <text x='87' y='112' text-anchor='middle' fill='#38bdf8' font-size='9.5'>css@0x0728</text>
        <text x='87' y='130' text-anchor='middle' fill='#cbd5e1' font-size='9.5'>(0,0,10000,10000)</text>
        <text x='87' y='155' text-anchor='middle' fill='#4ade80' font-size='9.5'>Draws img[0] BG</text>

        <rect x='180' y='48' width='180' height='70' rx='6' fill='#fef3c7' stroke='#d97706'/>
        <text x='270' y='70' text-anchor='middle' fill='#92400e' font-size='10.5' font-weight='800'>0x19/0x1A/0x1B Hands</text>
        <text x='270' y='88' text-anchor='middle' fill='#78350f' font-size='9.5'>Pivot cx,cy @ 0x00BC/D8/F4</text>
        <text x='270' y='104' text-anchor='middle' fill='#b45309' font-size='9'>BFM1: (1000,1000) | BFM2: (120,142)</text>

        <rect x='180' y='125' width='180' height='68' rx='6' fill='#eff6ff' stroke='#2563eb'/>
        <text x='270' y='147' text-anchor='middle' fill='#1e3a8a' font-size='10.5' font-weight='800'>0x0A rtc[0] + rtc[1]</text>
        <text x='270' y='164' text-anchor='middle' fill='#1e40af' font-size='9.5'>BFM1: 'h:m' + 's' (28x37)</text>
        <text x='270' y='180' text-anchor='middle' fill='#1d4ed8' font-size='9'>BFM2/3: 'h' + 'm' (12x18)</text>

        <rect x='385' y='48' width='175' height='70' rx='6' fill='#ecfdf5' stroke='#16a34a'/>
        <text x='472' y='70' text-anchor='middle' fill='#166534' font-size='10.5' font-weight='800'>0x0F heart + step</text>
        <text x='472' y='88' text-anchor='middle' fill='#15803d' font-size='9.5'>heart %03d | step %05d</text>
        <text x='472' y='104' text-anchor='middle' fill='#166534' font-size='9'>Active in BFM2/BFM3 Pods</text>

        <rect x='385' y='125' width='175' height='68' rx='6' fill='#f1f5f9' stroke='#64748b'/>
        <text x='472' y='147' text-anchor='middle' fill='#334155' font-size='10.5' font-weight='800'>Hidden Unused Widgets</text>
        <text x='472' y='164' text-anchor='middle' fill='#475569' font-size='9.5'>ble, ampm, cal, weather, week</text>
        <text x='472' y='180' text-anchor='middle' fill='#64748b' font-size='9'>CSS shifted to x=12000, y=12000</text>

        <rect x='580' y='48' width='160' height='145' rx='6' fill='#091c38' stroke='#0284c7'/>
        <text x='660' y='74' text-anchor='middle' fill='#38bdf8' font-size='11' font-weight='800'>Fixed-Point Scale</text>
        <text x='660' y='98' text-anchor='middle' fill='#fff' font-size='10'>css_x = px_x * 10000 / 240</text>
        <text x='660' y='118' text-anchor='middle' fill='#fff' font-size='10'>css_y = px_y * 10000 / 284</text>
        <text x='660' y='142' text-anchor='middle' fill='#facc15' font-size='10'>Clip Threshold:</text>
        <text x='660' y='160' text-anchor='middle' fill='#cbd5e1' font-size='10'>x >= 10000 -> Offscreen</text>
        """
    )
    svgs["diagram_11_bfm1_blueprint"] = _wrap(
        "Figure 11.1: BFM1 Clinical Digital Telemetry Blueprint (240x284 Pixel Grid)", 760, 260,
        """
        <rect x='40' y='45' width='168' height='199' rx='18' fill='#091428' stroke='#0284c7' stroke-width='2.5'/>
        <text x='86' y='88' text-anchor='middle' fill='#ffffff' font-size='22' font-weight='900'>16:12</text>
        <text x='132' y='88' text-anchor='middle' fill='#ffffff' font-size='22' font-weight='900'>:</text>
        <text x='166' y='88' text-anchor='middle' fill='#ffffff' font-size='22' font-weight='900'>45</text>
        <rect x='48' y='120' width='152' height='22' rx='3' fill='#0f172a' stroke='#334155'/>
        <text x='124' y='135' text-anchor='middle' fill='#38bdf8' font-size='10' font-weight='700'>[BAT] 89%  |  [BT] -62dB</text>
        <rect x='48' y='146' width='152' height='20' rx='3' fill='#0f172a' stroke='#64748b'/>
        <text x='124' y='160' text-anchor='middle' fill='#f8fafc' font-size='10' font-weight='800'>BP: 138/92 mmHg</text>
        <rect x='48' y='170' width='152' height='62' rx='4' fill='#0f172a' stroke='#38bdf8' stroke-width='1.5'/>
        <text x='60' y='188' fill='#ef4444' font-size='11' font-weight='900'>HR: 98 BPM</text>
        <text x='60' y='206' fill='#4ade80' font-size='11.5' font-weight='900'>GLU: 162 mg/dL</text>
        <text x='60' y='224' fill='#f59e0b' font-size='11' font-weight='900'>STEPS: 6,212</text>

        <rect x='240' y='50' width='495' height='190' rx='6' fill='#ffffff' stroke='#cbd5e1'/>
        <text x='260' y='75' fill='#0f172a' font-size='12' font-weight='800'>BFM1 Coordinate &amp; Layer Breakdown</text>
        <text x='260' y='98' fill='#334155' font-size='10.5'>y = 30..67 : Live firmware HH:MM (px 18,30,132,37) + ':' (px 156) + Live SS (px 166,30,58,37)</text>
        <text x='260' y='120' fill='#334155' font-size='10.5'>y = 116..146: Battery charge fill bar + BT rune + 4-bar RSSI signal indicator + dBm</text>
        <text x='260' y='142' fill='#334155' font-size='10.5'>y = 152..180: Optical Systolic/Diastolic BP clinical banner</text>
        <text x='260' y='164' fill='#334155' font-size='10.5'>y = 186..274: Vector Red Heart + HR BPM, Glucose mg/dL, Daily Pedometer Steps</text>
        <text x='260' y='190' fill='#0369a1' font-size='10.5' font-weight='800'>Analog Hands: Suppressed (CSS 12000,12000,0,0 &amp; pivots 1000,1000)</text>
        <text x='260' y='212' fill='#15803d' font-size='10.5' font-weight='800'>Target Slot: Slot 6 (/WATCH129, 184,656 B, W002)</text>
        """
    )
    svgs["diagram_12_bfm2_blueprint"] = _wrap(
        "Figure 11.2: BFM2 Unified Perimeter Glucose Ring Chronometer (Dark Clinical Blue)", 760, 260,
        """
        <rect x='40' y='45' width='168' height='199' rx='18' fill='#07152b' stroke='#1d4ed8' stroke-width='2.5'/>
        <circle cx='124' cy='144' r='74' fill='none' stroke='#facc15' stroke-width='8'/>
        <circle cx='188' cy='112' r='6' fill='#00e5ff' stroke='#fff' stroke-width='2'/>
        <rect x='84' y='78' width='80' height='26' rx='5' fill='#091c38' stroke='#38bdf8'/><text x='124' y='95' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>HH : MM</text>
        <circle cx='82' cy='144' r='22' fill='#091c38' stroke='#00e5ff'/><text x='82' y='148' text-anchor='middle' fill='#facc15' font-size='12' font-weight='900'>162</text>
        <circle cx='166' cy='144' r='22' fill='#091c38' stroke='#fb923c'/><text x='166' y='148' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>%03d</text>
        <rect x='84' y='182' width='80' height='25' rx='5' fill='#091c38' stroke='#38bdf8'/><text x='124' y='198' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>%05d</text>
        <line x1='124' y1='144' x2='152' y2='120' stroke='#ffe600' stroke-width='3'/>
        <line x1='124' y1='144' x2='124' y2='96' stroke='#ffffff' stroke-width='2.5'/>

        <rect x='240' y='50' width='495' height='190' rx='6' fill='#ffffff' stroke='#cbd5e1'/>
        <text x='260' y='75' fill='#0f172a' font-size='12' font-weight='800'>BFM2 Live Hardware + Clinical Overlay Mapping</text>
        <text x='260' y='98' fill='#334155' font-size='10.5'>Outer Ring: 330 deg arc (195..525 deg) around (120,142), Green 70-160 / Yellow 160-180 / Red &gt;180</text>
        <text x='260' y='120' fill='#334155' font-size='10.5'>12 o'clock Pod: Native firmware rtc 'h' (91,52) + ':' + 'm' (125,52) + Date subtitle</text>
        <text x='260' y='142' fill='#334155' font-size='10.5'>3 o'clock Pod: Native firmware heart (%03d) @ px(162, 134, 36, 18) on dark cutout</text>
        <text x='260' y='164' fill='#334155' font-size='10.5'>6 o'clock Pod: Native firmware step (%05d) @ px(90, 212, 60, 18) on dark cutout</text>
        <text x='260' y='186' fill='#334155' font-size='10.5'>9 o'clock Pod: Primary 25 pt calibrated Glucose readout + mg/dL / mmol/L toggle</text>
        <text x='260' y='212' fill='#15803d' font-size='10.5' font-weight='800'>Analog Hands: Active @ native pivot (120, 142)</text>
        """
    )
    svgs["diagram_13_bfm3_blueprint"] = _wrap(
        "Figure 11.3: BFM3 Inverted Daylight High-Contrast Chronometer (Inverse Polarity + Dark Glyph Cutouts)", 760, 230,
        """
        <rect x='40' y='45' width='168' height='165' rx='18' fill='#f8fafc' stroke='#0369a1' stroke-width='2.5'/>
        <circle cx='124' cy='128' r='64' fill='none' stroke='#facc15' stroke-width='8'/>
        <rect x='88' y='72' width='72' height='22' rx='5' fill='#091c38' stroke='#0369a1'/><text x='124' y='87' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>WHITE h:m</text>
        <circle cx='88' cy='128' r='20' fill='#fff' stroke='#0369a1' stroke-width='2'/><text x='88' y='132' text-anchor='middle' fill='#b45309' font-size='12' font-weight='900'>162</text>
        <circle cx='160' cy='128' r='20' fill='#fff' stroke='#c2410c' stroke-width='2'/><rect x='145' y='121' width='30' height='13' rx='3' fill='#0f172a'/><text x='160' y='131' text-anchor='middle' fill='#fff' font-size='9'>BPM</text>
        <rect x='88' y='162' width='72' height='22' rx='5' fill='#fff' stroke='#0369a1'/><rect x='98' y='170' width='52' height='11' rx='3' fill='#0f172a'/><text x='124' y='178' text-anchor='middle' fill='#fff' font-size='8'>STEPS</text>

        <rect x='240' y='48' width='495' height='162' rx='6' fill='#ffffff' stroke='#cbd5e1'/>
        <text x='260' y='74' fill='#0f172a' font-size='12' font-weight='800'>Why Hybrid Dark Glyph Cutouts Work on BFM3</text>
        <text x='260' y='98' fill='#334155' font-size='10.5'>1. Dial bezel (#e2e8f0), pods (#ffffff), and background (#f8fafc) invert cleanly for sunlight reading.</text>
        <text x='260' y='120' fill='#334155' font-size='10.5'>2. Static glucose numeral switches from #facc15 -> #b45309 (5.0:1 WCAG AA contrast on white).</text>
        <text x='260' y='142' fill='#334155' font-size='10.5'>3. Firmware sprites (img 0x0E..0x17) are pre-baked white; #091c38 / #0f172a pills behind them preserve 15:1 legibility!</text>
        <text x='260' y='164' fill='#0369a1' font-size='10.5' font-weight='800'>4. Zero sprite recompilation required — shares identical 184,656 B bfm2_chrono binary pipeline!</text>
        """
    )
    svgs["diagram_14_webble_bleak_arb"] = _wrap(
        "Figure 12.1: Windows 11 BLE Radio Arbitration (WebBLE vs Python Bleak Fallback)", 760, 195,
        """
        <rect x='30' y='50' width='210' height='110' rx='8' fill='#eff6ff' stroke='#2563eb' stroke-width='2'/>
        <text x='135' y='75' text-anchor='middle' fill='#1e3a8a' font-size='11.5' font-weight='800'>Chrome WebBLE Connected?</text>
        <text x='135' y='98' text-anchor='middle' fill='#334155' font-size='10'>YES -> uploadCharlieDialViaWebBle</text>
        <text x='135' y='118' text-anchor='middle' fill='#334155' font-size='10'>3s /api/browser_active Heartbeat</text>
        <text x='135' y='138' text-anchor='middle' fill='#15803d' font-size='10' font-weight='700'>Zero Disconnect / 0 Radio Clashes</text>

        <rect x='275' y='50' width='210' height='110' rx='8' fill='#f8fafc' stroke='#475569' stroke-width='2'/>
        <text x='380' y='75' text-anchor='middle' fill='#0f172a' font-size='11.5' font-weight='800'>WebBLE Disconnected?</text>
        <text x='380' y='98' text-anchor='middle' fill='#334155' font-size='10'>NO -> PC Python Bleak</text>
        <text x='380' y='118' text-anchor='middle' fill='#334155' font-size='10'>POST /api/dials/upload</text>
        <text x='380' y='138' text-anchor='middle' fill='#0369a1' font-size='10' font-weight='700'>Identical RCSP + F008 Flow</text>

        <rect x='520' y='50' width='210' height='110' rx='8' fill='#ecfdf5' stroke='#16a34a' stroke-width='2'/>
        <text x='625' y='75' text-anchor='middle' fill='#166534' font-size='11.5' font-weight='800'>Telemetry Audit Trail</text>
        <text x='625' y='98' text-anchor='middle' fill='#334155' font-size='10'>POST /api/dials/log_result</text>
        <text x='625' y='118' text-anchor='middle' fill='#334155' font-size='10'>Writes dial_upload_tasks (SQLite)</text>
        <text x='625' y='138' text-anchor='middle' fill='#166534' font-size='10' font-weight='700'>MIL-SPEC Full Step Trace</text>
        """
    )
    svgs["diagram_15_verification_pipeline"] = _wrap(
        "Figure 13.1: Six-Sigma Multi-Layer CI Verification & Immutability Gate", 760, 190,
        """
        <rect x='20' y='50' width='135' height='100' rx='6' fill='#0f172a' stroke='#22c55e' stroke-width='2'/><text x='87' y='80' text-anchor='middle' fill='#4ade80' font-size='11' font-weight='800'>1. Beta SHA-256</text><text x='87' y='100' text-anchor='middle' fill='#cbd5e1' font-size='9.5'>108/108 Untouched</text>
        <rect x='168' y='50' width='135' height='100' rx='6' fill='#0369a1' stroke='#38bdf8' stroke-width='2'/><text x='235' y='80' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>2. py_compile</text><text x='235' y='100' text-anchor='middle' fill='#e0f2fe' font-size='9.5'>&amp; Zero Box-Art</text>
        <rect x='316' y='50' width='135' height='100' rx='6' fill='#0f766e' stroke='#14b8a6' stroke-width='2'/><text x='383' y='80' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>3. CRC-16 + RU30</text><text x='383' y='100' text-anchor='middle' fill='#ccfbf1' font-size='9.5'>7/7 &amp; 85/85 Valid</text>
        <rect x='464' y='50' width='135' height='100' rx='6' fill='#4338ca' stroke='#818cf8' stroke-width='2'/><text x='531' y='80' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>4. Playwright Chrome</text><text x='531' y='100' text-anchor='middle' fill='#e0e7ff' font-size='9.5'>0 Console/Page Err</text>
        <rect x='612' y='50' width='130' height='100' rx='6' fill='#ca8a04' stroke='#facc15' stroke-width='2'/><text x='677' y='80' text-anchor='middle' fill='#fff' font-size='11' font-weight='800'>5. Local Git + Logs</text><text x='677' y='100' text-anchor='middle' fill='#fef9c3' font-size='9.5'>charlie + .jsonl</text>
        """
    )
    svgs["diagram_16_bfm1_pipeline"] = _wrap(
        "Figure A.1: Appendix A End-to-End BFM1 Watchface Compilation & Flash Pipeline", 760, 185,
        """
        <rect x='20' y='50' width='112' height='95' rx='5' fill='#1e293b' stroke='#38bdf8'/><text x='76' y='80' text-anchor='middle' fill='#38bdf8' font-size='10' font-weight='800'>Step 1-2</text><text x='76' y='100' text-anchor='middle' fill='#fff' font-size='9.5'>Dump VEE ROM</text><text x='76' y='115' text-anchor='middle' fill='#cbd5e1' font-size='9'>WATCH337 + idx</text>
        <rect x='144' y='50' width='112' height='95' rx='5' fill='#0369a1' stroke='#38bdf8'/><text x='200' y='80' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>Step 3-4</text><text x='200' y='100' text-anchor='middle' fill='#fff' font-size='9.5'>240x284 Canvas</text><text x='200' y='115' text-anchor='middle' fill='#e0f2fe' font-size='9'>BP/HR/Glu/Steps</text>
        <rect x='268' y='50' width='112' height='95' rx='5' fill='#0f766e' stroke='#14b8a6'/><text x='324' y='80' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>Step 5-6</text><text x='324' y='100' text-anchor='middle' fill='#fff' font-size='9.5'>Patch .sty</text><text x='324' y='115' text-anchor='middle' fill='#ccfbf1' font-size='9'>HH:MM:SS - Hands</text>
        <rect x='392' y='50' width='112' height='95' rx='5' fill='#4338ca' stroke='#818cf8'/><text x='448' y='80' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>Step 7-8</text><text x='448' y='100' text-anchor='middle' fill='#fff' font-size='9.5'>RU30 + .watch</text><text x='448' y='115' text-anchor='middle' fill='#e0e7ff' font-size='9'>85+7 CRCs Valid</text>
        <rect x='516' y='50' width='112' height='95' rx='5' fill='#ca8a04' stroke='#facc15'/><text x='572' y='80' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>Step 9</text><text x='572' y='100' text-anchor='middle' fill='#fff' font-size='9.5'>RCSP /WATCH129</text><text x='572' y='115' text-anchor='middle' fill='#fef9c3' font-size='9'>0x1B/1D + 0x1A</text>
        <rect x='640' y='50' width='100' height='95' rx='5' fill='#15803d' stroke='#22c55e'/><text x='690' y='80' text-anchor='middle' fill='#fff' font-size='10' font-weight='800'>Step 10</text><text x='690' y='100' text-anchor='middle' fill='#fff' font-size='9.5'>0xC7 Verify</text><text x='690' y='115' text-anchor='middle' fill='#dcfce7' font-size='9'>Slot 6 Live!</text>
        """
    )
    return svgs


def build_appendices(ctx: dict) -> str:
    return f"""## Appendix A: Complete Step-by-Step Lab Guide — Building `BFM1` Watchface from Scratch

This hands-on laboratory guide walks through every concrete command, byte edit, verification check, and BLE transaction required to construct, compile, verify, and flash **`BFM1`** (`WATCH129`, `184,656 B`, live firmware `HH:MM:SS` with zero analog hands) onto **`VEE` (`Model 5010`, `8B:DE:40:83:F6:16`)** without risking any factory stock dial.

{{SVG:diagram_16_bfm1_pipeline}}

### Step 1 — Preconditions & Required Artifacts
1. Active Charlie R&D workstation running on port `:8999` (`D:\\veepoo\\Charlie\\w11_htm_app\\server.py`).
2. `VEE` smartwatch (`8B:DE:40:83:F6:16`) paired/awake with Chrome WebBLE OR reachable by Windows 11 Bleak.
3. Extracted donor files already cached in `D:\\veepoo\\Charlie\\dials_library\\`:
   - `vee_rom_dump\\WATCH337.watch` (`265,264 B`, CRC-16 `0x1145`) — supplies `watch337.sty`, `watch337.res` (`85` sprites including `28x37` & `12x18` pure white numerals), and `watch337.str`.
   - `cloud_shape50\\240X284JL129.watch` — supplies the exact 103-byte `index.idx` matching stem `WATCH129`.

### Step 2 — Dump & Verify Factory Flash Integrity via `0xD6` / `0x24` (One-Time Safety Baseline)
1. Open `http://127.0.0.1:8999/` -> navigate to **`11-WATCH`** -> click **`🔗 CONNECT WATCH (VEE)`**.
2. Click **`⬇ DUMP ALL 9 WATCH FLASH FILES`** inside `CHARLIE SHAPE-50 DIAL LIBRARY`.
3. Wait for `comparison_report.json` (`9` directory entries, all `WATCH*` `crc_match: true`, `is_complete: true`). Never proceed with binary patching until `WATCH337.watch` passes its `0x1145` CRC-16 check!

### Step 3 — Design the `240x284` Clinical Canvas (`BFM1`)
Using `#canvasDialComposer` (`240 x 284`) or an offline RGBA PNG generator, compose the non-overlapping vertical regions:

| Y Band (px) | Width (px) | Content & Ink Color | Firmware / Host Owner |
| :---: | :---: | :--- | :--- |
| `0..29` | `240` | Deep navy gradient top bezel (`#0c4a6e -> #090e18`) | Host PNG (`img[0]`) |
| `30..67` | `240` | Clean unobstructed digital clock header; static white colon `:` (`5x5` px squares at `(156,40)` & `(156,54)`) | Firmware `rtc[0]` (`h:m` `px 18,30,132,37`) + `rtc[1]` (`s` `px 166,30,58,37`) |
| `116..146` | `220` | Dark strip (`x=10, rx=1`): Vector Battery icon + green/amber/red fill + `%`; BT rune + 4 signal strength bars + dBm | Host PNG (`img[0]`) from `window._latestTelemetry` & `window._latestBle` |
| `152..180` | `220` | Slate-bordered Blood Pressure bar: `BP: 138/92 mmHg` | Host PNG (`img[0]`) |
| `186..274` | `220` | Cyan-bordered Clinical Box (`2px #38bdf8`): Vector Red Heart + `HR BPM`, Green `GLU: 162 mg/dL`, Amber `STEPS: 6,212` | Host PNG (`img[0]`) |

### Step 4 — Generate `172x200` Picker Thumbnail (`watch129.view`)
Downsample the exact `240x284` RGBA canvas to `172x200` RGBA using high-quality bilinear scaling (`resize_rgba` in `jieli_dial_engine.py`), then encode it as a standalone single-image `RU30` blob via `encode_br28_bmp_to_res(thumb_rgba, 172, 200)`.

### Step 5 — Patch `watch337.sty` for Live `HH:MM:SS` & Zero Analog Hands
Extract `watch337.sty` (`2,088 B`) from `WATCH337.watch` and apply four deterministic binary patches:
1. **Convert Day-of-Month `rtc[1]` -> Seconds (`'s'`):** Assert `sty[0x03DC:0x03DE] == b"D\\x00"`, write `sty[0x03DC] = ord("s")`.
2. **Replace `11x17` Digits (`0x18..0x21`) with `28x37` White Digits (`0x03..0x0C`):** Locate `18001900...2100` in `[0x03D0..0x0430]` and overwrite with `03000400...0c00`.
3. **Reposition `rtc h:m` & `rtc s` + Hide 9 Unused Stock Widgets:**
   - `_set_css(0x0684, 750, 1056, 5500, 1303)` (`h:m` -> `px 18, 30, 132, 37`)
   - `_set_css(0x04A8, 6917, 1056, 2417, 1303)` (`s` -> `px 166, 30, 58, 37`)
   - Move `0x064C, 0x060C, 0x05E0, 0x05B4, 0x0588, 0x055C, 0x0524, 0x04D4, 0x0458` -> `(12000, 12000, hw, hh)`.
4. **Dual-Layer Analog Hand Removal (`charlie.00.01.0018`):**
   - Zero CSS bounds: `(0x0700, 0x06D8, 0x06B0) -> (12000, 12000, 0, 0)`.
   - Relocate rotation pivots (`0x00BC, 0x00D8, 0x00F4`, asserting `78 00 8e 00`) -> `(1000, 1000)`.

### Step 6 — Splice `img[0]` into `watch337.res` & Cascade Offsets `img[1..84]`
Encode the `240x284` RGBA array via `encode_br28_bmp_to_res`, strip the `0x450`-byte single-image prefix, splice at `(old_doff, old_doff + old_plen)`, update `img[0]` descriptor (`data_crc`, `plen`, `head_crc`), and add `delta = len(new_bg_payload) - old_plen` + recompute `head_crc` for all 84 remaining sprites (`k = 1..84`).

### Step 7 — Pack the 7-Entry `WATCH129` `.watch` Container
Assemble `[index.idx, watch129.sty, watch129.res, watch129.str, watch129.view, watch129.json]` (`prj_uuid = "22222222-2222-2222-2222-222222222222"`, `version_id = "W002"`) on 16-byte `0xFF`-padded boundaries starting at `0x00E0`, compute directory CRCs `[1..6]`, then compute master `res` directory `[0]` wrapping `[0x0020..EOF]`.

### Step 8 — Standalone Verification Script (Run Before Every Hardware Flash)
```python
import base64, json, struct, urllib.request
from jieli_dial_engine import jl_crc16

req = urllib.request.Request(
    "http://127.0.0.1:8999/api/dials/prepare_payload",
    data=json.dumps({{"dial_kind": "custom_watch", "dial_id": "BFM1_BFM1_Clinical_Digital__HH_MM_SS"}}).encode(),
    headers={{"Content-Type": "application/json"}}, method="POST"
)
resp = json.loads(urllib.request.urlopen(req).read())
blob = base64.b64decode(resp["files"][0]["b64"])
assert resp["activate_name"] == "/WATCH129"
for idx in range(7):
    off = idx * 32
    hcrc, dcrc, doff, dlen, _ = struct.unpack_from("<HHIII", blob, off)
    assert hcrc == jl_crc16(blob[off+2:off+32])
    assert dcrc == jl_crc16(blob[doff:doff+dlen])
```

### Step 9 — Transmit over Active WebBLE (`0x1A` Clean -> `0x1B/0x1D` -> `0x1A Activate` -> `0xC7 Persist`)
In `index.html`, click **`⌚ SLOT 6 (.WATCH)`** on the `BFM1` card:
1. `0xD6` probe reuses active `RcspAuth` session (or re-auths cleanly).
2. Any prior Slot 6 file (`UUID 22222222-...`) is deleted cleanly via `0x1A op=5,1` -> `0x21 0x01` -> `0x1F`.
3. `/WATCH129` (`~185 KB`) streams in `4096 B` pull windows over `AE01` (`devMtu=512`), finishing with the tail check `offset=0, bufSz=512`.
4. Watch activates `/WATCH129` (`0x1A op=3,1 -> st=0 res=00`), verifies `curWatch=/WATCH129`, and Veepoo persists Slot 6 via `F008 0xC7 0x01 0x06 0x01`.

### Step 10 — Confirm on Physical Wrist Hardware (`VEE`)
Verify visually on the watch:
- White `HH:MM:SS` ticks cleanly at 1 Hz with crisp `:` divider.
- Zero yellow/white/orange analog hands appear anywhere on the dial.
- All 5 stock faces (`Slot 0..4`) and `Slot 5` (`/WATCH000`) remain selectable by long-pressing the dial or clicking the top `SLOT 0..6` buttons!

---

## Appendix B: Live `VEE` ROM Dump Inventory & Complete `WATCH337` Binary Tables

Every byte in this appendix was extracted automatically by `build_veepoo_watchface_manual.py` directly from `D:\\veepoo\\Charlie\\dials_library\\vee_rom_dump\\*.watch` on the Charlie workstation.

### B.1 Outer 7-Entry Directory Headers for All 6 Dumped `VEE` ROM `.watch` Files

{ctx['rom_directories_md']}

### B.2 Complete 14-Widget Decode & Raw Hex Table (`WATCH337.sty`, 2,088 Bytes)

{ctx['sty_widgets_md']}

### B.3 Complete 85-Sprite `RU30` Image Descriptor Table (`watch337.res`, 206,077 Bytes)

{ctx['res_images_md']}

---

## Appendix C: Protocol Opcode Reference, Wire Trace & Annotated Source Code

### C.1 Combined Veepoo `F008` + JieLi `AE00` Command Reference

| Plane | Opcode | Sub-Command / Params | Direction | Purpose |
| :---: | :---: | :--- | :---: | :--- |
| `F008` | `0xA1` | `[...]` Handshake | Bi-dir | Device model (`5010` / `5115`), firmware version, RTC sync |
| `F008` | `0xA7` | `[...]` Packages 1–5 | RX | Full hardware sensor capabilities (`bloodGlucose`, `ecg`, `temp`, `cpuType`) |
| `F008` | `0xB8` | Page 0 Time Format | TX | Switches watch between 12-hr AM/PM and 24-hr mode |
| `F008` | `0x50` | `0x02 0x02` (read) / `0x03 0x02 [timePos, widgets, B, G, R]` | Bi-dir | Slot 5 Custom Photo layout & LE RGB888 clock color |
| `F008` | `0xC7` | `0x01 [slot, type]` (`0`=ROM, `1`=SERVER, `2`=CUSTOM) / `0x02` read | Bi-dir | Sets & reads persistent active screen style slot |
| `F008` | `0xD3/D4` | Walk/Workout Sync | Bi-dir | Downloads 1-minute resolution SportModel 60 samples/hr history |
| `AE00` | `Auth` | `0x00+rand16` -> `0x01+E1` -> `0x02 "pass"` | Bi-dir | Mutual SAFER+ E1 session unlock (no `FE DC BA` wrapper) |
| `AE00` | `0xD6` | `ExtFlashMsg` | Bi-dir | Queries `flashSize`, `system=1`, `matchVersions="W002"`, `scrW x scrH` |
| `AE00` | `0x0C` | `[0x01, start(u16BE), count(u8)]` | Bi-dir | Lists external NOR flash root FAT directory + cluster IDs |
| `AE00` | `0x1A` | `op=3,0` (curWatch), `op=3,1` (setWatch), `op=3,3` (UUID), `op=3,4` (bindBG), `op=5,1` (delNotify) | Bi-dir | Primary `RcspWatch` Slot Manager |
| `AE00` | `0x1B/1D` | Transfer Init + 4 KB Window Pull Stream | Bi-dir | Streams `/BGP_W000`, `/BGP_W001`, `/WATCH129`, or cloud `.watch` |
| `AE00` | `0x21/1F` | Unlink FAT cluster + flush FAT sector | Bi-dir | Commits flash deletion alongside `0x1A op=5,1` |
| `AE00` | `0x24` | `[0x00, off(u32BE), len(u16BE), path]` | Bi-dir | Raw SPI flash file readback (used by ROM dumper) |

### C.2 Verified Live Hardware Wire Trace (`VEE` Row 33, `20:39:27`, `WATCH129` Slot 6 Activation)

{ctx['row33_trace_md']}

### C.3 Annotated Reference Production Implementation (`jieli_dial_engine.py`)

{ctx['source_code_md']}

---

## Appendix D: `BFM2` & `BFM3` Unified Chronometer Geometry & Color Specifications

### D.1 Mathematical Mapping of the 330-Degree Perimeter Glucose Arc

Let canvas center be $(C_x, C_y) = (120, 142)$ and groove radius $R = 105\\text{{ px}}$ (spanning $r=96\\text{{ px}}$ inner border to $r=114\\text{{ px}}$ outer border). Glucose $g$ is clamped to $[60, 200]\\text{{ mg/dL}}$ and mapped clockwise from bottom-left ($195^\\circ$, i.e. 6:30 position) through 9, 12, and 3 o'clock to bottom-right ($525^\\circ$, i.e. 5:30 position):

$$
\\theta(g) = 195^\\circ + \\left(\\frac{{\\operatorname{{clamp}}(g, 60, 200) - 60}}{{140}}\\right) \\cdot 330^\\circ
$$

| Clinical Zone | Range (`mg/dL`) | Angular Span | Polar End Angles | Active Color (`BFM2` / `BFM3`) |
| :--- | :---: | :---: | :---: | :--- |
| **Zone 0 (Hypo)** | `60 – 70` | `23.57°` | `195.0° -> 218.6°` | `#ef4444` (`#dc2626` text on BFM3) |
| **Zone 1 (Target)** | `70 – 160` | `212.14°` | `218.6° -> 430.7°` | `#22c55e` (`#15803d` text on BFM3) |
| **Zone 2 (Elevated)** | `160 – 180` | `47.14°` | `430.7° -> 477.9°` | `#facc15` (`#b45309` text on BFM3) |
| **Zone 3 (High Spike)** | `180 – 200` | `47.14°` | `477.9° -> 525.0°` | `#ef4444` (`#dc2626` text on BFM3) |

### D.2 Exact `BFM2` vs `BFM3` Palette & Firmware Sprite Cutout Map

| Element / Layer | `BFM2` (Dark Clinical Blue) | `BFM3` (Inverted Clinical White) | Firmware Slot 6 Live Binding |
| :--- | :--- | :--- | :--- |
| **Canvas Background** | `#07152b` | `#f8fafc` | Static `img[0]` |
| **Bezel & Ring Borders** | `#091b36` / `#1d4ed8` / `#00d2ff` | `#e2e8f0` / `#0369a1` | Static `img[0]` |
| **Groove Channel** | `#0d2346` | `#cbd5e1` | Static `img[0]` |
| **Top 12h Time Pod** | `#091c38` (`#38bdf8` stroke) | `#091c38` (`#0369a1` stroke — dark glyph cutout!) | `rtc[0]` `'h'` `(91,52)` + `:` + `rtc[1]` `'m'` `(125,52)` (`12x18` white) |
| **Glucose Hub (9h)** | `#091c38` (`#00e5ff` stroke) | `#ffffff` (`#0369a1` stroke, `#b45309`/`#15803d`/`#dc2626`) | Host-rendered calibrated value |
| **Pulse Hub (3h)** | `#091c38` (`#fb923c` stroke) | `#ffffff` (`#c2410c` stroke) + `#0f172a` glyph pill | `heart` `%03d` `(162, 134, 36, 18)` (`12x18` white) |
| **Steps Pod (6h)** | `#091c38` (`#38bdf8` stroke) | `#ffffff` (`#0369a1` stroke) + `#0f172a` glyph pill | `step` `%05d` `(90, 212, 60, 18)` (`12x18` white) |
| **Analog Hands** | Yellow/White/Orange `(120,142)` | Black/Slate/Orange `(120,142)` | Native `WATCH337.sty` `0x19/0x1A/0x1B` untouched! |
"""
