# ==============================================================================
# AVGTemplate Core Defaults (Template-Owned — 请勿在业务项目中直接修改)
# ==============================================================================
# 本文件在 init -10 阶段设置回退默认值，避免与 game/project/ 中的 define 冲突。
# 具体项目请在 game/project/00_project_config.rpy 与 01_options_project.rpy 中覆盖。

init -10 python:

    PROJECT_TITLE = _("新视觉小说项目")
    PROJECT_TITLE_EN = "AVG PROJECT"
    PROJECT_TITLE_JA = "新規ビジュアルノベル"

    PROJECT_I18N_ENABLED = False
    PROJECT_ENABLE_LANGUAGE_SELECT = False
    PROJECT_LANGUAGES = [
        ("日本語", "japanese", "ja", True),
        ("English", "english", "en", False),
        (_("简体中文"), None, "zh", True),
    ]

    PROJECT_SHOW_LOGO_IMAGE = True
    PROJECT_LOGO_IMAGE = "gui/logo.png"
    PROJECT_SHOW_MAIN_MENU_TITLE_TEXT = True
    PROJECT_BUILD_DATE = None

    PROJECT_MANUAL_INTRO = _("这是一款边阅读故事边前进的视觉小说。\n按照途中玩家所作的选择，故事会变得不一样。")
    PROJECT_MANUAL_BRANCH_INFO = _("故事会在关键选项处产生分支，\n根据玩家的决定进入不同的剧情路线。")
    PROJECT_MANUAL_CONTROLS = [
        ("Enter / Space / 左键", _("推进对话与确认选择")),
        ("Ctrl / Tab", _("快进已读对话 / 切换快进")),
        ("Esc / 右键", _("打开游戏内中转菜单")),
        ("滚轮向上 / PageUp", _("打开对话履历")),
        ("H 键", _("隐藏或显示对话框")),
    ]
    PROJECT_MANUAL_TIPS = [
        _("1. 在剧情分支处做出不同选择，可以体验多条角色路线与结局。"),
        _("2. 随时可使用「保存」与「快速保存」记录进度，并通过「对话履历」重温台词。"),
        _("3. 可在「系统设置」中自由调整文字速度、音量与界面外观。"),
    ]
    PROJECT_MANUAL_EXTRA_PAGES = []

    PROJECT_MUSIC_SUBTITLE = _("BGM")

    PROJECT_CREDITS_PAGES = [
        [
            (_("作品名称"), _("新视觉小说项目")),
            (_("企划・剧本・程序"), _("待补充")),
        ],
        [
            (_("角色配音与音频署名"), _("暂无配音与音频署名信息，接入音频素材后在此补充。")),
        ],
        [
            (_("引擎"), _("Ren'Py [renpy.version_only]")),
            (_("模板"), _("AVGTemplate")),
        ],
    ]

    PROJECT_CG_ENTRIES = []
    PROJECT_MUSIC_TRACKS = []
    PROJECT_VOICE_CAST = []
    PROJECT_AUTO_VOICE_MAP = {}
    PROJECT_IMAGE_OFFSETS = {}

    # SPRB 风格扩展系统数据（由项目侧在 game/project/00_project_config.rpy 配置）
    PROJECT_MEMORIES = []
    PROJECT_ACHIEVEMENTS = []
    PROJECT_SHOW_ACHIEVEMENT_TOAST = True
    PROJECT_ENDING_STAMPS = []
    PROJECT_SPEAKER_STYLES = {}
    PROJECT_FLOWCHART = {
        "title": "CHART",
        "subtitle": _("剧情分支流程图"),
        "canvas_size": (1520, 740),
        "columns": [],
        "nodes": [],
        "edges": [],
    }
    PROJECT_MAPS = {}

    # Extra 鉴赏各子功能开关（项目可在 00_project_config.rpy 中按需开启/关闭）
    PROJECT_EXTRAS_FEATURES = {
        "cg_gallery": True,
        "music_room": True,
        "memories": True,
        "flowchart": True,
        "achievements": True,
        "ending_stamps": False,
        "world_map": False,
    }

    # 扩展导航与内容页面
    PROJECT_MAIN_MENU_EXTRA_ITEMS = []
    PROJECT_EXTRA_CARDS = []
    PROJECT_CONTENT_PAGES = {}

    PROJECT_CHARACTER_LAYOUT = {
        "npc_tags": set(),
        "npc_large_tags": set(),
        "main_left_tag": None,
        "main_right_tag": None,
    }

    # 模块化主题引擎默认配置（具体主题包可在 game/theme/ 中注册色板与参数，
    # 业务项目可在 game/project/00_project_config.rpy 中通过 PROJECT_THEME_OVERRIDES 微调）
    PROJECT_THEME_NAME = "default"
    PROJECT_THEME_PALETTES = {}
    PROJECT_THEME_DEFAULT_PALETTE = None
    PROJECT_THEME_OVERRIDES = {}
    PROJECT_THEME_ALLOW_RUNTIME_SWITCH = True

    PROJECT_BUILD_ARCHIVE = False
    PROJECT_BUILD_ARCHIVE_NAME = "archive"
    PROJECT_BUILD_ARCHIVE_PATTERNS = [
        "game/images/**",
        "game/audio/**",
        "game/fonts/**",
        "game/chapters/**",
        "game/core/**",
        "game/api/**",
        "game/project/**",
    ]
    PROJECT_EXTRA_BUILD_EXCLUDES = []
