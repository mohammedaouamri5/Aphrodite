// Copy to: modules/ii/settings/pages/HelloWorldConfig.qml
// Then register it in services/SettingsPages.qml (see docs/settings-pages.md).
import QtQuick
import QtQuick.Layouts
import qs
import qs.services
import qs.modules.common
import qs.modules.common.widgets

ContentPage {
    id: page
    forceWidth: true

    ColumnLayout {
        Layout.fillWidth: true
        spacing: 20

        ContentSection {
            icon: "waving_hand"
            shape: MaterialShape.Shape.Cookie4Sided
            title: Translation.tr("Hello World")

            GroupedList {
                ConfigSwitch {
                    Layout.fillWidth: true
                    buttonIcon: "check"
                    text: Translation.tr("Enable")
                    checked: Config.options.background.widgets.helloWorld.enable
                    onCheckedChanged: Config.options.background.widgets.helloWorld.enable = checked
                }

                ConfigTextArea {
                    Layout.fillWidth: true
                    buttonIcon: "edit_note"
                    text: Translation.tr("Message")
                    value: Config.options.background.widgets.helloWorld.message
                    onValueChanged: Config.options.background.widgets.helloWorld.message = value
                }
            }
        }
    }
}
