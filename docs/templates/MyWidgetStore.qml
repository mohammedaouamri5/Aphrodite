// Copy to: services/MyWidgetStore.qml
// Then use `import qs.services` and call MyWidgetStore.addItem("...").
pragma Singleton
pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import Quickshell.Io
import qs.modules.common

/**
 * Small JSON-backed singleton service.
 * Uses Directories.* instead of hardcoding a state path.
 */
Singleton {
    id: root

    property var filePath: Directories.userConfig + "/mywidget/items.json"
    property var items: []

    function addItem(text) {
        const item = {
            id: Date.now().toString(),
            text: text ?? "",
            createdAt: Date.now()
        }
        items.push(item)
        root.items = items.slice(0) // reassign so bindings update
        store.setText(JSON.stringify(root.items))
        return item.id
    }

    function removeItem(id) {
        const idx = items.findIndex(item => item.id === id)
        if (idx < 0) return
        items.splice(idx, 1)
        root.items = items.slice(0)
        store.setText(JSON.stringify(root.items))
    }

    function refresh() {
        store.reload()
    }

    Component.onCompleted: refresh()

    FileView {
        id: store
        path: Qt.resolvedUrl(root.filePath)

        onLoaded: {
            try {
                const parsed = JSON.parse(store.text())
                root.items = Array.isArray(parsed) ? parsed : []
            } catch (error) {
                console.log("[MyWidgetStore] Corrupt file, resetting:", error)
                root.items = []
                store.setText(JSON.stringify(root.items))
            }
        }

        onLoadFailed: error => {
            if (error === FileViewError.FileNotFound) {
                root.items = []
                store.setText(JSON.stringify(root.items))
            } else {
                console.log("[MyWidgetStore] Load failed:", error)
            }
        }
    }
}
