# 开发者配置指南（DEV_GUIDE）

本模板通过 **`game/config/` 下的本地 JSON 配置文件** 实现功能开关与主题定制，开发者无需改动 `game/core/`（模板逻辑层）或 `game/theme/`（主题表现层）源码即可完成绝大多数定制。

---

## 1. 功能开关配置：`game/config/features.json`

在 `game/config/features.json` 中可按需开启/关闭 **Extra 鉴赏模块** 与 **多语言（i18n）模块**：

```json
{
  "extras": {
    "cg_gallery": true,
    "music_room": true,
    "memories": true,
    "flowchart": true,
    "achievements": true,
    "ending_stamps": false,
    "world_map": false
  },
  "i18n": {
    "enabled": false,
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

### 字段说明
- `dev_mode`：**开发模式开关**。设为 `true` 时，游戏内「系统设置 → 开发配置」标签页可见，开发者可直接在游戏内可视化调整 Extra 子模块开关、i18n 开关与主题色板/装饰参数，并点击「保存到本地配置文件」直接写回 `game/config/*.json`。
- **发布版自动写死与屏蔽**：执行 `.\tools\prepare_release.ps1 -Clean -Distribute` 打包时，构建脚本会自动将 `game/config/*.json` 烘焙为只读脚本（强制 `dev_mode = False`），并通过 `build.classify("game/config/**", None)` 自动屏蔽原始 JSON 文件，确保发布版配置写死且玩家不可再修改。
- `extras.*`：设为 `true` 时，对应入口会显示在「鉴赏总览 / 主页第 2 页」并计入总收集率；设为 `false` 时自动隐藏且不计入统计。
- `i18n.enabled`：**默认 `false`（关闭）**。关闭时不弹出首次启动语言选择页，且隐藏设置页中的语言切换项。

---

## 2. 主题配色与外观定制：`game/config/theme.json`

开发者可直接修改 `game/config/theme.json` 自定义颜色、圆角、阴影、装饰元素，甚至追加全新色板：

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
    "show_pixel_monsters": true
  },
  "custom_palettes": {}
}
```

### 常用定制方式
1. **切换默认色板**：修改 `default_palette`（如 `"macaron"`、`"mint"`、`"lavender"`）。
2. **微调单个或多个颜色**：在 `colors` 中填写任意色板 token（如 `primary`、`secondary`、`wall_left`、`wall_right`、`card_bg`、`card_border`、`ink`、`ink_muted`），保存后重启游戏即生效。
3. **调整外观参数**：在 `options` 中修改 `card_radius`（卡片圆角）、`shadow_offset`（投影偏移）、`show_stripes`（斜纹底纹）、`show_motifs`（新月/星星/弹簧/双色球）、`show_pixel_monsters`（像素小怪兽）、`show_particles`（漂浮粒子）。
4. **新增自定义色板**：在 `custom_palettes` 中按内置色板字段格式新增一个键（例如 `"sakura_night": { ... }`），并将 `default_palette` 设为该键名。
5. **禁止玩家游戏内换肤**：将 `allow_runtime_switch` 设为 `false`。

---

## 3. 可选多语言（i18n）系统使用说明

本模板的多语言系统作为独立可选模块提供，**默认关闭**。若项目需要支持多语言（如中文 / 日文 / 英文），按以下步骤开启与维护：

### 第一步：开启模块
编辑 `game/config/features.json`：
```json
"i18n": {
  "enabled": true,
  "show_language_select": true,
  "default_language": "zh",
  "languages": [
    { "label": "简体中文", "renpy_code": null, "ui_code": "zh", "enabled": true },
    { "label": "日本語", "renpy_code": "japanese", "ui_code": "ja", "enabled": true },
    { "label": "English", "renpy_code": "english", "ui_code": "en", "enabled": true }
  ]
}
```
- `show_language_select: true`：首次启动游戏时自动弹出语言选择页；玩家之后也可在 **系统设置 -> 系统 -> 游戏语言** 中随时切换。
- 只想开放部分语言时，将对应语言条目的 `"enabled"` 设为 `false` 即可。

### 第二步：在剧本与界面中遵循单一语言规范
- 源文本统一使用 `_("中文文案")` 包裹，**不要把中/日/英混写在同一条按钮文本里**（中文环境下只显示中文，日文环境下只显示日文，英文环境下只显示英文）。

### 第三步：生成与维护翻译文件（`game/tl/<lang>/`）
1. 在 Ren'Py 启动器中选择当前项目 → 点击 **生成翻译文件（Generate Translations）**，输入目标语言代码（如 `japanese` 或 `english`）。
2. 在生成的 `game/tl/japanese/`、`game/tl/english/` 目录中填写对应译文：
   - `strings.rpy` / `template_ui.rpy`：界面按钮、菜单标题与系统提示译文；
   - `project_strings.rpy`：项目标题、角色名、CG/BGM/成就名称等业务文案译文；
   - `script.rpy` / `chapters/*.rpy`：剧情对白译文。
3. 运行 `.\tools\prepare_release.ps1 -Clean` 完成编译与静态检查。
