![25時、ナイトコードで。](cover/bilibili-16x9.png)

# 25時、ナイトコードで。 — DSH 主题插件

给 DeepSeek Harness（DSH）Web 界面制作的《世界计划 彩色舞台 feat. 初音未来》组合 **25時、ナイトコードで。** 全员主题皮肤插件。

**一套皮肤 + 四人主题色组实时切换**：切角色时，画布、层级、描边、文字、品牌头像、问候语、首屏立绘、思考表情包与浏览器标签页图标联动切换，无需更换皮肤包。

---

## 四位角色

| 角色 | 网名 | 代表色 | 母题 |
| --- | --- | --- | --- |
| 宵崎奏 | `K` | `#BB6688` | 康乃馨 |
| 朝比奈真冬 | `Yuki` | `#8888CC` | 提线 / 人偶 |
| 東雲絵名 | `えななん` | `#CCAA88` | 画布 / 画笔 |
| 暁山瑞希 | `Amia` | `#DDAACC` | 缎带 |

- **亮暗双面 + 双立绘**：浅色模式（空白 SEKAI 苍白面）搭配**常服**立绘，夜间模式（25:00 夜面）搭配**打歌服**立绘。
- **侧栏底部四人头像排**：展开态横排、收起态 2×2 紧凑格，点谁切谁，实时换色。
- **表情包思考态 & 首页彩蛋**：运行指示器与首屏表情包按角色轮换，首页表情包可点击切换；问候语保留蓝→紫→珊瑚→角色色的融合渐变。

---

## 预览

| 浅色 · 苍白面 | 夜间 · 夜面 |
| --- | --- |
| ![](skins/nightcode/preview/light.jpg) | ![](skins/nightcode/preview/dark.jpg) |

---

## 安装与使用

将插件 link 到 DSH Web profile：

```sh
dsh plugin --profile web add "link:$(pwd)/plugins/nightcode-brand"
```

同步皮肤到 `$DSH_HOME/skins/nightcode`（如更新过生成物可加 `--force`）：

```sh
./scripts/install.sh
```

在页面左下角**四人头像排**或 **设置 → 25时、ナイトコードで** 中点击角色即可实时切换。

---

## 版权与说明

- 插件代码与样式表：MIT
- 内置字体：`M PLUS Rounded 1c`、`JetBrains Mono`（SIL OFL 1.1）
- 本项目为非官方粉丝创作；角色立绘与表情包版权归 SEGA / Colorful Palette / Crypton Future Media 所有，仅限私人主题自用，不作公开分发或商用。
