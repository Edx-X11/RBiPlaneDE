#!/usr/bin/env bash
# Runs inside the virtual KWin session started by tests/plasma-session.sh.
OUT="$1"
echo "session script started: WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-} DISPLAY=${DISPLAY:-}"
cd "$HOME/rbiplanede" || exit 1
# what startplasma would set: a Wayland Plasma session, so apps load KDE's platform
# theme (colours, icons, fonts) and the shell runs as a Wayland client
export XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=KDE KDE_FULL_SESSION=true KDE_SESSION_VERSION=6
export QT_QPA_PLATFORM=wayland
# Qt writes to the journal when it can; there is none here, so keep messages in our logs
export QT_FORCE_STDERR_LOGGING=1

shot() {
    local name="$1"
    if timeout 30 spectacle --background --nonotify --fullscreen --output "$OUT/$name.png" >"$OUT/spectacle-$name.log" 2>&1 \
        && [ -s "$OUT/$name.png" ]; then
        echo "screenshot (spectacle): $name"
    elif timeout 30 python3 tests/screenshot.py "$OUT/$name.png" >"$OUT/screenshot-$name.log" 2>&1; then
        echo "screenshot (D-Bus): $name"
    else
        echo "could not take screenshot $name"
        tail -n 5 "$OUT/spectacle-$name.log" "$OUT/screenshot-$name.log" 2>/dev/null
    fi
}

qdbus() { if command -v qdbus6 >/dev/null; then qdbus6 "$@"; else qdbus "$@"; fi; }

/usr/bin/kded6 >"$OUT/kded.log" 2>&1 &
for k in /usr/lib/kactivitymanagerd /usr/bin/kactivitymanagerd; do [ -x "$k" ] && { "$k" >"$OUT/kactivitymanagerd.log" 2>&1 & break; }; done
# The shell is Qt Quick; with no GPU to share it must draw in software too
( QT_QUICK_BACKEND=software plasmashell --no-respawn; echo "plasmashell exit status $?" ) >"$OUT/plasmashell.log" 2>&1 &
shell=$!
sleep 30
if kill -0 "$shell" 2>/dev/null; then echo "plasmashell is running"; else echo "plasmashell stopped:"; cat "$OUT/plasmashell.log"; fi

qdbus org.kde.KWin /KWin supportInformation >"$OUT/kwin-support.txt" 2>&1
qdbus org.kde.KWin /Effects org.kde.kwin.Effects.loadedEffects >"$OUT/kwin-effects.txt" 2>&1

konsole --workdir "$HOME" -e bash -c 'rbiplane status; echo; exec bash' >"$OUT/konsole.log" 2>&1 &
sleep 4
dolphin "$HOME" >"$OUT/dolphin.log" 2>&1 &
sleep 10
shot desktop-rose

qdbus org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu >/dev/null 2>&1
sleep 4
shot launcher-rose
qdbus org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu >/dev/null 2>&1
sleep 2

rbiplane apply dawn >"$OUT/apply-dawn.log" 2>&1
sleep 12
shot desktop-dawn
rbiplane status >"$OUT/status-dawn.txt" 2>&1
qdbus org.kde.KWin /KWin supportInformation >"$OUT/kwin-support-dawn.txt" 2>&1

rbiplane apply auto >"$OUT/apply-auto.log" 2>&1
rbiplane status >"$OUT/status-auto.txt" 2>&1

# the dynamic wallpaper, pinned to dusk so the picture is the same on every run
rbiplane wallpaper rain --dynamic >"$OUT/wallpaper-dynamic.log" 2>&1
qdbus org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript \
    "var d = desktops()[0]; d.currentConfigGroup = ['Wallpaper', 'org.etworks.rbiplane.dynamic', 'General']; d.writeConfig('FixedStage', 'dusk');" \
    >>"$OUT/wallpaper-dynamic.log" 2>&1
sleep 6
shot wallpaper-dynamic

# the window frames with KWin's blur and background-contrast effects off, to tell the frames' own
# shadow apart from what those effects draw at the corners
for fx in blur contrast; do qdbus org.kde.KWin /Effects org.kde.kwin.Effects.unloadEffect "$fx" >/dev/null 2>&1; done
sleep 3
shot frames-no-blur
for fx in blur contrast; do qdbus org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect "$fx" >/dev/null 2>&1; done

# the same frames drawn by Aurorae's first engine (v1, QML) instead of v2, to compare their shadows
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
qdbus org.kde.KWin /KWin reconfigure >/dev/null 2>&1
sleep 4
shot frames-aurorae-v1
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae.v2
qdbus org.kde.KWin /KWin reconfigure >/dev/null 2>&1
sleep 3

ksplashqml --test --window org.etworks.rbiplane.desktop >"$OUT/ksplash.log" 2>&1 &
splash=$!
sleep 5
shot splash
kill "$splash" 2>/dev/null

if command -v sddm-greeter-qt6 >/dev/null; then
    sddm-greeter-qt6 --test-mode --theme "$HOME/rbiplanede/themes/sddm/rbiplane" >"$OUT/sddm.log" 2>&1 &
    greeter=$!
    sleep 8
    shot login
    kill "$greeter" 2>/dev/null
fi

sleep 1
exit 0
