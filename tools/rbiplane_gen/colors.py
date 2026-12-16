"""KDE colour schemes and Konsole colours made from the palette."""
from .palette import ANSI_ORDER, mix, rgb_str

HEADER = "# {name} for RBiPlaneDE, made by tools/build.py from the E_DX Rose palette {version}.\n# https://github.com/Edx-X11/RBiPlaneDE (MIT)\n"


def scheme_id(p):
    return "RBiPlaneRoseDawn" if p.light else "RBiPlaneRose"


def scheme_name(p):
    return "RBiPlane Rose Dawn" if p.light else "RBiPlane Rose"


def _group(name, p, bg, alt, fg=None):
    c = p.c
    rows = [
        ("BackgroundAlternate", alt), ("BackgroundNormal", bg),
        ("DecorationFocus", c["accent"]), ("DecorationHover", c["link"]),
        ("ForegroundActive", c["accent"]), ("ForegroundInactive", c["textMuted"]),
        ("ForegroundLink", c["link"]), ("ForegroundNegative", c["error"]),
        ("ForegroundNeutral", c["warning"]), ("ForegroundNormal", fg or c["text"]),
        ("ForegroundPositive", c["success"]), ("ForegroundVisited", c["lilac"]),
    ]
    return "[%s]\n" % name + "".join("%s=%s\n" % (k, rgb_str(v)) for k, v in rows) + "\n"


def kde_colors(p):
    """A Plasma colour scheme (~/.local/share/color-schemes/<id>.colors)."""
    c = p.c
    out = HEADER.format(name=scheme_name(p), version=p.version)
    out += ("[ColorEffects:Disabled]\nColor=%s\nColorAmount=0\nColorEffect=0\nContrastAmount=0.65\n"
            "ContrastEffect=1\nIntensityAmount=0.1\nIntensityEffect=2\n\n") % rgb_str(c["surface"])
    out += ("[ColorEffects:Inactive]\nChangeSelectionColor=true\nColor=%s\nColorAmount=0.025\nColorEffect=2\n"
            "ContrastAmount=0.1\nContrastEffect=2\nEnable=false\nIntensityAmount=0\nIntensityEffect=0\n\n") % rgb_str(c["background"])
    out += _group("Colors:Button", p, c["raised"], c["surface"])
    out += _group("Colors:Complementary", p, c["frame"], c["surface"])
    out += _group("Colors:Header", p, c["surface"], c["raised"])
    out += _group("Colors:Header][Inactive", p, c["surface"], c["raised"], c["textMuted"])
    out += _group("Colors:Selection", p, c["accentStrong"], mix(c["accentStrong"], c["background"], 0.3), c["onAccent"])
    out += _group("Colors:Tooltip", p, c["surface"], c["raised"])
    out += _group("Colors:View", p, c["background"], c["surface"])
    out += _group("Colors:Window", p, c["surface"], c["raised"])
    out += "[General]\nColorScheme=%s\nName=%s\nshadeSortColumn=true\n\n" % (scheme_id(p), scheme_name(p))
    out += "[KDE]\ncontrast=4\n\n"
    out += ("[WM]\nactiveBackground=%s\nactiveBlend=%s\nactiveForeground=%s\n"
            "inactiveBackground=%s\ninactiveBlend=%s\ninactiveForeground=%s\n") % (
        rgb_str(c["surface"]), rgb_str(c["accent"]), rgb_str(c["text"]),
        rgb_str(c["surface"]), rgb_str(c["border"]), rgb_str(c["textFaint"]))
    return out


def konsole_scheme(p, opacity):
    """A Konsole colour scheme. Opacity below 1 with Blur gives the glass look."""
    c, a = p.c, p.ansi
    bg = c["background"]
    out = HEADER.format(name=scheme_name(p), version=p.version)
    out += "[General]\nBlur=true\nColorRandomization=false\nDescription=%s\nOpacity=%s\nWallpaper=\n\n" % (scheme_name(p), opacity)
    rows = [("Background", bg), ("BackgroundIntense", c["frame"]), ("BackgroundFaint", bg),
            ("Foreground", c["text"]), ("ForegroundIntense", c["textBright"]), ("ForegroundFaint", c["textMuted"])]
    for i, name in enumerate(ANSI_ORDER[:8]):
        bright = ANSI_ORDER[i + 8]
        rows += [("Color%d" % i, a[name]), ("Color%dIntense" % i, a[bright]), ("Color%dFaint" % i, mix(a[name], bg, 0.35))]
    out += "".join("[%s]\nColor=%s\n\n" % (k, rgb_str(v)) for k, v in rows)
    return out.rstrip("\n") + "\n"


def konsole_profile(scheme, name):
    return ("[Appearance]\nColorScheme=%s\n\n[General]\nName=%s\nParent=FALLBACK/\nTerminalCenter=true\n"
            "TerminalMargin=10\n\n[Scrolling]\nHistoryMode=2\n") % (scheme, name)
