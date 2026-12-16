// RBiPlane Dynamic wallpaper: fades through dawn, day, dusk and night.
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
