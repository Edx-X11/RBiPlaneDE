# FAQ

**Is RBiPlaneDE a new desktop?**
No. It's themes and a small command for KDE Plasma 6, which does all the work. That keeps it
light, and every Plasma feature still works.

**Does it work on Wayland and X11?**
Yes. CI runs it on Wayland.

**The panels aren't see-through.**
KWin's Blur and Background contrast effects must be on (System Settings > Window Management >
Desktop Effects). `rbiplane apply` turns them on. Without them, RBiPlane Glass is nearly solid on
purpose, so text stays readable.

**Day and night switching doesn't happen.**
It needs Plasma 6.5 or newer. Check System Settings > Colours & Themes > Global Theme: the day theme
should be RBiPlane Dawn and the night theme RBiPlane. `rbiplane apply auto` sets both.

**Can I keep my own panels?**
Yes: `rbiplane apply` leaves your panels alone. Only `--layout` replaces them.

**Some icons are still Breeze.**
RBiPlane draws the most-seen icons and Breeze fills in the rest. Other apps keep their own icons.
More come with each release; see [[Icons]].

**Where's Kvantum?**
Apps use Breeze's style with Rose colours for now. A Kvantum theme for glass inside app windows is
on the [[Roadmap]].

**Can I change the colours?**
Edit `palette/edx-rose.json` and run `python3 tools/build.py` (and `--images` for the pictures).
