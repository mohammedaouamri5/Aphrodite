pragma Singleton

import QtQuick
import Quickshell
import Quickshell.Io
import qs.modules.common

Singleton {
    id: root

    // Generated source of truth: modules/ii/background/widgets/registry.json
    // (regenerated from per-widget manifests by scripts/widgets.sh)
    property var catalog: []

    readonly property var hidden: Array.from(Config.options.background.widgets.menuHidden ?? [])
    readonly property var menuItems: catalog.filter(w => w.showInMenu !== false && !hidden.includes(w.key))
    readonly property int enabledCount: catalog.filter(w => isEnabled(w.key)).length

    function isEnabled(key) {
        const w = Config.options.background.widgets[key];
        return w?.enable ?? false;
    }

    function setEnabled(key, value) {
        const w = Config.options.background.widgets[key];
        if (w) w.enable = value;
    }

    function isStarred(key) {
        return !hidden.includes(key);
    }

    function setStarred(key, starred) {
        const next = hidden.filter(k => k !== key);
        if (!starred) next.push(key);
        Config.options.background.widgets.menuHidden = next;
    }

    function toggleStar(key) {
        setStarred(key, !isStarred(key));
    }

    function reload() {
        registryFile.reload();
    }

    Component.onCompleted: reload()

    FileView {
        id: registryFile
        path: Directories.shellConfig + "/modules/ii/background/widgets/registry.json"
        watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            try {
                const data = JSON.parse(registryFile.text());
                const widgets = Array.isArray(data?.widgets) ? data.widgets : [];
                root.catalog = widgets.map(w => ({
                    key: w.key,
                    icon: w.icon ?? "widgets",
                    name: Translation.tr(w.name ?? w.key),
                    showInMenu: w.showInMenu !== false,
                    builtIn: !!w.builtIn
                }));
            } catch (e) {
                console.warn("[DesktopWidgets] Failed to read widget registry:", e);
            }
        }
        onLoadFailed: (error) => {
            console.warn("[DesktopWidgets] Failed to load widget registry:", error);
        }
    }
}
