# Generated outputs

Aphrodite is the source of truth, but the interface talks to other programs.
The paths below are **outputs** written or read by Aphrodite scripts; they must
stay where the owning application expects them. Do not move them into this
repository — instead, keep their templates and inputs here and record changes
in this file.

| Output path | Written by | Purpose |
|---|---|---|
| `~/.config/gtk-3.0/gtk.css`, `~/.config/gtk-4.0/gtk.css` | `colors/switchwall.sh` | GTK theming refresh |
| `~/.config/gtk-3.0/settings.ini`, `~/.config/gtk-4.0/settings.ini` | `theming/set-gtk-theme.sh`, `set-icon-theme.sh` | GTK theme and icon theme |
| `~/.gtkrc-2.0` | `theming/set-gtk-theme.sh`, `set-icon-theme.sh` | GTK 2 theme/icons |
| `~/.config/xsettingsd/xsettingsd.conf` | `theming/set-icon-theme.sh` | X11 icon theme |
| `~/.config/rofi/themes/icons.rasi` | `theming/set-icon-theme.sh` | Rofi icon theme |
| `~/.icons/default/index.theme` | `theming/set-cursor-theme.sh`, `system-appearance.sh` | Default cursor |
| `~/.config/kdeglobals`, `~/.config/kcminputrc` (via `kwriteconfig6`) | `system-appearance.sh`, `theming/icon-theme-manager.sh` | Qt icons, cursor, fonts |
| gsettings `org.gnome.desktop.interface` | `system-appearance.sh` | GTK/Qt interface settings |
| `~/.config/Kvantum/Colloid/`, `~/.config/Kvantum/MaterialAdw/` | `kvantum/materialQT.sh`, `adwsvg*.py`, `changeAdwColors.py` | Kvantum theme generation (input SVG/colors live in `scripts/kvantum/`) |
| `~/.config/hypr/custom/`, `hypridle.conf`, `hyprland/shellOverrides/*.lua`, `monitors.lua`, `hyprland/keybinds.lua` | `hyprland/*.py` | Compositor state controlled from Settings |
| `Aphrodite/hypr/` (user links the whole directory as `~/.config/hypr`) | `hyprland/shortcuts.py` and existing `hyprland/*.py` | Full Hyprland config tree inside Aphrodite; generated keybind override from Settings → Shortcuts; no writes outside Aphrodite |
| `~/.config/matugen/config.toml` and `templates/kde/kde-material-you-colors-wrapper.sh` | matugen (read/executed by `colors/switchwall.sh`, `named_scheme.py`) | Color generation template |
| `~/.config/easyeffects/output/` or `~/.local/share/easyeffects/output/` | `eq/equalizer.sh` | Equalizer presets (auto-detected version) |
| `~/.config/Code*/User/settings.json`, `Cursor`, `VSCodium`, `Antigravity` | `colors/code/material-code-set-color.sh` | Editor accent color |
| `~/.local/share/konsole/*.profile` | `colors/switchwall.sh` (snapshot/restore) | Konsole color lock |
| `~/.local/state/quickshell/` | various | Generated colors, states, eq state |
| `~/.cache/quickshell/` | QML services | Preset caches, thumbnails, notifications |

Everything else — settings, presets, custom schemes, translations, actions, AI
prompts, scripts and assets — lives in `Aphrodite/` and is versioned here.
