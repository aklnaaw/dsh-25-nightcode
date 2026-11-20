window.__ModuleLoader__.load({
	id: "dsh-nightcode-brand",
	factory: (require) => {
		console.log("[nightcode-brand] client.js v2.0.0 已加载（25時 v2 Expressive 重设计）");
		var module = { exports: {} };
		var exports = module.exports;
		Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });

		var React = require("react");
		var h = React.createElement;

		/* ------------------------------------------------------------------
		 * 这个插件管什么
		 *
		 * 品牌层：侧栏标记、字标、首屏标记、浏览器标题与图标、问候语。
		 * 加上「切换」：换一个角色，上面这些和配套皮肤一起换。
		 *
		 * 它**不写任何一个颜色值**——着色全走 --dsw-* 主题令牌，或角色的 accent
		 * （由宿主从 characters.json 送来）。所以换皮肤不用改这个文件。
		 *
		 * 这个文件是手写的、可直接运行的浏览器模块：DSH 的客户端插件契约就是
		 * window.__ModuleLoader__.load({ id, factory })，React 从浏览器模块表里拿，
		 * 不需要打包器、不必安装重复的 React。
		 * ------------------------------------------------------------------ */

		var ROUTE_ASSET = "/api/dsh-nightcode-brand/asset";
		var ROUTE_STATE = "/api/dsh-nightcode-brand/state";
		var ROUTE_SKINS = "/api/dsh-nightcode-brand/skins";
		var ROUTE_CHARACTERS = "/api/dsh-nightcode-brand/characters";

		var ROTATION_KEY = "dsh-nightcode-brand.rotation";

		/* ------------------------------------------------------------------
		 * 角色标记：纯几何内联 SVG。
		 *
		 * 重要：这里不复制任何作品素材。每个标记只是用几何形状提示角色的母题
		 * ——拨片、鼓、贝斯、麦克风——形状是自己画的。线条走 currentColor，所以
		 * 跟着主题变色；不发网络请求，不引字体图标。
		 * ------------------------------------------------------------------ */
		function markChildren(kind) {
			if (kind === "carnation") {
				/* 康乃馨：花瓣扇形 + 花萼，奏的第一母题 */
				return [
					h("path", { key: "p1", d: "M12 4.5c-2.6 0-4.6 1.9-4.6 4.2 0 2.4 2 4.4 4.6 4.4s4.6-2 4.6-4.4c0-2.3-2-4.2-4.6-4.2Z" }),
					h("path", { key: "p2", d: "M12 4.5v8.6" }),
					h("path", { key: "p3", d: "M8.4 6.2c1 1.2 2.2 2 3.6 2.4M15.6 6.2c-1 1.2-2.2 2-3.6 2.4" }),
					h("path", { key: "s", d: "M12 13.1v6.4M12 16.2c-1.6 0-2.6-.9-3-2M12 17.4c1.6 0 2.6-.9 3-2" }),
				];
			}
			if (kind === "marionette") {
				/* 提线人偶：十字控制杆 + 两根吊线，真冬的第一母题 */
				return [
					h("path", { key: "c", d: "M5 5h14M12 5v3.4" }),
					h("path", { key: "l1", d: "M12 8.4c0 2.4-3.4 2.6-3.4 5.2" }),
					h("path", { key: "l2", d: "M12 8.4c0 2.4 3.4 2.6 3.4 5.2" }),
					h("circle", { key: "b", cx: 8.6, cy: 15.4, r: 1.7 }),
					h("circle", { key: "b2", cx: 15.4, cy: 15.4, r: 1.7 }),
					h("path", { key: "f", d: "M9.6 19.6 8.2 21M14.4 19.6 15.8 21" }),
				];
			}
			if (kind === "canvas") {
				/* 画布与画笔：绘名的第一母题——画框里一笔 */
				return [
					h("rect", { key: "f", x: 4, y: 4.5, width: 16, height: 13, rx: 1.6 }),
					h("path", { key: "s", d: "M7.5 13.5c2-3.4 4-3.8 5.5-1.6 1.2 1.7 2.6 1.7 4-.2" }),
					h("path", { key: "e", d: "M9.5 17.5v2.6M14.5 17.5v2.6" }),
				];
			}
			/* ribbon：缎带结——瑞希的第一母题、组合的情感记号 */
			return [
				h("path", { key: "l", d: "M12 10.2 5.8 6.4c-1.3-.8-2.9.4-2.5 1.9l1.9 6.8c.4 1.4 2.2 1.8 3.2.7L12 12.6" }),
				h("path", { key: "r", d: "m12 10.2 6.2-3.8c1.3-.8 2.9.4 2.5 1.9l-1.9 6.8c-.4 1.4-2.2 1.8-3.2.7L12 12.6" }),
				h("circle", { key: "k", cx: 12, cy: 11.4, r: 1.9 }),
				h("path", { key: "t", d: "M12 13.3v4.2M12 17.5l-1.8 2.4M12 17.5l1.8 2.4" }),
			];
		}

		function Mark(props) {
			var size = (props && props.size) || 24;
			var color = props && props.color;
			return h("svg", {
				width: size, height: size, viewBox: "0 0 24 24",
				fill: "none", stroke: "currentColor", strokeWidth: 1.7,
				strokeLinecap: "round", strokeLinejoin: "round",
				style: color ? { color: color } : undefined,
				role: "img", "aria-label": (props && props.label) || "brand mark", focusable: "false",
			}, markChildren((props && props.mark) || "ribbon"));
		}

		/* ------------------------------------------------------------------
		 * 宿主状态：当前角色与当前皮肤。
		 *
		 * 皮肤必须由宿主知道——样式表是在索引渲染时注入页面的，客户端改不了它。
		 * 角色写在同一个文件里，这样只有一处事实来源，两边不会各说各话。
		 * ------------------------------------------------------------------ */
		var stateCache = { value: null, listeners: new Set() };
		var charsCache = { value: [], listeners: new Set() };

		function fetchJson(url, init) {
			return fetch(url, Object.assign({ credentials: "same-origin" }, init || {}))
				.then(function (r) { return r.ok ? r.json() : null; })
				.catch(function () { return null; });
		}

		function publishState(next) {
			stateCache.value = next;
			stateCache.listeners.forEach(function (fn) {
				try { fn(next); } catch (e) { /* 一个订阅者坏了不该拖垮别人 */ }
			});
		}

		function loadState() {
			return fetchJson(ROUTE_STATE).then(function (data) {
				if (data !== null) publishState(data);
				return data;
			});
		}

		function useBrandState() {
			var pair = React.useState(stateCache.value);
			var state = pair[0], setState = pair[1];
			React.useEffect(function () {
				stateCache.listeners.add(setState);
				if (stateCache.value === null) loadState();
				return function () { stateCache.listeners.delete(setState); };
			}, []);
			return state;
		}

		/* 角色表由宿主送来，客户端不必把 characters.json 打进浏览器包。 */

		function loadCharacters() {
			return fetchJson(ROUTE_CHARACTERS).then(function (data) {
				var list = data && Array.isArray(data.characters) ? data.characters : [];
				charsCache.value = list;
				charsCache.listeners.forEach(function (fn) {
					try { fn(list); } catch (e) { /* 同上 */ }
				});
				return list;
			});
		}

		function useCharacters() {
			var pair = React.useState(charsCache.value);
			var list = pair[0], setList = pair[1];
			React.useEffect(function () {
				charsCache.listeners.add(setList);
				if (charsCache.value.length === 0) loadCharacters();
				return function () { charsCache.listeners.delete(setList); };
			}, []);
			return list;
		}

		function characterById(list, id) {
			for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
			return list.length ? list[0] : null;
		}

		/* ------------------------------------------------------------------
		 * 画笔：把当前角色同步到 <html> 的 data-nl-* 属性与 --dan-accent。
		 *
		 * CSS 只认属性选择器，所以「当前是谁」得有一个页面级的落点。走 <html>
		 * 是因为皮肤作用域也挂在那儿，两者同一层。
		 * ------------------------------------------------------------------ */
		function paintRoot(character, skin) {
			try {
				var el = document.documentElement;
				// 角色属性同时写 html 与 body：skin.css 的角色变量块全部挂在
				// body[data-nl-character=…] 上（加载器对 html[…] 的盲目前缀会让
				// html[…] 块永不匹配——见皮肤生成器的注释）。变量块全权接管着色，
				// 这里不内联任何颜色值。
				var bodyEl = document.body || null;
				if (character && character.id) {
					el.setAttribute("data-nl-character", character.id);
					if (bodyEl) bodyEl.setAttribute("data-nl-character", character.id);
				} else {
					el.removeAttribute("data-nl-character");
					if (bodyEl) bodyEl.removeAttribute("data-nl-character");
				}
				if (skin) el.setAttribute("data-nl-skin", skin);
			} catch (e) { /* 装饰性写入失败不该影响页面 */ }
		}

		/* ------------------------------------------------------------------
		 * 问候语：时段问候 + 角色专属台词轮换。
		 *
		 * 轮换步数每次页面加载只抽一次，之后保持不变。greetingLine 会被 DOM 观察
		 * 器反复调用，在那儿自增会让二十多条台词在一秒内烧光。抽一次，让这一行
		 * 在整个标签页生命周期里稳定，下次打开才换——这才叫「轮换」。
		 * ------------------------------------------------------------------ */
		var rotationStep = null;

		function currentStep() {
			if (rotationStep !== null) return rotationStep;
			var n = 0;
			try {
				if (typeof localStorage !== "undefined") {
					n = parseInt(localStorage.getItem(ROTATION_KEY) || "0", 10) || 0;
					localStorage.setItem(ROTATION_KEY, String(n + 1));
				}
			} catch (e) { /* 轮换只是装饰，绝不因它失败 */ }
			rotationStep = n;
			return n;
		}

		function timeGreeting() {
			// 25 時的世界观：深夜 0-5 点是「她们的 25:00」，给专属问候；
			// 其余时段照常（白天打开也不违和）。
			var hh = new Date().getHours();
			if (hh < 5) return "25:00，Nightcord 见";
			if (hh < 11) return "早上好";
			if (hh < 13) return "中午好";
			if (hh < 18) return "下午好";
			return "晚上好";
		}

		/* 第 0 步永远是时段问候，也就是第一次打开看到的那句；后面不拼接角色名。 */
		function greetingLine(character) {
			var lines = character && Array.isArray(character.greetings) && character.greetings.length
				? character.greetings : [];
			var step = currentStep();
			return step === 0 || lines.length === 0
				? timeGreeting()
				: lines[(step - 1) % lines.length];
		}

		var HEADLINES = ["探索未至之境", "Into the Unknown"];
		var PRODUCT = "DeepSeek Harness";
		var BADGE_MAP = { "预览版": "25:00", "Preview": "25:00" };
		var PLACEHOLDER_MAP = {
			"描述你想要构建的内容, / 调用指令, @ 文件或对话": "25:00，在 Nightcord 发送消息…  / 调用指令, @ 文件或对话",
			"Describe what you want to build, / commands, @ files or sessions": "25:00, message in Nightcord…  / commands, @ files or sessions",
		};

		/* ------------------------------------------------------------------
		 * 改写槽位暴露不了的界面文案：首屏标题、徽标、输入框占位符与标签标题。
		 *
		 * 按已知原文**精确匹配**，并留一份原文以便卸载时还原。
		 * ------------------------------------------------------------------ */
		function installBrandText(getCharacter) {
			var originals = [];

			function remember(node, text) {
				originals.push({ node: node, text: text });
			}

			function rewriteTitle() {
				var raw = document.title || "";
				if (raw.indexOf(PRODUCT) === -1) return;
				var next = raw.split(PRODUCT).join("25時、Nightcord");
				if (next !== raw) document.title = next;
			}

			function findHeadline() {
				var nodes;
				try {
					nodes = document.querySelectorAll(
						"h1, h2, [data-slot='conversation.hero.brand.mark'] + *, " +
						"span:has(> [data-slot='conversation.hero.brand.mark']) + span > span:first-child"
					);
				} catch (e) {
					nodes = document.querySelectorAll("h1, h2, [data-slot='conversation.hero.brand.mark'] + *");
				}
				var found = [];
				for (var i = 0; i < nodes.length; i++) {
					if (nodes[i].getAttribute("data-nl-original") !== null) {
						found.push(nodes[i]);
						continue;
					}
					var t = (nodes[i].textContent || "").trim();
					for (var j = 0; j < HEADLINES.length; j++) {
						if (t === HEADLINES[j]) { found.push(nodes[i]); break; }
					}
				}
				return found;
			}

			function rewriteHeadline() {
				var nodes = findHeadline();
				var character = getCharacter();
				var line = greetingLine(character);
				for (var i = 0; i < nodes.length; i++) {
					var node = nodes[i];
					if (node.getAttribute("data-nl-original") === null) {
						remember(node, node.textContent);
						node.setAttribute("data-nl-original", node.textContent || "");
					}
					if (node.textContent !== line) node.textContent = line;
				}
			}

			function rewriteStaticMap(selector, map) {
				var nodes;
				try { nodes = document.querySelectorAll(selector); } catch (e) { return; }
				for (var i = 0; i < nodes.length; i++) {
					var node = nodes[i];
					var raw = node.getAttribute("data-nl-original");
					if (raw === null) {
						var cur = (node.textContent || "").trim();
						if (!Object.prototype.hasOwnProperty.call(map, cur)) continue;
						remember(node, node.textContent);
						node.setAttribute("data-nl-original", cur);
						raw = cur;
					}
					var want = map[raw];
					if (want !== undefined && node.textContent !== want) node.textContent = want;
				}
			}

			var observer = null;
			var timer = null;

			function run() {
				rewriteTitle();
				rewriteHeadline();
				rewriteStaticMap(
					"span:has(> [data-slot='conversation.hero.brand.mark']) + span > span:last-child, [class*='_previewBadge']",
					BADGE_MAP
				);
				rewriteStaticMap("[data-composer-placeholder]", PLACEHOLDER_MAP);
			}

			function schedule() {
				if (timer !== null) return; /* 合并同一帧里的多次变更 */
				timer = setTimeout(function () {
					timer = null;
					run();
				}, 80);
			}

			run();
			observer = new MutationObserver(schedule);
			observer.observe(document.documentElement, {
				childList: true, subtree: true, characterData: true,
			});
			stateCache.listeners.add(schedule);
			charsCache.listeners.add(schedule);

			function release() {
				stateCache.listeners.delete(schedule);
				charsCache.listeners.delete(schedule);
				if (observer !== null) observer.disconnect();
				if (timer !== null) { clearTimeout(timer); timer = null; }
				for (var i = originals.length - 1; i >= 0; i--) {
					var entry = originals[i];
					try {
						if (entry.node.isConnected) entry.node.textContent = entry.text;
						entry.node.removeAttribute("data-nl-original");
					} catch (e) { /* 节点可能已经被 React 换掉了 */ }
				}
				originals = [];
			}

			return release;
		}

		/* ------------------------------------------------------------------
		 * 标签页图标。
		 *
		 * 页面本身没有任何 <link rel="icon">，浏览器会退回请求 /favicon.svg，
		 * 那是 DSH 安装目录里的图标，升级时会被覆盖。所以这里**自己声明**一个，
		 * 不去改不属于自己的文件。图标内容是按当前角色 accent 现画的 SVG。
		 * ------------------------------------------------------------------ */
		function faviconDataUrl(character) {
			var accent = (character && character.accent) || "#888888";
			var body = character && character.mark === "carnation"
				? '<path d="M32 14c-6.6 0-11.6 4.8-11.6 10.6 0 6 5 11 11.6 11s11.6-5 11.6-11C43.6 18.8 38.6 14 32 14Z"/><path d="M32 14v21.6"/><path d="M23.6 18.8c2.5 3 5.5 5 8.4 6M40.4 18.8c-2.5 3-5.5 5-8.4 6"/><path d="M32 35.6v16.4M32 43.6c-4 0-6.6-2.2-7.6-5M32 46.6c4 0 6.6-2.2 7.6-5"/>'
				: character && character.mark === "marionette"
					? '<path d="M13 13h38M32 13v8.5"/><path d="M32 21.5c0 6-8.5 6.5-8.5 13"/><path d="M32 21.5c0 6 8.5 6.5 8.5 13"/><circle cx="23.5" cy="38.5" r="4.3"/><circle cx="40.5" cy="38.5" r="4.3"/><path d="M25.9 49 22.5 53M38.1 49 41.5 53"/>'
					: character && character.mark === "canvas"
						? '<rect x="10" y="11.5" width="44" height="35" rx="4"/><path d="M19 35.5c5.5-9 11-10 15.5-4.5 3.3 4.6 7 4.6 11-.5"/><path d="M25 46.5v6.5M39 46.5v6.5"/>'
						: '<path d="m32 26.5-16.6-10.3c-3.5-2.2-7.8 1.1-6.7 5.1l5.1 18.3c1.1 3.8 5.9 4.9 8.6 1.9l9.6-8.4"/><path d="m32 26.5 16.6-10.3c3.5-2.2 7.8 1.1 6.7 5.1l-5.1 18.3c-1.1 3.8-5.9 4.9-8.6 1.9L32 33.4"/><circle cx="32" cy="30" r="5.1"/><path d="M32 35.1V46.5M32 46.5 27.2 53M32 46.5 36.8 53"/>';

			var svg =
				'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' +
				'<rect width="64" height="64" rx="14" fill="' + accent + '"/>' +
				'<g fill="none" stroke="rgba(0,0,0,.72)" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">' +
				body + "</g></svg>";
			return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
		}

		function installFavicon(getCharacter) {
			var node = null;
			var lastCharId = undefined;

			function apply() {
				var character = getCharacter();
				var charId = character ? character.id : null;
				if (charId === lastCharId && node !== null) return;
				lastCharId = charId;
				// 首选该角色的官方表情包（每次加载随机一张），canvas 合成 64x64。
				// 取不到时退回头像裁图，再退回几何 SVG 现画。
				var stamps = character && STAMPS[character.id];
				var stamp = stamps && stamps[Math.floor(Math.random() * stamps.length)];
				if (stamp) {
					var stampUrl = ROUTE_ASSET + "?path=" + encodeURIComponent(
						"assets/stamps/" + character.id + "/" + stamp + ".png");
					var img = new Image();
					img.onload = function () {
						try {
							var c = document.createElement("canvas");
							c.width = 64; c.height = 64;
							var g = c.getContext("2d");
							// 表情图 296x256：按比例缩放居中，留 2px 边距
							var scale = Math.min(60 / img.width, 60 / img.height);
							var w = img.width * scale, hgt = img.height * scale;
							g.drawImage(img, (64 - w) / 2, (64 - hgt) / 2, w, hgt);
							setFavicon(c.toDataURL("image/png"));
						} catch (e) {
							setFavicon(faviconDataUrl(character));
						}
					};
					img.onerror = function () { setFavicon(faviconDataUrl(character)); };
					img.src = stampUrl;
					return;
				}
				var href = faviconDataUrl(character);
				if (node !== null && node.getAttribute("href") === href) return;
				if (node === null) {
					node = document.querySelector("link[data-nl-favicon]");
					if (node === null) {
						node = document.createElement("link");
						node.setAttribute("rel", "icon");
						node.setAttribute("data-nl-favicon", "1");
						document.head.appendChild(node);
					}
				}
				node.setAttribute("href", href);
			}

			function setFavicon(href) {
				if (node === null) {
					node = document.createElement("link");
					node.setAttribute("rel", "icon");
					node.setAttribute("data-nl-favicon", "1");
					document.head.appendChild(node);
				}
				node.setAttribute("href", href);
			}

			apply();
			stateCache.listeners.add(apply);
			charsCache.listeners.add(apply);

			function release() {
				stateCache.listeners.delete(apply);
				charsCache.listeners.delete(apply);
				if (node !== null && node.parentNode) node.parentNode.removeChild(node);
				node = null;
			}

			return release;
		}

		function switchCharacterState(character) {
			var wantedSkin = character.skin || character.id;
			return fetchJson(ROUTE_STATE, {
				method: "POST",
				headers: { "content-type": "application/json" },
				body: JSON.stringify({ character: character.id, skin: wantedSkin }),
			}).then(function (data) {
				if (data === null) return null;
				publishState({
					character: data.character,
					skin: data.skin || wantedSkin,
				});
				return data;
			});
		}

		/* ------------------------------------------------------------------
		 * 设置页：一个角色一个小方块，点一下就整套切换。
		 *
		 * 「整套」= 角色（标记、字标、问候语、图标）+ 配套皮肤。角色和皮肤在同一次
		 * 提交里写，所以不会出现「牌子换了、配色没换」的中间态。
		 * ------------------------------------------------------------------ */
		function BrandSection() {
			var state = useBrandState();
			var chars = useCharacters();
			var skinState = React.useState(null);
			var skinData = skinState[0], setSkinData = skinState[1];
			var busyState = React.useState("");
			var busy = busyState[0], setBusy = busyState[1];
			var noteState = React.useState("");
			var note = noteState[0], setNote = noteState[1];
			var skins = (skinData && Array.isArray(skinData.skins)) ? skinData.skins : [];

			React.useEffect(function () {
				fetchJson(ROUTE_SKINS).then(function (data) { if (data !== null) setSkinData(data); });
			}, []);

			function switchTo(character) {
				var wantedSkin = character.skin || character.id;
				setBusy(character.id);
				switchCharacterState(character).then(function (data) {
					setBusy("");
					if (data === null) {
						setNote("切换失败：宿主半边没有响应。");
						return;
					}
					if (data.skinSwitched) {
						setNote("已切到「" + character.name + "」，配色、品牌与图标已同步更新。");
					} else {
						setNote("已切到「" + character.name + "」，但皮肤 " + wantedSkin +
							" 还没装 —— 只换了品牌层。跑一次 scripts/install.sh 就有了。");
					}
					fetchJson(ROUTE_SKINS).then(function (d) { if (d !== null) setSkinData(d); });
				});
			}

			var current = state && state.character;

			return h("div", { className: "dan-page" },
				h("div", { className: "dan-page-lead" },
					"选一个角色。标记、字标、问候语、浏览器图标和配套皮肤一起换。"),
				h("div", { className: "dan-grid" },
					chars.map(function (character) {
						var active = current === character.id;
						// 立绘缩略：皮肤目录里的官方抠图（characterId 对应四人顺序）。
						// 走宿主的 asset 路由，加载失败（素材被删）时自然隐藏。
						// 预裁头像：scripts/cut_avatars.py 从官方抠图裁的脸部特写（112x112 @2x）
						var cutout = {
							kanade: "assets/characters/avatar-kanade.png",
							mafuyu: "assets/characters/avatar-mafuyu.png",
							ena: "assets/characters/avatar-ena.png",
							mizuki: "assets/characters/avatar-mizuki.png",
						}[character.id];
						var watermark = {
							kanade: "K",
							mafuyu: "◇",
							ena: "◰",
							mizuki: "⋈",
						}[character.id] || "25";
						return h("button", {
							key: character.id, type: "button",
							className: "dan-card" + (active ? " is-active" : ""),
							disabled: busy === character.id,
							onClick: function () { switchTo(character); },
							style: { "--dan-card-accent": character.accent },
						},
							cutout ? h("img", {
								className: "dan-card-portrait",
								src: ROUTE_ASSET + "?path=" + encodeURIComponent(cutout),
								alt: character.name + " 头像",
								loading: "lazy",
							}) : h("span", { className: "dan-card-mark" }, h(Mark, { size: 26, mark: character.mark })),
							h("span", { className: "dan-card-body" },
								h("span", { className: "dan-card-name" }, character.name),
								h("span", { className: "dan-card-en" }, character.nameEn + " · " + character.accent),
								h("span", { className: "dan-card-tag" }, character.tagline),
							),
							h("span", { className: "dan-card-watermark", "aria-hidden": "true" }, watermark),
							active ? h("span", { className: "dan-card-badge" }, "当前 ONLINE") : null,
						);
					}),
				),
				h("div", { className: "dan-note" }, note),
				h("div", { className: "dan-page-foot" },
					h("span", { className: "dan-meta" },
						"当前皮肤 " + ((state && state.skin) || "—") +
						" · 已装 " + skins.length + " 套： " +
						(skins.map(function (s) { return s.id; }).join("、") || "无")),
				),
				h("p", { className: "dan-legal" },
					"所有标记都是本插件用几何形状自绘的 SVG，不含任何作品图像素材。" +
					"这个插件不收集、不存储任何个人信息。"),
			);
		}

		/* ------------------------------------------------------------------
		 * 样式。全部走 --dsw-* 主题令牌，不自己定义颜色。
		 * 唯一的例外是各角色的 accent，它由宿主写在 --dan-accent 上——那是角色的
		 * 识别色，本来就该不一样。
		 * ------------------------------------------------------------------ */
		var CSS = [
			/* --- 1. 设置弹窗 2x2 Bento Grid 角色卡 --- */
			".dan-page{padding:4px 0 8px}",
			".dan-page-lead{margin-bottom:14px;font-size:12.5px;color:var(--dsw-alias-label-secondary)}",
			".dan-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}",
			"@media (max-width:560px){.dan-grid{grid-template-columns:1fr}}",
			".dan-card{display:flex;align-items:center;gap:12px;position:relative;overflow:hidden;text-align:left;",
			"padding:14px 15px;cursor:pointer;font:inherit;",
			"border:1.5px solid var(--dsw-alias-border-l1);border-radius:18px;",
			"background:var(--dsw-alias-bg-layer-1);color:var(--dsw-alias-label-primary);",
			"transition:transform 260ms cubic-bezier(.34,1.56,.64,1),border-color 200ms ease,box-shadow 200ms ease,background-color 200ms ease}",
			".dan-card:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--dan-card-accent,var(--dsw-alias-brand-primary)) 70%,transparent)}",
			".dan-card.is-active{border-color:var(--dan-card-accent,var(--dsw-alias-brand-primary));",
			"background:linear-gradient(135deg,color-mix(in srgb,var(--dan-card-accent,var(--dsw-alias-brand-primary)) 16%,var(--dsw-alias-bg-layer-1)) 0%,var(--dsw-alias-bg-layer-1) 85%);",
			"box-shadow:0 10px 24px -8px color-mix(in srgb,var(--dan-card-accent,var(--dsw-alias-brand-primary)) 36%,transparent),",
			"0 0 0 3px color-mix(in srgb,var(--dan-card-accent,var(--dsw-alias-brand-primary)) 18%,transparent)}",
			".dan-card:disabled{opacity:.6;cursor:progress}",
			".dan-card-mark{flex:0 0 auto;display:flex;align-items:center;justify-content:center;",
			"width:44px;height:44px;border-radius:12px;",
			"background:var(--dan-card-accent,var(--dsw-alias-brand-primary));",
			"color:var(--dsw-alias-label-primary-inverted)}",
			".dan-card-portrait{flex:none;width:52px;height:52px;border-radius:14px;object-fit:cover;position:relative;z-index:2;",
			"border:2px solid var(--dan-card-accent,var(--dsw-alias-brand-primary));",
			"box-shadow:0 4px 12px color-mix(in srgb,var(--dan-card-accent,var(--dsw-alias-brand-primary)) 32%,transparent);",
			"transition:transform 240ms cubic-bezier(.34,1.56,.64,1)}",
			".dan-card:hover .dan-card-portrait{transform:scale(1.06)}",
			".dan-card-body{display:flex;flex-direction:column;gap:2px;min-width:0;position:relative;z-index:2}",
			".dan-card-name{font-size:14px;font-weight:700}",
			".dan-card-en{font-family:var(--ds-font-family-code,monospace);font-size:10.5px;color:var(--dsw-alias-label-tertiary)}",
			".dan-card-tag{font-size:11.5px;color:var(--dsw-alias-label-secondary);margin-top:2px;font-weight:500}",
			".dan-card-badge{position:absolute;top:10px;right:10px;z-index:3;font-family:var(--ds-font-family-code,monospace);",
			"font-size:9.5px;font-weight:700;padding:2px 8px;letter-spacing:.03em;",
			"border-radius:9999px;corner-shape:round;background:var(--dan-card-accent,var(--dsw-alias-brand-primary));",
			"color:var(--dsw-alias-label-primary-inverted)}",
			".dan-card-watermark{position:absolute;right:4px;bottom:-10px;z-index:1;pointer-events:none;user-select:none;",
			"font-family:var(--ds-font-family-code,monospace);font-size:44px;font-weight:800;line-height:1;",
			"color:color-mix(in srgb,var(--dan-card-accent,var(--dsw-alias-brand-primary)) 14%,transparent)}",
			".dan-note{min-height:16px;margin-top:10px;font-size:12px;color:var(--dsw-alias-label-secondary)}",
			".dan-page-foot{margin-top:6px;font-size:11px;color:var(--dsw-alias-label-tertiary)}",
			".dan-legal{margin-top:12px;font-size:11px;line-height:1.6;color:var(--dsw-alias-label-tertiary)}",

			/* --- 2. 侧栏品牌区：严格正圆 Avatar + Presence Dot (呼吸在线点) + @Handle Tag --- */
			"button:has(> span > [data-slot=\"sidebar.brand.mark\"]),",
			"span:has(> span > [data-slot=\"sidebar.brand.mark\"]){height:auto!important;min-height:28px;overflow:visible!important}",
			"span:has(> [data-slot=\"sidebar.brand.mark\"]){height:auto!important;min-height:24px;overflow:visible!important}",
			".nl-brand-avatar-wrap{position:relative;display:inline-flex;align-items:center;justify-content:center;flex:none;width:24px;height:24px}",
			".nl-brand-avatar-wrap .nl-avatar{border-radius:50%!important;corner-shape:round;width:24px!important;height:24px!important;aspect-ratio:1/1;object-fit:cover;",
			"border:1.5px solid var(--dan-accent,var(--dsw-alias-brand-primary))!important;",
			"box-shadow:0 2px 8px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 34%,transparent)}",
			".nl-presence-dot{position:absolute;right:-2px;bottom:-2px;width:8px;height:8px;border-radius:50%;corner-shape:round;",
			"background:var(--dan-accent,var(--dsw-alias-brand-primary));",
			"border:1.5px solid var(--dsw-specific-sidebar-fill,var(--dsw-alias-bg-layer-1));",
			"animation:nl-pulse-dot 2.2s ease-in-out infinite}",
			"@keyframes nl-pulse-dot{",
			"0%,100%{transform:scale(1);box-shadow:0 0 0 0 color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 70%,transparent)}",
			"50%{transform:scale(1.1);box-shadow:0 0 0 4px transparent}}",
			".dan-name-wrap{display:inline-flex;align-items:center;gap:6px;min-width:0}",
			".dan-name{font-weight:700;letter-spacing:.01em}",
			".nl-handle-tag{font-family:var(--ds-font-family-code,monospace);font-size:10px;font-weight:700;",
			"padding:1px 7px;border-radius:9999px;corner-shape:round;line-height:1.45;flex:none;",
			"background:color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 20%,transparent);",
			"border:1px solid color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 44%,transparent);",
			"color:var(--dan-accent-text,var(--dsw-alias-link))}",

			/* --- 2.5 右下角极简悬浮徽章（Floating Pill）+ 展开切换面板（方案 B） --- */
			".nl-dock-root{position:fixed;right:20px;bottom:20px;z-index:40;display:inline-flex;flex-direction:column;align-items:flex-end;pointer-events:auto;-webkit-app-region:no-drag}",
			".nl-dock-pill{display:inline-flex;align-items:center;gap:4px;padding:4px;border-radius:9999px;corner-shape:round;",
			"background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 84%,transparent);",
			"border:1px solid color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 38%,var(--dsw-alias-border-l2));",
			"backdrop-filter:blur(16px);",
			"box-shadow:0 8px 24px -6px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 30%,rgba(0,0,0,.18)),",
			"inset 0 1px 0 color-mix(in srgb,#ffffff 34%,transparent);",
			"transition:transform 220ms cubic-bezier(.34,1.56,.64,1),border-color 180ms ease,box-shadow 220ms ease}",
			"body[data-ds-dark-theme] .nl-dock-pill{background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 88%,transparent);",
			"box-shadow:0 10px 28px -6px rgba(0,0,0,.62),0 0 0 1px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 22%,transparent)}",
			".nl-dock-pill:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 68%,transparent);",
			"box-shadow:0 12px 28px -6px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 40%,rgba(0,0,0,.22))}",
			".nl-dock-avatar-btn,.nl-dock-theme-btn{position:relative;display:inline-flex;align-items:center;justify-content:center;flex:none;",
			"width:30px;height:30px;padding:0;margin:0;border:none!important;border-radius:9999px!important;corner-shape:round;background:transparent;cursor:pointer;",
			"transition:transform 200ms cubic-bezier(.34,1.56,.64,1),background-color 160ms ease,box-shadow 180ms ease}",
			".nl-dock-avatar-btn:hover,.nl-dock-theme-btn:hover{transform:scale(1.08)}",
			".nl-dock-avatar-btn:active,.nl-dock-theme-btn:active{transform:scale(.92)}",
			".nl-dock-avatar-btn.is-open{box-shadow:0 0 0 2px var(--dan-accent,var(--dsw-alias-brand-primary))}",
			".nl-dock-avatar-img{width:28px;height:28px;border-radius:50%;corner-shape:round;object-fit:cover;display:block;",
			"border:1.5px solid var(--dan-accent,var(--dsw-alias-brand-primary))}",
			".nl-dock-sep{width:1px;height:14px;flex:none;background:color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 28%,var(--dsw-alias-border-l2))}",
			".nl-dock-theme-btn{font-size:14px;line-height:1;color:var(--dsw-alias-label-primary)}",
			".nl-dock-theme-btn:hover{background:color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 16%,transparent)}",
			".nl-dock-popover{position:absolute;right:0;bottom:calc(100% + 10px);width:284px;padding:12px;border-radius:20px;",
			"background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 92%,transparent);",
			"border:1.5px solid color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 38%,var(--dsw-alias-border-l2));",
			"backdrop-filter:blur(20px);",
			"box-shadow:0 18px 42px -10px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 32%,rgba(0,0,0,.22)),",
			"inset 0 1px 0 color-mix(in srgb,#ffffff 36%,transparent);",
			"transform-origin:bottom right;animation:nl-dock-pop 220ms cubic-bezier(.34,1.56,.64,1) 1}",
			"body[data-ds-dark-theme] .nl-dock-popover{background:color-mix(in srgb,var(--dsw-alias-bg-layer-1) 94%,transparent);",
			"box-shadow:0 20px 46px -10px rgba(0,0,0,.72),0 0 24px -8px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 34%,transparent)}",
			"@keyframes nl-dock-pop{0%{opacity:0;transform:scale(.9) translateY(8px)}100%{opacity:1;transform:scale(1) translateY(0)}}",
			".nl-dock-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;padding:0 2px}",
			".nl-dock-title{display:inline-flex;align-items:center;gap:6px;font-family:var(--ds-font-family-code,monospace);",
			"font-size:10.5px;font-weight:700;letter-spacing:.05em;color:var(--dan-accent-text,var(--dsw-alias-link))}",
			".nl-dock-dot{width:6px;height:6px;border-radius:50%;corner-shape:round;background:var(--dan-accent,var(--dsw-alias-brand-primary));",
			"box-shadow:0 0 8px var(--dan-accent,var(--dsw-alias-brand-primary))}",
			".nl-dock-char-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-bottom:9px}",
			".nl-dock-char-btn{display:flex;align-items:center;gap:7px;min-width:0;padding:6px 9px;border-radius:9999px!important;corner-shape:round;cursor:pointer;",
			"font-family:inherit;font-size:12px;font-weight:600;line-height:1.2;text-align:left;",
			"background:color-mix(in srgb,var(--dsw-alias-bg-layer-2) 76%,transparent);",
			"border:1px solid color-mix(in srgb,var(--nl-btn-accent,var(--dan-accent,var(--dsw-alias-brand-primary))) 24%,var(--dsw-alias-border-l1))!important;",
			"color:var(--dsw-alias-label-primary);",
			"transition:transform 200ms cubic-bezier(.34,1.56,.64,1),background-color 160ms ease,border-color 160ms ease,color 160ms ease,box-shadow 180ms ease}",
			".nl-dock-char-btn:hover{transform:translateY(-1px);border-color:var(--nl-btn-accent,var(--dan-accent,var(--dsw-alias-brand-primary)))!important}",
			".nl-dock-char-btn:active{transform:scale(.96)}",
			".nl-dock-char-btn.is-active{background:var(--dan-accent-text,var(--dsw-alias-button-primary-fill));",
			"border-color:transparent!important;color:#fff;",
			"box-shadow:0 4px 12px -2px color-mix(in srgb,var(--nl-btn-accent,var(--dan-accent,var(--dsw-alias-brand-primary))) 52%,transparent)}",
			"body[data-ds-dark-theme] .nl-dock-char-btn.is-active{background:var(--nl-btn-accent,var(--dan-accent,var(--dsw-alias-brand-primary)));color:#131114}",
			".nl-dock-char-btn:disabled{opacity:.55;cursor:progress}",
			".nl-dock-char-av{width:22px;height:22px;border-radius:50%;corner-shape:round;object-fit:cover;flex:none;display:block;",
			"border:1.5px solid color-mix(in srgb,var(--nl-btn-accent,var(--dan-accent,var(--dsw-alias-brand-primary))) 65%,transparent)}",
			".nl-dock-char-btn.is-active .nl-dock-char-av{border-color:rgba(255,255,255,.85)}",
			"body[data-ds-dark-theme] .nl-dock-char-btn.is-active .nl-dock-char-av{border-color:rgba(19,17,20,.6)}",
			".nl-dock-char-name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
			".nl-dock-theme-seg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:3px;padding:3px;border-radius:9999px;corner-shape:round;",
			"background:color-mix(in srgb,var(--dsw-alias-bg-layer-2) 84%,transparent);",
			"border:1px solid color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 26%,var(--dsw-alias-border-l1))}",
			".nl-dock-theme-seg-btn{border:none!important;background:transparent;color:var(--dsw-alias-label-secondary);",
			"font-family:inherit;font-size:11.5px;font-weight:600;line-height:1.2;padding:6px 8px;border-radius:9999px!important;corner-shape:round;cursor:pointer;white-space:nowrap;",
			"transition:transform 180ms cubic-bezier(.34,1.56,.64,1),background-color 180ms ease,color 180ms ease,box-shadow 180ms ease}",
			".nl-dock-theme-seg-btn:hover{color:var(--dsw-alias-label-primary)}",
			".nl-dock-theme-seg-btn:active{transform:scale(.96)}",
			".nl-dock-theme-seg-btn.is-active{background:var(--dan-accent-text,var(--dsw-alias-button-primary-fill));",
			"color:#fff;box-shadow:0 2px 8px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 44%,transparent)}",
			"body[data-ds-dark-theme] .nl-dock-theme-seg-btn.is-active{background:var(--dan-accent,var(--dsw-alias-brand-primary));color:#131114}",
			"@media (max-width:640px){.nl-dock-root{right:12px;bottom:12px}.nl-dock-popover{width:264px}}",

			/* --- 3. 首屏 Hero Section 舞台化：居中叠放 + 菱形背光光轮 + 0.38 呼吸立绘 + Pop In/Wiggle 表情包 --- */
			"div:has(> span > [data-slot=\"conversation.hero.brand.mark\"]){",
			"position:relative;display:flex!important;flex-direction:column!important;align-items:center!important;gap:8px!important}",
			"span:has(> [data-slot=\"conversation.hero.brand.mark\"]),",
			"span:has(> [data-slot=\"conversation.hero.brand.mark\"]) + span{position:relative;z-index:2;display:inline-flex;align-items:center;justify-content:center}",
			"span:has(> [data-slot=\"conversation.hero.brand.mark\"]) + span > span:last-child:not(:first-child){display:none!important}",
			".nl-hero-channel-pill{display:inline-flex;align-items:center;gap:7px;padding:4px 13px;border-radius:9999px;corner-shape:round;",
			"background:color-mix(in srgb,var(--dsw-specific-input-major,var(--dsw-alias-bg-base)) 80%,transparent);",
			"border:1px solid color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 42%,transparent);",
			"box-shadow:0 4px 14px -4px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 26%,transparent);",
			"backdrop-filter:blur(12px);font-family:var(--ds-font-family-code,monospace);font-size:11px;font-weight:700;",
			"color:var(--dan-accent-text,var(--dsw-alias-link));letter-spacing:.05em;white-space:nowrap}",
			".nl-hero-channel-dot{width:7px;height:7px;border-radius:50%;corner-shape:round;flex:none;",
			"background:var(--dan-accent,var(--dsw-alias-brand-primary));",
			"box-shadow:0 0 8px var(--dan-accent,var(--dsw-alias-brand-primary))}",
			".nl-hero-stage-halo{position:absolute;left:50%;bottom:100%;margin-bottom:-24px;z-index:0;",
			"transform:translateX(-50%);width:260px;height:260px;border-radius:50%;corner-shape:round;pointer-events:none;",
			"background:radial-gradient(circle,color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 32%,transparent) 0%,",
			"color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 8%,transparent) 56%,transparent 75%)}",
			".nl-hero-stage-diamond{position:absolute;left:50%;bottom:100%;margin-bottom:20px;z-index:0;",
			"transform:translateX(-50%) rotate(45deg);width:162px;height:162px;border-radius:16px;pointer-events:none;",
			"border:1px solid color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 30%,transparent);",
			"box-shadow:inset 0 0 22px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 10%,transparent)}",
			".nl-hero-stage-diamond::after{content:'';position:absolute;inset:12px;border-radius:10px;",
			"border:1px dashed color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 24%,transparent)}",
			".nl-hero-portrait{position:absolute;left:50%;bottom:100%;margin-bottom:-18px;z-index:1;",
			"transform:translateX(-50%);width:206px;height:auto;max-height:292px;object-fit:contain;object-position:bottom;",
			"opacity:.38;pointer-events:none;user-select:none;",
			"animation:nl-hero-float 6s ease-in-out infinite;",
			"filter:drop-shadow(0 10px 24px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 30%,transparent))}",
			"body[data-ds-dark-theme] .nl-hero-portrait{opacity:.36}",
			"@keyframes nl-hero-float{0%,100%{transform:translate(-50%,0px)}50%{transform:translate(-50%,-6px)}}",
			".nl-hero-stamp{position:absolute;left:calc(50% + 66px);bottom:calc(100% + 162px);z-index:3;",
			"width:88px;height:88px;object-fit:contain;transform:rotate(4deg);",
			"pointer-events:auto;cursor:pointer;user-select:none;opacity:.96;",
			"animation:nl-hero-stamp-pop 420ms cubic-bezier(.34,1.56,.64,1) 1;",
			"transition:transform 200ms cubic-bezier(.34,1.56,.64,1),opacity 160ms ease;",
			"filter:drop-shadow(0 6px 14px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 38%,transparent))}",
			".nl-hero-stamp:hover{opacity:1;animation:nl-hero-stamp-wiggle 520ms cubic-bezier(.34,1.56,.64,1) 1}",
			".nl-hero-stamp:active{transform:rotate(4deg) scale(.92)}",
			"@keyframes nl-hero-stamp-pop{0%{opacity:0;transform:scale(.52) rotate(-10deg)}70%{opacity:1;transform:scale(1.08) rotate(3deg)}100%{opacity:.96;transform:scale(1) rotate(4deg)}}",
			"@keyframes nl-hero-stamp-wiggle{0%,100%{transform:rotate(4deg) scale(1.06)}25%{transform:rotate(-6deg) scale(1.1)}75%{transform:rotate(10deg) scale(1.1)}}",
			"@media (max-width:900px){.nl-hero-portrait,.nl-hero-stamp,.nl-hero-stage-halo,.nl-hero-stage-diamond{display:none}}",

			/* --- 4. 无障碍降级 --- */
			"@media (prefers-reduced-motion:reduce){",
			".nl-presence-dot,.nl-hero-portrait,.nl-hero-stamp,.nl-dock-popover{animation:none!important}",
			".nl-hero-stamp,.dan-card,.dan-card-portrait,.nl-dock-pill,.nl-dock-avatar-btn,.nl-dock-theme-btn,.nl-dock-char-btn{transition:opacity 150ms ease!important;transform:none!important}}",
		].join("");

		/* 行内运行指示器那几行文案是写死的，槽位里没有它们的位置。
		 * 只改 TextShimmer 内部的 _text_ 节点，保留 RunningWhaleTail（表情包容器）不动。 */
		function installRunningLabel() {
			function replaceText(raw) {
				if (!raw) return raw;
				if (raw.indexOf("深度求索中") !== -1) return raw.split("深度求索中").join("思考中");
				if (raw.indexOf("Deep Diving") !== -1) return raw.split("Deep Diving").join("Thinking");
				return raw;
			}

			function targets() {
				return document.querySelectorAll(
					"[data-chat-running] [class*='_runningText'] [class*='_text_']"
				);
			}

			function paint(node) {
				if (node.hasAttribute("data-shimmer-text")) {
					var attr = node.getAttribute("data-shimmer-text");
					var nextAttr = replaceText(attr);
					if (nextAttr !== attr) node.setAttribute("data-shimmer-text", nextAttr);
					return;
				}
				if (node.firstChild && node.firstChild.nodeType === 3) {
					var val = node.firstChild.nodeValue;
					var nextVal = replaceText(val);
					if (nextVal !== val) node.firstChild.nodeValue = nextVal;
				}
			}

			function repaint() {
				var list = targets();
				for (var i = 0; i < list.length; i++) paint(list[i]);
			}

			var observer = new MutationObserver(repaint);

			function scan() {
				var list = targets();
				for (var i = 0; i < list.length; i++) {
					observer.observe(list[i], {
						childList: true,
						subtree: true,
						characterData: true,
						attributes: true,
						attributeFilter: ["data-shimmer-text"],
					});
				}
				repaint();
			}

			scan();
			var rootObserver = new MutationObserver(scan);
			rootObserver.observe(document.documentElement, { childList: true, subtree: true });

			return function () {
				rootObserver.disconnect();
				observer.disconnect();
			};
		}

		/* ------------------------------------------------------------------
		 * 激活。
		 *
		 * 每个资源都用 ctx.effect 注册并返回清理函数——插件卸载、profile 补丁
		 * 变更、插槽收拢时，框架会把它们一并撤掉。
		 * ------------------------------------------------------------------ */

		/* 插槽遮蔽按优先级，**数字越小越优先渲染**（官方 types 原文：
		 * "Cell shadowing rank (ascending, default 0, lowest renders;
		 *  same key + same priority throws)"）。
		 *
		 * 所以这里要用一个比官方品牌插件（0）更低的数字来压过它。
		 *
		 * 取 -20 而不是更常见的 -10：同一个位置被两个插件以**相同优先级**
		 * 注册会直接抛错，把整个注册搞崩。留出空档，别人用 -10 也不会撞上。
		 * 这是「不会崩」和「会崩」的分界。 */
		var SHADOW = -20;

		/* 圆形头像（官方抠图预裁脸部特写）：品牌位首选素材。
		 * 加载失败时由 React 状态退回几何标记，不至于开天窗。 */
		var STAMPS = {
			kanade: ["stamp0010", "stamp0028", "stamp0190", "stamp0191", "stamp0192", "stamp0193"],
			mafuyu: ["stamp0029", "stamp0201", "stamp0202", "stamp0203", "stamp0204", "stamp0205"],
			ena:    ["stamp0030", "stamp0210", "stamp0211", "stamp0212", "stamp0213", "stamp0214"],
			mizuki: ["stamp0031", "stamp0221", "stamp0222", "stamp0223", "stamp0224", "stamp0225"],
		};
		var AVATARS = {
			kanade: "assets/characters/avatar-kanade.png",
			mafuyu: "assets/characters/avatar-mafuyu.png",
			ena:    "assets/characters/avatar-ena.png",
			mizuki: "assets/characters/avatar-mizuki.png",
		};
		/* 浅色模式用常服（no001），夜间模式用打歌服（no002）。 */
		var PORTRAITS = {
			kanade: { light: "assets/characters/res017_no001-normal.png", dark: "assets/characters/res017_no002-normal.png" },
			mafuyu: { light: "assets/characters/res018_no001-normal.png", dark: "assets/characters/res018_no002-normal.png" },
			ena:    { light: "assets/characters/res019_no001-normal.png", dark: "assets/characters/res019_no002-normal.png" },
			mizuki: { light: "assets/characters/res020_no001-normal.png", dark: "assets/characters/res020_no002-normal.png" },
		};

		function isDarkTheme() {
			try {
				return !!(typeof document !== "undefined" && document.body &&
					document.body.hasAttribute && document.body.hasAttribute("data-ds-dark-theme"));
			} catch (e) { return false; }
		}

		function useDarkTheme() {
			var pair = React.useState(isDarkTheme);
			var dark = pair[0], setDark = pair[1];
			React.useEffect(function () {
				setDark(isDarkTheme());
				if (typeof document === "undefined" || !document.body || typeof MutationObserver === "undefined") return undefined;
				var ob = new MutationObserver(function () { setDark(isDarkTheme()); });
				ob.observe(document.body, { attributes: true, attributeFilter: ["data-ds-dark-theme"] });
				return function () { ob.disconnect(); };
			}, []);
			return dark;
		}

		function avatarUrl(src) {
			return ROUTE_ASSET + "?path=" + encodeURIComponent(src);
		}

		function CharacterAvatar(props) {
			var size = (props && props.size) || 26;
			var withAccent = !!(props && props.withAccent);
			var showPresence = !!(props && props.showPresence);
			var squircle = !!(props && props.squircle);
			var state = useBrandState();
			var chars = useCharacters();
			var failedState = React.useState(null);
			var failedSrc = failedState[0], setFailedSrc = failedState[1];

			var character = state ? characterById(chars, state.character) : null;
			var rel = character && AVATARS[character.id];
			var src = rel ? avatarUrl(rel) : null;

			if (!src || failedSrc === src) {
				return h(Mark, {
					size: size,
					mark: character && character.mark,
					label: (character && character.name) || "brand mark",
					color: withAccent ? "var(--dan-accent, var(--dsw-alias-brand-primary))" : undefined,
				});
			}

			var img = h("img", {
				className: "nl-avatar" + (squircle ? " nl-brand-avatar-squircle" : ""),
				src: src,
				alt: (character && character.name) || "avatar",
				width: size,
				height: size,
				style: {
					width: size + "px",
					height: size + "px",
					borderRadius: squircle ? "9px" : "50%",
					objectFit: "cover",
					display: "block",
					border: withAccent
						? "1.5px solid var(--dan-accent, var(--dsw-alias-brand-primary))"
						: undefined,
				},
				onError: function () { setFailedSrc(src); },
			});

			if (!showPresence) return img;
			return h("span", { className: "nl-brand-avatar-wrap" },
				img,
				h("span", { className: "nl-presence-dot", "aria-hidden": "true" }),
			);
		}

		function CharacterName() {
			var state = useBrandState();
			var chars = useCharacters();
			var character = state ? characterById(chars, state.character) : null;
			var title = (character && character.wordmark) || (character && character.name) || "25時";
			var handle = character && character.handle;
			return h("span", { className: "dan-name-wrap" },
				h("span", { className: "dan-name" }, title),
				handle ? h("span", { className: "nl-handle-tag" }, "@" + handle) : null,
			);
		}

		/* 首屏表情包：每 STAMP_ROTATE_MS 自动换下一张；点一下立刻换。
		 * 切角色时从该角色的随机一张重新开始。减少动态偏好下不自动轮换。 */
		var STAMP_ROTATE_MS = 15000;

		function prefersReducedMotion() {
			try {
				return typeof window !== "undefined" && window.matchMedia &&
					window.matchMedia("(prefers-reduced-motion: reduce)").matches;
			} catch (e) { return false; }
		}

		function HeroBrandMark() {
			var state = useBrandState();
			var chars = useCharacters();
			var dark = useDarkTheme();
			var character = state ? characterById(chars, state.character) : null;
			var charId = character ? character.id : null;
			var stamps = (charId && STAMPS[charId]) || [];
			var n = stamps.length;

			var stampState = React.useState(function () {
				return { id: charId, index: n ? Math.floor(Math.random() * n) : 0 };
			});
			var stamp = stampState[0], setStamp = stampState[1];
			var index = stamp.id === charId ? stamp.index : 0;

			React.useEffect(function () {
				setStamp(function (prev) {
					if (prev.id === charId) return prev;
					return { id: charId, index: n ? Math.floor(Math.random() * n) : 0 };
				});
			}, [charId, n]);

			function next() {
				if (!n) return;
				setStamp(function (prev) {
					var cur = prev.id === charId ? prev.index : 0;
					return { id: charId, index: (cur + 1) % n };
				});
			}

			React.useEffect(function () {
				if (!n || prefersReducedMotion()) return undefined;
				var timer = setInterval(next, STAMP_ROTATE_MS);
				return function () { clearInterval(timer); };
			}, [charId, n]);

			var channelMeta = {
				kanade: "25:00 ▸ NIGHTCORD // K · CARNATION",
				mafuyu: "25:00 ▸ NIGHTCORD // YUKI · MARIONETTE",
				ena:    "25:00 ▸ NIGHTCORD // ENANAN · CANVAS",
				mizuki: "25:00 ▸ NIGHTCORD // AMIA · RIBBON",
			};
			var channelText = (charId && channelMeta[charId]) || "25:00 ▸ NIGHTCORD";

			var children = [
				h("span", { key: "nl-stage-halo", className: "nl-hero-stage-halo", "aria-hidden": "true" }),
				h("span", { key: "nl-stage-diamond", className: "nl-hero-stage-diamond", "aria-hidden": "true" }),
				h("span", { key: "nl-channel-pill", className: "nl-hero-channel-pill" },
					h("span", { className: "nl-hero-channel-dot", "aria-hidden": "true" }),
					channelText,
				),
			];

			var portraitSet = character && PORTRAITS[character.id];
			var portrait = portraitSet && (dark ? portraitSet.dark : portraitSet.light);
			if (portrait) {
				children.push(h("img", {
					key: "nl-portrait-" + character.id + "-" + (dark ? "dark" : "light"),
					className: "nl-hero-portrait",
					src: avatarUrl(portrait),
					alt: "",
					loading: "eager",
				}));
			}
			if (n) {
				var pick = stamps[index % n];
				children.push(h("img", {
					// key 随表情变：重新挂载以重放弹出动画
					key: "nl-stamp-" + charId + "-" + pick,
					className: "nl-hero-stamp",
					src: avatarUrl("assets/stamps/" + charId + "/" + pick + ".png"),
					alt: "",
					title: "点一下换一张表情",
					loading: "eager",
					draggable: false,
					onClick: function (e) {
						if (e && e.stopPropagation) e.stopPropagation();
						next();
					},
				}));
			}
			return h("div", { className: "nl-hero-wrap", style: { display: "inline-flex", alignItems: "center", justifyContent: "center" } }, children);
		}

		function apply(ctx) {
			/* 当前角色在内存里，供 DOM 改写器同步读取（它们的回调不是 React 渲染）。 */
			var current = { character: null, skin: null };
			var themeBridge = { current: null, listeners: new Set() };

			function syncRoot() {
				var state = stateCache.value;
				if (!state) return;
				var character = characterById(charsCache.value, state.character);
				current.character = character;
				current.skin = state.skin || null;
				paintRoot(character, current.skin);
			}

			/* 可选接入官方 ui-theme 服务，用于右上角实时切换亮/暗面 */
			ctx.inject(["theme"], function (scope) {
				themeBridge.current = scope.theme;
				themeBridge.listeners.forEach(function (fn) {
					try { fn(scope.theme); } catch (e) {}
				});
				return function () {
					if (themeBridge.current === scope.theme) themeBridge.current = null;
					themeBridge.listeners.forEach(function (fn) {
						try { fn(null); } catch (e) {}
					});
				};
			});

			function NightcordFloatingDock() {
				var state = useBrandState();
				var chars = useCharacters();
				var dark = useDarkTheme();
				var openState = React.useState(false);
				var open = openState[0], setOpen = openState[1];
				var busyState = React.useState("");
				var busy = busyState[0], setBusy = busyState[1];
				var failedState = React.useState({});
				var failed = failedState[0], setFailed = failedState[1];
				var svcState = React.useState(themeBridge.current);
				var themeSvc = svcState[0], setThemeSvc = svcState[1];
				var rootRef = React.useRef(null);

				React.useEffect(function () {
					themeBridge.listeners.add(setThemeSvc);
					setThemeSvc(themeBridge.current);
					return function () { themeBridge.listeners.delete(setThemeSvc); };
				}, []);

				React.useEffect(function () {
					if (!open || typeof document === "undefined") return undefined;
					function onPointerDown(e) {
						if (rootRef.current && e && e.target && !rootRef.current.contains(e.target)) {
							setOpen(false);
						}
					}
					function onKeyDown(e) {
						if (e && e.key === "Escape") setOpen(false);
					}
					document.addEventListener("mousedown", onPointerDown, true);
					document.addEventListener("keydown", onKeyDown, true);
					return function () {
						document.removeEventListener("mousedown", onPointerDown, true);
						document.removeEventListener("keydown", onKeyDown, true);
					};
				}, [open]);

				if (!chars || !chars.length) return null;
				var curChar = state ? characterById(chars, state.character) : chars[0];
				var curId = curChar ? curChar.id : null;
				var topLabels = {
					kanade: "奏 K",
					mafuyu: "真冬 Yuki",
					ena: "绘名 Ena",
					mizuki: "瑞希 Amia",
				};

				function pickChar(character) {
					if (busy || character.id === curId) return;
					setBusy(character.id);
					switchCharacterState(character).then(function () { setBusy(""); });
				}

				function pickTheme(mode) {
					if (themeSvc && typeof themeSvc.setTheme === "function") {
						themeSvc.setTheme(mode);
						return;
					}
					if (typeof document !== "undefined" && document.body) {
						if (mode === "dark") document.body.setAttribute("data-ds-dark-theme", "");
						else document.body.removeAttribute("data-ds-dark-theme");
					}
				}

				function renderMiniAvatar(character, cls, size) {
					var rel = character && AVATARS[character.id];
					if (rel && !failed[character.id]) {
						return h("img", {
							className: cls,
							src: avatarUrl(rel),
							alt: character.name,
							width: size,
							height: size,
							onError: function () {
								setFailed(function (prev) {
									var next = Object.assign({}, prev);
									next[character.id] = true;
									return next;
								});
							},
						});
					}
					return h(Mark, {
						size: Math.max(14, size - 6),
						mark: character && character.mark,
						label: (character && character.name) || "25时",
						color: character && character.accent,
					});
				}

				var themeTip = dark
					? "当前：夜面 (打歌服) · 点击切换苍白面 (常服)"
					: "当前：苍白面 (常服) · 点击切换夜面 (打歌服)";

				return h("div", {
					ref: rootRef,
					className: "nl-dock-root",
					role: "region",
					"aria-label": "25时角色与昼夜悬浮切换器",
				},
					open ? h("div", {
						className: "nl-dock-popover",
						role: "group",
						"aria-label": "切换 25时角色与明暗主题",
					},
						h("div", { className: "nl-dock-head" },
							h("span", { className: "nl-dock-title" },
								h("span", { className: "nl-dock-dot", "aria-hidden": "true" }),
								"25:00 // NIGHTCORD",
							),
							curChar && curChar.handle
								? h("span", { className: "nl-handle-tag" }, "@" + curChar.handle)
								: null,
						),
						h("div", { className: "nl-dock-char-grid", role: "group", "aria-label": "切换角色" },
							chars.map(function (c) {
								var active = curId === c.id;
								var label = topLabels[c.id] || (c.name + (c.handle ? " " + c.handle : ""));
								return h("button", {
									key: c.id,
									type: "button",
									className: "nl-dock-char-btn" + (active ? " is-active" : ""),
									disabled: !!busy,
									"aria-pressed": active ? "true" : "false",
									style: { "--nl-btn-accent": c.accent },
									onClick: function () { pickChar(c); },
								},
									renderMiniAvatar(c, "nl-dock-char-av", 22),
									h("span", { className: "nl-dock-char-name" }, label),
								);
							}),
						),
						h("div", { className: "nl-dock-theme-seg", role: "group", "aria-label": "切换亮暗主题" },
							h("button", {
								type: "button",
								className: "nl-dock-theme-seg-btn" + (!dark ? " is-active" : ""),
								"aria-pressed": !dark ? "true" : "false",
								onClick: function () { pickTheme("light"); },
							}, "☀ 苍白面 (常服)"),
							h("button", {
								type: "button",
								className: "nl-dock-theme-seg-btn" + (dark ? " is-active" : ""),
								"aria-pressed": dark ? "true" : "false",
								onClick: function () { pickTheme("dark"); },
							}, "🌙 夜面 (打歌服)"),
						),
					) : null,
					h("div", { className: "nl-dock-pill" },
						h("button", {
							type: "button",
							className: "nl-dock-avatar-btn" + (open ? " is-open" : ""),
							title: ((curChar && curChar.name) || "25时") + " · 点击展开角色与主题切换",
							"aria-label": "展开 25时角色与主题切换面板",
							"aria-expanded": open ? "true" : "false",
							"aria-haspopup": "true",
							onClick: function () { setOpen(function (v) { return !v; }); },
						}, renderMiniAvatar(curChar, "nl-dock-avatar-img", 28)),
						h("span", { className: "nl-dock-sep", "aria-hidden": "true" }),
						h("button", {
							type: "button",
							className: "nl-dock-theme-btn",
							title: themeTip,
							"aria-label": themeTip,
							onClick: function () { pickTheme(dark ? "light" : "dark"); },
						}, dark ? "🌙" : "☀"),
					),
				);
			}

			ctx.effect(function () {
				stateCache.listeners.add(syncRoot);
				charsCache.listeners.add(syncRoot);
				syncRoot();
				loadCharacters().then(function () {
					return loadState();
				});
				return function () {
					stateCache.listeners.delete(syncRoot);
					charsCache.listeners.delete(syncRoot);
				};
			}, "dsh-nightcode-brand:state");

			ctx.effect(function () {
				var el = document.createElement("style");
				el.setAttribute("data-nl", "dsh-nightcode-brand");
				el.textContent = CSS;
				document.head.appendChild(el);
				return function () { if (el.parentNode) el.parentNode.removeChild(el); };
			}, "dsh-nightcode-brand:styles");

			ctx.effect(function () {
				return installBrandText(function () { return current.character; });
			}, "dsh-nightcode-brand:text");

			ctx.effect(function () {
				return installFavicon(function () { return current.character; });
			}, "dsh-nightcode-brand:favicon");

			ctx.effect(installRunningLabel, "dsh-nightcode-brand:running-label");

			var slots = ctx.get("slots");
			if (slots === undefined) return;

			slots.inject("sidebar.brand.mark", function () {
				return slots.register(
					{ name: "sidebar.brand.mark", priority: SHADOW },
					function (props) {
						var sz = (props && props.size) || 24;
						return h(CharacterAvatar, {
							size: sz,
							withAccent: true,
							squircle: false,
							showPresence: sz >= 22,
						});
					},
				);
			});

			slots.inject("sidebar.brand.name", function () {
				return slots.register(
					{ name: "sidebar.brand.name", priority: SHADOW },
					function () { return h(CharacterName, null); },
				);
			});

			slots.inject("conversation.hero.brand.mark", function () {
				return slots.register(
					{ name: "conversation.hero.brand.mark", priority: SHADOW },
					function () { return h(HeroBrandMark, null); },
				);
			});

			slots.inject("settings.section", function () {
				return slots.register(
					{ name: "settings.section", id: "nightcode-brand", order: 52, label: "25时、ナイトコードで" },
					BrandSection,
				);
			});

			/* 右下角极简悬浮徽章（当前角色小头像 + 昼夜一键切换），点击头像向上弹开完整面板 */
			slots.inject("shell.overlay", function () {
				try {
					return slots.register(
						{ name: "shell.overlay", id: "nightcode-quick-dock", order: -20 },
						function () { return h(NightcordFloatingDock, null); },
					);
				} catch (e) {
					return function () {};
				}
			});
		}

		exports.name = "dsh-nightcode-brand";
		exports.inject = ["slots"];
		exports.apply = apply;
		return module.exports;
	},
});
