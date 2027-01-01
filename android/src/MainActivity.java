// 4P3X AI™ · Kyzel Kreates™ · SPDX-License-Identifier: MIT
package uk.co.kyzelkreates.chemquestcommunity;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.speech.tts.Voice;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Set;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Offline lesson viewer with optional speech from an installed English voice. */
public final class MainActivity extends Activity {
    // This origin keeps browser storage consistent across app updates.
    private static final String PAGE = "https://chemquest.invalid/index.html";
    private static final String BRIDGE = "LocalReader";
    private static final int MAX_CHARS = 2000;
    private static final int INIT_TIMEOUT_MS = 10000;
    private static final int SPEECH_TIMEOUT_MS = 180000;

    private final Handler main = new Handler(Looper.getMainLooper());
    private final Runnable timeout = () -> cancelReading(true);
    private FrameLayout frame;
    private WebView web;
    private boolean active;
    private TextToSpeech speech;
    private boolean ready;
    private int engineGeneration;
    private int requestSequence;
    private int pageToken;
    private String currentRequest;
    private String pendingText;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        frame = new FrameLayout(this);
        if (Build.VERSION.SDK_INT >= 30) {
            frame.setOnApplyWindowInsetsListener((view, insets) -> {
                android.graphics.Insets pad = insets.getInsets(
                        WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                view.setPadding(pad.left, pad.top, pad.right, pad.bottom);
                return insets;
            });
        }
        setContentView(frame);

        try {
            String html = readLessons();
            if (WebView.getCurrentWebViewPackage() == null) {
                failViewer();
                return;
            }
            web = new WebView(this);
            web.setBackgroundColor(0xFF07080B);
            frame.addView(web);
            configureViewer();
            web.loadDataWithBaseURL(PAGE, html, "text/html", "UTF-8", null);
        } catch (IOException | RuntimeException | LinkageError unavailable) {
            failViewer();
        }
    }

    private String readLessons() throws IOException {
        try (InputStream stream = getAssets().open("index.html")) {
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            byte[] block = new byte[8192];
            int count;
            while ((count = stream.read(block)) != -1) {
                bytes.write(block, 0, count);
            }
            return bytes.toString("UTF-8");
        }
    }

    private void configureViewer() {
        WebSettings settings = web.getSettings();
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setBlockNetworkLoads(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setGeolocationEnabled(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setSupportZoom(true);
        settings.setBuiltInZoomControls(true);
        settings.setDisplayZoomControls(false);
        settings.setDomStorageEnabled(true);
        settings.setJavaScriptEnabled(true);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return true;
            }

            @Override
            public WebResourceResponse shouldInterceptRequest(
                    WebView view, WebResourceRequest request) {
                return new WebResourceResponse(
                        "text/plain", "UTF-8", new ByteArrayInputStream(new byte[0]));
            }

            @Override
            public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                if (view == web) {
                    failViewer();
                }
                return true;
            }
        });
        web.addJavascriptInterface(new Reader(), BRIDGE);
    }

    private void failViewer() {
        active = false;
        removeViewer();
        cancelReading(false);
        try {
            new ReadingMode(readLessons()).show();
        } catch (IOException | JSONException malformed) {
            Toast.makeText(this, "ChemQuest could not open the lesson file.",
                    Toast.LENGTH_LONG).show();
            finish();
        }
    }

    private void removeViewer() {
        if (web != null) {
            WebView old = web;
            web = null;
            frame.removeView(old);
            old.destroy();
        }
    }

    /** WebView calls arrive off the main thread. All speech state belongs to the main thread. */
    public final class Reader {
        @JavascriptInterface
        public void read(String text, int id) {
            main.post(() -> startReading(text, id));
        }

        @JavascriptInterface
        public void stop() {
            main.post(() -> cancelReading(false));
        }
    }

    private void startReading(String text, int id) {
        if (web == null) {
            return;
        }
        cancelReading(false);
        pageToken = id;
        currentRequest = Integer.toString(++requestSequence);
        if (!active || text == null || text.trim().isEmpty() || text.length() > MAX_CHARS) {
            finishReading(true);
            return;
        }

        pendingText = text;
        if (ready) {
            speak();
            return;
        }

        // Queue the first lesson until the system speech service finishes connecting.
        main.postDelayed(timeout, INIT_TIMEOUT_MS);
        final int generation = ++engineGeneration;
        try {
            speech = new TextToSpeech(getApplicationContext(),
                    status -> main.post(() -> onSpeechReady(generation, status)));
        } catch (RuntimeException unavailable) {
            cancelReading(true);
        }
    }

    private static boolean isInstalledEnglish(Voice voice) {
        return voice != null && voice.getLocale() != null
                && "en".equals(voice.getLocale().getLanguage())
                && !voice.isNetworkConnectionRequired()
                && voice.getFeatures() != null
                && !voice.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED);
    }

    private void onSpeechReady(int generation, int status) {
        if (generation != engineGeneration || speech == null || currentRequest == null) {
            return;
        }
        try {
            if (status == TextToSpeech.SUCCESS
                    && speech.setOnUtteranceProgressListener(listener) == TextToSpeech.SUCCESS) {
                Set<Voice> voices = speech.getVoices();
                if (voices != null) {
                    for (Voice voice : voices) {
                        if (isInstalledEnglish(voice)
                                && speech.setVoice(voice) == TextToSpeech.SUCCESS) {
                            ready = true;
                            speak();
                            return;
                        }
                    }
                }
            }
        } catch (RuntimeException unavailable) {
            // A third-party speech engine can disconnect mid-query.
        }
        cancelReading(true);
    }

    private void speak() {
        main.removeCallbacks(timeout);
        main.postDelayed(timeout, SPEECH_TIMEOUT_MS);
        String text = pendingText;
        pendingText = null;
        try {
            if (active && speech != null && isInstalledEnglish(speech.getVoice())
                    && speech.speak(text, TextToSpeech.QUEUE_FLUSH, null, currentRequest)
                            == TextToSpeech.SUCCESS) {
                return;
            }
        } catch (RuntimeException unavailable) {
            // Restore the Listen control if the engine disappears.
        }
        cancelReading(true);
    }

    private final UtteranceProgressListener listener = new UtteranceProgressListener() {
        @Override
        public void onStart(String id) {}

        @Override
        public void onDone(String id) {
            complete(id, false);
        }

        @Override
        public void onStop(String id, boolean interrupted) {
            complete(id, false);
        }

        @Override
        @SuppressWarnings("deprecation") // Required abstract callback for older engines.
        public void onError(String id) {
            complete(id, true);
        }

        @Override
        public void onError(String id, int code) {
            complete(id, true);
        }

        private void complete(String id, boolean error) {
            main.post(() -> {
                if (id != null && id.equals(currentRequest)) {
                    if (error) {
                        cancelReading(true);
                    } else {
                        finishReading(false);
                    }
                }
            });
        }
    };

    private void finishReading(boolean error) {
        main.removeCallbacks(timeout);
        pendingText = null;
        if (currentRequest == null) {
            return;
        }
        currentRequest = null;
        if (web != null) {
            web.evaluateJavascript("if(typeof token==='number' && token===" + pageToken
                    + " && typeof ended==='function') ended(" + error + ")", null);
        }
    }

    private void cancelReading(boolean error) {
        boolean running = currentRequest != null;
        finishReading(error);
        if (speech == null) {
            return;
        }
        if (running) {
            try {
                speech.stop();
            } catch (RuntimeException disconnected) {
                ready = false;
            }
        }
        if (!ready || !active || error) {
            ++engineGeneration;
            ready = false;
            TextToSpeech old = speech;
            speech = null;
            try {
                old.shutdown();
            } catch (RuntimeException disconnected) {
                // The engine is already detached.
            }
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        active = web != null;
        if (active) {
            web.onResume();
        }
    }

    @Override
    protected void onPause() {
        active = false;
        cancelReading(false);
        if (web != null) {
            web.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        active = false;
        removeViewer();
        cancelReading(false);
        main.removeCallbacksAndMessages(null);
        super.onDestroy();
    }

    /** Text and self-checks for devices with no working Android WebView. */
    private final class ReadingMode {
        private static final int SILVER = 0xFFE7E8F0;
        private static final int LIME = 0xFFA6FF64;
        private static final int VIOLET = 0xFFC08DFF;
        private static final int GOLD = 0xFFF0CC83;
        private static final int BLACK = 0xFF07080B;

        private final SharedPreferences store = getSharedPreferences("reading", MODE_PRIVATE);
        private final ScrollView scroll = new ScrollView(MainActivity.this);
        private final LinearLayout body = new LinearLayout(MainActivity.this);
        private final JSONArray lessons;
        private final JSONObject profiles;
        private final String[] titles;
        private int position;
        private int checks;
        private TextView progress;

        private String dataBlock(String html, String id) throws JSONException {
            String marker = "<script id=\"" + id + "\" type=\"application/json\">";
            int start = html.indexOf(marker);
            int end = html.indexOf("</script>", start);
            if (start < 0 || end <= start + marker.length()) {
                throw new JSONException("Missing " + id);
            }
            return html.substring(start + marker.length(), end);
        }

        ReadingMode(String html) throws JSONException {
            lessons = new JSONArray(dataBlock(html, "lessons"));
            profiles = new JSONObject(dataBlock(html, "profiles"));
            if (lessons.length() == 0) {
                throw new JSONException("Empty course");
            }
            titles = new String[lessons.length()];
            for (int i = 0; i < titles.length; i++) {
                JSONObject lesson = lessons.getJSONObject(i);
                titles[i] = (i + 1) + ". " + lesson.getString("title");
                lesson.getString("explanation");
                JSONArray questions = lesson.getJSONArray("checks");
                for (int j = 0; j < 2; j++) {
                    String model = lesson.getJSONArray("compare").getString(j);
                    JSONObject profile = profiles.getJSONObject(model);
                    profile.getString("name");
                    profile.getString("formula");
                    profile.getString("shape");
                    profile.getString("note");
                    JSONObject question = questions.getJSONObject(j);
                    question.getString("question");
                    question.getString("answer");
                    JSONArray alternatives = question.getJSONArray("distractors");
                    alternatives.getString(0);
                    alternatives.getString(1);
                }
            }
            scroll.setBackgroundColor(BLACK);
            body.setOrientation(LinearLayout.VERTICAL);
            body.setPadding(dp(18), dp(12), dp(18), dp(24));
            scroll.addView(body);
        }

        void show() {
            frame.removeAllViews();
            frame.addView(scroll);
            open(Math.max(0, Math.min(titles.length - 1, store.getInt("lesson", 0))));
        }

        private int dp(int units) {
            return Math.round(units * getResources().getDisplayMetrics().density);
        }

        private TextView line(String value, int size, int colour) {
            TextView text = new TextView(MainActivity.this);
            text.setText(value);
            text.setTextColor(colour);
            text.setTextSize(size);
            text.setPadding(0, dp(7), 0, dp(7));
            text.setLineSpacing(dp(2), 1);
            if (size >= 19) {
                text.setTypeface(Typeface.DEFAULT_BOLD);
            }
            body.addView(text);
            return text;
        }

        private Button button(String title, int fill, View.OnClickListener action) {
            Button control = new Button(MainActivity.this);
            control.setAllCaps(false);
            control.setText(title);
            control.setTextSize(16);
            control.setTextColor(fill == VIOLET ? BLACK : SILVER);
            control.setGravity(Gravity.CENTER);
            control.setMinHeight(dp(48));
            control.setPadding(dp(12), dp(9), dp(12), dp(9));
            GradientDrawable surface = new GradientDrawable();
            surface.setColor(fill);
            surface.setCornerRadius(dp(12));
            surface.setStroke(dp(1), 0xFF63577A);
            control.setBackground(new android.graphics.drawable.RippleDrawable(
                    android.content.res.ColorStateList.valueOf(0x55D8BFFF), surface, null));
            control.setOnClickListener(action);
            return control;
        }

        private void addButton(Button control) {
            LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
            params.setMargins(0, dp(4), 0, dp(4));
            body.addView(control, params);
        }

        private void open(int index) {
            if (index < 0 || index >= titles.length) {
                return;
            }
            position = index;
            store.edit().putInt("lesson", index).apply();
            checks = store.getInt("checks_" + index, 0) & 3;
            body.removeAllViews();
            line("4P3X AI™ · Kyzel Kreates™", 14, GOLD);
            line("ChemQuest™ · Reading mode", 22, SILVER);
            line("Android WebView is unavailable. You can read and answer questions offline. "
                    + "3D models need WebView. Reading progress is saved separately.", 15, SILVER);
            progress = line("", 16, LIME);
            updateProgress();
            addButton(button("Lessons", VIOLET, v -> chooseLesson()));
            line(titles[index], 23, SILVER);
            JSONObject lesson = lessons.optJSONObject(index);
            line(lesson.optString("explanation"), 18, SILVER);
            JSONArray pair = lesson.optJSONArray("compare");
            for (int i = 0; i < 2; i++) {
                JSONObject profile = profiles.optJSONObject(pair.optString(i));
                line(profile.optString("name") + " · " + profile.optString("formula"), 19, GOLD);
                line(profile.optString("shape") + ". " + profile.optString("note"), 16, SILVER);
            }
            JSONArray questions = lesson.optJSONArray("checks");
            for (int i = 0; i < 2; i++) {
                addQuestion(questions.optJSONObject(i), i);
            }
            if (index > 0) {
                addButton(button("Previous", 0xFF272131, v -> open(index - 1)));
            }
            if (index + 1 < titles.length) {
                addButton(button("Next lesson", VIOLET, v -> open(index + 1)));
            } else {
                addButton(button("Review lessons", VIOLET, v -> chooseLesson()));
            }
            addButton(button("Clear reading progress", 0xFF272131, v ->
                    new AlertDialog.Builder(MainActivity.this)
                            .setMessage("Clear all reading mode answers and progress?")
                            .setNegativeButton("Cancel", null)
                            .setPositiveButton("Clear", (dialog, which) -> {
                                store.edit().clear().apply();
                                open(0);
                            }).show()));
            scroll.post(() -> scroll.scrollTo(0, 0));
        }

        private void updateProgress() {
            int count = 0;
            for (int i = 0; i < titles.length; i++) {
                if (store.getInt("checks_" + i, 0) == 3) {
                    count++;
                }
            }
            progress.setText(count + " / " + titles.length + " lessons complete");
        }

        private void chooseLesson() {
            String[] options = titles.clone();
            for (int i = 0; i < options.length; i++) {
                if (store.getInt("checks_" + i, 0) == 3) {
                    options[i] = "✓ " + options[i];
                }
            }
            new AlertDialog.Builder(MainActivity.this)
                    .setTitle("Lessons")
                    .setSingleChoiceItems(options, position, (dialog, which) -> {
                        dialog.dismiss();
                        open(which);
                    })
                    .setNegativeButton("Close", null)
                    .show();
        }

        private void addQuestion(JSONObject question, int index) {
            int bit = 1 << index;
            String answer = question.optString("answer");
            JSONArray other = question.optJSONArray("distractors");
            ArrayList<String> choices = new ArrayList<>();
            choices.add(answer);
            choices.add(other.optString(0));
            choices.add(other.optString(1));
            Collections.shuffle(choices);
            line("Check " + (index + 1) + " of 2", 15, VIOLET);
            line(question.optString("question"), 19, SILVER);
            TextView result = line((checks & bit) == 0 ? "Choose an answer." : "Previously correct.",
                    16, LIME);
            result.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
            for (String option : choices) {
                addButton(button(option, 0xFF1D1A27, view -> {
                    if (answer.equals(option)) {
                        checks |= bit;
                        store.edit().putInt("checks_" + position, checks).apply();
                        updateProgress();
                        result.setTextColor(LIME);
                        result.setText(checks == 3 ? "Correct. Lesson complete." : "Correct.");
                    } else {
                        result.setTextColor(GOLD);
                        result.setText("Try again. Read the explanation above.");
                    }
                    result.requestRectangleOnScreen(new android.graphics.Rect(
                            0, 0, result.getWidth(), result.getHeight()));
                }));
            }
        }
    }
}
