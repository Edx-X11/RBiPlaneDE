"""RBiPlane Dynamic: a Plasma wallpaper plugin that follows the time of day.

Plasma 6.5 can swap a wallpaper between a light and a dark picture. This plugin
goes through four: dawn, day, dusk and night, fading from one to the next
around the hours you choose. The pictures come from tools/rbiplane_gen/wallpaper.py.
"""
import json

from .wallpaper import DYNAMIC, SCENES, SCENE_NAMES

PLUGIN_ID = "org.etworks.rbiplane.dynamic"

MAIN_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Settings for the RBiPlane Dynamic wallpaper (RBiPlaneDE, MIT). -->
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0"
      xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
      xsi:schemaLocation="http://www.kde.org/standards/kcfg/1.0 http://www.kde.org/standards/kcfg/1.0/kcfg.xsd">
  <kcfgfile name=""/>
  <group name="General">
    <entry name="Scene" type="String">
      <label>Which picture: panes, petals, contours, ribbons or rain</label>
      <default>panes</default>
    </entry>
    <entry name="DawnHour" type="Int"><label>When dawn starts</label><default>6</default></entry>
    <entry name="DayHour" type="Int"><label>When day starts</label><default>9</default></entry>
    <entry name="DuskHour" type="Int"><label>When dusk starts</label><default>18</default></entry>
    <entry name="NightHour" type="Int"><label>When night starts</label><default>21</default></entry>
    <entry name="FadeMinutes" type="Int"><label>How long each change takes</label><default>60</default></entry>
    <entry name="FixedStage" type="String">
      <label>Keep one time of day (dawn, day, dusk or night); empty follows the clock</label>
      <default></default>
    </entry>
  </group>
</kcfg>
"""

MAIN_QML = """// RBiPlane Dynamic wallpaper: fades through dawn, day, dusk and night.
// Part of RBiPlaneDE, https://github.com/Edx-X11/RBiPlaneDE (MIT).
import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root

    readonly property var cfg: root.configuration
    readonly property string scene: cfg.Scene || "panes"
    property string fromStage: "night"
    property string toStage: "night"
    property real blend: 0

    function picture(stage) {
        return Qt.resolvedUrl("../images/" + scene + "/" + stage + ".jpg");
    }

    // Works out which picture to show, and how far through a change we are.
    function stageAt(hours) {
        var starts = [[cfg.DawnHour, "dawn"], [cfg.DayHour, "day"], [cfg.DuskHour, "dusk"], [cfg.NightHour, "night"]];
        starts.sort(function (a, b) { return a[0] - b[0]; });
        var fade = Math.max(cfg.FadeMinutes, 1) / 60;
        for (var i = 0; i < starts.length; i++) {
            var start = starts[i][0];
            // hours since this change, counting round midnight
            var since = (hours - start + 24) % 24;
            var before = (start - hours + 24) % 24;
            var previous = starts[(i + starts.length - 1) % starts.length][1];
            if (before < fade / 2 && before > 0) {
                return { from: previous, to: starts[i][1], blend: (fade / 2 - before) / fade };
            }
            if (since < fade / 2) {
                return { from: previous, to: starts[i][1], blend: 0.5 + since / fade };
            }
        }
        // between changes: the latest stage that has started
        var current = starts[starts.length - 1][1];
        for (var j = 0; j < starts.length; j++) {
            if (hours >= starts[j][0]) {
                current = starts[j][1];
            }
        }
        return { from: current, to: current, blend: 0 };
    }

    function refresh() {
        if (cfg.FixedStage) {
            fromStage = cfg.FixedStage;
            toStage = cfg.FixedStage;
            blend = 0;
            return;
        }
        var now = new Date();
        var state = stageAt(now.getHours() + now.getMinutes() / 60 + now.getSeconds() / 3600);
        fromStage = state.from;
        toStage = state.to;
        blend = state.blend;
    }

    Image {
        id: under
        anchors.fill: parent
        source: root.picture(root.fromStage)
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        smooth: true
        sourceSize.width: root.width
        sourceSize.height: root.height
    }

    Image {
        id: over
        anchors.fill: parent
        source: root.picture(root.toStage)
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        smooth: true
        opacity: root.fromStage === root.toStage ? 0 : root.blend
        sourceSize.width: root.width
        sourceSize.height: root.height
        Behavior on opacity { NumberAnimation { duration: 1500 } }
    }

    Timer {
        interval: 30000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: root.refresh()
    }

    Connections {
        target: root.configuration
        function onValueChanged() { root.refresh(); }
    }

    Component.onCompleted: refresh()
}
"""

CONFIG_QML = """// Settings page for the RBiPlane Dynamic wallpaper (RBiPlaneDE, MIT).
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page

    property string cfg_Scene
    property int cfg_DawnHour
    property int cfg_DayHour
    property int cfg_DuskHour
    property int cfg_NightHour
    property int cfg_FadeMinutes
    property string cfg_FixedStage

    QQC2.ComboBox {
        Kirigami.FormData.label: "Picture:"
        textRole: "text"
        valueRole: "value"
        model: [%(scenes)s]
        Component.onCompleted: currentIndex = Math.max(0, indexOfValue(page.cfg_Scene))
        onActivated: page.cfg_Scene = currentValue
    }

    QQC2.ComboBox {
        Kirigami.FormData.label: "Time of day:"
        textRole: "text"
        valueRole: "value"
        model: [
            { value: "", text: "Follow the clock" },
            { value: "dawn", text: "Always dawn" },
            { value: "day", text: "Always day" },
            { value: "dusk", text: "Always dusk" },
            { value: "night", text: "Always night" }
        ]
        Component.onCompleted: currentIndex = Math.max(0, indexOfValue(page.cfg_FixedStage))
        onActivated: page.cfg_FixedStage = currentValue
    }

    Item { Kirigami.FormData.isSection: true }

    QQC2.SpinBox {
        Kirigami.FormData.label: "Dawn starts at:"
        enabled: page.cfg_FixedStage === ""
        from: 0; to: 23
        value: page.cfg_DawnHour
        textFromValue: function (v) { return v + ":00"; }
        onValueModified: page.cfg_DawnHour = value
    }
    QQC2.SpinBox {
        Kirigami.FormData.label: "Day starts at:"
        enabled: page.cfg_FixedStage === ""
        from: 0; to: 23
        value: page.cfg_DayHour
        textFromValue: function (v) { return v + ":00"; }
        onValueModified: page.cfg_DayHour = value
    }
    QQC2.SpinBox {
        Kirigami.FormData.label: "Dusk starts at:"
        enabled: page.cfg_FixedStage === ""
        from: 0; to: 23
        value: page.cfg_DuskHour
        textFromValue: function (v) { return v + ":00"; }
        onValueModified: page.cfg_DuskHour = value
    }
    QQC2.SpinBox {
        Kirigami.FormData.label: "Night starts at:"
        enabled: page.cfg_FixedStage === ""
        from: 0; to: 23
        value: page.cfg_NightHour
        textFromValue: function (v) { return v + ":00"; }
        onValueModified: page.cfg_NightHour = value
    }
    QQC2.SpinBox {
        Kirigami.FormData.label: "Each change takes:"
        enabled: page.cfg_FixedStage === ""
        from: 1; to: 180
        value: page.cfg_FadeMinutes
        textFromValue: function (v) { return v + " min"; }
        onValueModified: page.cfg_FadeMinutes = value
    }
}
"""


def files(version):
    scenes = ", ".join('{ value: "%s", text: "%s" }' % (s, SCENE_NAMES[s].replace("RBiPlane ", "") if s != "panes" else "Glass panes")
                       for s in SCENES)
    return {
        DYNAMIC + "metadata.json": json.dumps({
            "KPackageStructure": "Plasma/Wallpaper",
            "KPlugin": {
                "Authors": [{"Email": "142403504+Edx-X11@users.noreply.github.com", "Name": "E_DX (Edx-X11)"}],
                "Description": "Fades through dawn, day, dusk and night with the clock.",
                "Icon": "rbiplane",
                "Id": PLUGIN_ID,
                "License": "MIT",
                "Name": "RBiPlane Dynamic",
                "Version": version,
                "Website": "https://github.com/Edx-X11/RBiPlaneDE",
            },
            "X-Plasma-API-Minimum-Version": "6.0",
        }, indent=4, ensure_ascii=False) + "\n",
        DYNAMIC + "contents/config/main.xml": MAIN_XML,
        DYNAMIC + "contents/ui/main.qml": MAIN_QML,
        DYNAMIC + "contents/ui/config.qml": CONFIG_QML % {"scenes": scenes},
    }
