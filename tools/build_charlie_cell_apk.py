"""Build and sign BFM-Cell-Charlie.apk (com.bfm.cell.charlie) with native JieLi WatchDial & BmpConvert SDKs.

Path 1B Uploader:
  - Installs cleanly side-by-side with production BFM-Cell (com.bfm.cell). Zero writes to Beta!
  - Links genuine OEM JieLi AAR classes + native .so libraries:
      BmpConvert_V1.6.0_10604-release (libjl_bmp_convert.so)
      JL_Watch_V1.13.1_11214-release  (libjl_fatfs.so, libjl_pack_format.so)
      jl_rcsp_V0.7.2_527-release      (libjl_auth.so, libjl_crc.so)
      gson-2.2.4.jar
  - Exposes BFMJieLiBridge (@JavascriptInterface) to Charlie cell.html so the phone can:
      * Connect via BLE to any 5010 / H8 / Veepoo JieLi watch (AE00 + F008)
      * Authenticate with RcspAuth (libjl_auth.so) & list FatFS dials
      * Convert 240x284 + 172x200 thumbnail PNGs via BmpConvert (TYPE_BR_28) & flash bgp_w000 + bgp_w001
      * Flash Shape-50 cloud .watch files via WatchOpImpl.createWatchFile + setCurrentWatchInfo
"""

import math
import os
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib

ROOT_WORKSPACE = r"D:\veepoo"
CHARLIE_DIR = os.path.join(ROOT_WORKSPACE, "Charlie")
CW11_DIR = os.path.join(CHARLIE_DIR, "w11_htm_app")
CELL_HTML_SRC = os.path.join(CW11_DIR, "cell.html")
APK_OUT = os.path.join(CW11_DIR, "BFM-Cell-Charlie.apk")

BUILD_DIR = os.path.join(CHARLIE_DIR, "tools", "android_cell_apk")
JDK_BIN = os.path.join(ROOT_WORKSPACE, "tools", "jdk17", "bin")
SDK_ROOT = os.path.join(ROOT_WORKSPACE, "tools", "android_sdk")
BUILD_TOOLS = os.path.join(SDK_ROOT, "build-tools", "34.0.0")
ANDROID_JAR = os.path.join(SDK_ROOT, "platforms", "android-34", "android.jar")
OEM_LIBS_DIR = os.path.join(ROOT_WORKSPACE, "opt1_sdk_official", "android_sdk_source", "jar_core")

KEYSTORE_PATH = os.path.join(BUILD_DIR, "bfm_charlie_release.jks")
KEY_ALIAS = "bfmcharlie"
KEY_PASS = "bfm5010charlie"


def get_wifi_ip():
    sys.path.insert(0, CW11_DIR)
    import server
    return server.get_local_wifi_ip()


def _encode_png_rgba(width, height, rgba_bytes):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        start = y * stride
        raw.extend(rgba_bytes[start:start + stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def _render_charlie_icon(px):
    """Amber + Violet ringed LCARS Charlie R&D launcher icon (distinct from Beta icon)."""
    buf = bytearray(px * px * 4)
    inv = 512.0 / px
    for y in range(px):
        fy = (y + 0.5) * inv
        for x in range(px):
            fx = (x + 0.5) * inv
            dc = math.hypot(fx - 256.0, fy - 256.0)
            r, g, b, a = 15, 23, 42, 255
            if 226.0 <= dc <= 248.0:
                r, g, b = 245, 158, 11  # LCARS Amber outer ring
            elif dc < 226.0:
                r, g, b = 22, 33, 62
            # Medical cross in lilac/cyan
            if (abs(fx - 230.0) <= 26.0 and abs(fy - 256.0) <= 74.0) or (abs(fx - 230.0) <= 74.0 and abs(fy - 256.0) <= 26.0):
                r, g, b = 192, 132, 252
            # Small amber watch-face dot
            if math.hypot(fx - 344.0, fy - 196.0) <= 22.0:
                r, g, b = 250, 204, 21
            idx = (y * px + x) * 4
            buf[idx:idx + 4] = bytes((r, g, b, a))
    return _encode_png_rgba(px, px, buf)


def render_icons():
    for folder, px in {"mipmap-mdpi": 48, "mipmap-hdpi": 72, "mipmap-xhdpi": 96, "mipmap-xxhdpi": 144, "mipmap-xxxhdpi": 192}.items():
        d = os.path.join(BUILD_DIR, "res", folder)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "ic_launcher.png"), "wb") as fp:
            fp.write(_render_charlie_icon(px))


def extract_oem_jieli_libs():
    """Extract classes.jar and JNI .so libraries from official Veepoo/JieLi AARs into Charlie build staging."""
    jars_dir = os.path.join(BUILD_DIR, "oem_jars")
    jni_dir = os.path.join(BUILD_DIR, "jni_stage")
    for d in (jars_dir, jni_dir):
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)

    aars = [
        "BmpConvert_V1.6.0_10604-release.aar",
        "JL_Watch_V1.13.1_11214-release.aar",
        "jl_rcsp_V0.7.2_527-release.aar",
    ]
    extracted_jars = []
    for aar in aars:
        src_aar = os.path.join(OEM_LIBS_DIR, aar)
        stem = aar.replace(".aar", "")
        with zipfile.ZipFile(src_aar) as zf:
            jar_out = os.path.join(jars_dir, f"{stem}.jar")
            with open(jar_out, "wb") as fp:
                fp.write(zf.read("classes.jar"))
            extracted_jars.append(jar_out)
            for name in zf.namelist():
                if name.startswith("jni/") and name.endswith(".so"):
                    parts = name.split("/")
                    if len(parts) == 3 and parts[1] in ("arm64-v8a", "armeabi-v7a"):
                        abi_dir = os.path.join(jni_dir, parts[1])
                        os.makedirs(abi_dir, exist_ok=True)
                        with open(os.path.join(abi_dir, parts[2]), "wb") as sfp:
                            sfp.write(zf.read(name))

    gson_src = os.path.join(ROOT_WORKSPACE, "opt1_sdk_official", "android_sdk_source", "jar_base", "gson-2.2.4.jar")
    gson_dst = os.path.join(jars_dir, "gson-2.2.4.jar")
    shutil.copy2(gson_src, gson_dst)
    extracted_jars.append(gson_dst)
    return extracted_jars, jni_dir


def write_charlie_android_sources(lan_ip):
    xml_dir = os.path.join(BUILD_DIR, "res", "xml")
    os.makedirs(xml_dir, exist_ok=True)
    with open(os.path.join(xml_dir, "network_security_config.xml"), "w", encoding="utf-8") as fp:
        fp.write(f"""<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <base-config cleartextTrafficPermitted="false" />
    <domain-config cleartextTrafficPermitted="true">
        <domain includeSubdomains="false">localhost</domain>
        <domain includeSubdomains="false">127.0.0.1</domain>
        <domain includeSubdomains="false">{lan_ip}</domain>
    </domain-config>
</network-security-config>
""")

    with open(os.path.join(BUILD_DIR, "AndroidManifest.xml"), "w", encoding="utf-8") as fp:
        fp.write("""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.bfm.cell.charlie"
    android:versionCode="1"
    android:versionName="charlie.0.1.0">

    <uses-sdk android:minSdkVersion="24" android:targetSdkVersion="34" />

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-permission android:name="android.permission.RECORD_AUDIO" />
    <uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30" />
    <uses-permission android:name="android.permission.BLUETOOTH_ADMIN" android:maxSdkVersion="30" />
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" android:maxSdkVersion="30" />
    <uses-permission android:name="android.permission.BLUETOOTH_SCAN" android:usesPermissionFlags="neverForLocation" />
    <uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
    <uses-feature android:name="android.hardware.bluetooth_le" android:required="false" />
    <uses-feature android:name="android.hardware.camera" android:required="false" />

    <application
        android:allowBackup="false"
        android:icon="@mipmap/ic_launcher"
        android:label="BFM Charlie"
        android:networkSecurityConfig="@xml/network_security_config"
        android:theme="@android:style/Theme.DeviceDefault.NoActionBar">

        <provider
            android:name="com.bfm.cell.charlie.CellPhotoProvider"
            android:authorities="com.bfm.cell.charlie.photos"
            android:exported="false"
            android:grantUriPermissions="true" />

        <activity
            android:name="com.bfm.cell.charlie.MainActivity"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:exported="true"
            android:label="BFM Charlie"
            android:launchMode="singleTop"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
""")

    src_dir = os.path.join(BUILD_DIR, "src", "com", "bfm", "cell", "charlie")
    if os.path.exists(os.path.join(BUILD_DIR, "src")):
        shutil.rmtree(os.path.join(BUILD_DIR, "src"))
    os.makedirs(src_dir, exist_ok=True)

    with open(os.path.join(src_dir, "CellPhotoProvider.java"), "w", encoding="utf-8") as fp:
        fp.write("""package com.bfm.cell.charlie;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.File;
import java.io.FileNotFoundException;

public class CellPhotoProvider extends ContentProvider {
    @Override public boolean onCreate() { return true; }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        if (getContext() == null || uri == null || uri.getPath() == null) {
            throw new FileNotFoundException("Invalid URI");
        }
        String cleanName = new File(uri.getPath()).getName();
        File dir = new File(getContext().getCacheDir(), "photos");
        if (!dir.exists()) dir.mkdirs();
        File target = new File(dir, cleanName);
        int pmode = mode != null && mode.contains("w")
            ? (ParcelFileDescriptor.MODE_CREATE | ParcelFileDescriptor.MODE_READ_WRITE)
            : ParcelFileDescriptor.MODE_READ_ONLY;
        return ParcelFileDescriptor.open(target, pmode);
    }

    @Override public String getType(Uri uri) { return "image/jpeg"; }

    @Override
    public Cursor query(Uri uri, String[] projection, String selection, String[] selectionArgs, String sortOrder) {
        if (getContext() == null || uri == null || uri.getPath() == null) return null;
        String cleanName = new File(uri.getPath()).getName();
        File target = new File(new File(getContext().getCacheDir(), "photos"), cleanName);
        String[] cols = (projection != null && projection.length > 0) ? projection : new String[] { OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE };
        MatrixCursor mc = new MatrixCursor(cols, 1);
        Object[] row = new Object[cols.length];
        for (int i = 0; i < cols.length; i++) {
            if (OpenableColumns.DISPLAY_NAME.equals(cols[i])) row[i] = cleanName;
            else if (OpenableColumns.SIZE.equals(cols[i])) row[i] = target.exists() ? target.length() : 0L;
        }
        mc.addRow(row);
        return mc;
    }

    @Override public Uri insert(Uri uri, ContentValues values) { return null; }
    @Override public int delete(Uri uri, String selection, String[] selectionArgs) { return 0; }
    @Override public int update(Uri uri, ContentValues values, String selection, String[] selectionArgs) { return 0; }
}
""")

    with open(os.path.join(src_dir, "JieLiWatchBridge.java"), "w", encoding="utf-8") as fp:
        fp.write("""package com.bfm.cell.charlie;

import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothGatt;
import android.bluetooth.BluetoothGattCallback;
import android.bluetooth.BluetoothGattCharacteristic;
import android.bluetooth.BluetoothGattDescriptor;
import android.bluetooth.BluetoothGattService;
import android.bluetooth.BluetoothManager;
import android.bluetooth.BluetoothProfile;
import android.content.Context;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import com.jieli.bmp_convert.BmpConvert;
import com.jieli.bmp_convert.ConvertResult;
import com.jieli.bmp_convert.OnConvertListener;
import com.jieli.jl_fatfs.interfaces.OnFatFileProgressListener;
import com.jieli.jl_fatfs.model.FatFile;
import com.jieli.jl_fatfs.utils.FatUtil;
import com.jieli.jl_rcsp.impl.RcspAuth;
import com.jieli.jl_rcsp.impl.WatchOpImpl;
import com.jieli.jl_rcsp.interfaces.watch.OnWatchCallback;
import com.jieli.jl_rcsp.interfaces.watch.OnWatchOpCallback;
import com.jieli.jl_rcsp.model.base.BaseError;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedList;
import java.util.Queue;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import org.json.JSONArray;
import org.json.JSONObject;

public class JieLiWatchBridge extends WatchOpImpl implements RcspAuth.IRcspAuthOp, RcspAuth.OnRcspAuthListener {
    private static final String TAG = "BFMJieLi1B";
    private static final UUID UUID_CCCD = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");
    private static final UUID UUID_JL_SVC = UUID.fromString("0000ae00-0000-1000-8000-00805f9b34fb");
    private static final UUID UUID_JL_TX  = UUID.fromString("0000ae01-0000-1000-8000-00805f9b34fb");
    private static final UUID UUID_JL_RX  = UUID.fromString("0000ae02-0000-1000-8000-00805f9b34fb");
    private static final UUID UUID_VP_SVC = UUID.fromString("f0080001-0451-4000-b000-000000000000");
    private static final UUID UUID_VP_RX  = UUID.fromString("f0080002-0451-4000-b000-000000000000");
    private static final UUID UUID_VP_TX  = UUID.fromString("f0080003-0451-4000-b000-00805f9b34fb".replace("f0080003-0451-4000-b000-00805f9b34fb", "f0080003-0451-4000-b000-000000000000"));

    private static final String PIC_DIAL_UUID = "11111111-1111-1111-1111-111111111111";
    private static final String SVC_DIAL_UUID = "22222222-2222-2222-2222-222222222222";

    public interface UiEventSink {
        void onEvent(String jsonEvent);
    }

    private final Context ctx;
    private final UiEventSink sink;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private final RcspAuth rcspAuth;
    private final BmpConvert bmpConvert;
    private BluetoothGatt gatt;
    private BluetoothDevice device;
    private BluetoothGattCharacteristic jlTx, jlRx, vpTx, vpRx;
    private int bleMtu = 247;
    private volatile boolean rcspAuthed = false;
    private volatile boolean watchSysReady = false;
    private final Queue<BluetoothGattDescriptor> cccdQueue = new LinkedList<>();
    private final Object writeLock = new Object();
    private volatile boolean writeBusy = false;
    private final ArrayList<FatFile> lastFatFiles = new ArrayList<>();
    private FatFile picSlotFile = null;
    private final ArrayList<FatFile> serverSlotFiles = new ArrayList<>();

    public JieLiWatchBridge(Context context, UiEventSink sink) {
        super(1);
        this.ctx = context.getApplicationContext();
        this.sink = sink;
        this.rcspAuth = new RcspAuth(this, this);
        this.bmpConvert = new BmpConvert();
        registerOnWatchCallback(new OnWatchCallback() {
            @Override
            public void onWatchSystemInit(int code) {
                watchSysReady = (code == 0);
                emit("watch_sys_init", code == 0, "Watch FatFS init code=" + code);
                if (code == 0) {
                    refreshDialSlots();
                }
            }

            @Override
            public void onWatchSystemException(BluetoothDevice d, int exception) {
                emit("watch_sys_err", false, "Watch system exception=" + exception);
            }
        });
    }

    private void emit(String kind, boolean ok, String msg) {
        try {
            JSONObject obj = new JSONObject();
            obj.put("kind", kind);
            obj.put("ok", ok);
            obj.put("msg", msg);
            obj.put("authed", rcspAuthed);
            obj.put("watchSysReady", watchSysReady);
            if (sink != null) sink.onEvent(obj.toString());
        } catch (Exception e) {
            Log.w(TAG, "emit error", e);
        }
    }

    public void connect(final String mac) {
        try {
            rcspAuthed = false;
            watchSysReady = false;
            if (gatt != null) {
                try { gatt.disconnect(); gatt.close(); } catch (Exception ignored) {}
                gatt = null;
            }
            BluetoothManager bm = (BluetoothManager) ctx.getSystemService(Context.BLUETOOTH_SERVICE);
            BluetoothAdapter adapter = bm.getAdapter();
            device = adapter.getRemoteDevice(mac.trim().toUpperCase());
            emit("connecting", true, "Connecting GATT -> " + device.getAddress());
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                gatt = device.connectGatt(ctx, false, gattCallback, BluetoothDevice.TRANSPORT_LE);
            } else {
                gatt = device.connectGatt(ctx, false, gattCallback);
            }
        } catch (Exception e) {
            emit("connect_err", false, e.getMessage());
        }
    }

    private final BluetoothGattCallback gattCallback = new BluetoothGattCallback() {
        @Override
        public void onConnectionStateChange(BluetoothGatt g, int status, int newState) {
            if (newState == BluetoothProfile.STATE_CONNECTED) {
                emit("connected", true, "GATT connected, requesting MTU 256...");
                if (!g.requestMtu(256)) {
                    g.discoverServices();
                }
            } else if (newState == BluetoothProfile.STATE_DISCONNECTED) {
                rcspAuthed = false;
                watchSysReady = false;
                notifyBtDeviceConnection(device, 0);
                emit("disconnected", false, "GATT disconnected status=" + status);
            }
        }

        @Override
        public void onMtuChanged(BluetoothGatt g, int mtu, int status) {
            if (status == BluetoothGatt.GATT_SUCCESS) bleMtu = mtu;
            emit("mtu", true, "MTU=" + bleMtu + " discovering services...");
            g.discoverServices();
        }

        @Override
        public void onServicesDiscovered(BluetoothGatt g, int status) {
            if (status != BluetoothGatt.GATT_SUCCESS) {
                emit("services_err", false, "discoverServices failed status=" + status);
                return;
            }
            BluetoothGattService jlSvc = g.getService(UUID_JL_SVC);
            BluetoothGattService vpSvc = g.getService(UUID_VP_SVC);
            if (jlSvc != null) {
                jlTx = jlSvc.getCharacteristic(UUID_JL_TX);
                jlRx = jlSvc.getCharacteristic(UUID_JL_RX);
            }
            if (vpSvc != null) {
                vpTx = vpSvc.getCharacteristic(UUID_VP_TX);
                vpRx = vpSvc.getCharacteristic(UUID_VP_RX);
            }
            cccdQueue.clear();
            enqueueNotify(g, jlRx);
            enqueueNotify(g, vpRx);
            if (jlRx == null) {
                emit("services_err", false, "0000AE02 JieLi RCSP notify characteristic missing!");
                return;
            }
            flushNextCccd(g);
        }

        private void enqueueNotify(BluetoothGatt g, BluetoothGattCharacteristic ch) {
            if (ch != null) {
                g.setCharacteristicNotification(ch, true);
                BluetoothGattDescriptor d = ch.getDescriptor(UUID_CCCD);
                if (d != null) {
                    d.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE);
                    cccdQueue.add(d);
                }
            }
        }

        private void flushNextCccd(BluetoothGatt g) {
            BluetoothGattDescriptor next = cccdQueue.poll();
            if (next != null) {
                g.writeDescriptor(next);
            } else {
                emit("cccd_ready", true, "Notifications active; starting JieLi RcspAuth...");
                rcspAuth.stopAuth(device, false);
                rcspAuth.startAuth(device);
            }
        }

        @Override
        public void onDescriptorWrite(BluetoothGatt g, BluetoothGattDescriptor descriptor, int status) {
            flushNextCccd(g);
        }

        @Override
        public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic characteristic) {
            byte[] val = characteristic.getValue();
            if (val == null) return;
            if (UUID_JL_RX.equals(characteristic.getUuid())) {
                if (!rcspAuthed) rcspAuth.handleAuthData(device, val);
                else notifyReceiveDeviceData(device, val);
            }
        }

        @Override
        public void onCharacteristicWrite(BluetoothGatt g, BluetoothGattCharacteristic characteristic, int status) {
            synchronized (writeLock) {
                writeBusy = false;
                writeLock.notifyAll();
            }
        }
    };

    private boolean writeRawBle(BluetoothGattCharacteristic ch, byte[] data) {
        if (gatt == null || ch == null || data == null) return false;
        int chunkMax = Math.max(20, bleMtu - 3);
        int off = 0;
        while (off < data.length) {
            int len = Math.min(chunkMax, data.length - off);
            byte[] slice = Arrays.copyOfRange(data, off, off + len);
            synchronized (writeLock) {
                long deadline = System.currentTimeMillis() + 350L;
                while (writeBusy && System.currentTimeMillis() < deadline) {
                    try { writeLock.wait(50L); } catch (InterruptedException ignored) {}
                }
                ch.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_NO_RESPONSE);
                ch.setValue(slice);
                writeBusy = gatt.writeCharacteristic(ch);
            }
            off += len;
        }
        return true;
    }

    @Override public boolean sendAuthDataToDevice(BluetoothDevice d, byte[] data) { return writeRawBle(jlTx, data); }
    @Override public void onInitResult(boolean b) { emit("auth_init", b, "RcspAuth native init=" + b); }
    @Override public void onAuthSuccess(BluetoothDevice d) {
        rcspAuthed = true;
        emit("auth_ok", true, "JieLi RcspAuth PASSED! Mounting FatFS...");
        notifyBtDeviceConnection(d, 1);
    }
    @Override public void onAuthFailed(BluetoothDevice d, int code, String msg) {
        rcspAuthed = false;
        emit("auth_fail", false, "RcspAuth failed (" + code + "): " + msg);
    }

    @Override public BluetoothDevice getConnectedDevice() { return device; }
    @Override public boolean isDeviceConnected(BluetoothDevice d) { return gatt != null && d != null && d.equals(device); }
    @Override public boolean sendDataToDevice(BluetoothDevice d, byte[] data) { return writeRawBle(jlTx, data); }

    public void refreshDialSlots() {
        listWatchList(new OnWatchOpCallback<ArrayList<FatFile>>() {
            @Override
            public void onSuccess(ArrayList<FatFile> files) {
                lastFatFiles.clear();
                serverSlotFiles.clear();
                picSlotFile = null;
                if (files != null) lastFatFiles.addAll(files);
                JSONArray arr = new JSONArray();
                for (FatFile f : lastFatFiles) {
                    arr.put(f.getPath() + " (" + f.getSize() + "B)");
                    if (f.getPath() != null && f.getPath().toLowerCase().contains("watch")) {
                        classifySlot(f);
                    }
                }
                emit("fatfs_list", true, "FatFS files=" + arr.toString());
            }

            @Override
            public void onFailed(BaseError err) {
                emit("fatfs_err", false, "listWatchList failed: " + err.getMessage());
            }
        });
    }

    private void classifySlot(final FatFile f) {
        getWatchMessage(f.getPath(), new OnWatchOpCallback<String>() {
            @Override
            public void onSuccess(String msg) {
                if (msg != null && msg.contains(PIC_DIAL_UUID)) picSlotFile = f;
                else if (msg != null && msg.contains(SVC_DIAL_UUID) && !serverSlotFiles.contains(f)) serverSlotFiles.add(f);
            }
            @Override public void onFailed(BaseError err) {}
        });
    }

    private File downloadToCache(String fileUrl, String filename) throws Exception {
        File dir = new File(ctx.getCacheDir(), "dials");
        if (!dir.exists()) dir.mkdirs();
        File out = new File(dir, filename);
        HttpURLConnection conn = (HttpURLConnection) new URL(fileUrl).openConnection();
        conn.setConnectTimeout(8000);
        conn.setReadTimeout(20000);
        try (InputStream is = conn.getInputStream(); FileOutputStream fos = new FileOutputStream(out)) {
            byte[] buf = new byte[4096];
            int n;
            while ((n = is.read(buf)) > 0) fos.write(buf, 0, n);
        }
        return out;
    }

    public void uploadCloudDialFromUrl(final String watchUrl, final String dialName) {
        if (!watchSysReady) { emit("upload_err", false, "Watch FatFS not ready yet"); return; }
        new Thread(() -> {
            try {
                emit("upload_start", true, "Downloading cloud dial " + dialName);
                final File wf = downloadToCache(watchUrl, dialName.replaceAll("[^a-zA-Z0-9._-]", "_"));
                if (!serverSlotFiles.isEmpty()) {
                    CountDownLatch delLatch = new CountDownLatch(1);
                    String oldPath = serverSlotFiles.get(0).getPath();
                    emit("upload_prog", true, "Deleting previous cloud slot " + oldPath);
                    deleteWatchFile(oldPath, new OnFatFileProgressListener() {
                        @Override public void onStart(String s) {}
                        @Override public void onProgress(float v) {}
                        @Override public void onStop(int res) { delLatch.countDown(); }
                    });
                    delLatch.await(15, TimeUnit.SECONDS);
                }
                emit("upload_prog", true, "Streaming " + wf.getName() + " (" + wf.length() + "B) to FatFS...");
                createWatchFile(wf.getAbsolutePath(), true, new OnFatFileProgressListener() {
                    @Override public void onStart(String s) { emit("upload_prog", true, "createWatchFile start " + s); }
                    @Override public void onProgress(float v) { emit("upload_prog", true, "Progress: " + Math.round(v) + "%"); }
                    @Override public void onStop(int res) {
                        if (res == 0) {
                            String fatPath = FatUtil.getFatFilePath(wf.getAbsolutePath());
                            setCurrentWatchInfo(fatPath, new OnWatchOpCallback<FatFile>() {
                                @Override public void onSuccess(FatFile ff) { emit("upload_done", true, "Cloud dial active on watch: " + fatPath); }
                                @Override public void onFailed(BaseError err) { emit("upload_err", false, "Activated err: " + err.getMessage()); }
                            });
                        } else {
                            emit("upload_err", false, "createWatchFile failed code=" + res);
                        }
                    }
                });
            } catch (Exception e) {
                emit("upload_err", false, "Cloud dial error: " + e.getMessage());
            }
        }).start();
    }

    public void uploadPhotoDialFromUrls(final String bigPngUrl, final String thumbPngUrl, final int timePos, final int upW, final int downW, final int rgb888) {
        if (!watchSysReady) { emit("upload_err", false, "Watch FatFS not ready yet"); return; }
        new Thread(() -> {
            try {
                emit("upload_start", true, "Downloading 240x284 + 172x200 thumbnail PNGs...");
                File bigPng = downloadToCache(bigPngUrl, "src_big.png");
                File thumbPng = downloadToCache(thumbPngUrl, "src_thumb.png");
                File dir = bigPng.getParentFile();
                final File outBigBgp = new File(dir, "bgp_w001");
                final File outThumbBgp = new File(dir, "bgp_w000");

                convertSync(BmpConvert.TYPE_BR_28, bigPng.getAbsolutePath(), outBigBgp.getAbsolutePath());
                convertSync(BmpConvert.TYPE_BR_28, thumbPng.getAbsolutePath(), outThumbBgp.getAbsolutePath());
                emit("upload_prog", true, "BmpConvert OK -> bgp_w000(" + outThumbBgp.length() + "B) + bgp_w001(" + outBigBgp.length() + "B)");

                if (picSlotFile != null) {
                    CountDownLatch l = new CountDownLatch(1);
                    setCurrentWatchInfo(picSlotFile.getPath(), new OnWatchOpCallback<FatFile>() {
                        @Override public void onSuccess(FatFile f) { l.countDown(); }
                        @Override public void onFailed(BaseError e) { l.countDown(); }
                    });
                    l.await(5, TimeUnit.SECONDS);
                }

                pushBgpFile(outThumbBgp, "BGP_W000");
                pushBgpFile(outBigBgp, "BGP_W001");

                if (vpTx != null) {
                    byte[] vpCmd = new byte[20];
                    vpCmd[0] = (byte) 0x50; vpCmd[1] = 0x03; vpCmd[2] = 0x02;
                    vpCmd[3] = (byte) (timePos & 0x1F);
                    vpCmd[4] = (byte) (((upW & 0x0F) << 4) | (downW & 0x0F));
                    vpCmd[5] = (byte) ((rgb888 >> 16) & 0xFF);
                    vpCmd[6] = (byte) ((rgb888 >> 8) & 0xFF);
                    vpCmd[7] = (byte) (rgb888 & 0xFF);
                    writeRawBle(vpTx, vpCmd);
                }
                emit("upload_done", true, "Photo dial (bgp_w000 + bgp_w001 + 0x50 layout) uploaded & activated!");
            } catch (Exception e) {
                emit("upload_err", false, "Photo dial error: " + e.getMessage());
            }
        }).start();
    }

    private void convertSync(int type, String inPath, String outPath) throws Exception {
        CountDownLatch latch = new CountDownLatch(1);
        final boolean[] ok = { false };
        bmpConvert.bitmapConvert(type, inPath, outPath, new OnConvertListener() {
            @Override public void onStart(String p) {}
            @Override public void onStop(boolean res, String out) { ok[0] = res; latch.countDown(); }
            @Override public void onStop(ConvertResult cr, String out) { ok[0] = (cr != null && cr.isConvertSuccess()); latch.countDown(); }
        });
        if (!latch.await(15, TimeUnit.SECONDS) || !ok[0]) {
            throw new RuntimeException("BmpConvert failed for " + inPath);
        }
    }

    private void pushBgpFile(final File localFile, String matchName) throws Exception {
        boolean exists = false;
        for (FatFile ff : lastFatFiles) {
            if (matchName.equalsIgnoreCase(ff.getName())) { exists = true; break; }
        }
        CountDownLatch latch = new CountDownLatch(1);
        final int[] code = { -1 };
        OnFatFileProgressListener prog = new OnFatFileProgressListener() {
            @Override public void onStart(String s) { emit("upload_prog", true, matchName + " transfer started..."); }
            @Override public void onProgress(float v) { emit("upload_prog", true, matchName + " " + Math.round(v) + "%"); }
            @Override public void onStop(int res) { code[0] = res; latch.countDown(); }
        };
        if (exists) replaceWatchFile(localFile.getAbsolutePath(), prog);
        else createWatchFile(localFile.getAbsolutePath(), true, prog);

        if (!latch.await(90, TimeUnit.SECONDS) || code[0] != 0) {
            throw new RuntimeException(matchName + " transfer failed code=" + code[0]);
        }
        final String fatPath = FatUtil.getFatFilePath(localFile.getAbsolutePath());
        CountDownLatch enLatch = new CountDownLatch(1);
        enableCustomWatchBg(fatPath, new OnWatchOpCallback<FatFile>() {
            @Override public void onSuccess(FatFile f) { enLatch.countDown(); }
            @Override public void onFailed(BaseError e) { enLatch.countDown(); }
        });
        enLatch.await(8, TimeUnit.SECONDS);
    }
}
""")

    with open(os.path.join(src_dir, "MainActivity.java"), "w", encoding="utf-8") as fp:
        fp.write(f"""package com.bfm.cell.charlie;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ClipData;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.speech.RecognizerIntent;
import android.util.Log;
import android.view.Window;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.File;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;
import org.json.JSONObject;

public class MainActivity extends Activity {{
    private static final int REQ_FILE_CHOOSER = 1001;
    private static final int REQ_RUNTIME_PERMS = 1002;
    private static final int REQ_CAMERA_CAPTURE = 1003;
    private static final int REQ_SPEECH_INPUT = 1005;
    private WebView webView;
    private ValueCallback<Uri[]> filePathCallback;
    private PermissionRequest pendingWebPermission;
    private Uri pendingCameraUri;
    private String pendingSpeechTargetId = "txtMealInput";
    private JieLiWatchBridge jieliBridge;

    public class BFMCharlieBridge {{
        @JavascriptInterface
        public void startSpeech(final String targetFieldId) {{
            runOnUiThread(() -> {{
                pendingSpeechTargetId = (targetFieldId != null && !targetFieldId.isEmpty()) ? targetFieldId : "txtMealInput";
                try {{
                    Intent spIntent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
                    spIntent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
                    spIntent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US");
                    startActivityForResult(spIntent, REQ_SPEECH_INPUT);
                }} catch (Exception e) {{
                    Log.w("BFMCharlie", "Speech unavailable", e);
                }}
            }});
        }}

        @JavascriptInterface
        public void jlConnect(final String mac) {{
            jieliBridge.connect(mac);
        }}

        @JavascriptInterface
        public void jlListDials() {{
            jieliBridge.refreshDialSlots();
        }}

        @JavascriptInterface
        public void jlUploadCloudDial(final String watchUrl, final String dialName) {{
            jieliBridge.uploadCloudDialFromUrl(watchUrl, dialName);
        }}

        @JavascriptInterface
        public void jlUploadPhotoDial(final String bigUrl, final String thumbUrl, final int timePos, final int upW, final int downW, final int rgb888) {{
            jieliBridge.uploadPhotoDialFromUrls(bigUrl, thumbUrl, timePos, upW, downW, rgb888);
        }}
    }}

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);

        List<String> reqPerms = new ArrayList<>();
        String[] cand = Build.VERSION.SDK_INT >= 31
            ? new String[] {{ Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO, Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT }}
            : new String[] {{ Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO, Manifest.permission.ACCESS_FINE_LOCATION }};
        for (String p : cand) {{
            if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) reqPerms.add(p);
        }}
        if (!reqPerms.isEmpty()) requestPermissions(reqPerms.toArray(new String[0]), REQ_RUNTIME_PERMS);

        webView = new WebView(this);
        setContentView(webView);
        WebSettings ws = webView.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        ws.setAllowFileAccess(true);

        jieliBridge = new JieLiWatchBridge(this, jsonEvent -> {{
            if (webView != null) {{
                webView.post(() -> webView.evaluateJavascript(
                    "window.onCharlieJieLiEvent && window.onCharlieJieLiEvent(" + JSONObject.quote(jsonEvent) + ")", null));
            }}
        }});

        webView.addJavascriptInterface(new BFMCharlieBridge(), "BFMAndroid");
        webView.setWebViewClient(new WebViewClient() {{
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {{
                Uri u = request.getUrl();
                if (u != null && "localhost".equals(u.getHost()) && u.getPort() == 18999 && "/cell.html".equals(u.getPath())) {{
                    try {{
                        InputStream is = getAssets().open("cell.html");
                        return new WebResourceResponse("text/html", "UTF-8", is);
                    }} catch (Exception ignored) {{}}
                }}
                return super.shouldInterceptRequest(view, request);
            }}
        }});
        webView.setWebChromeClient(new WebChromeClient() {{
            @Override
            public void onPermissionRequest(final PermissionRequest request) {{
                pendingWebPermission = request;
                runOnUiThread(() -> request.grant(request.getResources()));
            }}
            @Override
            public boolean onShowFileChooser(WebView wv, ValueCallback<Uri[]> cb, FileChooserParams params) {{
                filePathCallback = cb;
                Intent pick = new Intent(Intent.ACTION_GET_CONTENT);
                pick.setType("image/*");
                startActivityForResult(Intent.createChooser(pick, "Choose Photo"), REQ_FILE_CHOOSER);
                return true;
            }}
        }});
        webView.loadUrl("http://localhost:18999/cell.html?server=http://{lan_ip}:8999&native=1&charlie=1");
    }}

    @Override
    protected void onResume() {{
        super.onResume();
        if (webView != null) {{
            webView.post(() -> webView.evaluateJavascript("if (typeof checkHostConnection === 'function') checkHostConnection();", null));
        }}
    }}

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {{
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_SPEECH_INPUT && resultCode == RESULT_OK && data != null) {{
            ArrayList<String> matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if (matches != null && !matches.isEmpty() && webView != null) {{
                String spoken = matches.get(0);
                webView.post(() -> webView.evaluateJavascript(
                    "window.onAndroidSpeechResult && window.onAndroidSpeechResult(" + JSONObject.quote(pendingSpeechTargetId) + "," + JSONObject.quote(spoken) + ")", null));
            }}
        }} else if (requestCode == REQ_FILE_CHOOSER && filePathCallback != null) {{
            Uri[] res = (resultCode == RESULT_OK && data != null && data.getData() != null) ? new Uri[] {{ data.getData() }} : null;
            filePathCallback.onReceiveValue(res);
            filePathCallback = null;
        }}
    }}
}}
""")


def run_cmd(cmd, env):
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    return res.stdout.strip()


def build_charlie_apk():
    for sub in ("gen", "obj", "bin", "assets"):
        p = os.path.join(BUILD_DIR, sub)
        if os.path.exists(p):
            shutil.rmtree(p)
        os.makedirs(p, exist_ok=True)

    lan_ip = get_wifi_ip()
    print(f"[Charlie-1B] Building BFM-Cell-Charlie.apk (http://{lan_ip}:8999 + OEM JieLi SDK)...")
    render_icons()
    oem_jars, jni_dir = extract_oem_jieli_libs()
    write_charlie_android_sources(lan_ip)

    shutil.copy2(CELL_HTML_SRC, os.path.join(BUILD_DIR, "assets", "cell.html"))

    env = os.environ.copy()
    env["JAVA_HOME"] = os.path.join(ROOT_WORKSPACE, "tools", "jdk17")
    env["PATH"] = f"{JDK_BIN};{BUILD_TOOLS};{env.get('PATH', '')}"

    aapt2 = os.path.join(BUILD_TOOLS, "aapt2.exe")
    d8 = os.path.join(BUILD_TOOLS, "d8.bat")
    zipalign = os.path.join(BUILD_TOOLS, "zipalign.exe")
    apksigner = os.path.join(BUILD_TOOLS, "apksigner.bat")
    javac = os.path.join(JDK_BIN, "javac.exe")
    keytool = os.path.join(JDK_BIN, "keytool.exe")

    compiled_res_zip = os.path.join(BUILD_DIR, "bin", "res.zip")
    base_apk = os.path.join(BUILD_DIR, "bin", "base.apk")
    aligned_apk = os.path.join(BUILD_DIR, "bin", "aligned.apk")

    run_cmd([aapt2, "compile", "--dir", os.path.join(BUILD_DIR, "res"), "-o", compiled_res_zip], env)
    run_cmd([
        aapt2, "link",
        "-I", ANDROID_JAR,
        "--manifest", os.path.join(BUILD_DIR, "AndroidManifest.xml"),
        "--java", os.path.join(BUILD_DIR, "gen"),
        "-A", os.path.join(BUILD_DIR, "assets"),
        "-o", base_apk,
        compiled_res_zip,
    ], env)

    java_files = []
    for root in (os.path.join(BUILD_DIR, "src"), os.path.join(BUILD_DIR, "gen")):
        for dp, _, fns in os.walk(root):
            for fn in fns:
                if fn.endswith(".java"):
                    java_files.append(os.path.join(dp, fn))

    cp = ";".join([ANDROID_JAR] + oem_jars)
    run_cmd([javac, "--release", "8", "-classpath", cp, "-d", os.path.join(BUILD_DIR, "obj"), *java_files], env)

    class_files = []
    for dp, _, fns in os.walk(os.path.join(BUILD_DIR, "obj")):
        for fn in fns:
            if fn.endswith(".class"):
                class_files.append(os.path.join(dp, fn))

    # d8 compiles app classes + all 4 OEM JARs cleanly into classes.dex
    run_cmd([d8, "--min-api", "24", "--lib", ANDROID_JAR, "--output", os.path.join(BUILD_DIR, "bin"), *class_files, *oem_jars], env)

    with zipfile.ZipFile(base_apk, "a", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn in os.listdir(os.path.join(BUILD_DIR, "bin")):
            if fn.startswith("classes") and fn.endswith(".dex"):
                zf.write(os.path.join(BUILD_DIR, "bin", fn), fn)
        for dp, _, fns in os.walk(jni_dir):
            for fn in fns:
                if fn.endswith(".so"):
                    abs_so = os.path.join(dp, fn)
                    rel_abi = os.path.relpath(abs_so, jni_dir).replace("\\", "/")
                    zf.write(abs_so, f"lib/{rel_abi}", compress_type=zipfile.ZIP_STORED)

    run_cmd([zipalign, "-f", "-p", "4", base_apk, aligned_apk], env)

    if not os.path.exists(KEYSTORE_PATH):
        run_cmd([
            keytool, "-genkeypair", "-v",
            "-keystore", KEYSTORE_PATH, "-storepass", KEY_PASS, "-keypass", KEY_PASS,
            "-alias", KEY_ALIAS, "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
            "-dname", "CN=BFM Charlie, OU=RnD, O=BFM System, L=Sultan, ST=WA, C=US",
        ], env)

    run_cmd([
        apksigner, "sign", "--ks", KEYSTORE_PATH, "--ks-key-alias", KEY_ALIAS,
        "--ks-pass", f"pass:{KEY_PASS}", "--key-pass", f"pass:{KEY_PASS}",
        "--out", APK_OUT, aligned_apk,
    ], env)

    verify_out = run_cmd([apksigner, "verify", "--verbose", APK_OUT], env)
    print(f"[OK] Built & signed {APK_OUT} ({os.path.getsize(APK_OUT)/1024:.1f} KB)")
    print(verify_out)


if __name__ == "__main__":
    build_charlie_apk()
