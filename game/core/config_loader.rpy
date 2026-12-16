# ==============================================================================
# AVGTemplate Local JSON Config Loader & Dev-Mode Editor (Template-Owned)
# ==============================================================================
# 运行机制：
#   1. 本地开发期：读取 game/config/features.json 与 game/config/theme.json。
#      当 features.json 中 "dev_mode": true 时，允许在「系统设置 -> 开发配置」中
#      可视化调整 Extra 开关、i18n 开关与主题外观，并一键写回本地 JSON 文件。
#   2. 发布编译期：tools/prepare_release.ps1 自动运行 tools/bake_config.py 将两份
#      JSON 烘焙为只读的 game/core/_baked_release_config.rpy（强制 dev_mode=False），
#      同时通过 build.classify("game/config/**", None) 自动屏蔽原始 JSON 文件，
#      确保发布版本配置写死、不可被玩家或外部文件篡改。
# ==============================================================================

init -9 python:

    import builtins as _cfg_builtins
    import io as _cfg_io
    import json as _cfg_json
    import os as _cfg_os
    _PY_DICT = _cfg_builtins.dict
    _PY_LIST = _cfg_builtins.list

    PROJECT_DEV_MODE = False
    PROJECT_STEAM_ENABLED = False
    PROJECT_UI_FEATURES = {
        "show_story_hud": False,
        "show_side_quick_menu": True,
        "side_quick_buttons": ["hide", "voice", "log"],
    }

    def _load_game_text(rel_path):
        try:
            disk_path = _cfg_os.path.join(config.gamedir, *rel_path.split("/"))
            if _cfg_os.path.isfile(disk_path):
                with _cfg_io.open(disk_path, "r", encoding="utf-8-sig") as f:
                    return f.read()
        except Exception:
            pass
        try:
            if renpy.loadable(rel_path):
                with renpy.open_file(rel_path) as f:
                    return f.read().decode("utf-8-sig")
        except Exception:
            pass
        return None

    def _load_game_json(rel_path):
        raw = _load_game_text(rel_path)
        if not raw:
            return None
        try:
            data = _cfg_json.loads(raw)
            return data if isinstance(data, _PY_DICT) else None
        except Exception:
            return None

    def is_baked_release():
        return bool(getattr(store, "BAKED_RELEASE_CONFIG", False))

    def is_dev_config_mode():
        """仅在非发布烘焙版且 features.json 开启 dev_mode 时返回 True。"""
        return (not is_baked_release()) and bool(getattr(store, "PROJECT_DEV_MODE", False))

    def is_i18n_enabled():
        """检查多语言 (i18n) 模块是否开启（默认关闭）。"""
        return bool(getattr(store, "PROJECT_I18N_ENABLED", False))

    def is_steam_feature_enabled():
        """检查 Steam 集成模块是否开启（默认关闭）。"""
        return bool(getattr(store, "PROJECT_STEAM_ENABLED", False))

    def is_ui_feature_enabled(key, default=False):
        """检查对话界面可选部件（如左上角场景 HUD、右侧悬浮快捷栏）是否开启。"""
        cfg = getattr(store, "PROJECT_UI_FEATURES", None)
        if isinstance(cfg, _PY_DICT) and key in cfg:
            return bool(cfg[key])
        return bool(default)

    def get_side_quick_buttons():
        """返回右侧悬浮快捷栏启用的按钮 ID 列表。"""
        cfg = getattr(store, "PROJECT_UI_FEATURES", None)
        if isinstance(cfg, _PY_DICT):
            btns = cfg.get("side_quick_buttons")
            if isinstance(btns, _PY_LIST):
                return list(btns)
        return ["hide", "voice", "log"]

    def _apply_features_dict(cfg):
        if not isinstance(cfg, _PY_DICT):
            return
        if not is_baked_release():
            store.PROJECT_DEV_MODE = bool(cfg.get("dev_mode", False))
        else:
            store.PROJECT_DEV_MODE = False
        store.PROJECT_STEAM_ENABLED = bool(cfg.get("steam", False))
        if cfg.get("version") is not None and str(cfg.get("version")).strip():
            store.PROJECT_VERSION_OVERRIDE = str(cfg.get("version")).strip()
        if "build_date" in cfg:
            _bd = str(cfg.get("build_date") or "").strip()
            store.PROJECT_BUILD_DATE_OVERRIDE = _bd if _bd else None

        _ext = cfg.get("extras")
        if isinstance(_ext, _PY_DICT):
            if not isinstance(getattr(store, "PROJECT_EXTRAS_FEATURES", None), _PY_DICT):
                store.PROJECT_EXTRAS_FEATURES = {}
            store.PROJECT_EXTRAS_FEATURES.update(_ext)

        _ui = cfg.get("ui")
        if isinstance(_ui, _PY_DICT):
            if not isinstance(getattr(store, "PROJECT_UI_FEATURES", None), _PY_DICT):
                store.PROJECT_UI_FEATURES = {}
            store.PROJECT_UI_FEATURES.update(_ui)

        _i18n = cfg.get("i18n")
        if isinstance(_i18n, _PY_DICT):
            store.PROJECT_I18N_ENABLED = bool(_i18n.get("enabled", False))
            store.PROJECT_ENABLE_LANGUAGE_SELECT = bool(
                store.PROJECT_I18N_ENABLED and _i18n.get("show_language_select", False)
            )
            _langs = _i18n.get("languages")
            if isinstance(_langs, _PY_LIST) and _langs:
                _parsed = []
                for _item in _langs:
                    if isinstance(_item, _PY_DICT):
                        _parsed.append((
                            _item.get("label", ""),
                            _item.get("renpy_code", None),
                            _item.get("ui_code", "zh"),
                            bool(_item.get("enabled", True)),
                        ))
                if _parsed:
                    store.PROJECT_LANGUAGES = _parsed

    def _apply_theme_dict(cfg):
        if not isinstance(cfg, _PY_DICT):
            return
        if cfg.get("default_palette"):
            store.PROJECT_THEME_DEFAULT_PALETTE = cfg["default_palette"]
        if "allow_runtime_switch" in cfg:
            store.PROJECT_THEME_ALLOW_RUNTIME_SWITCH = bool(cfg["allow_runtime_switch"])

        _ov = {}
        if isinstance(cfg.get("colors"), _PY_DICT) and cfg["colors"]:
            _ov["colors"] = dict(cfg["colors"])
        if isinstance(cfg.get("options"), _PY_DICT) and cfg["options"]:
            _ov["options"] = dict(cfg["options"])
        if _ov:
            if not isinstance(getattr(store, "PROJECT_THEME_OVERRIDES", None), _PY_DICT):
                store.PROJECT_THEME_OVERRIDES = {}
            for _k, _v in _ov.items():
                if isinstance(store.PROJECT_THEME_OVERRIDES.get(_k), _PY_DICT):
                    store.PROJECT_THEME_OVERRIDES[_k].update(_v)
                else:
                    store.PROJECT_THEME_OVERRIDES[_k] = _v

        _cp = cfg.get("custom_palettes")
        if isinstance(_cp, _PY_DICT) and _cp:
            if not isinstance(getattr(store, "PROJECT_THEME_PALETTES", None), _PY_DICT):
                store.PROJECT_THEME_PALETTES = {}
            store.PROJECT_THEME_PALETTES.update(_cp)

    def _parse_credits_md(md_text):
        """解析 game/config/credits.md 为 PROJECT_CREDITS_PAGES 结构。
        支持：## 分组标题、- 职务：署名 / - 职务: 署名 / | 职务 | 署名 |。"""
        if not md_text:
            return None
        pages = []
        current = []
        for raw in md_text.splitlines():
            line = raw.strip()
            if not line or line.startswith("# "):
                continue
            if line.startswith("## "):
                if current:
                    pages.append(current)
                    current = []
                continue
            if line.startswith(("- ", "* ")):
                body = line[2:].strip()
                if "：" in body:
                    k, v = body.split("：", 1)
                    current.append((k.strip(), v.strip()))
                elif ":" in body:
                    k, v = body.split(":", 1)
                    current.append((k.strip(), v.strip()))
                else:
                    current.append(("", body))
            elif line.startswith("|") and line.endswith("|"):
                parts = [p.strip() for p in line.strip("|").split("|")]
                if len(parts) >= 2 and not all(set(p) <= set("-: ") for p in parts):
                    current.append((parts[0], parts[1]))
        if current:
            pages.append(current)
        return pages if pages else None

    def _parse_manual_md(md_text):
        """解析 game/config/manual.md 为 {intro, controls, branch, tips}。"""
        if not md_text:
            return None
        sections = {"controls": [], "tips": []}
        cur_key = "intro"
        buf = []

        def _flush():
            if not buf:
                return
            if cur_key in ("intro", "branch"):
                sections[cur_key] = "\n".join(buf).strip()
            elif cur_key == "controls":
                for raw_l in buf:
                    s_l = raw_l.strip()
                    if s_l.startswith(("- ", "* ")):
                        body = s_l[2:].strip()
                        if "：" in body:
                            k, v = body.split("：", 1)
                            sections["controls"].append((k.strip(), v.strip()))
                        elif ":" in body:
                            k, v = body.split(":", 1)
                            sections["controls"].append((k.strip(), v.strip()))
            elif cur_key == "tips":
                for raw_l in buf:
                    s_l = raw_l.strip()
                    if s_l.startswith(("- ", "* ")):
                        sections["tips"].append(s_l[2:].strip())
                    elif s_l:
                        sections["tips"].append(s_l)
            del buf[:]

        for raw in md_text.splitlines():
            line = raw.rstrip()
            s = line.strip()
            if s.startswith("# "):
                continue
            if s.startswith("## "):
                _flush()
                heading = s[3:].strip().lower()
                if any(w in heading for w in ("键位", "操作", "control", "key")):
                    cur_key = "controls"
                elif any(w in heading for w in ("分支", "branch", "route")):
                    cur_key = "branch"
                elif any(w in heading for w in ("提示", "tip", "note")):
                    cur_key = "tips"
                else:
                    cur_key = "intro"
                continue
            buf.append(line)
        _flush()
        return sections if sections else None

    def _apply_markdown_docs(credits_md, manual_md):
        _cpages = _parse_credits_md(credits_md)
        if _cpages:
            store.PROJECT_CREDITS_PAGES = _cpages
        _mdoc = _parse_manual_md(manual_md)
        if _mdoc:
            if _mdoc.get("intro"):
                store.PROJECT_MANUAL_INTRO = _mdoc["intro"]
            if _mdoc.get("branch"):
                store.PROJECT_MANUAL_BRANCH_INFO = _mdoc["branch"]
            if _mdoc.get("controls"):
                store.PROJECT_MANUAL_CONTROLS = _mdoc["controls"]
            if _mdoc.get("tips"):
                store.PROJECT_MANUAL_TIPS = _mdoc["tips"]

    # 启动装配：发布烘焙配置优先（写死不可改）；开发期读取本地 JSON 与 Markdown
    if is_baked_release():
        _apply_features_dict(getattr(store, "BAKED_FEATURES_CONFIG", None))
        _apply_theme_dict(getattr(store, "BAKED_THEME_CONFIG", None))
        _apply_markdown_docs(
            getattr(store, "BAKED_CREDITS_MD", None),
            getattr(store, "BAKED_MANUAL_MD", None),
        )
    else:
        _apply_features_dict(_load_game_json("config/features.json"))
        _apply_theme_dict(_load_game_json("config/theme.json"))
        _apply_markdown_docs(
            _load_game_text("config/credits.md"),
            _load_game_text("config/manual.md"),
        )

    # 开发期设置内可视化编辑辅助函数（发布版中 is_dev_config_mode() 恒为 False）
    def dev_toggle_extra(key):
        if not is_dev_config_mode():
            return
        if not isinstance(getattr(store, "PROJECT_EXTRAS_FEATURES", None), _PY_DICT):
            store.PROJECT_EXTRAS_FEATURES = {}
        store.PROJECT_EXTRAS_FEATURES[key] = not bool(store.PROJECT_EXTRAS_FEATURES.get(key, True))
        renpy.restart_interaction()

    def dev_toggle_ui_feature(key):
        if not is_dev_config_mode():
            return
        if not isinstance(getattr(store, "PROJECT_UI_FEATURES", None), _PY_DICT):
            store.PROJECT_UI_FEATURES = {}
        store.PROJECT_UI_FEATURES[key] = not bool(store.PROJECT_UI_FEATURES.get(key, False))
        renpy.restart_interaction()

    def dev_toggle_side_quick_btn(btn_id):
        if not is_dev_config_mode():
            return
        if not isinstance(getattr(store, "PROJECT_UI_FEATURES", None), _PY_DICT):
            store.PROJECT_UI_FEATURES = {}
        cur = list(get_side_quick_buttons())
        if btn_id in cur:
            cur.remove(btn_id)
        else:
            cur.append(btn_id)
        store.PROJECT_UI_FEATURES["side_quick_buttons"] = cur
        renpy.restart_interaction()

    def dev_toggle_i18n():
        if not is_dev_config_mode():
            return
        store.PROJECT_I18N_ENABLED = not bool(getattr(store, "PROJECT_I18N_ENABLED", False))
        if not store.PROJECT_I18N_ENABLED:
            store.PROJECT_ENABLE_LANGUAGE_SELECT = False
        renpy.restart_interaction()

    def dev_toggle_steam():
        if not is_dev_config_mode():
            return
        store.PROJECT_STEAM_ENABLED = not bool(getattr(store, "PROJECT_STEAM_ENABLED", False))
        renpy.restart_interaction()

    def dev_toggle_i18n_select():
        if not is_dev_config_mode():
            return
        store.PROJECT_ENABLE_LANGUAGE_SELECT = not bool(getattr(store, "PROJECT_ENABLE_LANGUAGE_SELECT", False))
        if store.PROJECT_ENABLE_LANGUAGE_SELECT:
            persistent.language_chosen = False
            renpy.save_persistent()
        renpy.restart_interaction()

    def dev_toggle_lang_item(ui_code):
        if not is_dev_config_mode():
            return
        updated = []
        for _lbl, _rcode, _ucode, _en in getattr(store, "PROJECT_LANGUAGES", []):
            updated.append((_lbl, _rcode, _ucode, (not _en) if _ucode == ui_code else _en))
        store.PROJECT_LANGUAGES = updated
        renpy.restart_interaction()

    def dev_toggle_runtime_switch():
        if not is_dev_config_mode():
            return
        store.PROJECT_THEME_ALLOW_RUNTIME_SWITCH = not bool(getattr(store, "PROJECT_THEME_ALLOW_RUNTIME_SWITCH", True))
        renpy.restart_interaction()

    def dev_set_color_override(key, hex_val):
        if not is_dev_config_mode() or not key:
            return
        val = (hex_val or "").strip()
        if not val.startswith("#") or len(val) not in (4, 7, 9):
            renpy.notify(_("请输入合法的十六进制色值，如 #EA5C91"))
            return
        if not isinstance(getattr(persistent, "theme_user_colors", None), _PY_DICT):
            persistent.theme_user_colors = {}
        persistent.theme_user_colors[key] = val
        if not isinstance(getattr(store, "PROJECT_THEME_OVERRIDES", None), _PY_DICT):
            store.PROJECT_THEME_OVERRIDES = {}
        store.PROJECT_THEME_OVERRIDES.setdefault("colors", {})[key] = val
        if hasattr(store, "_theme_bump_rev"):
            _theme_bump_rev()
        if hasattr(store, "theme_apply_gui_tokens"):
            theme_apply_gui_tokens()
        renpy.restart_interaction()

    def dev_clear_color_overrides():
        if not is_dev_config_mode():
            return
        persistent.theme_user_colors = {}
        if isinstance(getattr(store, "PROJECT_THEME_OVERRIDES", None), _PY_DICT):
            store.PROJECT_THEME_OVERRIDES["colors"] = {}
        if hasattr(store, "_theme_bump_rev"):
            _theme_bump_rev()
        if hasattr(store, "theme_apply_gui_tokens"):
            theme_apply_gui_tokens()
        renpy.restart_interaction()

    def dev_add_credit_row(role="", name=""):
        if not is_dev_config_mode():
            return
        pages = list(getattr(store, "PROJECT_CREDITS_PAGES", []) or [])
        if not pages:
            pages = [[]]
        pages[-1] = list(pages[-1]) + [(role or _("新职务"), name or _("待填写"))]
        store.PROJECT_CREDITS_PAGES = pages
        renpy.restart_interaction()

    def dev_remove_credit_row(page_idx, row_idx):
        if not is_dev_config_mode():
            return
        pages = [list(p) for p in (getattr(store, "PROJECT_CREDITS_PAGES", []) or [])]
        if 0 <= page_idx < len(pages) and 0 <= row_idx < len(pages[page_idx]):
            pages[page_idx].pop(row_idx)
            pages = [p for p in pages if p]
            store.PROJECT_CREDITS_PAGES = pages
            renpy.restart_interaction()

    def dev_update_credit_row(page_idx, row_idx, role, name):
        if not is_dev_config_mode():
            return
        pages = [list(p) for p in (getattr(store, "PROJECT_CREDITS_PAGES", []) or [])]
        if 0 <= page_idx < len(pages) and 0 <= row_idx < len(pages[page_idx]):
            pages[page_idx][row_idx] = (role, name)
            store.PROJECT_CREDITS_PAGES = pages
            renpy.restart_interaction()

    def dev_save_local_configs():
        """将当前在设置内调整的全部配置写回 game/config/{features.json,theme.json,credits.md,manual.md}。"""
        if not is_dev_config_mode():
            return
        try:
            cfg_dir = _cfg_os.path.join(config.gamedir, "config")
            if not _cfg_os.path.isdir(cfg_dir):
                _cfg_os.makedirs(cfg_dir)

            # 1. 保存 features.json
            langs_out = []
            for _lbl, _rcode, _ucode, _en in getattr(store, "PROJECT_LANGUAGES", []):
                langs_out.append({
                    "label": _lbl,
                    "renpy_code": _rcode,
                    "ui_code": _ucode,
                    "enabled": bool(_en),
                })
            feat_data = {
                "dev_mode": True,
                "version": str(getattr(config, "version", "0.1.0") or "0.1.0").strip(),
                "build_date": str(getattr(store, "PROJECT_BUILD_DATE", "") or "").strip(),
                "steam": is_steam_feature_enabled(),
                "extras": dict(getattr(store, "PROJECT_EXTRAS_FEATURES", {})),
                "ui": {
                    "show_story_hud": is_ui_feature_enabled("show_story_hud", False),
                    "show_side_quick_menu": is_ui_feature_enabled("show_side_quick_menu", True),
                    "side_quick_buttons": list(get_side_quick_buttons()),
                },
                "i18n": {
                    "enabled": bool(getattr(store, "PROJECT_I18N_ENABLED", False)),
                    "show_language_select": bool(getattr(store, "PROJECT_ENABLE_LANGUAGE_SELECT", False)),
                    "default_language": "zh",
                    "languages": langs_out,
                },
            }
            with _cfg_io.open(_cfg_os.path.join(cfg_dir, "features.json"), "w", encoding="utf-8") as f:
                _cfg_json.dump(feat_data, f, ensure_ascii=False, indent=2)
            if feat_data["i18n"]["enabled"] and feat_data["i18n"]["show_language_select"]:
                persistent.language_chosen = False
                renpy.save_persistent()

            # 2. 保存 theme.json（含色板、颜色覆盖与全部外观参数）
            old_theme = _load_game_json("config/theme.json") or {}
            opts_merged = dict(getattr(store, "THEME_OPTIONS", {}))
            p_opts = getattr(persistent, "theme_options", None)
            if isinstance(p_opts, _PY_DICT):
                opts_merged.update(p_opts)
            safe_opts = {k: v for k, v in opts_merged.items() if isinstance(v, (bool, int, float, str))}

            colors_merged = dict(old_theme.get("colors", {}))
            ov_cols = (getattr(store, "PROJECT_THEME_OVERRIDES", None) or {}).get("colors")
            if isinstance(ov_cols, _PY_DICT):
                colors_merged.update(ov_cols)
            u_cols = getattr(persistent, "theme_user_colors", None)
            if isinstance(u_cols, _PY_DICT):
                colors_merged.update(u_cols)

            theme_data = {
                "default_palette": get_active_palette_id() if hasattr(store, "get_active_palette_id") else old_theme.get("default_palette", "macaron"),
                "allow_runtime_switch": bool(getattr(store, "PROJECT_THEME_ALLOW_RUNTIME_SWITCH", True)),
                "colors": colors_merged,
                "options": safe_opts,
                "custom_palettes": dict(old_theme.get("custom_palettes", {})),
            }
            with _cfg_io.open(_cfg_os.path.join(cfg_dir, "theme.json"), "w", encoding="utf-8") as f:
                _cfg_json.dump(theme_data, f, ensure_ascii=False, indent=2)

            # 3. 保存 credits.md
            cr_lines = ["# 制作人员名单", ""]
            for _pi, _pg in enumerate(getattr(store, "PROJECT_CREDITS_PAGES", []) or []):
                cr_lines.append("## 分组 %d" % (_pi + 1))
                for _r, _n in _pg:
                    cr_lines.append("- %s：%s" % (_r, _n))
                cr_lines.append("")
            with _cfg_io.open(_cfg_os.path.join(cfg_dir, "credits.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(cr_lines))

            # 4. 保存 manual.md（完整 4 段数据化内容）
            m_lines = [
                "# 游戏说明",
                "",
                "## 简介",
                str(getattr(store, "PROJECT_MANUAL_INTRO", "")),
                "",
                "## 操作键位",
            ]
            for _mk, _mv in (getattr(store, "PROJECT_MANUAL_CONTROLS", []) or []):
                m_lines.append("- %s：%s" % (_mk, _mv))
            m_lines.extend([
                "",
                "## 分支说明",
                str(getattr(store, "PROJECT_MANUAL_BRANCH_INFO", "")),
                "",
                "## 游玩提示",
            ])
            for _mt in (getattr(store, "PROJECT_MANUAL_TIPS", []) or []):
                m_lines.append("- %s" % _mt)
            m_lines.append("")
            with _cfg_io.open(_cfg_os.path.join(cfg_dir, "manual.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(m_lines))

            renpy.notify(_("已保存全部配置到本地 (JSON / MD)"))
        except Exception as e:
            renpy.notify(_("保存配置失败：") + str(e))


# 在 project/00_project_config.rpy 与 01_options_project.rpy 之后应用版本号、构建日期与 Markdown 文档
# 同时在未启用开屏语言选择时复位 language_chosen，保证日后在 features.json 开启后下次启动必定弹出语言选择屏
init 1 python:
    if not (is_i18n_enabled() and bool(getattr(store, "PROJECT_ENABLE_LANGUAGE_SELECT", False))):
        persistent.language_chosen = False
    if getattr(store, "PROJECT_VERSION_OVERRIDE", None):
        config.version = store.PROJECT_VERSION_OVERRIDE
    if hasattr(store, "PROJECT_BUILD_DATE_OVERRIDE"):
        store.PROJECT_BUILD_DATE = store.PROJECT_BUILD_DATE_OVERRIDE
    if is_baked_release():
        _apply_markdown_docs(
            getattr(store, "BAKED_CREDITS_MD", None),
            getattr(store, "BAKED_MANUAL_MD", None),
        )
    else:
        _apply_markdown_docs(
            _load_game_text("config/credits.md"),
            _load_game_text("config/manual.md"),
        )
