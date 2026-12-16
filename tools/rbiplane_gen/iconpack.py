"""The RBiPlane icon themes: folders, file types, devices and apps in E_DX Rose.

Two themes share the drawings: "RBiPlane" (for dark panels; anything it lacks
comes from Breeze Dark) and "RBiPlane-Dawn" (for light ones; falls back to
Breeze). Every icon is drawn here from the palette, so a palette change
recolours the whole set.

Third-party apps keep their own icons: drawing someone else's logo is theirs
to do. Their category icons (applications-games and so on) are ours.
"""
from . import iconfont
from .glyphs import G
from .palette import mix

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">\n'
        '<!-- RBiPlane icons. Made by tools/build.py in https://github.com/Edx-X11/RBiPlaneDE (MIT). -->\n')


def glyph(name, x, y, size, colour, width=2.0, opacity=1.0):
    """A glyph from glyphs.py scaled into a size x size box at (x, y)."""
    s = size / 24.0
    sw = width / s
    out = ['<g transform="translate(%.2f,%.2f) scale(%.4f)" style="fill:none;stroke:%s;stroke-opacity:%s;stroke-width:%.3f;'
           'stroke-linecap:round;stroke-linejoin:round">' % (x, y, s, colour, opacity, sw)]
    for shape in G[name]:
        kind = shape[0]
        if kind == "p":
            out.append('<path d="%s"/>' % shape[1])
        elif kind == "f":
            out.append('<path d="%s" style="fill:%s;fill-opacity:%s;stroke:none"/>' % (shape[1], colour, opacity))
        elif kind == "c":
            out.append('<circle cx="%s" cy="%s" r="%s"/>' % shape[1:])
        elif kind == "d":
            out.append('<circle cx="%s" cy="%s" r="%s" style="fill:%s;fill-opacity:%s;stroke:none"/>' % (shape[1], shape[2], shape[3], colour, opacity))
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------- folders
def folder(p, uid, colour, emblem=None):
    c = p.c
    top = mix(colour, "#ffffff", 0.28)
    back = mix(colour, "#000000", 0.30)
    paper = c["petal3"] if not p.light else "#ffffff"
    svg = HEAD + (
        '<defs><linearGradient id="f%(u)s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%(top)s"/>'
        '<stop offset="1" stop-color="%(col)s"/></linearGradient>'
        '<linearGradient id="s%(u)s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.42"/>'
        '<stop offset="0.55" stop-color="#ffffff" stop-opacity="0.03"/></linearGradient></defs>\n'
        '<path d="M6 16 Q6 12 10 12 H23.5 L28.5 17 H54 Q58 17 58 21 V48 Q58 52 54 52 H10 Q6 52 6 48 Z" style="fill:%(back)s"/>\n'
        '<rect x="10" y="19.5" width="44" height="24" rx="3" style="fill:%(paper)s;fill-opacity:0.9"/>\n'
        '<rect x="6" y="23" width="52" height="29" rx="5" style="fill:url(#f%(u)s)"/>\n'
        '<rect x="6.5" y="23.5" width="51" height="28" rx="4.5" style="fill:url(#s%(u)s);stroke:#ffffff;stroke-opacity:0.38;stroke-width:1"/>\n'
    ) % {"u": uid, "top": top, "col": colour, "back": back, "paper": paper}
    if emblem:
        svg += glyph(emblem, 23, 28.5, 18, mix(colour, "#000000", 0.62), 2.4, 0.82) + "\n"
    return svg + "</svg>\n"


# ---------------------------------------------------------------- file types
def document(p, uid, accent, label, emblem):
    c = p.c
    body_top, body_bottom = (c["night3"], c["night1"]) if not p.light else ("#ffffff", c["night2"])
    ink = c["frame"] if not p.light else "#ffffff"
    svg = HEAD + (
        '<defs><linearGradient id="d%(u)s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%(t)s"/>'
        '<stop offset="1" stop-color="%(b)s"/></linearGradient></defs>\n'
        '<path d="M13 8 Q13 5 16 5 H39 L51 17 V56 Q51 59 48 59 H16 Q13 59 13 56 Z" style="fill:url(#d%(u)s);stroke:%(a)s;stroke-opacity:0.7;stroke-width:1.5"/>\n'
        '<path d="M39 5 V14 Q39 17 42 17 H51 Z" style="fill:%(a)s;fill-opacity:0.55"/>\n'
    ) % {"u": uid, "t": body_top, "b": body_bottom, "a": accent}
    if emblem:
        svg += glyph(emblem, 22, 17, 20, accent, 2.2) + "\n"
    if label:
        w = iconfont.width(label)
        scale = min(1.0, 28.0 / w)
        pill_w = max(22, w * scale + 8)
        x0 = 32 - pill_w / 2
        svg += '<rect x="%.2f" y="42" width="%.2f" height="11" rx="3" style="fill:%s"/>\n' % (x0, pill_w, accent)
        tx = 32 - w * scale / 2
        ty = 47.5 - 3 * scale
        svg += ('<path d="%s" style="fill:none;stroke:%s;stroke-width:1.15;stroke-linecap:round;stroke-linejoin:round"/>\n'
                % (iconfont.path(label, tx, ty, scale), ink))
    return svg + "</svg>\n"


# ---------------------------------------------------------------- app and device tiles
def tile(p, uid, colour, emblem, dark=False, second=None):
    """A rounded glass tile with a glyph: apps are bright, devices dark."""
    c = p.c
    if dark:
        top, bottom = mix(c["night3"] if not p.light else "#4a2735", "#ffffff", 0.04), c["night0"] if not p.light else "#2a1620"
        ink = colour
    else:
        top, bottom = mix(colour, "#ffffff", 0.22), mix(second or colour, "#000000", 0.28)
        ink = "#ffffff"
    return HEAD + (
        '<defs><linearGradient id="t%(u)s" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="%(t)s"/>'
        '<stop offset="1" stop-color="%(b)s"/></linearGradient>'
        '<linearGradient id="h%(u)s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.30"/>'
        '<stop offset="0.5" stop-color="#ffffff" stop-opacity="0"/></linearGradient></defs>\n'
        '<rect x="5" y="6" width="54" height="54" rx="14" style="fill:#000000;fill-opacity:0.18"/>\n'
        '<rect x="5" y="4" width="54" height="54" rx="14" style="fill:url(#t%(u)s)"/>\n'
        '<rect x="5.5" y="4.5" width="53" height="53" rx="13.5" style="fill:url(#h%(u)s);stroke:#ffffff;stroke-opacity:0.28;stroke-width:1"/>\n'
        '%(g)s\n</svg>\n'
    ) % {"u": uid, "t": top, "b": bottom, "g": glyph(emblem, 17, 16, 30, ink, 2.6)}


def plane_tile(p, uid):
    """RBiPlane's own app icon: the mark in light colours on a rose glass tile."""
    from .icons import mark
    inner = mark(p).split("\n", 2)[2].replace('width="64" height="64"', 'x="12" y="11" width="40" height="40"', 1)
    return HEAD + (
        '<defs><linearGradient id="pt%(u)s" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="#c46b78"/>'
        '<stop offset="1" stop-color="#4a2735"/></linearGradient>'
        '<linearGradient id="ph%(u)s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.30"/>'
        '<stop offset="0.5" stop-color="#ffffff" stop-opacity="0"/></linearGradient></defs>\n'
        '<rect x="5" y="6" width="54" height="54" rx="14" style="fill:#000000;fill-opacity:0.18"/>\n'
        '<rect x="5" y="4" width="54" height="54" rx="14" style="fill:url(#pt%(u)s)"/>\n'
        '<rect x="5.5" y="4.5" width="53" height="53" rx="13.5" style="fill:url(#ph%(u)s);stroke:#ffffff;stroke-opacity:0.28;stroke-width:1"/>\n'
    ) % {"u": uid} + inner.replace('id="sheen"', 'id="sheen%s"' % uid).replace("url(#sheen)", "url(#sheen%s)" % uid) + "</svg>\n"


def start_icon(p):
    """The start button: the plane mark on its own, so it reads on any panel."""
    from .icons import mark
    return mark(p)


# ---------------------------------------------------------------- what to draw
def catalog(p):
    c = p.c
    accent = c["bloom1"] if not p.light else c["bloom0"]
    rose = "#c46b78"
    places = {
        "folder": None, "inode-directory": None, "folder-open": None,
        "user-home": "home", "folder-home": "home",
        "user-desktop": "monitor", "folder-desktop": "monitor",
        "folder-documents": "lines", "folder-download": "download", "folder-downloads": "download",
        "folder-music": "music", "folder-pictures": "picture", "folder-image": "picture",
        "folder-videos": "play", "folder-video": "play", "folder-publicshare": "share",
        "folder-templates": "template", "folder-development": "code", "folder-code": "code",
        "folder-projects": "code", "folder-git": "branch", "folder-cloud": "cloud", "folder-remote": "cloud",
        "folder-network": "globe", "network-workgroup": "globe", "folder-games": "gamepad", "folder-vr": "vr",
        "folder-important": "star", "folder-favorites": "heart", "folder-locked": "lock",
        "folder-script": "prompt", "folder-temp": "refresh", "folder-books": "book",
    }
    out = {}
    for name, emblem in places.items():
        out["places/" + name] = folder(p, name.replace("-", ""), rose, emblem)
    for name, col in {"red": c["red"], "orange": "#f0a359", "yellow": "#e8c65a", "green": c["green"] if not p.light else "#8fd6a5",
                      "cyan": "#78c2c0", "blue": "#6694d9", "violet": "#8c6bc7", "magenta": "#e7a3ad", "brown": "#a8765c",
                      "grey": "#9e8c99", "black": "#331a26", "white": "#f1dfe3"}.items():
        out["places/folder-" + name] = folder(p, "c" + name, col, None)
    out["places/user-trash"] = tile(p, "trash", "#b9a0a7", "trash", dark=True)
    out["places/user-trash-full"] = tile(p, "trashf", "#e7a3ad", "trashfull", dark=True)

    # file types: (label, emblem, accent)
    code, web, data, img, aud, vid, arc, pkg, office = "#b9a0f0", "#e7a3ad", "#78c2c0", "#8fd6a5", "#f0a359", "#c45478", "#8cb0e8", "#6694d9", "#6694d9"
    if p.light:
        code, web, data, img, aud, vid, arc, pkg, office = "#7350b8", "#9e475c", "#24706e", "#26704a", "#8d520d", "#b0365e", "#2f5fae", "#3461ad", "#3461ad"
    text = c["textMuted"]
    types = {
        "text-plain": ("TXT", "lines", text), "text-x-generic": ("", "lines", text), "text-x-log": ("LOG", "lines", text),
        "application-pdf": ("PDF", "reader", c["red"]),
        "image-png": ("PNG", "picture", img), "image-jpeg": ("JPG", "picture", img), "image-gif": ("GIF", "picture", img),
        "image-webp": ("WEBP", "picture", img), "image-svg+xml": ("SVG", "picture", img), "image-x-generic": ("", "picture", img),
        "audio-x-generic": ("", "music", aud), "audio-mpeg": ("MP3", "music", aud), "audio-flac": ("FLAC", "music", aud),
        "audio-x-wav": ("WAV", "music", aud), "audio-x-vorbis+ogg": ("OGG", "music", aud),
        "video-x-generic": ("", "play", vid), "video-mp4": ("MP4", "play", vid), "video-x-matroska": ("MKV", "play", vid),
        "video-webm": ("WEBM", "play", vid),
        "application-zip": ("ZIP", "zip", arc), "application-x-tar": ("TAR", "zip", arc), "application-x-compressed-tar": ("TGZ", "zip", arc),
        "application-x-xz-compressed-tar": ("TXZ", "zip", arc), "application-x-zstd-compressed-tar": ("ZST", "zip", arc),
        "application-x-7z-compressed": ("7Z", "zip", arc), "application-x-rar": ("RAR", "zip", arc),
        "application-x-shellscript": ("SH", "prompt", c["green"] if not p.light else "#26704a"),
        "text-x-python": ("PY", "code", code), "text-javascript": ("JS", "code", code), "application-javascript": ("JS", "code", code),
        "text-x-typescript": ("TS", "code", code), "text-x-csrc": ("C", "code", code), "text-x-chdr": ("H", "code", code),
        "text-x-c++src": ("CPP", "code", code), "text-x-java": ("JAVA", "code", code), "text-x-csharp": ("CS", "code", code),
        "text-x-rust": ("RS", "code", code), "text-x-go": ("GO", "code", code), "text-x-cmake": ("CMAKE", "code", code),
        "text-x-makefile": ("MAKE", "code", code), "text-x-patch": ("DIFF", "diff", code),
        "text-html": ("HTML", "globe", web), "text-css": ("CSS", "brush", web), "text-markdown": ("MD", "lines", web),
        "application-json": ("JSON", "braces", data), "application-x-yaml": ("YAML", "lines", data), "application-toml": ("TOML", "lines", data),
        "application-xml": ("XML", "code", data), "text-xml": ("XML", "code", data), "text-csv": ("CSV", "table", data),
        "application-x-sqlite3": ("DB", "database", data),
        "application-x-java-archive": ("JAR", "box", pkg), "application-x-cd-image": ("ISO", "disc", pkg),
        "application-x-iso9660-image": ("ISO", "disc", pkg), "application-vnd.debian.binary-package": ("DEB", "box", pkg),
        "application-x-rpm": ("RPM", "box", pkg), "application-x-executable": ("BIN", "bolt", pkg),
        "application-x-sharedlib": ("SO", "chip", pkg), "application-x-ms-dos-executable": ("EXE", "bolt", pkg),
        "application-x-msi": ("MSI", "box", pkg), "application-x-desktop": ("APP", "rocket", pkg),
        "font-x-generic": ("", "font", "#8c6bc7"), "font-ttf": ("TTF", "font", "#8c6bc7"), "font-otf": ("OTF", "font", "#8c6bc7"),
        "application-vnd.oasis.opendocument.text": ("ODT", "lines", office),
        "application-vnd.openxmlformats-officedocument.wordprocessingml.document": ("DOCX", "lines", office),
        "application-vnd.oasis.opendocument.spreadsheet": ("ODS", "table", img),
        "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet": ("XLSX", "table", img),
        "application-vnd.oasis.opendocument.presentation": ("ODP", "slides", aud),
        "application-vnd.openxmlformats-officedocument.presentationml.presentation": ("PPTX", "slides", aud),
        "application-octet-stream": ("BIN", "", text), "unknown": ("?", "question", text),
        # RBI's own formats
        "application-x-rbicrate": ("CRATE", "crate", accent), "application-vnd.rbi.crate": ("CRATE", "crate", accent),
        "text-x-rbiscript": ("RBIS", "braces", accent),
    }
    for name, (label, emblem, col) in types.items():
        out["mimetypes/" + name] = document(p, name.replace("+", "p").replace(".", "-"), col, label, emblem)

    devices = {
        "computer": "monitor", "computer-laptop": "laptop", "video-display": "monitor",
        "drive-harddisk": "harddisk", "drive-harddisk-solidstate": "ssd", "drive-removable-media": "usb",
        "drive-removable-media-usb": "usb", "drive-optical": "disc", "media-optical": "disc", "media-flash": "sd",
        "media-flash-sd-mmc": "sd", "input-keyboard": "keyboard", "input-mouse": "mouse", "input-gaming": "gamepad",
        "input-gaming-vr": "vr", "audio-headphones": "headphones", "audio-speakers": "speaker", "audio-card": "speaker",
        "phone": "phone", "smartphone": "phone", "printer": "printer", "camera-photo": "camera", "camera-web": "webcam",
        "network-wired": "ethernet", "network-wireless": "wifi", "battery": "battery",
    }
    for name, emblem in devices.items():
        # devices are dark tiles in both themes, so their glyph is always the light rose
        out["devices/" + name] = tile(p, "v" + name.replace("-", ""), "#e7a3ad", emblem, dark=True)

    palette_cols = {"rose": "#c46b78", "pink": "#e7a3ad", "storm": "#c45478", "amber": "#f0a359", "green": "#5fae7f",
                    "cyan": "#4f9f9d", "blue": "#6694d9", "sky": "#8cb0e8", "lilac": "#9a7fdc", "dusk": "#8c6bc7",
                    "plum": "#6e3a58", "night": "#4a2735"}
    P_ = palette_cols
    apps = {
        # KDE and system apps: our own designs for what they do
        ("system-file-manager", "org.kde.dolphin"): ("folder", P_["amber"], P_["rose"]),
        ("utilities-terminal", "org.kde.konsole"): ("terminal", P_["night"], P_["plum"]),
        ("accessories-text-editor", "org.kde.kate", "org.kde.kwrite"): ("editpage", P_["blue"], P_["dusk"]),
        ("preferences-system", "systemsettings", "org.kde.systemsettings"): ("gear", P_["dusk"], P_["plum"]),
        ("plasmadiscover", "org.kde.discover", "system-software-install"): ("bag", P_["rose"], P_["storm"]),
        ("org.kde.spectacle", "applets-screenshooter", "accessories-screenshot"): ("screenshot", P_["storm"], P_["plum"]),
        ("org.kde.gwenview", "image-viewer"): ("picture", P_["green"], P_["cyan"]),
        ("org.kde.okular", "document-viewer"): ("reader", "#ec7a98", P_["storm"]),
        ("org.kde.ark", "utilities-file-archiver"): ("archivebox", P_["sky"], P_["blue"]),
        ("org.kde.kcalc", "accessories-calculator"): ("calc", P_["night"], P_["plum"]),
        ("org.kde.elisa", "multimedia-audio-player"): ("music", P_["amber"], P_["storm"]),
        ("multimedia-video-player", "org.kde.haruna", "org.kde.dragonplayer"): ("play", P_["storm"], P_["dusk"]),
        ("org.kde.plasma-systemmonitor", "utilities-system-monitor"): ("graph", P_["cyan"], P_["blue"]),
        ("org.kde.kinfocenter", "help-about"): ("info", P_["blue"], P_["dusk"]),
        ("org.kde.partitionmanager", "partitionmanager"): ("pie", P_["lilac"], P_["dusk"]),
        ("internet-web-browser", "web-browser"): ("globe", P_["sky"], P_["dusk"]),
        ("internet-mail", "mail-client"): ("mail", P_["pink"], P_["rose"]),
        ("system-software-update", "update-manager"): ("refresh", P_["green"], P_["cyan"]),
        ("krunner", "org.kde.krunner", "system-search"): ("search", P_["rose"], P_["dusk"]),
        # RBIndustries and E_DX projects
        ("rbiscript", "rbis"): ("braces", P_["rose"], P_["dusk"]),
        ("rbicrate", "rbi-crate"): ("crate", P_["amber"], P_["rose"]),
        ("rbi-archive", "rbindustries-archive"): ("archivebox", P_["plum"], P_["night"]),
        ("baafetch",): ("sheep", P_["pink"], P_["rose"]),
        ("gromfetch",): ("prompt", P_["green"], P_["plum"]),
        ("edx-quill",): ("quill", P_["lilac"], P_["dusk"]),
        ("edx-rose",): ("palette", P_["rose"], P_["storm"]),
        ("edx-screen-terminal-plus",): ("server", P_["green"], P_["night"]),
        ("etworks", "etworks-hub"): ("globe", P_["rose"], P_["plum"]),
        ("rbi-seedgen",): ("seed", P_["green"], P_["cyan"]),
        ("edx-days",): ("calendar", P_["blue"], P_["dusk"]),
        ("daily-baa",): ("sheep", P_["sky"], P_["blue"]),
        ("edx-terminal-arcade",): ("joystick", P_["storm"], P_["dusk"]),
        ("mnh", "mnh-bot"): ("bot", P_["dusk"], P_["plum"]),
        ("edx-portfolio",): ("user", P_["pink"], P_["dusk"]),
        ("rbi-friends",): ("users", P_["rose"], P_["dusk"]),
        ("rbi-kernel",): ("chip", P_["night"], P_["storm"]),
        ("rbi-os", "rbi-os-installer"): ("installdisk", P_["rose"], P_["night"]),
        ("rbi-terrain",): ("contours", P_["green"], P_["blue"]),
        ("videorbi",): ("videoscreen", P_["storm"], P_["plum"]),
        ("edx-live-weather",): ("weather", P_["sky"], P_["amber"]),
        ("rbi-vcc",): ("cubeplus", P_["lilac"], P_["blue"]),
        ("rbi-unx-worldtools",): ("wrench", P_["amber"], P_["plum"]),
        ("rb-term",): ("terminal", P_["rose"], P_["night"]),
        ("rb-files",): ("folder", P_["rose"], P_["dusk"]),
        ("rbi-packages",): ("package", P_["blue"], P_["dusk"]),
        ("edx-arch-install",): ("installdisk", P_["sky"], P_["night"]),
    }
    for names, (emblem, col, col2) in apps.items():
        svg = tile(p, "a" + names[0].replace("-", "").replace(".", ""), col, emblem, second=col2)
        for n in names:
            out["apps/" + n] = svg
    for n in ("rbiplane", "rbiplanede"):
        out["apps/" + n] = plane_tile(p, "plane")
    for n in ("start-here", "start-here-kde", "start-here-kde-plasma"):
        out["places/" + n] = start_icon(p)

    categories = {
        "applications-internet": ("globe", P_["sky"], P_["dusk"]), "applications-games": ("gamepad", P_["storm"], P_["dusk"]),
        "applications-multimedia": ("play", P_["amber"], P_["storm"]), "applications-graphics": ("brush", P_["pink"], P_["dusk"]),
        "applications-office": ("doc", P_["blue"], P_["dusk"]), "applications-development": ("code", P_["lilac"], P_["plum"]),
        "applications-system": ("gear", P_["dusk"], P_["plum"]), "applications-utilities": ("wrench", P_["cyan"], P_["blue"]),
        "applications-education": ("book", P_["green"], P_["cyan"]), "applications-science": ("flask", P_["cyan"], P_["dusk"]),
        "applications-accessories": ("scissors", P_["rose"], P_["plum"]), "applications-other": ("cube", P_["night"], P_["plum"]),
        "preferences-desktop": ("monitor", P_["rose"], P_["dusk"]), "preferences-desktop-theme": ("palette", P_["rose"], P_["storm"]),
    }
    for name, (emblem, col, col2) in categories.items():
        out["categories/" + name] = tile(p, "k" + name.replace("-", ""), col, emblem, second=col2)
    return out


CONTEXTS = {"apps": "Applications", "categories": "Categories", "devices": "Devices", "mimetypes": "MimeTypes", "places": "Places"}


def index_theme(name, comment, inherits):
    dirs = ["scalable/" + d for d in sorted(CONTEXTS)]
    out = ("[Icon Theme]\nName=%s\nComment=%s\nInherits=%s\nExample=folder\n"
           "DisplayDepth=32\nDirectories=%s\n" % (name, comment, inherits, ",".join(dirs)))
    for d in sorted(CONTEXTS):
        out += "\n[scalable/%s]\nSize=64\nMinSize=8\nMaxSize=512\nContext=%s\nType=Scalable\n" % (d, CONTEXTS[d])
    return out


MIME_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!-- RBI file types, so file managers show RBI's icons for them. From RBiPlaneDE (MIT). -->
<mime-info xmlns="http://www.freedesktop.org/standards/shared-mime-info">
  <mime-type type="text/x-rbiscript">
    <comment>RBIScript program</comment>
    <sub-class-of type="text/plain"/>
    <generic-icon name="text-x-script"/>
    <glob pattern="*.rbis"/>
  </mime-type>
  <mime-type type="application/x-rbicrate">
    <comment>RBI Crate</comment>
    <glob pattern="*.rbicrate"/>
  </mime-type>
</mime-info>
"""


def files(rose, dawn):
    out = {}
    for p, folder_name, name, inherits in ((rose, "RBiPlane", "RBiPlane", "breeze-dark,hicolor"),
                                           (dawn, "RBiPlane-Dawn", "RBiPlane Dawn", "breeze,hicolor")):
        icons = catalog(p)
        out["icons/%s/index.theme" % folder_name] = index_theme(
            name, "E_DX Rose icons for RBiPlaneDE: folders, file types, devices and apps", inherits)
        for rel, svg in icons.items():
            ctx, icon = rel.split("/", 1)
            out["icons/%s/scalable/%s/%s.svg" % (folder_name, ctx, icon)] = svg
    out["mime/rbi-os.xml"] = MIME_XML
    return out
