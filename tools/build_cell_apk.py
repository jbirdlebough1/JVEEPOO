"""Build and sign the standalone Android BFM-Cell.apk installer (beta.00.01.0068).

Zero Bluetooth permissions: the phone Cell app exclusively logs Meals/Intake,
Feelings, and Daily Medication adherence and syncs to the BFM PC Server over
home Wi-Fi (or stages locally offline in field mode).
"""
import math
import os
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib

WORKSPACE = r"D:\veepoo"
W11_DIR = os.path.join(WORKSPACE, "w11_htm_app")
CELL_HTML_SRC = os.path.join(W11_DIR, "cell.html")
APK_OUT = os.path.join(W11_DIR, "BFM-Cell.apk")

BUILD_DIR = os.path.join(WORKSPACE, "tools", "android_cell_apk")
JDK_BIN = os.path.join(WORKSPACE, "tools", "jdk17", "bin")
SDK_ROOT = os.path.join(WORKSPACE, "tools", "android_sdk")
BUILD_TOOLS = os.path.join(SDK_ROOT, "build-tools", "34.0.0")
ANDROID_JAR = os.path.join(SDK_ROOT, "platforms", "android-34", "android.jar")

KEYSTORE_PATH = os.path.join(BUILD_DIR, "bfm_cell_release.jks")
KEY_ALIAS = "bfmcell"
KEY_PASS = "bfm5010cell"


def get_wifi_ip():
    sys.path.insert(0, W11_DIR)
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
        raw.extend(rgba_bytes[start : start + stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), 6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def _render_icon_bytes(px):
    """Pure-Python rasterizer for crisp BFM Cell launcher icon (navy + cyan ring + cross + Wi-Fi arcs)."""
    buf = bytearray(px * px * 4)
    inv = 512.0 / px
    ax, ay = 342.0, 224.0
    cx, cy = 216.0, 272.0

    for y in range(px):
        fy = (y + 0.5) * inv
        for x in range(px):
            fx = (x + 0.5) * inv
            dx_c = fx - 256.0
            dy_c = fy - 256.0
            dist_c = math.hypot(dx_c, dy_c)

            # Base background: deep navy
            r, g, b, a = 9, 20, 40, 255
            if 228.0 <= dist_c <= 248.0:
                r, g, b = 56, 189, 248
            elif dist_c < 228.0:
                r, g, b = 15, 32, 63

            # Bold white medical cross
            in_vert = abs(fx - cx) <= 28.0 and abs(fy - cy) <= 78.0
            in_horiz = abs(fx - cx) <= 78.0 and abs(fy - cy) <= 28.0
            if in_vert or in_horiz:
                r, g, b = 248, 250, 252

            # Upper-right Wi-Fi sync arcs + dot (no BLE)
            dw = math.hypot(fx - ax, fy - ay)
            ang = math.degrees(math.atan2(fy - ay, fx - ax))
            if dw <= 16.0:
                r, g, b = 74, 222, 128
            elif -138.0 <= ang <= -42.0:
                if 34.0 <= dw <= 49.0:
                    r, g, b = 56, 189, 248
                elif 68.0 <= dw <= 83.0:
                    r, g, b = 125, 211, 252
                elif 102.0 <= dw <= 117.0:
                    r, g, b = 74, 222, 128

            idx = (y * px + x) * 4
            buf[idx : idx + 4] = bytes((r, g, b, a))
    return _encode_png_rgba(px, px, buf)


def render_cell_icons():
    """Render BFM Cell launcher icons using zero-dependency pure-Python PNG encoder."""
    with open(os.path.join(W11_DIR, "icon-512.png"), "wb") as fp:
        fp.write(_render_icon_bytes(512))
    with open(os.path.join(W11_DIR, "icon-192.png"), "wb") as fp:
        fp.write(_render_icon_bytes(192))

    densities = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    res_dir = os.path.join(BUILD_DIR, "res")
    for folder, px in densities.items():
        dpath = os.path.join(res_dir, folder)
        os.makedirs(dpath, exist_ok=True)
        with open(os.path.join(dpath, "ic_launcher.png"), "wb") as fp:
            fp.write(_render_icon_bytes(px))


def write_android_sources(lan_ip):
    xml_dir = os.path.join(BUILD_DIR, "res", "xml")
    os.makedirs(xml_dir, exist_ok=True)
    net_sec_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <base-config cleartextTrafficPermitted="false" />
    <domain-config cleartextTrafficPermitted="true">
        <domain includeSubdomains="false">localhost</domain>
        <domain includeSubdomains="false">127.0.0.1</domain>
        <domain includeSubdomains="false">{lan_ip}</domain>
    </domain-config>
</network-security-config>
"""
    with open(os.path.join(xml_dir, "network_security_config.xml"), "w", encoding="utf-8") as fp:
        fp.write(net_sec_xml)

    manifest_xml = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.bfm.cell"
    android:versionCode="82"
    android:versionName="0.1.82">

    <uses-sdk android:minSdkVersion="24" android:targetSdkVersion="34" />

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-permission android:name="android.permission.RECORD_AUDIO" />
    <uses-feature android:name="android.hardware.camera" android:required="false" />

    <application
        android:allowBackup="false"
        android:icon="@mipmap/ic_launcher"
        android:label="BFM Remote"
        android:networkSecurityConfig="@xml/network_security_config"
        android:theme="@android:style/Theme.DeviceDefault.NoActionBar">

        <provider
            android:name=".CellPhotoProvider"
            android:authorities="com.bfm.cell.photos"
            android:exported="false"
            android:grantUriPermissions="true" />

        <activity
            android:name=".MainActivity"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:exported="true"
            android:label="BFM Remote"
            android:launchMode="singleTop"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
"""
    with open(os.path.join(BUILD_DIR, "AndroidManifest.xml"), "w", encoding="utf-8") as fp:
        fp.write(manifest_xml)

    provider_java = """package com.bfm.cell;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import java.io.File;
import java.io.FileNotFoundException;

public class CellPhotoProvider extends ContentProvider {
    @Override
    public boolean onCreate() {
        return true;
    }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        if (getContext() == null || uri == null || uri.getPath() == null) {
            throw new FileNotFoundException("Invalid URI");
        }
        String cleanName = new File(uri.getPath()).getName();
        File dir = new File(getContext().getCacheDir(), "photos");
        if (!dir.exists()) {
            dir.mkdirs();
        }
        File target = new File(dir, cleanName);
        int pmode = mode != null && mode.contains("w")
            ? (ParcelFileDescriptor.MODE_CREATE | ParcelFileDescriptor.MODE_READ_WRITE)
            : ParcelFileDescriptor.MODE_READ_ONLY;
        return ParcelFileDescriptor.open(target, pmode);
    }

    @Override
    public String getType(Uri uri) {
        return "image/jpeg";
    }

    @Override
    public Cursor query(Uri uri, String[] projection, String selection, String[] selectionArgs, String sortOrder) {
        return null;
    }

    @Override
    public Uri insert(Uri uri, ContentValues values) {
        return null;
    }

    @Override
    public int delete(Uri uri, String selection, String[] selectionArgs) {
        return 0;
    }

    @Override
    public int update(Uri uri, ContentValues values, String selection, String[] selectionArgs) {
        return 0;
    }
}
"""

    main_java = f"""package com.bfm.cell;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.util.Log;
import android.view.Window;
import android.webkit.JsPromptResult;
import android.webkit.JsResult;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.EditText;
import java.io.File;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;

public class MainActivity extends Activity {{
    private static final int REQ_FILE_CHOOSER = 1001;
    private static final int REQ_RUNTIME_PERMS = 1002;
    private static final int REQ_CAMERA_CAPTURE = 1003;
    private static final int REQ_CAMERA_PERM = 1004;
    private WebView webView;
    private ValueCallback<Uri[]> filePathCallback;
    private PermissionRequest pendingWebPermission;
    private Uri pendingCameraUri;

    private boolean launchDirectCamera() {{
        try {{
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M
                    && checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {{
                requestPermissions(new String[] {{ Manifest.permission.CAMERA }}, REQ_CAMERA_PERM);
                return true;
            }}
            File photosDir = new File(getCacheDir(), "photos");
            if (!photosDir.exists()) {{
                photosDir.mkdirs();
            }}
            File photoFile = new File(photosDir, "meal_" + System.currentTimeMillis() + ".jpg");
            pendingCameraUri = Uri.parse("content://com.bfm.cell.photos/" + photoFile.getName());
            Intent capIntent = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
            capIntent.putExtra(MediaStore.EXTRA_OUTPUT, pendingCameraUri);
            capIntent.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivityForResult(capIntent, REQ_CAMERA_CAPTURE);
            return true;
        }} catch (Exception e) {{
            Log.w("BFMRemote", "Direct camera launch failed", e);
            if (filePathCallback != null) {{
                filePathCallback.onReceiveValue(null);
                filePathCallback = null;
            }}
            pendingCameraUri = null;
            return false;
        }}
    }}

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {{
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {{
            getWindow().setStatusBarColor(0xFF091428);
            getWindow().setNavigationBarColor(0xFF091428);
        }}

        webView = new WebView(this);
        setContentView(webView);

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);
        s.setAllowFileAccessFromFileURLs(false);
        s.setAllowUniversalAccessFromFileURLs(false);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {{
            s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        }}
        s.setUserAgentString(s.getUserAgentString() + " BFMRemoteAndroid/1.0 BFMCellAndroid/1.0");

        webView.setWebViewClient(new WebViewClient() {{
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {{
                return false;
            }}

            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {{
                try {{
                    Uri u = request.getUrl();
                    if (u != null && "localhost".equals(u.getHost()) && u.getPort() == 18899 && "/cell.html".equals(u.getPath())) {{
                        InputStream is = getAssets().open("cell.html");
                        return new WebResourceResponse("text/html", "UTF-8", is);
                    }}
                }} catch (Exception e) {{
                    Log.w("BFMRemote", "Asset intercept failed", e);
                }}
                return super.shouldInterceptRequest(view, request);
            }}
        }});

        webView.setWebChromeClient(new WebChromeClient() {{
            @Override
            public boolean onShowFileChooser(WebView wv, ValueCallback<Uri[]> cb, FileChooserParams params) {{
                if (filePathCallback != null) {{
                    filePathCallback.onReceiveValue(null);
                }}
                filePathCallback = cb;
                if (params != null && params.isCaptureEnabled()) {{
                    return launchDirectCamera();
                }}
                Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("image/*");
                intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                try {{
                    startActivityForResult(Intent.createChooser(intent, "Select Meal Photo(s)"), REQ_FILE_CHOOSER);
                    return true;
                }} catch (Exception e) {{
                    Log.w("BFMRemote", "Gallery chooser failed", e);
                    filePathCallback = null;
                    return false;
                }}
            }}

            @Override
            public void onPermissionRequest(final PermissionRequest request) {{
                runOnUiThread(() -> {{
                    List<String> needed = new ArrayList<>();
                    for (String r : request.getResources()) {{
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)
                                && checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {{
                            needed.add(Manifest.permission.RECORD_AUDIO);
                        }}
                        if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(r)
                                && checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {{
                            needed.add(Manifest.permission.CAMERA);
                        }}
                    }}
                    if (needed.isEmpty()) {{
                        request.grant(request.getResources());
                    }} else {{
                        pendingWebPermission = request;
                        requestPermissions(needed.toArray(new String[0]), REQ_RUNTIME_PERMS);
                    }}
                }});
            }}

            @Override
            public boolean onJsAlert(WebView view, String url, String message, final JsResult result) {{
                new AlertDialog.Builder(MainActivity.this)
                    .setTitle("BFM Remote")
                    .setMessage(message)
                    .setPositiveButton(android.R.string.ok, (d, w) -> result.confirm())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }}

            @Override
            public boolean onJsConfirm(WebView view, String url, String message, final JsResult result) {{
                new AlertDialog.Builder(MainActivity.this)
                    .setTitle("BFM Remote")
                    .setMessage(message)
                    .setPositiveButton(android.R.string.ok, (d, w) -> result.confirm())
                    .setNegativeButton(android.R.string.cancel, (d, w) -> result.cancel())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }}

            @Override
            public boolean onJsPrompt(WebView view, String url, String message, String defaultValue, final JsPromptResult result) {{
                final EditText input = new EditText(MainActivity.this);
                input.setText(defaultValue != null ? defaultValue : "");
                new AlertDialog.Builder(MainActivity.this)
                    .setTitle("BFM Remote")
                    .setMessage(message)
                    .setView(input)
                    .setPositiveButton(android.R.string.ok, (d, w) -> result.confirm(input.getText().toString()))
                    .setNegativeButton(android.R.string.cancel, (d, w) -> result.cancel())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }}
        }});

        webView.loadUrl("http://localhost:18899/cell.html?server=http://{lan_ip}:8899&native=1");
    }}

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {{
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_RUNTIME_PERMS && pendingWebPermission != null) {{
            pendingWebPermission.grant(pendingWebPermission.getResources());
            pendingWebPermission = null;
        }} else if (requestCode == REQ_CAMERA_PERM) {{
            if (grantResults != null && grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {{
                launchDirectCamera();
            }} else if (filePathCallback != null) {{
                filePathCallback.onReceiveValue(null);
                filePathCallback = null;
            }}
        }}
    }}

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {{
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_CAMERA_CAPTURE && filePathCallback != null) {{
            Uri[] results = null;
            if (resultCode == RESULT_OK && pendingCameraUri != null) {{
                results = new Uri[] {{ pendingCameraUri }};
            }}
            pendingCameraUri = null;
            filePathCallback.onReceiveValue(results);
            filePathCallback = null;
        }} else if (requestCode == REQ_FILE_CHOOSER && filePathCallback != null) {{
            Uri[] results = null;
            if (resultCode == RESULT_OK && data != null) {{
                ClipData clip = data.getClipData();
                if (clip != null && clip.getItemCount() > 0) {{
                    results = new Uri[clip.getItemCount()];
                    for (int i = 0; i < clip.getItemCount(); i++) {{
                        results[i] = clip.getItemAt(i).getUri();
                    }}
                }} else if (data.getData() != null) {{
                    results = new Uri[] {{ data.getData() }};
                }}
            }}
            filePathCallback.onReceiveValue(results);
            filePathCallback = null;
        }}
    }}

    @Override
    public void onBackPressed() {{
        if (webView != null && webView.canGoBack()) {{
            webView.goBack();
        }} else {{
            super.onBackPressed();
        }}
    }}
}}
"""
    java_dir = os.path.join(BUILD_DIR, "src", "com", "bfm", "cell")
    os.makedirs(java_dir, exist_ok=True)
    with open(os.path.join(java_dir, "CellPhotoProvider.java"), "w", encoding="utf-8") as fp:
        fp.write(provider_java)
    with open(os.path.join(java_dir, "MainActivity.java"), "w", encoding="utf-8") as fp:
        fp.write(main_java)


def run_cmd(cmd, env):
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    return res.stdout.strip()


def build_apk():
    for sub in ("gen", "obj", "bin", "assets"):
        p = os.path.join(BUILD_DIR, sub)
        if os.path.exists(p):
            shutil.rmtree(p)
        os.makedirs(p, exist_ok=True)

    lan_ip = get_wifi_ip()
    print(f"[APK] Packaging BFM-Cell.apk (default home Wi-Fi server: http://{lan_ip}:8899)")
    render_cell_icons()
    write_android_sources(lan_ip)

    shutil.copy2(CELL_HTML_SRC, os.path.join(BUILD_DIR, "assets", "cell.html"))

    env = os.environ.copy()
    env["JAVA_HOME"] = os.path.join(WORKSPACE, "tools", "jdk17")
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

    run_cmd([
        javac, "--release", "8",
        "-classpath", ANDROID_JAR,
        "-d", os.path.join(BUILD_DIR, "obj"),
        *java_files,
    ], env)

    class_files = []
    for dp, _, fns in os.walk(os.path.join(BUILD_DIR, "obj")):
        for fn in fns:
            if fn.endswith(".class"):
                class_files.append(os.path.join(dp, fn))

    run_cmd([
        d8, "--min-api", "24",
        "--lib", ANDROID_JAR,
        "--output", os.path.join(BUILD_DIR, "bin"),
        *class_files,
    ], env)

    dex_path = os.path.join(BUILD_DIR, "bin", "classes.dex")
    with zipfile.ZipFile(base_apk, "a", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(dex_path, "classes.dex")

    run_cmd([zipalign, "-f", "-p", "4", base_apk, aligned_apk], env)

    if not os.path.exists(KEYSTORE_PATH):
        run_cmd([
            keytool, "-genkeypair", "-v",
            "-keystore", KEYSTORE_PATH,
            "-storepass", KEY_PASS,
            "-keypass", KEY_PASS,
            "-alias", KEY_ALIAS,
            "-keyalg", "RSA",
            "-keysize", "2048",
            "-validity", "10000",
            "-dname", "CN=BFM Cell, OU=Medical, O=BFM System, L=Sultan, ST=WA, C=US",
        ], env)

    run_cmd([
        apksigner, "sign",
        "--ks", KEYSTORE_PATH,
        "--ks-key-alias", KEY_ALIAS,
        "--ks-pass", f"pass:{KEY_PASS}",
        "--key-pass", f"pass:{KEY_PASS}",
        "--out", APK_OUT,
        aligned_apk,
    ], env)

    verify_out = run_cmd([apksigner, "verify", "--verbose", APK_OUT], env)
    with open(os.path.join(W11_DIR, ".apk_lan_ip"), "w", encoding="utf-8") as fp:
        fp.write(lan_ip)
    size_kb = os.path.getsize(APK_OUT) / 1024.0
    print(f"[OK] Built & signed {APK_OUT} ({size_kb:.1f} KB)")
    print(verify_out)


if __name__ == "__main__":
    build_apk()
