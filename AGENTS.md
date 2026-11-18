# AGENTS.md — 25時、ナイトコードで。DSH 主题仓库协作指南

> 本仓库为私人自用 DSH 主题插件（一套 `nightcode` 皮肤 + 四人角色强调色组实时切换）。完整背景与设计语言见 [HANDOFF.md](./HANDOFF.md)。

## 仓库核心原则

1. **只改源头，不手改生成物**
   - 颜色/token 数据：`scripts/palettes.py` → 运行 `python3 scripts/gen_skin.py` 生成 `skins/nightcode/{skin.css,patches.css,skin.json}`。
   - **禁止**直接手改 `skins/nightcode/skin.css` 或 `skins/nightcode/patches.css`。
2. **版权红线**
   - `官方素材/` 与 `skins/nightcode/assets/` 中的官方立绘/表情包为 SEGA / Colorful Palette 版权物，仅限私人主题自用，不得公开分发或商用。
3. **角色配色禁忌**
   - 禁用废色值：`#E4A8CA`（瑞希废值）、`#8889CC`（真冬讹传）、`#CCAA87`（绘名笔误）。
   - 角色变量块（`--nl-*`）必须挂在 `body[data-nl-character=...]` 上（皮肤加载器会把 `html[...]` 前缀成后代选择器导致失效）。
   - 客户端 `paintRoot()` 只设 `data-nl-character` / `data-nl-skin` 属性，**禁止**内联颜色值。
4. **插件契约（`plugins/nightcode-brand/lib/client.js`）**
   - 客户端模块遵循 `window.__ModuleLoader__.load({ id, factory })`，`factory` 必须导出 `name`、`inject`、`apply` 并 `return module.exports;`。
   - 插槽遮蔽优先级采用 `SHADOW = -20`（数值越小越优先渲染，避免与常见 `-10` 冲突）。
   - `sidebar.brand.mark`、`sidebar.brand.name`、`conversation.hero.brand.mark`、`sidebar.footer.action` 注册包装函数返回 `h(Component, props)`，组件内部使用 `useBrandState()` / `useCharacters()` 订阅状态。
5. **CSS 生成器注意事项**
   - `scripts/gen_skin.py` 模板为 Python f-string，写入 CSS 的花括号 `{}` 必须转义为 `{{}}`。

## 常用验证命令

修改皮肤或插件后，按需运行以下全部校验：

```sh
# 1. 重新生成皮肤并校验清单 / transform / token 覆盖 / 对比度
python3 scripts/gen_skin.py
node scripts/validate_skins.mjs
node scripts/check_characters.mjs
python3 scripts/check_themes.py

# 2. 客户端/宿主 JS 语法检查
node --check plugins/nightcode-brand/lib/client.js
node --check plugins/nightcode-brand/lib/index.js

# 3. 同步皮肤到 $DSH_HOME/skins/nightcode（若更新了生成物需先删旧目录再补）
./scripts/install.sh --force

# 4. 重新生成预览图 skins/nightcode/preview/{light,dark}.jpg
node scripts/render/build.mjs && bash scripts/render/shoot.sh && python3 scripts/render/compose.py
```

## 生效方式

- 改 `plugins/nightcode-brand/lib/client.js`：DSH Web 会检测 mtime 变更更新 bundle rev，浏览器刷新页面即可（若无变化可重启 `dsh web` 并强刷）。
- 改 `plugins/nightcode-brand/characters.json`：宿主路由实时读取，刷新页面生效。
- 改 `scripts/palettes.py` / `gen_skin.py`：生成后跑 `./scripts/install.sh --force`，刷新页面生效。
