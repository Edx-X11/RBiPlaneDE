// Settings page for the RBiPlane Dynamic wallpaper (RBiPlaneDE, MIT).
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
        model: [{ value: "panes", text: "Glass panes" }, { value: "petals", text: "Petals" }, { value: "contours", text: "Contours" }, { value: "ribbons", text: "Ribbons" }, { value: "rain", text: "Rain" }]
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
