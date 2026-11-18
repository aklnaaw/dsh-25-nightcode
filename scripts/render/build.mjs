// 无认证依赖的预览渲染器：把 skins/nightcode 的真实样式表过一遍 vendored 契约，
// 并按四人（kanade/mafuyu/ena/mizuki）× 亮暗生成仿真页面，交给 headless Chrome 截图。
import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { transformSkinCss, stampSkinAttribute, rewriteAssetUrls } from '../vendor/css-contract.js'

const HERE = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(HERE, '..', '..')
const OUT = join(HERE, 'out')

const characters = JSON.parse(
  readFileSync(join(ROOT, 'plugins', 'nightcode-brand', 'characters.json'), 'utf8'),
).characters

const HERO_PORTRAITS = {
  kanade: { light: 'assets/characters/res017_no001-normal.png', dark: 'assets/characters/res017_no002-normal.png' },
  mafuyu: { light: 'assets/characters/res018_no001-normal.png', dark: 'assets/characters/res018_no002-normal.png' },
  ena:    { light: 'assets/characters/res019_no001-normal.png', dark: 'assets/characters/res019_no002-normal.png' },
  mizuki: { light: 'assets/characters/res020_no001-normal.png', dark: 'assets/characters/res020_no002-normal.png' },
}

const HERO_STAMPS = {
  kanade: 'assets/stamps/kanade/stamp0190.png',
  mafuyu: 'assets/stamps/mafuyu/stamp0201.png',
  ena:    'assets/stamps/ena/stamp0210.png',
  mizuki: 'assets/stamps/mizuki/stamp0221.png',
}

function baselineCss() {
  const bases = [
    '/usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-client-ui-theme/lib/client.js',
    '/usr/local/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-client-ui-theme/lib/client.js',
  ]
  for (const base of bases) {
    if (!existsSync(base)) continue
    const src = readFileSync(base, 'utf8')
    const grab = (marker) => {
      const i = src.indexOf(marker)
      if (i < 0) return ''
      const seg = src.slice(i, i + 40000)
      return seg.slice(0, seg.indexOf('}') + 1)
    }
    const light = grab('body{--dsw-alias-bg-base')
    const dark = grab('body[data-ds-dark-theme]{--dsw-alias-bg-base')
    if (light) return light + '\n' + dark + '\n'
  }
  return ''
}

const SCAFFOLD = [
  '* { box-sizing: border-box; }',
  'body { margin:0; background: var(--dsw-alias-bg-base); color: var(--dsw-alias-label-primary);',
  '       font-family: var(--dsw-font-family); font-size: 13px; height: 100vh; overflow: hidden; }',
  '.wrap { display:flex; height:100vh; }',
  '.side { position:relative; width:252px; flex:0 0 252px; background: var(--dsw-specific-sidebar-fill);',
  '        display:flex; flex-direction:column; padding:10px 10px 8px; gap:2px; }',
  '.brand { display:flex; align-items:center; gap:9px; padding:8px 8px 12px; }',
  '.brand img { width:24px; height:24px; border-radius:50%; object-fit:cover; }',
  '.brand .nm { font-size:15px; font-weight:600; letter-spacing:-.01em; }',
  '.newbtn { display:flex; align-items:center; gap:8px; padding:8px 10px; font-size:13px;',
  '          margin-bottom:6px; background: var(--dsw-alias-interactive-bg-hover); }',
  '.entry { padding:7px 10px; font-size:13px; white-space:nowrap; overflow:hidden;',
  '         text-overflow:ellipsis; color: var(--dsw-alias-label-secondary); }',
  '.entry.sel { background: var(--dsw-specific-sidebar-nav-item-active);',
  '             color: var(--dsw-alias-label-primary); font-weight:600; }',
  '.switcher { margin-top:auto; display:flex; align-items:center; justify-content:space-between; gap:6px;',
  '            padding:5px 8px; border-radius:10px; border:1px solid var(--dsw-alias-border-l1);',
  '            background: var(--dsw-alias-bg-layer-1); }',
  '.sw-btn { padding:0; border:2px solid transparent; border-radius:9999px; background:transparent; opacity:.68; }',
  '.sw-btn.active { opacity:1; }',
  '.sw-btn img { width:28px; height:28px; border-radius:50%; object-fit:cover; display:block; }',
  '.sidefoot { display:flex; align-items:center; gap:8px; padding:8px; margin-top:4px;',
  '            border-top:1px solid var(--dsw-alias-border-l1); font-size:12px;',
  '            color: var(--dsw-alias-label-secondary); }',
  '.main { flex:1; display:flex; flex-direction:column; min-width:0; position:relative; }',
  '.thread { flex:1; overflow:auto; padding:26px 0 8px; }',
  '.col { max-width:720px; margin:0 auto; padding:0 24px; }',
  '.headline { text-align:center; margin:115px 0 24px; display:flex; flex-direction:column; align-items:center; gap:10px; }',
  '.hero-mark { position:relative; display:inline-flex; align-items:center; justify-content:center; }',
  '.hero-av { width:32px; height:32px; border-radius:50%; object-fit:cover; border:1.5px solid var(--dan-accent); }',
  '.nl-hero-portrait { position:absolute; left:100%; bottom:-90px; margin-left:24px; width:140px; max-height:200px; object-fit:contain; opacity:.2; pointer-events:none; }',
  '.nl-hero-stamp { position:absolute; left:100%; bottom:52px; margin-left:132px; width:72px; height:72px; object-fit:contain; transform:rotate(6deg); opacity:.92; pointer-events:none; }',
  '.headline h1 { margin:0; font-size:32px; }',
  '.headline p { margin:0; font-size:13px; color: var(--dsw-alias-label-caption); }',
  '.msg { margin:0 0 18px; font-size:15px; }',
  '.msg.user { padding:11px 15px; background: var(--dsw-specific-bubble); border:1px solid var(--dsw-alias-border-l1); }',
  '.msg p { margin:0 0 10px; line-height:1.7; }',
  '.msg p:last-child { margin-bottom:0; }',
  '.tool { margin:0 0 18px; padding:12px 14px; font-size:12.5px;',
  '        background: var(--dsw-alias-bg-layer-1); border:1px solid var(--dsw-alias-border-l1); }',
  '.tool .th { display:flex; align-items:center; gap:8px; margin-bottom:6px; font-weight:600; font-size:12px; }',
  '.tool pre { margin:0; font-size:12px; color: var(--dsw-alias-label-secondary); }',
  '.composerWrap { padding:0 0 20px; }',
  '.ccard { display:flex; align-items:flex-end; gap:10px; padding:12px 14px;',
  '         background: var(--dsw-specific-input-major); border:1px solid var(--dsw-alias-border-l1); }',
  '.cinput { flex:1; font-size:14px; line-height:1.5; color: var(--dsw-alias-markdown-placeholder); }',
  '.send { width:32px; height:32px; border-radius:9999px; flex:0 0 32px; border:0;',
  '        background: var(--dsw-alias-button-primary-fill); color: var(--dsw-alias-label-primary-foreground);',
  '        display:flex; align-items:center; justify-content:center; font-size:15px; }',
  '.row { display:flex; align-items:center; gap:6px; margin-top:9px; font-size:12px; color: var(--dsw-alias-label-caption); }',
  '.chip { padding:2px 8px; border-radius:9999px; background: var(--dsw-alias-bg-layer-2); color: var(--dsw-alias-label-secondary); }',
  '.swatches { display:flex; gap:6px; margin-left:12px; flex:1; }',
  '.sw { height:6px; border-radius:9999px; flex:1; }',
].join('\n')

function page(ch, theme, css) {
  const darkAttr = theme === 'dark' ? ' data-ds-dark-theme' : ''
  const themeName = theme === 'dark' ? '夜面' : '苍白面'
  const switcherHtml = characters.map((c) => {
    const active = c.id === ch.id
    const border = active ? `border-color:${c.accent};box-shadow:0 0 0 2px color-mix(in srgb,${c.accent} 25%,transparent)` : ''
    return `<div class="sw-btn${active ? ' active' : ''}" style="${border}"><img src="./assets/characters/avatar-${c.id}.png" alt="${c.name}"></div>`
  }).join('')

  return `<!doctype html>
<html lang="zh-CN" data-dsh-skin="nightcode" data-nl-character="${ch.id}">
<head>
<meta charset="utf-8">
<title>${ch.name} — 25時、ナイトコードで。（${themeName}）</title>
<style>${baselineCss()}</style>
<style>${css}</style>
<style>${SCAFFOLD}</style>
</head>
<body data-nl-character="${ch.id}"${darkAttr}>
<div class="wrap">
  <aside class="side" data-dsh-surface="sidebar" data-pane="sidebar">
    <div class="brand" data-slot="sidebar.brand.mark">
      <img src="./assets/characters/avatar-${ch.id}.png" alt="${ch.name}">
      <span class="nm">${ch.wordmark}</span>
    </div>
    <div class="newbtn" data-dsh-part="new-session" role="button">＋ 新建会话</div>
    <div class="entry sel" data-dsh-part="sidebar-entry" aria-selected="true">25:00 Nightcord 频道</div>
    <div class="entry" data-dsh-part="sidebar-entry">SEKAI 配色与对比度检查</div>
    <div class="entry" data-dsh-part="sidebar-entry">角色品牌与槽位适配</div>
    <div class="entry" data-dsh-part="sidebar-entry">字体子集与样式契约</div>
    <div class="switcher">${switcherHtml}</div>
    <div class="sidefoot"><span>⚙</span><span>设置 · ${ch.nameEn}</span></div>
  </aside>
  <main class="main" data-dsh-surface="conversation" data-pane="conversation">
    <div class="thread" data-dsh-part="scrollport">
      <div class="col">
        <div class="headline">
          <div class="hero-mark" data-slot="conversation.hero.brand.mark">
            <img class="hero-av" src="./assets/characters/avatar-${ch.id}.png" alt="${ch.name}">
            <img class="nl-hero-portrait" src="./${HERO_PORTRAITS[ch.id][theme]}" alt="">
            <img class="nl-hero-stamp" src="./${HERO_STAMPS[ch.id]}" alt="">
          </div>
          <h1>${ch.greetings[0]}</h1>
          <p>25時、ナイトコードで。 · ${ch.tagline} · ${themeName}</p>
        </div>
        <div class="msg user" data-chat-flow-kind="user" data-dsh-part="message-row">
          <p>把当前角色的面层配色、融合渐变和工具卡片过一遍。</p>
        </div>
        <div class="msg" data-chat-flow-kind="assistant-step" data-dsh-part="message-row">
          <div data-dsh-part="message-body">
            <p>当前激活角色为 <strong>${ch.name}</strong>（形象色 <code>${ch.accent}</code>）。切换角色时，<code>body[data-nl-character]</code> 会同步重排全套 <code>--dsw-*</code> 基底与强调色。</p>
          </div>
        </div>
        <div class="tool" data-chat-flow-kind="tool-call" data-dsh-part="message-row">
          <div class="th">⏺ bash</div>
          <pre>node scripts/validate_skins.mjs
✓ skin.json 通过 v2 校验
✓ 亮暗 token 名一一对应（各 302 个）</pre>
        </div>
      </div>
    </div>
    <div class="composerWrap">
      <div class="col">
        <div class="ccard" data-composer-card data-dsh-surface="composer" data-composer-seat>
          <div class="cinput">25:00，在 Nightcord 发送消息…</div>
          <button class="send" data-dsh-part="primary-action" aria-label="发送">↑</button>
        </div>
        <div class="row">
          <span class="chip">${ch.handle}</span><span>·</span><span>${ch.nameEn}</span>
          <div class="swatches">
            <div class="sw" style="background:var(--dsw-alias-brand-primary)"></div>
            <div class="sw" style="background:var(--dsw-alias-bg-layer-2)"></div>
            <div class="sw" style="background:var(--dsw-alias-state-success-primary)"></div>
            <div class="sw" style="background:var(--dsw-alias-state-warn-primary)"></div>
            <div class="sw" style="background:var(--dsw-alias-state-error-primary)"></div>
          </div>
        </div>
      </div>
    </div>
  </main>
</div>
</body>
</html>`
}

const skinDir = join(ROOT, 'skins', 'nightcode')
const parts = []
for (const sheet of ['skin.css', 'patches.css']) {
  const file = join(skinDir, sheet)
  if (!existsSync(file)) continue
  const raw = rewriteAssetUrls(readFileSync(file, 'utf8'), './assets')
  parts.push(transformSkinCss(raw, 'nightcode', { deriveFallbacks: sheet === 'skin.css' }))
}
const css = parts.join('\n')

mkdirSync(OUT, { recursive: true })
cpSync(join(skinDir, 'assets'), join(OUT, 'assets'), { recursive: true, force: true })

let count = 0
for (const ch of characters) {
  const dir = join(OUT, ch.id)
  mkdirSync(dir, { recursive: true })
  cpSync(join(skinDir, 'assets'), join(dir, 'assets'), { recursive: true, force: true })
  for (const theme of ['light', 'dark']) {
    writeFileSync(join(dir, `${theme}.html`), stampSkinAttribute(page(ch, theme, css), 'nightcode'), 'utf8')
    count++
  }
}
console.log(`生成 ${count} 个预览页 → ${OUT}`)
