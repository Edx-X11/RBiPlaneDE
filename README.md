# RBiPlaneDE

Rose glass for KDE Plasma 6: blurred, translucent panels and pop-ups, Aero-style
window frames, and a dark (E_DX Rose) and light (Rose Dawn) look that Plasma can
swap between at sunset and sunrise. It is the desktop of [RBI OS](https://github.com/Edx-X11/RBI-OS-),
and it works on any Plasma 6 system.

Every colour comes from the [E_DX Rose](https://github.com/Edx-X11/E_DX-Rose) palette:
`tools/build.py` makes every theme file from `palette/edx-rose.json`.

## What's in it

| Part | Name | Where Plasma shows it |
| --- | --- | --- |
| Global Themes | RBiPlane, RBiPlane Dawn | Colours & Themes > Global Theme |
| Plasma style | RBiPlane Glass (follows your colours) | Colours & Themes > Plasma Style |
| Window frames | RBiPlane Aero, RBiPlane Aero Dawn | Colours & Themes > Window Decorations |
| Colours | RBiPlane Rose, RBiPlane Rose Dawn | Colours & Themes > Colours |
| Wallpaper | RBiPlane (dark and light in one) | Wallpaper settings |
| Splash screen | RBiPlane | Colours & Themes > Splash Screen |
| Login screen | RBiPlane (SDDM, Qt 6) | Colours & Themes > Login Screen (SDDM) |
| Boot splash | RBiPlane (Plymouth) | `plymouth-set-default-theme` |
| Konsole | RBiPlane, RBiPlane Dawn profiles | Konsole > Settings > Profiles |
| Taskbar layout | one floating glass taskbar | applied with `rbiplane apply ... --layout` |
| Tiling | Krohnkite on or off | `rbiplane tiling on` |

## Install

```sh
git clone https://github.com/Edx-X11/RBiPlaneDE
cd RBiPlaneDE
./install.sh --apply auto
```

`--apply auto` uses RBiPlane at night and RBiPlane Dawn by day (Plasma 6.5 or newer).
Use `--apply rose` or `--apply dawn` to keep one. `./install.sh --help` lists every option,
including `--system` for the login screen and boot splash.

## The `rbiplane` command

```text
rbiplane apply rose|dawn|auto [--layout]
rbiplane tiling on|off
rbiplane status
```

## Building

```sh
python3 tools/build.py            # theme files
python3 tools/build.py --images   # wallpapers and pictures (slow; kept in git)
python3 tests/test_themes.py      # checks that need no KDE
```

CI also runs RBiPlaneDE in a real Plasma session on Arch Linux, with KWin's
virtual screen, and checks what KWin and Plasma report (`tests/plasma-session.sh`).

## Licence

MIT. Everything here is original work. Parts of Plasma that RBiPlane leaves
alone come from Breeze, which ships with Plasma.
