# Themes and Glass

| Part | Name | System Settings |
| --- | --- | --- |
| Global Themes | RBiPlane, RBiPlane Dawn | Colours & Themes > Global Theme |
| Plasma style | RBiPlane Glass | Colours & Themes > Plasma Style |
| Window frames | RBiPlane Aero, RBiPlane Aero Dawn | Colours & Themes > Window Decorations |
| Colours | RBiPlane Rose, RBiPlane Rose Dawn | Colours & Themes > Colours |
| Icons | RBiPlane, RBiPlane Dawn | Colours & Themes > Icons |
| Splash screen | RBiPlane | Colours & Themes > Splash Screen |
| Login screen | RBiPlane | Colours & Themes > Login Screen (SDDM) |
| Wallpapers | RBiPlane, Petals, Contours, Ribbons, Rain, Dynamic | right-click the desktop > Desktop and Wallpaper |
| Konsole | RBiPlane, RBiPlane Dawn | Konsole > Settings > Manage Profiles |

## RBiPlane Glass (Plasma style)

The panels, pop-ups, tooltips and desktop widgets. Each is a rounded pane of glass: a tint from
your colour scheme's window colour, a thin rim, a bright line along the top edge, a soft sheen, and
a soft shadow. Plasma blurs and brightens what's behind it (the `[BlurBehindEffect]` and
`[ContrastEffect]` settings in the style's `plasmarc`).

The glass takes its colour from the colour scheme in use, so one style suits both Rose and Dawn,
and it follows you if you pick another colour scheme. It comes in three strengths, as Plasma asks:

- `translucent/`: while KWin blurs (the usual case)
- the plain files: when blur is off, nearly solid
- `solid/`: panels set to *Opaque* in their settings

Anything the style doesn't draw (buttons, sliders, the calendar and so on) comes from Breeze.

## RBiPlane Aero (window frames)

Glass title bars and borders, drawn as an Aurorae theme for KWin. KWin blurs behind them using the
frame's `mask`, and the shadow is part of the frame. Aurorae can't follow the colour scheme, so
there's a dark frame (RBiPlane Aero) and a light one (RBiPlane Aero Dawn); the Global Themes pick
the right one.

The buttons are close, maximise and minimise on the right and the window menu on the left. Close
turns rose-red when you point at it. To move them, use System Settings > Window Decorations > Titlebar Buttons.

## Colours

`RBiPlaneRose.colors` and `RBiPlaneRoseDawn.colors` follow the E_DX Rose port of the same
palette. Tests check that ordinary text on every background passes WCAG AA contrast (4.5:1).

## Splash screen

Shown while Plasma starts: the RBiPlane mark, its name, and a rose bar filling through Plasma's six
start-up stages.
