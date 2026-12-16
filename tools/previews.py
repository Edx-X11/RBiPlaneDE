#!/usr/bin/env python3
"""Copies screenshots from a CI Plasma session into the themes as their previews.

    tools/previews.py SESSIONDIR THEMESDIR

System Settings shows these when you pick a Global Theme, splash screen or login
screen. They are real screenshots (tests/plasma-session.sh), so they are made at
release time rather than kept in git.
"""
import os
import sys

from PIL import Image

session, themes = sys.argv[1], sys.argv[2]


def put(shot, dest, size=None, fmt="PNG"):
    src = os.path.join(session, shot + ".png")
    if not os.path.exists(src):
        print("no %s screenshot; %s left out" % (shot, dest))
        return
    img = Image.open(src).convert("RGB")
    if size:
        img = img.resize(size, Image.LANCZOS)
    path = os.path.join(themes, dest)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, fmt, **({"quality": 90} if fmt == "JPEG" else {}))
    print("preview: " + dest)


for pid, shot in (("org.etworks.rbiplane.desktop", "desktop-rose"), ("org.etworks.rbiplane.dawn.desktop", "desktop-dawn")):
    base = "look-and-feel/%s/contents/previews/" % pid
    put(shot, base + "preview.png", (640, 360))
    put(shot, base + "fullscreenpreview.jpg", None, "JPEG")
    put("splash", base + "splash.png", (640, 360))
put("login", "sddm/rbiplane/preview.png", (960, 540))
