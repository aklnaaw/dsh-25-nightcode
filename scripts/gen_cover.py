#!/usr/bin/env python3
"""生成 B 站视频封面（16:9 1920x1080 与 4:3 1600x1200）。

展示《25時、ナイトコードで。》DSH 主题插件的完整卖点：
- 上排（夜面 · 打歌服 no002）+ 下排（苍白面 · 常服 no001）双立绘同框
- 四人形象色（宵崎奏 #BB6688 / 朝比奈真冬 #8888CC / 東雲絵名 #CCAA88 / 暁山瑞希 #DDAACC）
- DSH 实机亮/暗双面预览截图 + 融合渐变副标题
"""

import base64
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "skins" / "nightcode" / "assets"
PREVIEW = ROOT / "skins" / "nightcode" / "preview"
FONTS = ASSETS / "fonts"
WORK = pathlib.Path("/tmp/nightcode-cover-build")
OUT = ROOT / "cover"
CHROME = "/opt/google/chrome/chrome"

CHARACTERS = [
    {
        "id": "kanade", "name": "宵崎奏", "handle": "K", "accent": "#BB6688",
        "light_bg": "#f7f7f8", "light_ink": "#1d1a21",
        "stage": "characters/res017_no002-normal.png",
        "casual": "characters/res017_no001-normal.png",
        "avatar": "characters/avatar-kanade.png",
    },
    {
        "id": "mafuyu", "name": "朝比奈真冬", "handle": "Yuki", "accent": "#8888CC",
        "light_bg": "#f5f5fb", "light_ink": "#191926",
        "stage": "characters/res018_no002-normal.png",
        "casual": "characters/res018_no001-normal.png",
        "avatar": "characters/avatar-mafuyu.png",
    },
    {
        "id": "ena", "name": "東雲絵名", "handle": "えななん", "accent": "#CCAA88",
        "light_bg": "#f7f6f4", "light_ink": "#201d19",
        "stage": "characters/res019_no002-normal.png",
        "casual": "characters/res019_no001-normal.png",
        "avatar": "characters/avatar-ena.png",
    },
    {
        "id": "mizuki", "name": "暁山瑞希", "handle": "Amia", "accent": "#DDAACC",
        "light_bg": "#fbf3f9", "light_ink": "#221921",
        "stage": "characters/res020_no002-normal.png",
        "casual": "characters/res020_no001-normal.png",
        "avatar": "characters/avatar-mizuki.png",
    },
]


def data_uri(path: pathlib.Path, mime: str) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def font_face(family: str, filename: str, weight: str) -> str:
    uri = data_uri(FONTS / filename, "font/woff2")
    return (
        f"@font-face{{font-family:'{family}';"
        f"src:url({uri}) format('woff2');"
        f"font-weight:{weight};font-display:block;}}"
    )


def render_card_column(c: dict) -> str:
    stage_uri = data_uri(ASSETS / c["stage"], "image/png")
    casual_uri = data_uri(ASSETS / c["casual"], "image/png")
    av_uri = data_uri(ASSETS / c["avatar"], "image/png")
    return f"""
    <div class="col-pair" style="--ac:{c['accent']};--lbg:{c['light_bg']};--link:{c['light_ink']}">
      <div class="char-card card-dark">
        <div class="card-glow-dark"></div>
        <span class="outfit-pill pill-dark">打歌服</span>
        <img class="char-portrait" src="{stage_uri}" alt="{c['name']} 打歌服">
        <div class="fade-dark"></div>
        <div class="char-meta meta-dark">
          <img class="char-av" src="{av_uri}" alt="">
          <div class="char-txt">
            <div class="char-name">{c['name']}</div>
            <div class="char-hex">{c['handle']} · {c['accent']}</div>
          </div>
        </div>
      </div>
      <div class="char-card card-light">
        <div class="card-glow-light"></div>
        <span class="outfit-pill pill-light">常服</span>
        <img class="char-portrait" src="{casual_uri}" alt="{c['name']} 常服">
        <div class="fade-light"></div>
        <div class="char-meta meta-light">
          <span class="light-dot"></span>
          <span class="light-sub">昼 · 苍白面</span>
        </div>
      </div>
    </div>"""


def build_html(mode: str, w: int, h: int) -> str:
    logo_uri = data_uri(ASSETS / "brand" / "25ji-logo-bordered.png", "image/png")
    dark_shot_uri = data_uri(PREVIEW / "dark.jpg", "image/jpeg")
    light_shot_uri = data_uri(PREVIEW / "light.jpg", "image/jpeg")
    kanade_stamp_uri = data_uri(ASSETS / "stamps" / "kanade" / "stamp0190.png", "image/png")
    mizuki_stamp_uri = data_uri(ASSETS / "stamps" / "mizuki" / "stamp0221.png", "image/png")

    cols_html = "\n".join(render_card_column(c) for c in CHARACTERS)
    is_43 = mode == "4x3"

    if not is_43:
        layout_css = """
        .canvas {
          padding: 58px 72px;
          display: grid;
          grid-template-columns: 710px 1fr;
          gap: 38px;
          align-items: stretch;
        }
        .left {
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          z-index: 3;
        }
        .title { font-size: 62px; line-height: 1.12; margin-top: 20px; }
        .subtitle { font-size: 35px; margin-top: 14px; }
        .tags { margin-top: 20px; gap: 10px; }
        .tag { font-size: 19px; padding: 8px 15px; }
        .preview-stack {
          position: relative;
          height: 390px;
          margin-top: 20px;
        }
        .shot-dark {
          position: absolute; left: 0; top: 48px; width: 525px; height: 328px;
          z-index: 2; transform: rotate(-1.2deg);
        }
        .shot-light {
          position: absolute; left: 186px; top: 0; width: 495px; height: 310px;
          z-index: 1; opacity: .97; transform: rotate(2.1deg);
        }
        .right {
          position: relative;
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 14px;
          align-items: stretch;
          z-index: 2;
        }
        .col-pair {
          display: grid;
          grid-template-rows: 1.06fr 0.94fr;
          gap: 12px;
        }
        .char-portrait { width: 110%; top: 16px; }
        .stamp-k { right: 64px; top: -36px; width: 100px; }
        .stamp-m { left: -30px; top: -32px; width: 100px; }
        """
    else:
        layout_css = """
        .canvas {
          padding: 54px 66px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
        }
        .top-row {
          display: flex;
          align-items: flex-start;
          justify-content: space-between;
          gap: 32px;
          z-index: 3;
        }
        .hero-copy { flex: 1; }
        .title { font-size: 58px; line-height: 1.12; margin-top: 16px; }
        .subtitle { font-size: 32px; margin-top: 12px; }
        .tags { margin-top: 16px; gap: 9px; }
        .tag { font-size: 18px; padding: 6px 13px; }
        .preview-stack {
          position: relative;
          width: 545px;
          height: 310px;
          flex: none;
          margin-top: 2px;
        }
        .shot-dark {
          position: absolute; left: 0; top: 38px; width: 432px; height: 270px;
          z-index: 2; transform: rotate(-1.4deg);
        }
        .shot-light {
          position: absolute; right: 0; top: 0; width: 404px; height: 252px;
          z-index: 1; opacity: .97; transform: rotate(2.2deg);
        }
        .right {
          position: relative;
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 16px;
          flex: 1;
          margin-top: 24px;
          z-index: 2;
        }
        .col-pair {
          display: grid;
          grid-template-rows: 1.06fr 0.94fr;
          gap: 12px;
        }
        .char-portrait { width: 94%; top: 10px; }
        .stamp-k { right: 62px; top: -42px; width: 98px; }
        .stamp-m { left: -24px; top: -38px; width: 96px; }
        """

    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
{font_face('M PLUS Rounded 1c', 'mplus-rounded-500.woff2', '500')}
{font_face('M PLUS Rounded 1c', 'mplus-rounded-700.woff2', '700')}
{font_face('JetBrains Mono', 'jetbrains-mono-100-800.woff2', '100 800')}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{w}px; height:{h}px; overflow:hidden; }}
body {{
  position: relative;
  background: #131118;
  color: #f4eff7;
  font-family: 'M PLUS Rounded 1c', 'Noto Sans CJK SC', 'Noto Sans CJK JP', sans-serif;
  -webkit-font-smoothing: antialiased;
}}

.bg-glow {{
  position: absolute; inset: 0;
  background:
    radial-gradient(ellipse 52% 58% at 18% 22%, rgba(136, 68, 153, .28) 0%, transparent 70%),
    radial-gradient(ellipse 46% 52% at 72% 28%, rgba(136, 136, 204, .20) 0%, transparent 68%),
    radial-gradient(ellipse 48% 55% at 86% 78%, rgba(221, 170, 204, .22) 0%, transparent 72%),
    radial-gradient(ellipse 44% 50% at 54% 82%, rgba(187, 102, 136, .18) 0%, transparent 70%),
    linear-gradient(135deg, #110f16 0%, #191522 55%, #14111a 100%);
}}
.bg-beams {{
  position: absolute; inset: 0;
  background-image:
    linear-gradient(124deg, transparent 62%, rgba(255,255,255,.028) 62.2%, rgba(255,255,255,.028) 64.6%, transparent 64.8%),
    linear-gradient(124deg, transparent 71%, rgba(221,170,204,.032) 71.2%, rgba(221,170,204,.032) 72.3%, transparent 72.5%),
    linear-gradient(124deg, transparent 83%, rgba(136,136,204,.025) 83.2%, rgba(136,136,204,.025) 84.1%, transparent 84.3%);
}}

.canvas {{ position: relative; width: 100%; height: 100%; z-index: 1; }}

.brand-row {{ display: flex; align-items: center; gap: 16px; }}
.brand-logo {{ height: 60px; width: auto; filter: drop-shadow(0 4px 16px rgba(0,0,0,.45)); }}
.badge {{
  display: inline-flex; align-items: center; gap: 8px;
  padding: 7px 16px; border-radius: 9999px;
  background: rgba(255,255,255,.07);
  border: 1px solid rgba(255,255,255,.16);
  font-family: 'JetBrains Mono', 'Noto Sans CJK SC', monospace;
  font-size: 19px; font-weight: 600; letter-spacing: .04em; color: #e9dff0;
}}
.badge-dot {{
  width: 10px; height: 10px; border-radius: 50%;
  background: linear-gradient(135deg, #BB6688, #8888CC, #DDAACC);
}}

.title {{
  font-weight: 800; letter-spacing: -0.02em; color: #ffffff;
  text-shadow: 0 8px 28px rgba(0,0,0,.45);
}}
.subtitle {{
  font-weight: 700; letter-spacing: .01em;
  background: linear-gradient(74deg, #4285F4 0%, #9B72CB 32%, #D96570 64%, #DDAACC 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}}
.tags {{ display: flex; flex-wrap: wrap; }}
.tag {{
  border-radius: 10px;
  background: rgba(255,255,255,.06);
  border: 1px solid rgba(255,255,255,.13);
  color: #e2d9ea; font-weight: 600;
}}

.shot {{
  border-radius: 14px; overflow: hidden;
  border: 1.5px solid rgba(255,255,255,.18);
  box-shadow: 0 22px 48px rgba(0,0,0,.62), 0 0 0 1px rgba(221,170,204,.16);
  background: #17141d;
}}
.shot img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.shot-pill {{
  position: absolute; left: 14px; bottom: 12px;
  padding: 4px 12px; border-radius: 9999px;
  font-size: 14px; font-weight: 700;
  background: rgba(17,15,22,.86); color: #f3eff5;
  border: 1px solid rgba(255,255,255,.18);
}}
.shot-light .shot-pill {{
  left: auto; bottom: auto; right: 12px; top: 10px;
  background: rgba(247,247,248,.92); color: #1d1a21;
  border-color: rgba(29,26,33,.14);
}}

.char-card {{
  position: relative;
  border-radius: 16px;
  overflow: hidden;
}}
.card-dark {{
  background: linear-gradient(180deg, rgba(255,255,255,.065) 0%, rgba(19,17,24,.88) 100%);
  border: 1.5px solid color-mix(in srgb, var(--ac) 52%, rgba(255,255,255,.14));
  box-shadow: 0 18px 36px rgba(0,0,0,.52), inset 0 2px 0 color-mix(in srgb, var(--ac) 65%, transparent);
}}
.card-light {{
  background: var(--lbg);
  border: 1.5px solid color-mix(in srgb, var(--ac) 58%, rgba(29,26,33,.12));
  box-shadow: 0 16px 32px rgba(0,0,0,.42), inset 0 2px 0 color-mix(in srgb, var(--ac) 70%, transparent);
}}
.card-glow-dark {{
  position: absolute; inset: 0;
  background: radial-gradient(ellipse 85% 60% at 50% 25%, color-mix(in srgb, var(--ac) 28%, transparent) 0%, transparent 72%);
}}
.card-glow-light {{
  position: absolute; inset: 0;
  background: radial-gradient(ellipse 85% 60% at 50% 22%, color-mix(in srgb, var(--ac) 20%, transparent) 0%, transparent 72%);
}}

.outfit-pill {{
  position: absolute; top: 9px; right: 9px; z-index: 3;
  padding: 2px 9px; border-radius: 9999px;
  font-size: 12px; font-weight: 700; letter-spacing: .04em;
}}
.pill-dark {{
  background: rgba(16,14,22,.78);
  color: color-mix(in srgb, var(--ac) 85%, #ffffff);
  border: 1px solid color-mix(in srgb, var(--ac) 48%, rgba(255,255,255,.15));
}}
.pill-light {{
  background: rgba(255,255,255,.86);
  color: var(--link);
  border: 1px solid color-mix(in srgb, var(--ac) 42%, rgba(29,26,33,.12));
}}

.char-portrait {{
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  height: auto;
  object-fit: contain;
  filter: drop-shadow(0 8px 18px rgba(0,0,0,.35));
}}
.fade-dark {{
  position: absolute; left: 0; right: 0; bottom: 0; height: 34%;
  background: linear-gradient(180deg, transparent 0%, rgba(16,13,22,.88) 54%, rgba(14,12,19,.98) 100%);
}}
.fade-light {{
  position: absolute; left: 0; right: 0; bottom: 0; height: 28%;
  background: linear-gradient(180deg, transparent 0%, color-mix(in srgb, var(--lbg) 92%, transparent) 58%, var(--lbg) 100%);
}}

.char-meta {{
  position: absolute; left: 10px; right: 10px; bottom: 10px;
  display: flex; align-items: center; gap: 8px;
  z-index: 2;
}}
.char-av {{
  width: 34px; height: 34px; border-radius: 50%; object-fit: cover; flex: none;
  border: 2px solid var(--ac);
}}
.char-txt {{ min-width: 0; }}
.char-name {{
  font-size: 17px; font-weight: 800; color: #ffffff; line-height: 1.15;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.char-hex {{
  margin-top: 2px; font-family: 'JetBrains Mono', sans-serif;
  font-size: 11px; font-weight: 600;
  color: color-mix(in srgb, var(--ac) 80%, #ffffff);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
.meta-light {{ justify-content: flex-start; gap: 6px; bottom: 8px; }}
.light-dot {{
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--ac); flex: none;
}}
.light-sub {{
  font-size: 12px; font-weight: 700; color: var(--link); opacity: .78;
}}

.stamp {{
  position: absolute; height: auto; z-index: 5;
  filter: drop-shadow(0 8px 20px rgba(0,0,0,.55));
}}
.stamp-k {{ transform: rotate(8deg); }}
.stamp-m {{ transform: rotate(-9deg); }}

{layout_css}
</style></head>
<body>
<div class="bg-glow"></div>
<div class="bg-beams"></div>
<div class="canvas">
  {"<div class='left'>" if not is_43 else "<div class='top-row'><div class='hero-copy'>"}
    <div>
      <div class="brand-row">
        <img class="brand-logo" src="{logo_uri}" alt="25時、ナイトコードで。">
        <div class="badge"><span class="badge-dot"></span>DSH 主题插件 · DeepSeek Harness</div>
      </div>
      <h1 class="title">25時、ナイトコードで。</h1>
      <div class="subtitle">一套皮肤 · 四人主题色实时切换</div>
      <div class="tags">
        <span class="tag">亮暗双面</span>
        <span class="tag">常服 / 打歌服双立绘</span>
        <span class="tag">表情包思考态</span>
      </div>
    </div>
    {"</div>" if is_43 else ""}
    <div class="preview-stack">
      <div class="shot shot-light">
        <img src="{light_shot_uri}" alt="苍白面预览">
        <span class="shot-pill">空白 SEKAI · 亮面</span>
      </div>
      <div class="shot shot-dark">
        <img src="{dark_shot_uri}" alt="夜面预览">
        <span class="shot-pill">25:00 · 夜面</span>
      </div>
    </div>
  </div>
  <div class="right">
    <img class="stamp stamp-k" src="{kanade_stamp_uri}" alt="">
    <img class="stamp stamp-m" src="{mizuki_stamp_uri}" alt="">
    {cols_html}
  </div>
</div>
</body></html>"""


def render_variant(mode: str, w: int, h: int, filename: str) -> pathlib.Path:
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    html_file = WORK / f"{mode}.html"
    html_file.write_text(build_html(mode, w, h), encoding="utf-8")

    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / filename
    subprocess.run(
        [
            CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--no-sandbox", f"--user-data-dir={WORK / 'chrome-profile'}",
            f"--window-size={w},{h}", "--force-device-scale-factor=1",
            "--virtual-time-budget=8000",
            f"--screenshot={dest}", f"file://{html_file}",
        ],
        check=True, capture_output=True,
    )
    return dest


def main() -> int:
    variants = [
        ("16x9", 1920, 1080, "bilibili-16x9.png"),
        ("4x3",  1600, 1200, "bilibili-4x3.png"),
    ]
    for mode, w, h, fn in variants:
        out = render_variant(mode, w, h, fn)
        print(f"cover -> {out} ({w}x{h}, {out.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
