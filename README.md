# 4P3X ChemQuest™ Community Edition

![Ethanol in the Obsidian viewer. ChemQuest Community Edition has 30 offline lessons and 17 models.](ChemQuest.png)

**4P3X AI™ · Kyzel Kreates™**  ·  Obsidian beta 4  ·  [MIT licence](LICENSE)

**[Play ChemQuest now](https://kyzelkreates.github.io/4P3X-ChemQuest/)** · **[Solve this week’s molecular mystery](https://kyzelkreates.github.io/4P3X-ChemQuest/explore.html#mystery)**

**Three atoms, two shapes.** Why is water bent and carbon dioxide straight? In lesson 11, turn both models and check the bond angles. [Discuss the two shapes on GitHub](https://github.com/kyzelkreates/4P3X-ChemQuest/discussions/3).

[Teacher pack (PDF)](ChemQuest-Teacher-Pack.pdf) · [Teacher pack (plain text)](ChemQuest-Teacher-Pack.txt) · [Explore the models and films](https://kyzelkreates.github.io/4P3X-ChemQuest/explore.html)

**[Download ChemQuest for offline use](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Obsidian-beta4.html)** · [Watch the 60-second trailer](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Trailer-60s.mp4) · [Release notes](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/tag/v1.0.0-beta.4)

All 30 lessons, 17 molecular models and 60 self-check questions fit in one free HTML file. No account, adverts or server required. All lessons are available from the start.

## Try one lesson

Save the HTML download and open it in a current browser with JavaScript enabled. You can also download [index.html](index.html) using GitHub’s **Download raw file** control. Both files are identical. The Android version is available as source for local builds.

1. Choose a lesson from **Lessons**. The menu shows a tick for each completed lesson.
2. Drag the model, use **Turn** and **Tilt** or focus the canvas and use the arrow keys. Tap an atom or press Enter to identify it. Home restores the starting view.
3. Select **Space fill** to see an illustrative surface. Switch it off to count bonds. Use model notes for a text description. Nine models include a diagram showing a bond angle in its own plane.
4. Answer both checks correctly to complete a lesson. You can retry or move freely between lessons.

| Lessons | Topic |
| --- | --- |
| 01–05 | Atoms and formulas |
| 06–10 | Covalent bonds |
| 11–15 | Molecular shapes |
| 16–20 | Polarity and attractions |
| 21–25 | Carbon chemistry |
| 26–30 | Amounts and mass |

These are simplified teaching models. Sizes, distances and shapes are illustrative. The activities are for use on screen. Independent scientific review and physical-device testing remain open.

## Help test the beta

We’re looking for **adult volunteers**. One lesson or one device report helps. Please leave out names, contact details, photos of learners and device identifiers.

| Can you help with… | Try this | Send your findings |
| --- | --- | --- |
| Science review | Pick a lesson from the [review queue](REVIEW.md). Check the models, explanation and both answers against a reference. | [Open a science review](https://github.com/kyzelkreates/4P3X-ChemQuest/issues/new?template=science.yml) |
| Device testing | Save the file on a phone or tablet, switch to aeroplane mode and finish a lesson. Does your tick survive reopening the file? | [Report a device test](https://github.com/kyzelkreates/4P3X-ChemQuest/issues/new?template=device.yml) |

See the [volunteer guide](CONTRIBUTING.md) for accessibility and offline checks. Send sensitive findings through the [security contact](SECURITY.md).

## See ChemQuest in action

![A ball-and-stick model of ethanol makes one complete turn in the ChemQuest viewer.](Ethanol.gif)

[Lesson demo · 30s](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Demo-30s.mp4) · [Why tilt matters · 15s](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Short-15s.mp4) · [Going offline · 20s](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Offline-20s.mp4) · [Join the review · 30s](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Community-30s.mp4)

[Education press kit (PDF)](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Community-Education-Press-Kit.pdf) · [Media pack (ZIP)](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/ChemQuest-Community-Beta4-Media.zip)

The films include Emma’s synthetic British English narration and visible captions. They combine app views, browser simulations and animated model illustrations. Extract the media pack and open `Start.html` for the films, transcripts, subtitle files, screenshots and artwork.

## Progress and speech

The app keeps lesson position and completion marks locally when storage is available. Browser storage can depend on the file path. Clearing data or uninstalling can erase progress. Reading mode keeps its own local record on Android. Its clear button affects only that record. The 3D viewer and Listen control require WebView. The Community app does not collect names, send analytics or request internet access.

**Listen** uses an installed English voice marked local by the device. No voice files are bundled. Availability and pronunciation vary. A hosting provider may log visits if you choose to open an online copy.

The Android source includes a separate reading mode with the same explanations, molecule descriptions and checks if WebView is unavailable.

## Contact Kyzel

[Kyzel Kreates™](https://kyzelkreates.co.uk) · [4P3X AI™](https://4p3x.uk) · [4P3X Verse™](https://4p3xverse.co.uk) · [4P3X SafeSpark™](https://4p3xsafespark.co.uk)

[contact@kyzelkreates.co.uk](mailto:contact@kyzelkreates.co.uk) · Mobile **+44 7513 621668**

## Development

The offline HTML is the browser source. The `lessons` JSON array holds the activities, model pairs and checks. The `profiles` object supplies the name, formula, shape and description of each molecule. Keep the order stable so saved lesson numbers remain valid. Each check has one answer and two distractors. Both Android modes use the same records.

Run `python3 integrity.py` to check the page. After reviewing intentional script or style edits, use `python3 integrity.py --update` to refresh the content policy. This checks consistency within the page. Compare downloads with the [release SHA-256 checksums](https://github.com/kyzelkreates/4P3X-ChemQuest/releases/download/v1.0.0-beta.4/SHA256SUMS.txt).

With Python 3, Playwright and Chromium installed, run the following from the project root. Set `CHROMIUM` to an existing Chromium executable if needed.

```sh
python3 test.py
python3 model_test.py
python3 fidelity_test.py
python3 session_test.py
```

For a local Android test build, use Linux, JDK 17 or 21, Python 3, Android SDK platform 36, Build Tools 36.0.0, OpenSSL, zip and unzip. Set `ANDROID_HOME` and run `bash android/build.sh`. The resulting `android/build/ChemQuest.apk` targets Android 8 or later. Keep your local signing files out of version control. Updates require the same application ID and signing key.

## Licence

The Community code, lessons, diagrams and documentation use the [MIT licence](LICENSE). The Android build script adapts Kyzel Kreates™ 4P3X Bridge™ code under MIT. Retain the licence and copyright notice when redistributing. No trademark rights or endorsement are granted.

The Community Edition is free. Kyzel Kreates™ may use MIT contributions in separate commercial editions.

The promotional videos, soundtrack, narration and branded campaign artwork are separate from the MIT-licensed software. Contact Kyzel Kreates™ about reuse of those media.
