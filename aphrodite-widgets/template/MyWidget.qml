import QtQuick
import QtQuick.Layouts
import qs
import qs.modules.common
import qs.modules.common.widgets
import qs.modules.common.widgets.widgetCanvas
import qs.modules.ii.background.widgets

/*
 * Template background widget.
 * 1. Rename this file to match manifest.entry.
 * 2. Set configEntryName to manifest.key.
 * 3. Put your content in the marked slot below.
 */
AbstractBackgroundWidget {
    id: root

    // REQUIRED: must match manifest.key exactly.
    configEntryName: "myWidget"

    // Sane default size for your widget.
    implicitWidth: 240
    implicitHeight: 140

    WidgetCard {
        anchors.fill: parent
        widget: root

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 16
            spacing: 8

            StyledText {
                Layout.fillWidth: true
                text: root.configEntry?.message ?? "Hello from My Widget"
                font.pixelSize: Appearance.font.pixelSize.large
                font.weight: Font.Medium
                color: Appearance.colors.colOnLayer1
                wrapMode: Text.Wrap
            }

            // ─────────────────────────────────────────────────────────────
            // PUT YOUR WIDGET CONTENT HERE
            //
            // Read config values via:  root.configEntry.<field>
            // Write config values via: root.configEntry.<field> = value
            // Access services with null guards: SomeService?.value ?? fallback
            // Request removal: root.requestDelete()
            //
            // Example:
            // StyledText {
            //     Layout.fillWidth: true
            //     text: Translation.tr("My custom content")
            //     color: Appearance.colors.colSubtext
            //     wrapMode: Text.Wrap
            // }
            // ─────────────────────────────────────────────────────────────

            Item { Layout.fillHeight: true }

            StyledText {
                Layout.fillWidth: true
                text: Translation.tr("Edit aphrodite-widgets/template/ to get started.")
                font.pixelSize: Appearance.font.pixelSize.smaller
                color: Appearance.colors.colSubtext
                wrapMode: Text.Wrap
            }
        }
    }
}
