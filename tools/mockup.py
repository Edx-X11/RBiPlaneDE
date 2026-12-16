#!/usr/bin/env python3
"""Draws a mock-up of the RBiPlane desktop from the real theme files, as HTML.

    tools/mockup.py rose out.html
    tools/mockup.py dawn out.html

The frames come straight from themes/ (put together by tools/framepreview.py)
and the browser stands in for KWin's blur. It is a drawing to check the design
by eye; the real screenshots come from CI, running Plasma itself.
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from framepreview import Sheet  # noqa: E402
from rbiplane_gen import aurorae, palette  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
T = os.path.join(ROOT, "themes")
W, H = 1600, 900


def scheme_css(p):
    c = p.c
    return (".ColorScheme-Text{color:%s} .ColorScheme-Background{color:%s} .ColorScheme-Highlight{color:%s} "
            ".ColorScheme-ViewBackground{color:%s}" % (c["text"], c["surface"], c["accentStrong"], c["background"]))


def window(sheet, buttons, p, x, y, w, h, title, active, client):
    pad = aurorae.SHADOW
    prefix = "decoration-" if active else "decoration-inactive-"
    tb = aurorae.TITLE["edge_top"] + aurorae.TITLE["height"] + aurorae.TITLE["edge_bottom"]
    frame = sheet.frame(prefix, x - pad, y - pad, w + 2 * pad, h + 2 * pad)
    # buttons from the right: close, maximise, minimise
    state = "active-center" if active else "inactive-center"
    bx = x + w - 6
    parts = []
    for kind in ("close", "maximize", "minimize"):
        bs = buttons[kind]
        bw = aurorae.CLOSE_W if kind == "close" else aurorae.BUTTON_W
        bx -= bw
        st = "hover-center" if (kind == "close" and active and title.startswith("Konsole")) else state
        parts.append('<g transform="translate(%g,%g)">%s</g>' % (bx, y + aurorae.TITLE["edge_top"], bs.content(st)))
        bx -= 2
    c = p.c
    text_col = c["text"] if active else c["textMuted"]
    return """
<div class="blur" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx;border-radius:%dpx"></div>
<svg class="layer" width="%d" height="%d"><defs>%s%s</defs>%s%s
<rect x="%d" y="%d" width="14" height="14" rx="3" fill="%s"/>
<text x="%d" y="%d" fill="%s" font-family="Noto Sans, Inter, sans-serif" font-size="13.5">%s</text></svg>
<div class="client" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx">%s</div>
""" % (x, y, w, h, aurorae.RADIUS, W, H, sheet.defs, "".join(b.defs for b in buttons.values()), frame, "".join(parts),
       x + 14, y + tb // 2 - 7, c["accent"], x + 36, y + tb // 2 + 5, text_col, html.escape(title),
       x + 4, y + tb, w - 8, h - tb - 4, client)


def main():
    variant, out = sys.argv[1], sys.argv[2]
    data, rose, dawn = palette.load()
    p = dawn if variant == "dawn" else rose
    c = p.c
    tid = aurorae.theme_id(p)
    deco = Sheet(os.path.join(T, "aurorae", tid, "decoration.svg"), "d")
    buttons = {k: Sheet(os.path.join(T, "aurorae", tid, k + ".svg"), k[:2]) for k in ("close", "maximize", "minimize")}
    panel = Sheet(os.path.join(T, "plasma/desktoptheme/rbiplane-glass/translucent/widgets/panel-background.svg"), "p")
    dialog = Sheet(os.path.join(T, "plasma/desktoptheme/rbiplane-glass/translucent/dialogs/background.svg"), "q")
    wp = os.path.join(T, "wallpapers/RBiPlane/contents", "images" if p.light else "images_dark", "1920x1080.jpg")

    a = p.ansi
    term = ('<div style="background:rgba(%s,0.90);height:100%%;padding:12px 14px;box-sizing:border-box;'
            'font:13px/1.55 \'DejaVu Sans Mono\',monospace;color:%s">' % (palette.rgb_str(c["background"]), c["text"]) +
            '<span style="color:%s">maddie@rbiplane</span>:<span style="color:%s">~</span>$ rbiplane status<br>' % (a["green"], a["blue"]) +
            'Global Theme   <span style="color:%s">RBiPlane</span><br>' % c["accent"] +
            'Plasma style   rbiplane-glass<br>Window frames  RBiPlaneAero<br>Colours        RBiPlane Rose<br>'
            'Day and night  <span style="color:%s">on</span> (RBiPlane Dawn by day, RBiPlane at night)<br>Tiling         off<br><br>' % a["green"] +
            '<span style="color:%s">maddie@rbiplane</span>:<span style="color:%s">~</span>$ <span style="background:%s">&nbsp;</span></div>' % (a["green"], a["blue"], c["accent"]))
    rows = "".join('<div style="display:flex;gap:10px;align-items:center;padding:7px 12px;%s">'
                   '<span style="width:16px;height:13px;border-radius:3px;background:%s;display:inline-block"></span>%s</div>'
                   % ("background:rgba(%s,0.55);border-radius:6px;" % palette.rgb_str(c["accentStrong"]) if i == 1 else "",
                      c["amber"] if i < 4 else c["blue"], name)
                   for i, name in enumerate(["Desktop", "Documents", "Downloads", "Music", "Pictures", "Projects", "Videos"]))
    files = ('<div style="background:%s;height:100%%;display:flex;font:13px \'Noto Sans\',sans-serif;color:%s">'
             '<div style="width:150px;background:%s;padding:8px">%s</div><div style="flex:1;padding:14px;color:%s">'
             'Home &rsaquo; Documents</div></div>' % (c["background"], c["text"], c["surface"], rows, c["textMuted"]))

    ph = 44
    gap = 8
    px, py, pw = gap, H - gap - ph, W - 2 * gap
    tasks = ""
    for i, col in enumerate([c["accent"], c["blue"], c["amber"], c["green"]]):
        tx = px + 64 + i * 52
        tasks += '<rect x="%d" y="%d" width="26" height="26" rx="6" fill="%s"/>' % (tx + 8, py + 9, col)
        if i < 2:
            tasks += '<rect x="%d" y="%d" width="%d" height="3" rx="1.5" fill="%s"/>' % (tx + (6 if i == 0 else 14), py + ph - 6, 30 if i == 0 else 14, c["accent"])
    with open(os.path.join(T, "icons/hicolor/scalable/apps/rbiplane-start.svg"), encoding="utf-8") as f:
        start = f.read().split("?>", 1)[1]
    start = start.replace('width="64" height="64"', 'x="%d" y="%d" width="30" height="30"' % (px + 14, py + 7))
    clock = ('<text x="%d" y="%d" text-anchor="end" fill="%s" font-family="Noto Sans, sans-serif" font-size="13">12:14</text>'
             '<text x="%d" y="%d" text-anchor="end" fill="%s" font-family="Noto Sans, sans-serif" font-size="11">16/12/2026</text>'
             % (px + pw - 46, py + 20, c["text"], px + pw - 46, py + 35, c["textMuted"]))
    tray = "".join('<circle cx="%d" cy="%d" r="6" fill="none" stroke="%s" stroke-width="1.5"/>' % (px + pw - 150 + i * 24, py + ph // 2, c["text"]) for i in range(3))
    popup_w, popup_h = 300, 180
    pox, poy = px + pw - popup_w - 10, py - popup_h - 10
    popup = dialog.frame("", pox, poy, popup_w, popup_h)
    popup_text = ('<text x="%d" y="%d" fill="%s" font-family="Noto Sans, sans-serif" font-size="15">Wednesday</text>'
                  '<text x="%d" y="%d" fill="%s" font-family="Noto Sans, sans-serif" font-size="38" font-weight="300">12:14</text>'
                  '<text x="%d" y="%d" fill="%s" font-family="Noto Sans, sans-serif" font-size="13">16 December 2026 · Glasgow</text>'
                  % (pox + 20, poy + 36, c["textMuted"], pox + 20, poy + 84, c["textBright"], pox + 20, poy + 112, c["textMuted"]))

    doc = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:#000}
#bg{position:absolute;inset:0;background:url('%(wp)s') center/cover}
.blur{position:absolute;backdrop-filter:blur(22px) saturate(1.8);-webkit-backdrop-filter:blur(22px) saturate(1.8)}
.layer{position:absolute;left:0;top:0;overflow:visible}
.client{position:absolute;overflow:hidden}
%(css)s
</style></head><body><div id="bg"></div>
%(win2)s
%(win1)s
<div class="blur" style="left:%(px)dpx;top:%(py)dpx;width:%(pw)dpx;height:%(ph)dpx;border-radius:12px"></div>
<div class="blur" style="left:%(pox)dpx;top:%(poy)dpx;width:%(popw)dpx;height:%(poph)dpx;border-radius:12px"></div>
<svg class="layer" width="%(W)d" height="%(H)d"><style>%(css)s</style><defs>%(pdefs)s%(qdefs)s</defs>%(panel)s%(tasks)s%(tray)s%(clock)s%(start)s%(popup)s%(ptext)s</svg>
</body></html>""" % {
        "W": W, "H": H, "wp": wp, "css": scheme_css(p),
        "win2": window(deco, buttons, p, 820, 90, 640, 420, "Documents — Dolphin", False, files),
        "win1": window(deco, buttons, p, 150, 150, 760, 470, "Konsole — rbiplane status", True, term),
        "px": px, "py": py, "pw": pw, "ph": ph, "pox": pox, "poy": poy, "popw": popup_w, "poph": popup_h,
        "pdefs": panel.defs, "qdefs": dialog.defs, "panel": panel.frame("", px, py, pw, ph),
        "tasks": tasks, "tray": tray, "clock": clock, "start": start, "popup": popup, "ptext": popup_text,
    }
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)


if __name__ == "__main__":
    main()
