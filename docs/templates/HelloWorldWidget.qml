// Copy to: modules/ii/background/widgets/helloworld/HelloWorldWidget.qml
// A minimal desktop widget. Drag to move, right-click -> Widgets to toggle.
import QtQuick
import QtQuick.Layouts
import qs
import qs.services
import qs.modules.common
import qs.modules.common.functions
import qs.modules.common.widgets
import qs.modules.common.widgets.widgetCanvas
import qs.modules.ii.background.widgets

AbstractBackgroundWidget {
    id: root
    configEntryName: "helloWorld" // must match the Config.qml key
    hoverEnabled: true
    implicitWidth: 240
    implicitHeight: 80

    // Optional: pick up text color that contrasts with the wallpaper.
    needsColText: true

    Rectangle {
        anchors.fill: parent
        radius: Appearance.rounding.normal
        color: Appearance.colors.colLayer1
        opacity: 0.9
        border.width: 1
        border.color: Appearance.colors.colOutlineVariant

        ColumnLayout {
            anchors.centerIn: parent
            spacing: 6

            StyledText {
                Layout.alignment: Qt.AlignHCenter
                text: root.configEntry.message
                color: root.colText
                font.pixelSize: Appearance.font.pixelSize.larger
            }

            StyledText {
                Layout.alignment: Qt.AlignHCenter
                text: Translation.tr("Drag me anywhere")
                color: root.colText
                opacity: 0.7
                font.pixelSize: Appearance.font.pixelSize.small
            }
        }
    }
}
