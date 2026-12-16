# The rbiplane Command

`rbiplane` switches RBiPlaneDE on and changes its parts. It's a short shell script in
`~/.local/bin/rbiplane` (or `/usr/bin/rbiplane` from the Arch package) that drives Plasma's own tools.

```text
rbiplane apply rose|dawn|auto [--layout]
rbiplane wallpaper panes|petals|contours|ribbons|rain [--dynamic]
rbiplane tiling on|off
rbiplane status
rbiplane version
```

## apply

Applies a Global Theme with `plasma-apply-lookandfeel`, then:

- turns on KWin's **blur** and **background contrast** effects, which the glass needs
- sets Konsole's default profile to the matching RBiPlane profile
- for `auto`, sets RBiPlane Dawn as the day theme and RBiPlane as the night theme, and turns on
  Plasma's automatic switching (Plasma 6.5 and newer). Applying a theme turns that switching off,
  so `rbiplane` turns it back on afterwards.

`--layout` also replaces your panels with the RBiPlane taskbar.

## wallpaper

Sets the wallpaper on every desktop through Plasma's scripting interface (it needs Plasma running,
and `qdbus6` from Qt's tools).

- `rbiplane wallpaper rain` uses the RBiPlane Rain wallpaper: light by day, dark at night.
- `rbiplane wallpaper rain --dynamic` uses the **RBiPlane Dynamic** wallpaper with the rain scene,
  fading through dawn, day, dusk and night. Change the hours in its wallpaper settings.

## tiling

Turns the Krohnkite KWin script on or off. See [[Tiling]].

## status

Shows what's in use. Global Themes keep their choices in `~/.config/kdedefaults`, which a Plasma
session reads automatically; `rbiplane status` looks there too, so it gives the right answer
even outside a session.
