# 25時、ナイトコードで。— DSH 主题仓库交接文档

> 接手这份仓库的人（或 AI）从这里开始。面向使用者的 README 还没写（master 要求缓一缓），本文档讲清楚**目的是什么、设计语言是什么、怎么改、坑在哪**。

---

## 这是什么

给 DSH（DeepSeek Harness）的 Web 界面做《世界计划 彩色舞台 feat. 初音未来》组合 **25時、ナイトコードで。**（Nightcord at 25:00）的全员主题皮肤。

**核心设计决策**：与 `dsh-anime-theme`（一个角色一套皮肤）不同，这里是**一套皮肤 + 四人强调色组**——插件切换角色时，整套界面的配色（画布、层级、文字、强调）全部跟着换，不用换皮肤。

**交付形态**：一个完整的 DSH 插件（`plugins/nightcode-brand`），皮肤本体打进插件里，`dsh plugin add` 一个命令全有。仓库**不公开**（官方游戏素材版权只限私人自用）。

---

## 设计语言

### 依据

三份"设计语言说明书"（位于 `前端设计Skills/前端设计Skills合集/`，已解压）：

1. **mizuki-design-language**（自制，核心依据）——25時四人的形象色、配色结构、母题系统、官方素材采集清单。所有色值有出处分级，反面清单（满屏粉、废色值、空教室误传）在此。
2. **gemini-design-language**（自制）——Gemini 的 M3 骨架、深色画布、渐变信号纪律。**融合规则**：Gemini 三色渐变（蓝→紫→珊瑚）延长一段，终点落在角色形象色上。
3. **frontend-design**（Anthropic 官方）——定调方法论：先出 token 方案再写码、大胆只花一处、避开 AI 俗套。

### 配色总纲（最重要）

全员官方配色结构同构：**深色或苍白大基底 + 小面积点缀**，且**每个人的形象色都不是发色**。

- **暗色面（夜面）**：Gemini 官方深色画布 `#131314` 往紫调偏移，每人色温不同
- **亮色面（苍白面）**：空白 SEKAI 的灰白荒原意象（冷钢灰白，不是甜腻粉白）
- **每个角色有完整的专属主题面**（theme_light / theme_dark，各 14 个 token）——切角色 = 整套换色

### 四人色值（形象色，Sekaipedia + 公式カラーコード色表多源互证）

| 角色 | 形象色 | 亮面文字色 | 夜面文字色 | 母题 |
|---|---|---|---|---|
| 宵崎奏 | `#BB6688` 康乃馨 | `#9d3f68` | `#d98fb0` | 康乃馨 |
| 朝比奈真冬 | `#8888CC` 深紫罗兰 | `#5f5fb0` | `#b0b0e8` | 提线/人偶 |
| 東雲絵名 | `#CCAA88` 茶灰米 | `#8a6a3a` | `#dfc09a` | 画布/画笔 |
| 暁山瑞希 | `#DDAACC` 缎带粉 | `#9c5593` | `#e3b8dc` | 缎带 |

组合色 `#884499`（未选角色时的默认强调）。

**禁用值**：`#E4A8CA`（瑞希废值）、`#8889CC`（真冬讹传）、`#CCAA87`（绘名笔误）——check 脚本会拦。

### 奏 vs 瑞希的区分（master 特意要求拉开）

- **奏**：官方结构是「苍白基底 + 深红小件」→ 亮面**几乎无彩的冷灰白**（`#f7f7f8`），粉只出现在强调层；暗面往纯黑靠
- **瑞希**：缎带粉本粉 → 亮面**明着粉**（`#fbf3f9` 画布 + `#f0d7ec` 卡片层）；暗面粉紫浓

### 融合渐变（信号，不是壁纸）

`linear-gradient(74deg, #4285F4, #9B72CB, #D96570, var(--nl-accent))`——只用在**问候语**一处，60s 缓慢流动，reduced-motion 下停流。禁止铺满全屏、禁止 hue-rotate（桃桃样本拆解里翻车点）。

### 母题分工（不竞争原则）

- **Spark/思考态** = AI 在说话 → 现在用**角色表情包**（stamp0222 等"努力中"款）
- **角色母题**（缎带/康乃馨/提线/画布）= 情感与陪伴 → 几何 SVG 标记、hero 装饰
- **碎心 + 故障感** = 只给错误态（`nl-error-glitch` 动画，0.22s 一次）

### 字体

- **M PLUS Rounded 1c**（OFL，日系圆体）——UI 主字体，4 个字重 latin 子集自托管（`build_fonts.py` 拉取）
- **JetBrains Mono**——代码
- 中文回退链：`M PLUS Rounded 1c → Zen Maru Gothic → 系统圆体/黑体`（**汉字不自托管**，一个字重 2-4MB 装不起）

---

## 仓库结构

```
25时、ナイトコードで/
├── plugins/nightcode-brand/     # ★ 交付主体：DSH 插件（link 安装）
│   ├── characters.json          #   四人选择器数据（accent/母题/问候语）
│   ├── lib/index.js             #   宿主半边：路由、皮肤注入、html 属性戳记
│   ├── lib/client.js            #   客户端半边：品牌位、头像、问候语、favicon、设置页
│   ├── lib/css-contract.js      #   皮肤中心契约副本（清洗器）
│   └── locale/                  #   插件卡片文案
├── skins/nightcode/             # 皮肤本体（生成物，勿手改）
│   ├── skin.json                #   v2 清单
│   ├── skin.css                 #   全部 --dsw-* token（126 个，亮暗各一套）+ 角色变量块
│   ├── patches.css              #   自由选择器层（圆角/竖条/渐变/故障态/素材位）
│   └── assets/
│       ├── fonts/               #   M PLUS Rounded 1c × 4 + JetBrains Mono
│       ├── characters/          #   四人抠图（600x824）+ 预裁头像 avatar-*.png（112x112）
│       ├── stamps/              #   四人表情包各 6 张（官方 stamp）
│       └── brand/               #   组合 logo + SEKAI 背景（仅采样用）
├── scripts/
│   ├── palettes.py              # ★ 唯一手改的颜色数据：SKIN 基底 + CHARACTERS 四人主题面
│   ├── gen_skin.py              #   生成器：读 palettes → 产出 skins/nightcode/
│   ├── build_fonts.py           #   字体下载（Google Fonts latin 子集，缓存到 .font-cache/）
│   ├── validate_skins.mjs       #   五项自检（清单/transform/资产/token 覆盖/对比度）
│   ├── check_characters.mjs     #   四人变量块对齐检查
│   ├── check_themes.py          #   四人主题面 WCAG 对比度复核
│   ├── cut_avatars.py           #   自动脸部定位裁头像（肤色密度质心）
│   └── vendor/                  #   契约实现的逐字节等价副本（校验器用）
├── 官方素材/                     # 下载的官方游戏资产（不进 git，版权私人自用）
└── AGENTS.md                    #（待写）本文件目前兼任
```

---

## 关键机制（改前必读）

### 1. 角色切换链路（踩过三次坑）

```
插件宿主 tapIndex → <html> 和 <body> 都戳 data-nl-character="<id>"
→ skin.css 里 body[data-nl-character="kanade"] { --nl-accent: ...; --nl-canvas: ...; }
→ 所有 --dsw-* 基底 token 引用 var(--nl-*) → 整套换色
```

**坑 1（致命）**：加载器契约把 `html[…]` 选择器盲目前缀成
`html[data-dsh-skin] html[…]`（后代、永不匹配）——所以角色变量块**必须挂 body**。
官方 CSS 契约源码在 `scripts/vendor/css-contract.js`（L102-117 只特判 html[data-ds-…]）。

**坑 2**：客户端 `paintRoot` 必须同时设 html 和 body 的属性，且**不能内联颜色值**
（内联会同时盖住亮暗两面，破坏暗色变体）。

### 2. 品牌位头像（踩过三次坑）

侧栏 `sidebar.brand.mark` slot 的渲染发生在**插件启动瞬间**，而角色状态是异步接口——
渲染时状态还没到，读不到角色就回退几何标记，**之后状态到了 slot 也不会自动重算**。

**已废弃**：React hooks 方案（slot 渲染上下文对 hooks 受限，静默失败）。

**现行方案（有效）**：
- 渲染函数同步读 `stateCache`：有角色 → 渲染 img；没角色 → 渲染带
  `data-nl-avatar-pending` 占位（数据走 props，**不能对 React 元素 setAttribute**）
- `refreshAvatars()` 挂在 stateCache 广播上：替换占位 → 更新所有已挂载 img 的 src
- onError 只退回一次（防 React 重渲染循环）

### 3. 官方素材的版权边界

- 全部来自 Sekai Viewer CDN / Sekaipedia / 游戏主数据仓库，**SEGA / Colorful Palette 版权物**
- 私人主题自用；**不打包分发、不商用**——这是仓库不公开的原因
- 采集纪律在 `mizuki-design-language/references/element-collection-checklist.md`
- SEKAI 背景图右下角有 SEGA 水印 → 只采样配色，不直接铺图

### 4. 官方 slot 竞争

侧栏 slot `sidebar.brand.mark` 与官方 `dsh-client-ui-brand-official` 冲突。
裁决规则：**priority 升序、lowest renders**（官方 types 原文），同 key + 同 priority **throws**。
本插件用 **-20**（别人常用 -10，留空档）。实测有效（slot 被我们赢下）。

---

## 常用命令

```sh
# 改配色后重新生成 + 校验（唯一日常流程）
python3 scripts/gen_skin.py
node scripts/validate_skins.mjs       # 五项自检
node scripts/check_characters.mjs     # 四人变量块对齐
python3 scripts/check_themes.py       # 四人主题面对比度

# 字体（只在换字体时需要）
python3 scripts/build_fonts.py

# 装到本机 DSH（插件 link 安装一次即可）
dsh plugin --profile web add "link:/home/aklnaaw/项目/25时、ナイトコードで/plugins/nightcode-brand"

# 皮肤重铺到 $DSH_HOME/skins/（seed 只补缺；改过生成物要先删旧目录）
rm -rf ~/.dsh/skins/nightcode
node -e "import('./plugins/nightcode-brand/lib/index.js').then(m => console.log(m.seedBundledSkins('/home/aklnaaw/.dsh/skins')))"

# 裁头像（换立绘时）
python3 scripts/cut_avatars.py
```

**生效方式**：改 `palettes.py`/生成器 → 生成 + 重铺 → **刷新页面**；
改 `lib/client.js`（浏览器模块）→ **重启 DSH + 浏览器强刷**；
改 `characters.json`（接口实时读）→ 刷新页面即可。

---

## 已完成 / 未完成

**已完成**：
- 皮肤全套（126 token 亮暗双面、四人专属主题面、对比度全达标）
- 插件（品牌位头像、侧栏底部四人头像排点谁切谁、favicon 表情包、问候语按人设语言规范、设置页立绘卡片）
- 素材（四人抠图 8 张、表情包 24 张、logo、SEKAI 背景采样、自动裁头像脚本）
- 预览截图（`scripts/render/` 渲染生成 `skins/nightcode/preview/{light,dark}.jpg`）
- 运维脚本与文档（`scripts/install.sh` 改为单皮肤 `nightcode`、`AGENTS.md`、git 初始提交）
- Gemini 设计审查（12 条方案已落地：基底染色、阴影轮廓环、冷钢荒原亮面、侧栏竖条、错误态故障）

**待完成**：
1. **master 强刷浏览器实机验收**（侧栏品牌头像、四人头像排即时切换、问候语与亮暗面效果）
2. 面向使用者的 `README.md`（master 要求缓一缓）与 `plugins/nightcode-brand/README.md` 同步更新

---

## 已知坑清单（教训）

1. **client.js 编辑事故**：反复编辑导致重复 apply / 括号错乱，brand 位整个消失。
   现已修复，但**没有 git 历史**——接手后第一件事：`git add -A && git commit`。
2. **f-string 花括号**：gen_skin.py 的模板全是 f-string，插入 CSS 文本里的 `{}` 必须转义成 `{{}}`，否则 SyntaxError（踩了三次）。
3. **testslot 渲染上下文**：React hooks 在 slot 渲染函数里静默失效，别再试。
4. **皮肤 seed 只补缺**：重新生成后如果改的是生成物文件，必须先删 `~/.dsh/skins/nightcode` 再 seed。
5. **验证顺序**：改浏览器模块（client.js）→ 重启 DSH + 强刷；改接口数据（characters.json）→ 只需刷新。别搞反。
6. **对比度**：换任何颜色后必须跑 check_themes.py——四人主题面各自的文字色是按各自画布配的，不能共用。

---

## 台词与文案的出处

问候语（`characters.json` 的 greetings）依据《偏航的东京日常v3.3》PJSK 世界书
（`/home/aklnaaw/卡工坊/PJSK_资料提取/worldbook/by_work/pjsk.md`）人设条目的
**「语言规范」段**撰写，贴各人口癖：

- 奏：省略号、「……曲、つくらなきゃ」「大丈夫」
- 真冬：卸防态极简断句「……そう」「別に」「……わからない」
- 绘名：「もう……」「うるさいわね」、～でしょ/～じゃない？
- 瑞希：ボク、「～嘛」「对吧？」、「啊哈哈」「哎呀呀」「真是伤脑筋啊」

深夜彩蛋：凌晨 0-5 点第一句问候为「25:00，Nightcord 见」。

---

## 许可与声明

- 代码与 CSS：MIT
- 内置字体：M PLUS Rounded 1c / Zen Maru Gothic / JetBrains Mono，SIL OFL 1.1
- 《世界计划》及 25時、ナイトコードで。：SEGA / Colorful Palette / Crypton Future Media 版权物
- 本项目为**非官方粉丝创作**，无隶属或背书关系；官方素材仅私人主题自用
- 色值来源为 wiki/公式色表记载口径（SEGA 未发布官方 hex 文档），引用时保留该标注
