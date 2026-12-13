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
    t["--dsw-alias-state-warn-label"] = "var(--nl-warning)"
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
    t["--dsw-specific-sidebar-fill"] = (
        "color-mix(in srgb, var(--nl-canvas) 76%, #000000)" if dark else "var(--nl-soft)"
    )
    t["--dsw-specific-sidebar-nav-item-hover"] = cm(A, .12 if not dark else .16)
    t["--dsw-specific-sidebar-nav-item-active"] = cm(A, .20 if not dark else .24)
    # 当前项指示色：官方可能拿它画大面积标记，给 22% 透明角色色防大色块
    t["--dsw-specific-sidebar-nav-item-active-accent"] = cm(A, .24)
    t["--dsw-specific-login-input"] = elevated
    t["--dsw-specific-tip"] = cream

    # -- DSH 0.2.2-rc.5 新增语义与表面 token（卡片 / 统计图表 / 悬浮卡 / JSON 树 / 插图）--
    t["--dsw-alias-border-selected"] = cm(A, .72)
    t["--dsw-alias-card-fill"] = elevated if dark else soft
    t["--dsw-alias-card-fill-hover"] = (
        f"color-mix(in srgb, {A} 14%, {elevated})"
        if dark else
        f"color-mix(in srgb, {A} 10%, {soft})"
    )
    t["--dsw-alias-card-tile-fill"] = (
        "color-mix(in srgb, #ffffff 6%, transparent)"
        if dark else
        "color-mix(in srgb, #ffffff 56%, transparent)"
    )
    t["--dsw-alias-chart-messages"] = A
    t["--dsw-alias-chart-system"] = "var(--nl-muted-soft)"
    t["--dsw-alias-chart-tools"] = (
        f"color-mix(in srgb, {A} 72%, #c9b8f8)" if dark else AT
    )
    t["--dsw-alias-hovercard-bg"] = (
        f"color-mix(in srgb, {A} 14%, #2b2333)"
        if dark else
        f"color-mix(in srgb, {A} 12%, #211b27)"
    )
    t["--dsw-alias-hovercard-label-primary"] = "#f4eff7"
    t["--dsw-alias-hovercard-label-secondary"] = "#d0c7d9"
    t["--dsw-alias-hovercard-label-tertiary"] = "#a89db3"
    t["--dsw-alias-hovercard-state-done"] = A
    t["--dsw-alias-hovercard-state-error"] = "var(--nl-error)"
    t["--dsw-alias-illustration-background"] = "var(--nl-soft)"
    t["--dsw-alias-illustration-surface"] = "var(--nl-cream)"
    t["--dsw-alias-illustration-backing"] = "var(--nl-hairline)"
    t["--dsw-alias-illustration-detail"] = "var(--nl-muted-soft)" if dark else "var(--nl-hairline)"
    t["--dsw-alias-illustration-inset"] = "var(--nl-hairline)" if dark else "var(--nl-cream)"
    t["--dsw-alias-illustration-shadow"] = "var(--nl-hairline)" if dark else "var(--nl-cream)"
    t["--dsw-alias-json-tree-hover"] = cm(A, .12 if dark else .08)
    t["--dsw-alias-json-tree-icon"] = "var(--nl-muted)"
    t["--dsw-alias-json-tree-keyword"] = A if dark else AT
    t["--dsw-alias-json-tree-number"] = "var(--nl-success)"
    t["--dsw-alias-json-tree-property"] = A if dark else AT
    t["--dsw-alias-json-tree-punctuation"] = "var(--nl-muted)"
    t["--dsw-alias-json-tree-string"] = "var(--nl-warning)"
    t["--dsw-alias-label-on-color"] = "#ffffff"
    t["--dsw-alias-state-done-primary"] = A if dark else AT
    t["--dsw-alias-toast-action"] = A
    t["--dsw-alias-tooltip-label"] = "#f4eff7"
    t["--dsw-alias-trajectory-accent"] = A if dark else AT
    t["--dsw-specific-file-upload-track"] = cm(A, .20 if dark else .16)
    t["--dsw-specific-guide-hero"] = cream
    t["--dsw-specific-sidebar-right-flash"] = A

    # -- DSH 0.2.3-alpha.4 新增官方 token（外观选中态 / 演示舞台底）-----------
    t["--dsw-alias-appearance-selected-border"] = cm(A, .76)
    t["--dsw-alias-appearance-selected-fill"] = cm(A, .20 if dark else .14)
    t["--dsw-alias-bg-presentation-stage"] = "#0f0c14" if dark else "#120f16"

    # -- 渐变 / 遮罩 --------------------------------------------------------
    t["--dsw-linear-gradient-think"] = (
        f"linear-gradient(90deg,{cm(A,0)}, {cm(A,.48)}, {cm(A,0)})"
    )
    t["--dsw-linear-think-select"] = (
        f"linear-gradient(90deg,{cm(A,.14)}, {cm(A,.28)})"
    )
    t["--dsw-mask-blur"] = "blur(10px)"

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

    # -- v3 纯派生光影 / 层级 / 母题 / 圆角变量（不新增色值，切角色自动级联）---
    t["--nl-fill"] = "var(--nl-accent)" if dark else "var(--nl-accent-text)"
    t["--nl-on-accent"] = "#131114" if dark else "#ffffff"
    t["--nl-elevated"] = (
        "color-mix(in srgb, var(--nl-accent) 6%, var(--nl-cream))" if dark else "#ffffff"
    )
    t["--nl-rim"] = cm(A, .20 if dark else .14)
    t["--nl-hi"] = (
        "color-mix(in srgb, #ffffff 8%, transparent)"
        if dark else
        "color-mix(in srgb, #ffffff 72%, transparent)"
    )
    if dark:
        t["--nl-shadow-1"] = "0 1px 3px rgba(0,0,0,.45), 0 0 0 1px var(--nl-rim)"
        t["--nl-shadow-2"] = "0 12px 30px -12px rgba(0,0,0,.62), 0 0 0 1px var(--nl-rim)"
        t["--nl-shadow-3"] = (
            "0 26px 60px -18px rgba(0,0,0,.74), "
            "0 0 34px -12px color-mix(in srgb, var(--nl-accent) 24%, transparent), "
            "0 0 0 1px var(--nl-rim)"
        )
    else:
        t["--nl-shadow-1"] = "0 1px 2px color-mix(in srgb, var(--nl-ink) 6%, transparent)"
        t["--nl-shadow-2"] = (
            "0 8px 22px -12px color-mix(in srgb, var(--nl-ink) 12%, transparent), "
            "0 0 0 1px var(--nl-rim)"
        )
        t["--nl-shadow-3"] = (
            "0 22px 52px -20px color-mix(in srgb, var(--nl-ink) 18%, transparent), "
            "0 2px 12px -4px color-mix(in srgb, var(--nl-accent) 14%, transparent), "
            "0 0 0 1px var(--nl-rim)"
        )
    t["--nl-motif"] = cm(A, .22 if dark else .18)
    t["--nl-motif-strong"] = cm(A, .38 if dark else .34)
    t["--nl-r-xs"] = "6px"
    t["--nl-r-sm"] = "10px"
    t["--nl-r-md"] = "14px"
    t["--nl-r-lg"] = "18px"
    t["--nl-r-xl"] = "24px"
    t["--nl-r-composer"] = "26px"
    t["--nl-r-pill"] = "9999px"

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
 * 1. 调色别名 & 图鉴物理曲线 Token —— 供本文件复用；取色全走 skin.css token 层。
 * ------------------------------------------------------------------------- */
:root {{
  --dan-radius-md: {r['md']};
  --dan-radius-lg: {r['lg']};
  --dan-radius-xl: {r['xl']};
  --dan-pill: {r['pill']};
  --nl-ease-emphasized: cubic-bezier(0.2, 0, 0, 1);
  --nl-ease-spring: cubic-bezier(0.34, 1.32, 0.64, 1);
  --nl-ease-out: cubic-bezier(0, 0, 0.2, 1);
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
 * 3. v3 全局画布与 5 阶空间层级（Empty SEKAI 天窗冷雾 × 25:00 Nightcord 屏幕微光）
 * ------------------------------------------------------------------------- */
/* 左侧栏：角色冷雾/夜紫下沉面板 + 顶底弥散辉光 + 1px 内高光分割线 */
[data-dsh-surface="sidebar"],
[data-pane="sidebar"],
div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) {{
  background-color: var(--dsw-specific-sidebar-fill);
  background-image:
    radial-gradient(130% 52% at 0% 0%, color-mix(in srgb, var(--nl-accent) 16%, transparent) 0%, transparent 66%),
    radial-gradient(120% 46% at 100% 100%, color-mix(in srgb, var(--nl-accent) 10%, transparent) 0%, transparent 70%);
  border-right: 1px solid color-mix(in srgb, var(--nl-accent) 22%, var(--dsw-alias-border-l2));
  box-shadow: inset -1px 0 0 var(--nl-hi);
}}

/* 主画布背景：同时兼容 DSH 0.2.2 与 0.2.3-alpha.4（div[data-phase]:has([data-conversation-content])），
 * 亮面 = Empty SEKAI 天窗光束 + 135°/45° 几何折射线；暗面 = 25:00 屏幕微光 + 1px/3px 微扫描线 */
body:not([data-dsh-backdrop-active]):not([data-dsh-wallpaper-active]) [data-dsh-surface="conversation"],
body:not([data-dsh-backdrop-active]):not([data-dsh-wallpaper-active]) div:has(> [data-conversation-content]),
body:not([data-dsh-backdrop-active]):not([data-dsh-wallpaper-active]) div[data-phase]:has([data-conversation-content]) {{
  background-color: var(--dsw-alias-bg-base);
  background-image:
    conic-gradient(from 180deg at 50% -14%, transparent 0deg, color-mix(in srgb, var(--nl-accent) 7%, transparent) 13deg, transparent 28deg),
    radial-gradient(920px 420px at 50% -8%, color-mix(in srgb, var(--nl-accent) 14%, transparent) 0%, transparent 70%),
    radial-gradient(760px 240px at 50% 104%, color-mix(in srgb, var(--nl-accent) 8%, transparent) 0%, transparent 72%),
    repeating-linear-gradient(
      135deg,
      transparent 0px,
      transparent 68px,
      color-mix(in srgb, var(--nl-accent) 5%, transparent) 68px,
      color-mix(in srgb, var(--nl-accent) 5%, transparent) 69px,
      transparent 69px,
      transparent 82px,
      color-mix(in srgb, var(--nl-accent) 2.5%, transparent) 82px,
      color-mix(in srgb, var(--nl-accent) 2.5%, transparent) 83px
    ),
    repeating-linear-gradient(
      45deg,
      transparent 0px,
      transparent 136px,
      color-mix(in srgb, var(--nl-accent) 2%, transparent) 136px,
      color-mix(in srgb, var(--nl-accent) 2%, transparent) 137px
    );
}}

body[data-ds-dark-theme]:not([data-dsh-backdrop-active]):not([data-dsh-wallpaper-active]) [data-dsh-surface="conversation"],
body[data-ds-dark-theme]:not([data-dsh-backdrop-active]):not([data-dsh-wallpaper-active]) div:has(> [data-conversation-content]),
body[data-ds-dark-theme]:not([data-dsh-backdrop-active]):not([data-dsh-wallpaper-active]) div[data-phase]:has([data-conversation-content]) {{
  background-color: var(--dsw-alias-bg-base);
  background-image:
    linear-gradient(180deg, color-mix(in srgb, var(--nl-accent) 9%, transparent) 0%, transparent 140px),
    radial-gradient(940px 380px at 50% -6%, color-mix(in srgb, var(--nl-accent) 16%, transparent) 0%, transparent 72%),
    radial-gradient(760px 240px at 50% 104%, color-mix(in srgb, var(--nl-accent) 10%, transparent) 0%, transparent 74%),
    repeating-linear-gradient(
      0deg,
      color-mix(in srgb, #ffffff 1.6%, transparent) 0px,
      color-mix(in srgb, #ffffff 1.6%, transparent) 1px,
      transparent 1px,
      transparent 3px
    ),
    repeating-linear-gradient(
      135deg,
      transparent 0px,
      transparent 68px,
      color-mix(in srgb, var(--nl-accent) 4.5%, transparent) 68px,
      color-mix(in srgb, var(--nl-accent) 4.5%, transparent) 69px,
      transparent 69px,
      transparent 82px,
      color-mix(in srgb, var(--nl-accent) 2%, transparent) 82px,
      color-mix(in srgb, var(--nl-accent) 2%, transparent) 83px
    );
}}

[data-conversation-content],
[data-conversation-scroll] {{
  background: transparent;
}}

[data-composer-seat] {{
  background: linear-gradient(
    180deg,
    transparent 0px,
    color-mix(in srgb, var(--nl-canvas) 82%, transparent) 38px
  );
}}

/* 顶部对话导航栏 Top App Bar：毛玻璃底条 + Segmented Control 分段切换标签
 * 兼容 DSH 0.2.2+ / 0.2.3-alpha.4：清零 .tab 的负外边距 (-10px) 与 min-height: 35px，并配 corner-shape: round */
header:has([data-conversation-header-leading]) {{
  background: color-mix(in srgb, var(--nl-canvas) 76%, transparent);
  border-bottom: 1px solid color-mix(in srgb, var(--nl-accent) 14%, var(--dsw-alias-border-l1));
  backdrop-filter: blur(14px) saturate(1.2);
}}

header:has([data-conversation-header-leading]) div:has(> [data-conversation-tabs]) {{
  align-items: center;
  padding-bottom: 8px;
}}

header:has([data-conversation-header-leading]) [role="tablist"] {{
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 3px;
  min-height: 0;
  border-radius: var(--nl-r-pill);
  corner-shape: round;
  background: color-mix(in srgb, var(--nl-accent) 7%, var(--dsw-alias-bg-layer-1));
  border: 1px solid color-mix(in srgb, var(--nl-accent) 18%, var(--dsw-alias-border-l1));
}}

header:has([data-conversation-header-leading]) [role="tab"] {{
  margin: 0 !important;
  min-height: 0 !important;
  padding: 4px 13px !important;
  border-radius: var(--nl-r-pill);
  corner-shape: round;
  font-size: 12px;
  line-height: 18px;
  font-weight: 600;
  border-bottom: none !important;
}}

header:has([data-conversation-header-leading]) [data-conversation-tabs] + * button {{
  margin-top: 0;
}}

header:has([data-conversation-header-leading]) [role="tab"]::before,
header:has([data-conversation-header-leading]) [role="tab"]::after {{
  display: none !important;
}}

header:has([data-conversation-header-leading]) [role="tab"][aria-selected="true"] {{
  background: color-mix(in srgb, var(--nl-accent) 20%, transparent);
  color: var(--nl-accent-text);
  font-weight: 700;
  box-shadow:
    0 2px 8px -3px color-mix(in srgb, var(--nl-accent) 40%, transparent),
    inset 0 1px 0 var(--nl-hi);
}}

/* ---------------------------------------------------------------------------
 * 3.1 侧栏重塑：M3 Expressive 胶囊「+ 新会话」（hover 一次扫光）+ 导航微移 + 选中态发光轨
 * ------------------------------------------------------------------------- */
div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) > [data-window-drag] + button,
[data-dsh-surface="sidebar"] [data-window-drag] + button,
[data-slot="sidebar.session.action"] > button:first-child {{
  position: relative;
  overflow: hidden;
  border-radius: var(--nl-r-pill);
  corner-shape: round;
  background: linear-gradient(
    135deg,
    color-mix(in srgb, var(--nl-accent) 22%, transparent) 0%,
    color-mix(in srgb, var(--nl-accent) 9%, transparent) 100%
  );
  border: 1px solid color-mix(in srgb, var(--nl-accent) 44%, transparent);
  color: var(--nl-accent-text);
  font-weight: 700;
  box-shadow:
    inset 0 1px 0 var(--nl-hi),
    0 8px 18px -10px color-mix(in srgb, var(--nl-accent) 34%, transparent);
  transition: transform 220ms var(--nl-ease-spring), box-shadow 220ms var(--nl-ease-emphasized),
              border-color 180ms ease, background 180ms ease;
}}

div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) > [data-window-drag] + button::after,
[data-dsh-surface="sidebar"] [data-window-drag] + button::after,
[data-slot="sidebar.session.action"] > button:first-child::after {{
  content: '';
  position: absolute;
  inset: 0;
  transform: translateX(-120%);
  background: linear-gradient(110deg, transparent 36%, color-mix(in srgb, #ffffff 36%, transparent) 50%, transparent 64%);
  transition: transform 640ms var(--nl-ease-emphasized);
  pointer-events: none;
}}

div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) > [data-window-drag] + button:hover::after,
[data-dsh-surface="sidebar"] [data-window-drag] + button:hover::after,
[data-slot="sidebar.session.action"] > button:first-child:hover::after {{
  transform: translateX(120%);
}}

div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) > [data-window-drag] + button:hover,
[data-dsh-surface="sidebar"] [data-window-drag] + button:hover,
[data-slot="sidebar.session.action"] > button:first-child:hover {{
  transform: translateY(-1px);
  border-color: color-mix(in srgb, var(--nl-accent) 66%, transparent);
  box-shadow:
    inset 0 1px 0 var(--nl-hi),
    0 10px 22px -8px color-mix(in srgb, var(--nl-accent) 44%, transparent);
}}

div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) > [data-window-drag] + button:active,
[data-dsh-surface="sidebar"] [data-window-drag] + button:active,
[data-slot="sidebar.session.action"] > button:first-child:active {{
  transform: scale(0.97);
}}

/* 侧栏收起窄轨态下还原 36px 图标按钮轻盈感，不画重胶囊外框 */
[data-sidebar-collapsed] [data-slot="sidebar.session.action"] > button:first-child {{
  background: transparent;
  border-color: transparent;
  box-shadow: none;
}}

/* 侧栏导航与工作区 Tree View 条目：悬停顺滑右移 3px，选中态胶囊渐变 + 左侧发光竖轨 */
div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) nav button,
[data-dsh-part="sidebar-entry"],
[role="treeitem"] {{
  border-radius: var(--nl-r-sm);
  transition: transform 200ms var(--nl-ease-emphasized), background-color 160ms ease,
              color 160ms ease, box-shadow 180ms ease;
}}

div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) nav button:hover,
[data-dsh-part="sidebar-entry"]:hover,
[role="treeitem"]:hover {{
  transform: translateX(3px);
}}

[data-dsh-part="sidebar-entry"][aria-selected="true"],
[role="treeitem"][aria-selected="true"],
div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) [aria-current="page"] {{
  background: linear-gradient(
    90deg,
    color-mix(in srgb, var(--nl-accent) 18%, transparent) 0%,
    color-mix(in srgb, var(--nl-accent) 5%, transparent) 100%
  );
  border: 1px solid color-mix(in srgb, var(--nl-accent) 26%, transparent);
  box-shadow:
    inset 3px 0 0 var(--nl-accent-text),
    0 4px 12px -6px color-mix(in srgb, var(--nl-accent) 26%, transparent);
  font-weight: 700;
}}

/* ---------------------------------------------------------------------------
 * 3.2 悬浮输入舱 Floating Composer（L3 浮层：26px 圆角 + 内高光 + 一次性点亮焦点环）
 * ------------------------------------------------------------------------- */
[data-composer-card] {{
  border-radius: var(--nl-r-composer);
  border: 1px solid color-mix(in srgb, var(--nl-accent) 20%, var(--dsw-alias-border-l2));
  background: color-mix(in srgb, var(--nl-elevated) 92%, transparent);
  backdrop-filter: blur(18px) saturate(1.15);
  box-shadow: var(--nl-shadow-3), inset 0 1px 0 var(--nl-hi);
  transition: transform 240ms var(--nl-ease-emphasized), border-color 220ms ease, box-shadow 240ms ease;
}}

[data-composer-card]:focus-within {{
  transform: translateY(-1px);
  border-color: color-mix(in srgb, var(--nl-accent) 60%, transparent);
  box-shadow:
    var(--nl-shadow-3),
    0 0 0 2px color-mix(in srgb, var(--nl-accent) 32%, transparent),
    0 0 0 8px color-mix(in srgb, var(--nl-accent) 9%, transparent),
    inset 0 1px 0 var(--nl-hi);
}}

/* 输入舱顶部与内部的胶囊 Chip */
[data-dsh-part="composer-chip"],
[data-composer-chip],
[data-composer-dock] button[aria-haspopup] {{
  border-radius: var(--nl-r-pill);
  corner-shape: round;
  border: 1px solid color-mix(in srgb, var(--nl-accent) 22%, var(--dsw-alias-border-l1));
  background: color-mix(in srgb, var(--nl-elevated) 76%, transparent);
  box-shadow: inset 0 1px 0 var(--nl-hi);
  backdrop-filter: blur(10px);
  transition: transform 180ms var(--nl-ease-spring), border-color 160ms ease, background-color 160ms ease;
}}

[data-dsh-part="composer-chip"]:hover,
[data-composer-chip]:hover,
[data-composer-dock] button[aria-haspopup]:hover {{
  transform: translateY(-1px);
  border-color: color-mix(in srgb, var(--nl-accent) 48%, transparent);
}}

/* ---------------------------------------------------------------------------
 * 3.3 弹窗 / 浮层（L3/L4 层级；绝不给全屏容器 [data-shell-overlay] 加 blur）
 * ------------------------------------------------------------------------- */
[role="dialog"],
[data-dsh-surface="overlay"] {{
  border: 1px solid color-mix(in srgb, var(--nl-accent) 24%, var(--dsw-alias-border-l2));
  border-radius: var(--nl-r-xl);
  box-shadow: var(--nl-shadow-3), inset 0 1px 0 var(--nl-hi);
  backdrop-filter: blur(16px) saturate(1.15);
  animation: nl-modal-scale-in 240ms var(--nl-ease-spring) 1;
}}

[role="menu"],
[role="listbox"] {{
  border-radius: var(--nl-r-md);
  border: 1px solid color-mix(in srgb, var(--nl-accent) 22%, var(--dsw-alias-border-l2));
  box-shadow: var(--nl-shadow-2), inset 0 1px 0 var(--nl-hi);
  backdrop-filter: blur(16px) saturate(1.15);
  transform-origin: top center;
  animation: nl-popover-in 180ms var(--nl-ease-out) 1;
}}

@keyframes nl-modal-scale-in {{
  0%   {{ opacity: 0; transform: scale(0.96) translateY(8px); }}
  100% {{ opacity: 1; transform: scale(1) translateY(0); }}
}}

@keyframes nl-popover-in {{
  0%   {{ opacity: 0; transform: scale(0.96) translateY(-4px); }}
  100% {{ opacity: 1; transform: scale(1) translateY(0); }}
}}

/* ---------------------------------------------------------------------------
 * 3.4 对话流卡片（v3 分层：L1 思考纸面 / L2 终端浮层 / 不对称气泡）
 * ------------------------------------------------------------------------- */
[data-chat-turn] {{
  animation: nl-slide-in-up 260ms var(--nl-ease-emphasized) 1;
}}

@keyframes nl-slide-in-up {{
  0%   {{ opacity: 0; transform: translateY(8px); }}
  100% {{ opacity: 1; transform: translateY(0); }}
}}

/* 用户气泡：绝不给外层 100% 宽的 [data-chat-flow-kind="user"] 行容器上底色，
 * 精准命中内部紧凑的 userStack > bubble 节点，给 Nightcord 不对称胶囊圆角 (20px 20px 6px 20px) */
[data-chat-flow-kind="user"] {{
  background: transparent;
  border: none;
  box-shadow: none;
}}

[data-chat-flow-kind="user"] > div > div:first-child > div:first-child:not([data-message-attachments]),
[data-chat-flow-kind="user"] > div > div:first-child > [data-message-attachments] + div {{
  border-radius: 20px 20px 6px 20px !important;
  border: 1px solid color-mix(in srgb, var(--nl-accent) 26%, transparent);
  background: linear-gradient(
    135deg,
    color-mix(in srgb, var(--nl-accent) 16%, var(--nl-elevated)) 0%,
    color-mix(in srgb, var(--nl-accent) 6%, var(--nl-elevated)) 100%
  ) !important;
  box-shadow: var(--nl-shadow-1), inset 0 1px 0 var(--nl-hi);
}}

/* 工具调用 / 工作流 / Markdown 代码块：L2 终端浮层 + 3px 左侧发光轨
 * （绝不给 [data-chat-flow-kind="turn-process"] 加框，运行中它是 0px 空节点） */
[data-chat-flow-kind="tool-call"],
[data-chat-flow-kind="workflow-run"],
.md-code-block,
div:has(> div > [data-code-block-banner]) {{
  border-radius: var(--nl-r-md) !important;
  border: 1px solid color-mix(in srgb, var(--nl-accent) 20%, var(--dsw-alias-border-l2)) !important;
  border-left: 3px solid var(--nl-accent-text) !important;
  background: color-mix(in srgb, var(--nl-elevated) 92%, transparent) !important;
  box-shadow: var(--nl-shadow-2), inset 0 1px 0 var(--nl-hi);
  transition: border-color 180ms ease, box-shadow 200ms ease;
}}

[data-chat-flow-kind="tool-call"]:hover,
[data-chat-flow-kind="workflow-run"]:hover,
.md-code-block:hover,
div:has(> div > [data-code-block-banner]):hover {{
  border-color: color-mix(in srgb, var(--nl-accent) 44%, var(--dsw-alias-border-l2)) !important;
  border-left-color: var(--nl-accent) !important;
}}

/* 思考过程 ReasoningRow ([data-variant="think"])：L1 轻纸面 + 虚线左轨，收敛不过度抢戏 */
[data-variant="think"] {{
  border-radius: var(--nl-r-md);
  border-left: 2px dotted color-mix(in srgb, var(--nl-accent) 42%, transparent);
  background: color-mix(in srgb, var(--nl-soft) 62%, transparent);
  padding: 2px 10px;
}}

[data-variant="think"][data-expanded] {{
  padding: 6px 12px 10px;
  border: 1px solid var(--dsw-alias-border-l1);
  border-left: 2.5px dotted color-mix(in srgb, var(--nl-accent) 56%, transparent);
  background: color-mix(in srgb, var(--nl-soft) 72%, transparent);
}}

[data-variant="think"] [data-disclosure-row] {{
  color: var(--nl-body-strong) !important;
}}

[data-code-block-banner] {{
  background: color-mix(in srgb, var(--nl-accent) 8%, var(--dsw-alias-bg-layer-2)) !important;
  border-bottom: 1px solid var(--dsw-alias-border-l1);
  border-top-right-radius: 13px;
  border-top-left-radius: 10px;
}}

/* 输入舱内发送按钮圆形胶囊化 + 内高光微光 */
[data-composer-card] button[type="submit"],
[data-composer-card] button[aria-label*="发送"],
[data-composer-card] button[aria-label*="Send"],
[data-composer-card] button[aria-label*="停止"],
[data-composer-card] button[aria-label*="Stop"] {{
  border-radius: var(--nl-r-pill) !important;
  corner-shape: round;
  box-shadow:
    0 6px 16px -6px color-mix(in srgb, var(--nl-accent) 56%, transparent),
    inset 0 1px 0 color-mix(in srgb, #ffffff 28%, transparent);
}}

[data-composer-card] button[type="submit"]:hover,
[data-composer-card] button[aria-label*="发送"]:hover,
[data-composer-card] button[aria-label*="Send"]:hover {{
  transform: scale(1.07);
}}

[data-composer-card] button[type="submit"]:active,
[data-composer-card] button[aria-label*="发送"]:active,
[data-composer-card] button[aria-label*="Send"]:active {{
  transform: scale(0.92);
}}

/* ---------------------------------------------------------------------------
 * 3.8 统计视图（v3 实机 KPI 摘要卡片 + 用时占比条 + 玻璃态 11 列表格）
 * ------------------------------------------------------------------------- */
.nl-stats-summary {{
  flex: none;
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 12px 20px 10px;
}}

.nl-kpi-row {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}}

.nl-kpi {{
  padding: 11px 14px;
  border-radius: var(--nl-r-lg);
  background: color-mix(in srgb, var(--nl-elevated) 82%, transparent);
  border: 1px solid var(--nl-hairline);
  box-shadow: var(--nl-shadow-1), inset 0 1px 0 var(--nl-hi);
  backdrop-filter: blur(10px);
  min-width: 0;
}}

.nl-kpi-k {{
  font-family: var(--dsw-font-family-code, ui-monospace, monospace);
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: .1em;
  color: var(--nl-muted-soft);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}

.nl-kpi-v {{
  margin-top: 5px;
  font-size: 20px;
  font-weight: 700;
  color: var(--nl-ink);
  font-variant-numeric: tabular-nums;
  line-height: 1.15;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}

.nl-kpi-unit {{
  font-size: 11px;
  font-weight: 600;
  color: var(--nl-muted);
  margin-left: 3px;
}}

.nl-kpi-d {{
  margin-top: 3px;
  font-size: 11px;
  color: var(--nl-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}

.nl-share {{
  padding: 10px 14px;
  border-radius: var(--nl-r-lg);
  background: color-mix(in srgb, var(--nl-elevated) 82%, transparent);
  border: 1px solid var(--nl-hairline);
  box-shadow: var(--nl-shadow-1), inset 0 1px 0 var(--nl-hi);
  backdrop-filter: blur(10px);
}}

.nl-share-head {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}}

.nl-share-title {{
  font-size: 12px;
  font-weight: 700;
  color: var(--nl-ink);
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}}

.nl-share-right {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  flex: none;
}}

.nl-share-meta {{
  font-family: var(--dsw-font-family-code, ui-monospace, monospace);
  font-size: 10.5px;
  color: var(--nl-muted-soft);
  font-variant-numeric: tabular-nums;
}}

.nl-share-toggle {{
  padding: 2px 9px;
  border-radius: var(--nl-r-pill);
  corner-shape: round;
  border: 1px solid var(--nl-hairline);
  background: color-mix(in srgb, var(--nl-card) 82%, transparent);
  color: var(--nl-muted);
  font-size: 10.5px;
  font-weight: 600;
  cursor: pointer;
}}

.nl-share-toggle:hover {{
  color: var(--nl-ink);
  border-color: color-mix(in srgb, var(--nl-accent) 44%, var(--nl-hairline));
}}

.nl-share-bar {{
  display: flex;
  height: 9px;
  margin-top: 9px;
  overflow: hidden;
  border-radius: var(--nl-r-pill);
  corner-shape: round;
  background: var(--nl-card);
}}

.nl-stats-summary[data-collapsed="true"] .nl-share-bar {{
  height: 6px;
  margin-top: 7px;
}}

.nl-share-bar i {{
  display: block;
  height: 100%;
  transition: width 360ms var(--nl-ease-emphasized);
}}

.nl-seg-model {{
  background: var(--dsw-alias-chart-messages);
}}

.nl-seg-tool {{
  background: var(--nl-warning);
}}

.nl-seg-rest {{
  background: var(--dsw-alias-chart-system);
}}

.nl-share-legend {{
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 8px;
  font-size: 11px;
  color: var(--nl-muted);
}}

.nl-share-legend > span {{
  display: inline-flex;
  align-items: center;
  gap: 5px;
}}

.nl-share-legend i {{
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  corner-shape: round;
}}

.nl-share-legend b {{
  color: var(--nl-ink);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}}

.nl-share-dur {{
  color: var(--nl-muted-soft);
  font-variant-numeric: tabular-nums;
}}

@media (max-width: 960px) {{
  .nl-kpi-row {{
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }}
}}

/* DSH 实机 11 列统计表：圆角毛玻璃卡片外框 + 角色微染色轮次行 */
[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table {{
  border-collapse: separate;
  border-spacing: 0;
  border-radius: var(--nl-r-lg);
  border: 1px solid var(--nl-hairline);
  background: color-mix(in srgb, var(--nl-elevated) 72%, transparent);
  box-shadow: var(--nl-shadow-1), inset 0 1px 0 var(--nl-hi);
  backdrop-filter: blur(8px);
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table thead th {{
  background: color-mix(in srgb, var(--nl-soft) 92%, transparent);
  border-bottom: 1px solid var(--nl-hairline);
  padding-top: 7px;
  padding-bottom: 7px;
  color: var(--nl-muted-soft);
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table thead th:first-child {{
  border-top-left-radius: calc(var(--nl-r-lg) - 1px);
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table thead th:last-child {{
  border-top-right-radius: calc(var(--nl-r-lg) - 1px);
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table tbody tr[data-turn] {{
  background: color-mix(in srgb, var(--nl-accent) 4.5%, transparent);
  transition: background-color 140ms ease;
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table tbody tr[data-turn]:hover {{
  background: color-mix(in srgb, var(--nl-accent) 9%, transparent);
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table tfoot tr td {{
  background: color-mix(in srgb, var(--nl-soft) 92%, transparent);
  border-top: 1px solid var(--nl-hairline);
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table tfoot tr td:first-child {{
  border-bottom-left-radius: calc(var(--nl-r-lg) - 1px);
}}

[data-conversation-composer-overlay]:has(#stats-display-options) [role="region"] > table tfoot tr td:last-child {{
  border-bottom-right-radius: calc(var(--nl-r-lg) - 1px);
}}

/* ---------------------------------------------------------------------------
 * 3.9 轨迹视图（v3 透底氛围 + 3 轨时间轴条带和谐配色 + 角色标签与轮次分隔）
 * ------------------------------------------------------------------------- */
[data-conversation-composer-overlay]:has([data-timeline-span], tr[data-trajectory-row-key]) > div:first-child {{
  background: color-mix(in srgb, var(--nl-elevated) 78%, transparent) !important;
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--nl-hairline) !important;
}}

[data-conversation-composer-overlay]:has([data-timeline-span], tr[data-trajectory-row-key]) button[aria-pressed="true"] {{
  color: var(--nl-accent-text) !important;
  background: color-mix(in srgb, var(--nl-accent) 14%, transparent) !important;
}}

/* 3 轨甘特时间轴外容器：半透明 L2 卡片，避免黑漆漆死板色块 */
div:has(> div > [data-timeline-span]),
div:has(> div > div > [data-timeline-span]) {{
  background: color-mix(in srgb, var(--nl-soft) 72%, transparent);
}}

/* 轨迹时间轴色条：圆角胶囊化 + 温润琥珀工具色（彻底消除暗色下刺眼纯白条） */
[data-timeline-span] {{
  border-radius: 3px !important;
}}

[data-timeline-span="user"] {{
  background: var(--nl-accent) !important;
}}

[data-timeline-span="context"] {{
  background: color-mix(in srgb, var(--nl-success) 72%, var(--nl-muted)) !important;
}}

[data-timeline-span="tool"],
[data-timeline-span="subtool"] {{
  background: var(--nl-warning) !important;
}}

[data-timeline-span][data-error="true"] {{
  background: var(--nl-error) !important;
}}

[data-timeline-span][data-current="true"] {{
  box-shadow:
    0 0 0 1px var(--nl-elevated),
    0 0 0 2.5px color-mix(in srgb, var(--nl-accent) 88%, transparent) !important;
}}

/* 轨迹步骤账本：半透明玻璃面透出 v3 氛围，轮次首行与选中态带角色微染色 */
[data-conversation-composer-overlay]:has(tr[data-trajectory-row-key]) div:has(> table),
[data-conversation-composer-overlay]:has(tr[data-trajectory-row-key]) div:has(> div > table) {{
  background: transparent !important;
}}

table:has(tr[data-trajectory-row-key]) {{
  background: color-mix(in srgb, var(--nl-elevated) 62%, transparent) !important;
  backdrop-filter: blur(6px);
}}

table:has(tr[data-trajectory-row-key]) tbody tr[data-turn-start="true"] {{
  background: color-mix(in srgb, var(--nl-accent) 4.5%, transparent);
}}

table:has(tr[data-trajectory-row-key]) tbody tr[data-selected="true"] {{
  background: color-mix(in srgb, var(--nl-accent) 14%, transparent) !important;
}}

/* 轨迹左侧事件角色徽章（用户 / 上下文 / 助手 / 工具 / 子工具） */
[data-role-kind] {{
  border-radius: 5px;
  font-weight: 600;
}}

[data-role-kind="user"] {{
  background: color-mix(in srgb, var(--nl-accent) 16%, transparent);
  color: var(--nl-accent-text);
  border: 1px solid color-mix(in srgb, var(--nl-accent) 28%, transparent);
}}

[data-role-kind="context"] {{
  background: color-mix(in srgb, var(--nl-success) 14%, transparent);
  color: var(--nl-success);
  border: 1px solid color-mix(in srgb, var(--nl-success) 26%, transparent);
}}

[data-role-kind="message"],
[data-role-kind="assistant"] {{
  background: color-mix(in srgb, var(--dsw-alias-chart-tools) 14%, transparent);
  color: var(--nl-accent-text);
  border: 1px solid color-mix(in srgb, var(--dsw-alias-chart-tools) 26%, transparent);
}}

[data-role-kind="tool"],
[data-role-kind="subtool"] {{
  background: color-mix(in srgb, var(--nl-warning) 15%, transparent);
  color: var(--nl-warning);
  border: 1px solid color-mix(in srgb, var(--nl-warning) 28%, transparent);
}}

/* 注意：这里**不设** overflow:hidden —— 这些节点装着工具输出与思考文本，
 * 剪裁只可能丢信息。 */

button,
[role="button"],
[role="tab"],
[role="menuitem"] {{
  border-radius: var(--dan-radius-md);
}}

[role="tooltip"] {{
  border-radius: 8px;
  font-family: var(--dsw-font-family);
  font-size: 12px;
  animation: nl-popover-in 150ms var(--nl-ease-out) 1;
}}

/* ---------------------------------------------------------------------------
 * 4. 焦点环 & 微交互（Micro-interaction）
 * ------------------------------------------------------------------------- */
:focus-visible {{
  outline: 2px solid var(--dan-accent);
  outline-offset: 2px;
}}

button,
[role="button"],
[role="tab"],
a {{
  transition: background-color 180ms var(--nl-ease-emphasized),
              border-color 180ms var(--nl-ease-emphasized),
              color 180ms var(--nl-ease-emphasized),
              transform 200ms var(--nl-ease-spring),
              box-shadow 200ms var(--nl-ease-emphasized),
              opacity 160ms ease;
}}

/* ---------------------------------------------------------------------------
 * 5. 第三方插件中立化 —— 让它们的界面也贴齐本套皮肤的语言
 * ------------------------------------------------------------------------- */
[data-dsh-part="lever-track"],
[data-dsh-part="lever-arm"] {{
  border-radius: 9999px;
  corner-shape: round;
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
 * 5.3 官方素材落位：组合 logo 落款 / 空状态舞台立绘 / 表情彩蛋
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
  opacity: .12;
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
  -webkit-mask-image: linear-gradient(to top, transparent 0%, #000 28%, #000 100%);
  mask-image: linear-gradient(to top, transparent 0%, #000 28%, #000 100%);
  transition: opacity 280ms var(--nl-ease-emphasized);
}}

/* 隐藏 DSH 0.2.3-alpha.4 官方首屏跳跃字符串虎鲸画布（兜底保障） */
canvas[data-home-whale] {{
  display: none !important;
}}

/* 表情彩蛋变量 */
body[data-nl-character="kanade"] {{ --nl-stamp-greet: url(assets/stamps/kanade/stamp0190.png); }}
body[data-nl-character="mafuyu"] {{ --nl-stamp-greet: url(assets/stamps/mafuyu/stamp0201.png); }}
body[data-nl-character="ena"]    {{ --nl-stamp-greet: url(assets/stamps/ena/stamp0210.png); }}
body[data-nl-character="mizuki"] {{ --nl-stamp-greet: url(assets/stamps/mizuki/stamp0221.png); }}
body[data-nl-character="kanade"] {{ --nl-stamp-work: url(assets/stamps/kanade/stamp0028.png); }}
body[data-nl-character="mafuyu"] {{ --nl-stamp-work: url(assets/stamps/mafuyu/stamp0205.png); }}
body[data-nl-character="ena"]    {{ --nl-stamp-work: url(assets/stamps/ena/stamp0211.png); }}
body[data-nl-character="mizuki"] {{ --nl-stamp-work: url(assets/stamps/mizuki/stamp0222.png); }}

@keyframes nl-shimmer-sweep {{
  0%   {{ background-position: -200% 0; }}
  100% {{ background-position: 200% 0; }}
}}

/* ---------------------------------------------------------------------------
 * 5.35 思考指示（思考中）→ 角色表情包 Pop In 轮换 + Shimmer
 * ------------------------------------------------------------------------- */
{stamp_vars}

/* 思考指示胶囊容器：毛玻璃圆角胶囊包裹 40px 清晰表情包 + 思考文字，去掉多馀内嵌分割线
 * 兼容 DSH 0.2.2+ / 0.2.3-alpha.4：跳过 data-holding 空占位态，并配 corner-shape: round + v3 内高光 */
[data-chat-running]:not([data-holding]) {{
  display: inline-flex !important;
  flex-direction: row !important;
  align-items: center !important;
  width: fit-content;
  max-width: 100%;
  min-height: 46px;
  padding: 4px 16px 4px 6px;
  border-radius: var(--nl-r-pill);
  corner-shape: round;
  background: color-mix(in srgb, var(--nl-elevated) 84%, transparent);
  border: 1px solid color-mix(in srgb, var(--nl-accent) 26%, transparent);
  box-shadow: var(--nl-shadow-1), inset 0 1px 0 var(--nl-hi);
  backdrop-filter: blur(12px);
}}

[data-chat-running] > span[aria-hidden="true"]:not(:has(> svg)) {{
  display: none !important;
}}

[data-chat-running] span[aria-hidden="true"]:has(> svg) > * {{
  display: none !important;
}}

[data-chat-running] span[aria-hidden="true"]:has(> svg) {{
  position: relative;
  width: 40px !important;
  height: 40px !important;
  min-width: 40px;
  min-height: 40px;
  flex: none;
  overflow: visible !important;
  contain: layout style !important;
}}

[data-chat-running] span[aria-hidden="true"]:has(> svg)::before {{
  content: '';
  position: absolute;
  inset: 0;
  background: var(--nl-stamp-1, var(--nl-stamp-work, none)) center / contain no-repeat;
  border-radius: 8px;
  filter: drop-shadow(0 3px 8px color-mix(in srgb, var(--nl-accent) 36%, transparent));
  animation:
    nl-stamp-pop .38s var(--nl-ease-spring) 1,
    nl-stamp-cycle {stamp_cycle:g}s step-end infinite;
}}

@keyframes nl-stamp-pop {{
  0%   {{ transform: scale(.55) rotate(-8deg); opacity: 0; }}
  70%  {{ transform: scale(1.08) rotate(3deg); opacity: 1; }}
  100% {{ transform: scale(1) rotate(0deg); opacity: 1; }}
}}

/* ---------------------------------------------------------------------------
 * 5.4 错误态（Error State · Shake + 25時碎心双色故障偏移）
 * ------------------------------------------------------------------------- */
[aria-invalid="true"],
[data-dsh-state="error"] {{
  border-color: var(--dsw-alias-state-error-primary);
  animation: nl-error-shake 380ms var(--nl-ease-emphasized) 1;
}}

@keyframes nl-error-shake {{
  0%, 100% {{ transform: translateX(0); box-shadow: none; }}
  20% {{ transform: translateX(-6px); box-shadow: -2.5px 0 0 rgba(255, 82, 119, .55), 2.5px 0 0 rgba(110, 220, 255, .55); }}
  40% {{ transform: translateX(5px); box-shadow: 2.5px 0 0 rgba(255, 82, 119, .55), -2.5px 0 0 rgba(110, 220, 255, .55); }}
  60% {{ transform: translateX(-3px); }}
  80% {{ transform: translateX(2px); }}
}}

/* ---------------------------------------------------------------------------
 * 5.5 问候语极光流光（Aurora Wash + Blur Transition）
 *
 * 融合渐变（gemini-design-language 接口规则）：蓝 #4285F4 → 紫 #9B72CB →
 * 珊瑚 #D96570 → 角色形象色（var(--nl-accent-text)）。
 * ------------------------------------------------------------------------- */
[data-slot="conversation.hero.brand.mark"] + h1,
[data-slot="conversation.hero.brand.mark"] + h2,
span:has(> [data-slot="conversation.hero.brand.mark"]) + span > span:first-child {{
  background: linear-gradient(95deg, #4285F4 0%, #9B72CB 34%, #D96570 64%, var(--nl-accent-text) 100%);
  background-size: 300% 100%;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-weight: 700;
  letter-spacing: -0.015em;
  animation: nl-gradient-flow 12s ease-in-out infinite, nl-blur-reveal 340ms var(--nl-ease-emphasized) 1;
}}

@keyframes nl-gradient-flow {{
  0%   {{ background-position: 0% 50%; }}
  50%  {{ background-position: 100% 50%; }}
  100% {{ background-position: 0% 50%; }}
}}

@keyframes nl-blur-reveal {{
  0%   {{ opacity: 0; filter: blur(6px); transform: translateY(6px); }}
  100% {{ opacity: 1; filter: blur(0px); transform: translateY(0); }}
}}

/* ---------------------------------------------------------------------------
 * 6. 玻璃态 —— 背景图 / 壁纸激活时的磨砂（用官方的 body:is 写法）
 * ------------------------------------------------------------------------- */
body:is([data-dsh-backdrop-active], [data-dsh-wallpaper-active]) [data-composer-card] {{
  backdrop-filter: blur(14px);
  background: color-mix(in srgb, var(--dsw-specific-input-major) 76%, transparent);
}}

body:is([data-dsh-backdrop-active], [data-dsh-wallpaper-active]) [data-dsh-surface="sidebar"],
body:is([data-dsh-backdrop-active], [data-dsh-wallpaper-active]) div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) {{
  backdrop-filter: blur(12px);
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
 * 8. 无障碍减少动态（Reduced Motion · 图鉴纪律：降级为纯 Fade）
 * ------------------------------------------------------------------------- */
@media (prefers-reduced-motion: reduce) {{
  button, [role="button"], [role="tab"], a, ::-webkit-scrollbar-thumb,
  [data-composer-card], [data-dsh-part="composer-chip"], [data-composer-chip],
  div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) nav button,
  [data-dsh-part="sidebar-entry"], [role="treeitem"] {{
    transition: opacity 150ms ease, background-color 150ms ease, border-color 150ms ease;
    transform: none !important;
  }}
  [data-composer-card]:focus-within,
  div:has(> [data-window-drag] [data-slot="sidebar.brand.mark"]) > [data-window-drag] + button::after,
  [data-slot="sidebar.session.action"] > button:first-child::after,
  [data-chat-running] span[aria-hidden="true"]:has(> svg)::before,
  [aria-invalid="true"], [data-dsh-state="error"],
  [role="dialog"], [data-dsh-surface="overlay"],
  [role="menu"], [role="listbox"], [role="tooltip"], [data-chat-turn],
  [data-slot="conversation.hero.brand.mark"] + h1,
  [data-slot="conversation.hero.brand.mark"] + h2,
  span:has(> [data-slot="conversation.hero.brand.mark"]) + span > span:first-child {{
    animation: none !important;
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