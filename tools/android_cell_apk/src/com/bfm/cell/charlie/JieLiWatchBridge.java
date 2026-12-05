package com.bfm.cell.charlie;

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
