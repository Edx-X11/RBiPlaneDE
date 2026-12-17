"""Frame SVGs for Plasma styles and Aurorae window decorations.

Plasma (KSvg) draws a frame from nine named elements: topleft, top, topright,
left, center, right, bottomleft, bottom and bottomright. Corners and borders keep
their native size, the borders stretch along their length and the centre fills
the rest. Every border on a side shares one thickness, taken from the "top" and
"left" elements.

Everything here is drawn from scratch as vectors, so the frames stay sharp at any
scale. Shadows are soft rings made from gradients, never bitmaps, so a build
gives the same bytes on every machine.
"""
import math

PIECES = ["topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"]


def fmt(v):
    """Short, stable number formatting."""
    if isinstance(v, int):
        return str(v)
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Paint:
    """A fill or stroke: a colour-scheme class (follows the user's colours) or a fixed colour."""

    def __init__(self, colour=None, opacity=1.0, scheme=None):
        self.colour, self.opacity, self.scheme = colour, opacity, scheme

    def fill(self):
        if self.scheme:
            return 'class="ColorScheme-%s" style="fill:currentColor;fill-opacity:%s;stroke:none"' % (self.scheme, fmt(self.opacity))
        return 'style="fill:%s;fill-opacity:%s;stroke:none"' % (self.colour, fmt(self.opacity))

    def stroke(self, width=1.0):
        if self.scheme:
            return ('class="ColorScheme-%s" style="fill:none;stroke:currentColor;stroke-opacity:%s;stroke-width:%s"'
                    % (self.scheme, fmt(self.opacity), fmt(width)))
        return 'style="fill:none;stroke:%s;stroke-opacity:%s;stroke-width:%s"' % (self.colour, fmt(self.opacity), fmt(width))


class Glass:
    """How a frame looks: tint, rim, the bright top edge and the sheen of the glass."""

    def __init__(self, fill, rim=None, highlight=None, sheen=0.0, sheen_colour="#ffffff"):
        self.fill, self.rim, self.highlight = fill, rim, highlight
        self.sheen, self.sheen_colour = sheen, sheen_colour


class Shadow:
    def __init__(self, size, alpha, colour="#000000"):
        self.size, self.alpha, self.colour = size, alpha, colour

    def stops(self, start):
        """A soft, roughly Gaussian falloff from `start` (the window edge) to 1."""
        out = []
        for i in range(7):
            t = i / 6
            a = self.alpha * math.exp(-((2.6 * t) ** 2) / 2) if i < 6 else 0.0
            out.append((start + (1 - start) * t, a))
        return out


class Svg:
    """Collects defs and named elements, then writes one SVG document."""

    def __init__(self, title):
        self.title = title
        self.defs = []
        self.body = []
        self.width = 0
        self.height = 0
        self.ids = set()
        self._grad = 0

    def grad_id(self):
        self._grad += 1
        return "g%d" % self._grad

    def add(self, element_id, inner, x=0, y=0):
        if element_id in self.ids:
            raise ValueError("duplicate SVG id " + element_id)
        self.ids.add(element_id)
        self.body.append('<g id="%s" transform="translate(%s,%s)">%s</g>' % (element_id, fmt(x), fmt(y), inner))

    def hint(self, element_id, x, y, w, h):
        """Hint elements tell Plasma a size (margins, insets); only their size matters."""
        if element_id in self.ids:
            raise ValueError("duplicate SVG id " + element_id)
        self.ids.add(element_id)
        self.body.append('<rect id="%s" x="%s" y="%s" width="%s" height="%s" style="fill:#ff00ff;fill-opacity:0.6"/>'
                         % (element_id, fmt(x), fmt(y), fmt(w), fmt(h)))

    def grow(self, w, h):
        self.width = max(self.width, math.ceil(w))
        self.height = max(self.height, math.ceil(h))

    def render(self, scheme_style=None):
        head = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<!-- %s. Made by tools/build.py in https://github.com/Edx-X11/RBiPlaneDE (MIT). -->\n'
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                'version="1.1" width="%d" height="%d" viewBox="0 0 %d %d">\n' % (self.title, self.width, self.height, self.width, self.height))
        defs = ""
        if scheme_style:
            defs += '<style type="text/css" id="current-color-scheme">%s</style>\n' % scheme_style
        if self.defs:
            defs += "<defs>\n" + "\n".join(self.defs) + "\n</defs>\n"
        return head + defs + "\n".join(self.body) + "\n</svg>\n"


# The default colours Plasma replaces with the user's colour scheme.
SCHEME_STYLE = (".ColorScheme-Text{color:#f1dfe3;} .ColorScheme-Background{color:#24131b;} "
                ".ColorScheme-Highlight{color:#c46b78;} .ColorScheme-ViewBackground{color:#160c12;} "
                ".ColorScheme-ButtonBackground{color:#331a26;} .ColorScheme-NegativeText{color:#ec7a98;}")


def _quarter(cx, cy, r, sx, sy):
    """Points of a quarter circle around (cx, cy), from the side edge to the top edge, mirrored by sx/sy."""
    return (cx + sx * r, cy), (cx, cy + sy * r)


def _sweep(sx, sy):
    # A top-left corner goes from the left edge up to the top edge clockwise (sweep 1).
    return 1 if sx * sy > 0 else 0


class Frame:
    """A rounded window shape inside a frame of padding (where the shadow lives).

    full frame: W x H; the window is the rounded rect [pad, pad, W - pad, H - pad].
    The nine pieces cut the frame at pad + r from each edge, so each rounded corner
    sits inside its corner piece and every piece can be drawn on its own.
    """

    def __init__(self, r, centre=16, pad=0, shadow=None, glass=None):
        self.r, self.c, self.pad = r, centre, pad
        self.shadow, self.glass = shadow, glass
        self.edge = pad + r            # thickness of every border piece
        self.size = 2 * self.edge + centre

    def box(self, piece):
        e, c = self.edge, self.c
        col = {"left": 0, "center": 1, "right": 2}
        row = {"top": 0, "center": 1, "bottom": 2}
        if piece == "center":
            ci, ri = 1, 1
        elif piece in ("top", "bottom"):
            ci, ri = 1, row[piece]
        elif piece in ("left", "right"):
            ci, ri = col[piece], 1
        else:
            ri = 0 if piece.startswith("top") else 2
            ci = 0 if piece.endswith("left") else 2
        starts = [0, e, e + c]
        lens = [e, c, e]
        return starts[ci], starts[ri], lens[ci], lens[ri], ci, ri

    # ---------- window shape, per piece ----------
    def _corner_geometry(self, ci, ri):
        """Centre of the corner's arc and the mirror signs, in frame coordinates."""
        p, r, s = self.pad, self.r, self.size
        cx = p + r if ci == 0 else s - p - r
        cy = p + r if ri == 0 else s - p - r
        sx = -1 if ci == 0 else 1
        sy = -1 if ri == 0 else 1
        return cx, cy, sx, sy

    def shape_path(self, piece, inset=0.0):
        """The window area inside this piece (a quarter disc or a rectangle)."""
        x, y, w, h, ci, ri = self.box(piece)
        p, s = self.pad, self.size
        x0, y0, x1, y1 = max(x, p), max(y, p), min(x + w, s - p), min(y + h, s - p)
        if ci != 1 and ri != 1:
            cx, cy, sx, sy = self._corner_geometry(ci, ri)
            r = self.r - inset
            (ax, ay), (bx, by) = _quarter(cx, cy, r, sx, sy)
            return "M %s,%s A %s,%s 0 0 %d %s,%s L %s,%s Z" % (
                fmt(ax), fmt(ay), fmt(r), fmt(r), _sweep(sx, sy), fmt(bx), fmt(by), fmt(cx), fmt(cy))
        return "M %s,%s H %s V %s H %s Z" % (fmt(x0), fmt(y0), fmt(x1), fmt(y1), fmt(x0))

    def edge_path(self, piece, inset):
        """A line along the window's outer edge in this piece, `inset` px inside it."""
        x, y, w, h, ci, ri = self.box(piece)
        p, s = self.pad, self.size
        if piece == "center":
            return None
        if ci != 1 and ri != 1:
            cx, cy, sx, sy = self._corner_geometry(ci, ri)
            r = self.r - inset
            (ax, ay), (bx, by) = _quarter(cx, cy, r, sx, sy)
            return "M %s,%s A %s,%s 0 0 %d %s,%s" % (fmt(ax), fmt(ay), fmt(r), fmt(r), _sweep(sx, sy), fmt(bx), fmt(by))
        if ri == 0:
            yy = p + inset
            return "M %s,%s H %s" % (fmt(x), fmt(yy), fmt(x + w))
        if ri == 2:
            yy = s - p - inset
            return "M %s,%s H %s" % (fmt(x), fmt(yy), fmt(x + w))
        xx = p + inset if ci == 0 else s - p - inset
        return "M %s,%s V %s" % (fmt(xx), fmt(y), fmt(y + h))

    def edge_band(self, piece, inset, width=1.0):
        """A filled strip `width` px wide along the window's edge, centred `inset` px inside it.

        Lines are drawn as filled shapes, not strokes: a stroke's bounds reach half its width past the piece, and
        Plasma sizes each piece by its bounds, so the stretched edges came out with clear bands at the corners."""
        x, y, w, h, ci, ri = self.box(piece)
        p, s = self.pad, self.size
        lo, hi = inset - width / 2, inset + width / 2
        if piece == "center":
            return None
        if ci != 1 and ri != 1:
            cx, cy, sx, sy = self._corner_geometry(ci, ri)
            ro, rn = self.r - lo, self.r - hi   # outer and inner radius of the band
            (ax, ay), (bx, by) = _quarter(cx, cy, ro, sx, sy)
            (cx2, cy2), (dx, dy) = _quarter(cx, cy, rn, sx, sy)
            sw = _sweep(sx, sy)
            return ("M %s,%s A %s,%s 0 0 %d %s,%s L %s,%s A %s,%s 0 0 %d %s,%s Z"
                    % (fmt(ax), fmt(ay), fmt(ro), fmt(ro), sw, fmt(bx), fmt(by),
                       fmt(dx), fmt(dy), fmt(rn), fmt(rn), 1 - sw, fmt(cx2), fmt(cy2)))
        if ri == 0:
            return "M %s,%s H %s V %s H %s Z" % (fmt(x), fmt(p + lo), fmt(x + w), fmt(p + hi), fmt(x))
        if ri == 2:
            return "M %s,%s H %s V %s H %s Z" % (fmt(x), fmt(s - p - hi), fmt(x + w), fmt(s - p - lo), fmt(x))
        x0 = p + lo if ci == 0 else s - p - hi
        return "M %s,%s V %s H %s V %s Z" % (fmt(x0), fmt(y), fmt(y + h), fmt(x0 + width), fmt(y))

    # ---------- shadow ----------
    def shadow_parts(self, svg, piece):
        """Gradient shapes for the shadow outside the window, inside this piece."""
        sh = self.shadow
        if not sh or sh.size <= 0:
            return ""
        x, y, w, h, ci, ri = self.box(piece)
        p, s, r = self.pad, self.size, self.r
        if piece == "center":
            return ""
        gid = svg.grad_id()
        if ci != 1 and ri != 1:
            cx, cy, sx, sy = self._corner_geometry(ci, ri)
            outer = r + sh.size
            stops = "".join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (fmt(o), sh.colour, fmt(a))
                            for o, a in sh.stops(r / outer))
            svg.defs.append('<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="%s" cy="%s" r="%s">%s</radialGradient>'
                            % (gid, fmt(cx), fmt(cy), fmt(outer), stops))
            (ax, ay), (bx, by) = _quarter(cx, cy, r, sx, sy)
            (ox, oy), (qx, qy) = _quarter(cx, cy, outer, sx, sy)
            sw = _sweep(sx, sy)
            # ring sector: outer arc one way, inner arc back
            d = "M %s,%s A %s,%s 0 0 %d %s,%s L %s,%s A %s,%s 0 0 %d %s,%s Z" % (
                fmt(ox), fmt(oy), fmt(outer), fmt(outer), sw, fmt(qx), fmt(qy),
                fmt(bx), fmt(by), fmt(r), fmt(r), 1 - sw, fmt(ax), fmt(ay))
            return '<path d="%s" style="fill:url(#%s);stroke:none"/>' % (d, gid)
        # a straight band from the window edge out to the frame edge
        if ri == 0:
            x1, y1, x2, y2 = 0, p, 0, p - sh.size
            band = (x, p - sh.size, x + w, p)
        elif ri == 2:
            x1, y1, x2, y2 = 0, s - p, 0, s - p + sh.size
            band = (x, s - p, x + w, s - p + sh.size)
        elif ci == 0:
            x1, y1, x2, y2 = p, 0, p - sh.size, 0
            band = (p - sh.size, y, p, y + h)
        else:
            x1, y1, x2, y2 = s - p, 0, s - p + sh.size, 0
            band = (s - p, y, s - p + sh.size, y + h)
        stops = "".join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (fmt(o), sh.colour, fmt(a))
                        for o, a in sh.stops(0.0))
        svg.defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>'
                        % (gid, fmt(x1), fmt(y1), fmt(x2), fmt(y2), stops))
        bx0, by0, bx1, by1 = band
        return '<rect x="%s" y="%s" width="%s" height="%s" style="fill:url(#%s);stroke:none"/>' % (
            fmt(bx0), fmt(by0), fmt(bx1 - bx0), fmt(by1 - by0), gid)

    # ---------- glass ----------
    def glass_parts(self, svg, piece, glass=None, solid=False):
        g = glass or self.glass
        x, y, w, h, ci, ri = self.box(piece)
        out = ['<path d="%s" %s/>' % (self.shape_path(piece), g.fill.fill())]
        if g.sheen and not solid:
            if ri == 0:
                out.append('<path d="%s" style="fill:%s;fill-opacity:%s;stroke:none"/>' % (self.shape_path(piece), g.sheen_colour, fmt(g.sheen)))
            elif ri == 1:
                gid = svg.grad_id()
                svg.defs.append('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1">'
                                '<stop offset="0" stop-color="%s" stop-opacity="%s"/>'
                                '<stop offset="0.55" stop-color="%s" stop-opacity="0"/></linearGradient>'
                                % (gid, g.sheen_colour, fmt(g.sheen), g.sheen_colour))
                out.append('<path d="%s" style="fill:url(#%s);stroke:none"/>' % (self.shape_path(piece), gid))
        if g.rim:
            d = self.edge_band(piece, 0.5)
            if d:
                out.append('<path d="%s" %s/>' % (d, g.rim.fill()))
        if g.highlight and ri == 0:
            d = self.edge_band(piece, 1.5)
            if d:
                out.append('<path d="%s" %s/>' % (d, g.highlight.fill()))
        return out

    def mask_parts(self, piece):
        return ['<path d="%s" style="fill:#000000;stroke:none"/>' % self.shape_path(piece)]

    def bounds(self, piece):
        """An invisible rectangle the exact size of the piece, so Plasma measures it right."""
        x, y, w, h, _, _ = self.box(piece)
        return '<rect x="%s" y="%s" width="%s" height="%s" style="fill:#000000;fill-opacity:0;stroke:none"/>' % (
            fmt(x), fmt(y), fmt(w), fmt(h))

    def emit(self, svg, prefix, ox, oy, kind="glass", glass=None, solid=False):
        """Adds the nine pieces named prefix + piece, laid out at (ox, oy) on the sheet."""
        for piece in PIECES:
            x, y, w, h, _, _ = self.box(piece)
            parts = [self.bounds(piece)]
            if kind == "glass":
                parts.append(self.shadow_parts(svg, piece))
                parts += self.glass_parts(svg, piece, glass, solid)
            elif kind == "mask":
                parts += self.mask_parts(piece)
            elif kind == "shadow":
                parts.append(self.shadow_parts(svg, piece))
            # each piece is drawn in frame coordinates; move it so it sits apart on the sheet
            gap = 4
            gx = ox + x + (gap if x > 0 else 0) + (gap if x > self.edge else 0)
            gy = oy + y + (gap if y > 0 else 0) + (gap if y > self.edge else 0)
            svg.add(prefix + piece, '<g transform="translate(%s,%s)">%s</g>' % (fmt(-x), fmt(-y), "".join(p for p in parts if p)), gx, gy)
        span = self.size + 2 * 4
        svg.grow(ox + span, oy + span)
        return span
