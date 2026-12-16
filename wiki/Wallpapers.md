# Wallpapers

Five abstract scenes, all drawn from scratch from the palette by `tools/rbiplane_gen/wallpaper.py`:

| Wallpaper | Scene |
| --- | --- |
| **RBiPlane** | panes of rose glass rising across the sky |
| **RBiPlane Petals** | a bloom of translucent petals |
| **RBiPlane Contours** | height lines over hills, like a walker's map |
| **RBiPlane Ribbons** | silk ribbons drifting across |
| **RBiPlane Rain** | Glasgow rain on a window, city lights blurred behind |

Each is drawn four times, for dawn, day, dusk and night.

## Light by day, dark at night

The five wallpaper packages hold a day picture (`images/`) and a night one (`images_dark/`). Plasma
6.5 and newer shows the one that matches: with the colour scheme, with the time of day, or always
one of them (Wallpaper settings > *Use dark/light variant*).

## RBiPlane Dynamic

A wallpaper plugin that uses all four pictures. It fades from night to dawn, dawn to day, day to dusk
and dusk to night around the hours you choose (6:00, 9:00, 18:00 and 21:00 to start with). Each change
takes an hour, spread across the hour it's set for.

Choose it from the desktop's wallpaper settings (*Wallpaper type: RBiPlane Dynamic*), or:

```sh
rbiplane wallpaper contours --dynamic
```

Its settings choose the scene, the four hours, how long a change takes, or one time of day to keep.

## Sizes

The RBiPlane wallpaper comes at 3840×2160, 2560×1600, 1920×1080 and 1080×1920 (portrait). The others
come at 3840×2160 and 1080×1920; Plasma scales the closest one to your screen.

## Redrawing them

```sh
python3 tools/build.py --images
```

Drawing all of them takes a couple of minutes. The pictures are kept in git, and
`tools/build.py --check` fails if they were drawn from older code or colours.
