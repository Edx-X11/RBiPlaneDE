"""RBiPlane login screen: an SDDM theme for Qt 6 (SDDM 0.21 and newer)."""


def metadata(version):
    return (
        "[SddmGreeterTheme]\n"
        "Name=RBiPlane\n"
        "Description=Rose glass login screen for RBiPlaneDE\n"
        "Author=E_DX (Edx-X11)\n"
        "Copyright=(c) 2026 E_DX (Edx-X11)\n"
        "License=MIT\n"
        "Type=sddm-theme\n"
        "Version=%s\n"
        "Website=https://github.com/Edx-X11/RBiPlaneDE\n"
        "Screenshot=preview.png\n"
        "MainScript=Main.qml\n"
        "ConfigFile=theme.conf\n"
        "Theme-Id=rbiplane\n"
        "Theme-API=2.0\n"
        "QtVersion=6\n"
    ) % version


def theme_conf(p):
    c = p.c
    return (
        "[General]\n"
        "# The picture behind the login card. Any image works; a path is relative to this folder.\n"
        "background=background.jpg\n"
        "# 24h or 12h\n"
        "clock=24h\n"
        "accent=%s\n"
        "text=%s\n"
        "glass=%s\n"
    ) % (c["accent"], c["text"], c["surface"])


MAIN_QML = r"""// RBiPlane login screen for SDDM (Qt 6). Made by tools/build.py in
// https://github.com/Edx-X11/RBiPlaneDE (MIT).
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Effects

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "%(frame)s"

    readonly property color accent: config.stringValue("accent") || "%(accent)s"
    readonly property color text: config.stringValue("text") || "%(text)s"
    readonly property color glass: config.stringValue("glass") || "%(surface)s"
    readonly property color faint: "%(faint)s"
    readonly property color danger: "%(red)s"
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string failure: ""

    LayoutMirroring.enabled: Qt.locale().textDirection === Qt.RightToLeft
    LayoutMirroring.childrenInherit: true

    Connections {
        target: sddm
        function onLoginFailed() {
            root.failure = "That password didn't work. Try again.";
            password.text = "";
            password.forceActiveFocus();
            shake.restart();
        }
        function onLoginSucceeded() {
            root.failure = "";
        }
    }

    Image {
        id: wallpaper
        anchors.fill: parent
        source: config.stringValue("background") || "background.jpg"
        fillMode: Image.PreserveAspectCrop
        asynchronous: false
        smooth: true
    }

    // the clock
    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height * 0.12
        spacing: 4
        Text {
            id: time
            anchors.horizontalCenter: parent.horizontalCenter
            color: root.text
            font.pixelSize: Math.round(root.height / 11)
            font.weight: Font.Light
            text: Qt.formatTime(new Date(), config.stringValue("clock") === "12h" ? "h:mm AP" : "HH:mm")
        }
        Text {
            id: date
            anchors.horizontalCenter: parent.horizontalCenter
            color: root.text
            opacity: 0.85
            font.pixelSize: Math.round(root.height / 48)
            text: Qt.formatDate(new Date(), "dddd d MMMM")
        }
        Timer {
            interval: 1000; running: true; repeat: true
            onTriggered: {
                time.text = Qt.formatTime(new Date(), config.stringValue("clock") === "12h" ? "h:mm AP" : "HH:mm");
                date.text = Qt.formatDate(new Date(), "dddd d MMMM");
            }
        }
    }

    // the glass card: the wallpaper behind it, blurred, then a rose tint
    Item {
        id: card
        width: 400
        height: 360
        anchors.centerIn: parent
        anchors.verticalCenterOffset: root.height * 0.06

        ShaderEffectSource {
            id: behind
            anchors.fill: parent
            sourceItem: wallpaper
            sourceRect: Qt.rect(card.x, card.y, card.width, card.height)
            visible: false
        }
        Rectangle {
            id: cardShape
            anchors.fill: parent
            radius: 18
            visible: false
            layer.enabled: true
        }
        MultiEffect {
            anchors.fill: parent
            source: behind
            blurEnabled: true
            blur: 1.0
            blurMax: 48
            saturation: 0.4
            maskEnabled: true
            maskSource: cardShape
        }
        Rectangle {
            anchors.fill: parent
            radius: 18
            color: Qt.rgba(root.glass.r, root.glass.g, root.glass.b, 0.62)
            border.color: Qt.rgba(1, 1, 1, 0.14)
            border.width: 1
        }

        transform: Translate { id: shakeX }
        SequentialAnimation {
            id: shake
            NumberAnimation { target: shakeX; property: "x"; to: -12; duration: 50 }
            NumberAnimation { target: shakeX; property: "x"; to: 12; duration: 80 }
            NumberAnimation { target: shakeX; property: "x"; to: -8; duration: 80 }
            NumberAnimation { target: shakeX; property: "x"; to: 0; duration: 60 }
        }

        Column {
            anchors.fill: parent
            anchors.margins: 32
            spacing: 14

            // avatar: the user's picture, or their first letter
            Rectangle {
                id: avatar
                width: 84; height: 84; radius: 42
                anchors.horizontalCenter: parent.horizontalCenter
                color: root.accent
                property string icon: user.currentIndex >= 0 ? userModel.data(userModel.index(user.currentIndex, 0), Qt.UserRole + 4) || "" : ""
                Text {
                    anchors.centerIn: parent
                    visible: face.status !== Image.Ready
                    text: user.currentText.length > 0 ? user.currentText.charAt(0).toUpperCase() : "?"
                    color: "%(onAccent)s"
                    font.pixelSize: 36
                }
                Image {
                    id: face
                    anchors.fill: parent
                    source: avatar.icon
                    fillMode: Image.PreserveAspectCrop
                    visible: false
                }
                MultiEffect {
                    anchors.fill: parent
                    source: face
                    visible: face.status === Image.Ready
                    maskEnabled: true
                    maskSource: avatarMask
                }
                Rectangle { id: avatarMask; anchors.fill: parent; radius: 42; visible: false; layer.enabled: true }
            }

            ComboBox {
                id: user
                width: parent.width
                height: 40
                model: userModel
                textRole: "name"
                currentIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
                font.pixelSize: 16
                contentItem: Text {
                    leftPadding: 12
                    text: user.displayText
                    color: root.text
                    font: user.font
                    verticalAlignment: Text.AlignVCenter
                    horizontalAlignment: Text.AlignHCenter
                }
                background: Rectangle { radius: 10; color: Qt.rgba(1, 1, 1, 0.06); border.color: Qt.rgba(1, 1, 1, 0.10) }
                KeyNavigation.tab: password
            }

            TextField {
                id: password
                width: parent.width
                height: 44
                echoMode: TextInput.Password
                placeholderText: "Password"
                placeholderTextColor: root.faint
                color: root.text
                font.pixelSize: 16
                focus: true
                horizontalAlignment: TextInput.AlignHCenter
                background: Rectangle {
                    radius: 10
                    color: Qt.rgba(0, 0, 0, 0.18)
                    border.color: password.activeFocus ? root.accent : Qt.rgba(1, 1, 1, 0.12)
                    border.width: password.activeFocus ? 2 : 1
                }
                Keys.onReturnPressed: root.login()
                Keys.onEnterPressed: root.login()
                KeyNavigation.tab: loginButton
            }

            Button {
                id: loginButton
                width: parent.width
                height: 42
                text: "Sign in"
                font.pixelSize: 16
                contentItem: Text { text: loginButton.text; color: "%(onAccent)s"; font: loginButton.font; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                background: Rectangle { radius: 10; color: loginButton.down ? Qt.darker(root.accent, 1.2) : (loginButton.hovered ? Qt.lighter(root.accent, 1.08) : root.accent) }
                onClicked: root.login()
            }

            Text {
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.Wrap
                color: root.failure ? root.danger : "%(warning)s"
                font.pixelSize: 13
                text: root.failure ? root.failure : (keyboard.capsLock ? "Caps Lock is on" : "")
            }
        }
    }

    // session picker, bottom left
    ComboBox {
        id: session
        anchors.left: parent.left
        anchors.bottom: parent.bottom
        anchors.margins: 24
        width: 240
        height: 36
        model: sessionModel
        textRole: "name"
        currentIndex: root.sessionIndex
        onActivated: root.sessionIndex = currentIndex
        font.pixelSize: 14
        contentItem: Text { leftPadding: 12; text: session.displayText; color: root.text; font: session.font; verticalAlignment: Text.AlignVCenter }
        background: Rectangle { radius: 10; color: Qt.rgba(root.glass.r, root.glass.g, root.glass.b, 0.55); border.color: Qt.rgba(1, 1, 1, 0.12) }
    }

    // power buttons, bottom right
    Row {
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 24
        spacing: 10
        Repeater {
            model: [
                { label: "Sleep", act: "suspend", ok: sddm.canSuspend },
                { label: "Restart", act: "reboot", ok: sddm.canReboot },
                { label: "Shut down", act: "poweroff", ok: sddm.canPowerOff }
            ]
            delegate: Button {
                required property var modelData
                visible: modelData.ok
                height: 36
                text: modelData.label
                font.pixelSize: 14
                contentItem: Text { text: parent.text; color: root.text; font: parent.font; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; leftPadding: 10; rightPadding: 10 }
                background: Rectangle { radius: 10; color: parent.hovered ? Qt.rgba(1, 1, 1, 0.14) : Qt.rgba(root.glass.r, root.glass.g, root.glass.b, 0.55); border.color: Qt.rgba(1, 1, 1, 0.12) }
                onClicked: {
                    if (modelData.act === "suspend") sddm.suspend();
                    else if (modelData.act === "reboot") sddm.reboot();
                    else sddm.powerOff();
                }
            }
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 30
        color: root.faint
        font.pixelSize: 13
        text: sddm.hostName
    }

    function login() {
        root.failure = "";
        sddm.login(user.currentText, password.text, root.sessionIndex);
    }

    Component.onCompleted: password.forceActiveFocus()
}
"""


def files(p, version):
    c = p.c
    base = "sddm/rbiplane/"
    return {
        base + "metadata.desktop": metadata(version),
        base + "theme.conf": theme_conf(p),
        base + "Main.qml": MAIN_QML % {
            "frame": c["frame"], "accent": c["accent"], "text": c["text"], "surface": c["surface"],
            "faint": c["textFaint"], "red": c["red"], "onAccent": c["frame"], "warning": c["warning"]},
    }
