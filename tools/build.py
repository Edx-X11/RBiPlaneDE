#!/usr/bin/env python3
"""Builds every RBiPlaneDE theme file into themes/ from palette/edx-rose.json.

    tools/build.py               write themes/
    tools/build.py --check       fail if themes/ is out of date (used by CI)
    tools/build.py --images  also redraw the wallpapers and pictures (slow; kept in git)
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rbiplane_gen import aurorae, colors, dynamic, iconpack, icons, lnf, plasma, plymouth, sddm, wallpaper  # noqa: E402
from rbiplane_gen.palette import ROOT, load  # noqa: E402

OUT = os.path.join(ROOT, "themes")


def version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def text_files():
    data, rose, dawn = load()
    v = version()
    out = {}
    for p in (rose, dawn):
        out["color-schemes/%s.colors" % colors.scheme_id(p)] = colors.kde_colors(p)
        out["konsole/%s.colorscheme" % colors.scheme_id(p)] = colors.konsole_scheme(p, 0.9 if not p.light else 0.94)
        out.update(aurorae.files(p, v))
    out["konsole/RBiPlane.profile"] = colors.konsole_profile("RBiPlaneRose", "RBiPlane")
    out["konsole/RBiPlane Dawn.profile"] = colors.konsole_profile("RBiPlaneRoseDawn", "RBiPlane Dawn")
    out.update(plasma.files(v))
    out.update(icons.files(rose, dawn))
    out.update(iconpack.files(rose, dawn))
    out.update(lnf.files(rose, dawn, v))
    out.update(sddm.files(rose, v))
    out.update(plymouth.files(rose, v))
    out.update(wallpaper.metadata(v))
    out.update(dynamic.files(v))
    return out


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = content.encode("utf-8") if isinstance(content, str) else content
    with open(path, "wb") as f:
        f.write(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--images", action="store_true")
    args = ap.parse_args()

    files = text_files()
    if args.check:
        stale = []
        for rel, content in sorted(files.items()):
            path = os.path.join(OUT, rel)
            want = content.encode("utf-8") if isinstance(content, str) else content
            try:
                with open(path, "rb") as f:
                    have = f.read()
            except FileNotFoundError:
                have = None
            if have != want:
                stale.append(rel)
        known = set(files) | set(wallpaper.image_files())
        extra = []
        for dirpath, _, names in os.walk(OUT):
            for n in names:
                rel = os.path.relpath(os.path.join(dirpath, n), OUT).replace(os.sep, "/")
                if rel not in known:
                    extra.append(rel)
        problems = wallpaper.check()
        for rel in stale:
            print("out of date: themes/" + rel)
        for rel in extra:
            print("not made by the build (remove it or add it to tools/build.py): themes/" + rel)
        for msg in problems:
            print(msg)
        if stale or extra or problems:
            print("Run tools/build.py (and tools/build.py --images if a picture changed) and commit the result.")
            return 1
        print("themes/ is up to date (%d files)." % (len(files) + len(wallpaper.image_files())))
        return 0

    for rel, content in files.items():
        write(os.path.join(OUT, rel), content)
    if args.images:
        _, rose, dawn = load()
        for rel, content in wallpaper.render(rose, dawn).items():
            write(os.path.join(OUT, rel), content)
    print("wrote %d files to themes/" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
