"""The E_DX Rose palette, read from palette/edx-rose.json.

Every colour RBiPlaneDE uses comes from here, so a colour changed in E_DX Rose
(and synced with tools/sync-palette.sh) changes every theme file on the next build.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PALETTE_FILE = os.path.join(ROOT, "palette", "edx-rose.json")


def rgb(hex_):
    return tuple(int(hex_[i:i + 2], 16) for i in (1, 3, 5))


def hex_of(r, g, b):
    return "#" + "".join("%02x" % max(0, min(255, round(v))) for v in (r, g, b))


def mix(a, b, t):
    """Mixes a into b: t = 0 gives a, 1 gives b."""
    x, y = rgb(a), rgb(b)
    return hex_of(*(x[i] + (y[i] - x[i]) * t for i in range(3)))


def rgb_str(hex_):
    return ",".join(str(v) for v in rgb(hex_))


def luminance(hex_):
    def chan(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (chan(v) for v in rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = luminance(a), luminance(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


class Palette:
    """One variant of the palette: c['night1'], c['text'] (roles), ansi['red'] ..."""

    def __init__(self, data, variant=None):
        self.data = data
        self.version = data["version"]
        v = None
        if variant:
            v = next((x for x in data.get("variants", []) if x["id"] == variant), None)
            if v is None:
                raise KeyError("no variant %r in the palette" % variant)
        self.variant = variant
        self.light = bool(v and v.get("light"))
        self.name = v["name"] if v else data["name"]
        self.c = {}
        for group in data["groups"]:
            for colour in group["colors"]:
                self.c[colour["id"]] = (v["colors"].get(colour["id"]) if v else None) or colour["hex"]
        for role, target in data["roles"].items():
            self.c[role] = self.c[target]
        self.c["onAccent"] = "#ffffff" if self.light else self.c["textBright"]
        self.ansi = dict(v["ansi"] if v else data["ansi"])

    def __getitem__(self, key):
        return self.c[key]


def load():
    with open(PALETTE_FILE, encoding="utf-8") as f:
        data = json.load(f)
    return data, Palette(data), Palette(data, "dawn")


ANSI_ORDER = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
              "brightBlack", "brightRed", "brightGreen", "brightYellow", "brightBlue",
              "brightMagenta", "brightCyan", "brightWhite"]
