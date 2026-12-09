# Widget template instance

This is a copyable template instance for an Aphrodite background widget.

## Use it

1. Copy this folder and rename it (folder name doesn't have to match the key, but keep it clear).
2. Open `manifest.json` and set a unique `key`, `name`, `icon`, `author`, `description`, and `entry`.
3. Rename `MyWidget.qml` to match `entry`, and set `configEntryName` to the same value as `key`.
4. Add any config fields you need under `manifest.config` (keep `enable`, `placementStrategy`, `x`, `y`, `z`).
5. Put your UI inside the marked "PUT YOUR WIDGET CONTENT HERE" slot.
6. Verify and install from the Aphrodite repo root:

   ```bash
   make verify WIDGET=/absolute/path/to/this-folder
   make install WIDGET=/absolute/path/to/this-folder
   ```

7. Reload Quickshell and enable the widget in Settings > Background > Widgets.

See the parent [`../README.md`](../README.md) for the full contract, do/don't rules, and update/remove instructions.
