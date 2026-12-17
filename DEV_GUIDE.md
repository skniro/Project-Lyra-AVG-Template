# 开发者配置与素材替换指南（DEV_GUIDE）

> 语言版本：**简体中文** | [日本語](DEV_GUIDE.ja.md) | [English](DEV_GUIDE.en.md)

本工程采用 **三层解耦架构**：
- `game/core/`：**模板核心层**（同步模板时自动更新，请勿直接修改）
- `game/theme/`：**主题视觉层**（独立皮肤模块，同步模板时不覆盖）
- `game/config/` + `game/project/`：**本地配置与项目业务层**（开发者日常主要修改区域）

---

## 一、功能开关与开发模式：`game/config/features.json`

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

- **`dev_mode: true`**：开启开发模式，游戏内「系统设置 → 开发配置」标签页可见，可直接在界面内实时调整主题色板、装饰开关、Extra 子模块与 i18n 开关，并点击 **「保存到本地配置文件 (JSON)」** 写回 `game/config/*.json`。
- **发布版自动写死与屏蔽**：运行 `.\tools\prepare_release.ps1 -Clean -Distribute` 打包时，会自动将 `game/config/*.json` 烘焙为只读脚本（强制 `dev_mode = False`），并通过 `build.classify("game/config/**", None)` 自动屏蔽原始 JSON 文件，确保发布版不可再被篡改。

---

## 二、主题颜色、主页背景与标题自定义

### 1. 配色与外观参数：`game/config/theme.json`
```json
{
  "default_palette": "macaron",
  "allow_runtime_switch": true,
  "colors": {
    "primary": "#EA5C91",
    "wall_left": "#FFE4EE",
    "wall_right": "#E2F4FF"
  },
  "options": {
    "card_radius": 20,
    "button_radius": 999,
    "shadow_offset": 6,
    "border_width": 2.4,
    "show_stripes": true,
    "show_motifs": true,
    "show_particles": true,
    "main_menu_bg": ""
  },
  "custom_palettes": {}
}
```
- **切换预设色板**：将 `default_palette` 改为 `"macaron"` / `"mint"` / `"lavender"`。
- **修改任意颜色**：在 `colors` 中覆盖任意 token（如 `primary`、`secondary`、`wall_left`、`wall_right`、`card_bg`、`card_border`、`ink`、`ink_muted`）。
- **追加自定义色板**：在 `custom_palettes` 中按内置色板字段新增色板字典，并将 `default_palette` 指向该名称。

### 2. 自定义主页背景（两种方式）
- **方式 A（使用纯 SVG 马卡龙舞台）**：保持 `theme.json` 中 `"main_menu_bg": ""`，直接修改 `colors.wall_left` / `colors.wall_right` 与 `options.show_motifs` 即可自由换色。
- **方式 B（替换为自定义图片背景）**：将 `1920×1080` 图片（PNG/WebP/JPG/SVG）放入 `game/gui/` 或 `game/images/backgrounds/`，在 `game/config/theme.json` 中设置：
  ```json
  "options": {
    "main_menu_bg": "gui/main_menu.png",
    "sync_sub_bg": true
  }
  ```
  - 当 `"sync_sub_bg": true` 时，**系统设置、存档/读档、对话履历、CG 相册、音乐室、场景回想、流程图、成就等所有二级界面**也会自动同步使用 `main_menu_bg` 作为底图（并自动叠加柔和柔白阅读遮罩，确保高对比易读）；也可在开发模式「系统设置 → 开发·外观」中一键开关。

### 3. 自定义主页标题（文字标题 或 LOGO 图片）
编辑 `game/project/00_project_config.rpy`：
- **文字标题**：修改 `PROJECT_TITLE`（中文）、`PROJECT_TITLE_JA`（日文）、`PROJECT_TITLE_EN`（英文），并可在 `theme.json` 的 `options.title_font` 指定自定义字体（如 `"fonts/MyTitleFont.otf"`）。
- **LOGO 图片标题**：将透明底 LOGO 图片放到 `game/gui/logo.png`，并设置：
  ```renpy
  define PROJECT_SHOW_LOGO_IMAGE = True
  define PROJECT_LOGO_IMAGE = "gui/logo.png"
  define PROJECT_SHOW_MAIN_MENU_TITLE_TEXT = False
  ```

---

## 三、CG、音乐室、场景回想、流程图、成就与制作人员自定义

所有业务内容数据均集中在 **`game/project/00_project_config.rpy`**，无需修改界面脚本：

### 1. CG 相册（`PROJECT_CG_ENTRIES`）
- **格式**：`(cg_id, 标题, 图片路径或路径列表, 剧情show标签)`
  ```renpy
  define PROJECT_CG_ENTRIES = [
      ("CG01", _("放学后的天台"), "images/cg/cg_01.png", "cg_01"),
      # 多差分示例：
      ("CG02", _("草莓下午茶"), ["images/cg/cg_02_a.png", "images/cg/cg_02_b.png"], "cg_02"),
  ]
  ```
- **解锁方式**：剧情中执行 `show cg_01` 会自动解锁，也可手动调用 `$ unlock_cg("CG01")`。

### 2. 音乐室（`PROJECT_MUSIC_TRACKS`）
- **格式**：`(曲目名, 音频文件路径, 作曲/署名)`
  ```renpy
  define PROJECT_MUSIC_TRACKS = [
      (_("粉彩清晨"), "audio/bgm/bgm_01.ogg", _("作曲者名")),
  ]
  ```
- 支持 `.ogg` / `.mp3` / `.wav` / `.opus`，推荐 `.ogg`。剧情中播放对应路径时会自动标记已收听。

### 3. 场景回想（`PROJECT_MEMORIES`）
- **格式**：字典列表，包含 `id`、`chapter`、`title`、`desc`、`label`（对应剧情中的 `label xxx:`），可选 `thumb` 缩略图路径：
  ```renpy
  define PROJECT_MEMORIES = [
      {"id": "mem_01", "chapter": _("序幕"), "title": _("初次相遇"), "desc": _("天台初遇"), "label": "ch01_rooftop", "thumb": "images/backgrounds/rooftop.png"},
  ]
  ```
- 剧情经过该 `label` 或调用 `$ unlock_memory("mem_01")` 后解锁，点击后以 Ren'Py `Replay` 安全重播。

### 4. 剧情流程图（`PROJECT_FLOWCHART`）
- 在 `nodes` 中配置每个章节节点的 `id`、`title`、`subtitle`、`label`（跳转目标）、坐标 `(x, y)`、`color`、`always_unlocked`（可选）：
  ```renpy
  define PROJECT_FLOWCHART = {
      "title": _("剧情流程图"),
      "subtitle": _("点击已解锁节点可快速跳转"),
      "canvas_size": (1620, 740),
      "nodes": [
          {"id": "fc_pro", "title": _("序幕"), "subtitle": _("共通线"), "label": "start", "x": 80, "y": 290, "color": "#EA5C91", "always_unlocked": True},
      ],
      "edges": [],
  }
  ```
- 剧情中调用 `$ unlock_flowchart_node("fc_pro")` 解锁节点。

### 5. 成就系统（`PROJECT_ACHIEVEMENTS`）
- **配置**：
  ```renpy
  define PROJECT_ACHIEVEMENTS = [
      {"id": "ach_start", "steam": "ACH_START", "title": _("初遇"), "desc": _("开始新故事。"), "hidden": False},
  ]
  ```
- **剧情内触发**：
  - 立即解锁并弹出右上角通知：`$ grant_achievement("ach_start", show_toast=True)`
  - 累计进度类成就（需在字典里加 `"stat_max": 10`）：`$ progress_achievement("ach_id", current_val)`

### 6. 制作人员与说明文案（支持三语 Markdown 文档数据化！）
除了在 `00_project_config.rpy` 中配置外，模板已内置 **三语 Markdown 自动加载**（随界面语言实时切换，发布打包时自动烘焙进只读配置）：
- **制作人员名单**：编辑 `game/config/credits.md`（简体中文）、`game/config/credits.ja.md`（日本語）、`game/config/credits.en.md`（English）：
  ```markdown
  ## 核心制作
  - 作品名称：我的视觉小说
  - 企划・剧本：作者名
  - 角色立绘：画师名
  ```
- **游戏说明文案**：编辑 `game/config/manual.md`（简体中文）、`game/config/manual.ja.md`（日本語）、`game/config/manual.en.md`（English）：
  ```markdown
  ## 简介
  这是一款边阅读故事边前进的视觉小说。

  ## 操作键位
  - Enter / Space / 左键：推进对话与确认选择

  ## 分支说明
  在关键选项处做出决定，收集属于你的回忆画面与旋律。

  ## 游玩提示
  - 1. 在剧情分支处做出不同选择，可以体验多条角色路线与结局。
  ```

### 7. 角色独立语音音量条、头像与示例配音试听（`PROJECT_VOICE_CAST`）
在 `game/project/00_project_config.rpy` 中配置 `PROJECT_VOICE_CAST`，每位角色会自动在 **系统设置 → 语音** 中生成「人物头像 + 独立音量条 + 示例配音试听按钮」：
```renpy
define PROJECT_VOICE_CAST = [
    # 格式：(角色tag, 显示名称, 头像图片路径或None, CV署名, 示例配音音频路径)
    ("yume", _("樱井 梦"), "images/characters/yume/avatar.png", _("示例配音 A"), "audio/voice/sample_yume.wav"),
    # 也支持字典写法：
    # {"tag": "sora", "name": _("水濑 苍"), "portrait": "images/characters/sora/avatar.png", "actor": _("示例配音 B"), "sample": "audio/voice/sample_sora.ogg"},
]
```
- **头像图片**：推荐 `128×128` 透明底或圆角 PNG，放入 `game/images/characters/<tag>/avatar.png`（若暂未放图或填 `None`，主题会自动显示默认矢量头像占位）。
- **示例配音音频**：将 `.ogg` / `.wav` / `.mp3` 试听音频放入 `game/audio/voice/`（如 `game/audio/voice/sample_yume.wav`），点击「▶ 试听」会直接在该角色的独立语音通道 `voice_<tag>` 上播放，并实时响应左侧独立音量条。

### 8. 对话界面可选部件：左上角场景 HUD 与右侧悬浮快捷栏

这两项部件均在 **`game/config/features.json` 的 `"ui"` 字段**（或开发模式 **系统设置 → 开发·功能**）中控制，发布打包后自动写死：

```json
"ui": {
  "show_story_hud": false,
  "show_side_quick_menu": true,
  "side_quick_buttons": ["hide", "voice", "log"]
}
```

#### (1) 左上角日期 / 天气 / 地点 HUD（`show_story_hud`）
- **开启方式**：在 `features.json` 中设 `"show_story_hud": true`，或在开发模式「系统设置 → 开发·功能」中开启 **「左上角场景 HUD」** 并保存。
- **剧情中设置内容**：调用 `$ set_story_hud(date_text, weather, location, theme)`：
  ```renpy
  # 参数说明：
  #   date_text : 日期文本，如 "8月29日 (土)"（可留空 ""）
  #   weather   : 天气图标，支持 "sunny"（晴天）/ "rain"（雨天）/ "night"（星空夜）或留空 ""
  #   location  : 场景地点名称，如 _("放学后的天台")
  #   theme     : 底部色带色调，支持 "day"（晴空蓝）/ "dusk"（暖黄）/ "night"（深紫夜）
  $ set_story_hud("8月29日 (土)", "sunny", _("放学后的天台"), theme="day")

  # 隐藏当前场景的 HUD（传全空字符串即可）：
  $ set_story_hud("", "", "", theme="day")
  ```

#### (2) 右侧悬浮快捷栏（`show_side_quick_menu` 与 `side_quick_buttons`）
- **`show_side_quick_menu`**：控制是否显示对话界面右侧悬浮卡片（`true` 显示 / `false` 隐藏）。
- **`side_quick_buttons`**：自由勾选要显示的按钮列表与顺序，支持以下 ID：
  - `"hide"`：隐藏界面
  - `"voice"`：重听语音
  - `"log"`：对话履历
  - `"qsave"`：快速保存
  - `"auto"`：自动播放
  - `"skip"`：快进

### 9. 在剧情脚本（`.rpy`）中解锁 CG / 音乐 / 回想 / 流程图 / 成就速查

在 `game/script.rpy` 或 `game/chapters/*.rpy` 中直接调用以下模板内置接口即可（解锁状态自动持久化保存，跨周目保留）：

```renpy
label ch01_example:
    # 1. 解锁 CG（两种方式：show 同名标签自动解锁，或手动调用 unlock_cg）
    show cg_01
    $ unlock_cg("CG01")

    # 2. 解锁音乐室曲目（play music 对应路径自动解锁，或手动按索引解锁）
    play music "audio/bgm/bgm_01_pastel_morning.wav"
    $ mark_music(0)  # 索引从 0 开始

    # 3. 解锁场景回想（对应 PROJECT_MEMORIES 中的 id）
    $ unlock_memory("mem_01")

    # 4. 解锁剧情流程图节点（对应 PROJECT_FLOWCHART["nodes"] 中的 id）
    $ unlock_flowchart_node("fc_pro")

    # 5. 解锁成就（show_toast=True 会在右上角弹出成就解锁提示）
    $ grant_achievement("ach_start", show_toast=True)

    # 6. 累计进度类成就（需在 PROJECT_ACHIEVEMENTS 中配置 "stat_max": N）
    $ progress_achievement("ach_collect_10", 3)

    # 7. 更新左上角场景时间/地点 HUD
    $ set_story_hud("8月29日 (土)", "sunny", _("放学后的天台"), theme="day")
```

---

## 四、素材文件存放目录一览（方便直接替换）

| 素材类别 | 存放路径 | 推荐格式与尺寸 | 说明 |
| :--- | :--- | :--- | :--- |
| **主页背景图** | `game/gui/main_menu.png` | PNG / WebP，`1920×1080` | 在 `theme.json` 设置 `"main_menu_bg": "gui/main_menu.png"` 启用 |
| **标题 LOGO** | `game/gui/logo.png` | 透明底 PNG，宽约 `600~900px` | 在 `00_project_config.rpy` 设置 `PROJECT_SHOW_LOGO_IMAGE = True` |
| **窗口图标** | `game/gui/window_icon.png` | PNG，`256×256` | 游戏窗口与任务栏图标 |
| **CG 插画** | `game/images/cg/` | PNG / WebP，`1920×1080` | 供 `PROJECT_CG_ENTRIES` 与剧情 `show` 调用 |
| **场景背景图** | `game/images/backgrounds/` | PNG / WebP，`1920×1080` | 剧情 `scene bg xxx` 与回想缩略图 |
| **角色立绘** | `game/images/characters/<角色tag>/` | 透明底 PNG | 命名规范：`<服装>_<姿势>_<表情>.png`，在 `characters.rpy` 注册 |
| **背景音乐 BGM** | `game/audio/bgm/` | OGG / WAV / MP3 | 供 `PROJECT_MUSIC_TRACKS` 与剧情 `play music` 调用 |
| **音效 SE** | `game/audio/se/` | OGG / WAV | 剧情 `play sound` 调用 |
| **角色语音** | `game/audio/voice/` | OGG / WAV | 在 `game/project/voice_map.rpy` 映射自动语音 |
| **自定义字体** | `game/fonts/` | OTF / TTF | 在 `theme.json` 的 `options.title_font` / `body_font` 指定路径 |

---

## 五、多语言（i18n）系统使用说明

多语言系统为独立可配置模块，**默认开启（`enabled: true`）**；如制作单语作品，可随时在 `game/config/features.json` 中设为 `"enabled": false`（关闭后会自动隐藏设置中的语言选项与开屏语言选择页）。

1. **配置模块**：编辑 `game/config/features.json`（或在开发模式下通过「系统设置 → 开发·功能」勾选并保存）：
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
   - 如希望首次启动弹出开屏语言选择页，将 `"show_language_select"` 设为 `true`。
2. **三语文档同步**：`game/config/manual(.ja|.en).md` 与 `game/config/credits(.ja|.en).md` 会随界面语言切换自动同步显示。
3. **文案规范**：所有界面与剧本源文案使用单一语言 `_("中文")` 编写，不要把多语言混写在同一条字符串中；切换语言后中文纯中文、日文纯日文、英文纯英文。
4. **生成与维护译文**：在 Ren'Py 启动器执行「生成翻译文件（Generate Translations）」，分别在 `game/tl/japanese/`、`game/tl/english/` 下补充 `theme_ui.rpy`、`project_strings.rpy` 及剧情翻译文件。
5. **发布校验**：运行 `.\tools\prepare_release.ps1 -Clean` 完成编译与静态检查。
