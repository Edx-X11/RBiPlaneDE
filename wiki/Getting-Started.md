# Getting Started

## 1. Install

From a release (no git needed): download `rbiplanede-<version>.tar.gz` from
[Releases](https://github.com/Edx-X11/RBiPlaneDE/releases), then:

```sh
tar xf rbiplanede-*.tar.gz
cd rbiplanede-*/
./install.sh --apply auto
```

From the repository:

```sh
git clone https://github.com/Edx-X11/RBiPlaneDE
cd RBiPlaneDE
./install.sh --apply auto
```

On **Arch Linux or CachyOS** each release also has a package. Install it, then switch it on for your account:

```sh
sudo pacman -U rbiplanede-*-any.pkg.tar.zst
rbiplane apply auto
```

`install.sh` puts everything in your own folders (`~/.local/share`), so it needs no password.
The `rbiplane` command goes in `~/.local/bin`.

## 2. Pick a look

| Command | What you get |
| --- | --- |
| `rbiplane apply auto` | RBiPlane at night, RBiPlane Dawn by day (Plasma 6.5 or newer) |
| `rbiplane apply rose` | RBiPlane, the dark rose glass, all the time |
| `rbiplane apply dawn` | RBiPlane Dawn, the light one, all the time |

Add `--layout` to also get the RBiPlane taskbar: one floating glass panel along the bottom with
the RBiPlane start button. This replaces your panels, so it's left off unless you ask for it.

You can do the same in **System Settings > Colours & Themes > Global Theme**: pick RBiPlane or
RBiPlane Dawn, and tick *Use desktop layout from theme* for the taskbar.

## 3. Optional extras

```sh
./install.sh --system --set-login --set-boot   # login screen and boot splash (asks for sudo)
rbiplane wallpaper petals --dynamic            # a wallpaper that follows the time of day
rbiplane tiling on                             # tiling, if Krohnkite is installed
```

See [[Login and Boot Screens]], [[Wallpapers]] and [[Tiling]].

## 4. Check it

```text
$ rbiplane status
Global Theme   RBiPlane
Plasma style   rbiplane-glass
Window frames  RBiPlaneAero
Colours        RBiPlane Rose
Day and night  on (RBiPlane Dawn by day, RBiPlane at night)
Tiling         off
```

## Removing it

```sh
./install.sh --uninstall
```

Then pick another Global Theme in System Settings, such as Breeze.

## If the glass isn't see-through

The glass needs KWin's **Blur** and **Background contrast** effects. `rbiplane apply` turns them
on; check them in System Settings > Window Management > Desktop Effects. Some virtual machines
can't run them; there the panels are nearly solid rose instead, which is on purpose.
