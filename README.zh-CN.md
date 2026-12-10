<div align="center">

# 💠 Aphrodite

**基于 Quickshell 的桌面外壳 —— 一套自包含的配置，管理你的整个桌面。**  
由 **[@mohammedaouamri5](https://github.com/mohammedaouamri5)** 开发与维护

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

</div>

---

> **Aphrodite** 将设置、脚本、用户数据和资源全部放在同一个目录中。布局请参见
> [APHRODITE.md](APHRODITE.md)，脚本生成的外部文件请参见
> [outputs-map.md](outputs-map.md)。

---

## 📸 截图
<div align="center">

| 🎵 歌词 | 🖼️ 在线壁纸 |
|:---:|:---:|
| ![截图 1](screenshots/1.png) | ![截图 2](screenshots/2.png) |
| 🪟 桌面小组件 | 🔧 Hyprland 配置 |
| ![截图 5](screenshots/5.png) | ![截图 6](screenshots/6.png) |
| ⚙️ 可配置的状态栏 | ✨ 以及更多功能 |
| ![截图 3](screenshots/3.png) | ![截图 4](screenshots/4.png) |

</div>

---

## ✨ Aphrodite 的功能

Aphrodite 是一个单一的自包含 QML 外壳。所有内容都在这个目录中，无需再同步另一个
dotfiles 仓库。

- **状态栏与面板** —— 可配置的状态栏，包含工作区、媒体、系统状态和弹出面板。
- **启动器** —— 应用搜索、计算器、快捷键一览和快捷操作。
- **桌面小组件** —— 悬浮在壁纸之上的背景小组件，可从设置中管理并通过清单安装。
- **设置界面** —— 实时设置面板，只读写一个 `config.json` 文件。
- **主题** —— 根据壁纸自动生成配色，并支持命名配色方案和预设。
- **AI 助手** —— 可配置模型、提示词和工具的侧边栏助手。
- **更多** —— 歌词、在线壁纸、媒体控制、通知，以及可编辑快捷键的 Hyprland 配置。
- **翻译** —— 由社区维护的语言目录。

---

## 🎨 预设

一键将整个桌面保存为预设，也可以一键试用别人的预设。打开
**Dashboard → Presets**，选择预设后点击 **Download** 试用，或点击 **Install**
永久保存。自己做的？点击 **Upload**，选择一张截图即可发送。改变主意了？
**Remove from gallery** 可以撤回你自己分享的预设。

- 🔒 **注重隐私：** 不会收集你的任何数据 —— 只读取公开文件。
- 🧹 **导出已清理：** 分享前会移除个人路径、密钥和命令。
- ✅ **每个预设都会自动检查**后才会展示。
- 👤 **你的始终是你的：** 只有分享者本人可以修改或删除。

---

## ⚡ 安装

> [!NOTE]
> Aphrodite 是一个独立的 Quickshell 配置。它**不会**覆盖任何现有设置 —— 它位于
> 自己的文件夹中，并作为独立外壳运行。

```bash
cd ~/.config/quickshell/
git clone https://github.com/mohammedaouamri5/Aphrodite.git
killall qs 2>/dev/null; qs -c Aphrodite > /dev/null 2>&1 & disown
```

### 🔧 设为默认外壳（可选）

要让 Aphrodite 默认加载，请编辑：

```bash
~/.config/hypr/hyprland/variables.lua
```

并确保这一行如下：

```lua
hl.env("qsConfig", "Aphrodite")
```

> [!TIP]
> 保存后，重启 Hyprland 或运行 `hyprctl reload` 即可应用更改。

### 🖥️ Hyprland 配置

Aphrodite 在 `hypr/` 下附带完整的 Hyprland 配置树。要使用它，请将
`~/.config/hypr` 链接到 `Aphrodite/hypr/`（具体步骤见
[APHRODITE.md](APHRODITE.md)）。

---

### ⚙️ 设置快捷键

要打开设置面板，请将以下内容添加到 Hyprland 配置中：

```lua
hl.bind("SUPER + escape", hl.dsp.global("quickshell:settingsToggle"), {description = "Toggle settings"})
```

> **注意：** 设置是一个覆盖面板，而不是普通窗口，因此 `Super + Q` 无法将其关闭。请使用同一个快捷键进行切换，或按 `Escape`。

---

## 🛠️ 开发者文档

想添加自己的小组件、服务或设置控件？请从 [docs/README.md](docs/README.md)
开始，里面有分步指南和可直接复制的模板：

- 悬浮在壁纸之上的桌面小组件，
- 由 JSON / 定时器 / 命令驱动的单例服务，
- 一个设置页面或单个新控件。

另请参阅 [APHRODITE.md](APHRODITE.md)（布局与路径规则）和
[outputs-map.md](outputs-map.md)（脚本生成的外部文件）。

---

## ❓ FAQ

### 如何查看我的快捷键？

打开启动器（`SUPER`）并输入 `<`，即可显示完整的已配置快捷键列表。

### 为什么设置里没有搜索栏？

因为不需要 —— 启动器已经承担了这个功能。打开启动器（`SUPER`），直接输入你想找的内容
（例如 `wallpaper`、`bar`、`blur`），它会匹配页面名称和区块关键词，直接跳转到对应的
设置页面，所以设置内部无需单独的搜索。

---

## 📄 许可证

Aphrodite 是自由软件，基于 **GNU General Public License v3.0** 发布。完整文本请
参见 [LICENSE](LICENSE)。

---

<div align="center">

用 ❤️ 制作 —— 欢迎自由分支并打造属于你自己的版本

</div>
