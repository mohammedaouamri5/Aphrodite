import QtQuick
import QtQuick.Layouts
import Quickshell
import qs
import qs.services
import qs.modules.common
import qs.modules.common.functions
import qs.modules.common.widgets

ContentPage {
    id: page
    forceWidth: true
    bottomContentPadding: 20

    property string search: ""

    function filteredShortcuts() {
        const query = page.search.trim().toLowerCase()
        return HyprShortcuts.shortcuts
            .map((entry, index) => Object.assign({ modelIndex: index }, entry))
            .filter(entry => {
                if (query.length === 0) return true
                return [entry.section, entry.description, entry.key, entry.originalKey]
                    .join(" ")
                    .toLowerCase()
                    .includes(query)
            })
    }

    ColumnLayout {
        id: mainLayout
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 20

        NoticeBox {
            Layout.fillWidth: true
            materialIcon: "link"
            text: Translation.tr("Shortcuts are edited inside Aphrodite. Apply writes only to Aphrodite/hypr/custom/keybinds.lua. Link the whole Aphrodite/hypr directory as ~/.config/hypr to make Hyprland use it.")
                + "\n\n" + HyprShortcuts.generatedPath

            RippleButtonWithIcon {
                materialIcon: "refresh"
                mainText: Translation.tr("Refresh")
                onClicked: HyprShortcuts.refresh()
                colBackground: ColorUtils.transparentize(Appearance.colors.colPrimaryContainer)
                colBackgroundHover: Appearance.colors.colPrimaryContainerHover
                colRipple: Appearance.colors.colPrimaryContainerActive
            }

            RippleButtonWithIcon {
                materialIcon: "content_copy"
                mainText: Translation.tr("Copy link command")
                onClicked: Quickshell.clipboardText = `ROOT="$HOME/.config/quickshell/Aphrodite"
if [ -e "$HOME/.config/hypr" ] && [ ! -L "$HOME/.config/hypr" ]; then
    mv "$HOME/.config/hypr" "$HOME/.config/hypr.backup.$(date +%s)"
fi
ln -sfnT "$ROOT/hypr" "$HOME/.config/hypr"`
                colBackground: ColorUtils.transparentize(Appearance.colors.colPrimaryContainer)
                colBackgroundHover: Appearance.colors.colPrimaryContainerHover
                colRipple: Appearance.colors.colPrimaryContainerActive
            }
        }

        NoticeBox {
            Layout.fillWidth: true
            visible: HyprShortcuts.statusMessage !== ""
            text: HyprShortcuts.statusMessage
        }

        ContentSection {
            icon: "keyboard"
            shape: MaterialShape.Shape.Cookie4Sided
            title: Translation.tr("Shortcuts")

            GroupedList {
                ConfigTextArea {
                    Layout.fillWidth: true
                    buttonIcon: "search"
                    text: Translation.tr("Search shortcuts")
                    placeholderText: Translation.tr("Section, description or key")
                    value: page.search
                    confirmButtonVisible: true
                    onConfirmClicked: page.search = textArea.text
                }

                ConfigSwitch {
                    Layout.fillWidth: true
                    buttonIcon: "auto_fix_high"
                    text: Translation.tr("Reload Hyprland after apply")
                    checked: HyprShortcuts.autoReload
                    onCheckedChanged: HyprShortcuts.autoReload = checked
                }

                ConfigRow {
                    Layout.fillWidth: true

                    RippleButtonWithIcon {
                        Layout.fillWidth: true
                        materialIcon: "save"
                        mainText: Translation.tr("Apply & reload")
                        enabled: !HyprShortcuts.busy
                        onClicked: HyprShortcuts.apply()
                        colBackground: ColorUtils.transparentize(Appearance.colors.colPrimaryContainer)
                        colBackgroundHover: Appearance.colors.colPrimaryContainerHover
                        colRipple: Appearance.colors.colPrimaryContainerActive
                    }

                    RippleButtonWithIcon {
                        Layout.fillWidth: true
                        materialIcon: "restart_alt"
                        mainText: Translation.tr("Reload Hyprland")
                        onClicked: HyprShortcuts.reloadHyprland()
                    }

                    RippleButtonWithIcon {
                        Layout.fillWidth: true
                        materialIcon: "add"
                        mainText: Translation.tr("Add custom shortcut")
                        onClicked: HyprShortcuts.addCustom()
                    }
                }
            }
        }

        Repeater {
            model: page.filteredShortcuts()

            delegate: ContentSection {
                id: shortcutSection
                required property var modelData
                readonly property int realIndex: modelData.modelIndex
                readonly property bool changed: modelData.key !== modelData.originalKey || modelData.enabled === false

                Layout.fillWidth: true
                icon: modelData.custom ? "add_circle" : "keyboard"
                shape: MaterialShape.Shape.Cookie4Sided
                title: `${modelData.section} · ${modelData.description}`

                GroupedList {
                    ConfigSwitch {
                        Layout.fillWidth: true
                        buttonIcon: "power_settings_new"
                        text: Translation.tr("Enabled")
                        checked: shortcutSection.modelData.enabled ?? true
                        onCheckedChanged: HyprShortcuts.setEnabled(shortcutSection.realIndex, checked)
                    }

                    ConfigTextArea {
                        Layout.fillWidth: true
                        buttonIcon: "keyboard_key"
                        text: Translation.tr("Key")
                        description: modelData.originalKey
                        value: modelData.key
                        confirmButtonVisible: true
                        onConfirmClicked: {
                            const next = textArea.text.trim()
                            if (next !== modelData.key) HyprShortcuts.update(shortcutSection.realIndex, { key: next })
                        }
                    }

                    ConfigTextArea {
                        Layout.fillWidth: true
                        visible: modelData.custom === true
                        buttonIcon: "code"
                        text: Translation.tr("Lua bind")
                        description: Translation.tr("Full hl.bind(...) call. Only for custom shortcuts.")
                        value: modelData.rawBind
                        multiline: true
                        fieldWidth: 420
                        fieldHeight: 80
                        confirmButtonVisible: true
                        onConfirmClicked: HyprShortcuts.update(shortcutSection.realIndex, { rawBind: textArea.text })
                    }

                    ConfigRow {
                        Layout.fillWidth: true
                        visible: shortcutSection.changed || modelData.custom === true

                        RippleButtonWithIcon {
                            Layout.fillWidth: true
                            materialIcon: "restart_alt"
                            mainText: Translation.tr("Reset key")
                            visible: !modelData.custom
                            onClicked: HyprShortcuts.reset(shortcutSection.realIndex)
                        }

                        RippleButtonWithIcon {
                            Layout.fillWidth: true
                            materialIcon: "delete"
                            mainText: Translation.tr("Remove")
                            visible: modelData.custom === true
                            onClicked: HyprShortcuts.remove(shortcutSection.realIndex)
                        }
                    }
                }
            }
        }
    }
}
