package com.bfm.cell.charlie;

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

public class MainActivity extends Activity {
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

    public class BFMCharlieBridge {
        @JavascriptInterface
        public void startSpeech(final String targetFieldId) {
            runOnUiThread(() -> {
                pendingSpeechTargetId = (targetFieldId != null && !targetFieldId.isEmpty()) ? targetFieldId : "txtMealInput";
                try {
                    Intent spIntent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
                    spIntent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
                    spIntent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "en-US");
                    startActivityForResult(spIntent, REQ_SPEECH_INPUT);
                } catch (Exception e) {
                    Log.w("BFMCharlie", "Speech unavailable", e);
                }
            });
        }

        @JavascriptInterface
        public void jlConnect(final String mac) {
            jieliBridge.connect(mac);
        }

        @JavascriptInterface
        public void jlListDials() {
            jieliBridge.refreshDialSlots();
        }

        @JavascriptInterface
        public void jlUploadCloudDial(final String watchUrl, final String dialName) {
            jieliBridge.uploadCloudDialFromUrl(watchUrl, dialName);
        }

        @JavascriptInterface
        public void jlUploadPhotoDial(final String bigUrl, final String thumbUrl, final int timePos, final int upW, final int downW, final int rgb888) {
            jieliBridge.uploadPhotoDialFromUrls(bigUrl, thumbUrl, timePos, upW, downW, rgb888);
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        requestWindowFeature(Window.FEATURE_NO_TITLE);

        List<String> reqPerms = new ArrayList<>();
        String[] cand = Build.VERSION.SDK_INT >= 31
            ? new String[] { Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO, Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT }
            : new String[] { Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO, Manifest.permission.ACCESS_FINE_LOCATION };
        for (String p : cand) {
            if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) reqPerms.add(p);
        }
        if (!reqPerms.isEmpty()) requestPermissions(reqPerms.toArray(new String[0]), REQ_RUNTIME_PERMS);

        webView = new WebView(this);
        setContentView(webView);
        WebSettings ws = webView.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        ws.setAllowFileAccess(true);

        jieliBridge = new JieLiWatchBridge(this, jsonEvent -> {
            if (webView != null) {
                webView.post(() -> webView.evaluateJavascript(
                    "window.onCharlieJieLiEvent && window.onCharlieJieLiEvent(" + JSONObject.quote(jsonEvent) + ")", null));
            }
        });

        webView.addJavascriptInterface(new BFMCharlieBridge(), "BFMAndroid");
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri u = request.getUrl();
                if (u != null && "localhost".equals(u.getHost()) && u.getPort() == 18999 && "/cell.html".equals(u.getPath())) {
                    try {
                        InputStream is = getAssets().open("cell.html");
                        return new WebResourceResponse("text/html", "UTF-8", is);
                    } catch (Exception ignored) {}
                }
                return super.shouldInterceptRequest(view, request);
            }
        });
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                pendingWebPermission = request;
                runOnUiThread(() -> request.grant(request.getResources()));
            }
            @Override
            public boolean onShowFileChooser(WebView wv, ValueCallback<Uri[]> cb, FileChooserParams params) {
                filePathCallback = cb;
                Intent pick = new Intent(Intent.ACTION_GET_CONTENT);
                pick.setType("image/*");
                startActivityForResult(Intent.createChooser(pick, "Choose Photo"), REQ_FILE_CHOOSER);
                return true;
            }
        });
        webView.loadUrl("http://localhost:18999/cell.html?server=http://192.168.12.207:8999&native=1&charlie=1");
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (webView != null) {
            webView.post(() -> webView.evaluateJavascript("if (typeof checkHostConnection === 'function') checkHostConnection();", null));
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == REQ_SPEECH_INPUT && resultCode == RESULT_OK && data != null) {
            ArrayList<String> matches = data.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if (matches != null && !matches.isEmpty() && webView != null) {
                String spoken = matches.get(0);
                webView.post(() -> webView.evaluateJavascript(
                    "window.onAndroidSpeechResult && window.onAndroidSpeechResult(" + JSONObject.quote(pendingSpeechTargetId) + "," + JSONObject.quote(spoken) + ")", null));
            }
        } else if (requestCode == REQ_FILE_CHOOSER && filePathCallback != null) {
            Uri[] res = (resultCode == RESULT_OK && data != null && data.getData() != null) ? new Uri[] { data.getData() } : null;
            filePathCallback.onReceiveValue(res);
            filePathCallback = null;
        }
    }
}
