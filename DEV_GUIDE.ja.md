# 開発者向け設定・アセット差し替えガイド（DEV_GUIDE）

> 言語バージョン：[简体中文](DEV_GUIDE.md) | **日本語** | [English](DEV_GUIDE.en.md)

本プロジェクトは **3 層分離アーキテクチャ** を採用しています：
- `game/core/`：**テンプレートコア層**（テンプレート同期時に自動更新されます。直接編集しないでください）
- `game/theme/`：**テーマビジュアル層**（独立したスキンモジュール。テンプレート同期時に上書きされません）
- `game/config/` + `game/project/`：**ローカル設定・プロジェクト業務層**（開発者が日常的に編集する領域）

---

## 一、機能スイッチと開発モード：`game/config/features.json`

```json
{
  "dev_mode": true,
  "version": "0.1.0",
  "build_date": "2026-12-16",
  "steam": false,
  "extras": {
    "cg_gallery": true,
    "music_room": true,
    "memories": true,
    "flowchart": true,
    "achievements": true,
    "ending_stamps": false,
    "world_map": false
  },
  "ui": {
    "show_story_hud": false,
    "show_side_quick_menu": true,
    "side_quick_buttons": ["hide", "voice", "log"]
  },
  "i18n": {
    "enabled": true,
    "show_language_select": false,
    "default_language": "zh",
    "languages": [
      { "label": "简体中文", "renpy_code": null, "ui_code": "zh", "enabled": true },
      { "label": "日本語", "renpy_code": "japanese", "ui_code": "ja", "enabled": true },
      { "label": "English", "renpy_code": "english", "ui_code": "en", "enabled": true }
    ]
  }
}
```

- **`dev_mode: true`**：開発モードを有効化します。ゲーム内の「環境設定」に開発者向けビジュアル編集タブが表示され、テーマ配色・装飾スイッチ・Extra モジュール・多言語設定・バージョン・ドキュメントをリアルタイムに編集し、ワンクリックで `game/config/` へ保存できます。
- **リリース版での自動固定と除外**：`.\tools\prepare_release.ps1 -Clean -Distribute` でパッケージングすると、`game/config/*` が読み取り専用スクリプトへ自動ベイク（`dev_mode = False` 強制）され、`build.classify("game/config/**", None)` により元の設定ファイルは配布物から自動除外されます。

---

## 二、テーマカラー・タイトル背景・タイトルロゴのカスタマイズ

### 1. 配色と外観パラメータ：`game/config/theme.json`
```json
{
  "default_palette": "macaron",
  "allow_runtime_switch": true,
  "colors": {
    "primary": "#EA5C91",
    "wall_left": "#FFE4EE",
    "wall_right": "#DDF3FF"
  },
  "options": {
    "card_radius": 20,
    "button_radius": 999,
    "shadow_offset": 6,
    "border_width": 2.4,
    "show_stripes": true,
    "show_motifs": true,
    "show_particles": true,
    "main_menu_bg": "",
    "sync_sub_bg": false
  },
  "custom_palettes": {}
}
```
- **任意の色を上書き**：`colors` 内で任意のトークン（`primary`、`secondary`、`wall_left`、`wall_right`、`card_bg`、`card_border`、`ink`、`ink_muted` など）を上書きできます。
- **カスタムパレットの追加**：`custom_palettes` に独自パレット辞書を追加し、`default_palette` にその名前を指定します。

### 2. タイトル画面の背景（2 通りの方法）
- **方法 A（純 SVG ステージを使用）**：`theme.json` の `"main_menu_bg": ""` のまま、`colors.wall_left` / `colors.wall_right` と `options.show_motifs` を調整します。
- **方法 B（カスタム画像に差し替え）**：`1920×1080` 画像（PNG/WebP/JPG/SVG）を `game/gui/` または `game/images/backgrounds/` に配置し、`game/config/theme.json` で指定します：
  ```json
  "options": {
    "main_menu_bg": "gui/main_menu.png",
    "sync_sub_bg": true
  }
  ```
  - `"sync_sub_bg": true` にすると、**環境設定・セーブ／ロード・バックログ・CG ギャラリー・音楽室・シーン回想・フローチャート・実績などの全サブ画面**にも自動的に `main_menu_bg` が背景として同期されます。

### 3. タイトル表記（テキスト または ロゴ画像）
`game/project/00_project_config.rpy` を編集します：
- **テキストタイトル**：`PROJECT_TITLE`（中国語）、`PROJECT_TITLE_JA`（日本語）、`PROJECT_TITLE_EN`（英語）を変更し、`theme.json` の `options.title_font` でフォントを指定できます。
- **ロゴ画像**：透過 PNG を `game/gui/logo.png` に配置し、以下を設定します：
  ```renpy
  define PROJECT_SHOW_LOGO_IMAGE = True
  define PROJECT_LOGO_IMAGE = "gui/logo.png"
  define PROJECT_SHOW_MAIN_MENU_TITLE_TEXT = False
  ```

---

## 三、CG・音楽室・シーン回想・フローチャート・実績・クレジットのカスタマイズ

業務データはすべて **`game/project/00_project_config.rpy`** に集約されています：

### 1. CG ギャラリー（`PROJECT_CG_ENTRIES`）
```renpy
define PROJECT_CG_ENTRIES = [
    ("CG01", _("放課後の屋上"), "images/cg/cg_01.png", "cg_01"),
    ("CG02", _("苺のアフタヌーンティー"), ["images/cg/cg_02_a.png", "images/cg/cg_02_b.png"], "cg_02"),
]
```
- シナリオ内で `show cg_01` を実行すると自動解放され、`$ unlock_cg("CG01")` で手動解放も可能です。

### 2. 音楽室（`PROJECT_MUSIC_TRACKS`）
```renpy
define PROJECT_MUSIC_TRACKS = [
    (_("パステルの朝"), "audio/bgm/bgm_01.ogg", _("作曲者名")),
]
```
- `.ogg` / `.mp3` / `.wav` / `.opus` に対応（`.ogg` 推奨）。シナリオ再生時に自動解放されます。

### 3. シーン回想（`PROJECT_MEMORIES`）
```renpy
define PROJECT_MEMORIES = [
    {"id": "mem_01", "chapter": _("序章"), "title": _("初めての出会い"), "desc": _("屋上での出会い"), "label": "ch01_rooftop", "thumb": "images/backgrounds/rooftop.png"},
]
```
- 該当 `label` 通過または `$ unlock_memory("mem_01")` で解放され、Ren'Py の `Replay` で安全に再生されます。

### 4. フローチャート（`PROJECT_FLOWCHART`）
```renpy
define PROJECT_FLOWCHART = {
    "title": _("フローチャート"),
    "subtitle": _("解放済みノードをクリックしてジャンプ"),
    "canvas_size": (1620, 740),
    "nodes": [
        {"id": "fc_pro", "title": _("序章"), "subtitle": _("共通ルート"), "label": "start", "x": 80, "y": 290, "color": "#EA5C91", "always_unlocked": True},
    ],
    "edges": [],
}
```
- `$ unlock_flowchart_node("fc_pro")` で解放します。

### 5. 実績システム（`PROJECT_ACHIEVEMENTS`）
```renpy
define PROJECT_ACHIEVEMENTS = [
    {"id": "ach_start", "steam": "ACH_START", "title": _("初対面"), "desc": _("新しい物語を始める。"), "hidden": False},
]
```
- 即時解放：`$ grant_achievement("ach_start", show_toast=True)`
- 進捗型実績（`"stat_max": 10` を指定）：`$ progress_achievement("ach_id", current_val)`

### 6. クレジットとゲーム説明（3 言語 Markdown データ駆動対応）
テンプレートは **3 言語 Markdown の自動読み込み** に対応しており、画面言語を切り替えるとリアルタイムに切り替わります（リリース時に自動ベイク）：
- **クレジット**：`game/config/credits.md`（中国語）、`game/config/credits.ja.md`（日本語）、`game/config/credits.en.md`（英語）
- **ゲーム説明**：`game/config/manual.md`（中国語）、`game/config/manual.ja.md`（日本語）、`game/config/manual.en.md`（英語）

### 7. キャラクター別ボイス音量・アイコン・サンプルボイス試聴（`PROJECT_VOICE_CAST`）
```renpy
define PROJECT_VOICE_CAST = [
    ("yume", _("桜井 夢"), "images/characters/yume/avatar.png", _("サンプル CV A"), "audio/voice/sample_yume.wav"),
]
```
- アイコンは `128×128` 透過 PNG を推奨（未配置時はデフォルトベクターアイコンを表示）。
- サンプル音声を `game/audio/voice/` に配置すると、環境設定 → 音声 の「▶ 試聴」ボタンで該当チャンネル `voice_<tag>` から再生できます。

### 8. 会話画面のオプション UI（左上シーン HUD・右側フロートクイックバー）
`game/config/features.json` の `"ui"` で制御します：
```json
"ui": {
  "show_story_hud": false,
  "show_side_quick_menu": true,
  "side_quick_buttons": ["hide", "voice", "log"]
}
```
- 左上 HUD 更新：`$ set_story_hud("8月29日 (土)", "sunny", _("放課後の屋上"), theme="day")`
- `side_quick_buttons` で指定可能な ID：`"hide"` / `"voice"` / `"log"` / `"qsave"` / `"auto"` / `"skip"`

### 9. シナリオ（`.rpy`）からの解放 API クイックリファレンス
```renpy
label ch01_example:
    show cg_01
    $ unlock_cg("CG01")
    play music "audio/bgm/bgm_01_pastel_morning.wav"
    $ mark_music(0)
    $ unlock_memory("mem_01")
    $ unlock_flowchart_node("fc_pro")
    $ grant_achievement("ach_start", show_toast=True)
    $ progress_achievement("ach_collect_10", 3)
    $ set_story_hud("8月29日 (土)", "sunny", _("放課後の屋上"), theme="day")
```

---

## 四、アセット配置ディレクトリ一覧

| 種別 | 配置パス | 推奨形式・サイズ | 備考 |
| :--- | :--- | :--- | :--- |
| **タイトル背景** | `game/gui/main_menu.png` | PNG / WebP, `1920×1080` | `theme.json` で `"main_menu_bg"` に指定 |
| **タイトルロゴ** | `game/gui/logo.png` | 透過 PNG, 幅 `600~900px` | `PROJECT_SHOW_LOGO_IMAGE = True` |
| **ウィンドウアイコン** | `game/gui/window_icon.png` | PNG, `256×256` | アプリ・タスクバーアイコン |
| **CG イラスト** | `game/images/cg/` | PNG / WebP, `1920×1080` | `PROJECT_CG_ENTRIES` 用 |
| **背景画像** | `game/images/backgrounds/` | PNG / WebP, `1920×1080` | `scene bg xxx`・回想サムネイル |
| **立ち絵** | `game/images/characters/<tag>/` | 透過 PNG | `<衣装>_<ポーズ>_<表情>.png` |
| **BGM** | `game/audio/bgm/` | OGG / WAV / MP3 | `PROJECT_MUSIC_TRACKS`・`play music` |
| **効果音 SE** | `game/audio/se/` | OGG / WAV | `play sound` |
| **ボイス** | `game/audio/voice/` | OGG / WAV | `voice_map.rpy`・サンプル試聴 |
| **フォント** | `game/fonts/` | OTF / TTF | `theme.json` の `title_font` / `body_font` |

---

## 五、多言語（i18n）システムの使用方法

多言語システムは独立した設定可能モジュールで、**デフォルトで有効（`enabled: true`）** です。単言語作品の場合は `game/config/features.json` で `"enabled": false` に設定すると、設定画面の言語項目と起動時言語選択画面が自動的に非表示になります。

1. **設定方法**：`game/config/features.json`（または開発モードの「環境設定 → 開発・機能」）で調整します：
   ```json
   "i18n": {
     "enabled": true,
     "show_language_select": false,
     "default_language": "zh",
     "languages": [
       { "label": "简体中文", "renpy_code": null, "ui_code": "zh", "enabled": true },
       { "label": "日本語", "renpy_code": "japanese", "ui_code": "ja", "enabled": true },
       { "label": "English", "renpy_code": "english", "ui_code": "en", "enabled": true }
     ]
   }
   ```
   - 初回起動時に言語選択画面を表示したい場合は `"show_language_select": true` にします。
2. **3 言語ドキュメント同期**：`game/config/manual(.ja|.en).md` と `game/config/credits(.ja|.en).md` は言語切替に連動して自動表示されます。
3. **テキスト規約**：すべての UI・シナリオ原文は単一言語 `_("...")` で記述し、複数言語を 1 文字列に混在させないでください。
4. **翻訳ファイルの管理**：Ren'Py ランチャーの「翻訳の生成（Generate Translations）」を実行し、`game/tl/japanese/` と `game/tl/english/` の翻訳を更新します。
5. **リリース前検証**：`.\tools\prepare_release.ps1 -Clean` を実行し、コンパイルと lint にエラーがないことを確認します。
