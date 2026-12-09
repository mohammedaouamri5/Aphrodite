#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

BEGIN = "// BEGIN GENERATED BACKGROUND WIDGETS"
END = "// END GENERATED BACKGROUND WIDGETS"

REQUIRED_CONFIG_KEYS = ["enable", "placementStrategy", "x", "y", "z"]
TYPE_MAP = {
    "bool": "bool",
    "string": "string",
    "int": "int",
    "real": "real",
    "list<string>": "list<string>",
    "list<var>": "list<var>",
    "object": "JsonObject",
}


def die(msg, code=1):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def qml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def qml_value(prop):
    t = prop["type"]
    v = prop.get("default")
    if t == "bool":
        return "true" if v else "false"
    if t == "string":
        return qml_str("" if v is None else str(v))
    if t == "int":
        return str(int(v if v is not None else 0))
    if t == "real":
        n = float(v if v is not None else 0)
        # keep ints-looking values tidy
        if n.is_integer():
            return str(int(n)) if abs(n) < 1e9 else str(n)
        return repr(n)
    if t == "list<string>":
        items = v if isinstance(v, list) else []
        return "[" + ", ".join(qml_str(str(x)) for x in items) + "]"
    if t == "list<var>":
        items = v if isinstance(v, list) else []
        # emit JSON-like literals; strings quoted, numbers/bools as-is
        def lit(x):
            if isinstance(x, bool):
                return "true" if x else "false"
            if isinstance(x, (int, float)):
                return repr(x)
            if isinstance(x, str):
                return qml_str(x)
            if isinstance(x, (dict, list)):
                return json.dumps(x, ensure_ascii=False)
            return qml_str(str(x))
        return "[" + ", ".join(lit(x) for x in items) + "]"
    if t == "object":
        # object default is expressed via properties
        return None
    raise ValueError(f"unsupported type: {t}")


def emit_config_props(props: dict, indent: int) -> list[str]:
    lines = []
    pad = " " * indent
    for name, prop in props.items():
        t = prop["type"]
        if t == "object":
            lines.append(f"{pad}property JsonObject {name}: JsonObject {{")
            lines.extend(emit_config_props(prop.get("properties", {}), indent + 4))
            lines.append(f"{pad}}}")
        else:
            qtype = TYPE_MAP[t]
            lines.append(f"{pad}property {qtype} {name}: {qml_value(prop)}")
    return lines


def default_value(prop):
    t = prop["type"]
    if t == "object":
        out = {}
        for k, p in prop.get("properties", {}).items():
            out[k] = default_value(p)
        return out
    v = prop.get("default")
    if t == "bool":
        return bool(v)
    if t == "string":
        return "" if v is None else str(v)
    if t == "int":
        return int(v if v is not None else 0)
    if t == "real":
        return float(v if v is not None else 0)
    if t in ("list<string>", "list<var>"):
        return list(v) if isinstance(v, list) else []
    return v


def manifest_component(manifest: dict) -> str:
    if manifest.get("component"):
        return manifest["component"]
    entry = manifest.get("entry", "")
    return Path(entry).stem


def manifest_directory(manifest: dict) -> str:
    # directory under modules/ii/background/widgets/ used for QML import
    if manifest.get("directory"):
        return manifest["directory"]
    if manifest.get("builtIn"):
        # fallback: try to infer from qmlPath
        qml = manifest.get("qmlPath", "")
        parts = Path(qml).parts
        # .../modules/ii/background/widgets/<dir>/File.qml
        if "widgets" in parts:
            i = parts.index("widgets")
            if i + 1 < len(parts):
                return parts[i + 1]
    return manifest["key"]


def manifest_qml_path(root: Path, manifest: dict, manifest_path: Path) -> Path:
    if manifest.get("qmlPath"):
        return root / manifest["qmlPath"]
    # external/installed: qml lives next to manifest
    return manifest_path.parent / manifest["entry"]


def manifests_dirs(root: Path):
    return [root / "aphrodite-widgets" / "builtins", root / "aphrodite-widgets" / "installed"]


def discover_manifests(root: Path) -> list[dict]:
    found = []
    for base in manifests_dirs(root):
        if not base.exists():
            continue
        for p in sorted(base.rglob("manifest.json")):
            try:
                m = load_json(p)
            except Exception as e:
                found.append({"__error__": str(e), "__path__": str(p)})
                continue
            m["__path__"] = str(p)
            m["__source"] = "builtin" if base.name == "builtins" else "installed"
            found.append(m)
    # stable order: builtins first by key, then installed by key
    def key(m):
        return (0 if m.get("__source") == "builtin" else 1, m.get("key", ""))
    found.sort(key=key)
    return found

def validate_manifest(root: Path, manifest: dict, manifest_path: Path) -> list[str]:
    errors = []
    required = ["key","name","icon","version","author","description","minShellVersion","entry","builtIn","config"]
    for k in required:
        if k not in manifest:
            errors.append(f"missing required field: {k}")
    key = manifest.get("key", "")
    if key and not re.fullmatch(r"[a-z][a-zA-Z0-9]*", key):
        errors.append(f"key must be camelCase: {key!r}")
    entry = manifest.get("entry", "")
    if entry and not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_./-]*\.qml", entry):
        errors.append(f"entry must be a .qml filename: {entry!r}")
    comp = manifest_component(manifest)
    if comp and not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", comp):
        errors.append(f"component must be PascalCase: {comp!r}")
    if manifest.get("directory") and not re.fullmatch(r"[a-z][a-zA-Z0-9_-]*", str(manifest["directory"])):
        errors.append(f"directory invalid: {manifest['directory']!r}")

    config = manifest.get("config")
    if not isinstance(config, dict):
        errors.append("config must be an object")
    else:
        for rk in REQUIRED_CONFIG_KEYS:
            if rk not in config:
                errors.append(f"config missing required key: {rk}")
        for name, prop in config.items():
            if not isinstance(prop, dict):
                errors.append(f"config.{name} must be an object")
                continue
            t = prop.get("type")
            if t not in TYPE_MAP:
                errors.append(f"config.{name} has unsupported type: {t!r}")
                continue
            if t == "object":
                if not isinstance(prop.get("properties"), dict):
                    errors.append(f"config.{name} (object) requires properties")
            else:
                if "default" not in prop:
                    errors.append(f"config.{name} missing default")

    # QML file check
    qml = manifest_qml_path(root, manifest, manifest_path)
    if not qml.exists():
        errors.append(f"entry QML not found: {qml}")
    else:
        text = qml.read_text(encoding="utf-8", errors="ignore")
        if "AbstractBackgroundWidget" not in text:
            errors.append(f"{qml.name}: does not extend AbstractBackgroundWidget")
        # configEntryName must match key (string literal)
        m = re.search(r'configEntryName\s*:\s*"([^"]+)"', text)
        if not m:
            errors.append(f"{qml.name}: missing configEntryName: \"{key}\"")
        elif m.group(1) != key:
            errors.append(f"{qml.name}: configEntryName {m.group(1)!r} != manifest key {key!r}")
        # basic "no absolute paths" static check
        if re.search(r'(?<![A-Za-z0-9_])/(home|Users)/', text):
            errors.append(f"{qml.name}: contains absolute user path (/home or /Users)")
        # load-time Process guard: flag Process { running: true } (heuristic)
        # Timers using running:true are normal; only flag when Process is involved.
        if re.search(r'\bProcess\s*\{', text) and re.search(r'\brunning\s*:\s*true\b', text):
            msg = f"{qml.name}: contains Process with 'running: true' (possible load-time Process); gate it behind explicit state"
            if manifest.get("builtIn"):
                print(f"  warning: {msg}")
            else:
                errors.append(msg)
        # service null-guard is not fully mechanically provable; we do a light heuristic:
        # flag direct `SomeService.property` usage when SomeService is imported singleton name? too noisy. Skip.

    # helper check
    helper = manifest.get("helper")
    if helper is not None:
        if not isinstance(helper, dict):
            errors.append("helper must be null or object")
        else:
            for hk in ("name", "path"):
                if not helper.get(hk):
                    errors.append(f"helper missing {hk}")
            hpath = helper.get("path")
            if hpath:
                hp = manifest_path.parent / hpath
                if not hp.exists():
                    errors.append(f"helper path not found: {hp}")
                elif not os.access(hp, os.X_OK):
                    errors.append(f"helper is not executable: {hp}")

    return errors


def collect_manifests(root: Path, strict=True):
    manifests = discover_manifests(root)
    errors = []
    good = []
    seen = {}
    for m in manifests:
        if "__error__" in m:
            errors.append(f"{m['__path__']}: {m['__error__']}")
            continue
        p = Path(m["__path__"])
        errs = validate_manifest(root, m, p)
        key = m.get("key")
        if key in seen:
            errs.append(f"duplicate key {key!r} (also {seen[key]})")
        seen[key] = m["__path__"]
        if errs:
            errors.append(f"{p}:")
            for e in errs:
                errors.append(f"  - {e}")
        else:
            good.append(m)
    if strict and errors:
        return good, errors
    return good, errors

def generate_registry(manifests: list[dict]) -> dict:
    widgets = []
    for m in manifests:
        widgets.append({
            "key": m["key"],
            "name": m["name"],
            "icon": m["icon"],
            "version": m.get("version", "0.0.0"),
            "author": m.get("author", ""),
            "description": m.get("description", ""),
            "minShellVersion": m.get("minShellVersion", "1.0.0"),
            "entry": m["entry"],
            "component": manifest_component(m),
            "directory": manifest_directory(m),
            "builtIn": bool(m.get("builtIn", False)),
            "showInMenu": bool(m.get("showInMenu", True)),
        })
    return {"version": 1, "generatedBy": "scripts/widgets.sh", "widgets": widgets}


def render_config_block(manifests: list[dict]) -> str:
    lines = [f"                    {BEGIN}"]
    for m in manifests:
        key = m["key"]
        lines.append(f"                    property JsonObject {key}: JsonObject {{")
        lines.extend(emit_config_props(m.get("config", {}), 24))
        lines.append("                    }")
        if m is not manifests[-1]:
            lines.append("")
    lines.append(f"                    {END}")
    return "\n".join(lines)


def replace_block(text: str, new_block: str, path: str) -> str:
    pattern = re.compile(r"^[ \t]*" + re.escape(BEGIN) + r".*?" + r"^[ \t]*" + re.escape(END), re.DOTALL | re.MULTILINE)
    m = pattern.search(text)
    if not m:
        raise ValueError(f"missing generated block markers in {path}")
    return text[:m.start()] + new_block + text[m.end():]


def generate_loader(manifests: list[dict]) -> str:
    # Collect unique directories for imports
    dirs = []
    for m in manifests:
        d = manifest_directory(m)
        if d not in dirs:
            dirs.append(d)

    lines = []
    lines.append("pragma ComponentBehavior: Bound")
    lines.append("")
    lines.append("import QtQuick")
    lines.append("import qs")
    lines.append("import qs.modules.common")
    lines.append("import qs.modules.common.widgets")
    lines.append("import qs.modules.common.widgets.widgetCanvas")
    lines.append("")
    lines.append("import qs.modules.ii.background.widgets")
    lines.append(BEGIN + " - IMPORTS")
    for d in dirs:
        lines.append(f"import qs.modules.ii.background.widgets.{d}")
    lines.append(END + " - IMPORTS")
    lines.append("")
    lines.append("Item {")
    lines.append("    id: root")
    lines.append("")
    lines.append("    required property var screen")
    lines.append("    required property var wallpaperItem")
    lines.append("    required property bool wallpaperSafetyTriggered")
    lines.append("")
    lines.append("    readonly property bool onThisScreen: Config.options.background.screenList.length === 0")
    lines.append("        || Config.options.background.screenList.includes(root.screen.name)")
    lines.append("")
    lines.append("    Repeater {")
    lines.append("        model: [")
    lines.append("            " + BEGIN + " - MODEL")
    for m in manifests:
        key = m["key"]
        loader = m.get("loader") or {}
        if loader.get("alwaysOnLock"):
            lines.append(f'            {{ key: "{key}", alwaysOnLock: true }},')
        else:
            lines.append(f'            {{ key: "{key}" }},')
    lines.append("            " + END + " - MODEL")
    lines.append("        ]")
    lines.append("")
    lines.append("        delegate: FadeLoader {")
    lines.append("            id: loaderDelegate")
    lines.append("            required property var modelData")
    lines.append("")
    lines.append("            property bool enableLoading: true")
    lines.append("")
    lines.append("            shown: Config.options.background.widgets[loaderDelegate.modelData.key].enable")
    lines.append("                && loaderDelegate.enableLoading")
    lines.append("                && (loaderDelegate.modelData.alwaysOnLock")
    lines.append("                    ? (GlobalStates.screenLocked || root.onThisScreen)")
    lines.append("                    : root.onThisScreen)")
    lines.append("")
    lines.append("            sourceComponent: {")
    lines.append("                switch (loaderDelegate.modelData.key) {")
    lines.append("                    " + BEGIN + " - SWITCH")
    for m in manifests:
        key = m["key"]
        comp = manifest_component(m)
        lines.append(f'                    case "{key}": return {key}Comp')
    lines.append("                    " + END + " - SWITCH")
    lines.append("                }")
    lines.append("                return null")
    lines.append("            }")
    lines.append("")
    lines.append("            onLoaded: {")
    lines.append("                // BEGIN GENERATED BACKGROUND WIDGETS - ONLOADED")
    for m in manifests:
        loader = m.get("loader") or {}
        if loader.get("onRequestReset"):
            key = m["key"]
            lines.append(f'                if (loaderDelegate.modelData.key === "{key}" && loaderDelegate.item && loaderDelegate.item.requestReset) {{')
            lines.append("                    loaderDelegate.item.requestReset.connect(() => {")
            lines.append("                        loaderDelegate.enableLoading = false")
            lines.append(f"                        {key}ResetTimer.restart()")
            lines.append("                    })")
            lines.append("                }")
    lines.append("                // END GENERATED BACKGROUND WIDGETS - ONLOADED")
    lines.append("            }")
    lines.append("")
    lines.append("            // BEGIN GENERATED BACKGROUND WIDGETS - TIMERS")
    for m in manifests:
        loader = m.get("loader") or {}
        if loader.get("onRequestReset"):
            key = m["key"]
            lines.append(f"            Timer {{")
            lines.append(f"                id: {key}ResetTimer")
            lines.append("                interval: 500")
            lines.append("                onTriggered: loaderDelegate.enableLoading = true")
            lines.append("            }")
    lines.append("            // END GENERATED BACKGROUND WIDGETS - TIMERS")
    lines.append("        }")
    lines.append("    }")
    lines.append("")
    lines.append("    " + BEGIN + " - COMPONENTS")
    for i, m in enumerate(manifests):
        key = m["key"]
        comp = manifest_component(m)
        loader = m.get("loader") or {}
        lines.append("    Component {")
        lines.append(f"        id: {key}Comp")
        lines.append(f"        {comp} {{")
        # standard props
        extra = loader.get("extraProps") or {}
        # order: extras that go before standard (like showSelectionBorder) - just emit extras first
        for k, v in extra.items():
            if isinstance(v, bool):
                lines.append(f"            {k}: {'true' if v else 'false'}")
            elif isinstance(v, (int, float)):
                lines.append(f"            {k}: {v}")
            elif isinstance(v, str):
                lines.append(f"            {k}: {qml_str(v)}")
            elif v is None:
                lines.append(f"            {k}: null")
        lines.append("            screenWidth: root.screen.width")
        lines.append("            screenHeight: root.screen.height")
        lines.append("            scaledScreenWidth: root.screen.width")
        lines.append("            scaledScreenHeight: root.screen.height")
        lines.append("            wallpaperScale: 1")
        if loader.get("needsWallpaperSafetyTriggered"):
            lines.append("            wallpaperSafetyTriggered: root.wallpaperSafetyTriggered")
        if loader.get("needsWallpaperItem", True):
            lines.append("            wallpaperItem: root.wallpaperItem")
        lines.append("        }")
        lines.append("    }")
    lines.append("    " + END + " - COMPONENTS")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)

def merge_defaults(existing, defaults):
    """Merge defaults into existing dict without overwriting existing values.
    Preserves existing key order; appends missing default keys."""
    if not isinstance(existing, dict):
        return defaults
    out = dict(existing)  # existing order/values win
    for k, dv in defaults.items():
        if k not in out:
            out[k] = dv
        elif isinstance(dv, dict) and isinstance(out.get(k), dict):
            out[k] = merge_defaults(out[k], dv)
    return out


def sync_config_json(root: Path, manifests: list[dict], preserve_existing=True):
    cfg_path = root / "config.json"
    cfg = load_json(cfg_path)
    bg = cfg.setdefault("background", {})
    widgets = bg.setdefault("widgets", {})
    for m in manifests:
        key = m["key"]
        defaults = {}
        for name, prop in m.get("config", {}).items():
            defaults[name] = default_value(prop)
        if preserve_existing and key in widgets and isinstance(widgets[key], dict):
            widgets[key] = merge_defaults(widgets[key], defaults)
        else:
            widgets[key] = defaults
    save_json(cfg_path, cfg)


def sync_registry(root: Path, manifests: list[dict]):
    reg_path = root / "modules" / "ii" / "background" / "widgets" / "registry.json"
    save_json(reg_path, generate_registry(manifests))


def sync_config_qml(root: Path, manifests: list[dict]):
    path = root / "modules" / "common" / "Config.qml"
    text = path.read_text(encoding="utf-8")
    new_text = replace_block(text, render_config_block(manifests), str(path))
    path.write_text(new_text, encoding="utf-8")


def sync_loader_qml(root: Path, manifests: list[dict]):
    path = root / "modules" / "ii" / "background" / "WidgetsLoader.qml"
    path.write_text(generate_loader(manifests), encoding="utf-8")


def sync_all(root: Path, allow_empty=False):
    manifests, errors = collect_manifests(root, strict=False)
    if errors:
        print("Manifest errors:", file=sys.stderr)
        for e in errors:
            print(e, file=sys.stderr)
        raise SystemExit(1)
    if not manifests and not allow_empty:
        print("error: no widget manifests found (refusing to generate empty registry)", file=sys.stderr)
        raise SystemExit(1)
    sync_registry(root, manifests)
    sync_config_qml(root, manifests)
    sync_loader_qml(root, manifests)
    sync_config_json(root, manifests, preserve_existing=True)
    return manifests

def cmd_sync(args):
    manifests = sync_all(Path(args.root))
    print(f"synced {len(manifests)} widgets")


def cmd_list(args):
    root = Path(args.root)
    manifests, errors = collect_manifests(root, strict=False)
    print("Registered widgets:")
    for m in manifests:
        src = m.get("__source", "?")
        bi = "built-in" if m.get("builtIn") else "installed"
        print(f"  - {m.get('key')}: {m.get('name')} [{bi}, {src}] ({m.get('__path__')})")
    if errors:
        print("\nErrors:")
        for e in errors:
            print("  " + e)
        return 1
    return 0


def resolve_widget_path(root: Path, path_or_key: str) -> Path:
    p = Path(path_or_key)
    if not p.is_absolute():
        p = (Path.cwd() / p)
    if p.exists():
        if p.is_dir():
            return p / "manifest.json"
        return p
    # maybe a key
    for base in manifests_dirs(root):
        cand = base / path_or_key / "manifest.json"
        if cand.exists():
            return cand
        # builtins may be stored as <key>.json
        cand2 = base / f"{path_or_key}.json"
        if cand2.exists():
            return cand2
    die(f"widget not found: {path_or_key}")


def cmd_verify(args):
    root = Path(args.root)
    manifest_path = resolve_widget_path(root, args.widget)
    manifest = load_json(manifest_path)
    manifest["__path__"] = str(manifest_path)
    errors = validate_manifest(root, manifest, manifest_path)
    # also check registry/config/loader sync if this key is registered
    key = manifest.get("key")
    if key:
        reg_path = root / "modules/ii/background/widgets/registry.json"
        if reg_path.exists():
            reg = load_json(reg_path)
            keys = [w.get("key") for w in reg.get("widgets", [])]
            if key not in keys:
                print(f"  note: {key!r} is not registered (run install/sync)")
            else:
                # check it appears in loader
                loader = (root / "modules/ii/background/WidgetsLoader.qml").read_text(encoding="utf-8", errors="ignore")
                if f'key: "{key}"' not in loader and f"case \"{key}\"" not in loader:
                    errors.append(f"WidgetsLoader.qml missing key {key!r}")
                cfgqml = (root / "modules/common/Config.qml").read_text(encoding="utf-8", errors="ignore")
                if f"property JsonObject {key}: JsonObject" not in cfgqml:
                    errors.append(f"Config.qml missing config block for {key!r}")
                cfg = load_json(root / "config.json")
                if key not in (cfg.get("background", {}).get("widgets", {}) or {}):
                    errors.append(f"config.json missing background.widgets.{key}")
    if errors:
        print(f"FAIL {manifest_path}")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK {manifest_path}")
    return 0


def cmd_add(args):
    root = Path(args.root)
    src = Path(args.widget)
    if not src.is_absolute():
        src = (Path.cwd() / src)
    if src.is_dir():
        src_manifest = src / "manifest.json"
    else:
        src_manifest = src
        src = src_manifest.parent
    if not src_manifest.exists():
        die(f"manifest.json not found in {src}")

    manifest = load_json(src_manifest)
    # validate source
    errors = validate_manifest(root, manifest, src_manifest)
    # allow missing runtime copy checks? no, validate as-is
    if errors:
        print("Manifest validation failed:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    key = manifest["key"]
    if manifest.get("builtIn"):
        die("refusing to 'add' a builtIn widget via install; built-ins are registered from aphrodite-widgets/builtins/")

    installed_dir = root / "aphrodite-widgets" / "installed" / key
    runtime_dir = root / "modules" / "ii" / "background" / "widgets" / key

    # prevent overwriting a built-in runtime dir
    builtin_manifest = root / "aphrodite-widgets" / "builtins" / f"{key}.json"
    if builtin_manifest.exists():
        die(f"key {key!r} conflicts with a built-in widget")

    # copy package to installed/
    if installed_dir.exists():
        shutil.rmtree(installed_dir)
    shutil.copytree(src, installed_dir)

    # copy runtime files to modules/ii/background/widgets/<key>/
    if runtime_dir.exists():
        shutil.rmtree(runtime_dir)
    shutil.copytree(src, runtime_dir)

    # ensure manifest in installed copy has directory = key (runtime dir)
    inst_manifest_path = installed_dir / "manifest.json"
    inst_manifest = load_json(inst_manifest_path)
    inst_manifest["directory"] = inst_manifest.get("directory") or key
    inst_manifest["builtIn"] = False
    save_json(inst_manifest_path, inst_manifest)
    # also write same manifest into runtime dir
    save_json(runtime_dir / "manifest.json", inst_manifest)

    # regenerate (preserves existing config values)
    manifests = sync_all(root)
    print(f"installed {key} ({len(manifests)} widgets registered)")
    return 0


def cmd_remove(args):
    root = Path(args.root)
    key = args.widget
    dry = args.dry_run
    purge = args.purge
    force = args.force

    # find manifest
    builtin_manifest = root / "aphrodite-widgets" / "builtins" / f"{key}.json"
    installed_manifest = root / "aphrodite-widgets" / "installed" / key / "manifest.json"
    runtime_dir = root / "modules" / "ii" / "background" / "widgets" / key
    installed_dir = root / "aphrodite-widgets" / "installed" / key

    is_builtin = builtin_manifest.exists()
    is_installed = installed_manifest.exists() or installed_dir.exists()

    if is_builtin and not force:
        die(f"{key!r} is a built-in widget; refusing to remove (use --force)")
    if not is_builtin and not is_installed:
        die(f"widget not found: {key}")

    actions = []
    disabled_manifest = installed_dir / "manifest.disabled.json"
    if is_builtin and force:
        actions.append(f"delete builtin manifest {builtin_manifest}")
    if installed_manifest.exists():
        if purge:
            actions.append(f"delete installed folder {installed_dir}")
        else:
            actions.append(f"disable {installed_manifest} (keep folder)")
    if runtime_dir.exists() and not is_builtin:
        actions.append(f"delete runtime dir {runtime_dir}")
    if purge and installed_dir.exists():
        pass  # covered above
    elif installed_dir.exists():
        actions.append(f"keep installed folder {installed_dir} (use --purge to delete)")

    # also remove config.json entry?
    actions.append(f"remove config.json key background.widgets.{key}")
    actions.append("regenerate registry/Config.qml/WidgetsLoader.qml")

    if dry:
        print("dry-run:")
        for a in actions:
            print(f"  - {a}")
        return 0

    if is_builtin and force:
        builtin_manifest.unlink()
    # remove runtime dir for non-builtins
    if runtime_dir.exists() and not is_builtin:
        shutil.rmtree(runtime_dir)
    if purge and installed_dir.exists():
        shutil.rmtree(installed_dir)
    elif installed_manifest.exists():
        # keep folder but disable registration
        installed_manifest.rename(disabled_manifest)

    # remove from config.json
    cfg_path = root / "config.json"
    cfg = load_json(cfg_path)
    widgets = cfg.get("background", {}).get("widgets", {})
    if key in widgets:
        del widgets[key]
        save_json(cfg_path, cfg)

    manifests = sync_all(root)
    print(f"removed {key} ({len(manifests)} widgets registered)")
    return 0

def cmd_verify_all(args):
    root = Path(args.root)
    manifests, errors = collect_manifests(root, strict=False)
    ok = True
    if errors:
        ok = False
        for e in errors:
            print(e)
    # also verify each manifest is wired
    for m in manifests:
        class A: pass
        a = A(); a.root = args.root; a.widget = m["__path__"]
        rc = cmd_verify(a)
        if rc != 0:
            ok = False
    return 0 if ok else 1


def cmd_build(args):
    root = Path(args.root)
    manifest_path = resolve_widget_path(root, args.widget)
    manifest = load_json(manifest_path)
    helper = manifest.get("helper")
    if not helper or not helper.get("build"):
        print(f"no helper.build declared for {manifest.get('key')}")
        return 0
    cmd = helper["build"]
    cwd = manifest_path.parent
    print(f"building helper in {cwd}: {cmd}")
    rc = os.system(f"cd {shlex_quote(str(cwd))} && {cmd}")
    if rc != 0:
        die(f"build failed ({rc})")
    # re-check helper executable
    hpath = cwd / helper["path"]
    if not hpath.exists() or not os.access(hpath, os.X_OK):
        die(f"build completed but helper is missing/not executable: {hpath}")
    print("build ok")
    return 0


def shlex_quote(s):
    return "'" + s.replace("'", "'\''") + "'"


def main():
    p = argparse.ArgumentParser(prog="widgets.sh")
    p.add_argument("--root", required=True)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sync")
    s.set_defaults(fn=cmd_sync)

    s = sub.add_parser("list")
    s.set_defaults(fn=cmd_list)

    s = sub.add_parser("add")
    s.add_argument("widget")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("remove")
    s.add_argument("widget")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--purge", action="store_true")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_remove)

    s = sub.add_parser("verify-compatibility")
    s.add_argument("widget")
    s.set_defaults(fn=cmd_verify)

    s = sub.add_parser("verify-all")
    s.set_defaults(fn=cmd_verify_all)

    s = sub.add_parser("build")
    s.add_argument("widget")
    s.set_defaults(fn=cmd_build)

    args = p.parse_args()
    rc = args.fn(args)
    raise SystemExit(rc if isinstance(rc, int) else 0)


if __name__ == "__main__":
    main()
