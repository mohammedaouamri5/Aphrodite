<div align="center">

# 💠 Aphrodite

**A complete Quickshell desktop shell — one self-contained config for your whole desktop.**  
Built and maintained by **[@mohammedaouamri5](https://github.com/mohammedaouamri5)**

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

</div>

---

> **Aphrodite** keeps its settings, scripts, user data and assets in a single
> directory. See [APHRODITE.md](APHRODITE.md) for the layout and
> [outputs-map.md](outputs-map.md) for the external files the scripts write to.

---

## 📸 Screenshots
<div align="center">

| 🎵 Lyrics | 🖼️ Online Wallpapers |
|:---:|:---:|
| ![Screenshot 1](screenshots/1.png) | ![Screenshot 2](screenshots/2.png) |
| 🪟 Desktop Widgets | 🔧 Hyprland Configs |
| ![Screenshot 5](screenshots/5.png) | ![Screenshot 6](screenshots/6.png) |
| ⚙️ Configurable Bar | ✨ And More |
| ![Screenshot 3](screenshots/3.png) | ![Screenshot 4](screenshots/4.png) |

</div>

---

## ✨ What's inside

Aphrodite is a single, self-contained QML shell. Everything lives in this
directory — there is no separate dotfiles repo to sync.

- **Bar & panels** — a configurable status bar with workspaces, media, system
  status and flyouts.
- **Launcher** — app search, calculator, keybind reference and quick actions.
- **Desktop widgets** — background widgets that sit on the wallpaper, managed
  from Settings and installable from manifests.
- **Settings UI** — a live settings panel that reads and writes one
  `config.json` file.
- **Theming** — automatic color schemes generated from your wallpaper, plus
  named schemes and presets.
- **AI assistant** — a sidebar assistant with configurable models, prompts and
  tools.
- **Extras** — lyrics, online wallpapers, media controls, notifications, and a
  bundled Hyprland config with editable keybinds.
- **Translations** — community-maintained language catalogs.

---

## 🎨 Presets

Save your whole desktop as a preset with one button, or try someone else's in a
click. Open **Dashboard → Presets**, pick a preset and press **Download** to try
it or **Install** to keep it. Made your own? Press **Upload**, choose a
screenshot and it is sent for you in one click. Changed your mind? **Remove from
gallery** takes your own preset back out.

- 🔒 **Private by design:** nothing is collected from you — only public files are
  read.
- 🧹 **Clean exports:** personal paths, keys and commands are removed before
  anything is shared.
- ✅ **Every preset is checked** automatically before it is listed.
- 👤 **Yours stays yours:** only the person who shared a preset can change or
  remove it.

---

## ⚡ Installation

> [!NOTE]
> Aphrodite is a standalone Quickshell configuration. It does **not** overwrite
> any existing setup — it lives in its own folder and runs as its own shell.

```bash
cd ~/.config/quickshell/
git clone https://github.com/mohammedaouamri5/Aphrodite.git
killall qs 2>/dev/null; qs -c Aphrodite > /dev/null 2>&1 & disown
```

### 🔧 Set as your default shell (optional)

To load Aphrodite by default, edit:

```bash
~/.config/hypr/hyprland/variables.lua
```

And change this line:

```lua
hl.env("qsConfig", "ii")
```

to:

```lua
hl.env("qsConfig", "Aphrodite")
```

> [!TIP]
> After saving, restart Hyprland or run `hyprctl reload` to apply the change.

### 🖥️ Hyprland config

Aphrodite ships a complete Hyprland config tree under `hypr/`. To use it, make
`~/.config/hypr` point at `Aphrodite/hypr/` (see [APHRODITE.md](APHRODITE.md)
for the exact steps).

---

### ⚙️ Settings keybind

To open the settings panel, add this to your Hyprland config:

```lua
hl.bind("SUPER + escape", hl.dsp.global("quickshell:settingsToggle"), {description = "Toggle settings"})
```

> **Note:** Settings is an overlay panel, not a regular window — `Super + Q` won't close it. Use the same keybind to toggle it or press `Escape`.

---

## 🛠️ Developer docs

Want to add your own widget, service or settings control? Start at
[docs/README.md](docs/README.md). It has step-by-step guides and copy-paste
templates for:

- a desktop widget that sits on top of the wallpaper,
- a singleton service backed by JSON / timers / commands,
- a settings page or a single new control.

See also [APHRODITE.md](APHRODITE.md) for the source-of-truth layout and the
path rules, and [outputs-map.md](outputs-map.md) for the external files the
scripts generate.

---

## ❓ FAQ

### How do I see my keybinds?

Open the launcher (`SUPER`) and type `<` — it'll show you the full list of configured keybinds.

### Why doesn't Settings have a search bar?

It doesn't need one — the launcher already does that job. Open the launcher (`SUPER`) and just type what you're looking for (e.g. `wallpaper`, `bar`, `blur`); it'll match against page names and section keywords and jump you straight to the right Settings page, so there's no need for a separate search inside Settings itself.

---

## 📄 License

Aphrodite is free software, released under the **GNU General Public License
v3.0**. See [LICENSE](LICENSE) for the full text.

---

<div align="center">

Made with ❤️ — feel free to fork and make it your own

</div>
