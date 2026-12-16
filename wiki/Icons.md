# Icons

Two icon themes, **RBiPlane** (for dark panels) and **RBiPlane Dawn** (for light ones), with the
same drawings in colours that suit each. The Global Themes choose them for you.

They are made by `tools/rbiplane_gen/iconpack.py` from the palette, in four families:

- **Folders:** rose folders with a glass front and an emblem: home, desktop, documents, downloads,
  music, pictures, videos, templates, code, git, cloud, games, VR, favourites and more, plus
  Dolphin's folder colours (`folder-red` ... `folder-white`).
- **File types:** a page with a folded corner, an emblem and a label: text, PDF, images, audio,
  video, archives, code in a dozen languages, web, data, packages (ISO, DEB, RPM, JAR), fonts,
  office documents, and RBI's own `.rbis` and `.rbicrate`.
- **Devices:** dark glass tiles: computers, disks, USB sticks, SD cards, keyboards, mice,
  gamepads, VR headsets, headphones, printers, cameras, network and battery.
- **Apps and categories:** bright glass tiles for the KDE apps (Dolphin, Konsole, Kate, System
  Settings, Discover, Spectacle, Gwenview, Okular, Ark and more), the menu categories, and every
  RBI app.

Labels on file types are drawn as lines, not text, so they look the same whatever fonts you have.

Anything the themes don't have comes from Breeze (Breeze Dark for RBiPlane), so nothing goes missing.

## Other apps' icons

Apps such as Firefox, Steam, Discord or VRChat keep their own icons. Their logos are theirs, so
RBiPlaneDE doesn't redraw them. Their menu categories (Internet, Games and so on) do get Rose icons.

## Icon names for RBI apps

An RBI app gets its RBiPlane icon by using one of these names as `Icon=` in its `.desktop` file:

| App | Icon name |
| --- | --- |
| RBIScript | `rbiscript` |
| RBI Crate | `rbicrate` |
| RBIndustries Archive | `rbi-archive` |
| baafetch, gromfetch | `baafetch`, `gromfetch` |
| EDX Quill | `edx-quill` |
| E_DX Rose | `edx-rose` |
| E_DX SCREEN TERMINAL PLUS | `edx-screen-terminal-plus` |
| etworks.xyz | `etworks` |
| RBI-Seedgen, EDX-Days, Daily-Baa | `rbi-seedgen`, `edx-days`, `daily-baa` |
| EDX Terminal Arcade | `edx-terminal-arcade` |
| MNH | `mnh` |
| Portfolio | `edx-portfolio` |
| RBI Friends | `rbi-friends` |
| RBI Kernel, RBI OS installer | `rbi-kernel`, `rbi-os` |
| RBI Terrain | `rbi-terrain` |
| VideoRBI | `videorbi` |
| EDX Live Weather | `edx-live-weather` |
| RBI VCC | `rbi-vcc` |
| RBI-UnX-WorldTools | `rbi-unx-worldtools` |
| RBiPlaneDE | `rbiplane` |
| RB-Term, RB-Files, rbi-packages | `rb-term`, `rb-files`, `rbi-packages` |
| E_DX's Arch install script | `edx-arch-install` |

## RBI file types

`install.sh` adds `~/.local/share/mime/packages/rbi-os.xml`, which tells file managers that `*.rbis`
files are `text/x-rbiscript` and `*.rbicrate` files are `application/x-rbicrate`, so Dolphin shows
their icons. The Arch package puts it in `/usr/share/mime/packages/`.

## Adding icons

Add the name to `catalog()` in `tools/rbiplane_gen/iconpack.py` with a glyph from `glyphs.py` (or
draw a new glyph on the 24×24 grid), run `python3 tools/build.py`, and the tests check it.
