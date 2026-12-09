# Background widgets quick start (manifest + generator)

Aphrodite background widgets are manifest-driven. The per-widget `manifest.json` is the single source of truth; `scripts/widgets.sh` generates the registry and the marked generated blocks in `Config.qml`, `WidgetsLoader.qml`, and `config.json`. Do **not** hand-edit those generated regions.

Canonical reference: [`aphrodite-widgets/README.md`](../aphrodite-widgets/README.md) (contract, do/don't rules, schema).

## Create a widget

```bash
# 1) Copy the template
cp -r aphrodite-widgets/template /tmp/my-widget
cd /tmp/my-widget

# 2) Edit manifest.json (key/name/icon/entry/config defaults) and rename/edit the QML
$EDITOR manifest.json
$EDITOR MyWidget.qml

# 3) Verify the contract
cd /path/to/Aphrodite
make verify WIDGET=/tmp/my-widget

# 4) Install (register + generate)
make install WIDGET=/tmp/my-widget

# 5) Reload the shell
killall qs quickshell; qs -c Aphrodite &
```

Then enable the widget in **Settings > Background > Widgets**.

## Update / remove

```bash
# Update (overwrites installed copy, keeps existing config.json values for the key)
make install WIDGET=/tmp/my-widget

# Remove registration/generated entries (keeps installed folder unless PURGE=1)
make remove WIDGET=myWidget
make remove WIDGET=myWidget PURGE=1

# List registered widgets
make list-widgets
```

## Notes

- `key` must be camelCase and must match `configEntryName` in the QML.
- Built-ins live as manifests under `aphrodite-widgets/builtins/`; installed external widgets go to `aphrodite-widgets/installed/<key>/`.
- If you declare a `helper`, `verify-compatibility` checks it exists and is executable; do not commit built binaries.
- The old manual wiring guide is [desktop-widgets.md](desktop-widgets.md) (reference only); prefer the manifest flow above.
