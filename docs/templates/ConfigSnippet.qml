// Paste inside `background.widgets` in modules/common/Config.qml.
// The key name here must match the widget's `configEntryName` and the
// `key` used in WidgetsLoader.qml and DesktopWidgets.qml.
property JsonObject helloWorld: JsonObject {
    property bool enable: false
    property string placementStrategy: "free" // "free", "leastBusy" or "mostBusy"
    property real x: 400
    property real y: 100
    property real z: 0
    property string message: "Hello from my widget"
}
