#!/usr/bin/env python3
"""Puts frame SVGs together the way Plasma does, so they can be checked in a browser.

Plasma (KSvg's FrameSvg) draws the four corners at their own size, stretches the
borders along their length and stretches the centre over the rest. This does
the same with plain SVG transforms. tests/test_svgs.py uses it to check every
frame; tools/mockup.py uses it to draw a picture of the desktop.
"""
import re
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
PIECES = ["topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"]


class Sheet:
    def __init__(self, path_or_text, tag="s"):
        text = open(path_or_text, encoding="utf-8").read() if not path_or_text.lstrip().startswith("<") else path_or_text
        # gradients are named g1, g2 ... in every sheet; give each sheet its own names
        text = re.sub(r'id="(g\d+)"', lambda m: 'id="%s%s"' % (tag, m.group(1)), text)
        text = re.sub(r'url\(#(g\d+)\)', lambda m: 'url(#%s%s)' % (tag, m.group(1)), text)
        self.text = text
        self.root = ET.fromstring(text)
        self.by_id = {el.get("id"): el for el in self.root.iter() if el.get("id")}
        m = re.search(r'<style[^>]*id="current-color-scheme"[^>]*>(.*?)</style>', text, re.S)
        self.style = m.group(1) if m else ""
        defs = self.root.find("{%s}defs" % SVG_NS)
        self.defs = "".join(ET.tostring(d, encoding="unicode") for d in defs) if defs is not None else ""

    def has(self, element_id):
        return element_id in self.by_id

    def box(self, element_id):
        """(x, y, w, h) of a piece in its own frame coordinates, from its sizing rectangle."""
        el = self.by_id[element_id]
        if el.tag == "{%s}rect" % SVG_NS:
            return 0.0, 0.0, float(el.get("width")), float(el.get("height"))
        inner = list(el)
        if len(inner) == 1 and inner[0].tag == "{%s}g" % SVG_NS:
            for child in inner[0]:
                if child.tag == "{%s}rect" % SVG_NS:
                    return float(child.get("x", 0)), float(child.get("y", 0)), float(child.get("width")), float(child.get("height"))
        rect = el.find("{%s}rect" % SVG_NS)
        return float(rect.get("x", 0)), float(rect.get("y", 0)), float(rect.get("width")), float(rect.get("height"))

    def content(self, element_id):
        """The piece's drawing, in its frame coordinates."""
        el = self.by_id[element_id]
        inner = list(el)
        if len(inner) == 1 and inner[0].tag == "{%s}g" % SVG_NS:
            return "".join(ET.tostring(c, encoding="unicode") for c in inner[0])
        return "".join(ET.tostring(c, encoding="unicode") for c in inner)

    def size(self, element_id):
        return self.box(element_id)[2:]

    def frame(self, prefix, x, y, w, h, borders=("top", "bottom", "left", "right"), offset=(0, 0)):
        """SVG markup for the frame `prefix` drawn into the rectangle (x, y, w, h)."""
        lw = self.size(prefix + "left")[0] if "left" in borders else 0
        rw = self.size(prefix + "right")[0] if "right" in borders else 0
        th = self.size(prefix + "top")[1] if "top" in borders else 0
        bh = self.size(prefix + "bottom")[1] if "bottom" in borders else 0
        x -= offset[0]
        y -= offset[1]
        cols = {"left": (x, lw), "center": (x + lw, w - lw - rw), "right": (x + w - rw, rw)}
        rows = {"top": (y, th), "center": (y + th, h - th - bh), "bottom": (y + h - bh, bh)}
        out = []
        for piece in PIECES:
            if piece == "center":
                r, c = "center", "center"
            elif piece in ("top", "bottom"):
                r, c = piece, "center"
            elif piece in ("left", "right"):
                r, c = "center", piece
            else:
                r = "top" if piece.startswith("top") else "bottom"
                c = "left" if piece.endswith("left") else "right"
            dx, dw = cols[c]
            dy, dh = rows[r]
            if dw <= 0 or dh <= 0 or not self.has(prefix + piece):
                continue
            px, py, pw, ph = self.box(prefix + piece)
            out.append('<g transform="translate(%g,%g) scale(%g,%g) translate(%g,%g)">%s</g>' % (
                dx, dy, dw / pw, dh / ph, -px, -py, self.content(prefix + piece)))
        return "".join(out)
