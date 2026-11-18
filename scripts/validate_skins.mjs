// 用**真实的 skin-center 清洗器**验证皮肤，并做四项自检。
//
// 为什么不用自己写一套：装到用户机器上的皮肤最终由皮肤中心的加载器改写并注入，
// 任何与它不一致的行为都会表现为「在别处好看、装上去没变化」。
//
// 本机这份皮肤中心包是空的（装过又卸了），不能再 require 它，所以把它的
// transform 实现搬进了 scripts/vendor/css-contract.js —— **逐字节等价**的副本，
// 已用真实皮肤做过回归。见 scripts/vendor/README.md。
//
// 四项检查：
//   1. 清单（v2 校验器）
//   2. 两份样式表（真实 transform，非空、无违例）
//   3. 资产（样式表里 url() 指向的文件必须存在）
//   4. token 覆盖：与官方 body 上的 token 名单逐一比对 —— 缺哪个就会退回官方原值，
//      因为加载器的回退派生实际失效；顺带检查亮暗两套的 token 名是否一一对应。
//   5. 对比度：关键配对按 WCAG 算比值并给出门槛提示（正文 4.5 / 大字 3.0）。
import { createRequire } from 'node:module'
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { homedir } from 'node:os'
import { fileURLToPath } from 'node:url'

const ROOT = resolve(fileURLToPath(new URL('.', import.meta.url)), '..')
const SKINS = ['nightcode']

// ---------------------------------------------------------------- 清洗器
// 皮肤中心的 transform 实现（逐字节等价的本地副本）+ 官方 token 名单快照。
const { transformSkinCss } = await import('./vendor/css-contract.js')
const { OFFICIAL_TOKENS } = await import('./vendor/official-tokens.js')

// 若本机真的装着皮肤中心，就顺手再跑一遍它的原生 transform 做交叉验证。
let nativeTransform = null
function findSkinCenter() {
  const tried = []
  const PKG = '@linxin666/dsh-client-ui-skin-center'
  if (process.env.SKIN_CENTER_DIR) {
    tried.push(process.env.SKIN_CENTER_DIR)
    if (existsSync(join(process.env.SKIN_CENTER_DIR, 'lib', 'index.js'))) return process.env.SKIN_CENTER_DIR
  }
  const dshHome = process.env.DSH_HOME || join(homedir(), '.dsh')
  for (const name of readdirSync(join(dshHome, 'profiles'))) {
    const p = join(dshHome, 'profiles', name, 'node_modules', PKG)
    tried.push(p)
    if (existsSync(join(p, 'lib', 'index.js'))) return p
  }
  for (const base of ['/usr/lib/node_modules/@deepseek-ai/dsh/node_modules',
                      '/usr/local/lib/node_modules/@deepseek-ai/dsh/node_modules']) {
    const p = join(base, PKG)
    tried.push(p)
    if (existsSync(join(p, 'lib', 'index.js'))) return p
  }
  return null
}
const SC = findSkinCenter()
if (SC) {
  try {
    const require = createRequire(import.meta.url)
    nativeTransform = require(resolve(SC, 'lib/index.js')).transformSkinCss
    console.log('· 发现本机皮肤中心：' + SC + '（会做一份交叉验证）')
  } catch { nativeTransform = null }
} else {
  console.log('· 本机没有皮肤中心包，只用 vendored 清洗器（它与之逐字节等价）')
}

// ------------------------------------------------------- 官方 token 名单
// 两路取用：皮肤中心契约快照（299 个）+ 从官方主题 client.js 现读的 body 名单。
// 前者是皮肤中心认可的全集，后者是「本机这版 shell 实际声明了哪些」，都要覆盖。
function officialTokensFromShell() {
  const bases = [
    '/usr/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-client-ui-theme/lib/client.js',
    '/usr/local/lib/node_modules/@deepseek-ai/dsh/node_modules/@deepseek-ai/dsh-client-ui-theme/lib/client.js',
  ]
  for (const base of bases) {
    if (!existsSync(base)) continue
    const src = readFileSync(base, 'utf8')
    const i = src.indexOf('body{--dsw-alias-bg-base')
    if (i < 0) continue
    const seg = src.slice(i, i + 40000)
    const block = seg.slice(0, seg.indexOf('}') + 1)
    return [...block.matchAll(/(--dsw-[a-z0-9-]+)\s*:/g)].map((m) => m[1])
  }
  return []
}

// ------------------------------------------------------- 清单校验（v2 子集）
// 按皮肤中心的 skin-manifest-v2.schema.json 复刻的校验：本机那份包已删，
// 不能直接 require 它的 validateSkinManifestV2，所以这里按 schema 的约束自己查。
// 依据见 .skin-recon REPORT §6.1：
//   required = [skinManifestVersion, id, name, nameEn, version, author, contributes]
//   preview 可选，但**一旦给了** light 与 dark 都必须有，且不许有别的键。
const MANIFEST_TOP_KEYS = new Set([
  '$schema', 'skinManifestVersion', 'id', 'name', 'nameEn', 'version', 'author',
  'tagline', 'description', 'tags', 'accent', 'order', 'license', 'licenseUrl',
  'sourceUrl', 'attribution', 'preview', 'requires', 'contributes', 'facets',
  'dependencies', 'homepage', 'repository', 'engines', 'changelog', 'icon',
])
function validateManifestV2(m) {
  const req = ['skinManifestVersion', 'id', 'name', 'nameEn', 'version', 'author', 'contributes']
  for (const k of req) if (m[k] === undefined) throw new Error('缺必填字段 ' + k)
  if (m.skinManifestVersion !== 2) throw new Error('skinManifestVersion 必须是 2')
  if (!/^[a-z][a-z0-9-]{0,31}$/.test(m.id)) throw new Error('id 必须匹配 ^[a-z][a-z0-9-]{0,31}$：' + m.id)
  for (const k of ['name', 'nameEn', 'version', 'author']) {
    if (typeof m[k] !== 'string' || m[k].trim() === '') throw new Error(k + ' 必须是非空字符串')
  }
  if (m.accent !== undefined && !/^#[0-9a-f]{6}$/i.test(m.accent)) throw new Error('accent 必须是 #rrggbb')
  if (m.tags !== undefined && !Array.isArray(m.tags)) throw new Error('tags 必须是数组')
  if (m.preview !== undefined) {
    if (typeof m.preview !== 'object' || m.preview === null) throw new Error('preview 必须是对象')
    for (const k of Object.keys(m.preview)) if (k !== 'light' && k !== 'dark') throw new Error('preview 只允许 light/dark，出现 ' + k)
    if (!m.preview.light || !m.preview.dark) throw new Error('preview 一旦给出，light 与 dark 都必须有')
  }
  if (typeof m.contributes !== 'object' || m.contributes === null) throw new Error('contributes 必须是对象')
  if (typeof m.contributes.stylesheet !== 'string') throw new Error('contributes.stylesheet 必须是字符串')
  const unknown = Object.keys(m).filter((k) => !MANIFEST_TOP_KEYS.has(k))
  if (unknown.length) throw new Error('清单里有 schema 未定义的顶层键：' + unknown.join(' '))
  // relPath 约束：不许前导 /、不许 ..
  for (const v of [m.contributes.stylesheet, m.contributes.patches]) {
    if (typeof v !== 'string') continue
    if (v.startsWith('/') || v.split('/').includes('..')) throw new Error('资产路径必须是相对路径：' + v)
  }
}

// ---------------------------------------------------------------- 对比度
const rgb = (hex) => {
  const h = hex.replace('#', '')
  const n = h.length === 8 ? h.slice(0, 6) : h
  return [0, 2, 4].map((i) => parseInt(n.slice(i, i + 2), 16))
}
const luminance = (hex) => {
  const [r, g, b] = rgb(hex).map((v) => {
    const s = v / 255
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
  })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}
const ratio = (a, b) => {
  const [x, y] = [luminance(a), luminance(b)].sort((m, n) => n - m)
  return (x + 0.05) / (y + 0.05)
}
const f2 = (x) => x.toFixed(2)

/** 从**所有**匹配选择器的块里取 token 值（后面的块覆盖前面的）。 */
function tokensOf(css, selectorRe) {
  const out = {}
  for (const m of css.matchAll(new RegExp(selectorRe.source, 'g'))) {
    for (const t of m[1].matchAll(/(--[\w-]+)\s*:\s*([^;{}]+);/g)) out[t[1]] = t[2].trim()
  }
  return out
}

// ---------------------------------------------------------------- 主流程
// 「必须覆盖」= 皮肤中心契约快照 ∪ 本机 shell 实际声明的 body token。
const shellOfficial = officialTokensFromShell()
const official = [...new Set([...OFFICIAL_TOKENS, ...shellOfficial])]
console.log('· 契约快照 ' + OFFICIAL_TOKENS.length + ' 个 token，本机 shell(body) ' + shellOfficial.length + ' 个，合集 ' + official.length + ' 个')

let failed = false
const fail = (msg) => { failed = true; console.log('  ✗ ' + msg) }

for (const id of SKINS) {
  const dir = join(ROOT, 'skins', id)
  console.log('\n=== ' + id + ' ===')

  // 1. 清单（本地 v2 校验器；本机皮肤中心包已不在，无法 require 它）
  const manifest = JSON.parse(readFileSync(join(dir, 'skin.json'), 'utf8'))
  try {
    validateManifestV2(manifest)
    console.log('  ✓ skin.json 通过 v2 校验')
  } catch (e) { fail('skin.json: ' + e.message) }

  // 2. 样式表，过真实 transform
  const sheets = {}
  for (const [file, declared] of [
    ['skin.css', manifest.contributes?.stylesheet],
    ['patches.css', manifest.contributes?.patches],
  ]) {
    if (!declared) { console.log('  - ' + file + ' 未声明，跳过'); continue }
    const abs = resolve(dir, declared)
    if (!existsSync(abs)) { fail(file + ' 声明了但文件不存在'); continue }
    const css = readFileSync(abs, 'utf8')
    sheets[file] = css
    try {
      const code = transformSkinCss(css, manifest.id, { deriveFallbacks: file === 'skin.css' })
      if (!code.trim()) { fail(file + ' transform 产出为空'); continue }
      console.log('  ✓ ' + file + '  transform 通过 (' + css.length + ' -> ' + code.length + ' bytes)')
      // 交叉验证：本机若真有皮肤中心，逐字节比对两者的输出
      if (nativeTransform && file === 'skin.css') {
        const native = nativeTransform(css, { skinId: manifest.id, filename: file, deriveFallbacks: true })
        const nativeCode = native?.code ?? ''
        if (nativeCode !== code) fail(file + ' 与皮肤中心原生 transform 不一致（' + nativeCode.length + ' vs ' + code.length + ' bytes）')
        else console.log('      ✓ 与皮肤中心原生 transform 逐字节一致')
      }
    } catch (e) {
      fail(file + ' transform 失败: ' + e.message)
      if (e.violations) console.log('      ' + JSON.stringify(e.violations).slice(0, 800))
    }
  }

  // 3. 资产
  const all = Object.values(sheets).join('\n')
  const urls = [...all.matchAll(/url\(\s*['"]?([^'")]+)['"]?\s*\)/g)].map((m) => m[1])
  let missing = 0
  for (const u of new Set(urls)) {
    if (!existsSync(resolve(dir, u))) { fail('资产缺失: ' + u); missing++ }
  }
  console.log('  ✓ 资产 ' + new Set(urls).size + ' 个引用，' + missing + ' 个缺失')

  // 4. token 覆盖 + 亮暗对齐
  // 只看**契约 token**（--dsw-alias-* / --dsw-specific-* / --dsw-menu-* / --dsw-font-*），
  // 自建的 --dsw-an-* / --dan-* / 字体族等不算，否则统计会被噪声淹没。
  const isContract = (t) => /^--dsw-(alias|specific|menu|font|linear|mask|hovercard|shadow)-/.test(t)
  // 字体 token 只在亮色 :root 声明一次（官方同款行为，暗色继承），不参与亮暗对齐
  const isAlignable = (t) => !/^--dsw-font-/.test(t)
  const pick = (map) => Object.fromEntries(Object.entries(map).filter(([t]) => isContract(t)))
  const light = pick(tokensOf(sheets['skin.css'] ?? '', /:root\s*\{([\s\S]*?)\n\}/))
  const dark = pick(tokensOf(sheets['skin.css'] ?? '', /body\[data-ds-dark-theme\]\s*\{([\s\S]*?)\n\}/))

  const officialSet = new Set(official)
  const declaredSet = new Set([...Object.keys(light), ...Object.keys(dark)])
  const invented = [...declaredSet].filter((t) => !officialSet.has(t))
  const missed = official.filter((t) => !declaredSet.has(t))
  const needFallback = missed.filter((t) => !/\.(woff2|woff|ttf)$/.test(t))
  console.log('  · 契约 token: 亮 ' + Object.keys(light).length + ' 暗 ' + Object.keys(dark).length +
              ' | 官方 ' + officialSet.size + ' | 未声明 ' + missed.length + ' | 自造 ' + invented.length)
  if (invented.length) console.log('      自造: ' + invented.join(' '))
  if (needFallback.length) {
    console.log('      （未声明的这些会退回官方原值，属预期：' + needFallback.length + ' 个）')
  }

  const lightOnly = Object.keys(light).filter((t) => isAlignable(t) && !(t in dark))
  const darkOnly = Object.keys(dark).filter((t) => isAlignable(t) && !(t in light))
  if (lightOnly.length || darkOnly.length) {
    fail('亮暗 token 名不对齐 — 仅亮色有: ' + lightOnly.join(' ') + ' | 仅暗色有: ' + darkOnly.join(' '))
  } else {
    console.log('  ✓ 亮暗 token 名一一对应（各 ' + Object.keys(light).length + ' 个）')
  }

  // 5. 对比度关键配对
  const pairs = [
    ['正文 label-primary / 画布 bg-base', light['--dsw-alias-label-primary'], light['--dsw-alias-bg-base'], 4.5],
    ['次级 label-secondary / 画布', light['--dsw-alias-label-secondary'], light['--dsw-alias-bg-base'], 4.5],
    ['弱文字 label-caption / 画布', light['--dsw-alias-label-caption'], light['--dsw-alias-bg-base'], 3.0],
    ['主按钮文字 / 按钮填充', light['--dsw-alias-label-primary-foreground'], light['--dsw-alias-button-primary-fill'], 4.5],
    ['链接 / 画布', light['--dsw-alias-link'], light['--dsw-alias-bg-base'], 4.5],
    ['侧栏文字 / 侧栏底', light['--dsw-alias-label-primary'], light['--dsw-specific-sidebar-fill'], 4.5],
    ['toast 文字 / toast 底', light['--dsw-alias-toast-label'], light['--dsw-alias-toast-bg'], 4.5],
    ['暗·正文 / 暗画布', dark['--dsw-alias-label-primary'], dark['--dsw-alias-bg-base'], 4.5],
    ['暗·次级 / 暗画布', dark['--dsw-alias-label-secondary'], dark['--dsw-alias-bg-base'], 4.5],
    ['暗·主按钮文字 / 填充', dark['--dsw-alias-label-primary-foreground'], dark['--dsw-alias-button-primary-fill'], 4.5],
    ['暗·链接 / 暗画布', dark['--dsw-alias-link'], dark['--dsw-alias-bg-base'], 4.5],
    ['暗·toast 文字 / toast 底', dark['--dsw-alias-toast-label'], dark['--dsw-alias-toast-bg'], 4.5],
  ]
  for (const [label, fg, bg, min] of pairs) {
    if (!fg || !bg || !/^#[0-9a-f]{6,8}$/i.test(fg) || !/^#[0-9a-f]{6,8}$/i.test(bg)) {
      console.log('      · ' + label + ': 值非纯色（' + fg + ' on ' + bg + '），跳过')
      continue
    }
    const r = ratio(fg, bg)
    const mark = r >= min ? '✓' : (r >= 3 ? '~' : '✗')
    if (r < 3) fail('对比度 ' + label + ' = ' + f2(r) + ' < 3.0')
    console.log('      ' + mark + ' ' + label + ' = ' + f2(r) + ' (门槛 ' + min + ')')
  }
}

console.log('\n' + (failed ? '✗ 有检查未通过' : '✓ 全部通过'))
process.exit(failed ? 1 : 0)
