# Aphrodite — source of truth

Everything that belongs to the interface lives in this directory. The shell,
its settings, user data, scripts, translations, assets and package list are all
here. Other locations in `~/.config` are either **generated outputs** consumed
by other applications (see [outputs-map.md](outputs-map.md)) or packages
installed from the AUR (see [packages.txt](packages.txt)).

## Layout

| Path | Purpose |
|---|---|
| `config.json` | The single settings file. The Settings UI reads and writes only this file (`modules/common/Config.qml` → `Directories.shellConfigPath`). |
| `settings.json` | Dots-updater settings (repo path, refresh, notifications). |
| `config-impulse/` | User data: presets, schemes, custom actions, AI prompts, generated translations, `installed_*` manifests. |
| `hypr/` | Canonical Hyprland keybind sources and the generated `custom/keybinds.lua` override. See [docs/shortcuts.md](docs/shortcuts.md). |
| `scripts/` | Every helper invoked by the QML services and the settings UI. |
| `scripts/lib/aphrodite-env.sh` | Shell path resolver — source it instead of hardcoding config paths. |
| `scripts/lib/aphrodite_env.py` | Python equivalent of the resolver. |
| `modules/`, `services/`, `panelFamilies/` | QML UI and services. |
| `assets/`, `defaults/`, `translations/` | Bundled resources and translation catalogs. |
| `packages.txt`, `scripts/install-packages.sh` | Declarative AUR/system package list and installer. |

## Resolving paths

Do **not** hardcode `~/.config/illogical-impulse` or
`~/.config/quickshell/<name>` in new code.

- **Shell scripts:** `source "$SCRIPT_DIR/../lib/aphrodite-env.sh"` and use
  `$APHRODITE_ROOT`, `$APHRODITE_CONFIG_FILE`, `$APHRODITE_USER_DIR`,
  `$APHRODITE_SCRIPTS_DIR`.
- **Python scripts:** add `scripts/lib` to `sys.path`, import `aphrodite_env`,
  and call `root()`, `config_file()`, `user_dir()`, `schemes_dir()`.
- **QML:** use `Directories.shellConfigPath` / `Directories.userConfig` from
  `modules/common/Directories.qml`.

`APHRODITE_ROOT` may be set in the environment to relocate the whole config;
the default is derived from the script/QML location, so nothing is tied to a
fixed absolute path.

## Adding a new setting

1. Add the key to `config.json` (and to `defaults/` if it needs a default).
2. Add a control in `modules/ii/settings/` and bind it through `Config.options`.
3. If applying the setting needs external state, add a script under
   `scripts/` that reads `config.json` via the resolver and update
   `outputs-map.md` with the files it writes.
4. Add or update the translation key in `translations/en_US.json`; other
   catalogs may stay untranslated.

## Developer docs

Want to add your own widget, service or settings control? Start at
[docs/README.md](docs/README.md). It has step-by-step guides and copy-paste
templates for:

- a desktop widget that sits on top of the wallpaper,
- a singleton service backed by JSON / timers / commands,
- a settings page or a single new control.

## Switching the live session to Aphrodite

These steps edit files **outside** this directory and are deliberately not
automated here:

Aphrodite never writes these files for you. Link the files you want Hyprland to
consume, following [docs/shortcuts.md](docs/shortcuts.md):

```bash
ROOT="$HOME/.config/quickshell/Aphrodite"
ln -sfn "$ROOT/hypr/hyprland/keybinds.lua" "$HOME/.config/hypr/hyprland/keybinds.lua"
ln -sfn "$ROOT/hypr/hyprland/variables.lua" "$HOME/.config/hypr/hyprland/variables.lua"
ln -sfn "$ROOT/hypr/hyprland/lib/init.lua"  "$HOME/.config/hypr/hyprland/lib/init.lua"
ln -sfn "$ROOT/hypr/custom/variables.lua"  "$HOME/.config/hypr/custom/variables.lua"
ln -sfn "$ROOT/hypr/custom/keybinds.lua"   "$HOME/.config/hypr/custom/keybinds.lua"
```

Then restart the shell: `killall qs quickshell; qs -c Aphrodite &`, and reload
Hyprland (`hyprctl reload`) so it reads the linked Lua files. The copied
`variables.lua` already sets `qsConfig` to `Aphrodite`.

### Verification checklist

- Shell starts without QML errors.
- Changing a setting in the UI persists across a shell restart.
- Changing a wallpaper updates GTK CSS, xsettingsd and Hyprland colors.
- Loading/saving a preset writes to `config-impulse/presets`.
- Custom schemes and actions are listed in Settings and the launcher.
- Keybinds still work after linking `Aphrodite/hypr/` and pressing Apply in Settings → Shortcuts.

Keep `end4-pC` untouched as the rollback config until all checks pass.

## Packages

AUR packages cannot be stored inside the config. Their exact list is tracked
in `packages.txt`; reinstall with `bash scripts/install-packages.sh`.
Keyring entries are stored under the service name `illogical-impulse`
(`services/KeyringStorage.qml`) — that name is part of the secret storage
schema and is intentionally left unchanged.
