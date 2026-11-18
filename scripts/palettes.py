"""25時、ナイトコードで。全员主题色板 —— 改这个文件就能调整整套皮肤。

结构说明
--------
与 anime-theme 的「一个角色一套皮肤」不同，这里是**一套皮肤 + 四个角色强调色**：

* SKIN 是唯一一套皮肤的基底（夜面深紫黑 / 苍白面灰白，亮暗双主题）；
* CHARACTERS 是四人的强调色组。生成器把强调色层写成 CSS 变量引用
  （var(--nl-accent) 等），插件切换角色时只改这几个变量的值，不用换皮肤。

色值依据（mizuki-design-language 技能包，来源分级见其 references）
----------------------------------------------------------------
* 形象色：奏 #BB6688 / 真冬 #8888CC / 绘名 #CCAA88 / 瑞希 #DDAACC
  （Sekaipedia + 公式カラーコード色表多源互证；SEGA 未发布官方 hex 文档）
* 组合色 #884499（25時深紫）
* 已作废错误值：#E4A8CA（瑞希）、#8889CC（真冬）、#CCAA87（绘名）——不使用
* 全员配色结构同构：深色或苍白大基底 + 小面积点缀；形象色都不是发色
* 配色总纲防呆：**不满屏铺角色色**——角色色只出现在强调层

对比度约束
----------
四个形象色对白底全部低于 AA 4.5（奏 3.91 / 真冬 3.26 / 绘名 2.17 / 瑞希 1.96），
对深底全部合格。所以：
* **暗色模式**：直接用形象色（或按面提亮的变体）；
* **亮色模式**：承载文字的强调色用加深变体（accent_text），形象色只做色块/边框。
"""

# 全皮肤共用
COMMON = dict(
    version="0.1.0",
    author="aklnaaw",
    license="MIT (skin stylesheets); SIL OFL 1.1 (bundled fonts)",
    licenseUrl="https://github.com/aklnaaw/25时、ナイトコードで/blob/main/LICENSE",
    sourceUrl="https://github.com/aklnaaw/25时、ナイトコードで",
    mono="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace",
)

# 中文回退栈：自托管 M PLUS Rounded 1c 的 latin 子集，汉字交给系统圆体/黑体
CJK_ROUND = "'M PLUS Rounded 1c', 'Zen Maru Gothic', 'Noto Sans CJK SC', 'PingFang SC', 'Microsoft YaHei'"

# ---------------------------------------------------------------------------
# 皮肤基底：夜面（暗色）与苍白面（亮色）
#
# 暗色画布取 Gemini 官方深色 #131314——25時住在深夜聊天软件里，这个底色
# 同时是 Gemini 融合侧的共享地面。层级色按 M3 surface-container 阶梯的
# 色调关系（4/10/12/17/22），但往紫调偏：夜面是「紫的黑」，不是纯灰。
#
# 亮色画布是空白 SEKAI 的苍白面：灰白荒原，不是纯白——带一点冷灰紫。
# ---------------------------------------------------------------------------
SKIN = dict(
    id="nightcode",
    order=70,
    name="25時、ナイトコードで。",
    nameEn="Nightcord at 25:00",
    accent="#884499",  # 组合色作为清单识别色（默认强调 = 组合紫）
    tagline="深夜 25 点 · 缎带与碎心 · 聊天软件里的密室",
    description=(
        "以《世界计划》组合 25時、ナイトコードで。为原型的全员主题皮肤。"
        "配色结构遵循组合的官方观感：深夜深紫黑基底 + 小面积角色色点缀，"
        "不满屏铺色。暗色面取 Gemini 官方深色画布 #131314 往紫调偏移，"
        "呼应 25 点的聊天软件世界；亮色面是空白 SEKAI 的苍白灰白荒原，"
        "与暗色形成明暗两面。四人（奏/真冬/绘名/瑞希）的形象色作为强调色组，"
        "由配套插件切换，切换时标记、字标、问候语、渐变终点与强调色一起换。"
        "字体为日系圆体 M PLUS Rounded 1c（OFL，latin 子集自托管），"
        "中文回退到系统圆体栈。"
    ),
    tags=[
        "project-sekai", "pjsk", "25ji", "nightcord", "nightcode",
        "kanade", "mafuyu", "ena", "mizuki", "purple", "night", "anime",
    ],
    fonts=dict(
        display="'M PLUS Rounded 1c', 'Zen Maru Gothic', " + CJK_ROUND + ", sans-serif",
        body="'M PLUS Rounded 1c', " + CJK_ROUND + ", -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
    ),
    font_files=[
        ("M PLUS Rounded 1c", "M+PLUS+Rounded+1c:wght@300;400;500;700", "mplus-rounded"),
        ("JetBrains Mono", "JetBrains+Mono:wght@100..800", "jetbrains-mono"),
    ],
    # 圆角走 M3 标尺的偏大档：圆润是柔软感的来源（Gemini 侧骨架）
    radius=dict(md="8px", lg="14px", xl="20px", pill="28px"),
    # 苍白面（亮色）：空白 SEKAI 的灰白荒原
    # 亮色面按空白 SEKAI 背景采样拉冷：冷雾白画布 + 冷钢蓝层级（Gemini 审查 §B3）
    light=dict(
        canvas="#f6f7fa", soft="#eef0f5", card="#e5e8f0", cream="#d9dde8",
        hairline="#d8dce6", hairline_soft="#e8ebf2",
        ink="#1b1d28", body_strong="#2c2f3f", body="#44485c",
        muted="#62677d", muted_soft="#7f849a",
        accent="#884499", accent_text="#6d3579", accent_active="#884499",
        accent_soft="#efe4f2",
        success="#3f8f6b", warning="#a0761d", error="#c43b52",
    ),
    # 夜面（暗色）：25 点的聊天软件，紫调的黑
    dark=dict(
        canvas="#131114", soft="#1a171d", card="#221d26", cream="#2b2530",
        hairline="#332c3a", hairline_soft="#272129",
        ink="#f3eff5", body_strong="#ded5e2", body="#c0b3c6",
        muted="#9d8da6", muted_soft="#7f7089",
        accent="#884499", accent_text="#c79bd4", accent_active="#d4aadf",
        accent_soft="#2e1738",
        success="#5fc48e", warning="#d9a23c", error="#ff6b84",
    ),
)

# ---------------------------------------------------------------------------
# 四人强调色组
#
# accent      形象色（官方色表口径）——暗色直接用，色块/边框/标记永远用它
# accent_text 亮色模式的文字强调色（加深变体，保 AA）
# dark_text   暗色模式在深底上的文字强调色（形象色偏暗时提亮）
# soft        浅淡底（选中态、行内代码底）
# ---------------------------------------------------------------------------
CHARACTERS = [
    # 每个角色一组**完整专属主题面**（theme_light / theme_dark）：
    # 画布、层级、文字全部往该角色形象色的色温偏——切角色即整套换色。
    # 文字色按各自的画布重新校过对比度（正文 ≥4.5 / 弱文字 ≥3.0）。

    # 宥崎奏：灰粉温。苍白底带暖粉，夜面是深酒红调的黑
    dict(
        id="kanade",
        name="宥崎奏",
        nameEn="Kanade Yoisaki",
        accent="#BB6688",
        accent_text="#9d3f68",
        dark_text="#d98fb0",
        soft="#f4e4ec",
        dark_soft="#33202b",
        # 奏的结构是「苍白基底 + 深红小件」：亮面几乎无彩的冷灰白，
        # 粉只出现在强调层——和瑞希的粉调画布拉开最大距离
        theme_light=dict(
            canvas="#f7f7f8", soft="#efeff1", card="#e4e4e7", cream="#d8d8dc",
            hairline="#dbdbdf", hairline_soft="#ebebed",
            ink="#1a171b", body_strong="#2c2530", body="#443a46",
            muted="#6b5f6c", muted_soft="#847880",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#121013", soft="#191618", card="#201c20", cream="#282328",
            hairline="#302a30", hairline_soft="#242024",
            ink="#f5f1f4", body_strong="#dfd4dc", body="#bfb0bd",
            muted="#9c8c99", muted_soft="#7f717e",
            success="#5fc48e", warning="#d9a23c", error="#ff6b84",
        ),
    ),

    # 朝比奈真冬：冷蓝紫温。苍白底带冷紫，夜面是深蓝紫调的黑
    dict(
        id="mafuyu",
        name="朝比奈真冬",
        nameEn="Mafuyu Asahina",
        accent="#8888CC",
        accent_text="#5f5fb0",
        dark_text="#b0b0e8",
        soft="#e9e9f6",
        dark_soft="#232338",
        theme_light=dict(
            canvas="#f5f5fa", soft="#ececf5", card="#dfe0ee", cream="#d0d2e4",
            hairline="#d5d7e8", hairline_soft="#e6e8f3",
            ink="#191a26", body_strong="#282a3d", body="#3d4058",
            muted="#5b5f78", muted_soft="#767b93",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#121118", soft="#191823", card="#201f2e", cream="#292739",
            hairline="#322f42", hairline_soft="#262435",
            ink="#f1eff7", body_strong="#dcd9ea", body="#bcb8d0",
            muted="#9a95b2", muted_soft="#7c7790",
            success="#5fc48e", warning="#d9a23c", error="#ff6b84",
        ),
    ),

    # 東雲絵名：茶米温。苍白底带暖茶色，夜面是深茶褐调的黑
    dict(
        id="ena",
        name="東雲絵名",
        nameEn="Ena Shinonome",
        accent="#CCAA88",
        accent_text="#8a6a3a",
        dark_text="#dfc09a",
        soft="#f5ede1",
        dark_soft="#342c1e",
        theme_light=dict(
            canvas="#faf7f1", soft="#f3ede1", card="#eae1d0", cream="#e0d3bc",
            hairline="#e3d8c2", hairline_soft="#f1e9dc",
            ink="#221e16", body_strong="#39301f", body="#524527",
            muted="#6f6144", muted_soft="#88795e",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#151310", soft="#1d1a14", card="#262119", cream="#2f281f",
            hairline="#393125", hairline_soft="#2a241c",
            ink="#f7f3ec", body_strong="#e4dccc", body="#c6bba6",
            muted="#a49678", muted_soft="#867a63",
            success="#5fc48e", warning="#d9a23c", error="#ff6b84",
        ),
    ),

    # 暁山瑞希：樱粉温。苍白底带樱粉，夜面是深粉紫调的黑
    dict(
        id="mizuki",
        name="暁山瑞希",
        nameEn="Mizuki Akiyama",
        accent="#DDAACC",
        accent_text="#9c5593",
        dark_text="#e3b8dc",
        soft="#f6e7f3",
        dark_soft="#342032",
        # 瑞希是缎带粉本粉：亮面明着粉（饱和度比奏高得多），暗面粉紫浓
        theme_light=dict(
            canvas="#fbf3f9", soft="#f6e6f3", card="#f0d7ec", cream="#e7c3e3",
            hairline="#eac9e5", hairline_soft="#f6dcf2",
            ink="#261426", body_strong="#411940", body="#5c2258",
            muted="#7e3f7a", muted_soft="#965a92",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#170f17", soft="#201321", card="#2a1730", cream="#341c3a",
            hairline="#40223e", hairline_soft="#2e1a2e",
            ink="#f9eff7", body_strong="#e6c9e3", body="#c9a2c4",
            muted="#a6829f", muted_soft="#87687f",
            success="#5fc48e", warning="#d9a23c", error="#ff6b84",
        ),
    ),
]
