# Tiling

RBiPlaneDE can switch on **Krohnkite**, a KWin script that arranges windows for you, like a tiling
window manager. Krohnkite isn't part of RBiPlaneDE; install it first:

- Arch and CachyOS: `kwin-scripts-krohnkite` from the AUR, or
- System Settings > Window Management > KWin Scripts > *Get New...*, and search for Krohnkite.

Then:

```sh
rbiplane tiling on
rbiplane tiling off
```

Krohnkite's own settings (layouts, gaps, shortcuts) are in System Settings > Window Management >
KWin Scripts, behind the settings button next to it.

Without Krohnkite, Plasma's own tiling still works: Meta+T edits the tile layout, and dragging a
window with Shift held drops it into a tile.
