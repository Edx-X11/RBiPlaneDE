#!/usr/bin/env bash
# Runs inside an Arch Linux container in CI (see .github/workflows/):
#
#   docker run --device /dev/udmabuf -v "$PWD:/src" ghcr.io/archlinux/archlinux:latest bash /src/tests/ci-arch.sh MODE
#
#   test     install Plasma, check the QML, run RBiPlaneDE in Plasma and check it
#   release  the same, then make the release files in /src/out/release and publish them
#   site     the same, then build the website into /src/_site
#
# /dev/udmabuf lets KWin draw with OpenGL in software, so it composites and blurs.
set -euo pipefail
MODE="${1:-test}"
cd /src
mkdir -p out

pacman -Syu --noconfirm --needed git python python-pillow python-numpy python-dbus python-markdown \
    plasma-workspace plasma-desktop kwin spectacle konsole dolphin breeze breeze-icons sddm plymouth \
    qt6-declarative qt6-tools xorg-xwayland mesa noto-fonts dbus libcap base-devel github-cli >/dev/null
if pacman -Si aurorae >/dev/null 2>&1; then pacman -S --noconfirm --needed aurorae >/dev/null; fi
pacman -Q plasma-workspace kwin sddm mesa
# KWin asks for a scheduling capability a container cannot give; drop the request
setcap -r /usr/bin/kwin_wayland || true
if [ -e /dev/udmabuf ]; then chmod 666 /dev/udmabuf; fi

if [ "$MODE" = release ]; then
    # stamp the release number into the theme files before anything is installed
    v="$(cat VERSION).${GITHUB_RUN_NUMBER:?}"
    echo "$v" > VERSION
    python3 tools/build.py
    python3 tests/test_themes.py
fi

echo "== QML"
for f in themes/look-and-feel/*/contents/splash/Splash.qml themes/sddm/rbiplane/Main.qml \
         themes/plasma/wallpapers/*/contents/ui/*.qml; do
    /usr/lib/qt6/bin/qmllint "$f" > /tmp/qmllint.txt 2>&1 || true
    if grep -qiE "syntax error|expected token|unexpected token" /tmp/qmllint.txt; then
        echo "QML syntax error in $f"; cat /tmp/qmllint.txt; exit 1
    fi
    echo "ok $f"
done

echo "== The window frame as KSvg draws it (no KWin in between)"
pacman -S --noconfirm --needed cmake ksvg extra-cmake-modules >/dev/null
cmake -S tests/framedump -B /tmp/framedump -DCMAKE_BUILD_TYPE=Release >/dev/null
cmake --build /tmp/framedump >/dev/null
mkdir -p out/session
QT_QPA_PLATFORM=offscreen /tmp/framedump/framedump "$PWD/themes/aurorae/RBiPlaneAero/decoration.svg" out/session/framedump.png 360 240

echo "== Plasma session"
mv out/session/framedump.png /tmp/framedump.png
rm -rf out/session
bash tests/plasma-session.sh /src/out/session
cp /tmp/framedump.png out/session/framedump.png
python3 tests/check_session.py out/session --print-screenshots

case "$MODE" in
release)
    git config --global --add safe.directory /src
    bash tools/release.sh "$(cat VERSION)"
    ;;
site)
    [ -f out/release.json ] || echo '{}' > out/release.json
    python3 site/build.py --release out/release.json --shots out/session --out /src/_site
    ;;
esac
