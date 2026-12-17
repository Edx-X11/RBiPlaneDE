#!/usr/bin/env python3
"""Checks every theme file without needing KDE installed.

Plasma loads broken themes quietly and falls back to Breeze, so mistakes here
would show up only as "it looks like Breeze". These tests catch them first:

  * every frame has all nine pieces, and the pieces fit together (Plasma draws
    every border on a side at one thickness, and the corners at that size)
  * hint, mask and shadow elements are where Plasma looks for them
  * Aurorae buttons have every state, at the size the layout gives them
  * INI and JSON files parse, ids match folder names, versions match VERSION
  * text in the colour schemes is readable (WCAG contrast)
  * QML, JavaScript and Plymouth script are at least balanced

The real test runs Plasma itself, in CI (tests/plasma-session.sh).
"""
import configparser
import glob
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
T = os.path.join(ROOT, "themes")
sys.path.insert(0, os.path.join(ROOT, "tools"))

from framepreview import PIECES, Sheet  # noqa: E402
from rbiplane_gen import aurorae, palette  # noqa: E402

VERSION = open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip()


def ini(path):
    cp = configparser.ConfigParser(strict=False, interpolation=None, comment_prefixes=("#", ";"))
    cp.optionxform = str
    with open(path, encoding="utf-8") as f:
        cp.read_string(f.read())
    return cp


def balanced(text, pairs="{}()[]"):
    # drop strings and comments first
    text = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    text = re.sub(r"'(?:\\.|[^'\\])*'", "''", text)
    text = re.sub(r"//[^\n]*|#[^\n]*", "", text)
    stack = []
    opens = {pairs[i + 1]: pairs[i] for i in range(0, len(pairs), 2)}
    for ch in text:
        if ch in pairs[0::2]:
            stack.append(ch)
        elif ch in opens:
            if not stack or stack.pop() != opens[ch]:
                return False
    return not stack


class Frames(unittest.TestCase):
    def check_frame(self, sheet, prefix, where):
        for piece in PIECES:
            self.assertTrue(sheet.has(prefix + piece), "%s: no %s%s" % (where, prefix, piece))
        lw = sheet.size(prefix + "left")[0]
        rw = sheet.size(prefix + "right")[0]
        th = sheet.size(prefix + "top")[1]
        bh = sheet.size(prefix + "bottom")[1]
        for corner, (w, h) in {"topleft": (lw, th), "topright": (rw, th), "bottomleft": (lw, bh), "bottomright": (rw, bh)}.items():
            self.assertEqual(sheet.size(prefix + corner), (w, h), "%s: %s%s does not match its borders" % (where, prefix, corner))
        cw, ch = sheet.size(prefix + "center")
        self.assertEqual(sheet.size(prefix + "top")[0], cw, where + ": top and centre differ in width")
        self.assertEqual(sheet.size(prefix + "left")[1], ch, where + ": left and centre differ in height")
        # Nothing in a piece may be stroked: a stroke reaches half its width outside the piece, Plasma measures the
        # piece by its bounds, and the stretched borders then show clear bands by the corners.
        for piece in PIECES:
            for el in sheet.by_id[prefix + piece].iter():
                style = el.get("style", "") + ";stroke:" + el.get("stroke", "none")
                strokes = [s.split(":", 1)[1].strip() for s in style.split(";") if s.strip().startswith("stroke:")]
                self.assertTrue(all(s == "none" for s in strokes),
                                "%s: %s%s has a stroke, which makes Plasma measure it wrong" % (where, prefix, piece))
        # and it must draw at small and large sizes without breaking
        for w, h in ((lw + rw + 1, th + bh + 1), (300, 48), (1600, 900)):
            self.assertTrue(sheet.frame(prefix, 0, 0, w, h))

    def test_plasma_style(self):
        files = glob.glob(os.path.join(T, "plasma/desktoptheme/rbiplane-glass/**/*.svg"), recursive=True)
        self.assertEqual(len(files), 12)
        for path in files:
            where = os.path.relpath(path, T)
            sheet = Sheet(path)
            self.assertIn("ColorScheme-Background", sheet.style, where + ": no colour-scheme style")
            self.assertTrue(sheet.has("hint-stretch-borders"), where + ": borders would be tiled")
            self.check_frame(sheet, "", where)
            self.check_frame(sheet, "mask-", where)
            self.check_frame(sheet, "shadow-", where)
            for side in ("top", "bottom", "left", "right"):
                self.assertTrue(sheet.has("hint-%s-margin" % side), where)
                self.assertTrue(sheet.has("shadow-hint-%s-margin" % side), where)
                # shadow tiles reach exactly as far as the shadow margin says
                margin = sheet.size("shadow-hint-%s-margin" % side)
                tile = sheet.size("shadow-" + side)
                thick = tile[1] if side in ("top", "bottom") else tile[0]
                self.assertGreaterEqual(thick, margin[1] if side in ("top", "bottom") else margin[0], where)
            # the glass follows the colour scheme, never a fixed colour
            self.assertNotRegex(sheet.content("center"), r"fill:#(?!ffffff|000000)", where)

    def test_plasma_metadata(self):
        base = os.path.join(T, "plasma/desktoptheme/rbiplane-glass")
        meta = json.load(open(os.path.join(base, "metadata.json"), encoding="utf-8"))
        self.assertEqual(meta["KPackageStructure"], "Plasma/Theme")
        self.assertEqual(meta["KPlugin"]["Id"], "rbiplane-glass")
        self.assertEqual(meta["KPlugin"]["Version"], VERSION)
        rc = ini(os.path.join(base, "plasmarc"))
        self.assertEqual(rc["BlurBehindEffect"]["enabled"], "true")
        self.assertEqual(rc["ContrastEffect"]["enabled"], "true")
        self.assertEqual(rc["Settings"]["FallbackTheme"], "default")

    def test_aurorae(self):
        for tid in ("RBiPlaneAero", "RBiPlaneAeroDawn"):
            base = os.path.join(T, "aurorae", tid)
            sheet = Sheet(os.path.join(base, "decoration.svg"))
            self.assertTrue(sheet.has("hint-stretch-borders"), tid + ": borders would be tiled")
            for prefix in ("decoration-", "decoration-inactive-", "decoration-opaque-", "decoration-opaque-inactive-", "mask-"):
                self.check_frame(sheet, prefix, tid)
            for name in ("decoration-maximized-center", "decoration-maximized-inactive-center"):
                self.assertTrue(sheet.has(name), tid + ": no " + name)
            rc = ini(os.path.join(base, tid + "rc"))
            pad = int(rc["Layout"]["PaddingTop"])
            # the frame's border pieces hold the shadow (padding) plus the rounded corner
            self.assertGreater(sheet.size("decoration-top")[1], pad, tid)
            self.assertEqual(sheet.size("decoration-left")[0], int(rc["Layout"]["PaddingLeft"]) + aurorae.RADIUS)
            title = int(rc["Layout"]["TitleEdgeTop"]) + int(rc["Layout"]["TitleHeight"]) + int(rc["Layout"]["TitleEdgeBottom"])
            self.assertGreaterEqual(title, aurorae.RADIUS, tid + ": the title bar is shorter than the corner")
            for kind in aurorae.BUTTONS:
                b = Sheet(os.path.join(base, kind + ".svg"))
                want_w = int(rc["Layout"]["ButtonWidthClose"] if kind == "close" else rc["Layout"]["ButtonWidth"])
                for state in ("active", "inactive", "hover", "hover-inactive", "pressed", "pressed-inactive", "deactivated", "deactivated-inactive"):
                    self.assertTrue(b.has(state + "-center"), "%s %s: no %s-center" % (tid, kind, state))
                    self.assertEqual(b.size(state + "-center"), (want_w, int(rc["Layout"]["ButtonHeight"])), "%s %s %s" % (tid, kind, state))
            meta = ini(os.path.join(base, "metadata.desktop"))["Desktop Entry"]
            self.assertEqual(meta["X-KDE-PluginInfo-Name"], tid)
            self.assertEqual(meta["X-KDE-PluginInfo-Version"], VERSION)
            for key in ("ActiveTextColor", "InactiveTextColor"):
                self.assertRegex(rc["General"][key], r"^\d+,\d+,\d+,255$")


class Packages(unittest.TestCase):
    def test_global_themes(self):
        for pid, scheme, deco in (("org.etworks.rbiplane.desktop", "RBiPlaneRose", "RBiPlaneAero"),
                                  ("org.etworks.rbiplane.dawn.desktop", "RBiPlaneRoseDawn", "RBiPlaneAeroDawn")):
            base = os.path.join(T, "look-and-feel", pid)
            meta = json.load(open(os.path.join(base, "metadata.json"), encoding="utf-8"))
            self.assertEqual(meta["KPackageStructure"], "Plasma/LookAndFeel")
            self.assertEqual(meta["KPlugin"]["Id"], pid)
            self.assertEqual(meta["KPlugin"]["Version"], VERSION)
            d = ini(os.path.join(base, "contents/defaults"))
            self.assertEqual(d["kdeglobals][General"]["ColorScheme"], scheme)
            self.assertTrue(os.path.exists(os.path.join(T, "color-schemes", scheme + ".colors")))
            self.assertEqual(d["plasmarc][Theme"]["name"], "rbiplane-glass")
            self.assertEqual(d["kwinrc][org.kde.kdecoration2"]["theme"], "__aurorae__svg__" + deco)
            self.assertTrue(os.path.isdir(os.path.join(T, "aurorae", deco)))
            self.assertEqual(d["Wallpaper"]["Image"], "RBiPlane")
            self.assertEqual(d["ksplashrc][KSplash"]["Theme"], pid)
            for rel in ("contents/splash/Splash.qml", "contents/splash/images/rbiplane.svg",
                        "contents/layouts/org.kde.plasma.desktop-layout.js"):
                self.assertTrue(os.path.exists(os.path.join(base, rel)), pid + ": no " + rel)
            qml = open(os.path.join(base, "contents/splash/Splash.qml"), encoding="utf-8").read()
            self.assertTrue(balanced(qml), pid + ": Splash.qml is not balanced")
            self.assertIn("property int stage", qml)

    def test_layout_script(self):
        js = os.path.join(T, "look-and-feel/org.etworks.rbiplane.desktop/contents/layouts/org.kde.plasma.desktop-layout.js")
        text = open(js, encoding="utf-8").read()
        self.assertTrue(balanced(text))
        self.assertIn('"rbiplane-start"', text)
        if subprocess.run(["sh", "-c", "command -v node"], capture_output=True).returncode == 0:
            r = subprocess.run(["node", "--check", js], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_wallpaper(self):
        base = os.path.join(T, "wallpapers/RBiPlane")
        meta = json.load(open(os.path.join(base, "metadata.json"), encoding="utf-8"))
        self.assertEqual(meta["KPlugin"]["Id"], "RBiPlane")
        from PIL import Image
        for folder in ("images", "images_dark"):
            for f in glob.glob(os.path.join(base, "contents", folder, "*.jpg")):
                w, h = map(int, os.path.basename(f)[:-4].split("x"))
                with Image.open(f) as im:
                    self.assertEqual(im.size, (w, h), f)

        def mean(rel):
            from PIL import ImageStat
            with Image.open(os.path.join(base, "contents", rel)) as im:
                return ImageStat.Stat(im.convert("L")).mean[0]
        self.assertLess(mean("images_dark/1920x1080.jpg"), 110, "the dark wallpaper is not dark")
        self.assertGreater(mean("images/1920x1080.jpg"), 180, "the light wallpaper is not light")

    def test_sddm(self):
        base = os.path.join(T, "sddm/rbiplane")
        meta = ini(os.path.join(base, "metadata.desktop"))["SddmGreeterTheme"]
        self.assertEqual(meta["QtVersion"], "6")
        self.assertEqual(meta["MainScript"], "Main.qml")
        self.assertEqual(meta["Version"], VERSION)
        conf = ini(os.path.join(base, "theme.conf"))["General"]
        self.assertTrue(os.path.exists(os.path.join(base, conf["background"])))
        qml = open(os.path.join(base, "Main.qml"), encoding="utf-8").read()
        self.assertTrue(balanced(qml), "Main.qml is not balanced")
        for needed in ("sddm.login(", "onLoginFailed", "userModel", "sessionModel", "keyboard.capsLock"):
            self.assertIn(needed, qml)

    def test_plymouth(self):
        base = os.path.join(T, "plymouth/rbiplane")
        theme = ini(os.path.join(base, "rbiplane.plymouth"))
        self.assertEqual(theme["Plymouth Theme"]["ModuleName"], "script")
        script = open(os.path.join(base, "rbiplane.script"), encoding="utf-8").read()
        self.assertTrue(balanced(script, "{}()[]"))
        for img in re.findall(r'Image\("([^"]+)"\)', script):
            self.assertTrue(os.path.exists(os.path.join(base, img)), "rbiplane.script uses a missing picture: " + img)


class Icons(unittest.TestCase):
    def test_icon_themes(self):
        import xml.etree.ElementTree as ET
        for theme, inherits in (("RBiPlane", "breeze-dark"), ("RBiPlane-Dawn", "breeze")):
            base = os.path.join(T, "icons", theme)
            idx = ini(os.path.join(base, "index.theme"))
            self.assertTrue(idx["Icon Theme"]["Inherits"].startswith(inherits))
            dirs = idx["Icon Theme"]["Directories"].split(",")
            for d in dirs:
                self.assertIn(d, idx, theme + ": no section for " + d)
                self.assertTrue(os.path.isdir(os.path.join(base, d)), theme + ": no folder " + d)
                self.assertEqual(idx[d]["Type"], "Scalable")
            names = set()
            for d in dirs:
                for f in glob.glob(os.path.join(base, d, "*.svg")):
                    root = ET.parse(f).getroot()
                    self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg", f)
                    self.assertEqual(root.get("viewBox"), "0 0 64 64", f)
                    names.add(os.path.basename(f)[:-4])
            # the names the rest of RBiPlaneDE and RBI's apps rely on
            for needed in ("folder", "user-home", "folder-download", "start-here", "rbiplane", "rb-term", "rbiscript",
                           "text-x-rbiscript", "application-x-rbicrate", "utilities-terminal", "system-file-manager",
                           "drive-harddisk", "application-x-cd-image", "user-trash"):
                self.assertIn(needed, names, theme + ": no icon " + needed)
            self.assertGreater(len(names), 200)

    def test_mime(self):
        import xml.etree.ElementTree as ET
        root = ET.parse(os.path.join(T, "mime/rbi-os.xml")).getroot()
        ns = "{http://www.freedesktop.org/standards/shared-mime-info}"
        types = {m.get("type"): [g.get("pattern") for g in m.iter(ns + "glob")] for m in root.iter(ns + "mime-type")}
        self.assertEqual(types["text/x-rbiscript"], ["*.rbis"])
        self.assertEqual(types["application/x-rbicrate"], ["*.rbicrate"])
        for t in types:
            icon = t.replace("/", "-")
            self.assertTrue(os.path.exists(os.path.join(T, "icons/RBiPlane/scalable/mimetypes", icon + ".svg")), icon)


class Colours(unittest.TestCase):
    def test_readable(self):
        for path in glob.glob(os.path.join(T, "color-schemes/*.colors")):
            cp = ini(path)
            for group in ("Colors:View", "Colors:Window", "Colors:Button", "Colors:Tooltip", "Colors:Header"):
                bg = palette.hex_of(*map(int, cp[group]["BackgroundNormal"].split(",")))
                fg = palette.hex_of(*map(int, cp[group]["ForegroundNormal"].split(",")))
                self.assertGreaterEqual(palette.contrast(fg, bg), 4.5, "%s %s: text is hard to read" % (os.path.basename(path), group))
            sel = cp["Colors:Selection"]
            bg = palette.hex_of(*map(int, sel["BackgroundNormal"].split(",")))
            fg = palette.hex_of(*map(int, sel["ForegroundNormal"].split(",")))
            self.assertGreaterEqual(palette.contrast(fg, bg), 3.0, os.path.basename(path) + ": selected text is hard to read")

    def test_konsole(self):
        for path in glob.glob(os.path.join(T, "konsole/*.colorscheme")):
            cp = ini(path)
            for i in range(8):
                for suffix in ("", "Intense", "Faint"):
                    self.assertIn("Color%d%s" % (i, suffix), cp)
            self.assertEqual(cp["General"]["Blur"], "true")
        for path in glob.glob(os.path.join(T, "konsole/*.profile")):
            scheme = ini(path)["Appearance"]["ColorScheme"]
            self.assertTrue(os.path.exists(os.path.join(T, "konsole", scheme + ".colorscheme")), path)


class Scripts(unittest.TestCase):
    def test_shell_syntax(self):
        for script in ("install.sh", "bin/rbiplane"):
            r = subprocess.run(["bash", "-n", os.path.join(ROOT, script)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, script + ": " + r.stderr)

    def test_up_to_date(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools/build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
