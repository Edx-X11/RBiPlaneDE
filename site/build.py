#!/usr/bin/env python3
"""
Builds the RBiPlaneDE website, plane.etworks.xyz (GitHub Pages), into _site/.

  python3 site/build.py [--release release.json] [--shots DIR] [--out _site]

--release  GitHub's JSON for the latest release (optional)
--shots    the screenshots tests/plasma-session.sh took in the build that makes the site, so the home
           page shows RBiPlaneDE running in Plasma (optional; without them it shows the wallpapers)

The guide pages come from wiki/*.md, so the site and the wiki never disagree. Wallpapers and icons
come straight from themes/. Needs Python 3.10+, Pillow and the `markdown` package.
"""
import argparse
import html
import json
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
REPO = "Edx-X11/RBiPlaneDE"
SITE_URL = "https://plane.etworks.xyz/"
RELEASES = f"https://github.com/{REPO}/releases"
THEMES = ROOT / "themes"

GUIDE = [  # (wiki file, page, nav title, description, group)
    ("Getting-Started.md", "getting-started.html", "Get started",
     "Install RBiPlaneDE, switch it on, pick Rose, Dawn or both, and check it worked.", "Use it"),
    ("The-rbiplane-Command.md", "rbiplane.html", "The rbiplane command",
     "rbiplane apply, wallpaper, tiling and status: what each does to Plasma.", "Use it"),
    ("Themes-and-Glass.md", "themes.html", "Themes and glass",
     "Every part of RBiPlaneDE, where it is in System Settings, and how the glass works.", "Use it"),
    ("Wallpapers.md", "wallpapers.html", "Wallpapers",
     "Five original scenes at four times of day, and the RBiPlane Dynamic wallpaper.", "Use it"),
    ("Icons.md", "icons.html", "Icons",
     "The Rose icon themes, RBI file types, and the icon names RBI apps use.", "Use it"),
    ("Login-and-Boot-Screens.md", "login-and-boot.html", "Login and boot screens",
     "The RBiPlane SDDM login screen and Plymouth boot splash.", "Use it"),
    ("Tiling.md", "tiling.html", "Tiling", "Krohnkite tiling, on and off, and Plasma's own tiles.", "Use it"),
    ("Building-and-Testing.md", "building.html", "Building and testing",
     "How every file is made from the E_DX Rose palette, and how CI runs RBiPlaneDE in real Plasma.", "Project"),
    ("RBI-OS.md", "rbi-os.html", "RBI OS", "How RBiPlaneDE fits into RBI OS.", "Project"),
    ("FAQ.md", "faq.html", "FAQ", "Answers about RBiPlaneDE: glass, day and night, panels, icons and colours.", "Project"),
    ("Roadmap.md", "roadmap.html", "Roadmap", "What's in RBiPlaneDE now and what comes next.", "Project"),
]
WIKI_LINKS = {Path(f).stem.replace("-", " "): page for f, page, _, _, _ in GUIDE}
WIKI_LINKS["Home"] = "index.html"
WALLPAPERS = [("RBiPlane", "Glass panes"), ("RBiPlane-Petals", "Petals"), ("RBiPlane-Contours", "Contours"),
              ("RBiPlane-Ribbons", "Ribbons"), ("RBiPlane-Rain", "Rain")]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def code_block(code: str, lang: str = "sh") -> str:
    label = {"sh": "shell", "text": "output", "": "text"}.get(lang, lang)
    return f'<div class="code"><span class="code-lang">{esc(label)}</span><pre><code>{esc(code)}</code></pre></div>'


FENCE = re.compile(r"^```([\w-]*)\n(.*?)^```\s*$", re.M | re.S)


def render_markdown(text: str) -> str:
    blocks = {}

    def stash(m):
        key = f"CODEBLOCK{len(blocks)}X"
        blocks[key] = code_block(m.group(2).rstrip("\n"), m.group(1))
        return f"\n{key}\n"

    text = FENCE.sub(stash, text)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]",
                  lambda m: f"[{m.group(1)}]({WIKI_LINKS.get(m.group(2).replace('-', ' '), '#')})", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", lambda m: f"[{m.group(1)}]({WIKI_LINKS.get(m.group(1), '#')})", text)
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "toc"],
                             extension_configs={"toc": {"permalink": False}})
    for key, value in blocks.items():
        body = body.replace(f"<p>{key}</p>", value).replace(key, value)
    return body


def jsonld(rel: dict | None) -> str:
    data = {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "@id": SITE_URL + "#app",
        "name": "RBiPlaneDE", "alternateName": ["RBiPlane", "RBiPlane Glass"],
        "description": "Rose glass for KDE Plasma 6: Global Themes, a blurred glass Plasma style, Aero-style window frames, "
                       "Rose icons, original wallpapers, a login screen and a boot splash, made from the E_DX Rose palette.",
        "url": SITE_URL, "applicationCategory": "DesktopEnhancementApplication", "operatingSystem": "Linux with KDE Plasma 6",
        "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
        "license": "https://opensource.org/licenses/MIT", "downloadUrl": RELEASES,
        "author": {"@type": "Person", "@id": "https://maddie.etworks.xyz/#me", "name": "Maddie/Matta",
                   "alternateName": ["E_DX", "Edx-X11"], "url": "https://maddie.etworks.xyz/",
                   "sameAs": ["https://github.com/Edx-X11", "https://etworks.xyz/"]},
        "sameAs": [f"https://github.com/{REPO}"],
    }
    if rel and rel.get("tag_name"):
        data["softwareVersion"] = rel["tag_name"].lstrip("v")
    return '\n<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def page(title: str, body: str, current: str, description: str, extra_head: str = "", robots: str = "index, follow") -> str:
    nav = [("index.html", "Home"), ("getting-started.html", "Get started"), ("wallpapers.html", "Wallpapers"),
           ("icons.html", "Icons"), ("docs.html", "Docs"), (f"https://github.com/{REPO}", "GitHub")]
    links = "".join(f'<a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a>' for href, label in nav)
    full_title = "RBiPlaneDE: rose glass for KDE Plasma" if current == "index.html" else f"{title} · RBiPlaneDE"
    canonical = SITE_URL + ("" if current == "index.html" else current)
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#160c12" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#fbf4f5" media="(prefers-color-scheme: light)">
<script>try{{var t=localStorage.getItem('edx-theme');if(t==='light'||t==='dark')document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="RBiPlaneDE">
<meta property="og:image" content="{SITE_URL}og.jpg">
<meta name="author" content="Maddie/Matta (E_DX)">{extra_head}
<link rel="icon" href="rbiplanede-icon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/SourceSans3.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="edx-load.css">
<script src="edx-load.js"></script>
<link rel="stylesheet" href="site.css">
<link rel="stylesheet" href="plane.css">
</head>
<body>
<div class="edx-load follow-scheme" aria-hidden="true"><img src="rbiplanede-icon.svg" width="112" height="112" alt=""><p>RBiPlaneDE<span>plane.etworks.xyz</span></p><b><i></i></b></div>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <a class="brand" href="index.html"><img class="brand-plane" src="rbiplane-start.svg" width="26" height="26" alt=""> RBiPlaneDE</a>
  <nav aria-label="Site">{links}</nav>
  <div class="search" role="search">
    <input type="search" id="q" placeholder="Search the docs  /" aria-label="Search the docs" autocomplete="off">
    <div class="results" id="results" hidden></div>
  </div>
  <button class="theme" type="button" aria-label="Switch between dark and light" title="Dark / light">◐</button>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <p>RBiPlaneDE is MIT licensed · made by <a href="https://maddie.etworks.xyz/">Maddie/Matta (E_DX)</a> for RBIndustries ·
  coloured with <a href="https://github.com/Edx-X11/E_DX-Rose">E_DX Rose</a> · the desktop of <a href="https://os.etworks.xyz/">RBI OS</a> ·
  part of <a href="https://etworks.xyz/">etworks.xyz</a></p>
  <p><a href="https://github.com/{REPO}">Source</a> · <a href="{RELEASES}">Releases</a> ·
  <a href="https://github.com/{REPO}/wiki">Wiki</a> · <a href="https://github.com/{REPO}/issues">Report a problem</a></p>
</footer>
<script src="site.js"></script>
</body>
</html>
"""


FEATURES = [
    ("Rose glass", "Panels, pop-ups and tooltips are panes of tinted glass. KWin blurs and brightens what's behind them, "
     "and the tint follows your colour scheme."),
    ("Aero window frames", "Glass title bars and borders that KWin blurs behind, with a soft shadow and a close button that "
     "turns rose-red when you point at it."),
    ("Rose by night, Dawn by day", "Two Global Themes, dark and light. <code>rbiplane apply auto</code> has Plasma 6.5 switch "
     "between them at sunset and sunrise."),
    ("Rose icons", "Folders, file types, devices, categories, KDE apps and every RBI app, drawn from the palette. "
     "Breeze fills in the rest."),
    ("Five wallpapers, four times of day", "Glass panes, petals, contours, ribbons and Glasgow rain. RBiPlane Dynamic "
     "fades them through dawn, day, dusk and night."),
    ("Login and boot", "A Qt 6 SDDM login screen with a blurred glass card, a splash screen and a Plymouth boot splash."),
    ("One taskbar", "An optional floating glass taskbar with the RBiPlane start button, and Krohnkite tiling a command away."),
    ("Tested in real Plasma", "Every change runs in Plasma on Arch Linux in CI: KWin composites, blurs and is checked, "
     "and the screenshots here come from that run."),
]


def release_box(rel: dict | None) -> tuple[str, str]:
    if not rel or not rel.get("tag_name"):
        return (f'<a class="btn ghost" href="{RELEASES}">Releases</a>',
                '<p class="small">The first release appears here as soon as it\'s built.</p>')
    version = rel["tag_name"].lstrip("v")
    tar = next((a for a in rel.get("assets", []) if a.get("name", "").endswith(".tar.gz")), None)
    pkg = next((a for a in rel.get("assets", []) if a.get("name", "").endswith(".pkg.tar.zst")), None)
    href = tar["browser_download_url"] if tar else rel.get("html_url", RELEASES)
    extra = f', or the <a href="{esc(pkg["browser_download_url"])}">Arch package</a>' if pkg else ""
    return (f'<a class="btn ghost" href="{esc(href)}">Download {esc(version)}</a>',
            f'<p class="small">Latest release: <a href="{esc(rel.get("html_url", RELEASES))}">{esc(version)}</a>{extra}.</p>')


def icon_strip(names: list[str]) -> str:
    out = []
    for n in names:
        for ctx in ("places", "apps", "mimetypes", "devices", "categories"):
            if (THEMES / "icons/RBiPlane/scalable" / ctx / f"{n}.svg").exists():
                out.append(f'<img src="icons/{ctx}/{n}.svg" width="56" height="56" alt="" title="{esc(n)}" loading="lazy">')
                break
    return "".join(out)


def home(rel: dict | None, shots: set) -> str:
    download, latest = release_box(rel)
    features = "".join(f'<article class="card"><h3>{t}</h3><p>{d}</p></article>' for t, d in FEATURES)
    if "desktop-rose" in shots:
        visual = ('<img class="shot" src="shots/desktop-rose.png" width="800" alt="RBiPlaneDE in Plasma: the RBiPlane glass '
                  'wallpaper, a floating rose glass taskbar along the bottom, and Konsole and Dolphin windows with glass title bars.">')
    else:
        visual = ('<img class="shot" src="wallpapers/RBiPlane.jpg" width="800" alt="The RBiPlane wallpaper: panes of rose glass '
                  'rising across a dusky sky.">')
    gallery = ""
    pairs = [("desktop-rose", "RBiPlane, at night"), ("desktop-dawn", "RBiPlane Dawn, by day"),
             ("launcher-rose", "The launcher"), ("login", "The login screen"), ("splash", "The splash screen")]
    found = [(n, t) for n, t in pairs if n in shots]
    if found:
        gallery = ('<section aria-labelledby="shots"><h2 id="shots">Running in Plasma</h2>'
                   '<p class="lede">Screenshots from the build that made this page: RBiPlaneDE installed for a fresh user on '
                   'Arch Linux and run in Plasma, with KWin drawing in software.</p><div class="gallery">'
                   + "".join(f'<figure><img src="shots/{n}.png" loading="lazy" width="800" alt="{esc(t)}"><figcaption>{esc(t)}</figcaption></figure>'
                             for n, t in found) + "</div></section>")
    walls = "".join(f'<figure><img src="wallpapers/{pkg}.jpg" loading="lazy" width="640" height="360" alt="The RBiPlane {esc(name)} wallpaper">'
                    f'<figcaption>{esc(name)}</figcaption></figure>' for pkg, name in WALLPAPERS)
    stages = "".join(f'<figure><img src="wallpapers/dynamic-{s}.jpg" loading="lazy" width="640" height="360" alt="The glass panes at {s}">'
                     f'<figcaption>{s.title()}</figcaption></figure>' for s in ("dawn", "day", "dusk", "night"))
    icons = icon_strip(["folder", "user-home", "folder-download", "folder-pictures", "folder-code", "folder-games", "folder-vr",
                        "text-x-rbiscript", "application-x-rbicrate", "application-pdf", "image-png", "audio-mpeg", "text-x-python",
                        "application-x-cd-image", "drive-harddisk", "input-gaming", "rb-term", "rbiscript", "edx-quill",
                        "rbi-terrain", "edx-live-weather", "baafetch", "org.kde.dolphin", "preferences-system"])
    return f"""
<section class="hero">
  <div class="hero-text">
    <p class="eyebrow">RBIndustries · RBI OS</p>
    <h1>Rose glass for KDE Plasma.</h1>
    <p class="lede">RBiPlaneDE dresses Plasma 6 in E_DX Rose: blurred glass panels, Aero-style window frames, Rose
    icons, five original wallpapers, and a login screen and boot splash to match. Dark at night, light by day.</p>
    <div class="actions"><a class="btn" href="getting-started.html">Get started</a>{download}
    <a class="btn ghost" href="themes.html">What's in it</a></div>
    {latest}
  </div>
  <div class="hero-code">{visual}</div>
</section>

<section class="install" aria-labelledby="install">
  <h2 id="install">Install it</h2>
  {code_block("git clone https://github.com/Edx-X11/RBiPlaneDE\ncd RBiPlaneDE\n./install.sh --apply auto")}
  <p class="small">No password needed: it installs for your account. <a href="getting-started.html">More ways</a>, including
  the Arch package, the login screen and the boot splash.</p>
</section>

<section aria-labelledby="what">
  <h2 id="what">What's in it</h2>
  <div class="cards">{features}</div>
</section>
{gallery}
<section aria-labelledby="walls">
  <h2 id="walls">Wallpapers</h2>
  <p class="lede">Five scenes drawn from the palette, each light by day and dark at night. <a href="wallpapers.html">More</a>.</p>
  <div class="gallery walls">{walls}</div>
  <h3>RBiPlane Dynamic</h3>
  <p>The same scene through the day: it fades from one to the next around the hours you choose.</p>
  <div class="gallery stages">{stages}</div>
</section>

<section aria-labelledby="icons">
  <h2 id="icons">Icons</h2>
  <p class="lede">Folders, file types, devices and apps, RBI's own included. <a href="icons.html">The whole set</a>.</p>
  <div class="icon-strip">{icons}</div>
</section>

<section class="band end" aria-labelledby="next">
  <h2 id="next">Where next</h2>
  <ul class="next">
    <li><a href="getting-started.html">Get started</a>: install it and switch it on</li>
    <li><a href="rbiplane.html">The rbiplane command</a>: apply, wallpaper, tiling and status</li>
    <li><a href="themes.html">Themes and glass</a>: every part, and where it is in System Settings</li>
    <li><a href="building.html">Building and testing</a>: made from one palette, tested in real Plasma</li>
    <li><a href="https://os.etworks.xyz/">RBI OS</a>: the operating system RBiPlaneDE is the desktop of</li>
  </ul>
</section>
"""


def side_nav(current: str) -> str:
    out, group = [], None
    for _, p, t, _, g in GUIDE:
        if g != group:
            out.append(f'<p class="side-group">{g}</p>')
            group = g
        out.append(f'<a href="{p}"{" aria-current=\"page\"" if p == current else ""}>{t}</a>')
    out.append('<p class="side-group">More</p><a href="docs.html">All docs</a>'
               f'<a href="icon-sheet.html"{" aria-current=\"page\"" if current == "icon-sheet.html" else ""}>Every icon</a>')
    return "".join(out)


def guide_page(md_file: str, page_name: str) -> str:
    body = render_markdown((ROOT / "wiki" / md_file).read_text(encoding="utf-8"))
    toc_items = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    toc = ""
    if len(toc_items) > 2:
        toc = '<nav class="toc" aria-label="On this page"><p>On this page</p>' + "".join(
            f'<a href="#{i}">{re.sub("<[^>]+>", "", t)}</a>' for i, t in toc_items) + "</nav>"
    pages = [(p, t) for _, p, t, _, _ in GUIDE]
    i = [p for p, _ in pages].index(page_name)
    prev_link = f'<a class="prev" href="{pages[i - 1][0]}"><span>Previous</span>{pages[i - 1][1]}</a>' if i > 0 else "<span></span>"
    next_link = f'<a class="next" href="{pages[i + 1][0]}"><span>Next</span>{pages[i + 1][1]}</a>' if i + 1 < len(pages) else ""
    return f"""<div class="doc-layout">
<aside class="side"><nav aria-label="Guide">{side_nav(page_name)}</nav></aside>
<article class="doc">{body}
<nav class="pager" aria-label="Pages">{prev_link}{next_link}</nav>
<p class="edit"><a href="https://github.com/{REPO}/edit/main/wiki/{md_file}">Suggest a change to this page</a> · the same page is in the
<a href="https://github.com/{REPO}/wiki/{md_file[:-3]}">wiki</a></p>
</article>
{toc}
</div>"""


def docs_hub() -> str:
    groups = {}
    for _, p, t, d, g in GUIDE:
        groups.setdefault(g, []).append(f'<a class="doc-card" href="{p}"><h3>{esc(t)}</h3><p>{esc(d)}</p></a>')
    groups["More"] = ['<a class="doc-card" href="icon-sheet.html"><h3>Every icon</h3><p>The whole RBiPlane icon theme on one page.</p></a>']
    sections = "".join(f'<section><h2>{g}</h2><div class="doc-cards">{"".join(c)}</div></section>' for g, c in groups.items())
    return f"""<div class="doc-layout">
<aside class="side"><nav aria-label="Guide">{side_nav("docs.html")}</nav></aside>
<article class="doc wide"><h1>Documentation</h1>
<p class="lede">Everything about RBiPlaneDE. The same pages are in the <a href="https://github.com/{REPO}/wiki">GitHub wiki</a>.
Press <kbd>/</kbd> to search.</p>
{sections}
</article>
<span></span>
</div>"""


def icon_sheet() -> str:
    parts = []
    names = {"places": "Folders and places", "mimetypes": "File types", "devices": "Devices", "apps": "Apps", "categories": "Categories"}
    for ctx, title in names.items():
        files = sorted((THEMES / "icons/RBiPlane/scalable" / ctx).glob("*.svg"))
        cells = "".join(f'<figure><img src="icons/{ctx}/{f.name}" width="48" height="48" alt="" loading="lazy">'
                        f'<figcaption>{esc(f.stem)}</figcaption></figure>' for f in files)
        parts.append(f'<section><h2 id="{ctx}">{title} <span class="small">({len(files)})</span></h2><div class="icon-sheet">{cells}</div></section>')
    return f"""<div class="doc-layout">
<aside class="side"><nav aria-label="Guide">{side_nav("icon-sheet.html")}</nav></aside>
<article class="doc wide"><h1>Every icon</h1>
<p class="lede">The RBiPlane icon theme as it is in this release, with each icon's name. RBiPlane Dawn has the same
icons in colours for light panels. <a href="icons.html">About the icons</a>.</p>
{"".join(parts)}
</article><span></span></div>"""


def search_index() -> list:
    out = []
    for md_file, page_name, title, _, _ in GUIDE:
        body = render_markdown((ROOT / "wiki" / md_file).read_text(encoding="utf-8"))
        anchor, heading = "", title
        for part in re.split(r'(<h[23] id="[^"]+">.*?</h[23]>)', body):
            m = re.match(r'<h[23] id="([^"]+)">(.*?)</h[23]>', part)
            if m:
                anchor, heading = m.group(1), html.unescape(re.sub("<[^>]+>", "", m.group(2)))
                continue
            text = html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", part))).strip()
            if text or anchor:
                out.append({"p": page_name, "a": anchor, "t": title, "h": heading, "x": text[:1500]})
    return out


PLANE_CSS = """
.brand { display: inline-flex; align-items: center; gap: 0.5rem; }
.brand-plane { display: block; }
.gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1rem; margin: 1rem 0 1.5rem; }
.gallery figure { margin: 0; }
.gallery img { width: 100%; height: auto; border-radius: 12px; border: 1px solid var(--border); display: block; }
.gallery figcaption { color: var(--dim); font-size: 0.92rem; margin-top: 0.4rem; }
.gallery.stages { grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); }
.icon-strip { display: flex; flex-wrap: wrap; gap: 0.8rem; padding: 1rem; background: var(--panel); border: 1px solid var(--border); border-radius: var(--radius); }
.icon-sheet { display: grid; grid-template-columns: repeat(auto-fill, minmax(112px, 1fr)); gap: 0.6rem; }
.icon-sheet figure { margin: 0; text-align: center; padding: 0.6rem 0.3rem; border-radius: 10px; background: var(--panel); }
.icon-sheet figcaption { font: 0.72rem var(--mono); color: var(--dim); word-break: break-all; margin-top: 0.3rem; }
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--release")
    ap.add_argument("--shots")
    ap.add_argument("--out", default="_site")
    args = ap.parse_args()
    rel = None
    if args.release:
        try:
            rel = json.loads(Path(args.release).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            rel = None

    from PIL import Image

    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / "site" / "static", out)
    (out / "plane.css").write_text(PLANE_CSS, encoding="utf-8")
    (out / "CNAME").write_text("plane.etworks.xyz\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copy(THEMES / "icons/hicolor/scalable/apps/rbiplane.svg", out / "rbiplane.svg")
    shutil.copy(ROOT / "docs/rbiplanede-icon.svg", out / "rbiplanede-icon.svg")
    shutil.copy(THEMES / "icons/hicolor/scalable/apps/rbiplane-start.svg", out / "rbiplane-start.svg")
    shutil.copytree(THEMES / "icons/RBiPlane/scalable", out / "icons")

    (out / "wallpapers").mkdir()
    for pkg, _ in WALLPAPERS:
        Image.open(THEMES / "wallpapers" / pkg / "contents/images_dark/3840x2160.jpg").convert("RGB").resize((1280, 720), Image.LANCZOS) \
            .save(out / "wallpapers" / f"{pkg}.jpg", quality=86)
    for stage in ("dawn", "day", "dusk", "night"):
        Image.open(THEMES / f"plasma/wallpapers/org.etworks.rbiplane.dynamic/contents/images/panes/{stage}.jpg").convert("RGB") \
            .resize((960, 540), Image.LANCZOS).save(out / "wallpapers" / f"dynamic-{stage}.jpg", quality=86)
    Image.open(out / "wallpapers/RBiPlane.jpg").resize((1200, 675), Image.LANCZOS).save(out / "og.jpg", quality=86)

    shots = set()
    if args.shots and Path(args.shots).is_dir():
        (out / "shots").mkdir()
        for f in Path(args.shots).glob("*.png"):
            if f.stem in ("desktop-rose", "desktop-dawn", "launcher-rose", "login", "splash"):
                Image.open(f).convert("RGB").save(out / "shots" / f.name, optimize=True)
                shots.add(f.stem)
        if "desktop-rose" in shots:
            Image.open(out / "shots/desktop-rose.png").resize((1200, 675), Image.LANCZOS).save(out / "og.jpg", quality=86)

    (out / "index.html").write_text(page("Home", home(rel, shots), "index.html",
        "RBiPlaneDE: rose glass for KDE Plasma 6. Blurred glass panels, Aero-style window frames, Rose icons, five original "
        "wallpapers, a login screen and a boot splash, dark at night and light by day.", jsonld(rel)), encoding="utf-8")
    for md_file, page_name, title, desc, _ in GUIDE:
        (out / page_name).write_text(page(title, guide_page(md_file, page_name), page_name, desc), encoding="utf-8")
    (out / "docs.html").write_text(page("Documentation", docs_hub(), "docs.html",
        "All RBiPlaneDE documentation: install, the rbiplane command, themes, wallpapers, icons, login and boot screens."), encoding="utf-8")
    (out / "icon-sheet.html").write_text(page("Every icon", icon_sheet(), "icon-sheet.html",
        "Every icon in the RBiPlane icon theme, with its name."), encoding="utf-8")
    (out / "search.json").write_text(json.dumps(search_index(), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "404.html").write_text(page("Not found", """<section class="hero small-hero"><div class="hero-text">
<h1>Nothing here.</h1><p class="lede">That page doesn't exist (or moved). <a href="index.html">Back home</a>.</p></div></section>""",
        "404.html", "Page not found.", robots="noindex"), encoding="utf-8")
    pages = ["", *[p for _, p, _, _, _ in GUIDE], "docs.html", "icon-sheet.html"]
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE_URL}{p}</loc></url>\n" for p in pages) + "</urlset>\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    print(f"Built {len(pages)} pages into {out}/")


if __name__ == "__main__":
    main()
