// RBiPlaneDE splash screen, shown while Plasma starts. Made by tools/build.py (MIT).
import QtQuick

Rectangle {
    id: root
    // ksplash sets stage from 1 to 6 as Plasma starts
    property int stage
    gradient: Gradient {
        GradientStop { position: 0.0; color: "#0f080c" }
        GradientStop { position: 1.0; color: "#24131b" }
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
                color: "#fff4f6"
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
                color: "#331a26"

                Rectangle {
                    height: parent.height
                    radius: 2
                    width: parent.width * Math.max(0, Math.min(root.stage, 6)) / 6
                    color: "#e7a3ad"
                    Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
                }
            }
        }

        Text {
            anchors.bottom: parent.bottom
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottomMargin: 28
            text: "RBIndustries"
            color: "#9e8c99"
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
