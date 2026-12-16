"""The two Global Themes: RBiPlane (Rose, for night) and RBiPlane Dawn (for day).

Plasma 6.5 and newer can switch between them by itself at sunset and sunrise
(System Settings > Colours & Themes > Global Theme). `rbiplane apply auto` turns
that on with this pair.
"""
import json

from . import aurorae, colors
from .icons import mark

ROSE_ID = "org.etworks.rbiplane.desktop"
DAWN_ID = "org.etworks.rbiplane.dawn.desktop"


def package_id(p):
    return DAWN_ID if p.light else ROSE_ID


def metadata(p, version):
    return json.dumps({
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Email": "142403504+Edx-X11@users.noreply.github.com", "Name": "E_DX (Edx-X11)"}],
            "Category": "",
            "Description": ("RBiPlane in Rose Dawn: light rose glass for the daytime." if p.light
                            else "RBiPlane in E_DX Rose: dark rose glass, blurred panels and Aero-style window frames."),
            "Id": package_id(p),
            "License": "MIT",
            "Name": "RBiPlane Dawn" if p.light else "RBiPlane",
            "Version": version,
            "Website": "https://github.com/Edx-X11/RBiPlaneDE",
        },
    }, indent=4, ensure_ascii=False) + "\n"


def defaults(p):
    return (
        "# RBiPlaneDE Global Theme defaults. Made by tools/build.py (MIT).\n"
        "[kdeglobals][KDE]\nwidgetStyle=Breeze\n\n"
        "[kdeglobals][General]\nColorScheme=%s\n\n"
        "[kdeglobals][Icons]\nTheme=%s\n\n"
        "[plasmarc][Theme]\nname=rbiplane-glass\n\n"
        "[Wallpaper]\nImage=RBiPlane\n\n"
        "[kcminputrc][Mouse]\ncursorTheme=breeze_cursors\n\n"
        "[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae.v2\ntheme=__aurorae__svg__%s\n\n"
        "[kwinrc][WindowSwitcher]\nLayoutName=org.kde.breeze.desktop\n\n"
        "[ksplashrc][KSplash]\nEngine=KSplashQML\nTheme=%s\n\n"
        "[KSplash]\nTheme=%s\n"
    ) % (colors.scheme_id(p), "RBiPlane-Dawn" if p.light else "RBiPlane", aurorae.theme_id(p), package_id(p), package_id(p))


LAYOUT = """// RBiPlaneDE desktop layout: one floating glass taskbar along the bottom.
// Plasma runs this when you tick "Use desktop layout from theme" while applying
// the Global Theme. Made by tools/build.py in https://github.com/Edx-X11/RBiPlaneDE (MIT).

var panel = new Panel;
panel.location = "bottom";
panel.height = 2 * Math.ceil(gridUnit * 2.5 / 2);
panel.floating = true;
panel.opacity = "translucent";

// Keep the taskbar to the width of a 21:9 screen on very wide monitors.
var geo = screenGeometry(panel.screen);
var maximumWidth = Math.ceil(geo.height * 21 / 9);
if (geo.width > maximumWidth) {
    panel.alignment = "center";
    panel.minimumLength = maximumWidth;
    panel.maximumLength = maximumWidth;
}

var start = panel.addWidget("org.kde.plasma.kickoff");
start.currentConfigGroup = ["General"];
start.writeConfig("icon", "rbiplane-start");

panel.addWidget("org.kde.plasma.icontasks");
panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");
panel.addWidget("org.kde.plasma.digitalclock");
panel.addWidget("org.kde.plasma.showdesktop");

var desktops = desktopsForActivity(currentActivity());
for (var i = 0; i < desktops.length; i++) {
    desktops[i].wallpaperPlugin = "org.kde.image";
}
"""


def splash_qml(p):
    c = p.c
    return """// RBiPlaneDE splash screen, shown while Plasma starts. Made by tools/build.py (MIT).
import QtQuick

Rectangle {
    id: root
    // ksplash sets stage from 1 to 6 as Plasma starts
    property int stage
    gradient: Gradient {
        GradientStop { position: 0.0; color: "%(top)s" }
        GradientStop { position: 1.0; color: "%(bottom)s" }
    }

    onStageChanged: {
        if (stage === 2) {
            fadeIn.running = true;
        }
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0

        Column {
            anchors.centerIn: parent
            spacing: 18

            Image {
                anchors.horizontalCenter: parent.horizontalCenter
                source: "images/rbiplane.svg"
                sourceSize.width: 112
                sourceSize.height: 112
                width: 112
                height: 112
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "RBiPlane"
                color: "%(text)s"
                font.pixelSize: 30
                font.weight: Font.Light
                font.letterSpacing: 2
            }

            // progress through the six start-up stages
            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter
                width: 220
                height: 4
                radius: 2
                color: "%(track)s"

                Rectangle {
                    height: parent.height
                    radius: 2
                    width: parent.width * Math.max(0, Math.min(root.stage, 6)) / 6
                    color: "%(accent)s"
                    Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
                }
            }
        }

        Text {
            anchors.bottom: parent.bottom
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottomMargin: 28
            text: "RBIndustries"
            color: "%(faint)s"
            font.pixelSize: 13
            font.letterSpacing: 1
        }
    }

    OpacityAnimator {
        id: fadeIn
        target: content
        from: 0
        to: 1
        duration: 600
        easing.type: Easing.InOutQuad
    }
}
""" % {"top": c["frame"], "bottom": c["surface"], "text": c["textBright"], "track": c["raised"],
       "accent": c["accent"], "faint": c["textFaint"]}


def files(rose, dawn, version):
    out = {}
    for p in (rose, dawn):
        base = "look-and-feel/%s/" % package_id(p)
        out[base + "metadata.json"] = metadata(p, version)
        out[base + "contents/defaults"] = defaults(p)
        out[base + "contents/layouts/org.kde.plasma.desktop-layout.js"] = LAYOUT
        out[base + "contents/splash/Splash.qml"] = splash_qml(p)
        out[base + "contents/splash/images/rbiplane.svg"] = mark(p)
    return out
