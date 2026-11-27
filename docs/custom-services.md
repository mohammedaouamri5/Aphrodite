# Add a custom service

A service is just a QML file in `services/` with `pragma Singleton`. The
filename becomes the type name: `services/MyWidgetStore.qml` is used as
`MyWidgetStore` after `import qs.services`. There is no registry to edit.

## The fastest path

1. Copy [templates/MyWidgetStore.qml](templates/MyWidgetStore.qml) to
   `services/MyWidgetStore.qml`.
2. Change the class name in `console.log` messages, the `filePath`, and the
   fields in `addItem()`.
3. Use it from any widget or panel:

   ```qml
   import qs.services

   StyledListView {
       model: MyWidgetStore.items
   }

   RippleButton {
       downAction: () => MyWidgetStore.addItem("Hello")
   }
   ```

4. Run `qmllint services/MyWidgetStore.qml`.

That is it. `FileView` creates the JSON file on first run and keeps `items`
in sync with it.

## The singleton skeleton

```qml
pragma Singleton
pragma ComponentBehavior: Bound

import QtQuick
import Quickshell
import Quickshell.Io
import qs.modules.common

Singleton {
    id: root
}
```

Use `Quickshell.Io` for `FileView`, `Process` and `StdioCollector`. Use
`qs.modules.common` for `Directories` and `Appearance`.

## Paths: never hardcode them

Use `Directories` from `modules/common/Directories.qml`:

```qml
Directories.shellConfigPath  // Aphrodite/config.json
Directories.userConfig       // Aphrodite/config-impulse
Directories.userConfig + "/mywidget/items.json"
Directories.state            // XDG state (runtime state)
Directories.cache            // XDG cache (derived data)
```

Aphrodite's root can be moved or overridden with `APHRODITE_ROOT`, so a literal
`~/.config/quickshell/Aphrodite/...` in a service would break that.

## Important QML detail: reassign after mutating arrays/objects

QML bindings do not fire when you push into an existing array. Always reassign:

```qml
items.push(newItem)
root.items = items.slice(0)   // force binding update
store.setText(JSON.stringify(root.items))
```

## Other service patterns to copy

| Need | Example |
|---|---|
| JSON file + defensive parsing | `services/Notes.qml` (handles corrupt JSON) |
| Simple todo list | `services/Todo.qml` |
| Timer / polling | `services/TimerService.qml` (a `Timer` with `repeat: true`) |
| HTTP or command output | `services/Weather.qml` (`Process` + `StdioCollector` + `Timer`) |
| Read generated files from disk | `services/ResourceUsage.qml` (`Process` + `FileView` + `Timer`) |

Typical process pattern:

```qml
Process {
    id: fetcher
    command: ["bash", "-c", "curl -s 'https://example.com/api'"]
    stdout: StdioCollector {
        onStreamFinished: {
            if (text.length === 0) return
            try {
                root.data = JSON.parse(text)
            } catch (error) {
                console.error("[MyService] JSON error:", error.message)
            }
        }
    }
}
```

Typical timer pattern:

```qml
Timer {
    interval: 60000
    running: true
    repeat: true
    triggeredOnStart: true
    onTriggered: root.refresh()
}
```

## If the service writes outside Aphrodite

Add the paths to [outputs-map.md](../outputs-map.md). Prefer keeping user data
in `Directories.userConfig` and runtime state in `Directories.state`.

## Startup hook (only if really needed)

`shell.qml` has a `Component.onCompleted` block that calls `load()` on services
that need to initialize at startup. Add your `MyService.load()` there if your
service cannot initialize itself in `Component.onCompleted`. Most services do
not need this.
