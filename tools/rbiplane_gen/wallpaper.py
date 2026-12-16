"""Original RBiPlane wallpapers and the small pictures other themes need.

The wallpaper is panes of rose glass rising across a dusk sky: one dark image
(E_DX Rose) and one light image (Rose Dawn) in a single wallpaper package, so
Plasma 6.5 and newer shows the right one for the time of day.

Pictures take a while to draw and are kept in git. `tools/build.py --images`
redraws them; `--check` makes sure they were drawn from the current palette and
code (via themes/images.stamp).
"""
import hashlib
import io
import json
import math
import os

from .palette import PALETTE_FILE, ROOT, rgb

SIZES = [(3840, 2160), (2560, 1600), (1920, 1080), (1080, 1920)]
WP = "wallpapers/RBiPlane/"
STAMP = "images.stamp"
SMALL = ["plymouth/rbiplane/logo.png", "plymouth/rbiplane/dot.png", "plymouth/rbiplane/entry.png",
         "plymouth/rbiplane/bullet.png", "sddm/rbiplane/background.jpg"]


def image_files():
    out = [STAMP, WP + "contents/screenshot.jpg"] + list(SMALL)
    for w, h in SIZES:
        out.append(WP + "contents/images/%dx%d.jpg" % (w, h))
        out.append(WP + "contents/images_dark/%dx%d.jpg" % (w, h))
    return out


def metadata(version):
    return {WP + "metadata.json": json.dumps({
        "KPackageStructure": "Wallpaper/Images",
        "KPlugin": {
            "Authors": [{"Email": "142403504+Edx-X11@users.noreply.github.com", "Name": "E_DX (Edx-X11)"}],
            "Id": "RBiPlane",
            "License": "MIT",
            "Name": "RBiPlane",
            "Description": "Panes of rose glass at dusk (dark) and at dawn (light).",
            "Version": version,
        },
    }, indent=4, ensure_ascii=False) + "\n"}


def stamp():
    h = hashlib.sha256()
    here = os.path.dirname(__file__)
    for path in (os.path.join(here, "wallpaper.py"), os.path.join(here, "icons.py"), PALETTE_FILE):
        with open(path, "rb") as f:
            h.update(f.read())
    return "sha256 " + h.hexdigest() + "\n"


def check():
    out = []
    base = os.path.join(ROOT, "themes")
    missing = [p for p in image_files() if not os.path.exists(os.path.join(base, p))]
    for p in missing:
        out.append("missing picture: themes/" + p)
    try:
        with open(os.path.join(base, STAMP), encoding="utf-8") as f:
            have = f.read()
    except FileNotFoundError:
        have = ""
    if have != stamp():
        out.append("the pictures were drawn from older code or colours: run tools/build.py --images")
    return out


# ---------------------------------------------------------------- drawing
def _np():
    import numpy as np
    return np


def _lin(hex_):
    np = _np()
    return np.array(rgb(hex_), dtype=np.float32) / 255.0


def _rounded_rect_sdf(X, Y, cx, cy, hw, hh, r, angle):
    np = _np()
    ca, sa = math.cos(angle), math.sin(angle)
    u = (X - cx) * ca + (Y - cy) * sa
    v = -(X - cx) * sa + (Y - cy) * ca
    qx = np.abs(u) - hw + r
    qy = np.abs(v) - hh + r
    outside = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2)
    inside = np.minimum(np.maximum(qx, qy), 0)
    return outside + inside - r, u, v


def _blur_small(arr, w, h, radius, scale=4):
    """Blur an alpha map cheaply: shrink, blur, grow back."""
    np = _np()
    from PIL import Image, ImageFilter
    small = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).resize((w // scale, h // scale), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(radius / scale))
    return np.asarray(small.resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0


# Panes: centre (fraction of width/height), half size (fraction of height), angle (degrees), strength
PANES = [
    (0.27, 0.70, 0.34, 0.15, -14, 1.00),
    (0.50, 0.51, 0.29, 0.13, -22, 0.85),
    (0.72, 0.35, 0.22, 0.10, -30, 0.75),
    (0.87, 0.22, 0.13, 0.062, -37, 0.62),
    (0.95, 0.13, 0.07, 0.034, -43, 0.50),
    (0.10, 0.90, 0.20, 0.08, -9, 0.45),
]


def _scene(p, w, h, seed):
    """One wallpaper as an HxWx3 float image in 0..1."""
    np = _np()
    c = p.c
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    s = min(w, h)
    t = (Y / h) * 0.8 + (X / w) * 0.2
    if p.light:
        top, bottom = _lin("#fbf4f5"), _lin("#ead3da")
    else:
        top, bottom = _lin(c["frame"]), _lin(c["raised"])
    img = top[None, None, :] * (1 - t[..., None]) + bottom[None, None, :] * t[..., None]

    def glow(fx, fy, radius, colour, strength):
        d2 = ((X - fx * w) ** 2 + (Y - fy * h) ** 2) / (radius * s) ** 2
        a = (strength * np.exp(-d2 * 1.6))[..., None]
        col = _lin(colour)[None, None, :]
        return a, col

    if p.light:
        glows = [(0.74, 0.36, 0.75, "#f3c1c9", 0.55), (0.18, 0.80, 0.70, "#d9c8f2", 0.40), (0.95, 0.95, 0.5, "#f5c9b0", 0.30)]
    else:
        glows = [(0.74, 0.36, 0.80, "#c46b78", 0.55), (0.20, 0.82, 0.70, "#8c6bc7", 0.34), (0.96, 0.98, 0.55, "#c45478", 0.30)]
    for fx, fy, r, col, st in glows:
        a, colv = glow(fx, fy, r, col, st)
        if p.light:
            img = img * (1 - a) + colv * a
        else:
            img = 1 - (1 - img) * (1 - a * colv)   # screen: light adds up like light

    for fx, fy, fhw, fhh, deg, strength in PANES:
        cx, cy = fx * w, fy * h
        hw, hh = fhw * s, fhh * s
        r = 0.018 * s
        ang = math.radians(deg)
        d, u, v = _rounded_rect_sdf(X, Y, cx, cy, hw, hh, r, ang)
        inside = np.clip(0.5 - d, 0, 1)
        # soft shadow below the pane
        ds, _, _ = _rounded_rect_sdf(X, Y, cx, cy + 0.02 * s, hw, hh, r, ang)
        shadow = _blur_small(np.clip(0.5 - ds, 0, 1), w, h, 0.03 * s) * (1 - inside)
        shade = (0.22 if p.light else 0.45) * strength
        img = img * (1 - shadow[..., None] * shade)
        # the glass: a lift, a tint, and light falling from the top-left
        across = np.clip(0.5 - 0.5 * (u / hw) * 0.6 - 0.5 * (v / hh) * 0.6, 0, 1)
        if p.light:
            tint, lift = _lin("#ffffff"), 0.30 + 0.20 * across
        else:
            tint, lift = _lin(c["bloom1"]), 0.06 + 0.07 * across
        a = (inside * lift * strength)[..., None]
        img = img * (1 - a) + tint[None, None, :] * a
        # bright rim, strongest along the top and left edges
        rim = np.clip(1.2 - np.abs(d + 1.2) / 1.0, 0, 1) * np.clip(0.35 + 0.65 * (-(v / hh)) * 0.5 + 0.5 * (-(u / hw)) * 0.3, 0.15, 1)
        rim_a = (rim * (0.55 if p.light else 0.38) * strength)[..., None]
        img = img * (1 - rim_a) + _lin("#ffffff")[None, None, :] * rim_a

    # fine grain stops banding in the smooth gradients
    rng = np.random.default_rng(seed)
    img = img + (rng.standard_normal((h, w, 1)).astype(np.float32) * (1.2 / 255))
    return np.clip(img, 0, 1)


def _jpeg(arr, quality=92):
    np = _np()
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray((arr * 255 + 0.5).astype(np.uint8)).save(buf, "JPEG", quality=quality, subsampling=0)
    return buf.getvalue()


def _png(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def _mark_png(p, size):
    """The plane mark as a picture (Plymouth cannot read SVG)."""
    from PIL import Image, ImageDraw
    k = 4
    big = Image.new("RGBA", (64 * k, 64 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    nose, wing, fold, tail, keel = (56, 8), (7, 29), (27, 37), (35, 57), (31, 44)
    sc = lambda pts: [(x * k, y * k) for x, y in pts]
    d.polygon(sc([nose, wing, fold]), fill=rgb(p.c["bloom1"]) + (255,))
    d.polygon(sc([nose, fold, tail]), fill=rgb(p.c["bloom0"]) + (255,))
    d.polygon(sc([fold, keel, tail]), fill=rgb(p.c["dusk"]) + (255,))
    d.line(sc([wing, nose, tail]), fill=(255, 255, 255, 140), width=int(1.4 * k), joint="curve")
    return big.resize((size, size), Image.LANCZOS)


def _round_box(w, h, r, fill, outline=None, k=4):
    from PIL import Image, ImageDraw
    big = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([0, 0, w * k - 1, h * k - 1], r * k, fill=fill, outline=outline, width=k if outline else 0)
    return big.resize((w, h), Image.LANCZOS)


def render(rose, dawn):
    """Every picture, as {path under themes/: bytes}."""
    from PIL import Image
    np = _np()
    out = {}
    big = {"images_dark": _scene(rose, 3840, 2160, 7), "images": _scene(dawn, 3840, 2160, 11)}
    tall = {"images_dark": _scene(rose, 1080, 1920, 13), "images": _scene(dawn, 1080, 1920, 17)}
    for folder in ("images", "images_dark"):
        for w, h in SIZES:
            if (w, h) == (1080, 1920):
                arr = tall[folder]
            elif (w, h) == (3840, 2160):
                arr = big[folder]
            else:
                src = Image.fromarray((big[folder] * 255 + 0.5).astype(np.uint8))
                # crop to the aspect ratio first, then scale
                sw, sh = src.size
                want = w / h
                if sw / sh > want:
                    nw = int(sh * want)
                    src = src.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
                else:
                    nh = int(sw / want)
                    src = src.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
                arr = np.asarray(src.resize((w, h), Image.LANCZOS), dtype=np.float32) / 255.0
            out[WP + "contents/%s/%dx%d.jpg" % (folder, w, h)] = _jpeg(arr)
    thumb = Image.fromarray((big["images_dark"] * 255 + 0.5).astype(np.uint8)).resize((640, 360), Image.LANCZOS)
    buf = io.BytesIO()
    thumb.save(buf, "JPEG", quality=90)
    out[WP + "contents/screenshot.jpg"] = buf.getvalue()
    sddm_bg = Image.fromarray((big["images_dark"] * 255 + 0.5).astype(np.uint8)).resize((1920, 1080), Image.LANCZOS)
    buf = io.BytesIO()
    sddm_bg.save(buf, "JPEG", quality=90)
    out["sddm/rbiplane/background.jpg"] = buf.getvalue()

    c = rose.c
    out["plymouth/rbiplane/logo.png"] = _png(_mark_png(rose, 160))
    out["plymouth/rbiplane/dot.png"] = _png(_round_box(10, 10, 5, rgb(c["accent"]) + (255,)))
    out["plymouth/rbiplane/entry.png"] = _png(_round_box(320, 40, 10, rgb(c["raised"]) + (230,), outline=rgb(c["border"]) + (255,)))
    out["plymouth/rbiplane/bullet.png"] = _png(_round_box(8, 8, 4, rgb(c["text"]) + (255,)))
    out[STAMP] = stamp().encode()
    return out
