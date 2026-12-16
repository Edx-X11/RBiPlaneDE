"""Original RBiPlane wallpapers, and the small pictures other themes need.

Five abstract scenes, each drawn for four times of day:

    panes      panes of rose glass rising across the sky (the RBiPlane wallpaper)
    petals     a bloom of translucent petals
    contours   height lines over a loch-side landscape, like a map of the hills
    ribbons    silk ribbons drifting across
    rain       Glasgow rain on a window, city lights blurred behind it

Every scene is a wallpaper package with a light picture (day) and a dark one
(night), so Plasma 6.5+ switches them with its day and night setting. The
RBiPlane Dynamic wallpaper plugin goes further: it fades through dawn, day,
dusk and night by the clock, using all four pictures.

Pictures take a while to draw and are kept in git. `tools/build.py --images`
redraws them; `--check` makes sure they came from the current code and palette
(via themes/images.stamp).
"""
import hashlib
import io
import json
import math
import os

from .palette import PALETTE_FILE, ROOT, rgb

SCENES = ["panes", "petals", "contours", "ribbons", "rain"]
SCENE_NAMES = {"panes": "RBiPlane", "petals": "RBiPlane Petals", "contours": "RBiPlane Contours",
               "ribbons": "RBiPlane Ribbons", "rain": "RBiPlane Rain"}
SCENE_ABOUT = {
    "panes": "Panes of rose glass rising across the sky.",
    "petals": "A bloom of translucent rose petals.",
    "contours": "Height lines over loch-side hills, like a walker's map.",
    "ribbons": "Silk ribbons drifting across a rose sky.",
    "rain": "Glasgow rain on a window, city lights blurred behind it.",
}
STAGES = ["dawn", "day", "dusk", "night"]
WIDE, TALL = (3840, 2160), (1080, 1920)
MAIN_SIZES = [(3840, 2160), (2560, 1600), (1920, 1080), (1080, 1920)]   # the RBiPlane package
OTHER_SIZES = [(3840, 2160), (1080, 1920)]                                # the others: Plasma scales the nearest
DYNAMIC = "plasma/wallpapers/org.etworks.rbiplane.dynamic/"
STAMP = "images.stamp"
SMALL = ["plymouth/rbiplane/logo.png", "plymouth/rbiplane/dot.png", "plymouth/rbiplane/entry.png",
         "plymouth/rbiplane/bullet.png", "sddm/rbiplane/background.jpg"]


def package_dir(scene):
    return "wallpapers/%s/" % SCENE_NAMES[scene].replace(" ", "-")


def image_files():
    out = [STAMP] + list(SMALL)
    for scene in SCENES:
        base = package_dir(scene)
        out.append(base + "contents/screenshot.jpg")
        for w, h in (MAIN_SIZES if scene == "panes" else OTHER_SIZES):
            out.append(base + "contents/images/%dx%d.jpg" % (w, h))
            out.append(base + "contents/images_dark/%dx%d.jpg" % (w, h))
        for stage in STAGES:
            out.append(DYNAMIC + "contents/images/%s/%s.jpg" % (scene, stage))
    return out


def metadata(version):
    out = {}
    for scene in SCENES:
        out[package_dir(scene) + "metadata.json"] = json.dumps({
            "KPackageStructure": "Wallpaper/Images",
            "KPlugin": {
                "Authors": [{"Email": "142403504+Edx-X11@users.noreply.github.com", "Name": "E_DX (Edx-X11)"}],
                "Id": SCENE_NAMES[scene].replace(" ", "-"),
                "License": "MIT",
                "Name": SCENE_NAMES[scene],
                "Description": SCENE_ABOUT[scene] + " Light by day, dark at night.",
                "Version": version,
            },
        }, indent=4, ensure_ascii=False) + "\n"
    return out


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
    for p in image_files():
        if not os.path.exists(os.path.join(base, p)):
            out.append("missing picture: themes/" + p)
    try:
        with open(os.path.join(base, STAMP), encoding="utf-8") as f:
            have = f.read()
    except FileNotFoundError:
        have = ""
    if have != stamp():
        out.append("the pictures were drawn from older code or colours: run tools/build.py --images")
    return out


# ---------------------------------------------------------------- moods
# Each time of day: sky top and bottom, glows (x, y, radius, colour, strength),
# whether light adds up (screen, for dark skies) and how the glass is lit.
MOODS = {
    "night": dict(top="#0f080c", bottom="#331a26", screen=True, light=False,
                  glows=[(0.74, 0.36, 0.80, "#c46b78", 0.55), (0.20, 0.82, 0.70, "#8c6bc7", 0.34), (0.96, 0.98, 0.55, "#c45478", 0.30)],
                  tint="#e7a3ad", lift=(0.06, 0.07), rim=0.38, shade=0.45, line="#e7a3ad"),
    "dawn": dict(top="#2a2140", bottom="#f0b2a2", screen=True, light=False,
                 glows=[(0.80, 0.92, 0.70, "#f5c07f", 0.55), (0.35, 0.75, 0.60, "#e7a3ad", 0.40), (0.10, 0.20, 0.60, "#8c6bc7", 0.30)],
                 tint="#fff4f6", lift=(0.10, 0.10), rim=0.45, shade=0.30, line="#fff4f6"),
    "day": dict(top="#fbf4f5", bottom="#ead3da", screen=False, light=True,
                glows=[(0.74, 0.36, 0.75, "#f3c1c9", 0.55), (0.18, 0.80, 0.70, "#d9c8f2", 0.40), (0.95, 0.95, 0.50, "#f5c9b0", 0.30)],
                tint="#ffffff", lift=(0.30, 0.20), rim=0.55, shade=0.22, line="#c46b78"),
    "dusk": dict(top="#1d0f26", bottom="#d9765f", screen=True, light=False,
                 glows=[(0.25, 0.95, 0.75, "#f0a359", 0.55), (0.70, 0.70, 0.60, "#c45478", 0.45), (0.85, 0.15, 0.55, "#8c6bc7", 0.30)],
                 tint="#f3c1c9", lift=(0.08, 0.09), rim=0.42, shade=0.38, line="#f3c1c9"),
}


# ---------------------------------------------------------------- helpers
def _np():
    import numpy as np
    return np


def _lin(hex_):
    np = _np()
    return np.array(rgb(hex_), dtype=np.float32) / 255.0


def _over(img, colour, alpha):
    """Paint `colour` over img with an alpha map."""
    a = alpha[..., None]
    return img * (1 - a) + _lin(colour)[None, None, :] * a


def _screen(img, colour, alpha):
    a = alpha[..., None]
    return 1 - (1 - img) * (1 - a * _lin(colour)[None, None, :])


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


def _ellipse_sdf(X, Y, cx, cy, a, b, angle):
    np = _np()
    ca, sa = math.cos(angle), math.sin(angle)
    u = (X - cx) * ca + (Y - cy) * sa
    v = -(X - cx) * sa + (Y - cy) * ca
    k = np.sqrt((u / a) ** 2 + (v / b) ** 2)
    return (k - 1) * min(a, b), u, v


def _blur(arr, radius, scale=4):
    """Blur a 0..1 map cheaply: shrink, blur, grow back."""
    np = _np()
    from PIL import Image, ImageFilter
    h, w = arr.shape
    small = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).resize((max(1, w // scale), max(1, h // scale)), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(radius / scale))
    return np.asarray(small.resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0


def _noise(w, h, cells, rng):
    """Smooth value noise: a small random grid grown with bicubic scaling."""
    np = _np()
    from PIL import Image
    gw, gh = max(2, int(cells * w / max(w, h))), max(2, int(cells * h / max(w, h)))
    grid = rng.random((gh + 3, gw + 3)).astype(np.float32)
    im = Image.fromarray((grid * 65535).astype(np.uint16).astype(np.int32), mode="I").convert("F")
    big = im.resize((w * (gw + 3) // gw, h * (gh + 3) // gh), Image.BICUBIC)
    arr = np.asarray(big, dtype=np.float32)[: h, : w] / 65535.0
    return arr


def _sky(mood, w, h, X, Y):
    np = _np()
    s = min(w, h)
    t = np.clip((Y / h) * 0.8 + (X / w) * 0.2, 0, 1)
    img = _lin(mood["top"])[None, None, :] * (1 - t[..., None]) + _lin(mood["bottom"])[None, None, :] * t[..., None]
    for fx, fy, r, col, st in mood["glows"]:
        d2 = ((X - fx * w) ** 2 + (Y - fy * h) ** 2) / (r * s) ** 2
        a = st * np.exp(-d2 * 1.6)
        img = _screen(img, col, a) if mood["screen"] else _over(img, col, a)
    return img


# ---------------------------------------------------------------- scenes
PANES = [
    (0.27, 0.70, 0.34, 0.15, -14, 1.00),
    (0.50, 0.51, 0.29, 0.13, -22, 0.85),
    (0.72, 0.35, 0.22, 0.10, -30, 0.75),
    (0.87, 0.22, 0.13, 0.062, -37, 0.62),
    (0.95, 0.13, 0.07, 0.034, -43, 0.50),
    (0.10, 0.90, 0.20, 0.08, -9, 0.45),
]


def _glass(img, mood, d, u, v, hw, hh, strength, shadow_d=None, s=1000):
    """Lights one glass shape whose signed distance is d (u, v: its own axes)."""
    np = _np()
    inside = np.clip(0.5 - d, 0, 1)
    if shadow_d is not None:
        shadow = _blur(np.clip(0.5 - shadow_d, 0, 1), 0.03 * s) * (1 - inside)
        img = img * (1 - (shadow * mood["shade"] * strength)[..., None])
    across = np.clip(0.5 - 0.3 * (u / hw) - 0.3 * (v / hh), 0, 1)
    base, var = mood["lift"]
    img = _over(img, mood["tint"], inside * (base + var * across) * strength)
    rim = np.clip(1.2 - np.abs(d + 1.2), 0, 1) * np.clip(0.35 + 0.32 * (-(v / hh)) + 0.15 * (-(u / hw)), 0.15, 1)
    return _over(img, "#ffffff", rim * mood["rim"] * strength)


def scene_panes(mood, w, h, X, Y, rng):
    img = _sky(mood, w, h, X, Y)
    s = min(w, h)
    for fx, fy, fhw, fhh, deg, strength in PANES:
        cx, cy, hw, hh, r, ang = fx * w, fy * h, fhw * s, fhh * s, 0.018 * s, math.radians(deg)
        d, u, v = _rounded_rect_sdf(X, Y, cx, cy, hw, hh, r, ang)
        ds, _, _ = _rounded_rect_sdf(X, Y, cx, cy + 0.02 * s, hw, hh, r, ang)
        img = _glass(img, mood, d, u, v, hw, hh, strength, ds, s)
    return img


def scene_petals(mood, w, h, X, Y, rng):
    img = _sky(mood, w, h, X, Y)
    s = min(w, h)
    cx, cy = 0.66 * w, 0.56 * h
    rings = [(7, 0.36, 0.12, 0.0, 1.0), (7, 0.25, 0.09, math.pi / 7, 0.85), (5, 0.13, 0.055, 0.3, 0.7)]
    for n, length, width, offset, strength in rings:
        for i in range(n):
            ang = offset + 2 * math.pi * i / n
            a, b = length * s / 2, width * s
            px, py = cx + math.cos(ang) * a, cy + math.sin(ang) * a
            d, u, v = _ellipse_sdf(X, Y, px, py, a, b, ang)
            ds, _, _ = _ellipse_sdf(X, Y, px, py + 0.015 * s, a, b, ang)
            img = _glass(img, mood, d, -u, v, a, b, strength, ds, s)
    # a few petals drifting away to the left
    for fx, fy, fl, fw, deg, st in [(0.22, 0.30, 0.10, 0.035, 30, 0.6), (0.12, 0.55, 0.07, 0.025, -20, 0.5), (0.32, 0.80, 0.08, 0.03, 70, 0.45)]:
        a, b = fl * s, fw * s
        d, u, v = _ellipse_sdf(X, Y, fx * w, fy * h, a, b, math.radians(deg))
        img = _glass(img, mood, d, u, v, a, b, st, None, s)
    core = _np().exp(-(((X - cx) ** 2 + (Y - cy) ** 2) / (0.05 * s) ** 2))
    return _screen(img, "#f5c07f", core * 0.5) if mood["screen"] else _over(img, "#ffffff", core * 0.5)


def scene_contours(mood, w, h, X, Y, rng):
    np = _np()
    img = _sky(mood, w, h, X, Y)
    s = min(w, h)
    # hills: broad ridges from smooth noise, rising to the upper right
    f = 0.60 * _noise(w, h, 3, rng) + 0.28 * _noise(w, h, 6, rng) + 0.12 * _noise(w, h, 13, rng)
    f = f + 0.35 * (X / w) + 0.25 * (1 - Y / h)
    levels = 20.0
    gy, gx = np.gradient(f * levels)
    grad = np.sqrt(gx * gx + gy * gy) + 1e-6
    frac = np.abs(((f * levels) % 1.0) - 0.5)
    dist = (0.5 - frac) / grad                     # pixels to the nearest height line
    index = np.floor(f * levels)
    major = index % 5 == 0
    width = np.where(major, 1.7, 1.0) * s / 2160
    line = np.clip(width - dist + 0.5, 0, 1) * np.where(major, 0.70, 0.38)
    # light from the upper left falls on the slopes, so the hills have shape
    hs = np.clip(-(gx + gy) * (2160 / s) * 6, -1, 1)
    img = _over(img, "#ffffff", np.clip(hs, 0, 1) * (0.10 if mood["light"] else 0.06))
    img = _over(img, "#000000", np.clip(-hs, 0, 1) * (0.06 if mood["light"] else 0.12))
    return _over(img, mood["line"], line)


def scene_ribbons(mood, w, h, X, Y, rng):
    np = _np()
    img = _sky(mood, w, h, X, Y)
    s = min(w, h)
    ribbons = [(0.62, 0.10, 0.9, 0.0, 0.06, "#e7a3ad", 1.0), (0.48, 0.12, 0.7, 1.3, 0.045, "#b9a0f0", 0.8),
               (0.75, 0.07, 1.2, 2.2, 0.035, "#f3c1c9", 0.7), (0.38, 0.06, 1.5, 3.5, 0.025, "#f0a359", 0.55)]
    xs = X / w
    for base, amp, freq, phase, thick, col, strength in ribbons:
        centre = (base + amp * np.sin(2 * math.pi * freq * xs + phase) + 0.05 * np.sin(2 * math.pi * 2.3 * xs + phase * 1.7)) * h
        t = thick * s * (0.6 + 0.4 * np.sin(2 * math.pi * 0.8 * xs + phase))
        q = (Y - centre) / t
        body = np.clip(1.0 - np.abs(q), 0, 1)
        edge = np.clip((1.0 - np.abs(q)) * t / 1.5, 0, 1)
        sheen = np.clip(1 - np.abs(q + 0.35) * 3, 0, 1) ** 2
        alpha = edge * (0.18 + 0.30 * body) * strength
        img = _screen(img, col, alpha * 1.4) if mood["screen"] else _over(img, col, alpha)
        img = _over(img, "#ffffff", sheen * edge * 0.35 * strength)
    return img


def scene_rain(mood, w, h, X, Y, rng):
    np = _np()
    from PIL import Image, ImageDraw, ImageFilter
    img = _sky(mood, w, h, X, Y)
    s = min(w, h)
    # city lights, out of focus, in the lower half: street lamps and shop signs,
    # warm amber shading into rose and a little lilac
    k = 4
    lights = Image.new("L", (w // k, h // k), 0)
    dr = ImageDraw.Draw(lights)
    for _ in range(110):
        x = rng.random() * w / k
        y = (0.45 + 0.55 * rng.random() ** 0.7) * h / k
        r = (0.008 + 0.03 * rng.random()) * s / k
        dr.ellipse([x - r, y - r, x + r, y + r], fill=int(90 + 165 * rng.random()))
    lights = lights.filter(ImageFilter.GaussianBlur(0.014 * s / k)).resize((w, h), Image.BILINEAR)
    a = np.asarray(lights, dtype=np.float32) / 255.0
    hue = _noise(w, h, 4, rng)[..., None]
    warm = _lin("#f0a359")[None, None, :] * (1 - hue) + _lin("#e7a3ad")[None, None, :] * hue
    warm = warm * (1 - np.clip(hue - 0.7, 0, 1) * 2) + _lin("#b9a0f0")[None, None, :] * np.clip(hue - 0.7, 0, 1) * 2
    if mood["screen"]:
        img = 1 - (1 - img) * (1 - warm * (a * 0.85)[..., None])
    else:
        # by day the lights are pale smudges in the mist
        img = _over(img, "#e7a3ad", a * 0.5)
    # drops and their trails on the glass, drawn large and scaled down for clean edges
    ss = 2
    drops = Image.new("L", (w * ss, h * ss), 0)
    hi = Image.new("L", (w * ss, h * ss), 0)
    dd, dh = ImageDraw.Draw(drops), ImageDraw.Draw(hi)
    for _ in range(900):
        x, y = rng.random() * w * ss, rng.random() * h * ss
        r = (0.0012 + 0.0045 * rng.random() ** 2.5) * s * ss
        dd.ellipse([x - r, y - r * 1.1, x + r, y + r * 1.1], fill=110)
        dh.ellipse([x - r * 0.45, y - r * 0.75, x - r * 0.05, y - r * 0.35], fill=230)
        if r > 0.004 * s * ss and rng.random() < 0.5:
            length = r * (8 + 30 * rng.random())
            length = length * 0.5
            dd.line([x, y - r, x + rng.random() * r - r / 2, y - r - length], fill=38, width=max(1, int(r * 0.35)))
    drops = np.asarray(drops.resize((w, h), Image.LANCZOS), dtype=np.float32) / 255.0
    hi = np.asarray(hi.resize((w, h), Image.LANCZOS), dtype=np.float32) / 255.0
    img = _over(img, mood["tint"], drops * (0.55 if mood["light"] else 0.35))
    return _over(img, "#ffffff", hi * 0.8)


SCENE_FUNCS = {"panes": scene_panes, "petals": scene_petals, "contours": scene_contours,
               "ribbons": scene_ribbons, "rain": scene_rain}


def draw(scene, stage, w, h, seed):
    """One wallpaper as an H x W x 3 float image in 0..1."""
    np = _np()
    rng = np.random.default_rng(seed)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    img = SCENE_FUNCS[scene](MOODS[stage], w, h, X, Y, rng)
    # fine grain stops banding in the smooth gradients
    grain = np.random.default_rng(seed + 1).standard_normal((h, w, 1)).astype(np.float32) * (1.2 / 255)
    return np.clip(img + grain, 0, 1)


# ---------------------------------------------------------------- files
def _jpeg(arr, quality=90):
    np = _np()
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray((arr * 255 + 0.5).astype(np.uint8)).save(buf, "JPEG", quality=quality, subsampling=0)
    return buf.getvalue()


def _png(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def _resize(arr, w, h):
    """Crop to the aspect ratio, then scale."""
    np = _np()
    from PIL import Image
    src = Image.fromarray((arr * 255 + 0.5).astype(np.uint8))
    sw, sh = src.size
    want = w / h
    if sw / sh > want:
        nw = int(sh * want)
        src = src.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    else:
        nh = int(sw / want)
        src = src.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    return np.asarray(src.resize((w, h), Image.LANCZOS), dtype=np.float32) / 255.0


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


def render(rose, dawn, log=print):
    """Every picture, as {path under themes/: bytes}."""
    from PIL import Image
    np = _np()
    out = {}
    for n, scene in enumerate(SCENES):
        base = package_dir(scene)
        seed = 100 + 10 * n
        wide = {}
        for stage in STAGES:
            log("  drawing %s at %s" % (scene, stage))
            wide[stage] = draw(scene, stage, *WIDE, seed)
            out[DYNAMIC + "contents/images/%s/%s.jpg" % (scene, stage)] = _jpeg(wide[stage], 88)
        tall = {"images": draw(scene, "day", *TALL, seed + 3), "images_dark": draw(scene, "night", *TALL, seed + 3)}
        for folder, stage in (("images", "day"), ("images_dark", "night")):
            for w, h in (MAIN_SIZES if scene == "panes" else OTHER_SIZES):
                if (w, h) == TALL:
                    arr = tall[folder]
                elif (w, h) == WIDE:
                    arr = wide[stage]
                else:
                    arr = _resize(wide[stage], w, h)
                out[base + "contents/%s/%dx%d.jpg" % (folder, w, h)] = _jpeg(arr)
        thumb = Image.fromarray((wide["night"] * 255 + 0.5).astype(np.uint8)).resize((640, 360), Image.LANCZOS)
        buf = io.BytesIO()
        thumb.save(buf, "JPEG", quality=88)
        out[base + "contents/screenshot.jpg"] = buf.getvalue()
        if scene == "panes":
            out["sddm/rbiplane/background.jpg"] = _jpeg(_resize(wide["night"], 1920, 1080), 90)

    c = rose.c
    out["plymouth/rbiplane/logo.png"] = _png(_mark_png(rose, 160))
    out["plymouth/rbiplane/dot.png"] = _png(_round_box(10, 10, 5, rgb(c["accent"]) + (255,)))
    out["plymouth/rbiplane/entry.png"] = _png(_round_box(320, 40, 10, rgb(c["raised"]) + (230,), outline=rgb(c["border"]) + (255,)))
    out["plymouth/rbiplane/bullet.png"] = _png(_round_box(8, 8, 4, rgb(c["text"]) + (255,)))
    out[STAMP] = stamp().encode()
    return out
