pragma Singleton
pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import Quickshell.Io
import qs.modules.common

/**
 * Editable Hyprland shortcut model for Settings → Shortcuts.
 *
 * Only writes inside Aphrodite:
 *   config-impulse/hypr/shortcuts.json   (editable model)
 *   hypr/custom/keybinds.lua             (generated Hyprland override)
 * The user decides where to symlink the generated file.
 */
Singleton {
    id: root

    readonly property string modelPath: `${Directories.userConfig}/hypr/shortcuts.json`
    readonly property string generatedPath: `${Directories.shellConfig}/hypr/custom/keybinds.lua`
    readonly property string scriptPath: `${Directories.scriptPath}/hyprland/shortcuts.py`

    property var shortcuts: []
    property bool ready: false
    property bool busy: false
    property bool autoReload: true
    property string statusMessage: ""

    Component.onCompleted: {
        Quickshell.execDetached(["mkdir", "-p", `${Directories.userConfig}/hypr`])
        root.refresh()
    }

    function refresh() {
        statusMessage = Translation.tr("Refreshing shortcut list...")
        initProc.running = true
    }

    function save() {
        modelFile.setText(JSON.stringify({ version: 1, shortcuts: root.shortcuts }, null, 2))
    }

    function update(index, changes) {
        if (index < 0 || index >= root.shortcuts.length) return
        const next = root.shortcuts.slice(0)
        next[index] = Object.assign({}, next[index], changes)
        root.shortcuts = next
        root.save()
    }

    function setEnabled(index, enabled) {
        root.update(index, { enabled: enabled })
    }

    function reset(index) {
        if (index < 0 || index >= root.shortcuts.length) return
        const entry = root.shortcuts[index]
        root.update(index, { key: entry.originalKey ?? entry.key, enabled: true })
    }

    function addCustom() {
        const key = "SUPER + SHIFT + Y"
        const description = "My custom shortcut"
        const raw = `hl.bind("${key}", hl.dsp.exec_cmd("notify-send 'Hello from Aphrodite'"), { description = "${description}" })`
        const next = root.shortcuts.slice(0)
        next.push({
            id: `custom-${Date.now()}`,
            source: "hypr/custom/keybinds.lua",
            section: "Custom",
            description: description,
            originalDescription: description,
            key: key,
            originalKey: key,
            rawBind: raw,
            custom: true,
            enabled: true
        })
        root.shortcuts = next
        root.save()
    }

    function remove(index) {
        if (index < 0 || index >= root.shortcuts.length) return
        const entry = root.shortcuts[index]
        if (entry?.custom) {
            const next = root.shortcuts.slice(0)
            next.splice(index, 1)
            root.shortcuts = next
            root.save()
        } else {
            root.setEnabled(index, false)
        }
    }

    function apply() {
        root.save()
        applyDelayTimer.restart()
    }

    function reloadHyprland() {
        reloadProc.running = true
    }

    Timer {
        id: applyDelayTimer
        interval: 200
        repeat: false
        onTriggered: applyProc.running = true
    }

    FileView {
        id: modelFile
        path: root.modelPath
        watchChanges: true

        onLoaded: {
            try {
                const parsed = JSON.parse(modelFile.text())
                const list = Array.isArray(parsed.shortcuts) ? parsed.shortcuts : []
                // Keep raw model indices aligned with the visible list.
                root.shortcuts = list
                root.ready = true
            } catch (error) {
                console.error("[HyprShortcuts] Could not parse model:", error)
                root.statusMessage = Translation.tr("Shortcut model is invalid. Use Refresh to rebuild it.")
            }
        }

        onLoadFailed: error => {
            if (error === FileViewError.FileNotFound) {
                root.refresh()
            } else {
                console.error("[HyprShortcuts] Load failed:", error)
            }
        }
    }

    Process {
        id: initProc
        command: ["python3", root.scriptPath, "--init"]

        onRunningChanged: root.busy = running

        stdout: StdioCollector {
            onStreamFinished: {
                if (text.trim().length > 0) root.statusMessage = text.trim()
            }
        }

        onExited: {
            if (exitCode === 0) {
                modelFile.reload()
                root.statusMessage = Translation.tr("Shortcut list refreshed.")
            } else {
                root.statusMessage = Translation.tr("Could not refresh shortcuts. See the shell log.")
            }
        }
    }

    Process {
        id: applyProc
        command: ["python3", root.scriptPath, "--generate"]

        onRunningChanged: root.busy = running

        stdout: StdioCollector {
            onStreamFinished: {
                if (text.trim().length > 0) root.statusMessage = text.trim()
            }
        }

        onExited: {
            if (exitCode === 0) {
                root.statusMessage = Translation.tr("Shortcuts written inside Aphrodite.")
                if (root.autoReload) reloadProc.running = true
            } else {
                root.statusMessage = Translation.tr("Could not write shortcuts. See the shell log.")
            }
        }
    }

    Process {
        id: reloadProc
        command: ["hyprctl", "reload"]
    }
}
