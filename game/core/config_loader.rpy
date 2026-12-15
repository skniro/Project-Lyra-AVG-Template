# ==============================================================================
# AVGTemplate Local JSON Config Loader (Template-Owned)
# ==============================================================================
# 自动读取工程内数据化配置文件：
#   - game/config/features.json : Extra 子功能开关 + 可选 i18n 多语言模块配置
#   - game/config/theme.json    : 主题默认色板、自定义颜色、圆角/装饰参数与追加色板
# 开发者可直接编辑 JSON 文件定制功能与视觉，无需修改任何模板或主题 .rpy 源码。
# ==============================================================================

init -9 python:

    import json as _cfg_json

    def _load_game_json(rel_path):
        try:
            if not renpy.loadable(rel_path):
                return None
            with renpy.file(rel_path) as f:
                raw = f.read().decode("utf-8-sig")
                data = _cfg_json.loads(raw)
                return data if isinstance(data, dict) else None
        except Exception:
            return None

    def is_i18n_enabled():
        """检查多语言 (i18n) 模块是否开启（默认关闭）。"""
        return bool(getattr(store, "PROJECT_I18N_ENABLED", False))

    # 1. 读取 game/config/features.json
    _feat_cfg = _load_game_json("config/features.json")
    if isinstance(_feat_cfg, dict):
        _ext = _feat_cfg.get("extras")
        if isinstance(_ext, dict):
            if not isinstance(getattr(store, "PROJECT_EXTRAS_FEATURES", None), dict):
                PROJECT_EXTRAS_FEATURES = {}
            PROJECT_EXTRAS_FEATURES.update(_ext)

        _i18n = _feat_cfg.get("i18n")
        if isinstance(_i18n, dict):
            PROJECT_I18N_ENABLED = bool(_i18n.get("enabled", False))
            PROJECT_ENABLE_LANGUAGE_SELECT = bool(
                PROJECT_I18N_ENABLED and _i18n.get("show_language_select", False)
            )
            _langs = _i18n.get("languages")
            if isinstance(_langs, list) and _langs:
                _parsed_langs = []
                for _item in _langs:
                    if isinstance(_item, dict):
                        _parsed_langs.append((
                            _item.get("label", ""),
                            _item.get("renpy_code", None),
                            _item.get("ui_code", "zh"),
                            bool(_item.get("enabled", True)),
                        ))
                if _parsed_langs:
                    PROJECT_LANGUAGES = _parsed_langs

    # 2. 读取 game/config/theme.json
    _theme_cfg = _load_game_json("config/theme.json")
    if isinstance(_theme_cfg, dict):
        if _theme_cfg.get("default_palette"):
            PROJECT_THEME_DEFAULT_PALETTE = _theme_cfg["default_palette"]
        if "allow_runtime_switch" in _theme_cfg:
            PROJECT_THEME_ALLOW_RUNTIME_SWITCH = bool(_theme_cfg["allow_runtime_switch"])

        _ov = {}
        if isinstance(_theme_cfg.get("colors"), dict) and _theme_cfg["colors"]:
            _ov["colors"] = dict(_theme_cfg["colors"])
        if isinstance(_theme_cfg.get("options"), dict) and _theme_cfg["options"]:
            _ov["options"] = dict(_theme_cfg["options"])
        if _ov:
            if not isinstance(getattr(store, "PROJECT_THEME_OVERRIDES", None), dict):
                PROJECT_THEME_OVERRIDES = {}
            for _k, _v in _ov.items():
                if isinstance(PROJECT_THEME_OVERRIDES.get(_k), dict):
                    PROJECT_THEME_OVERRIDES[_k].update(_v)
                else:
                    PROJECT_THEME_OVERRIDES[_k] = _v

        _cp = _theme_cfg.get("custom_palettes")
        if isinstance(_cp, dict) and _cp:
            if not isinstance(getattr(store, "PROJECT_THEME_PALETTES", None), dict):
                PROJECT_THEME_PALETTES = {}
            PROJECT_THEME_PALETTES.update(_cp)
