#!/usr/bin/env python3
"""Takes a screenshot of the running KWin session through its ScreenShot2 D-Bus API.

    tests/screenshot.py out.png

Used by tests/session-inner.sh when Spectacle is not available or fails.
"""
import os
import sys

import dbus
from PIL import Image

# QImage formats KWin may send
FORMATS = {4: ("RGBX", "BGRX"), 5: ("RGBA", "BGRA"), 6: ("RGBa", "BGRa")}


def main():
    out = sys.argv[1]
    bus = dbus.SessionBus()
    shot = dbus.Interface(bus.get_object("org.kde.KWin", "/org/kde/KWin/ScreenShot2"), "org.kde.KWin.ScreenShot2")
    read_end, write_end = os.pipe()
    info = shot.CaptureWorkspace({"native-resolution": True, "include-cursor": False}, dbus.types.UnixFd(write_end))
    os.close(write_end)
    chunks = []
    while True:
        block = os.read(read_end, 1 << 20)
        if not block:
            break
        chunks.append(block)
    os.close(read_end)
    data = b"".join(chunks)
    w, h, stride, fmt = int(info["width"]), int(info["height"]), int(info["stride"]), int(info["format"])
    mode, raw = FORMATS.get(fmt, ("RGBA", "BGRA"))
    img = Image.frombuffer(mode, (w, h), data, "raw", raw, stride, 1).convert("RGB")
    img.save(out)
    print("screenshot %dx%d (format %d) -> %s" % (w, h, fmt, out))


if __name__ == "__main__":
    main()
