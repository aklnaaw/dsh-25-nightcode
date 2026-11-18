import sys
sys.path.insert(0, 'scripts')
import palettes

def lum(hex6):
    h = hex6.lstrip('#')
    def f(i):
        v = int(h[i:i+2], 16) / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = f(0), f(2), f(4)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def ratio(a, b):
    x, y = lum(a), lum(b)
    if x < y: x, y = y, x
    return (x + 0.05) / (y + 0.05)

fail = False
names = {"kanade": "奏", "mafuyu": "真冬", "ena": "绘名", "mizuki": "瑞希"}
for c in palettes.CHARACTERS:
    for mode in ("theme_light", "theme_dark"):
        t = c[mode]
        label = names[c['id']] + ('亮' if 'light' in mode else '暗')
        checks = [
            ('正文', t['ink'], t['canvas'], 4.5),
            ('次级', t['muted'], t['canvas'], 4.5),
            ('弱文字', t['muted_soft'], t['canvas'], 3.0),
        ]
        for name, fg, bg, minr in checks:
            r = ratio(fg, bg)
            if r < minr:
                print(f"✗ {label} {name} {fg}/{bg} = {r:.2f} < {minr}")
                fail = True
            elif name in ('正文', '次级'):
                print(f"✓ {label} {name} = {r:.2f}")
print("全部达标" if not fail else "有未达标")
sys.exit(1 if fail else 0)
