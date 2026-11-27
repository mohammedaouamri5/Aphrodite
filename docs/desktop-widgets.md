# Add a desktop widget (the ones that sit on the wallpaper)

This is the "just sits there" widget: a floating panel on the background layer
that you can drag around and toggle from the desktop right-click menu.

We will add a widget with the key `helloWorld`. **The same key must appear in
three places** or the widget will not load:

```text
Config.options.background.widgets.helloWorld   (default in Config.qml / value in config.json)
{ key: "helloWorld" }                          (WidgetsLoader.qml and DesktopWidgets.qml)
configEntryName: "helloWorld"                  (your widget QML)
```

Ready-to-copy files are in [templates/](templates/).

---

## Step 1 — Add the config default

Open `modules/common/Config.qml`, find `background.widgets` (starts around line
277), and paste [ConfigSnippet.qml](templates/ConfigSnippet.qml) inside it.

```qml
property JsonObject helloWorld: JsonObject {
    property bool enable: false
    property string placementStrategy: "free"
    property real x: 400
    property real y: 100
    property real z: 0
    property string message: "Hello from my widget"
}
```

`placementStrategy` can be `"free"` (saved x/y/z, draggable), `"leastBusy"`
or `"mostBusy"` (position calculated from wallpaper colors). Keep `"free"`
for your first widget.

> `config.json` is the live file; the block in `Config.qml` only supplies a
> default when the key is missing. You do not have to edit `config.json` by hand.

## Step 2 — Create the widget QML

Create `modules/ii/background/widgets/helloworld/` and copy
[HelloWorldWidget.qml](templates/HelloWorldWidget.qml) to
`HelloWorldWidget.qml` inside it.

The only mandatory bits are:

```qml
import qs.modules.ii.background.widgets

AbstractBackgroundWidget {
    id: root
    configEntryName: "helloWorld"
    hoverEnabled: true
    // ... your content here
}
```

What the base class gives you for free:

- Dragging (when `placementStrategy === "free"` and widgets are unlocked)
- Position/z persistence through `commitPosition()`
- Adaptive text color in `root.colText`
- Delete-on-canvas (sets `enable = false`)
- Smart placement via `scripts/images/least-busy-region-venv.sh`

Use `root.configEntry.message` to read your own setting. Use `Translation.tr("...")`
for any visible text you want translated.

## Step 3 — Register it in the loader

Open `modules/ii/background/WidgetsLoader.qml`.

1. Add the import near the other widget imports:

   ```qml
   import qs.modules.ii.background.widgets.helloworld
   ```

2. Add an entry to the `Repeater` model (around line 34):

   ```qml
   { key: "helloWorld" },
   ```

3. Add a case in the `switch` (around line 66):

   ```qml
   case "helloWorld": return helloWorldComp
   ```

4. Add a `Component` wrapper next to the other `id: ...Comp` components:

   ```qml
   Component {
       id: helloWorldComp
       HelloWorldWidget {
           screenWidth: root.screen.width
           screenHeight: root.screen.height
           scaledScreenWidth: root.screen.width
           scaledScreenHeight: root.screen.height
           wallpaperScale: 1
           wallpaperItem: root.wallpaperItem
       }
   }
   ```

All six properties are required by `AbstractBackgroundWidget`.

## Step 4 — Add it to the desktop menu / dashboard

Open `services/DesktopWidgets.qml` and add one line to `catalog`:

```qml
{ key: "helloWorld", icon: "waving_hand", name: Translation.tr("Hello World") },
```

That makes it appear in the desktop right-click **Widgets** submenu and in the
Settings dashboard widget card. It also enables the star/favorite toggle.

> The classic Settings page (`modules/ii/settings/pages/BackgroundConfig.qml`)
> has its own hardcoded widget grid. Add a switch there only if you want it in
> that legacy page too; the dashboard and desktop menu are catalog-driven.

## Step 5 — Optional: a settings section

For a few controls, add a `ContentSection` to
`modules/ii/settings/pages/BackgroundConfig.qml` (see the `customText`
section around line 1219). For a whole page, copy
[HelloWorldConfig.qml](templates/HelloWorldConfig.qml) and follow
[settings-pages.md](settings-pages.md).

## Step 6 — Optional: a service

If your widget needs state, timers, network or a script, add a singleton
service. See [custom-services.md](custom-services.md) and
[MyWidgetStore.qml](templates/MyWidgetStore.qml).

## Step 7 — Translation

Add any new labels to `translations/en_US.json`:

```json
"Hello World": "Hello World",
"Drag me anywhere": "Drag me anywhere",
"Enable": "Enable",
"Message": "Message"
```

Use literal `Translation.tr("...")` strings — the Settings search index only
recognizes literal labels. Other locales can stay as-is; missing keys fall back
to English.

## Step 8 — Check it

```bash
qmllint modules/ii/background/widgets/helloworld/HelloWorldWidget.qml
qmllint modules/ii/background/WidgetsLoader.qml
```

Then restart QuickShell (`qs -c Aphrodite`) and right-click the desktop →
**Widgets** → your widget.

## Good widgets to copy from

| Example | Why |
|---|---|
| `modules/ii/background/widgets/customtext/CustomTextWidget.qml` | Simplest: no service, editing, resize handle |
| `modules/ii/background/widgets/todo/TodoWidget.qml` | Next step: reads from `Todo` service |
| `modules/ii/background/widgets/notes/NotesWidget.qml` | Safer JSON service handling |
| `modules/ii/background/widgets/clock/ClockWidget.qml` | Advanced: many styles, lock-screen behavior |
| `modules/ii/background/widgets/weather/WeatherWidget.qml` | Advanced: service-driven data + resizing |

If your widget writes generated files outside Aphrodite, add them to
[outputs-map.md](../outputs-map.md).
