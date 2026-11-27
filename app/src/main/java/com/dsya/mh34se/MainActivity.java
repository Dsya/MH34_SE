package com.dsya.mh34se;

import android.annotation.SuppressLint;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.AssetManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.os.Process;
import android.text.TextUtils;
import android.util.Base64;
import android.util.Log;
import android.view.ViewGroup;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import androidx.activity.OnBackPressedCallback;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.appcompat.app.AlertDialog;
import androidx.appcompat.app.AppCompatActivity;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

public class MainActivity extends AppCompatActivity {
    private static int port = 0;

    private WebView web;
    private String injectJs = "";
    private ValueCallback<Uri[]> chooserCb;
    private volatile ByteArrayOutputStream pending;
    private volatile String pendingName = "user1";
    private ActivityResultLauncher<Intent> pickLauncher;
    private ActivityResultLauncher<Intent> saveLauncher;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#14120F"));
        setContentView(web, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        try (InputStream in = getAssets().open("inject.js")) {
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
            injectJs = new String(bo.toByteArray(), StandardCharsets.UTF_8);
        } catch (Exception ignored) { }

        pickLauncher = registerForActivityResult(new ActivityResultContracts.StartActivityForResult(), r -> {
            if (chooserCb == null) return;
            Uri[] res = WebChromeClient.FileChooserParams.parseResult(r.getResultCode(), r.getData());
            chooserCb.onReceiveValue(res);
            chooserCb = null;
        });
        saveLauncher = registerForActivityResult(new ActivityResultContracts.StartActivityForResult(), r -> {
            byte[] data = pending == null ? null : pending.toByteArray();
            pending = null;
            Intent d = r.getData();
            if (r.getResultCode() != RESULT_OK || d == null || d.getData() == null || data == null) {
                toast("Simpan dibatalkan");
                return;
            }
            try (OutputStream os = getContentResolver().openOutputStream(d.getData(), "wt")) {
                if (os == null) throw new Exception("tidak bisa membuka file");
                os.write(data);
                toast("Tersimpan");
            } catch (Exception e) {
                toast("Gagal simpan: " + e.getMessage());
            }
        });

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        web.addJavascriptInterface(new Bridge(), "MHBridge");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return !"127.0.0.1".equals(r.getUrl().getHost());
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                v.evaluateJavascript(injectJs, null);
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView w, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (chooserCb != null) chooserCb.onReceiveValue(null);
                chooserCb = cb;
                try {
                    pickLauncher.launch(p.createIntent());
                } catch (Exception e) {
                    chooserCb = null;
                    cb.onReceiveValue(null);
                    return false;
                }
                return true;
            }
        });

        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                new AlertDialog.Builder(MainActivity.this)
                        .setTitle("Keluar?")
                        .setMessage("Perubahan yang belum diunduh akan hilang.")
                        .setPositiveButton("Keluar", (d, w) -> {
                            finishAndRemoveTask();
                            Process.killProcess(Process.myPid());
                        })
                        .setNegativeButton("Batal", null)
                        .show();
            }
        });

        final Context app = getApplicationContext();
        new Thread(() -> {
            try {
                final int p = startServer(app);
                runOnUiThread(() -> web.loadUrl("http://127.0.0.1:" + p + "/"));
            } catch (Throwable t) {
                final String m = Log.getStackTraceString(t);
                runOnUiThread(() -> web.loadDataWithBaseURL(null,
                        "<pre style='color:#f88;white-space:pre-wrap'>" + TextUtils.htmlEncode(m) + "</pre>",
                        "text/html", "utf-8", null));
            }
        }).start();
    }

    private void toast(String m) {
        Toast.makeText(this, m, Toast.LENGTH_LONG).show();
    }

    private static synchronized int startServer(Context c) throws Exception {
        if (port != 0) return port;
        File icons = new File(c.getFilesDir(), "icon");
        copyIcons(c, icons);
        if (!Python.isStarted()) Python.start(new AndroidPlatform(c));
        PyObject m = Python.getInstance().getModule("android_main");
        port = m.callAttr("start", icons.getAbsolutePath()).toInt();
        return port;
    }

    private static void copyIcons(Context c, File dir) throws Exception {
        long t = c.getPackageManager().getPackageInfo(c.getPackageName(), 0).lastUpdateTime;
        SharedPreferences sp = c.getSharedPreferences("mh34se", Context.MODE_PRIVATE);
        AssetManager am = c.getAssets();
        String[] list = am.list("icon");
        if (list == null) return;
        String[] have = dir.list();
        if (sp.getLong("icons_t", -1) == t && have != null && have.length >= list.length) return;
        dir.mkdirs();
        byte[] buf = new byte[8192];
        for (String f : list) {
            try (InputStream in = am.open("icon/" + f);
                 OutputStream out = new FileOutputStream(new File(dir, f))) {
                int n;
                while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            }
        }
        sp.edit().putLong("icons_t", t).apply();
    }

    private class Bridge {
        @JavascriptInterface
        public void begin(String name) {
            pending = new ByteArrayOutputStream();
            pendingName = (name == null || name.trim().isEmpty()) ? "user1" : name.trim();
        }

        @JavascriptInterface
        public void chunk(String b64) {
            try {
                byte[] d = Base64.decode(b64, Base64.DEFAULT);
                ByteArrayOutputStream p = pending;
                if (p != null) p.write(d, 0, d.length);
            } catch (Exception ignored) { }
        }

        @JavascriptInterface
        public void end() {
            runOnUiThread(() -> {
                Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("application/octet-stream");
                i.putExtra(Intent.EXTRA_TITLE, pendingName);
                try {
                    saveLauncher.launch(i);
                } catch (Exception e) {
                    toast("Gagal membuka dialog simpan");
                }
            });
        }
    }
}
