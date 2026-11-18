#!/usr/bin/env python3
"""把每套皮肤用到的字体（latin 子集）拉到 skins/<id>/assets/fonts/。

规则
----
* 皮肤样式表里的 url() 必须是**相对、目录内**的路径，远程 URL 会被加载器拒绝。
  所以这里把 woff2 实体拉进皮肤目录。
* 只取 Google Fonts 的 /* latin */ 子集。汉字**不**自托管 —— 一个中文字重
  woff2 就有 2~4 MB（实测 Zen Maru Gothic 122 个子集 + 2.0 MB、Shippori Mincho
  3.7 MB），装不起，也不该由一套主题皮肤承担。中文回退到系统 CJK 字体栈。
* 下载过的字体按族缓存到 scripts/.font-cache/，重新生成时不重复请求。

产物：skins/<id>/assets/fonts/<slug>.woff2 与 assets/fonts/fontfaces.css
（后者由 gen_skin.py 原样内联进 skin.css）。
"""
import pathlib
import re
import subprocess
import sys

import palettes

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "scripts" / ".font-cache"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def fetch_css(spec):
    url = f"https://fonts.googleapis.com/css2?family={spec}&display=swap"
    out = subprocess.run(
        ["curl", "-sS", "--max-time", "40", "-A", UA, url],
        capture_output=True, text=True, check=True,
    ).stdout
    return out


def latin_faces(css, family):
    """取出全部 /* latin */ 块的 font-style / font-weight / url。

    静态多字重的族（如 M PLUS Rounded 1c 的 300/400/500/700）会返回多条；
    可变字重的族只返回一条（weight 是区间）。"""
    blocks = re.findall(r"/\*\s*([a-z0-9-]+)\s*\*/\s*@font-face\s*\{(.*?)\}", css, re.S)
    out = []
    for subset, body in blocks:
        if subset != "latin":
            continue
        style = (re.search(r"font-style:\s*([^;]+)", body) or [None, "normal"])[1].strip()
        weight = (re.search(r"font-weight:\s*([^;]+)", body) or [None, "400"])[1].strip()
        url = (re.search(r"url\((https://[^)]+\.woff2)\)", body) or [None, None])[1]
        if url:
            out.append((style, weight, url))
    if not out:
        raise SystemExit(f"no latin block for {family}")
    return out


def ensure_cached(family, spec, stem):
    """按字重缓存一个族的全部 latin 子集。返回 [(style, weight, path), ...]。"""
    CACHE.mkdir(parents=True, exist_ok=True)
    faces = []
    for style, weight, url in latin_faces(fetch_css(spec), family):
        wslug = weight.replace(" ", "-")
        filename = f"{stem}-{wslug}.woff2"
        woff = CACHE / filename
        meta = CACHE / (filename + ".meta")
        if not (woff.exists() and meta.exists()):
            subprocess.run(["curl", "-sS", "--retry", "3", "--retry-delay", "2", "--max-time", "60", "-o", str(woff), url], check=True)
            meta.write_text(f"{style}\t{weight}\n", encoding="utf-8")
        faces.append((style, weight, woff, filename))
    return faces


def main():
    total = 0
    for p in [palettes.SKIN]:
        fontdir = ROOT / "skins" / p["id"] / "assets" / "fonts"
        fontdir.mkdir(parents=True, exist_ok=True)
        faces = []
        for family, spec, stem in p["font_files"]:
            for style, weight, cached, filename in ensure_cached(family, spec, stem):
                target = fontdir / filename
                target.write_bytes(cached.read_bytes())
                total += target.stat().st_size
                faces.append(
                    "@font-face{font-family:'%s';font-style:%s;font-weight:%s;"
                    "font-display:swap;src:url(assets/fonts/%s) format('woff2')}"
                    % (family, style, weight, filename)
                )
                print(f"{p['id']}: {family:<16} {style:<7} {weight:<10} {target.stat().st_size:>8} B")
        # @font-face 声明写到缓存目录，不进皮肤目录：它是生成器的输入，
        # 不是皮肤要发布的东西（皮肤目录只留加载器真正会读的文件）。
        CACHE.mkdir(parents=True, exist_ok=True)
        (CACHE / ("fontfaces-" + p["id"] + ".css")).write_text(
            "\n".join(faces) + "\n", encoding="utf-8"
        )
    print(f"--- 合计 {total / 1024:.0f} KiB（缓存后增量更小）---")


if __name__ == "__main__":
    main()