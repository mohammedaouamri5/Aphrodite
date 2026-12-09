# Aphrodite Widgets (background widgets)

This folder is a **self-contained starter kit** for making Aphrodite background (desktop) widgets. You can copy it out and work in it, and later move it to its own git repo.

A widget is a small QML component that sits on the wallpaper (background layer). Aphrodite loads it through a manifest-driven registry.

## Quick start

```bash
# 1. Copy the template to a new folder (inside this repo, or anywhere)
cp -r aphrodite-widgets/template aphrodite-widgets/my-weather-plus
cd aphrodite-widgets/my-weather-plus

# 2. Edit the manifest and the QML
$EDITOR manifest.json
$EDITOR MyWidget.qml        # rename it to match manifest.entry

# 3. Verify (catches contract/manifest problems before install)
make -C /path/to/Aphrodite verify WIDGET=/absolute/path/to/aphrodite-widgets/my-weather-plus
# or: ./scripts/widgets.sh verify-compatibility /absolute/path/to/aphrodite-widgets/my-weather-plus

# 4. Install (registers the widget and regenerates the registry/touchpoints)
make -C /path/to/Aphrodite install WIDGET=/absolute/path/to/aphrodite-widgets/my-weather-plus

# 5. Reload the shell
#    killall qs quickshell; qs -c Aphrodite &
# Then enable it in Settings > Background > Widgets.
```

> `make install` / `scripts/widgets.sh add` is the only supported way to register a widget. Do **not** hand-edit the generated registry/touchpoints (see “Generated files”).

## Folder / instance layout

Each widget is one folder containing at minimum:

```
my-widget/
  manifest.json      # single source of truth (metadata + config defaults)
  MyWidget.qml       # entry component (name matches manifest.entry)
  README.md          # optional, recommended
  assets/            # optional, self-contained assets
  helper/            # optional helper binary/source (build output not committed)
```

`aphrodite-widgets/template/` is a copyable instance. Start by copying it.

## The manifest (`manifest.json`) — single source of truth

The per-widget `manifest.json` is authoritative. `scripts/widgets.sh` generates `registry.json` and the marked generated blocks in `modules/common/Config.qml`, `modules/ii/background/WidgetsLoader.qml`, and `config.json` from manifests. **Nobody edits those generated regions by hand.**

Required fields (see `manifest.schema.json`):

| Field | Type | Notes |
|---|---|---|
| `key` | string | Unique camelCase config key (e.g. `myWeatherPlus`). Must match `configEntryName` in QML. |
| `name` | string | Human name shown in Settings. |
| `icon` | string | Material Symbols name (e.g. `partly_cloudy_day`). |
| `version` | string | Semver-ish widget version. |
| `author` | string | Author/owner. |
| `description` | string | One-line description. |
| `minShellVersion` | string | Minimum Aphrodite shell version this widget expects. |
| `entry` | string | QML entry file, relative to the widget folder (e.g. `MyWidget.qml`). |
| `builtIn` | bool | `true` for widgets shipped in this repo, `false` for external ones. |
| `config` | object | Config schema/defaults (see below). |
| `helper` | object\|null | Optional helper binary declaration. |

Optional: `category` (string), `showInMenu` (bool, default true).

### Config schema (`config`)

Each property declares a type and default. The generator emits typed QML properties into `Config.qml` and default values into `config.json`.

Supported types: `bool`, `string`, `int`, `real`, `list<string>`, `list<var>`, `object` (with nested `properties`).

Every background widget config **must** include at least:
`enable` (bool), `placementStrategy` (string), `x` (real), `y` (real), `z` (real).

Example:
```json
"config": {
  "enable":            { "type": "bool",   "default": false },
  "placementStrategy": { "type": "string", "default": "free" },
  "x":                 { "type": "real",   "default": 400 },
  "y":                 { "type": "real",   "default": 100 },
  "z":                 { "type": "real",   "default": 0 },
  "myOption":          { "type": "string", "default": "hello" }
}
```

### Helper (optional)

```json
"helper": { "name": "my-helper", "path": "helper/my-helper", "build": "make -C helper" }
```

- `path` is relative to the widget folder and points to the executable.
- `build` is an optional build command (run from the widget folder).
- `verify-compatibility` checks that the declared helper exists and is executable.
- Do **not** commit built helper binaries; commit source and the build command.

## Widget contract (QML)

Your entry component must:

1. Import the background widget base: `import qs.modules.ii.background.widgets`
2. Extend `AbstractBackgroundWidget`.
3. Set `configEntryName: "<key>"` (must equal `manifest.key`).
4. Provide a sane size (`implicitWidth`/`implicitHeight`).
5. Read/write its settings via `root.configEntry.<field>` (backed by `Config.options.background.widgets.<key>`).
6. Use `WidgetCard` for the standard card chrome (recommended).

Minimal shape (see `template/MyWidget.qml`):

```qml
import QtQuick
import QtQuick.Layouts
import qs.modules.common
import qs.modules.common.widgets
import qs.modules.common.widgets.widgetCanvas
import qs.modules.ii.background.widgets

AbstractBackgroundWidget {
    id: root
    configEntryName: "myWidget"   // == manifest.key
    implicitWidth: 220
    implicitHeight: 140

    WidgetCard {
        anchors.fill: parent
        widget: root
        // ... your content ...
    }
}
```

`AbstractBackgroundWidget` gives you: placement (x/y/z, `placementStrategy` free/leastBusy/mostBusy), dragging/commit, lock-screen visibility, wallpaper color sampling (`colText`/`dominantColor`), `requestDelete()`, and `restoreXYBinding()`.

## Do / Don’t (concrete, checkable)

### Do
- **Do** keep one widget per folder with a valid `manifest.json` (`verify-compatibility` must pass).
- **Do** set `configEntryName` to the exact manifest `key` (string-literal match).
- **Do** declare every config field you read in `manifest.config`, with a default of the correct type.
- **Do** keep the widget self-contained: assets inside the folder, referenced relatively.
- **Do** null-guard every service/object access (e.g. `SomeService?.value ?? fallback`) so the widget survives a missing service.
- **Do** handle missing/empty data gracefully (show a placeholder, not an error).
- **Do** keep work light on the UI thread; use async/service patterns for heavy work.
- **Do** run `scripts/widgets.sh verify-compatibility <path>` before installing.

### Don’t
- **Don’t** hardcode absolute user paths or machine-specific state (no `/home/...`, no hardcoded usernames). Use config, services, or relative paths.
- **Don’t** run `Process` / commands at load time (no `running: true` on Component completion without a user/config gate). Trigger work explicitly.
- **Don’t** edit core Aphrodite files or generated blocks by hand — the installer/scripts own the registry touchpoints.
- **Don’t** duplicate an existing `key`, and don’t rename `configEntryName` away from the manifest key.
- **Don’t** assume a service exists; never access a nullable service without a guard.
- **Don’t** ship secrets/tokens or built binaries in the widget folder.
- **Don’t** block the UI thread with synchronous heavy computation.

(These are the rules `verify-compatibility` enforces where mechanically possible; the rest are review rules.)

## Integration (install / update / remove)

**Install (register):**
```bash
make install WIDGET=/path/to/my-widget
# or: scripts/widgets.sh add /path/to/my-widget
```
This copies the widget into `aphrodite-widgets/installed/<key>/`, (re)generates the registry and the generated blocks, and keeps any existing `config.json` values for that key.

**Update:** re-run `make install WIDGET=/path/to/my-widget` with the new version. The folder is overwritten; existing config values for the key are preserved.

**Remove (unregister):**
```bash
make remove WIDGET=<key>          # removes registration + generated entries; keeps the installed folder
make remove WIDGET=<key> PURGE=1  # also deletes the installed folder
# or: scripts/widgets.sh remove <key> [--dry-run] [--purge] [--force]
```
Built-in widgets are refused unless `--force`.

**Verify only:**
```bash
make verify WIDGET=/path/to/my-widget
# or: scripts/widgets.sh verify-compatibility /path/to/my-widget
scripts/widgets.sh list
```

After install/remove, reload the shell: `killall qs quickshell; qs -c Aphrodite &`

## Generated files (do not hand-edit)

`scripts/widgets.sh` owns these generated regions (marked `BEGIN/END GENERATED ...`):
- `modules/ii/background/widgets/registry.json`
- `modules/common/Config.qml` (background widget config schema block)
- `modules/ii/background/WidgetsLoader.qml` (imports/model/switch/components)
- the per-key entries under `background.widgets` in `config.json` (values preserved on update)

Edit `manifest.json` + your QML, then re-run `add`/`install`.

## Standalone repo note

This folder is designed to be self-contained. You can copy it to a new location and `git init` to publish it as its own repo later. The only external contract is the Aphrodite widget API documented above (and the `scripts/widgets.sh` installer that lives in the Aphrodite repo).
