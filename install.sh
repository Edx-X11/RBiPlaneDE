#!/usr/bin/env bash
# RBiPlaneDE installer. https://github.com/Edx-X11/RBiPlaneDE (MIT)
#
#   ./install.sh                     install for you (no password needed)
#   ./install.sh --apply auto        ...then switch to RBiPlane, Rose by night, Dawn by day
#   ./install.sh --system            also install the login screen and boot splash (asks for sudo)
#   ./install.sh --system --set-login --set-boot
#                                    ...and make them the ones in use
#   ./install.sh --uninstall         remove what the user install put in place
#   ./install.sh --prefix /usr --destdir "$pkgdir"
#                                    install everything system-wide (for packages)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THEMES="$HERE/themes"
VERSION="$(cat "$HERE/VERSION")"

MODE=user
SYSTEM=no
SET_LOGIN=no
SET_BOOT=no
APPLY=""
LAYOUT=""
PREFIX=""
DESTDIR=""

usage() { sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
    case "$1" in
        --system) SYSTEM=yes ;;
        --set-login) SET_LOGIN=yes ;;
        --set-boot) SET_BOOT=yes ;;
        --apply) APPLY="${2:-}"; shift ;;
        --layout) LAYOUT="--layout" ;;
        --uninstall) MODE=uninstall ;;
        --prefix) MODE=package; PREFIX="${2:-}"; shift ;;
        --destdir) DESTDIR="${2:-}"; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
    esac
    shift
done

say() { printf '%s\n' "$*"; }

if [ ! -d "$THEMES/look-and-feel" ]; then
    say "themes/ is missing. Run this from the RBiPlaneDE folder (or a release download)." >&2
    exit 1
fi

# copy_tree SOURCE DEST: replace DEST with a fresh copy of SOURCE
copy_tree() {
    local src="$1" dest="$2"
    mkdir -p "$(dirname "$dest")"
    if [ -e "$dest" ]; then rm -r -- "$dest"; fi
    cp -r -- "$src" "$dest"
}

# install_data DATADIR BINDIR: everything that needs no root, under one data folder
install_data() {
    local data="$1" bin="$2"
    mkdir -p "$data/color-schemes" "$data/konsole" "$data/icons/hicolor/scalable/apps" "$bin"
    cp -- "$THEMES"/color-schemes/*.colors "$data/color-schemes/"
    cp -- "$THEMES"/konsole/*.colorscheme "$THEMES"/konsole/*.profile "$data/konsole/"
    cp -- "$THEMES"/icons/hicolor/scalable/apps/*.svg "$data/icons/hicolor/scalable/apps/"
    copy_tree "$THEMES/plasma/desktoptheme/rbiplane-glass" "$data/plasma/desktoptheme/rbiplane-glass"
    for lnf in "$THEMES"/look-and-feel/*; do
        copy_tree "$lnf" "$data/plasma/look-and-feel/$(basename "$lnf")"
    done
    for deco in "$THEMES"/aurorae/*; do
        copy_tree "$deco" "$data/aurorae/themes/$(basename "$deco")"
    done
    for wp in "$THEMES"/wallpapers/*; do
        copy_tree "$wp" "$data/wallpapers/$(basename "$wp")"
    done
    # wallpaper plugins (the dynamic wallpaper) live in Plasma's own folder, not with the pictures
    for plugin in "$THEMES"/plasma/wallpapers/*; do
        copy_tree "$plugin" "$data/plasma/wallpapers/$(basename "$plugin")"
    done
    for theme in "$THEMES"/icons/*/; do
        theme="${theme%/}"
        [ "$(basename "$theme")" = hicolor ] && continue
        copy_tree "$theme" "$data/icons/$(basename "$theme")"
    done
    mkdir -p "$data/mime/packages"
    cp -- "$THEMES/mime/rbi-os.xml" "$data/mime/packages/rbi-os.xml"
    sed "s/@VERSION@/$VERSION/" "$HERE/bin/rbiplane" > "$bin/rbiplane"
    chmod 755 "$bin/rbiplane"
}

install_system_parts() {
    local share="$1" sudo="$2"
    $sudo mkdir -p "$share/sddm/themes" "$share/plymouth/themes"
    $sudo rm -rf -- "$share/sddm/themes/rbiplane" "$share/plymouth/themes/rbiplane"
    $sudo cp -r -- "$THEMES/sddm/rbiplane" "$share/sddm/themes/rbiplane"
    $sudo cp -r -- "$THEMES/plymouth/rbiplane" "$share/plymouth/themes/rbiplane"
}

case "$MODE" in
package)
    [ -n "$PREFIX" ] || { say "--prefix needs a folder, such as /usr" >&2; exit 2; }
    install_data "$DESTDIR$PREFIX/share" "$DESTDIR$PREFIX/bin"
    install_system_parts "$DESTDIR$PREFIX/share" ""
    install -Dm644 "$HERE/LICENSE" "$DESTDIR$PREFIX/share/licenses/rbiplanede/LICENSE"
    say "Installed RBiPlaneDE $VERSION into $DESTDIR$PREFIX"
    exit 0
    ;;
uninstall)
    data="${XDG_DATA_HOME:-$HOME/.local/share}"
    rm -f -- "$data/color-schemes/RBiPlaneRose.colors" "$data/color-schemes/RBiPlaneRoseDawn.colors" \
        "$data/konsole/RBiPlaneRose.colorscheme" "$data/konsole/RBiPlaneRoseDawn.colorscheme" \
        "$data/konsole/RBiPlane.profile" "$data/konsole/RBiPlane Dawn.profile" \
        "$data/icons/hicolor/scalable/apps/rbiplane.svg" "$data/icons/hicolor/scalable/apps/rbiplane-start.svg" \
        "$HOME/.local/bin/rbiplane" "$data/mime/packages/rbi-os.xml"
    for d in "$data/plasma/desktoptheme/rbiplane-glass" \
             "$data/plasma/look-and-feel/org.etworks.rbiplane.desktop" \
             "$data/plasma/look-and-feel/org.etworks.rbiplane.dawn.desktop" \
             "$data/plasma/wallpapers/org.etworks.rbiplane.dynamic" \
             "$data/aurorae/themes/RBiPlaneAero" "$data/aurorae/themes/RBiPlaneAeroDawn" \
             "$data/icons/RBiPlane" "$data/icons/RBiPlane-Dawn" \
             "$data"/wallpapers/RBiPlane*; do
        if [ -d "$d" ]; then rm -r -- "$d"; fi
    done
    if command -v update-mime-database >/dev/null 2>&1 && [ -d "$data/mime" ]; then update-mime-database "$data/mime" >/dev/null 2>&1 || true; fi
    say "Removed RBiPlaneDE from your account."
    say "If RBiPlane was in use, pick another Global Theme in System Settings."
    if [ -d /usr/share/sddm/themes/rbiplane ] || [ -d /usr/share/plymouth/themes/rbiplane ]; then
        say "The login screen and boot splash are still installed for everyone. To remove them:"
        say "  sudo rm -r /usr/share/sddm/themes/rbiplane /usr/share/plymouth/themes/rbiplane"
    fi
    exit 0
    ;;
esac

# ---- user install ----
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
BIN="$HOME/.local/bin"
install_data "$DATA" "$BIN"
if command -v update-mime-database >/dev/null 2>&1; then update-mime-database "$DATA/mime" >/dev/null 2>&1 || true; fi
say "Installed RBiPlaneDE $VERSION for $(id -un):"
say "  Global Themes   RBiPlane, RBiPlane Dawn"
say "  Plasma style    RBiPlane Glass"
say "  Window frames   RBiPlane Aero, RBiPlane Aero Dawn"
say "  Colours         RBiPlane Rose, RBiPlane Rose Dawn"
say "  Icons           RBiPlane, RBiPlane Dawn (with RBI file types)"
say "  Wallpapers      RBiPlane and friends (dark and light), RBiPlane Dynamic"
say "  Konsole         RBiPlane profiles"
say "  Command         $BIN/rbiplane"
case ":$PATH:" in *":$BIN:"*) ;; *) say "  ($BIN is not on your PATH; add it, or run $BIN/rbiplane)";; esac

if [ "$SYSTEM" = yes ]; then
    SUDO=""
    [ "$(id -u)" -eq 0 ] || SUDO="sudo"
    install_system_parts /usr/share "$SUDO"
    say "Installed the login screen (SDDM) and boot splash (Plymouth) for everyone."
    if [ "$SET_LOGIN" = yes ]; then
        $SUDO mkdir -p /etc/sddm.conf.d
        printf '[Theme]\nCurrent=rbiplane\n' | $SUDO tee /etc/sddm.conf.d/rbiplane.conf >/dev/null
        say "The login screen is now RBiPlane (in /etc/sddm.conf.d/rbiplane.conf)."
    fi
    if [ "$SET_BOOT" = yes ]; then
        if command -v plymouth-set-default-theme >/dev/null 2>&1; then
            $SUDO plymouth-set-default-theme rbiplane
            say "The boot splash is now RBiPlane. Rebuild your initramfs to see it at the next boot:"
            say "  sudo mkinitcpio -P    (Arch, CachyOS)    or    sudo dracut --regenerate-all --force"
        else
            say "Plymouth is not installed, so the boot splash was not switched on."
        fi
    fi
fi

if [ -n "$APPLY" ]; then
    "$BIN/rbiplane" apply "$APPLY" $LAYOUT
else
    say ""
    say "Switch it on with:  rbiplane apply rose   (or dawn, or auto)"
fi
