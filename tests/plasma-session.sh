#!/usr/bin/env bash
# Runs RBiPlaneDE in a real Plasma session with no screen (KWin's virtual output),
# takes screenshots and checks what KWin and Plasma report.
#
#   sudo tests/plasma-session.sh OUTDIR     (in CI: an Arch Linux container, as root)
#
# It makes a throwaway user, installs RBiPlaneDE for that user with install.sh,
# applies it with rbiplane, then starts kwin_wayland --virtual with plasmashell.
set -u

OUT="${1:-/tmp/rbiplane-session}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ "${2:-}" != "--as-user" ]; then
    # ---- as root: a fresh user, so nothing from the machine leaks in ----
    mkdir -p "$OUT"
    chmod 777 "$OUT"
    id tester >/dev/null 2>&1 || useradd -m tester
    rm -rf /home/tester/rbiplanede
    cp -r "$HERE" /home/tester/rbiplanede
    chown -R tester:tester /home/tester/rbiplanede
    mkdir -p /tmp/xdg-tester
    chown tester:tester /tmp/xdg-tester
    chmod 700 /tmp/xdg-tester
    runuser -u tester -- env -i HOME=/home/tester USER=tester LOGNAME=tester PATH=/home/tester/.local/bin:/usr/local/bin:/usr/bin \
        XDG_RUNTIME_DIR=/tmp/xdg-tester LANG=C.UTF-8 XDG_CONFIG_DIRS=/home/tester/.config/kdedefaults:/etc/xdg \
        dbus-run-session -- bash /home/tester/rbiplanede/tests/plasma-session.sh "$OUT" --as-user
    status=$?
    echo "session finished with status $status"
    exit $status
fi

# ---- as the test user, inside a D-Bus session ----
cd "$HOME/rbiplanede" || exit 1
# no screen yet: KDE's tools need a Qt platform before the session starts
export QT_QPA_PLATFORM=offscreen
set -x
./install.sh || exit 1
plasma-apply-lookandfeel --list > "$OUT/lookandfeel-list.txt" 2>"$OUT/lookandfeel-list.err"
echo "plasma-apply-lookandfeel --list: exit $?"
cat "$OUT/lookandfeel-list.txt" "$OUT/lookandfeel-list.err"
grep -q "org.etworks.rbiplane.desktop" "$OUT/lookandfeel-list.txt" || { echo "Plasma does not list the RBiPlane Global Theme"; exit 1; }
grep -q "org.etworks.rbiplane.dawn.desktop" "$OUT/lookandfeel-list.txt" || { echo "Plasma does not list RBiPlane Dawn"; exit 1; }
kpackagetool6 --type Plasma/Theme --list | tee "$OUT/plasma-styles.txt"
grep -q "rbiplane-glass" "$OUT/plasma-styles.txt" || { echo "Plasma does not list the RBiPlane Glass style"; exit 1; }
rbiplane apply rose --layout || exit 1
rbiplane status | tee "$OUT/status-before.txt"
set +x
unset QT_QPA_PLATFORM

# KWin runs as a window inside Xvfb, an X server with no screen. Mesa draws its
# OpenGL in software, so KWin composites and blurs as it would on a real PC, and
# a screenshot of the Xvfb screen shows exactly what KWin drew.
Xvfb :99 -screen 0 1600x900x24 -nolisten tcp > "$OUT/xvfb.log" 2>&1 &
xvfb=$!
sleep 2
export SCREEN_DISPLAY=:99
kwin_wayland --version
import -display :99 -window root "$OUT/xvfb-check.png" && echo "Xvfb is up"
QT_LOGGING_RULES="kwin_*.debug=true;kwin_core.debug=true" DISPLAY=:99 kwin_wayland --x11-display :99 --width 1600 --height 900 --xwayland --no-lockscreen \
    --exit-with-session "bash $HOME/rbiplanede/tests/session-inner.sh $OUT" > "$OUT/kwin.log" 2>&1
status=$?
echo "kwin_wayland exited with $status"
echo "---- kwin.log"; head -n 80 "$OUT/kwin.log"
kill "$xvfb" 2>/dev/null
tail -n 40 "$OUT/kwin.log"
exit 0
