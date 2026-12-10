<div align="center">

# 💠 Aphrodite

**Quickshell 製のデスクトップシェル — デスクトップ全体をまとめる、単一の自己完結型設定。**  
**[@mohammedaouamri5](https://github.com/mohammedaouamri5)** が開発・メンテナンス

[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

</div>

---

> **Aphrodite** は設定・スクリプト・ユーザーデータ・アセットをすべて 1 つの
> ディレクトリにまとめています。構成については [APHRODITE.md](APHRODITE.md)、
> スクリプトが生成する外部ファイルについては
> [outputs-map.md](outputs-map.md) を参照してください。

---

## 📸 スクリーンショット
<div align="center">

| 🎵 歌詞 | 🖼️ オンライン壁紙 |
|:---:|:---:|
| ![スクリーンショット 1](screenshots/1.png) | ![スクリーンショット 2](screenshots/2.png) |
| 🪟 デスクトップウィジェット | 🔧 Hyprland の設定 |
| ![スクリーンショット 5](screenshots/5.png) | ![スクリーンショット 6](screenshots/6.png) |
| ⚙️ カスタマイズ可能なバー | ✨ その他の機能 |
| ![スクリーンショット 3](screenshots/3.png) | ![スクリーンショット 4](screenshots/4.png) |

</div>

---

## ✨ Aphrodite の機能

Aphrodite は単一の自己完結型 QML シェルです。すべてがこのディレクトリの中に
あり、同期する別の dotfiles リポジトリは必要ありません。

- **バー＆パネル** — ワークスペース、メディア、システム状態、フライアウトを
  備えたカスタマイズ可能なステータスバー。
- **ランチャー** — アプリ検索、電卓、キーバインド一覧、クイックアクション。
- **デスクトップウィジェット** — 壁紙の上に配置されるバックグラウンド
  ウィジェット。設定から管理し、マニフェストからインストールできます。
- **設定 UI** — 単一の `config.json` を読み書きするライブ設定パネル。
- **テーマ** — 壁紙から自動生成される配色に加え、名前付きスキームとプリセット。
- **AI アシスタント** — モデル、プロンプト、ツールを設定できるサイドバー
  アシスタント。
- **その他** — 歌詞、オンライン壁紙、メディア操作、通知、編集可能な
  キーバインド付きの Hyprland 設定。
- **翻訳** — コミュニティが管理する言語カタログ。

---

## 🎨 プリセット

デスクトップ全体をワンボタンでプリセットとして保存したり、他の人のプリセット
をすぐに試したりできます。**Dashboard → Presets** を開き、プリセットを選んで
**Download** で試すか、**Install** で保存します。自分で作った？**Upload** を
押してスクリーンショットを選ぶだけで送信されます。気が変わったら、
**Remove from gallery** で自分のプリセットを取り下げられます。

- 🔒 **プライバシー重視:** あなたのデータは一切収集されません — 公開ファイルを
  読み込むだけです。
- 🧹 **クリーンなエクスポート:** 共有前に個人のパス、キー、コマンドが取り除かれます。
- ✅ **すべてのプリセットは自動チェック**されてから掲載されます。
- 👤 **あなたのものはあなたのもの:** 共有した本人だけが変更・削除できます。

---

## ⚡ インストール

> [!NOTE]
> Aphrodite は独立した Quickshell 設定です。既存の設定を**上書きしません** —
> 独自のフォルダーに存在し、独自のシェルとして動作します。

```bash
cd ~/.config/quickshell/
git clone https://github.com/mohammedaouamri5/Aphrodite.git
killall qs 2>/dev/null; qs -c Aphrodite > /dev/null 2>&1 & disown
```

### 🔧 デフォルトのシェルに設定する（任意）

Aphrodite をデフォルトで読み込むには、次のファイルを編集します。

```bash
~/.config/hypr/hyprland/variables.lua
```

そして、次の行がこのようになっていることを確認します。

```lua
hl.env("qsConfig", "Aphrodite")
```

> [!TIP]
> 保存後、Hyprland を再起動するか `hyprctl reload` を実行して変更を適用してください。

### 🖥️ Hyprland 設定

Aphrodite には `hypr/` 以下に完全な Hyprland 設定ツリーが同梱されています。使用
するには、`~/.config/hypr` を `Aphrodite/hypr/` にリンクしてください（手順は
[APHRODITE.md](APHRODITE.md) を参照）。

---

### ⚙️ 設定用キーバインド

設定パネルを開くには、Hyprland の設定に次の内容を追加します。

```lua
hl.bind("SUPER + escape", hl.dsp.global("quickshell:settingsToggle"), {description = "Toggle settings"})
```

> **注意：** 設定は通常のウィンドウではなくオーバーレイパネルであるため、`Super + Q` では閉じられません。同じキーバインドで切り替えるか、`Escape` を押してください。

---

## 🛠️ 開発者向けドキュメント

独自のウィジェット、サービス、設定コントロールを追加したい場合は、
[docs/README.md](docs/README.md) から始めてください。コピー＆ペーストできる
テンプレートと手順があります。

- 壁紙の上に配置するデスクトップウィジェット
- JSON / タイマー / コマンドで動くシングルトンサービス
- 設定ページ、または新しいコントロール 1 つ

構成とパスのルールについては [APHRODITE.md](APHRODITE.md)、スクリプトが生成
する外部ファイルについては [outputs-map.md](outputs-map.md) も参照してください。

---

## ❓ FAQ

### キーバインドを確認するには？

ランチャー（`SUPER`）を開いて `<` と入力すると、設定済みのキーバインド一覧が表示されます。

### 設定に検索バーがないのはなぜ？

必要ないからです — ランチャーがその役割を果たします。ランチャー（`SUPER`）を開いて、
探しているもの（例：`wallpaper`、`bar`、`blur`）を入力するだけで、ページ名やセクションの
キーワードにマッチして適切な設定ページへ直接ジャンプします。設定内に別の検索を用意する
必要はありません。

---

## 📄 ライセンス

Aphrodite は自由ソフトウェアであり、**GNU General Public License v3.0** の下で
公開されています。全文は [LICENSE](LICENSE) を参照してください。

---

<div align="center">

❤️ を込めて制作 — 自由にフォークして、自分だけのものを作ってください

</div>
