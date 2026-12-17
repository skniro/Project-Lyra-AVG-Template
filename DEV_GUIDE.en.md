# Developer Configuration & Asset Replacement Guide (DEV_GUIDE)

> Language: [简体中文](DEV_GUIDE.md) | [日本語](DEV_GUIDE.ja.md) | **English**

This project uses a **3-Layer Decoupled Architecture**:
- `game/core/`: **Template Core Layer** (auto-updated when syncing the template; do not edit directly)
- `game/theme/`: **Theme Visual Layer** (independent skin module; preserved during template sync)
- `game/config/` + `game/project/`: **Local Config & Project Layer** (primary area for daily game development)

---

## 1. Feature Flags & Dev Mode: `game/config/features.json`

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

- **`dev_mode: true`**: Enables developer mode, revealing visual editor tabs in the in-game Options screen to tweak theme colors, decorative switches, Extra modules, i18n, version, and docs in real time, then save back to `game/config/`.
- **Automatic Release Baking & Exclusion**: Running `.\tools\prepare_release.ps1 -Clean -Distribute` automatically bakes `game/config/*` into a read-only script (forcing `dev_mode = False`) and excludes raw config files via `build.classify("game/config/**", None)`.

---

## 2. Theme Colors, Title Background & Logo Customization

### 1. Palette & Visual Options: `game/config/theme.json`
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
- **Override Any Color**: Set any token in `colors` (`primary`, `secondary`, `wall_left`, `wall_right`, `card_bg`, `card_border`, `ink`, `ink_muted`, etc.).
- **Add Custom Palettes**: Add palette dicts under `custom_palettes` and point `default_palette` to that key.

### 2. Custom Title Screen Background (2 Approaches)
- **Option A (Pure SVG Stage)**: Keep `"main_menu_bg": ""` in `theme.json` and customize `colors.wall_left`, `colors.wall_right`, and `options.show_motifs`.
- **Option B (Custom Image)**: Place a `1920×1080` image (PNG/WebP/JPG/SVG) in `game/gui/` or `game/images/backgrounds/` and set in `game/config/theme.json`:
  ```json
  "options": {
    "main_menu_bg": "gui/main_menu.png",
    "sync_sub_bg": true
  }
  ```
  - When `"sync_sub_bg": true`, **all secondary screens (Options, Save/Load, History, CG Gallery, Music Room, Memories, Flowchart, Achievements)** automatically sync the same background with a soft readability veil.

### 3. Title Display (Text or Logo Image)
Edit `game/project/00_project_config.rpy`:
- **Text Title**: Update `PROJECT_TITLE` (Chinese), `PROJECT_TITLE_JA` (Japanese), and `PROJECT_TITLE_EN` (English), and optionally set `options.title_font` in `theme.json`.
- **Logo Image**: Place a transparent PNG at `game/gui/logo.png` and configure:
  ```renpy
  define PROJECT_SHOW_LOGO_IMAGE = True
  define PROJECT_LOGO_IMAGE = "gui/logo.png"
  define PROJECT_SHOW_MAIN_MENU_TITLE_TEXT = False
  ```

---

## 3. Customizing CGs, Music Room, Memories, Flowchart, Achievements & Credits

All game content definitions live in **`game/project/00_project_config.rpy`**:

### 1. CG Gallery (`PROJECT_CG_ENTRIES`)
```renpy
define PROJECT_CG_ENTRIES = [
    ("CG01", _("After-School Rooftop"), "images/cg/cg_01.png", "cg_01"),
    ("CG02", _("Strawberry Tea"), ["images/cg/cg_02_a.png", "images/cg/cg_02_b.png"], "cg_02"),
]
```
- Unlocks automatically on `show cg_01`, or manually via `$ unlock_cg("CG01")`.

### 2. Music Room (`PROJECT_MUSIC_TRACKS`)
```renpy
define PROJECT_MUSIC_TRACKS = [
    (_("Pastel Morning"), "audio/bgm/bgm_01.ogg", _("Composer Name")),
]
```
- Supports `.ogg` / `.mp3` / `.wav` / `.opus` (`.ogg` recommended). Automatically unlocks when played in-game.

### 3. Scene Memories (`PROJECT_MEMORIES`)
```renpy
define PROJECT_MEMORIES = [
    {"id": "mem_01", "chapter": _("Prologue"), "title": _("First Meeting"), "desc": _("Rooftop encounter"), "label": "ch01_rooftop", "thumb": "images/backgrounds/rooftop.png"},
]
```
- Unlocks upon visiting the label or calling `$ unlock_memory("mem_01")`; replays safely via Ren'Py `Replay`.

### 4. Flowchart (`PROJECT_FLOWCHART`)
```renpy
define PROJECT_FLOWCHART = {
    "title": _("Flowchart"),
    "subtitle": _("Click an unlocked node to jump"),
    "canvas_size": (1620, 740),
    "nodes": [
        {"id": "fc_pro", "title": _("Prologue"), "subtitle": _("Common Route"), "label": "start", "x": 80, "y": 290, "color": "#EA5C91", "always_unlocked": True},
    ],
    "edges": [],
}
```
- Unlock nodes in script with `$ unlock_flowchart_node("fc_pro")`.

### 5. Achievements (`PROJECT_ACHIEVEMENTS`)
```renpy
define PROJECT_ACHIEVEMENTS = [
    {"id": "ach_start", "steam": "ACH_START", "title": _("First Encounter"), "desc": _("Start a new story."), "hidden": False},
]
```
- Instant unlock: `$ grant_achievement("ach_start", show_toast=True)`
- Progress-based (with `"stat_max": 10`): `$ progress_achievement("ach_id", current_val)`

### 6. Credits & Game Manual (Tri-Lingual Markdown Data-Driven)
The template automatically loads **3-language Markdown docs** and switches them live whenever the UI language changes (also auto-baked on release):
- **Credits**: `game/config/credits.md` (Chinese), `game/config/credits.ja.md` (Japanese), `game/config/credits.en.md` (English)
- **Game Manual**: `game/config/manual.md` (Chinese), `game/config/manual.ja.md` (Japanese), `game/config/manual.en.md` (English)

### 7. Per-Character Voice Volume, Avatars & Sample Playback (`PROJECT_VOICE_CAST`)
```renpy
define PROJECT_VOICE_CAST = [
    ("yume", _("Yume Sakurai"), "images/characters/yume/avatar.png", _("Sample VA A"), "audio/voice/sample_yume.wav"),
]
```
- Recommended avatar format: `128×128` transparent PNG (falls back to a vector avatar if omitted).
- Place sample clips in `game/audio/voice/`; clicking the preview button plays on channel `voice_<tag>` honoring the character's slider.

### 8. Optional Dialogue Widgets: Top-Left Story HUD & Side Quick Menu
Controlled in `game/config/features.json` under `"ui"`:
```json
"ui": {
  "show_story_hud": false,
  "show_side_quick_menu": true,
  "side_quick_buttons": ["hide", "voice", "log"]
}
```
- Update HUD in script: `$ set_story_hud("Aug 29 (Sat)", "sunny", _("After-School Rooftop"), theme="day")`
- Supported `side_quick_buttons` IDs: `"hide"`, `"voice"`, `"log"`, `"qsave"`, `"auto"`, `"skip"`.

### 9. In-Script Unlock API Quick Reference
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
    $ set_story_hud("Aug 29 (Sat)", "sunny", _("After-School Rooftop"), theme="day")
```

---

## 4. Asset Directory Overview

| Asset Type | Path | Recommended Format & Size | Notes |
| :--- | :--- | :--- | :--- |
| **Title Background** | `game/gui/main_menu.png` | PNG / WebP, `1920×1080` | Set `"main_menu_bg"` in `theme.json` |
| **Title Logo** | `game/gui/logo.png` | Transparent PNG, `600–900px` wide | `PROJECT_SHOW_LOGO_IMAGE = True` |
| **Window Icon** | `game/gui/window_icon.png` | PNG, `256×256` | Window & taskbar icon |
| **CG Art** | `game/images/cg/` | PNG / WebP, `1920×1080` | Used by `PROJECT_CG_ENTRIES` |
| **Backgrounds** | `game/images/backgrounds/` | PNG / WebP, `1920×1080` | Used by `scene bg xxx` & thumbnails |
| **Character Sprites** | `game/images/characters/<tag>/` | Transparent PNG | `<outfit>_<pose>_<expr>.png` |
| **BGM** | `game/audio/bgm/` | OGG / WAV / MP3 | `PROJECT_MUSIC_TRACKS` / `play music` |
| **SFX** | `game/audio/se/` | OGG / WAV | `play sound` |
| **Voice** | `game/audio/voice/` | OGG / WAV | `voice_map.rpy` & voice samples |
| **Fonts** | `game/fonts/` | OTF / TTF | `title_font` / `body_font` in `theme.json` |

---

## 5. Multi-Language (i18n) System

The i18n module is configurable and **enabled by default (`enabled: true`)**. For single-language projects, set `"enabled": false` in `game/config/features.json` to automatically hide language selectors in Options and on startup.

1. **Configuration**: Edit `game/config/features.json` (or toggle in Options → Dev Features):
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
   - Set `"show_language_select": true` to show the startup language picker on first launch.
2. **Tri-Lingual Markdown Sync**: `game/config/manual(.ja|.en).md` and `game/config/credits(.ja|.en).md` automatically switch with the active UI language.
3. **String Hygiene**: Keep every source string in a single language `_("...")` without mixing languages in one string.
4. **Maintaining Translations**: Run Ren'Py Launcher → *Generate Translations* and maintain `game/tl/japanese/` and `game/tl/english/`.
5. **Pre-Release Check**: Run `.\tools\prepare_release.ps1 -Clean` to verify compile & lint with 0 errors.
