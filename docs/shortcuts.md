# Edit Hyprland shortcuts from Aphrodite Settings

Shortcuts are now owned by Aphrodite. Nothing in this flow edits files outside
`~/.config/quickshell/Aphrodite/` — you decide which Hyprland paths should be
symlinks into it.

## Files

| Path | Role |
|---|---|
| `Aphrodite/hypr/hyprland/keybinds.lua` | Canonical default binds. Edit here for permanent default changes. |
| `Aphrodite/hypr/hyprland/variables.lua` | Variables used by binds. `qsConfig` is set to `Aphrodite`. |
| `Aphrodite/hypr/hyprland/lib/init.lua` | Lua helpers required by the binds. |
| `Aphrodite/hypr/custom/variables.lua` | Optional user variable overrides. |
| `Aphrodite/config-impulse/hypr/shortcuts.json` | Editable shortcut model used by the Settings UI. |
| `Aphrodite/hypr/custom/keybinds.lua` | **Generated** override. Do not hand-edit. |

The old `keybinds.lua.bake` file is stale and is not used. Ignore it.

## Use the Settings page

Open Settings → **Shortcuts** (only shown when Hyprland is the active compositor).

- Search by section, description or key.
- Change **Key** and press the check button (or Enter) to stage the change.
- Toggle **Enabled** to unbind a shortcut.
- **Reset key** restores the original key from the canonical defaults.
- **Add custom shortcut** creates a new custom bind. You can edit its complete
  `hl.bind(...)` call in the **Lua bind** field.
- **Apply & reload** writes `Aphrodite/hypr/custom/keybinds.lua`, then runs
  `hyprctl reload`. Uncheck “Reload Hyprland after apply” if you want to reload
  manually later.

Changes are stored in `config-impulse/hypr/shortcuts.json` immediately. They do
not affect Hyprland until you press Apply **and** Hyprland is reading the
generated file through your symlink.

## Link Hyprland to Aphrodite (do this yourself)

Back up your current files first, then create the links:

```bash
ROOT="$HOME/.config/quickshell/Aphrodite"

ln -sfn "$ROOT/hypr/hyprland/keybinds.lua" "$HOME/.config/hypr/hyprland/keybinds.lua"
ln -sfn "$ROOT/hypr/hyprland/variables.lua" "$HOME/.config/hypr/hyprland/variables.lua"
ln -sfn "$ROOT/hypr/hyprland/lib/init.lua"  "$HOME/.config/hypr/hyprland/lib/init.lua"
ln -sfn "$ROOT/hypr/custom/variables.lua"  "$HOME/.config/hypr/custom/variables.lua"
ln -sfn "$ROOT/hypr/custom/keybinds.lua"   "$HOME/.config/hypr/custom/keybinds.lua"
```

If a path is managed by a dotfiles tool, convert that path to a symlink in your
dotfiles repo instead of running `ln` directly.

After linking, press Apply in the Shortcuts page (or run `hyprctl reload`).
QuickShell’s cheatsheet/launcher keybind search also reads the Aphrodite files,
so renamed shortcuts appear there after the reload event.

## How apply works

`scripts/hyprland/shortcuts.py` reads the model and writes a small Lua override
into `Aphrodite/hypr/custom/keybinds.lua`:

```lua
hl.unbind("SUPER + Tab")
hl.bind("SUPER + Y", hl.dsp.global("quickshell:overviewWorkspacesToggle"), { description = "Shell: Toggle overview" })
```

Because `~/.config/hypr/hyprland.lua` requires `custom.keybinds` **after** the
default binds, the generated bind wins. Unchanged defaults are not duplicated.

## Regenerating the model

If you edit `Aphrodite/hypr/hyprland/keybinds.lua` by hand, press **Refresh** in
the Shortcuts page. That runs:

```bash
python3 scripts/hyprland/shortcuts.py --init
```

It adds newly discovered binds and keeps your existing key choices and enabled
states. Use `--init --force` only if you want to discard those edits.

## Caveats

- The parser is a text parser, not a Lua interpreter. Very unusual bind syntax
  (for example a loop that generates binds) will not appear in the list.
- If two defaults share the same key, changing one unbinds that key before
  binding your chosen one, so the other default on that key is removed too.
- `hl.unbind(...)` calls in the original custom file are not editable entries;
  re-create them as disabled/custom binds in the Shortcuts page if needed.
