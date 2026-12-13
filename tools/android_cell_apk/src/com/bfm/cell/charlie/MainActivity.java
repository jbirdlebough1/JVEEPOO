package com.bfm.cell.charlie;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkRequest;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.speech.RecognizerIntent;
import android.util.Base64;
import android.util.Log;
import android.view.Window;
import android.webkit.JavascriptInterface;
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
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.List;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private static final int REQ_FILE_CHOOSER = 1001;
    private static final int REQ_RUNTIME_PERMS = 1002;
    private static final int REQ_CAMERA_CAPTURE = 1003;
    private static final int REQ_CAMERA_PERM = 1004;
    private static final int REQ_SPEECH_INPUT = 1005;
    private static final int REQ_SPEECH_PERM = 1006;
    private WebView webView;
    private ConnectivityManager connectivityManager;
    private ConnectivityManager.NetworkCallback wifiCallback;
    private ValueCallback<Uri[]> filePathCallback;
    private PermissionRequest pendingWebPermission;
    private Uri pendingCameraUri;
    private String pendingSpeechTargetId = "txtMealInput";

    private void launchAndroidSpeechNow() {
        try {
            Intent spIntent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            spIntent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            spIntent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US");
            spIntent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak meal or how you feel...");
            startActivityForResult(spIntent, REQ_SPEECH_INPUT);
        } catch (Exception e) {
            Log.w("BFMRemote", "Speech recognition unavailable", e);
        }
    }

    public class BFMAndroidBridge {
        @JavascriptInterface
        public void startSpeech(final String targetFieldId) {
            runOnUiThread(() -> {
                pendingSpeechTargetId = (targetFieldId != null && !targetFieldId.isEmpty()) ? targetFieldId : "txtMealInput";
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M
                        && checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                    requestPermissions(new String[] { Manifest.permission.RECORD_AUDIO }, REQ_SPEECH_PERM);
                    return;
                }
                launchAndroidSpeechNow();
            });
        }

        @JavascriptInterface
        public boolean askGeminiApp(final String promptText, final String photoDataUrl) {
            try {
                ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
                if (cm != null && promptText != null) {
                    cm.setPrimaryClip(ClipData.newPlainText("BFM Nutrition Prompt", promptText));
                }
                Intent sendIntent = new Intent(Intent.ACTION_SEND);
                sendIntent.putExtra(Intent.EXTRA_TEXT, promptText != null ? promptText : "");
                if (photoDataUrl != null && photoDataUrl.contains("base64,")) {
                    String b64 = photoDataUrl.substring(photoDataUrl.indexOf("base64,") + 7);
                    byte[] imgBytes = Base64.decode(b64, Base64.DEFAULT);
                    File photosDir = new File(getCacheDir(), "photos");
                    if (!photosDir.exists()) photosDir.mkdirs();
                    File outFile = new File(photosDir, "gemini_share_" + System.currentTimeMillis() + ".jpg");
                    FileOutputStream fos = new FileOutputStream(outFile);
                    fos.write(imgBytes);
                    fos.close();
                    Uri shareUri = Uri.parse("content://com.bfm.cell.charlie.photos/" + outFile.getName());
                    sendIntent.setType("image/jpeg");
                    sendIntent.putExtra(Intent.EXTRA_STREAM, shareUri);
                    sendIntent.setClipData(ClipData.newRawUri("meal_photo", shareUri));
                    sendIntent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                } else {
                    sendIntent.setType("text/plain");
                }
                Intent targeted = new Intent(sendIntent);
                targeted.setPackage("com.google.android.apps.bard");
                if (targeted.resolveActivity(getPackageManager()) != null) {
                    startActivity(targeted);
                } else {
                    startActivity(Intent.createChooser(sendIntent, "Ask Google Gemini"));
                }
                return true;
            } catch (Exception e) {
                Log.w("BFMRemote", "askGeminiApp failed", e);
                return false;
            }
        }

        @JavascriptInterface
        public boolean isWifiConnected() {
            try {
                if (connectivityManager == null) {
                    connectivityManager = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
                }
                if (connectivityManager == null) return false;
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                    Network activeNet = connectivityManager.getActiveNetwork();
                    if (activeNet == null) return false;
                    NetworkCapabilities caps = connectivityManager.getNetworkCapabilities(activeNet);
                    return caps != null && caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI);
                }
                return true;
            } catch (Exception e) {
                Log.w("BFMRemote", "isWifiConnected check failed", e);
                return false;
            }
        }

        @JavascriptInterface
        public String getBundledGeminiKey() {
            try {
                InputStream is = getAssets().open("gemini_key.local");
                ByteArrayOutputStream baos = new ByteArrayOutputStream();
                byte[] buf = new byte[1024];
                int n;
                while ((n = is.read(buf)) > 0) baos.write(buf, 0, n);
                is.close();
                return new String(baos.toByteArray(), "UTF-8").trim();
            } catch (Exception e) {
                return "";
            }
        }
    }

    private boolean launchDirectCamera() {
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M
                    && checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(new String[] { Manifest.permission.CAMERA }, REQ_CAMERA_PERM);
                return true;
            }
            File photosDir = new File(getCacheDir(), "photos");
            if (!photosDir.exists()) {
                photosDir.mkdirs();
            }
            File photoFile = new File(photosDir, "meal_" + System.currentTimeMillis() + ".jpg");
            pendingCameraUri = Uri.parse("content://com.bfm.cell.charlie.photos/" + photoFile.getName());
            Intent capIntent = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
            capIntent.putExtra(MediaStore.EXTRA_OUTPUT, pendingCameraUri);
            capIntent.setClipData(ClipData.newRawUri("meal_photo", pendingCameraUri));
            capIntent.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivityForResult(capIntent, REQ_CAMERA_CAPTURE);
            return true;
        } catch (Exception e) {
            Log.w("BFMRemote", "Direct camera launch failed", e);
            if (filePathCallback != null) {
                filePathCallback.onReceiveValue(null);
                filePathCallback = null;
            }
            pendingCameraUri = null;
            return false;
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
            getWindow().setStatusBarColor(0xFF091428);
            getWindow().setNavigationBarColor(0xFF091428);
        }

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
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
            s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        }
        s.setUserAgentString(s.getUserAgentString() + " BFMRemoteAndroid/1.0 BFMCellAndroid/1.0");
        webView.addJavascriptInterface(new BFMAndroidBridge(), "BFMAndroid");

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return false;
            }

            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                try {
                    Uri u = request.getUrl();
                    if (u != null && "localhost".equals(u.getHost()) && u.getPort() == 18999 && "/cell.html".equals(u.getPath())) {
                        InputStream is = getAssets().open("cell.html");
                        return new WebResourceResponse("text/html", "UTF-8", is);
                    }
                } catch (Exception e) {
                    Log.w("BFMRemote", "Asset intercept failed", e);
                }
                return super.shouldInterceptRequest(view, request);
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView wv, ValueCallback<Uri[]> cb, FileChooserParams params) {
                if (filePathCallback != null) {
                    filePathCallback.onReceiveValue(null);
                }
                filePathCallback = cb;
                if (params != null && params.isCaptureEnabled()) {
                    return launchDirectCamera();
                }
                Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("image/*");
                intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                try {
                    startActivityForResult(Intent.createChooser(intent, "Select Meal Photo(s)"), REQ_FILE_CHOOSER);
                    return true;
                } catch (Exception e) {
                    Log.w("BFMRemote", "Gallery chooser failed", e);
                    filePathCallback = null;
                    return false;
                }
            }

            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> {
                    List<String> needed = new ArrayList<>();
                    for (String r : request.getResources()) {
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)
                                && checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                            needed.add(Manifest.permission.RECORD_AUDIO);
                        }
                        if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(r)
                                && checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                            needed.add(Manifest.permission.CAMERA);
                        }
                    }
                    if (needed.isEmpty()) {
                        request.grant(request.getResources());
                    } else {
                        pendingWebPermission = request;
                        requestPermissions(needed.toArray(new String[0]), REQ_RUNTIME_PERMS);
                    }
                });
            }

            @Override
            public boolean onJsAlert(WebView view, String url, String message, final JsResult result) {
                new AlertDialog.Builder(MainActivity.this)
                    .setTitle("BFM Remote")
                    .setMessage(message)
                    .setPositiveButton(android.R.string.ok, (d, w) -> result.confirm())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }

            @Override
            public boolean onJsConfirm(WebView view, String url, String message, final JsResult result) {
                new AlertDialog.Builder(MainActivity.this)
                    .setTitle("BFM Remote")
                    .setMessage(message)
                    .setPositiveButton(android.R.string.ok, (d, w) -> result.confirm())
                    .setNegativeButton(android.R.string.cancel, (d, w) -> result.cancel())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }

            @Override
            public boolean onJsPrompt(WebView view, String url, String message, String defaultValue, final JsPromptResult result) {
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
            }
        });

        webView.loadUrl("http://localhost:18999/cell.html?server=http://192.168.12.207:8999&native=1");

        try {
            connectivityManager = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (connectivityManager != null && Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
                NetworkRequest wifiReq = new NetworkRequest.Builder()
                    .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
                    .build();
                wifiCallback = new ConnectivityManager.NetworkCallback() {
                    @Override
                    public void onAvailable(Network network) {
                        runOnUiThread(() -> {
                            if (webView != null) {
                                webView.evaluateJavascript(
                                    "if (typeof window.onAndroidWifiConnected === 'function') window.onAndroidWifiConnected();", null);
                            }
                        });
                    }

                    @Override
                    public void onCapabilitiesChanged(Network network, NetworkCapabilities caps) {
                        if (caps != null && caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) {
                            runOnUiThread(() -> {
                                if (webView != null) {
                                    webView.evaluateJavascript(
                                        "if (typeof window.onAndroidWifiConnected === 'function') window.onAndroidWifiConnected();", null);
                                }
                            });
                        }
                    }
                };
                connectivityManager.registerNetworkCallback(wifiReq, wifiCallback);
            }
        } catch (Exception netEx) {
            Log.w("BFMRemote", "Wi-Fi NetworkCallback registration failed", netEx);
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (webView != null) {
            webView.post(() -> webView.evaluateJavascript(
                "if (typeof window.triggerAutoWifiSyncCheck === 'function') window.triggerAutoWifiSyncCheck(); else if (typeof checkHostConnection === 'function') checkHostConnection(true);", null));
        }
    }

    @Override
    protected void onDestroy() {
        try {
            if (connectivityManager != null && wifiCallback != null) {
                connectivityManager.unregisterNetworkCallback(wifiCallback);
                wifiCallback = null;
            }
        } catch (Exception e) {
            Log.w("BFMRemote", "Wi-Fi NetworkCallback unregister failed", e);
        }
        super.onDestroy();
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_RUNTIME_PERMS && pendingWebPermission != null) {
            pendingWebPermission.grant(pendingWebPermission.getResources());
            pendingWebPermission = null;
        } else if (requestCode == REQ_CAMERA_PERM) {
            if (grantResults != null && grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                launchDirectCamera();
            } else if (filePathCallback != null) {
                filePathCallback.onReceiveValue(null);
                filePathCallback = null;
            }
        } else if (requestCode == REQ_SPEECH_PERM) {
            if (grantResults != null && grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                launchAndroidSpeechNow();
            }
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_SPEECH_INPUT) {
            if (resultCode == RESULT_OK && data != null) {
                ArrayList<String> matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
                if (matches != null && !matches.isEmpty() && webView != null) {
                    String spoken = matches.get(0);
                    String tid = pendingSpeechTargetId != null ? pendingSpeechTargetId : "txtMealInput";
                    webView.post(() -> webView.evaluateJavascript(
                        "window.onAndroidSpeechResult && window.onAndroidSpeechResult(" + JSONObject.quote(tid) + "," + JSONObject.quote(spoken) + ")",
                        null
                    ));
                }
            }
        } else if (requestCode == REQ_CAMERA_CAPTURE && filePathCallback != null) {
            Uri[] results = null;
            if (resultCode == RESULT_OK && pendingCameraUri != null) {
                results = new Uri[] { pendingCameraUri };
            }
            pendingCameraUri = null;
            filePathCallback.onReceiveValue(results);
            filePathCallback = null;
        } else if (requestCode == REQ_FILE_CHOOSER && filePathCallback != null) {
            Uri[] results = null;
            if (resultCode == RESULT_OK && data != null) {
                ClipData clip = data.getClipData();
                if (clip != null && clip.getItemCount() > 0) {
                    results = new Uri[clip.getItemCount()];
                    for (int i = 0; i < clip.getItemCount(); i++) {
                        results[i] = clip.getItemAt(i).getUri();
                    }
                } else if (data.getData() != null) {
                    results = new Uri[] { data.getData() };
                }
            }
            filePathCallback.onReceiveValue(results);
            filePathCallback = null;
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }
}
