"""RBiPlane Aero: glass window frames (an Aurorae theme for KWin).

Aurorae cannot follow the colour scheme, so there are two themes: RBiPlaneAero
(Rose, dark) and RBiPlaneAeroDawn (light). The "mask" frame tells KWin where to
blur behind the glass.
"""
from .palette import mix, rgb_str
from .svg import Frame, Glass, Paint, Shadow, Svg, fmt

RADIUS = 9
SHADOW = 20
TITLE = {"edge_top": 5, "height": 24, "edge_bottom": 5}
BUTTON_W, CLOSE_W, BUTTON_H = 34, 46, 24


def theme_id(p):
    return "RBiPlaneAeroDawn" if p.light else "RBiPlaneAero"


def theme_name(p):
    return "RBiPlane Aero Dawn" if p.light else "RBiPlane Aero"


def _glass(p, active, opaque):
    c = p.c
    if p.light:
        tint = mix(c["surface"], c["bloom1"], 0.10 if active else 0.0)
        alpha = 1.0 if opaque else (0.80 if active else 0.72)
        rim = Paint(c["petal2"], 0.22 if active else 0.14)
        hi = Paint("#ffffff", 0.75)
    else:
        tint = mix(c["surface"], c["bloom0"], 0.16 if active else 0.0)
        alpha = 1.0 if opaque else (0.74 if active else 0.66)
        rim = Paint("#ffffff", 0.14 if active else 0.08)
        hi = Paint("#ffffff", 0.16 if active else 0.08)
    return Glass(fill=Paint(tint, alpha), rim=rim, highlight=hi, sheen=0 if opaque else 0.07)


def decoration_svg(p):
    svg = Svg(theme_name(p) + ": window frame")
    y = 0
    for prefix, active, opaque in [("decoration-", True, False), ("decoration-inactive-", False, False),
                                   ("decoration-opaque-", True, True), ("decoration-opaque-inactive-", False, True)]:
        strength = (0.22 if p.light else 0.50) if active else (0.14 if p.light else 0.30)
        frame = Frame(RADIUS, pad=SHADOW, shadow=Shadow(SHADOW, strength, "#1a0710" if p.light else "#000000"),
                      glass=_glass(p, active, opaque))
        y += frame.emit(svg, prefix, 0, y, solid=opaque)
    y += Frame(RADIUS, pad=SHADOW).emit(svg, "mask-", 0, y, kind="mask")
    # Maximized windows use only the centre: square, edge to edge, no shadow.
    x = 0
    for name, active, opaque in [("decoration-maximized-center", True, False), ("decoration-maximized-inactive-center", False, False),
                                 ("decoration-maximized-opaque-center", True, True), ("decoration-maximized-opaque-inactive-center", False, True)]:
        g = _glass(p, active, opaque)
        body = '<rect x="0" y="0" width="32" height="32" %s/>' % g.fill.fill()
        if g.sheen:
            gid = svg.grad_id()
            svg.defs.append('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="%s"/>'
                            '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>' % (gid, fmt(g.sheen)))
            body += '<rect x="0" y="0" width="32" height="32" style="fill:url(#%s);stroke:none"/>' % gid
        svg.add(name, body, x, y)
        x += 40
    # stretch the borders rather than tiling them: tiles leave seams at fractional scales
    svg.hint("hint-stretch-borders", 0, y + 40, 4, 4)
    svg.grow(x, y + 48)
    return svg.render()


# ---------- buttons ----------
def _glyph(kind, w, h, colour, opacity, width=1.3):
    """A crisp line icon centred in a w x h button."""
    cx, cy = w / 2, h / 2
    st = 'style="fill:none;stroke:%s;stroke-opacity:%s;stroke-width:%s;stroke-linecap:round;stroke-linejoin:round"' % (colour, fmt(opacity), fmt(width))
    s = 4.5
    if kind == "close":
        return '<path d="M %s,%s L %s,%s M %s,%s L %s,%s" %s/>' % (
            fmt(cx - s), fmt(cy - s), fmt(cx + s), fmt(cy + s), fmt(cx + s), fmt(cy - s), fmt(cx - s), fmt(cy + s), st)
    if kind == "minimize":
        return '<path d="M %s,%s H %s" %s/>' % (fmt(cx - s), fmt(cy + 0.5), fmt(cx + s), st)
    if kind == "maximize":
        return '<rect x="%s" y="%s" width="%s" height="%s" rx="1.6" %s/>' % (fmt(cx - s), fmt(cy - s), fmt(2 * s), fmt(2 * s), st)
    if kind == "restore":
        # a front window, and the top-right edges of one behind it
        return ('<rect x="%s" y="%s" width="7.2" height="7.2" rx="1.4" %s/>' % (fmt(cx - s), fmt(cy - 2.7), st) +
                '<path d="M %s,%s V %s H %s V %s H %s" %s/>' % (
                    fmt(cx - 2.1), fmt(cy - 2.7), fmt(cy - s), fmt(cx + s), fmt(cy + 2.1), fmt(cx + 2.7), st))
    if kind == "alldesktops":
        return ('<circle cx="%s" cy="%s" r="3.2" %s/>' % (fmt(cx), fmt(cy), st) +
                '<circle cx="%s" cy="%s" r="0.9" style="fill:%s;fill-opacity:%s;stroke:none"/>' % (fmt(cx), fmt(cy), colour, fmt(opacity)))
    if kind == "keepabove":
        return '<path d="M %s,%s L %s,%s L %s,%s M %s,%s H %s" %s/>' % (
            fmt(cx - 4), fmt(cy + 1.5), fmt(cx), fmt(cy - 2.5), fmt(cx + 4), fmt(cy + 1.5), fmt(cx - 4), fmt(cy - 4.5), fmt(cx + 4), st)
    if kind == "keepbelow":
        return '<path d="M %s,%s L %s,%s L %s,%s M %s,%s H %s" %s/>' % (
            fmt(cx - 4), fmt(cy - 1.5), fmt(cx), fmt(cy + 2.5), fmt(cx + 4), fmt(cy - 1.5), fmt(cx - 4), fmt(cy + 4.5), fmt(cx + 4), st)
    if kind == "shade":
        return '<path d="M %s,%s H %s M %s,%s L %s,%s L %s,%s" %s/>' % (
            fmt(cx - 4.5), fmt(cy - 3.5), fmt(cx + 4.5), fmt(cx - 4), fmt(cy + 3), fmt(cx), fmt(cy - 1), fmt(cx + 4), fmt(cy + 3), st)
    raise ValueError(kind)


BUTTONS = ["close", "minimize", "maximize", "restore", "alldesktops", "keepabove", "keepbelow", "shade"]


def button_svg(p, kind):
    c = p.c
    w = CLOSE_W if kind == "close" else BUTTON_W
    h = BUTTON_H
    svg = Svg("%s: %s button" % (theme_name(p), kind))
    danger = c["storm"] if p.light else mix(c["storm"], c["red"], 0.25)
    hover_bg = "#ffffff" if not p.light else c["petal2"]
    states = [
        # state, glyph colour, glyph opacity, background colour, background opacity
        ("active", c["text"], 0.92, None, 0),
        ("inactive", c["textFaint"], 0.9, None, 0),
        ("hover", "#ffffff" if kind == "close" else c["textBright"], 1.0, danger if kind == "close" else hover_bg, 0.92 if kind == "close" else 0.12),
        ("hover-inactive", "#ffffff" if kind == "close" else c["text"], 1.0, danger if kind == "close" else hover_bg, 0.80 if kind == "close" else 0.10),
        ("pressed", "#ffffff" if kind == "close" else c["textBright"], 1.0, mix(danger, "#000000", 0.2) if kind == "close" else c["accent"], 1.0 if kind == "close" else 0.30),
        ("pressed-inactive", "#ffffff" if kind == "close" else c["text"], 1.0, mix(danger, "#000000", 0.2) if kind == "close" else c["accent"], 0.9 if kind == "close" else 0.24),
        ("deactivated", c["textFaint"], 0.35, None, 0),
        ("deactivated-inactive", c["textFaint"], 0.25, None, 0),
    ]
    y = 0
    for state, colour, opacity, bg, bg_alpha in states:
        body = '<rect x="0" y="0" width="%d" height="%d" style="fill:#000000;fill-opacity:0;stroke:none"/>' % (w, h)
        if bg:
            body += '<rect x="2" y="2" width="%d" height="%d" rx="6" style="fill:%s;fill-opacity:%s;stroke:none"/>' % (w - 4, h - 4, bg, fmt(bg_alpha))
        body += _glyph(kind, w, h, colour, opacity)
        svg.add(state + "-center", body, 0, y)
        y += h + 4
    svg.grow(w, y)
    return svg.render()


def rc(p):
    c = p.c
    t = TITLE
    return (
        "# %s window frame for RBiPlaneDE. Made by tools/build.py (MIT).\n"
        "[General]\n"
        "ActiveTextColor=%s,255\nInactiveTextColor=%s,255\n"
        "Animation=120\nTitleAlignment=Left\nTitleVerticalAlignment=Center\n"
        "UseTextShadow=false\nHaloActive=false\nHaloInactive=false\n"
        "LeftButtons=M\nRightButtons=IAX\nShadow=true\nDecorationPosition=0\n\n"
        "[Layout]\n"
        "BorderLeft=4\nBorderRight=4\nBorderBottom=4\nBorderTop=0\n"
        "TitleEdgeTop=%d\nTitleEdgeBottom=%d\nTitleEdgeLeft=6\nTitleEdgeRight=6\n"
        "TitleEdgeTopMaximized=0\nTitleEdgeBottomMaximized=0\nTitleEdgeLeftMaximized=0\nTitleEdgeRightMaximized=0\n"
        "TitleBorderLeft=8\nTitleBorderRight=8\nTitleHeight=%d\n"
        "ButtonWidth=%d\nButtonWidthClose=%d\nButtonHeight=%d\nButtonSpacing=2\nButtonMarginTop=0\nExplicitButtonSpacer=8\n"
        "PaddingTop=%d\nPaddingBottom=%d\nPaddingLeft=%d\nPaddingRight=%d\n"
    ) % (theme_name(p), rgb_str(c["text"]), rgb_str(c["textMuted"]),
         t["edge_top"], t["edge_bottom"], t["height"], BUTTON_W, CLOSE_W, BUTTON_H,
         SHADOW, SHADOW, SHADOW, SHADOW)


def files(p, version):
    tid = theme_id(p)
    base = "aurorae/%s/" % tid
    out = {
        base + "decoration.svg": decoration_svg(p),
        base + tid + "rc": rc(p),
        base + "metadata.desktop": (
            "[Desktop Entry]\nName=%s\nComment=Glass window frames in %s, for RBiPlaneDE\n"
            "X-KDE-PluginInfo-Author=E_DX (Edx-X11)\nX-KDE-PluginInfo-Email=142403504+Edx-X11@users.noreply.github.com\n"
            "X-KDE-PluginInfo-Name=%s\nX-KDE-PluginInfo-Version=%s\nX-KDE-PluginInfo-Website=https://github.com/Edx-X11/RBiPlaneDE\n"
            "X-KDE-PluginInfo-License=MIT\n") % (theme_name(p), p.name, tid, version),
    }
    for kind in BUTTONS:
        out[base + kind + ".svg"] = button_svg(p, kind)
    return out
