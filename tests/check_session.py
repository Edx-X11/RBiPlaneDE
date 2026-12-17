#!/usr/bin/env python3
"""Checks what tests/plasma-session.sh found, and fails if RBiPlaneDE did not load.

    tests/check_session.py OUTDIR [--print-screenshots]

--print-screenshots writes each screenshot into the log as base64 (half size),
between SCREENSHOT lines, so it can be seen even where artifacts cannot be downloaded.
"""
import base64
import io
import os
import re
import sys

from PIL import Image, ImageStat

out = sys.argv[1]
problems, notes = [], []


def read(name):
    try:
        with open(os.path.join(out, name), encoding="utf-8", errors="replace") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def need(cond, msg):
    (notes if cond else problems).append(("ok   " if cond else "FAIL ") + msg)


support = read("kwin-support.txt")
effects = read("kwin-effects.txt")
need("__aurorae__svg__RBiPlaneAero" in support, "KWin is using the RBiPlane Aero window frames")
need("org.kde.kwin.aurorae" in support, "KWin loaded the Aurorae engine")
need(re.search(r"\bblur\b", effects) is not None, "KWin's blur effect is loaded")
# Newer KWin does background contrast inside the blur effect, with no separate plugin
notes.append("note contrast effect: %s" % ("loaded" if re.search(r"\bcontrast\b", effects) else "part of blur in this KWin"))
m = re.search(r"Compositing Type: *(\S+)", support)
notes.append("note compositing: %s" % (m.group(1) if m else "unknown"))
need("__aurorae__svg__RBiPlaneAeroDawn" in read("kwin-support-dawn.txt"), "after `rbiplane apply dawn`, KWin uses RBiPlane Aero Dawn")

status = read("status-before.txt")
need("Global Theme   RBiPlane" in status and "rbiplane-glass" in status, "rbiplane status reports RBiPlane")
need("RBiPlane Dawn" in read("status-dawn.txt"), "rbiplane status reports RBiPlane Dawn after switching")
need("Day and night  on" in read("status-auto.txt"), "rbiplane apply auto turns day and night switching on")

# QML or SVG errors that name our files
for log in ("plasmashell.log", "kwin.log", "ksplash.log", "sddm.log"):
    bad = [line for line in read(log).splitlines()
           if re.search(r"rbiplane|RBiPlane", line) and re.search(r"rror|annot|not found|failed|Unable|invalid", line)]
    need(not bad, "no errors about RBiPlane files in %s%s" % (log, (":\n      " + "\n      ".join(bad[:8])) if bad else ""))


def shot(name):
    path = os.path.join(out, name + ".png")
    return Image.open(path).convert("RGB") if os.path.exists(path) else None


rose, dawn = shot("desktop-rose"), shot("desktop-dawn")
need(rose is not None, "took a screenshot of the Rose desktop")
need(dawn is not None, "took a screenshot of the Dawn desktop")
if rose is not None and dawn is not None:
    lr = ImageStat.Stat(rose.convert("L")).mean[0]
    ld = ImageStat.Stat(dawn.convert("L")).mean[0]
    need(ld > lr + 40, "Dawn is much lighter than Rose (mean brightness %.0f vs %.0f)" % (ld, lr))
    # the taskbar: a strip along the bottom of the screen
    w, h = rose.size
    strip = rose.crop((w // 4, h - 40, 3 * w // 4, h - 12))
    r, g, b = ImageStat.Stat(strip).mean
    need(r > g and r >= b - 4, "the taskbar is tinted rose (mean colour %d,%d,%d)" % (r, g, b))
dyn = shot("wallpaper-dynamic")
need(dyn is not None, "took a screenshot with the dynamic wallpaper")
if dyn is not None:
    # the wallpaper fills the desktop above the taskbar: it must be a picture, not black or flat
    w, h = dyn.size
    top = dyn.crop((0, 0, w, h - 60)).resize((160, 90))
    mean = ImageStat.Stat(top.convert("L")).mean[0]
    spread = max(ImageStat.Stat(top).stddev)
    need(mean > 25 and spread > 6, "the dynamic wallpaper draws a picture (brightness %.0f, contrast %.1f)" % (mean, spread))
need(shot("splash") is not None, "took a screenshot of the splash screen")
if os.path.exists("/usr/bin/sddm-greeter-qt6"):
    need(shot("login") is not None, "took a screenshot of the login screen")

for line in notes + problems:
    print(line)

if "--print-screenshots" in sys.argv:
    for name in ("desktop-rose", "launcher-rose", "desktop-dawn", "wallpaper-dynamic", "frames-no-blur", "frames-aurorae-v1", "framedump", "splash", "login"):
        img = shot(name)
        if img is None:
            continue
        if name != "framedump":   # the frame stays full size: its corners are what it's for
            img = img.resize((img.width // 2, img.height // 2), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, "PNG", optimize=True)
        print("SCREENSHOT %s BEGIN" % name)
        data = base64.b64encode(buf.getvalue()).decode()
        for i in range(0, len(data), 4000):
            print(data[i:i + 4000])
        print("SCREENSHOT %s END" % name)

sys.exit(1 if problems else 0)
