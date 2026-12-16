<p align="center"><img src="docs/rbiplanede-icon.png" alt="RBiPlaneDE icon" width="96"></p>

<h1 align="center">RBiPlaneDE</h1>

<p align="center">Rose glass for KDE Plasma 6, and the desktop of <a href="https://github.com/Edx-X11/RBI-OS-">RBI OS</a>, made from the <a href="https://github.com/Edx-X11/E_DX-Rose">E_DX Rose</a> palette.<br>
Blurred, tinted glass panels, Aero-style window frames, a Rose icon pack, original wallpapers, and a dark and light look that Plasma swaps at sunset and sunrise.</p>

<p align="center">
<a href="https://github.com/Edx-X11/RBiPlaneDE/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/Edx-X11/RBiPlaneDE?style=for-the-badge&labelColor=160c12&color=e7a3ad&label=download"></a>
<a href="https://github.com/Edx-X11/RBiPlaneDE/actions/workflows/ci.yml"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/Edx-X11/RBiPlaneDE/ci.yml?branch=main&style=for-the-badge&labelColor=160c12&color=8fd6a5&label=build"></a>
<a href="https://plane.etworks.xyz/"><img alt="Website" src="https://img.shields.io/badge/website-plane.etworks.xyz-e7a3ad?style=for-the-badge&labelColor=160c12"></a>
<a href="https://github.com/Edx-X11/RBiPlaneDE/wiki"><img alt="Wiki" src="https://img.shields.io/badge/wiki-read%20me-f3c1c9?style=for-the-badge&labelColor=160c12"></a>
<a href="LICENSE"><img alt="Licence" src="https://img.shields.io/badge/licence-MIT-b9a0f0?style=for-the-badge&labelColor=160c12"></a>
</p>

<p align="center"><b><a href="https://plane.etworks.xyz/">plane.etworks.xyz</a></b></p>

![RBiPlaneDE in Rose: the petals wallpaper, a floating glass taskbar, Dolphin and Konsole in rose glass frames](docs/screenshot-desktop-rose.png)

<p align="center"><img src="docs/screenshot-desktop-dawn.png" alt="RBiPlane Dawn, the light look" width="49%"> <img src="docs/screenshot-login.png" alt="The RBiPlane login screen" width="49%"></p>

<p align="center"><img src="docs/screenshot-wallpaper-dynamic.png" alt="RBiPlane Dynamic: the rain wallpaper at dusk" width="49%"> <img src="docs/screenshot-launcher-rose.png" alt="The RBiPlane launcher" width="49%"></p>

<sub>Screenshots from CI: RBiPlaneDE in a real Plasma 6 session on Arch Linux, taken on every change.</sub>

## Download

| How | Get it |
|---|---|
| Arch Linux and CachyOS, from the [RBI packages](https://packages.etworks.xyz/) | Add the repo once, then `sudo pacman -S rbiplanede` |
| Arch Linux and CachyOS, by hand | `rbiplanede-…-any.pkg.tar.zst` from [Releases](https://github.com/Edx-X11/RBiPlaneDE/releases/latest): `sudo pacman -U rbiplanede-…-any.pkg.tar.zst` |
| Any distribution with Plasma 6 | `rbiplanede-….tar.gz` from [Releases](https://github.com/Edx-X11/RBiPlaneDE/releases/latest), or this repo, then `./install.sh --apply auto` |

Then switch it on:

```sh
rbiplane apply auto            # Rose at night, Rose Dawn by day (Plasma 6.5 or newer)
rbiplane apply rose --layout   # keep Rose, and set up the RBiPlane taskbar (replaces your panels)
```

`./install.sh --help` lists every option, including `--system` for the login screen and boot splash. Every release lists a `SHA256SUMS` file.

## What's in it

| Part | Name | Where Plasma shows it |
|---|---|---|
| Global Themes | RBiPlane, RBiPlane Dawn | Colours & Themes > Global Theme |
| Plasma style | RBiPlane Glass: blurred, tinted glass that follows your colours | Colours & Themes > Plasma Style |
| Window frames | RBiPlane Aero, RBiPlane Aero Dawn | Colours & Themes > Window Decorations |
| Colours | RBiPlane Rose, RBiPlane Rose Dawn | Colours & Themes > Colours |
| Icons | RBiPlane, RBiPlane Dawn: about 240 each, with folders in 12 colours, file types, devices and every RBI app | Colours & Themes > Icons |
| Wallpapers | RBiPlane (panes), Petals, Contours, Ribbons and Rain, each at dawn, day, dusk and night | Wallpaper settings |
| Dynamic wallpaper | RBiPlane Dynamic: fades through the times of day on your own hours | Wallpaper settings > Wallpaper type |
| Splash screen | RBiPlane | Colours & Themes > Splash Screen |
| Login screen | RBiPlane (SDDM, Qt 6) with a blurred glass card | Colours & Themes > Login Screen (SDDM) |
| Boot splash | RBiPlane (Plymouth) | `plymouth-set-default-theme` |
| Konsole | RBiPlane, RBiPlane Dawn profiles | Konsole > Settings > Profiles |
| Taskbar layout | one floating glass taskbar with the RBI start button | `rbiplane apply … --layout` |
| Tiling | Krohnkite on or off | `rbiplane tiling on` |

Brand logos (Steam, VRChat and so on) aren't redrawn: those apps keep their own icons, and their categories use RBiPlane's.

## The `rbiplane` command

```text
rbiplane apply rose|dawn|auto [--layout]   switch the whole look
rbiplane wallpaper NAME [--dynamic]        panes, petals, contours, ribbons or rain
rbiplane tiling on|off                     Krohnkite tiling
rbiplane status                            what's in use
rbiplane version
```

The [wiki](https://github.com/Edx-X11/RBiPlaneDE/wiki) has the full guide: [getting started](https://github.com/Edx-X11/RBiPlaneDE/wiki/Getting-Started), [themes and glass](https://github.com/Edx-X11/RBiPlaneDE/wiki/Themes-and-Glass), [wallpapers](https://github.com/Edx-X11/RBiPlaneDE/wiki/Wallpapers), [icons](https://github.com/Edx-X11/RBiPlaneDE/wiki/Icons), [login and boot screens](https://github.com/Edx-X11/RBiPlaneDE/wiki/Login-and-Boot-Screens) and [tiling](https://github.com/Edx-X11/RBiPlaneDE/wiki/Tiling).

## How it's made

Nothing is drawn by hand. Python generators in `tools/` read `palette/edx-rose.json` and write every SVG, QML file, colour scheme, icon and picture, so one palette change re-colours the whole desktop.

```sh
python3 tools/build.py            # theme files
python3 tools/build.py --images   # wallpapers and pictures (slow; kept in git)
python3 tools/build.py --check    # fails if anything in themes/ isn't what the generators make
python3 tests/test_themes.py      # checks that need no KDE
```

CI installs RBiPlaneDE for a fresh user on Arch Linux and runs a real Plasma session in a container, with KWin compositing in software. It checks that KWin loaded the window frames and blur and that `rbiplane apply` switched themes, and takes the screenshots above. Every change that passes becomes a release with an Arch package.

## Part of RBI OS

RBiPlaneDE is the look of [RBI OS](https://github.com/Edx-X11/RBI-OS-), with [RB-Term](https://github.com/Edx-X11/-RB-Term) as its terminal and [RB-Files](https://github.com/Edx-X11/RB-Files) as its file manager. Everything installs together from the [RBI packages](https://packages.etworks.xyz/) with `sudo pacman -S rbi-desktop`.

## Licence

MIT. Everything here is original work. Parts of Plasma that RBiPlane leaves alone come from Breeze, which ships with Plasma. Made by [Maddie/Matta (E_DX)](https://maddie.etworks.xyz/) for RBIndustries.
