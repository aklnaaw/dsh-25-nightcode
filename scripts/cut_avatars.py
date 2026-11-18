#!/usr/bin/env python3
"""自动脸部定位裁头像：在图片上半区找肤色像素密度质心。

思路：二次元立绘的脸 = 高亮度的暖白/肤色像素团。把图缩到 1/4 加速，
过滤出「亮 && 暖色（R>=G>=B，R-B 差值适中）」的肤色候选像素，
取上半区（y < 45%）里密度最高的连通区域质心作为脸中心。
比人眼猜坐标稳。
"""
from PIL import Image
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "官方素材" / "cutouts"
SUB = {"kanade": "kanade", "mafuyu": "mafuyu", "ena": "ena", "mizuki": "mizuki"}
FILES = {
    "kanade": "res017_no001-normal.png",
    "mafuyu": "res018_no001-normal.png",
    "ena": "res019_no001-normal.png",
    "mizuki": "res020_no001-normal.png",
}
OUT = 112
WIN = 240

def find_face(img):
    small = img.resize((img.width // 4, img.height // 4))
    px = small.load()
    W, H = small.size
    pts = []
    for y in range(0, int(H * 0.45)):
        for x in range(W):
            r, g, b, a = px[x, y][:4]
            if a < 200: continue
            # 肤色/亮发：亮且暖（R 最高，B 最低，差距不太大）
            if r > 180 and r >= g >= b and (r - b) < 60 and (r - b) > 5:
                pts.append((x, y))
    if not pts:
        return None
    # 密度质心迭代：先取均值，再向 80% 分位密度中心收敛两轮
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    for _ in range(2):
        near = [p for p in pts if abs(p[0] - cx) < 30 and abs(p[1] - cy) < 30]
        if len(near) > len(pts) * 0.2:
            cx = sum(p[0] for p in near) / len(near)
            cy = sum(p[1] for p in near) / len(near)
    return (cx * 4, cy * 4)  # 换回原坐标

for name, src in FILES.items():
    img = Image.open(SRC / SUB[name] / src).convert("RGBA")
    face = find_face(img)
    if face is None:
        print(f"{name}: 未找到脸"); continue
    cx, cy = face
    half = WIN // 2
    box = (int(cx - half), int(cy - half), int(cx + half), int(cy + half))
    W, H = img.size
    if box[0] < 0: box = (0, box[1], WIN, box[3])
    if box[1] < 0: box = (box[0], 0, box[2], WIN)
    if box[2] > W: box = (W - WIN, box[1], W, box[3])
    if box[3] > H: box = (box[0], H - WIN, box[2], H)
    out = img.crop(box).resize((OUT, OUT), Image.LANCZOS)
    out.save(ROOT / "skins" / "nightcode" / "assets" / "characters" / f"avatar-{name}.png")
    print(f"{name}: face({int(cx)},{int(cy)}) -> avatar-{name}.png")
