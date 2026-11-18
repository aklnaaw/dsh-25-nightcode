#!/usr/bin/env python3
"""由 scripts/palettes.py 生成四套皮肤的全部产物。

对每套皮肤产出（写进 skins/<id>/）：
    skin.css        全部 --dsw-* token（亮 + 暗）+ 字体声明
    patches.css     圆角阶梯、签名装饰、第三方插件中立化
    skin.json       v2 清单

为什么 token 要显式写全
----------------------
皮肤加载器的 token 回退派生**形同虚设**（.skin-recon REPORT §5：EXCLUDED 正则
与第一个 GROUPS 条目逐字节相同，导致它先短路，191 个未覆盖 token 里只能派生出
约 1 个）。所以这里所有 token 都显式写出，一个都不留给派生。

为什么亮色令牌落在 :root 也能生效
--------------------------------
加载器会把 :root 上的令牌**重置到作用域上并克隆到 body**（css-contract.js 的
rootExtras）。官方把 --dsw-alias-* 声明在 body，皮肤放 :root 会输给 body 自身
的声明；这段改写就是为修这个而存在的。所以这里照旧写 :root。
"""
import json
import pathlib

import palettes

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKINS_DIR = ROOT / "skins"

# ---------------------------------------------------------------------------
# 调色工具
# ---------------------------------------------------------------------------
def a(hex6, alpha):
    """#rrggbb + 0-1 alpha -> #rrggbbaa"""
    h = hex6.lstrip("#")
    return f"#{h}{int(round(alpha * 255)):02x}"


def on_accent(p, dark):
    """压在强调色填充上的文字色：亮色模式用深墨，暗色模式用近黑画布。"""
    return p["dark"]["canvas"] if dark else p["light"]["ink"]


# ---------------------------------------------------------------------------
# token 表
#
# 覆盖官方 body 上全部 113 个 --dsw-alias-* / --dsw-specific-* / --dsw-menu-*，
# 另加字体声明。名称全部取自官方 client.js，没有自造 token 名。
# ---------------------------------------------------------------------------
def token_table(p, dark):
    pal = p["dark"] if dark else p["light"]
    other = p["light"] if dark else p["dark"]

    canvas = pal["canvas"]
    soft = pal["soft"]
    card = pal["card"]
    cream = pal["cream"]
    hairline = pal["hairline"]
    hairline_soft = pal["hairline_soft"]
    ink = pal["ink"]
    body_strong = pal["body_strong"]
    body = pal["body"]
    muted = pal["muted"]
    muted_soft = pal["muted_soft"]
    # 角色强调色不再写死 hex：全部引用 --nl-* 角色变量。
    # 基底值（未切角色时）= 组合紫；插件用 html[data-nl-character] 覆盖变量。
    # color-mix 负责 alpha：CSS 变量没法参与 #rrggbbaa 拼接。
    A = "var(--nl-accent)"              # 形象色
    AT = "var(--nl-accent-text)"        # 苍白面上的文字强调
    AD = "var(--nl-accent-dark)"        # 夜面上的文字强调
    AS = "var(--nl-accent-soft)"        # 浅淡底
    accent = A
    accent_text = AT
    accent_active = A
    accent_soft = AS
    success = pal["success"]
    warning = pal["warning"]
    error = pal["error"]

    if dark:
        # 暗色：形象色对深底对比全部合格，填充用形象色，文字用夜面变体。
        fill = A
        on_fill = "#131114"
        # 暗色浮层面板：混 6% 角色色，消除纯灰断层（夜面是紫的黑）
        elevated = f"color-mix(in srgb, {A} 6%, {pal['cream']})"
        floating = pal["card"]
        floating_hover = pal["cream"]
    else:
        # 亮色：形象色对白底全部低于 AA 4.5，填充块用加深变体。
        fill = AT
        on_fill = "#ffffff"
        elevated = "#ffffff"
        floating = "#ffffff"
        floating_hover = soft

    shadow_tint = "#000000" if dark else ink

    t = {}

    # -- 背景 ---------------------------------------------------------------
    # 基底与层级全走角色主题变量：切角色 = 整套画布换色
    t["--dsw-alias-bg-base"] = "var(--nl-canvas)"
    t["--dsw-alias-bg-layer-1"] = "var(--nl-soft)"
    t["--dsw-alias-bg-layer-2"] = "var(--nl-card)"
    t["--dsw-alias-bg-layer-3"] = "var(--nl-cream)"
    t["--dsw-alias-bg-overlay"] = a(canvas, .97)
    t["--dsw-alias-bg-module-platform"] = soft
    t["--dsw-alias-bg-multi-select"] = a(cream, .85)
    t["--dsw-alias-bg-skeleton"] = a(ink, .05 if not dark else .09)
    t["--dsw-alias-bg-document-preview"] = a(ink, .03 if not dark else .06)
    t["--dsw-alias-bg-document-selection"] = cm(A, .26)
    # mask：官方一直是黑（暗色下更重），与画布色无关
    t["--dsw-alias-bg-mask-1"] = a("#000000", .22 if not dark else .50)
    t["--dsw-alias-bg-mask-2"] = a("#000000", .12 if not dark else .22)
    t["--dsw-alias-bg-mask-3"] = a("#000000", .46 if not dark else .50)
    t["--dsw-alias-bg-mask-photo"] = a("#000000", .88)
    t["--dsw-alias-bg-mask-drop"] = a(canvas, .70) if not dark else a(card, .70)

    # -- 描边 ---------------------------------------------------------------
    t["--dsw-alias-border-l1"] = "var(--nl-hairline-soft)"
    t["--dsw-alias-border-l2"] = "var(--nl-hairline)"
    t["--dsw-alias-border-l2-darkmode-thin"] = hairline if dark else hairline_soft
    t["--dsw-alias-border-l3"] = a(ink, .16 if not dark else .18)
    t["--dsw-alias-border-l4"] = a(ink, .22 if not dark else .24)
    t["--dsw-alias-border-inverted"] = a(other["ink"], .10)
    t["--dsw-alias-border-inverted2"] = a(other["ink"], .14)

    # -- 文字 ---------------------------------------------------------------
    t["--dsw-alias-label-primary"] = "var(--nl-ink)"
    t["--dsw-alias-label-primary-bluish"] = "var(--nl-ink)"
    t["--dsw-alias-label-primary-dimmed"] = "var(--nl-body)"
    t["--dsw-alias-label-primary-foreground"] = on_fill
    t["--dsw-alias-label-primary-inverted"] = other["ink"]
    t["--dsw-alias-label-secondary"] = "var(--nl-muted)"
    t["--dsw-alias-label-tertiary"] = "var(--nl-muted-soft)"
    t["--dsw-alias-label-caption"] = "var(--nl-muted-soft)"
    t["--dsw-alias-label-dimmed"] = "var(--nl-muted-soft)"
    t["--dsw-alias-label-document-preview"] = muted_soft
    t["--dsw-alias-label-deep-diving"] = AT if not dark else AD
    t["--dsw-alias-label-deep-diving-shimmer"] = cm(A, .55)
    t["--dsw-alias-label-shimmer"] = a(muted, .55)
    t["--dsw-alias-link"] = AT if not dark else AD

    # -- 品牌 / 强调 --------------------------------------------------------
    # 注意：brand-primary 与 brand-primary-invert 是 **强调色与前景色**，
    # 不是一对按钮填充/文字（官方 primary-action-tokens-v1.md 的警告）。
    t["--dsw-alias-brand-primary"] = accent
    t["--dsw-alias-brand-primary-invert"] = on_fill
    t["--dsw-alias-brand-primary-new-colorprimary-new-color"] = accent
    t["--dsw-alias-brand-text"] = ink

    # -- 按钮 ---------------------------------------------------------------
    t["--dsw-alias-button-primary-fill"] = fill
    t["--dsw-alias-button-primary-hover"] = A
    t["--dsw-alias-button-primary-dimmed"] = cm(A, .30 if dark else .35)
    t["--dsw-alias-button-contrast-fill"] = ink if not dark else other["ink"]
    t["--dsw-alias-button-elevated-fill"] = elevated
    t["--dsw-alias-button-floating-fill"] = floating
    t["--dsw-alias-button-floating-hover"] = floating_hover
    t["--dsw-alias-button-ghost-active-fill"] = cream
    t["--dsw-alias-button-ghost-active-hover"] = card
    t["--dsw-alias-button-ghost-active-border"] = a(ink, .30)
    t["--dsw-alias-button-info-fill"] = accent
    t["--dsw-alias-button-info-hover"] = A
    t["--dsw-alias-button-tool-bar-fill"] = a(ink, .34)
    t["--dsw-alias-button-tool-bar-fill-invisible"] = a(ink, .36)
    t["--dsw-alias-button-tool-bar-hover"] = a(ink, .60)

    # -- 交互 ---------------------------------------------------------------
    t["--dsw-alias-interactive-bg-hover"] = a(ink, .05 if not dark else .07)
    t["--dsw-alias-interactive-bg-active"] = a(ink, .09 if not dark else .12)
    t["--dsw-alias-interactive-bg-hover-solid"] = cream
    t["--dsw-alias-interactive-bg-hover-accent"] = cm(A, .14 if not dark else .20)
    t["--dsw-alias-interactive-bg-hover-danger"] = a(error, .14 if not dark else .22)

    # -- Markdown -----------------------------------------------------------
    t["--dsw-alias-markdown-code-block"] = "var(--nl-soft)"
    t["--dsw-alias-markdown-code-block-banner"] = "var(--nl-card)"
    t["--dsw-alias-markdown-inline-code"] = accent_soft
    t["--dsw-alias-markdown-citation"] = soft
    t["--dsw-alias-markdown-tag"] = card
    t["--dsw-alias-markdown-placeholder"] = muted_soft
    t["--dsw-alias-markdown-code-segment-selected"] = card
    t["--dsw-alias-markdown-code-segment-unselected"] = a(card, .5)

    # -- 状态 ---------------------------------------------------------------
    t["--dsw-alias-state-error-primary"] = "var(--nl-error)"
    t["--dsw-alias-state-error-secondary"] = "color-mix(in srgb, var(--nl-error) 82%, var(--nl-canvas))"
    t["--dsw-alias-state-idle-primary"] = muted_soft
    t["--dsw-alias-state-success-primary"] = "var(--nl-success)"
    t["--dsw-alias-state-success-secondary"] = "color-mix(in srgb, var(--nl-success) 82%, var(--nl-canvas))"
    t["--dsw-alias-state-success-tertiary"] = f"color-mix(in srgb, var(--nl-success) {10 if not dark else 14}%, transparent)"
    t["--dsw-alias-state-warn-primary"] = "var(--nl-warning)"
    t["--dsw-alias-state-warn-secondary"] = "color-mix(in srgb, var(--nl-warning) 82%, var(--nl-canvas))"
    t["--dsw-alias-state-warn-tertiary"] = f"color-mix(in srgb, var(--nl-warning) {10 if not dark else 14}%, transparent)"
    t["--dsw-alias-state-warn-label"] = body_strong if not dark else ink
    t["--dsw-alias-state-business-primary"] = accent
    t["--dsw-alias-state-business-tertiary"] = cm(A, .10 if not dark else .12)

    # -- 代码 diff ----------------------------------------------------------
    # 官方作为行内 diff 的背景高亮使用（浅色 8%、暗色 12% 透明），不能给纯实色，否则会糊成一片绿/红块
    t["--dsw-alias-code-diff-added"] = f"color-mix(in srgb, var(--nl-success) {10 if not dark else 14}%, transparent)"
    t["--dsw-alias-code-diff-deleted"] = f"color-mix(in srgb, var(--nl-error) {10 if not dark else 14}%, transparent)"
    t["--dsw-alias-file-diff-added-bg"] = a(success, .10 if not dark else .14)
    t["--dsw-alias-file-diff-added-gutter"] = a(success, .18 if not dark else .22)
    t["--dsw-alias-file-diff-added-marker"] = success
    t["--dsw-alias-file-diff-deleted-bg"] = a(error, .10 if not dark else .14)
    t["--dsw-alias-file-diff-deleted-gutter"] = a(error, .18 if not dark else .22)
    t["--dsw-alias-file-diff-deleted-marker"] = error

    # -- 杂项 ---------------------------------------------------------------
    # 滚动条直接用角色色透明度，低打扰的身份锚点
    t["--dsw-alias-scrollbar-bg-l1"] = cm(A, .28)
    t["--dsw-alias-scrollbar-bg-l2"] = cm(A, .16)
    t["--dsw-alias-scrollbar-hover-l1"] = cm(A, .56)
    t["--dsw-alias-scrollbar-hover-l2"] = cm(A, .38)
    # toast / tooltip 在两种主题下都是**反色浮层**：亮色主题用深色气泡，
    # 暗色主题用比画布再亮一档的面板。官方给它们的文字配的是固定的亮色系
    # （--dsw-static-neutral-bluish-00），所以这里绝不能用亮色画布 —— 会白底白字。
    dk = p["dark"]
    # toast/tooltip 是反色浮层：底色混 8-10% 角色色，文字保持对面 ink
    tip_base = pal["cream"] if dark else dk["card"]
    tip_mix = f"color-mix(in srgb, {A} 10%, {tip_base})"
    tip_mix2 = f"color-mix(in srgb, {A} 8%, {tip_base})"
    if dark:
        t["--dsw-alias-toast-bg"] = tip_mix
        t["--dsw-alias-toast-label"] = pal["ink"]
        t["--dsw-alias-tooltip-bg"] = tip_mix
        t["--dsw-alias-tooltip-key-bg"] = a(pal["ink"], .16)
        t["--dsw-hovercard-bg"] = tip_mix2
    else:
        t["--dsw-alias-toast-bg"] = tip_mix
        t["--dsw-alias-toast-label"] = dk["ink"]
        t["--dsw-alias-tooltip-bg"] = tip_mix
        t["--dsw-alias-tooltip-key-bg"] = a(dk["ink"], .18)
        t["--dsw-hovercard-bg"] = tip_mix2
    t["--dsw-alias-turn-trigger-bg"] = cream
    t["--dsw-alias-turn-trigger-bg-hover"] = card
    t["--dsw-alias-switch-thumb"] = a(canvas, .92) if dark else "#ffffff"
    t["--dsw-alias-menu-icon"] = muted
    t["--dsw-alias-menu-group-header-fill"] = cream
    t["--dsw-menu-surface-fill"] = card if not dark else pal["card"]

    # -- 具体面板 -----------------------------------------------------------
    t["--dsw-specific-bubble"] = "var(--nl-soft)"
    t["--dsw-specific-bubble-highlight"] = "var(--nl-cream)"
    t["--dsw-specific-input-major"] = elevated
    t["--dsw-specific-menu"] = elevated
    t["--dsw-specific-selector"] = card
    t["--dsw-specific-sidebar-fill"] = "var(--nl-soft)"
    t["--dsw-specific-sidebar-nav-item-hover"] = a(ink, .05 if not dark else .07)
    t["--dsw-specific-sidebar-nav-item-active"] = card
    # 当前项指示色：官方可能拿它画大面积标记，给 22% 透明角色色防大色块
    t["--dsw-specific-sidebar-nav-item-active-accent"] = cm(A, .22)
    t["--dsw-specific-login-input"] = elevated
    t["--dsw-specific-tip"] = cream

    # -- 渐变 / 遮罩 --------------------------------------------------------
    t["--dsw-linear-gradient-think"] = (
        f"linear-gradient(90deg,{cm(A,0)}, {cm(A,.40)}, {cm(A,0)})"
    )
    t["--dsw-linear-think-select"] = (
        f"linear-gradient(90deg,{cm(A,.12)}, {cm(A,.26)})"
    )
    t["--dsw-mask-blur"] = "blur(6px)"

    # -- 投影：跟着强调色的温度走，暗色下压得更深 ---------------------------
    if dark:
        # 暗色阴影纯黑在紫黑底上不可见：加 1px 角色色轮廓环建立浮层层次
        rim = f"color-mix(in srgb, {A} 18%, transparent)"
        glow = f"color-mix(in srgb, {A} 12%, #000000)"
        t["--dsw-shadow-lv1"] = f"0 1px 3px {a(shadow_tint, .45)}, 0 0 0 1px {rim}"
        t["--dsw-shadow-lv2"] = f"0 8px 24px {a(shadow_tint, .55)}, 0 0 0 1px {rim}"
        t["--dsw-shadow-lv3"] = f"0 16px 42px {glow}, 0 0 0 1px {rim}"
    else:
        # 亮色投影的暖色尾随角色色走；color-mix 输出直接可用。
        warm = f"color-mix(in srgb, {A} 10%, transparent)"
        t["--dsw-shadow-lv1"] = f"0 1px 3px {a(shadow_tint, .06)}"
        t["--dsw-shadow-lv2"] = f"0 6px 20px {a(shadow_tint, .07)}"
        t["--dsw-shadow-lv3"] = f"0 16px 40px {a(shadow_tint, .10)}, 0 2px 8px {warm}"
    t["--dsw-shadow-lv1-blur"] = "3px"

    # -- 自定义：patches.css 与签名装饰共用 ---------------------------------
    # 刻意**不用** --dsw- 前缀：那个命名空间属于皮肤中心的契约，自造名字会被
    # 当成未知官方 token。契约会把根级自定义属性一并克隆到 body，所以这里能用。
    # 自定义变量：patches.css 与签名装饰共用。刻意不用 --dsw- 前缀。
    # 强调色三兄弟全走角色变量，切角色时浏览器变量级联即时生效。
    t["--dan-accent"] = "var(--nl-accent)"
    t["--dan-accent-text"] = "var(--nl-accent-text)"
    t["--dan-canvas"] = canvas
    t["--dan-ink"] = ink
    t["--dan-hairline"] = hairline

    return t


def character_vars(char, dark):
    """单个角色的**整套专属主题变量**（切角色 = 整套换色，不只强调层）。

    亮色块输出全部基础 token 的角色版；变量名与官方 token 对应，
    由 skin.css 的基底声明处 var() 引用。
    """
    t = char["theme_light"] if not dark else char["theme_dark"]
    accent = char["accent"]
    text = char["dark_text"] if dark else char["accent_text"]
    soft = char["dark_soft"] if dark else char["soft"]
    lines = [
        f"  --nl-canvas: {t['canvas']};",
        f"  --nl-soft: {t['soft']};",
        f"  --nl-card: {t['card']};",
        f"  --nl-cream: {t['cream']};",
        f"  --nl-hairline: {t['hairline']};",
        f"  --nl-hairline-soft: {t['hairline_soft']};",
        f"  --nl-ink: {t['ink']};",
        f"  --nl-body-strong: {t['body_strong']};",
        f"  --nl-body: {t['body']};",
        f"  --nl-muted: {t['muted']};",
        f"  --nl-muted-soft: {t['muted_soft']};",
        f"  --nl-success: {t['success']};",
        f"  --nl-warning: {t['warning']};",
        f"  --nl-error: {t['error']};",
        f"  --nl-accent: {accent};",
        f"  --nl-accent-text: {text};",
        f"  --nl-accent-dark: {text};",
        f"  --nl-accent-soft: {soft};",
    ]
    return "\n".join(lines)


def cm(color, alpha):
    """color-mix 透明度写法：替代 #rrggbbaa 拼接（变量无法参与拼接）。"""
    pct = int(round(alpha * 100))
    if pct <= 0:
        return "transparent"
    return f"color-mix(in srgb, {color} {pct}%, transparent)"


# ---------------------------------------------------------------------------
# 字体
# ---------------------------------------------------------------------------
BODY_SIZES = {
    "--dsw-font-xl-24": (24, 1.3),
    "--dsw-font-l-20": (20, 1.4),
    "--dsw-font-m-18": (18, 1.5),
    "--dsw-font-base-16": (16, 1.62),
    "--dsw-font-base-strong-16": (16, 1.62),
    "--dsw-font-s-14": (14, 1.55),
    "--dsw-font-s-strong-14": (14, 1.55),
    "--dsw-font-xs-13": (13, 1.5),
    "--dsw-font-xs-strong-13": (13, 1.5),
    "--dsw-font-xxs-12": (12, 1.45),
    "--dsw-font-xxs-strong-12": (12, 1.45),
    "--dsw-font-xxxs-11": (11, 1.4),
    "--dsw-font-xxxs-strong-11": (11, 1.4),
}
MD_BODY = {
    "--dsw-font-markdown-h1": (30, 1.25, 400),
    "--dsw-font-markdown-h2": (24, 1.3, 400),
    "--dsw-font-markdown-h3": (20, 1.36, 500),
    "--dsw-font-markdown-h4": (17, 1.4, 500),
    "--dsw-font-markdown-base": (16, 1.74, 400),
    "--dsw-font-markdown-base-strong": (16, 1.74, 600),
    "--dsw-font-markdown-base-italic": (16, 1.74, 400),
    "--dsw-font-markdown-base-strong-italic": (16, 1.74, 600),
    "--dsw-font-markdown-small": (14, 1.68, 400),
    "--dsw-font-markdown-small-strong": (14, 1.68, 600),
    "--dsw-font-markdown-small-italic": (14, 1.68, 400),
    "--dsw-font-markdown-small-strong-italic": (14, 1.68, 600),
}
MD_OTHER = {
    "--dsw-font-markdown-table": (14, 1.5, 400),
    "--dsw-font-markdown-table-head": (14, 1.5, 600),
    "--dsw-font-markdown-code": (14, 1.6, 400),
    "--dsw-font-markdown-code-block": (14, 1.6, 400),
    "--dsw-font-markdown-code-block-small": (13, 1.6, 400),
}


def font_decls(p):
    display = p["fonts"]["display"]
    body = p["fonts"]["body"]
    mono = palettes.COMMON["mono"]
    lines = [
        f"  --dsw-font-family: {body};",
        f"  --ds-font-family-code: {mono};",
        f"  --dan-font-display: {display};",
    ]
    for name, (size, lh) in BODY_SIZES.items():
        weight = 600 if "strong" in name else 400
        lines += [
            f"  {name}: {weight} {size}px/{lh} {body};",
            f"  {name}-font-family: {body};",
            f"  {name}-font-size: {size}px;",
            f"  {name}-font-weight: {weight};",
            f"  {name}-font-style: normal;",
            f"  {name}-line-height: {lh};",
        ]
    # 阅读区用显示字体拿标题，正文仍走 body 字体，保证中文长文的可读性
    head_fonts = {k: v for k, v in MD_BODY.items() if "-h1" in k or "-h2" in k or "-h3" in k or "-h4" in k}
    body_fonts = {k: v for k, v in MD_BODY.items() if k not in head_fonts}
    for name, (size, lh, weight) in head_fonts.items():
        lines += [
            f"  {name}: {weight} {size}px/{lh} {display};",
            f"  {name}-font-family: {display};",
            f"  {name}-font-size: {size}px;",
            f"  {name}-font-weight: {weight};",
            f"  {name}-font-style: normal;",
            f"  {name}-line-height: {lh};",
        ]
    for name, (size, lh, weight) in body_fonts.items():
        style = "italic" if "italic" in name else "normal"
        lines += [
            f"  {name}: {style} {weight} {size}px/{lh} {body};",
            f"  {name}-font-family: {body};",
            f"  {name}-font-size: {size}px;",
            f"  {name}-font-weight: {weight};",
            f"  {name}-font-style: {style};",
            f"  {name}-line-height: {lh};",
        ]
    for name, (size, lh, weight) in MD_OTHER.items():
        stack = mono if "code" in name else body
        lines += [
            f"  {name}: {weight} {size}px/{lh} {stack};",
            f"  {name}-font-family: {stack};",
            f"  {name}-font-size: {size}px;",
            f"  {name}-font-weight: {weight};",
            f"  {name}-font-style: normal;",
            f"  {name}-line-height: {lh};",
        ]
    return "\n".join(lines)


def font_faces(p):
    """内联本套皮肤自托管的 latin 子集声明。

    实际的面由 scripts/build_fonts.py 产出到缓存目录 scripts/.font-cache/
    （带真实的 font-style / font-weight 区间）。缺这个文件直接抛错，避免静默
    生成一个指向不存在字体的样式表。
    """
    faces_file = ROOT / "scripts" / ".font-cache" / f"fontfaces-{p['id']}.css"
    if not faces_file.exists():
        raise SystemExit(
            f"缺少 {faces_file}；先跑 python3 scripts/build_fonts.py"
        )
    return faces_file.read_text(encoding="utf-8").strip()


def block(d, indent="  "):
    return "\n".join(f"{indent}{k}: {v};" for k, v in d.items())


# ---------------------------------------------------------------------------
# skin.css
# ---------------------------------------------------------------------------
def build_skin_css(p):
    light = token_table(p, dark=False)
    dark = token_table(p, dark=True)
    SKINL = palettes.SKIN["light"]
    SKIND = palettes.SKIN["dark"]
    # 每个角色一个 body[data-nl-character] 块：亮色值直接声明，暗色值走
    # body[data-ds-dark-theme] 前缀（与官方暗色机制一致）。
    blocks = []
    for char in palettes.CHARACTERS:
        blocks.append(
            f"body[data-nl-character=\"{char['id']}\"] {{\n"
            + character_vars(char, dark=False) + "\n}"
        )
        blocks.append(
            f"body[data-ds-dark-theme][data-nl-character=\"{char['id']}\"] {{\n"
            + character_vars(char, dark=True) + "\n}"
        )
    character_blocks = "\n".join(blocks)
    return f"""/* ============================================================================
 * {p['name']} — DSH 皮肤 / {p['nameEn']}
 *   {p['tagline']}
 *
 * 本文件由 scripts/gen_skin.py 生成，请勿手改；改配色请改 scripts/palettes.py。
 *
 * 亮色画布 {p['light']['canvas']} · 暗色画布 {p['dark']['canvas']}
 * 强调色 {p['accent']}（动画官网 CSS 里该角色的代表色）
 *
 * 每个 token 都显式声明：加载器的回退派生实际失效（EXCLUDED 正则与第一个
 * GROUPS 条目逐字节相同，未覆盖的 token 只能维持官方原值），不能留给派生。
 *
 * 亮色令牌写在 :root，加载器会把它重置到作用域并克隆到 body —— 这是
 * css-contract.js 专门为「官方把 alias token 声明在 body」做的处理。
 * ========================================================================== */

/* ---- 自托管字体（latin 子集；汉字回退到系统字体栈） --------------------- */
{font_faces(p)}

/* ============================================================================
 * 角色强调色变量 —— 插件切角色时覆盖这一组
 *
 * 基底值 = 组合紫 #884499（未选角色 / 插件未注入时的默认）。
 * 每个角色一个 html[data-nl-character="<id>"] 块，亮暗两面各取对应变体：
 * 变量只有一组，值随明暗面切换 —— 写在 html 选择器上时暗色块也用同一批
 * 变量名，靠后声明的 body[data-ds-dark-theme] 组覆盖明色组的值。
 * ========================================================================== */
:root {{
  --nl-canvas: {SKINL['canvas']};
  --nl-soft: {SKINL['soft']};
  --nl-card: {SKINL['card']};
  --nl-cream: {SKINL['cream']};
  --nl-hairline: {SKINL['hairline']};
  --nl-hairline-soft: {SKINL['hairline_soft']};
  --nl-ink: {SKINL['ink']};
  --nl-body-strong: {SKINL['body_strong']};
  --nl-body: {SKINL['body']};
  --nl-muted: {SKINL['muted']};
  --nl-muted-soft: {SKINL['muted_soft']};
  --nl-success: {SKINL['success']};
  --nl-warning: {SKINL['warning']};
  --nl-error: {SKINL['error']};
  --nl-accent: #884499;
  --nl-accent-text: #6d3579;
  --nl-accent-dark: #c79bd4;
  --nl-accent-soft: #efe4f2;
}}
body[data-ds-dark-theme] {{
  --nl-canvas: {SKIND['canvas']};
  --nl-soft: {SKIND['soft']};
  --nl-card: {SKIND['card']};
  --nl-cream: {SKIND['cream']};
  --nl-hairline: {SKIND['hairline']};
  --nl-hairline-soft: {SKIND['hairline_soft']};
  --nl-ink: {SKIND['ink']};
  --nl-body-strong: {SKIND['body_strong']};
  --nl-body: {SKIND['body']};
  --nl-muted: {SKIND['muted']};
  --nl-muted-soft: {SKIND['muted_soft']};
  --nl-success: {SKIND['success']};
  --nl-warning: {SKIND['warning']};
  --nl-error: {SKIND['error']};
  --nl-accent-text: #c79bd4;
  --nl-accent-dark: #c79bd4;
  --nl-accent-soft: #2e1738;
}}
{character_blocks}

/* ============================================================================
 * LIGHT（苍白面：空白 SEKAI 的灰白荒原）
 * ========================================================================== */
:root {{
{block(light)}
}}

:root {{
{font_decls(p)}
}}

/* ============================================================================
 * DARK（夜面：25 点的聊天软件，紫调的黑）
 * ========================================================================== */
body[data-ds-dark-theme] {{
{block(dark)}
}}
"""


# ---------------------------------------------------------------------------
# patches.css
# ---------------------------------------------------------------------------
# 每人 6 张官方表情包（与 plugins/nightcode-brand/lib/client.js 的 STAMPS 同序）。
# 第一张以外的顺序就是思考指示的轮换顺序。
STAMPS = {
    "kanade": ["stamp0028", "stamp0010", "stamp0190", "stamp0191", "stamp0192", "stamp0193"],
    "mafuyu": ["stamp0205", "stamp0029", "stamp0201", "stamp0202", "stamp0203", "stamp0204"],
    "ena":    ["stamp0211", "stamp0030", "stamp0210", "stamp0212", "stamp0213", "stamp0214"],
    "mizuki": ["stamp0222", "stamp0031", "stamp0221", "stamp0223", "stamp0224", "stamp0225"],
}
STAMP_STEP_S = 2.4  # 每张停留秒数


def stamp_rotation_css():
    """思考指示的表情包轮换：变量挂 body[data-nl-character]，keyframes 逐张切。"""
    lines = []
    for cid, stamps in STAMPS.items():
        decl = " ".join(
            f"--nl-stamp-{i + 1}: url(assets/stamps/{cid}/{s}.png);" for i, s in enumerate(stamps)
        )
        pad = " " * (6 - len(cid))
        lines.append(f'body[data-nl-character="{cid}"]{pad} {{ {decl} }}')
    n = len(next(iter(STAMPS.values())))
    frames = []
    for i in range(n):
        frames.append(f"  {i * 100 / n:.4g}% {{ background-image: var(--nl-stamp-{i + 1}); }}")
    frames.append(f"  100% {{ background-image: var(--nl-stamp-1); }}")
    keyframes = "@keyframes nl-stamp-cycle {\n" + "\n".join(frames) + "\n}"
    return "\n".join(lines) + "\n\n" + keyframes, n * STAMP_STEP_S


def build_patches_css(p):
    r = p["radius"]
    accent = p["accent"]
    stamp_vars, stamp_cycle = stamp_rotation_css()
    return f"""/* ============================================================================
 * {p['name']} — L3 自由选择器补丁
 *
 * 这里只放 token 层表达不了的东西：圆角阶梯、签名装饰、第三方插件的中立化。
 *
 * 选择器纪律（全部经过实测，沿用同一套约定）：
 *   只使用官方 data 属性 —— data-dsh-surface / data-dsh-part / data-dsh-plugin /
 *   data-pane / data-composer-card / data-chat-flow-kind / role / aria-*。
 *   绝不用 [class*=…]（CSS Modules 哈希名），绝不自造 html[…] 状态选择器
 *   （加载器会盲目前缀，不会匹配）。背景态一律用 body:is([…]) 写法。
 *
 * 本文件由 scripts/gen_skin.py 生成，请勿手改。
 * ========================================================================== */

/* ---------------------------------------------------------------------------
 * 1. 调色别名 —— 只读，供本文件内部复用；真正的取色全在 skin.css 的 token 层。
 * ------------------------------------------------------------------------- */
:root {{
  --dan-radius-md: {r['md']};
  --dan-radius-lg: {r['lg']};
  --dan-radius-xl: {r['xl']};
  --dan-pill: {r['pill']};
}}

/* ---------------------------------------------------------------------------
 * 2. 字体角色分工：显示字体只上标题，正文保持 body 字体
 * ------------------------------------------------------------------------- */
:is(h1, h2, h3) {{
  font-family: var(--dan-font-display);
  letter-spacing: -0.01em;
}}
h1 {{ letter-spacing: -0.02em; }}

:is(code, pre, kbd, samp) {{
  font-family: var(--ds-font-family-code);
  font-variant-ligatures: none;
}}

/* ---------------------------------------------------------------------------
 * 3. 圆角阶梯 —— 本套皮肤的几何性格
 * ------------------------------------------------------------------------- */
[data-composer-card] {{
  border-radius: var(--dan-pill);
  border: 1px solid var(--dsw-alias-border-l1);
  background: var(--dsw-specific-input-major);
  transition: border-color .15s ease, box-shadow .15s ease;
}}

[data-composer-card]:focus-within {{
  border-color: color-mix(in srgb, var(--dan-accent) 55%, var(--dsw-alias-border-l1));
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--dan-accent) 16%, transparent);
}}

[role="dialog"],
[data-dsh-surface="overlay"],
[data-shell-overlay] {{
  border: 1px solid var(--dsw-alias-border-l1);
  border-radius: var(--dan-radius-lg);
  box-shadow: var(--dsw-shadow-lv3);
}}

[data-dsh-surface="sidebar"],
[data-pane="sidebar"] {{
  border-right: 1px solid var(--dsw-alias-border-l1);
}}

[data-chat-flow-kind="user"],
[data-chat-flow-kind="tool-call"],
[data-chat-flow-kind="workflow-run"],
[data-chat-flow-kind="turn-process"] {{
  border-radius: var(--dan-radius-lg);
}}

[data-chat-flow-kind="tool-call"],
[data-chat-flow-kind="workflow-run"] {{
  border: 1px solid var(--dsw-alias-border-l1);
  background: var(--dsw-alias-bg-layer-1);
}}

/* 注意：这里**不设** overflow:hidden —— 这些节点装着工具输出与思考文本，
 * 剪裁只可能丢信息。 */

[data-dsh-part="sidebar-entry"],
[role="treeitem"][aria-selected="true"],
button,
[role="button"],
[role="tab"],
[role="menuitem"] {{
  border-radius: var(--dan-radius-md);
}}

[data-dsh-part="composer-chip"] {{
  border-radius: var(--dan-pill);
}}

[role="tooltip"] {{
  border-radius: {max(4, int(r['md'].rstrip('px')) - 2)}px;
  font-family: var(--dsw-font-family);
  font-size: 12px;
}}

/* ---------------------------------------------------------------------------
 * 4. 焦点环 —— 用本角色的强调色
 * ------------------------------------------------------------------------- */
:focus-visible {{
  outline: 2px solid var(--dan-accent);
  outline-offset: 2px;
}}

button,
[role="button"],
[role="tab"],
a {{
  transition: background-color .13s ease, border-color .13s ease,
              color .13s ease, opacity .13s ease;
}}

/* ---------------------------------------------------------------------------
 * 5. 第三方插件中立化 —— 让它们的界面也贴齐本套皮肤的语言
 * ------------------------------------------------------------------------- */
[data-dsh-part="lever-track"],
[data-dsh-part="lever-arm"] {{
  border-radius: 9999px;
}}

[data-dsh-plugin="remote-web-ui"],
[data-dsh-plugin="task-board"],
[data-dsh-plugin="usage"],
[data-dsh-plugin="git-graph"],
[data-dsh-plugin="ssh"],
[data-dsh-plugin="session-archive"],
[data-dsh-plugin="preset-center"],
[data-dsh-plugin="doctor"],
[data-dsh-plugin="model-capabilities"] {{
  border-radius: var(--dan-radius-lg);
  font-family: var(--dsw-font-family);
}}

/* ---------------------------------------------------------------------------
 * 5.3 官方素材落位：组合 logo 落款 / 空状态立绘 / 表情彩蛋
 *
 * 素材是 SEGA/Colorful Palette 官方游戏资产，皮肤目录内相对路径，
 * 私人主题自用。素材全部走 body[data-nl-character] 变量挂载，
 * 未选角色时不显示任何人物元素。
 * ------------------------------------------------------------------------- */
/* 组合 logo：侧栏左下角低透明落款 */
[data-dsh-surface="sidebar"]::after {{
  content: '';
  position: absolute;
  left: 14px;
  bottom: 12px;
  width: 112px;
  height: 49px;
  background: url(assets/brand/25ji-logo-bordered.png) left bottom / contain no-repeat;
  opacity: .14;
  pointer-events: none;
}}

/* 空状态立绘：浅色模式用常服（no001），夜间模式用打歌服（no002） */
body[data-nl-character="kanade"] {{ --nl-hero-cutout: url(assets/characters/res017_no001-normal.png); }}
body[data-nl-character="mafuyu"] {{ --nl-hero-cutout: url(assets/characters/res018_no001-normal.png); }}
body[data-nl-character="ena"]    {{ --nl-hero-cutout: url(assets/characters/res019_no001-normal.png); }}
body[data-nl-character="mizuki"] {{ --nl-hero-cutout: url(assets/characters/res020_no001-normal.png); }}
body[data-ds-dark-theme][data-nl-character="kanade"] {{ --nl-hero-cutout: url(assets/characters/res017_no002-normal.png); }}
body[data-ds-dark-theme][data-nl-character="mafuyu"] {{ --nl-hero-cutout: url(assets/characters/res018_no002-normal.png); }}
body[data-ds-dark-theme][data-nl-character="ena"]    {{ --nl-hero-cutout: url(assets/characters/res019_no002-normal.png); }}
body[data-ds-dark-theme][data-nl-character="mizuki"] {{ --nl-hero-cutout: url(assets/characters/res020_no002-normal.png); }}

[data-slot="conversation.hero.brand.mark"] .nl-hero-portrait {{
  -webkit-mask-image: linear-gradient(to top, transparent 0%, #000 26%, #000 100%);
  mask-image: linear-gradient(to top, transparent 0%, #000 26%, #000 100%);
  transition: opacity .25s ease;
}}
[data-slot="conversation.hero.brand.mark"] .nl-hero-portrait:hover {{ opacity: .3; }}

/* 表情彩蛋：hero 品牌标记 hover 时探头打招呼 */
body[data-nl-character="kanade"] {{ --nl-stamp-greet: url(assets/stamps/kanade/stamp0190.png); }}
body[data-nl-character="mafuyu"] {{ --nl-stamp-greet: url(assets/stamps/mafuyu/stamp0201.png); }}
body[data-nl-character="ena"]    {{ --nl-stamp-greet: url(assets/stamps/ena/stamp0210.png); }}
body[data-nl-character="mizuki"] {{ --nl-stamp-greet: url(assets/stamps/mizuki/stamp0221.png); }}
body[data-nl-character="kanade"] {{ --nl-stamp-work: url(assets/stamps/kanade/stamp0028.png); }}
body[data-nl-character="mafuyu"] {{ --nl-stamp-work: url(assets/stamps/mafuyu/stamp0205.png); }}
body[data-nl-character="ena"]    {{ --nl-stamp-work: url(assets/stamps/ena/stamp0211.png); }}
body[data-nl-character="mizuki"] {{ --nl-stamp-work: url(assets/stamps/mizuki/stamp0222.png); }}

[data-slot="conversation.hero.brand.mark"] .nl-hero-stamp {{
  transition: opacity .18s ease, transform .18s ease;
}}

/* 亮色空状态的钢架斜线：采样自空白 SEKAI 背景，纯 CSS 还原 */
body:not([data-ds-dark-theme]) [data-dsh-surface="conversation"]:has([data-slot="conversation.hero.brand.mark"]) {{
  background-image:
    linear-gradient(125deg, transparent 74%, rgba(46, 47, 65, .035) 74.2%, rgba(46, 47, 65, .035) 76%, transparent 76.2%),
    linear-gradient(125deg, transparent 81%, rgba(51, 52, 72, .025) 81.2%, rgba(51, 52, 72, .025) 82%, transparent 82.2%);
}}

/* ---------------------------------------------------------------------------
 * 5.35 思考指示（深度求索中）→ 角色表情包轮换
 *
 * 官方在 [data-chat-running] 里渲染鲸尾图标：一个 aria-hidden 的 span，内含
 * 动画层 span + 静态 svg。它的 class 是 CSS Modules 哈希名（不可依赖），所以
 * 用结构选择器 span[aria-hidden]:has(> svg) 命中（分隔线也是 aria-hidden 的
 * span，但没有 svg 子节点，不会误中）。两层隐藏后 ::before 挂当前角色的表情包，
 * 每 {STAMP_STEP_S:g}s 切下一张，{len(next(iter(STAMPS.values())))} 张一轮（--nl-stamp-1..N 按角色换）。
 * ------------------------------------------------------------------------- */
{stamp_vars}

[data-chat-running] span[aria-hidden="true"]:has(> svg) > * {{
  display: none !important;
}}

[data-chat-running] span[aria-hidden="true"]:has(> svg) {{
  position: relative;
  width: 22px;
  height: 22px;
  flex: none;
  overflow: visible;
  contain: layout style;
}}

[data-chat-running] span[aria-hidden="true"]:has(> svg)::before {{
  content: '';
  position: absolute;
  inset: 0;
  background: var(--nl-stamp-1, var(--nl-stamp-work, none)) center / contain no-repeat;
  border-radius: 4px;
  animation:
    nl-stamp-pop .35s cubic-bezier(.34,1.56,.64,1) 1,
    nl-stamp-cycle {stamp_cycle:g}s step-end infinite;
}}

@keyframes nl-stamp-pop {{
  0%   {{ transform: scale(.6); opacity: 0; }}
  100% {{ transform: scale(1); opacity: 1; }}
}}

@media (prefers-reduced-motion: reduce) {{
  [data-chat-running] span[aria-hidden="true"]:has(> svg)::before {{ animation: none; }}
}}

/* ---------------------------------------------------------------------------
 * 5.4 侧栏频道竖条 / composer 微光 / 错误态故障
 *
 * 侧栏当前项左侧 3px 竖条：还原 25時聊天软件「当前频道」的视觉习惯。
 * composer 顶部 5% 角色色微光：像凌晨 25 点的屏幕反光，几乎看不见但存在。
 * 碎心 + 故障感只给错误态（mizuki-design-language 纪律）：色差抖动一次。
 * ------------------------------------------------------------------------- */
[data-dsh-part="sidebar-entry"][aria-selected="true"],
[role="treeitem"][aria-selected="true"] {{
  box-shadow: inset 3px 0 0 var(--dan-accent);
}}

[data-composer-card] {{
  background-image: linear-gradient(
    180deg,
    color-mix(in srgb, var(--dan-accent) 5%, transparent) 0%,
    transparent 52%
  );
}}

[aria-invalid="true"],
[data-dsh-state="error"] {{
  border-color: var(--dsw-alias-state-error-primary);
  animation: nl-error-glitch .22s steps(2) 1;
}}

@keyframes nl-error-glitch {{
  0%   {{ transform: translateX(0); }}
  35%  {{ transform: translateX(-2px); }}
  70%  {{ transform: translateX(2px); }}
  100% {{ transform: translateX(0); }}
}}

@media (prefers-reduced-motion: reduce) {{
  [aria-invalid="true"], [data-dsh-state="error"] {{ animation: none; }}
}}

/* ---------------------------------------------------------------------------
 * 5.5 问候语渐变 —— Gemini 融合信号的落点
 *
 * 融合渐变（gemini-design-language 接口规则）：蓝 #4285F4 → 紫 #9B72CB →
 * 珊瑚 #D96570 → 角色形象色（var(--nl-accent)）。终点落在角色色上，
 * 切角色即时变色。渐变是**信号不是壁纸**：只上问候语一处，别的位置不用。
 * 流速取官方的缓慢横向流动（background-size 400% + 60s 循环）。
 * ------------------------------------------------------------------------- */
[data-slot="conversation.hero.brand.mark"] + h1,
[data-slot="conversation.hero.brand.mark"] + h2,
span:has(> [data-slot="conversation.hero.brand.mark"]) + span > span:first-child {{
  background: linear-gradient(74deg, #4285F4 0%, #9B72CB 34%, #D96570 62%, var(--nl-accent) 100%);
  background-size: 400% 100%;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  animation: nl-gradient-flow 60s linear infinite;
}}

@keyframes nl-gradient-flow {{
  0%   {{ background-position: 0% 50%; }}
  50%  {{ background-position: 100% 50%; }}
  100% {{ background-position: 0% 50%; }}
}}

@media (prefers-reduced-motion: reduce) {{
  [data-slot="conversation.hero.brand.mark"] + h1,
  [data-slot="conversation.hero.brand.mark"] + h2,
  span:has(> [data-slot="conversation.hero.brand.mark"]) + span > span:first-child {{
    animation: none;
  }}
}}

/* ---------------------------------------------------------------------------
 * 6. 玻璃态 —— 背景图 / 壁纸激活时的磨砂（用官方的 body:is 写法）
 * ------------------------------------------------------------------------- */
body:is([data-dsh-backdrop-active], [data-dsh-wallpaper-active]) [data-composer-card] {{
  backdrop-filter: blur(10px);
  background: color-mix(in srgb, var(--dsw-specific-input-major) 78%, transparent);
}}

body:is([data-dsh-backdrop-active], [data-dsh-wallpaper-active]) [data-dsh-surface="sidebar"] {{
  backdrop-filter: blur(10px);
}}

/* ---------------------------------------------------------------------------
 * 7. 滚动条
 * ------------------------------------------------------------------------- */
::-webkit-scrollbar-thumb {{
  border-radius: 9999px;
  background: var(--dsw-alias-scrollbar-bg-l1);
}}
::-webkit-scrollbar-thumb:hover {{
  background: var(--dsw-alias-scrollbar-hover-l1);
}}

/* ---------------------------------------------------------------------------
 * 8. 减少动态
 * ------------------------------------------------------------------------- */
@media (prefers-reduced-motion: reduce) {{
  button, [role="button"], [role="tab"], a, ::-webkit-scrollbar-thumb {{
    transition: none;
  }}
}}
"""


# ---------------------------------------------------------------------------
# skin.json
# ---------------------------------------------------------------------------
def build_manifest(p):
    c = palettes.COMMON
    return {
        "$schema": "https://schemas.linxin666.org/dsh-skin/v2.json",
        "skinManifestVersion": 2,
        "id": p["id"],
        "name": p["name"],
        "nameEn": p["nameEn"],
        "version": c["version"],
        "author": c["author"],
        "tagline": p["tagline"],
        "description": p["description"],
        "tags": p["tags"],
        "accent": p["accent"],
        "order": p["order"],
        # 预览图由 scripts/render/compose.py 产出。schema 里 preview 是可选的，
        # 但**一旦给出** light 与 dark 都必须有 —— 这里正好两张都有。
        # 它是市场列表的配图；皮肤加载器本身不渲染它。
        "preview": {
            "light": "preview/light.jpg",
            "dark": "preview/dark.jpg",
        },
        "license": c["license"],
        "licenseUrl": c["licenseUrl"],
        "sourceUrl": c["sourceUrl"],
        "attribution": (
            "风格致敬《世界计划 彩色舞台 feat. 初音未来》组合 25時、ナイトコードで。"
            "四人形象色取自 Sekaipedia 与公式カラーコード色表的多源记载口径（SEGA 未发布官方 hex 文档）；"
            "本项目为非官方粉丝创作，与 SEGA、Colorful Palette 及各权利方无隶属或背书关系。"
            "内置字体为 SIL OFL 1.1，许可全文见仓库 LICENSE。"
        ),
        "contributes": {
            "stylesheet": "skin.css",
            "patches": "patches.css",
        },
    }


# ---------------------------------------------------------------------------
def main():
    SKINS_DIR.mkdir(parents=True, exist_ok=True)
    for p in [palettes.SKIN]:
        out = SKINS_DIR / p["id"]
        (out / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
        (out / "preview").mkdir(parents=True, exist_ok=True)

        css = build_skin_css(p)
        patches = build_patches_css(p)
        manifest = build_manifest(p)

        (out / "skin.css").write_text(css, encoding="utf-8")
        (out / "patches.css").write_text(patches, encoding="utf-8")
        (out / "skin.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        n_light = css.count("--dsw-")
        print(
            f"{p['id']}: skin.css {len(css):>6} B  patches.css {len(patches):>6} B  "
            f"tokens(light)={len(token_table(p, False))} tokens(dark)={len(token_table(p, True))}"
        )


if __name__ == "__main__":
    main()