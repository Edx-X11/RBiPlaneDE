"""RBiPlane Glass: the Plasma style (panels, pop-ups, tooltips, desktop widgets).

The SVGs carry no fixed colours for the glass itself: the tint comes from the
colour scheme in use (ColorScheme-Background), so one style suits both Rose and
Rose Dawn. Any SVG this style leaves out comes from Breeze, the fallback.
"""
import json

from .svg import SCHEME_STYLE, Frame, Glass, Paint, Shadow, Svg

STYLE_ID = "rbiplane-glass"

# (file, corner radius, content margin, shadow size, shadow strength, glass tint when translucent)
SURFACES = [
    ("widgets/panel-background.svg", 12, 4, 14, 0.34, 0.58),
    ("dialogs/background.svg", 12, 8, 18, 0.42, 0.74),
    ("widgets/tooltip.svg", 9, 8, 12, 0.34, 0.82),
    ("widgets/background.svg", 12, 10, 14, 0.30, 0.62),
]


def glass(tint):
    return Glass(
        fill=Paint(scheme="Background", opacity=tint),
        rim=Paint(scheme="Text", opacity=0.14),
        highlight=Paint("#ffffff", 0.10),
        sheen=0.06,
    )


def surface_svg(name, r, margin, shadow_size, shadow_alpha, tint):
    svg = Svg("RBiPlane Glass: " + name)
    y = 0
    frame = Frame(r, glass=glass(tint))
    y += frame.emit(svg, "", 0, y)
    y += frame.emit(svg, "mask-", 0, y, kind="mask")
    shadow = Frame(r, pad=shadow_size, shadow=Shadow(shadow_size, shadow_alpha))
    y += shadow.emit(svg, "shadow-", 0, y, kind="shadow")
    for side in ("top", "bottom", "left", "right"):
        svg.hint("hint-%s-margin" % side, 0, y, margin, margin)
        svg.hint("shadow-hint-%s-margin" % side, margin + 4, y, shadow_size, shadow_size)
        y += max(margin, shadow_size) + 4
    # stretch the borders rather than tiling them: tiles leave seams at fractional scales
    svg.hint("hint-stretch-borders", 0, y, 4, 4)
    y += 8
    svg.grow(margin + shadow_size + 8, y)
    return svg.render(SCHEME_STYLE)


def files(version):
    out = {}
    base = "plasma/desktoptheme/%s/" % STYLE_ID
    for name, r, margin, ssize, salpha, tint in SURFACES:
        # translucent/: used while KWin blurs behind (the usual case)
        out[base + "translucent/" + name] = surface_svg(name, r, margin, ssize, salpha, tint)
        # the plain files: used when blur is off, so the glass is nearly solid
        out[base + name] = surface_svg(name, r, margin, ssize, salpha, 0.96)
        # solid/: panels set to "Opaque" in their settings
        out[base + "solid/" + name] = surface_svg(name, r, margin, ssize, salpha, 1.0)
    out[base + "metadata.json"] = json.dumps({
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {
            "Authors": [{"Email": "142403504+Edx-X11@users.noreply.github.com", "Name": "E_DX (Edx-X11)"}],
            "Category": "",
            "Description": "Rose glass panels and pop-ups for RBiPlaneDE. Follows your colour scheme.",
            "EnabledByDefault": True,
            "Id": STYLE_ID,
            "License": "MIT",
            "Name": "RBiPlane Glass",
            "Version": version,
            "Website": "https://github.com/Edx-X11/RBiPlaneDE",
        },
        "X-Plasma-API": "5.0",
    }, indent=4, ensure_ascii=False) + "\n"
    out[base + "plasmarc"] = (
        "[Settings]\nFallbackTheme=default\n\n"
        "[ContrastEffect]\nenabled=true\ncontrast=0.35\nsaturation=1.9\n\n"
        "[BlurBehindEffect]\nenabled=true\n\n"
        "[AdaptiveTransparency]\nenabled=true\n\n"
        "[Wallpaper]\ndefaultWallpaperTheme=RBiPlane\ndefaultFileSuffix=.jpg\ndefaultWidth=3840\ndefaultHeight=2160\n")
    return out
