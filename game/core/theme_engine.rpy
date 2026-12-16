# ==============================================================================
# AVGTemplate Modular Theme Engine (Template-Owned)
# ==============================================================================
# 将「模板逻辑层 (game/core/)」与「主题视觉层 (game/theme/)」彻底解耦：
# - 主题包只需在 game/theme/ 中注册色板 (register_theme_palette) 与配置项，
#   用户即可在游戏内实时切换色板、修改圆角/阴影/装饰/字体等自定义参数。
# - 所有 SVG 缓存自动按 (当前色板ID, 自定义版本号) 隔离，实时换肤零残影。
# - 提供通用的说话人配色解析 (resolve_speaker_style) 与 Ren'Py Action 封装。

init -7 python:

    import re as _te_re

    THEME_PALETTES = {}
    THEME_PALETTE_ORDER = []
    THEME_DEFAULT_OPTIONS = {
        "card_radius": 18,
        "button_radius": 999,
        "shadow_offset": 6,
        "border_width": 2.5,
        "show_stripes": True,
        "show_motifs": True,
        "show_particles": True,
        "show_pixel_monsters": True,
        "dialogue_style": "pastel_card",
        "quick_menu_style": "pastel_bar",
    }
    THEME_OPTIONS = dict(THEME_DEFAULT_OPTIONS)
    _THEME_SVG_CACHE = {}
    _THEME_REV = 0
    THEME_PALETTE_HOOKS = []

    def register_theme_palette_hook(fn):
        """注册主题色板/颜色变更回调，供主题层同步更新 Ren'Py style.* 属性并重建样式。"""
        if callable(fn) and fn not in THEME_PALETTE_HOOKS:
            THEME_PALETTE_HOOKS.append(fn)

    def _theme_bump_rev():
        global _THEME_REV
        _THEME_REV += 1
        _THEME_SVG_CACHE.clear()

    def register_theme_palette(palette_id, spec):
        """注册一套主题色板。spec 为颜色字典，建议包含 name_jp/name_en/name_zh 等元信息。"""
        if not palette_id or not isinstance(spec, dict):
            return
        entry = dict(spec)
        entry["id"] = palette_id
        THEME_PALETTES[palette_id] = entry
        if palette_id not in THEME_PALETTE_ORDER:
            THEME_PALETTE_ORDER.append(palette_id)

    def list_theme_palettes():
        """按注册顺序返回所有可用色板字典列表。"""
        return [THEME_PALETTES[pid] for pid in THEME_PALETTE_ORDER if pid in THEME_PALETTES]

    def get_active_palette_id():
        """获取当前生效色板 ID（优先 persistent，其次项目默认，其次首个注册色板）。"""
        pid = getattr(persistent, "theme_palette_id", None)
        if pid and pid in THEME_PALETTES:
            return pid
        proj_default = getattr(store, "PROJECT_THEME_DEFAULT_PALETTE", None)
        if proj_default and proj_default in THEME_PALETTES:
            return proj_default
        if THEME_PALETTE_ORDER:
            return THEME_PALETTE_ORDER[0]
        return "default"

    def get_theme_palette(palette_id=None):
        """返回指定或当前生效的色板字典，并合并用户覆盖项 PROJECT_THEME_OVERRIDES['colors']。"""
        pid = palette_id or get_active_palette_id()
        base = dict(THEME_PALETTES.get(pid, {}))
        overrides = getattr(store, "PROJECT_THEME_OVERRIDES", None)
        if isinstance(overrides, dict):
            color_ov = overrides.get("colors")
            if isinstance(color_ov, dict):
                base.update(color_ov)
        user_colors = getattr(persistent, "theme_user_colors", None)
        if isinstance(user_colors, dict):
            base.update(user_colors)
        base.setdefault("id", pid)
        return base

    def theme_color(key, fallback="#3A2C4A", palette_id=None):
        """按 token 名称读取当前主题色，支持项目与玩家实时覆盖。"""
        pal = get_theme_palette(palette_id)
        val = pal.get(key)
        return val if val else fallback

    def theme_char_color(index, fallback=None):
        """读取多角色主题色板中的第 index 个色相（循环安全）。"""
        pal = get_theme_palette()
        colors = pal.get("char_colors") or []
        if colors:
            return colors[int(index) % len(colors)]
        return fallback or theme_color("primary", "#F4689B")

    def register_theme_options(defaults):
        """由主题包在 init 阶段声明默认可定制参数。"""
        if isinstance(defaults, dict):
            THEME_OPTIONS.update(defaults)

    def theme_option(key, fallback=None):
        """读取主题可定制参数（优先级：persistent.theme_options > PROJECT_THEME_OVERRIDES > THEME_OPTIONS > fallback）。"""
        p_opts = getattr(persistent, "theme_options", None)
        if isinstance(p_opts, dict) and key in p_opts and p_opts[key] is not None:
            return p_opts[key]
        overrides = getattr(store, "PROJECT_THEME_OVERRIDES", None)
        if isinstance(overrides, dict):
            opt_ov = overrides.get("options")
            if isinstance(opt_ov, dict) and key in opt_ov and opt_ov[key] is not None:
                return opt_ov[key]
        if key in THEME_OPTIONS:
            return THEME_OPTIONS[key]
        return fallback

    def set_theme_option(key, value):
        """在运行时修改主题参数并自动刷新 SVG 缓存与界面。"""
        if not isinstance(getattr(persistent, "theme_options", None), dict):
            persistent.theme_options = {}
        persistent.theme_options[key] = value
        _theme_bump_rev()
        renpy.restart_interaction()

    def reset_theme_customization():
        """将玩家自定义的主题色板与参数恢复为项目默认值。"""
        persistent.theme_palette_id = getattr(store, "PROJECT_THEME_DEFAULT_PALETTE", None)
        persistent.theme_options = {}
        persistent.theme_user_colors = {}
        _theme_bump_rev()
        theme_apply_gui_tokens()
        renpy.restart_interaction()

    def theme_apply_gui_tokens(palette_id=None):
        """将当前色板同步到 Ren'Py 原生 gui.* 颜色令牌，确保未覆写控件也保持配色一致。"""
        pal = get_theme_palette(palette_id)
        if not pal:
            return
        mapping = {
            "primary": "accent_color",
            "ink": "text_color",
            "ink_muted": "idle_small_color",
            "secondary": "hover_color",
            "primary_dark": "selected_color",
            "card_border": "muted_color",
            "stripe_a": "hover_muted_color",
        }
        for tok, gui_attr in mapping.items():
            if tok in pal and hasattr(gui, gui_attr):
                setattr(gui, gui_attr, pal[tok])
        if "ink" in pal:
            gui.interface_text_color = pal["ink"]
            gui.idle_color = pal["ink"]
            gui.choice_button_text_idle_color = pal["ink"]
            gui.choice_button_text_hover_color = pal["ink"]
        for _hook in list(THEME_PALETTE_HOOKS):
            try:
                _hook(pal)
            except Exception:
                pass
        try:
            style.rebuild()
        except Exception:
            pass

    def set_theme_palette(palette_id):
        """切换当前生效的主题色板，清空旧单色覆盖与 SVG 缓存并同步 gui 与 style。"""
        if palette_id not in THEME_PALETTES:
            return
        persistent.theme_palette_id = palette_id
        persistent.theme_user_colors = {}
        if isinstance(getattr(store, "PROJECT_THEME_OVERRIDES", None), dict):
            store.PROJECT_THEME_OVERRIDES["colors"] = {}
        _theme_bump_rev()
        theme_apply_gui_tokens(palette_id)
        renpy.restart_interaction()

    def cycle_theme_palette():
        """循环切换到下一套已注册色板。"""
        if len(THEME_PALETTE_ORDER) < 2:
            return
        cur = get_active_palette_id()
        try:
            idx = THEME_PALETTE_ORDER.index(cur)
        except ValueError:
            idx = 0
        nxt = THEME_PALETTE_ORDER[(idx + 1) % len(THEME_PALETTE_ORDER)]
        set_theme_palette(nxt)

    def theme_svg_cached(key, markup_fn_or_str, size):
        """按 (当前色板ID, 修订号, key) 缓存内联 SVG Displayable。
        支持传入字符串或无参 callable（仅在缓存未命中时构建 XML 字符串，显著提速）。"""
        full_key = (get_active_palette_id(), _THEME_REV, key, size)
        disp = _THEME_SVG_CACHE.get(full_key)
        if disp is None:
            markup = markup_fn_or_str() if callable(markup_fn_or_str) else markup_fn_or_str
            disp = svg_inline(markup, size=size)
            _THEME_SVG_CACHE[full_key] = disp
        return disp

    def _strip_renpy_tags(text):
        if not text:
            return ""
        return _te_re.sub(r"\{[^}]*\}", "", str(text)).strip()

    def resolve_speaker_style(who, default_color=None, default_tint=None):
        """通用说话人视觉样式解析器（来自 SummerTrain 提炼并泛型化）。
        按 PROJECT_SPEAKER_STYLES 匹配角色色、名牌底色与徽章标签。"""
        fallback_color = default_color or theme_color("primary", "#F4689B")
        fallback_tint = default_tint or theme_color("card_alt", "#FFF6FA")
        styles = getattr(store, "PROJECT_SPEAKER_STYLES", None) or {}
        if not who:
            return {"color": fallback_color, "tint": fallback_tint, "tag": "default", "monster": 0}
        clean = _strip_renpy_tags(who)
        candidates = [str(who), clean]
        # 也支持按空格或斜杠首段匹配（如 "桜井 ゆめ / Yume"）
        if "/" in clean:
            candidates.append(clean.split("/")[0].strip())
        if " " in clean:
            candidates.append(clean.split(" ")[0].strip())
        for c in candidates:
            if c in styles and isinstance(styles[c], dict):
                entry = dict(styles[c])
                entry.setdefault("color", fallback_color)
                entry.setdefault("tint", fallback_tint)
                entry.setdefault("tag", "default")
                entry.setdefault("monster", 0)
                return entry
        # 按字符串哈希给出稳定的角色色，避免未配置角色全灰
        c_idx = sum(ord(ch) for ch in clean) % 7 if clean else 0
        return {
            "color": theme_char_color(c_idx, fallback_color),
            "tint": fallback_tint,
            "tag": "default",
            "monster": c_idx % 4,
        }

    class SetThemePalette(Action):
        """Ren'Py Action: 切换主题色板并自动高亮选中态。"""
        def __init__(self, palette_id):
            self.palette_id = palette_id

        def __call__(self):
            set_theme_palette(self.palette_id)

        def get_selected(self):
            return get_active_palette_id() == self.palette_id

    class SetThemeOption(Action):
        """Ren'Py Action: 修改主题自定义参数并自动高亮选中态。"""
        def __init__(self, key, value):
            self.key = key
            self.value = value

        def __call__(self):
            set_theme_option(self.key, self.value)

        def get_selected(self):
            return theme_option(self.key) == self.value

    class ToggleThemeOption(Action):
        """Ren'Py Action: 布尔型主题开关。"""
        def __init__(self, key):
            self.key = key

        def __call__(self):
            set_theme_option(self.key, not bool(theme_option(self.key, True)))

        def get_selected(self):
            return bool(theme_option(self.key, True))
