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
    # 圆角走 M3 Expressive 阶梯（v2 Shape Morphing）：紧凑内嵌块 vs 26px 悬浮输入舱
    radius=dict(md="10px", lg="16px", xl="22px", pill="26px"),
    # 苍白面（亮色）：空白 SEKAI 的灰白荒原 —— 拉开 5 阶 Elevation 色调层级
    light=dict(
        canvas="#f7f8fc", soft="#e8eaf4", card="#dce0ef", cream="#ced3e6",
        hairline="#cfd4e6", hairline_soft="#e2e6f2",
        ink="#181a26", body_strong="#282b3d", body="#40445c",
        muted="#5b6078", muted_soft="#747991",
        accent="#884499", accent_text="#6d3579", accent_active="#884499",
        accent_soft="#efe4f2",
        success="#3f8f6b", warning="#a0761d", error="#c43b52",
    ),
    # 夜面（暗色）：25 点的聊天软件，紫调的黑
    dark=dict(
        canvas="#120f15", soft="#18141d", card="#211b27", cream="#2b2333",
        hairline="#352c40", hairline_soft="#26202e",
        ink="#f4eff7", body_strong="#dfd6e6", body="#c2b5cc",
        muted="#9e8ea9", muted_soft="#80718c",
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
        # 奏的结构是「苍白基底 + 深红小件」：亮面清冷雾灰白，侧栏下沉 2 阶拉出层次
        theme_light=dict(
            canvas="#f8f8fa", soft="#eae6ec", card="#e0dae4", cream="#d4ccd9",
            hairline="#cfc6d5", hairline_soft="#e4dde8",
            ink="#1a171b", body_strong="#2c2530", body="#443a46",
            muted="#635666", muted_soft="#7e7080",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#120f13", soft="#18131a", card="#211a22", cream="#2a212c",
            hairline="#352a36", hairline_soft="#251d26",
            ink="#f6f0f4", body_strong="#dfd4dc", body="#c2b2bf",
            muted="#9e8c9b", muted_soft="#80717f",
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
            canvas="#f6f7fc", soft="#e3e4f3", card="#d6d8ec", cream="#c7cae5",
            hairline="#c4c7e0", hairline_soft="#dce0f1",
            ink="#161826", body_strong="#26293d", body="#3a3e58",
            muted="#565b78", muted_soft="#707594",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#10101a", soft="#161624", card="#1f1e30", cream="#28273e",
            hairline="#34324d", hairline_soft="#232236",
            ink="#f0effa", body_strong="#dcd9ec", body="#bdbad4",
            muted="#9a95b5", muted_soft="#7d7899",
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
            canvas="#fbf9f4", soft="#eee5d7", card="#e4d7c3", cream="#d8c7ad",
            hairline="#d6c6ae", hairline_soft="#ebe1d2",
            ink="#221d14", body_strong="#3a3020", body="#52442c",
            muted="#6b5c41", muted_soft="#84755b",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#15120e", soft="#1c1812", card="#262018", cream="#31291e",
            hairline="#3e3426", hairline_soft="#2a231a",
            ink="#f7f2ea", body_strong="#e4dccc", body="#c8bda9",
            muted="#a6977d", muted_soft="#887a63",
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
        # 瑞希是缎带粉本粉：亮面明着粉（拉开侧栏雾粉与画布樱白 2 阶色差），暗面粉紫浓
        theme_light=dict(
            canvas="#fcf7fb", soft="#f1dfee", card="#ead1e6", cream="#dfbddd",
            hairline="#dcb7da", hairline_soft="#eed6ea",
            ink="#261426", body_strong="#421a40", body="#5c2458",
            muted="#783d74", muted_soft="#91578d",
            success="#3f8f6b", warning="#a0761d", error="#c43b52",
        ),
        theme_dark=dict(
            canvas="#140d16", soft="#1c1220", card="#27182d", cream="#331f3b",
            hairline="#422647", hairline_soft="#2d1a31",
            ink="#faf0f8", body_strong="#e8cbe4", body="#cba4c6",
            muted="#a883a2", muted_soft="#8a6884",
            success="#5fc48e", warning="#d9a23c", error="#ff6b84",
        ),
    ),
]
