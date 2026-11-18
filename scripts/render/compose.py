"""生成 skins/nightcode/preview/{light,dark}.jpg 与四人对比预览。"""
import pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "out"


def build_previews():
    pdir = ROOT / "skins" / "nightcode" / "preview"
    pdir.mkdir(parents=True, exist_ok=True)
    # 主预览图取默认角色 kanade（侧栏底部四人头像排同样可见）
    for theme in ("light", "dark"):
        shot = Image.open(OUT / "kanade" / f"{theme}.png").convert("RGB")
        dst = pdir / f"{theme}.jpg"
        shot.resize((1152, 720), Image.LANCZOS).save(dst, quality=88, optimize=True)
        print("preview ->", dst, (1152, 720))


if __name__ == "__main__":
    build_previews()
