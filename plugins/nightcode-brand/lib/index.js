/**
 * dsh-nightcode-brand 的宿主半边。
 *
 * 它管三件事：
 *
 * 1. **角色状态**：当前是哪个角色，写在自己的状态文件里。
 * 2. **皮肤管理**：读/写 \`$DSH_HOME/skins/\`、把选中皮肤的两份样式表过一遍作用域
 *    契约后注入页面、给 \`<html>\` 戳上 \`data-dsh-skin\`、并送出皮肤自带的字体图片。
 * 3. **铺皮肤资产**：把本仓库 \`skins/\` 下的四套铺进 \`$DSH_HOME/skins/\`（只补缺）。
 *
 * ## 边界：本插件自己管自己
 *
 * **不探测别的插件，也不为别的插件让路。** 每个插件自带自己那套皮肤，
 * 装哪些、用哪个，由用户决定。
 *
 * 多个皮肤插件同时装着时，各自都会往页面注入自己的样式表、也都会给
 * `<html>` 戳皮肤标记 —— 后注册的覆盖标记值，落败那份样式表会被完整注入却
 * 匹配不上任何东西。这是多个独立插件并存的固有现象，**本插件不去规避**：
 * 规避等于替用户做选择。
 *
 * 路由走 connection.fetch，因此继承会话鉴权。
 */
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, extname, join, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { rewriteAssetUrls, stampSkinAttribute, transformSkinCss } from "./css-contract.js";

export const name = "dsh-nightcode-brand";

/** 注入样式表要用 webServer 的索引注入表与 tapIndex。 */
export const inject = ["connection", "webServer"];

const ROUTE_ASSET = "/api/dsh-nightcode-brand/asset";
const ROUTE_STATE = "/api/dsh-nightcode-brand/state";
const ROUTE_SKINS = "/api/dsh-nightcode-brand/skins";
const ROUTE_CHARACTERS = "/api/dsh-nightcode-brand/characters";

const STATE_FILE = "nightcode-brand.json";
const SHEETS = ["skin.css", "patches.css"];

const ASSET_MIME = {
  ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf",
  ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
  ".gif": "image/gif", ".svg": "image/svg+xml", ".avif": "image/avif", ".ico": "image/x-icon",
};

function dshHome() {
  return process.env.DSH_HOME || join(homedir(), ".dsh");
}

function stateFile() { return join(dshHome(), STATE_FILE); }
function skinsRoot() { return join(dshHome(), "skins"); }

function charactersFile() {
  return resolve(fileURLToPath(new URL(".", import.meta.url)), "..", "characters.json");
}

function repoSkinsDir() {
  return resolve(fileURLToPath(new URL(".", import.meta.url)), "..", "..", "..", "skins");
}

/* ---------------------------------------------------------------------------
 * 铺皮肤（只补缺）
 * ------------------------------------------------------------------------- */
const SEED = ["skin.json", "skin.css", "patches.css"];

/**
 * 把仓库里的 skins/* 铺进 \`$DSH_HOME/skins/\`，**只补缺**。
 *
 * force:false 是整个契约：已经在那儿的文件原样留着（你手改过的、或更新过的
 * 版本），只有真的缺的才写。所以重复加载、升级插件都不会覆盖你改过的东西。
 * 这也意味着它和别的皮肤插件共存时只会补自己缺的那几套，不会动别人的。
 */
export function seedBundledSkins(root = skinsRoot()) {
  const source = repoSkinsDir();
  if (!existsSync(source)) return [];
  const seeded = [];
  try {
    mkdirSync(root, { recursive: true });
    for (const entry of readdirSync(source, { withFileTypes: true })) {
      if (!entry.isDirectory() || !isSkinId(entry.name)) continue;
      const from = join(source, entry.name);
      if (!existsSync(join(from, "skin.json"))) continue;
      const to = join(root, entry.name);
      mkdirSync(to, { recursive: true });
      for (const rel of SEED) {
        if (existsSync(join(from, rel))) {
          mkdirSync(dirname(join(to, rel)), { recursive: true });
          cpSync(join(from, rel), join(to, rel), { force: false, errorOnExist: false });
        }
      }
      for (const sub of ["assets", "preview"]) {
        if (existsSync(join(from, sub))) {
          cpSync(join(from, sub), join(to, sub), { recursive: true, force: false, errorOnExist: false });
        }
      }
      seeded.push(entry.name);
    }
  } catch {
    // 只读或不可用的 skins 目录不能让插件加载失败。
    return [];
  }
  return seeded;
}

function isSkinId(value) {
  return typeof value === "string" && /^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/.test(value);
}

function skinDir(id) { return join(skinsRoot(), id); }

/** 装了 v2 清单的皮肤目录。 */
function listSkins() {
  const root = skinsRoot();
  if (!existsSync(root)) return [];
  const out = [];
  for (const entry of readdirSync(root, { withFileTypes: true })) {
    if (!entry.isDirectory() || !isSkinId(entry.name)) continue;
    const manifest = join(root, entry.name, "skin.json");
    if (!existsSync(manifest)) continue;
    let label = entry.name, accent = null;
    try {
      const parsed = JSON.parse(readFileSync(manifest, "utf8"));
      if (parsed && typeof parsed.name === "string" && parsed.name) label = parsed.name;
      if (parsed && typeof parsed.accent === "string") accent = parsed.accent;
    } catch { /* 清单读不动时目录名仍能标识它 */ }
    out.push({ id: entry.name, label, accent });
  }
  out.sort((a, b) => a.id.localeCompare(b.id));
  return out;
}

function listCharacters() {
  try {
    const parsed = JSON.parse(readFileSync(charactersFile(), "utf8"));
    return Array.isArray(parsed && parsed.characters) ? parsed.characters : [];
  } catch {
    return [];
  }
}

/**
 * 当前角色，以及它配套的皮肤 id。
 *
 * 「配套」= characters.json 里该角色的 skin 字段。若那套皮肤没装，退回同名皮肤，
 * 再退回任一已装皮肤 —— 这样即便只装了一套也不至于整个没颜色。
 */
function readState() {
  let character = null;
  try {
    const parsed = JSON.parse(readFileSync(stateFile(), "utf8"));
    if (parsed && typeof parsed.character === "string") character = parsed.character;
  } catch { /* 缺席或坏了 */ }

  const chars = listCharacters();
  if (!character || !chars.some((c) => c.id === character)) {
    character = chars.length ? chars[0].id : null;
  }
  const match = chars.find((c) => c.id === character);
  const wanted = (match && match.skin) || character;

  // 解析到实际能用的那套皮肤。
  let skin = null;
  if (wanted && isSkinId(wanted) && existsSync(join(skinDir(wanted), "skin.json"))) {
    skin = wanted;
  } else {
    const installed = listSkins();
    if (installed.length) {
      const alt = installed.find((s) => s.id === wanted) || installed.find((s) => s.id === character) || installed[0];
      skin = alt.id;
    }
  }
  return { character, skin, wanted };
}

function json(body, status) {
  return new Response(JSON.stringify(body), {
    status: status || 200,
    headers: { "content-type": "application/json", "cache-control": "no-store" },
  });
}

/* ---------------------------------------------------------------------------
 * 样式表与资产
 * ------------------------------------------------------------------------- */
/**
 * 选中皮肤完整的、已经过契约改写的样式表；没有可用皮肤时返回 null。
 *
 * 每次索引渲染都重新读并改写：注入表是按请求收集的，所以改样式表或切换皮肤
 * 都会在下一个文档体现，不用动插件也不用重启。
 */
function skinStylesheet() {
  const { skin } = readState();
  if (!skin || !isSkinId(skin)) return null;
  const dir = skinDir(skin);
  const parts = [];
  for (const sheet of SHEETS) {
    const file = join(dir, sheet);
    try {
      if (existsSync(file)) {
        const body = transformSkinCss(rewriteAssetUrls(readFileSync(file, "utf8"), ROUTE_ASSET), skin, {
          deriveFallbacks: sheet === "skin.css",
        });
        parts.push(body);
      }
    } catch { /* 有读不动的表：送出读得动的部分 */ }
  }
  return parts.length ? parts.join("\n") : null;
}

function assetFile(rel) {
  if (typeof rel !== "string" || rel === "") return null;
  const clean = rel.replace(/^\.\//, "");
  if (clean.split("/").some((s) => s === "" || s === "." || s === "..")) return null;
  const { skin } = readState();
  if (!skin || !isSkinId(skin)) return null;
  const root = resolve(skinDir(skin));
  const file = resolve(skinDir(skin), clean);
  if (file !== root && !file.startsWith(root + sep)) return null;
  return file;
}

function serveAsset(rel) {
  const file = assetFile(rel);
  if (file === null) return new Response("bad path", { status: 400 });
  let body;
  try { body = readFileSync(file); } catch { return new Response("not found", { status: 404 }); }
  let mtimeMs = 0;
  try { mtimeMs = statSync(file).mtimeMs; } catch { /* 没 mtime 就不给校验器 */ }
  return new Response(body, {
    status: 200,
    headers: {
      "content-type": ASSET_MIME[extname(file).toLowerCase()] || "application/octet-stream",
      // 换皮肤后同一个 URL 送不同字节，换掉的资产还叫同一个名字，必须重新校验。
      "cache-control": "no-cache",
      ...(mtimeMs ? { etag: '"' + mtimeMs.toString(36) + "-" + body.length.toString(36) + '"' } : {}),
    },
  });
}

/* ---------------------------------------------------------------------------
 * 写角色
 * ------------------------------------------------------------------------- */
/**
 * 非法输入**明确拒绝**（400），不静默忽略 —— 早先版本会把非法 id 悄悄丢掉再回
 * {ok:true}，客户端于是显示「已切换」而实际什么都没变。
 */
function writeCharacter(patch) {
  if (!patch || patch.character === undefined) return json({ ok: false, error: "character required" }, 400);
  if (typeof patch.character !== "string" || !isSkinId(patch.character)) {
    return json({ ok: false, error: "bad character id" }, 400);
  }
  const match = listCharacters().find((c) => c.id === patch.character);
  if (!match) return json({ ok: false, error: "no such character" }, 400);
  try {
    mkdirSync(dshHome(), { recursive: true });
    writeFileSync(stateFile(), JSON.stringify({ character: patch.character }, null, 2) + "\n", "utf8");
  } catch (error) {
    return json({ ok: false, error: String((error && error.message) || error) }, 500);
  }
  return { ok: true, character: patch.character, wanted: match.skin || patch.character };
}

async function handle(request) {
  const url = new URL(request.url, "http://localhost");

  if (url.pathname === ROUTE_CHARACTERS) return json({ characters: listCharacters() });
  if (url.pathname === ROUTE_ASSET) return serveAsset(url.searchParams.get("path"));

  if (url.pathname === ROUTE_SKINS) {
    const state = readState();
    return json({ character: state.character, skin: state.skin, wanted: state.wanted, skins: listSkins() });
  }

  if (url.pathname === ROUTE_STATE) {
    if (request.method === "GET") {
      const state = readState();
      return json({ character: state.character, skin: state.skin, wanted: state.wanted });
    }
    if (request.method !== "POST") return new Response("method not allowed", { status: 405 });

    let body = {};
    try { body = await request.json(); } catch { return json({ ok: false, error: "bad body" }, 400); }

    const written = writeCharacter(body);
    if (written instanceof Response) return written;

    const state = readState();
    return json({
      ok: true,
      character: written.character,
      skin: state.skin,
      wanted: written.wanted,
      // 请求的那套皮肤装没装：没装时说清楚，客户端好提示「只换了品牌层」。
      skinSwitched: state.skin === written.wanted,
      skinReason: state.skin === written.wanted ? null : "skin-not-installed",
    });
  }

  return new Response("not found", { status: 404 });
}

export function apply(ctx) {
  // 把仓库自带的四套皮肤铺好。幂等且不破坏已有文件，所以每次激活都跑。
  ctx.effect(() => { seedBundledSkins(); }, "dsh-nightcode-brand: seed bundled skins");

  for (const [path, methods, label] of [
    [ROUTE_STATE, ["GET", "POST"], "state"],
    [ROUTE_SKINS, ["GET"], "skins"],
    [ROUTE_CHARACTERS, ["GET"], "characters"],
    [ROUTE_ASSET, ["GET"], "asset"],
  ]) {
    ctx.effect(
      () => ctx.connection.fetch.register({ path, methods, requestBody: "buffered", fetch: handle }),
      "dsh-nightcode-brand: " + label + " route",
    );
  }

  // 作用域选择器挂靠的 <html> 属性；注入行到不了 html 标签，只能走索引 tap。
  // 每次渲染重新读状态，所以切换会在下一个文档生效。
  // data-nl-character 是皮肤里角色强调色变量的开关（html[data-nl-character=…]）。
  ctx.effect(
    () => ctx.webServer.tapIndex((html) => {
      const { skin, character } = readState();
      let out = skin && isSkinId(skin) ? stampSkinAttribute(html, skin) : html;
      if (character && isSkinId(character)) {
        const tag = ` data-nl-character="${character}"`;
        // 同时戳 <html> 与 <body>：皮肤加载器把 html[…] 选择器盲目前缀成
        // html[data-dsh-skin] html[…]（后代、永不匹配），body[…] 则会变成
        // html[data-dsh-skin] body[…]——合法后代且能命中。角色变量块全部走 body。
        out = out.replace(/(<html[^>]*?)(\/?>)/, `$1${tag}$2`);
        out = out.replace(/(<body[^>]*?)(\/?>)/, `$1${tag}$2`);
      }
      return out;
    }),
    "dsh-nightcode-brand: html attribute",
  );

  ctx.on("webserver/index-inject", (table) => {
    const css = skinStylesheet();
    // 含 </style 的样式表会提前结束自己的 style 元素，把剩下内容当标记吐出去。
    if (css === null || css.includes("</style")) return;
    table.push({ kind: "style", text: css });
  });
}