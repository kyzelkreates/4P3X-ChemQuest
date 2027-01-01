#!/usr/bin/env bash
# 4P3X AI™ · Kyzel Kreates™ · SPDX-License-Identifier: MIT
set -euo pipefail
umask 077

cd "$(dirname "$0")"
page=../index.html
tools="${BUILD_TOOLS:-${ANDROID_HOME:-}/build-tools/36.0.0}"
platform="${ANDROID_JAR:-${ANDROID_HOME:-}/platforms/android-36/android.jar}"
keys="${CHEMQUEST_KEY_DIR:-.private}"

if [[ ! -x "$tools/aapt2" || ! -r "$platform" ]]; then
    echo 'Set ANDROID_HOME or supply BUILD_TOOLS and ANDROID_JAR.' >&2
    exit 1
fi

python3 ../integrity.py
version=$(sed -n 's/.*android:versionName="\([^"]*\)".*/\1/p' src/AndroidManifest.xml)
[[ -n "$version" ]] && grep -qF "$version" "$page" || {
    echo 'The page version must match the Android manifest.' >&2
    exit 1
}

mkdir -p build
tmp=$(mktemp -d "$PWD/build/work-XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/"{assets,classes,dex}
cp "$page" "$tmp/assets/index.html"
"$tools/aapt2" compile --dir src/res -o "$tmp/resources.zip"
"$tools/aapt2" link -I "$platform" --manifest src/AndroidManifest.xml \
    -A "$tmp/assets" -o "$tmp/base.apk" "$tmp/resources.zip"

java -Xmx240m --module jdk.compiler/com.sun.tools.javac.Main \
    -encoding UTF-8 -source 8 -target 8 -Xlint:all,-options -Werror \
    -bootclasspath "$tools/core-lambda-stubs.jar:$platform" \
    -d "$tmp/classes" src/*.java

java -Xmx300m -cp "$tools/lib/d8.jar" com.android.tools.r8.D8 \
    --min-api 26 --lib "$platform" --output "$tmp/dex" \
    "$tmp"/classes/uk/co/kyzelkreates/chemquestcommunity/*.class
(cd "$tmp/dex" && zip -q -X "$tmp/base.apk" classes.dex)
"$tools/zipalign" -P 16 4 "$tmp/base.apk" "$tmp/aligned.apk"

# Only create a development certificate for a fresh local build.
if [[ -z "${CHEMQUEST_KEY_DIR:-}" && ! -e "$keys" ]]; then
    mkdir "$keys"
    openssl rand -hex 32 > "$keys/pass"
    keytool -genkeypair -keystore "$keys/test.p12" -alias chemquest \
        -storetype PKCS12 -keyalg RSA -keysize 3072 -validity 3650 \
        -storepass:file "$keys/pass" -dname "CN=4P3X AI Community, O=Kyzel Kreates"
fi
if [[ ! -s "$keys/test.p12" || ! -s "$keys/pass" ]]; then
    echo 'Signing files incomplete. Restore the original development key pair.' >&2
    exit 1
fi
apk="$tmp/ChemQuest.apk"
"$tools/apksigner" sign --ks "$keys/test.p12" --ks-pass "file:$keys/pass" \
    --ks-key-alias chemquest --v4-signing-enabled false --out "$apk" "$tmp/aligned.apk"
"$tools/apksigner" verify --verbose --print-certs "$apk"
"$tools/zipalign" -c -P 16 4 "$apk"
manifest=$("$tools/aapt2" dump xmltree "$apk" --file AndroidManifest.xml)
if grep -q 'uses-permission' <<<"$manifest"; then
    echo 'Unexpected permission.' >&2
    exit 1
fi
for field in allowBackup usesCleartextTraffic debuggable; do
    grep -q "$field(.*)=false" <<<"$manifest"
done
unzip -p "$apk" assets/index.html | cmp "$page" -
mv "$apk" build/ChemQuest.apk
sha256sum build/ChemQuest.apk
