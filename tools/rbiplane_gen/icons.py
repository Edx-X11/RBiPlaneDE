"""The RBiPlane mark: a paper plane folded from two panes of rose glass.

Used as the start button, in the splash screen, on the login screen and at boot.
"""

def mark(p, size=64, with_tile=False):
    c = p.c
    # Drawn on a 64 grid; the nose points up and to the right.
    nose, wing, fold, tail = (56, 8), (7, 29), (27, 37), (35, 57)
    keel = (31, 44)
    left, right, under = c["bloom1"], c["bloom0"], c["dusk"]

    def pts(*ps):
        return " ".join("%g,%g" % q for q in ps)

    tile = ""
    if with_tile:
        tile = ('<rect x="2" y="2" width="60" height="60" rx="14" style="fill:%s"/>'
                '<rect x="2.5" y="2.5" width="59" height="59" rx="13.5" style="fill:none;stroke:#ffffff;stroke-opacity:0.12"/>' % c["frame"])
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!-- The RBiPlane mark. Made by tools/build.py in https://github.com/Edx-X11/RBiPlaneDE (MIT). -->\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 64 64">\n'
        '<defs><linearGradient id="sheen" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity="0.45"/><stop offset="0.6" stop-color="#ffffff" stop-opacity="0"/>'
        '</linearGradient></defs>\n%s'
        '<polygon points="%s" style="fill:%s"/>\n'
        '<polygon points="%s" style="fill:%s"/>\n'
        '<polygon points="%s" style="fill:%s"/>\n'
        '<polygon points="%s" style="fill:url(#sheen)"/>\n'
        '<polyline points="%s" style="fill:none;stroke:#ffffff;stroke-opacity:0.55;stroke-width:1.4;stroke-linejoin:round"/>\n'
        '</svg>\n'
    ) % (size, size, tile,
         pts(nose, wing, fold), left,
         pts(nose, fold, tail), right,
         pts(fold, keel, tail), under,
         pts(nose, wing, fold),
         pts(wing, nose, tail))


def files(rose, dawn):
    return {
        "icons/hicolor/scalable/apps/rbiplane-start.svg": mark(rose),
        "icons/hicolor/scalable/apps/rbiplane.svg": mark(rose, with_tile=True),
    }
