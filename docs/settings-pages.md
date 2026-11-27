# Add a setting control or a whole settings page

## Option 1 — Add a control to an existing page

Pages live in `modules/ii/settings/pages/`. E.g. `BackgroundConfig.qml`
(Desktop), `InterfaceConfig.qml`, `GeneralConfig.qml`, `ServicesConfig.qml`.

1. Find the `ContentSection` you want and add a control inside its `GroupedList`:

   ```qml
   ConfigSwitch {
       Layout.fillWidth: true
       buttonIcon: "check"
       text: Translation.tr("Enable")
       checked: Config.options.background.widgets.helloWorld.enable
       onCheckedChanged: Config.options.background.widgets.helloWorld.enable = checked
   }
   ```

2. Add a default to `modules/common/Config.qml` if the key is new.
3. Add the label to `translations/en_US.json`.
4. Run `qmllint <page>.qml`.

Available controls include `ConfigSwitch`, `ConfigSpinBox`, `ConfigSlider`,
`ConfigComboBox`, `ConfigTextArea`, `ConfigSelectionArray`, `ConfigRow`. See
`modules/common/widgets/` for their properties.

## Option 2 — Add a new page

1. Copy [templates/HelloWorldConfig.qml](templates/HelloWorldConfig.qml) to
   `modules/ii/settings/pages/HelloWorldConfig.qml`.
2. Register it in `services/SettingsPages.qml`:

   ```qml
   { id: "helloWorld", name: Translation.tr("Hello World"), icon: "waving_hand", file: "HelloWorldConfig.qml" },
   ```

   The `pages` list is auto-loaded by `SettingsContent.qml` — nothing else to
   wire. `id` is used for deep links from Settings search.
3. Restart QuickShell. The page appears in the sidebar and search.

## Make Settings search find your controls

`services/SettingsSearchIndex.qml` reads page source and recognises **literal**
labels:

```qml
title: Translation.tr("My Section")
text: Translation.tr("Enable")
```

Use a literal string inside `Translation.tr(...)` for `title` and `text` of
`ContentSection`, `ContentSubsection`, `ConfigSwitch`, `ConfigSpinBox`,
`ConfigTextArea`, `ConfigComboBox`, `ConfigSlider`, etc. Dynamic strings such
as `Translation.tr(someVariable)` are invisible to the indexer.

## Translation

Add every new visible string to `translations/en_US.json`:

```json
"Hello World": "Hello World",
"Enable": "Enable",
"Message": "Message"
```

Other locale files are optional; missing keys fall back to the key text.
See [../translations/README.md](../translations/README.md).

## If the control applies external state

Do not write to `~/.config/...` from QML. Either:

- write to `Config.options.*` and have a service react to the change, or
- call a script under `scripts/` that reads the config through
  `scripts/lib/aphrodite-env.sh` / `aphrodite_env.py`, and record any generated
  outputs in [../outputs-map.md](../outputs-map.md).
