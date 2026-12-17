# Building and Testing

Every theme file in `themes/` is made by `tools/build.py` from one file, `palette/edx-rose.json`,
a copy of the [E_DX Rose](https://github.com/Edx-X11/E_DX-Rose) palette. Change a colour there and
every theme, icon and wallpaper follows.

```sh
python3 tools/build.py            # theme files (a second or two)
python3 tools/build.py --images   # wallpapers and the boot splash pictures (a couple of minutes)
python3 tools/build.py --check    # fail if themes/ is out of date
python3 tests/test_themes.py      # checks that need no KDE
```

Needs Python 3 with Pillow and NumPy.

## What makes what

| File | Makes |
| --- | --- |
| `tools/rbiplane_gen/palette.py` | reads the palette and its Dawn variant |
| `svg.py` | the frame pieces Plasma and KWin draw panels and windows from |
| `plasma.py` | RBiPlane Glass |
| `aurorae.py` | RBiPlane Aero and its buttons |
| `colors.py` | colour schemes and Konsole colours |
| `lnf.py` | the Global Themes, taskbar layout and splash |
| `iconpack.py`, `glyphs.py`, `iconfont.py` | the icon themes and RBI file types |
| `wallpaper.py`, `dynamic.py` | wallpapers and the Dynamic wallpaper plugin |
| `sddm.py`, `plymouth.py` | the login screen and boot splash |

`tools/mockup.py` draws a desktop mock-up from the real theme files in a browser, for checking a
design by eye; `tools/framepreview.py` puts frame pieces together the way Plasma does.

## How the frames work

Plasma draws a panel or window frame from nine pieces: four corners, four borders and a centre.
The corners keep their size, the borders stretch along their length, and every border on one side
has one thickness. Plasma measures each piece by everything drawn in it, so nothing may reach outside its
piece: the rim and highlight are filled 1 px bands, not strokes (a stroke's edge sticks out half a pixel,
and once a border is stretched that half pixel becomes a clear band by each corner). The generator cuts the frame so each rounded corner sits inside its corner piece,
then draws each piece as vectors: the glass, its rim and highlight, and the shadow as soft gradient
rings. With no bitmaps, a build gives the same bytes on every machine and the frames are sharp at
any scale.

## Tests

`tests/test_themes.py` checks, without KDE:

- every frame has its nine pieces, and they fit (corners match their borders)
- masks, shadows and margin hints are where Plasma looks
- every Aurorae button has every state at the size KWin gives it
- ids match folder names, and versions match `VERSION`
- text in the colour schemes passes WCAG contrast
- the icon themes have their folders, every icon is valid SVG, and the names RBI apps rely on exist
- QML, JavaScript and Plymouth scripts are balanced; `install.sh` and `rbiplane` parse

## Plasma in CI

`tests/plasma-session.sh` runs RBiPlaneDE in real Plasma on Arch Linux, in GitHub Actions:

1. makes a fresh user and runs `install.sh` and `rbiplane apply rose --layout`
2. checks that Plasma lists both Global Themes and the Plasma style
3. starts KWin as a window inside Xvfb, where Mesa draws OpenGL in software, so KWin composites and
   blurs as on a real PC, then starts Plasma's shell, Konsole and Dolphin
4. takes screenshots: the desktop, the launcher, the Dawn desktop, the splash and the login screen
5. `tests/check_session.py` checks that KWin is using RBiPlane Aero, that blur and contrast are
   loaded, that `rbiplane apply dawn` and `auto` work, that no log complains about RBiPlane files,
   and that the screenshots look right (Dawn lighter than Rose, the taskbar tinted rose)

The release workflow runs the same session and uses its screenshots as the previews System
Settings shows for the Global Themes and the login screen.
