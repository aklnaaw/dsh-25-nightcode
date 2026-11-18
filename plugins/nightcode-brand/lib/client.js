window.__ModuleLoader__.load({
	id: "dsh-nightcode-brand",
	factory: (require) => {
		console.log("[nightcode-brand] client.js v0.2.0 已加载（占位+全局刷新方案）");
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

		/* 第 0 步永远是时段问候，也就是第一次打开看到的那句。 */
		function greetingLine(character) {
			var lines = character && Array.isArray(character.greetings) && character.greetings.length
				? character.greetings : [];
			var step = currentStep();
			var base = step === 0 || lines.length === 0
				? timeGreeting()
				: lines[(step - 1) % lines.length];
			/* 不再读「名字」偏好：那套身份编辑属于品牌插件的职责，这个仓库不重复它。
			 * 称呼直接用 characters.json 里的角色名。 */
			var name = (character && character.name) || "";
			return name ? base + "，" + name : base;
		}

		var HEADLINES = ["探索未至之境", "Into the Unknown"];
		var PRODUCT = "DeepSeek Harness";

		/* ------------------------------------------------------------------
		 * 改写两个槽位暴露不了的字符串：首屏标题与浏览器标签标题。
		 *
		 * 按已知原文**精确匹配**（绝不用子串），并留一份原文以便卸载时还原。
		 * 代价：官方哪天改了文案，替换会落空；此时标记与字标不受影响。
		 * ------------------------------------------------------------------ */
		function installBrandText(getCharacter) {
			var originals = [];

			function remember(node, text) {
				originals.push({ node: node, text: text });
			}

			function rewriteTitle() {
				var raw = document.title || "";
				if (raw.indexOf(PRODUCT) === -1) return;
				var next = raw.split(PRODUCT).join("DSH");
				if (next !== raw) document.title = next;
			}

			function findHeadline() {
				var nodes = document.querySelectorAll("h1, h2, [data-slot='conversation.hero.brand.mark'] + *");
				var found = [];
				for (var i = 0; i < nodes.length; i++) {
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

			var observer = null;
			var timer = null;

			function run() {
				rewriteTitle();
				rewriteHeadline();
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

		/* ------------------------------------------------------------------
		 * 设置页：一个角色一个小方块，点一下就整套切换。
		 *
		 * 「整套」= 角色（标记、字标、问候语、图标）+ 配套皮肤。角色和皮肤在同一次
		 * 提交里写，所以不会出现「牌子换了、配色没换」的中间态。
		 * 皮肤要刷新页面才生效（样式表在索引渲染时注入），所以切换后提示一次。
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
				var installed = skins.some(function (s) { return s.id === wantedSkin; });
				setBusy(character.id);
				fetchJson(ROUTE_STATE, {
					method: "POST",
					headers: { "content-type": "application/json" },
					body: JSON.stringify({ character: character.id, skin: wantedSkin }),
				}).then(function (data) {
					setBusy("");
					if (data === null) {
						setNote("切换失败：宿主半边没有响应。");
						return;
					}
					publishState({
						character: data.character,
						skin: data.skin || wantedSkin,
					});
					if (data.skinSwitched) {
						setNote("已切到「" + character.name + "」，皮肤也换成 " + wantedSkin +
							" 了。刷新页面后配色与图标一起生效。");
					} else {
						setNote("已切到「" + character.name + "」，但它的皮肤 " + wantedSkin +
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
								h("span", { className: "dan-card-en" }, character.nameEn),
								h("span", { className: "dan-card-tag" }, character.tagline),
							),
							active ? h("span", { className: "dan-card-badge" }, "当前") : null,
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
			".dan-page{padding:4px 0 8px}",
			".dan-page-lead{margin-bottom:14px;font-size:12px;color:var(--dsw-alias-label-secondary)}",
			".dan-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:10px}",
			".dan-card{display:flex;align-items:flex-start;gap:10px;position:relative;text-align:left;",
			"padding:12px;cursor:pointer;font:inherit;",
			"border:1px solid var(--dsw-alias-border-l1);border-radius:12px;",
			"background:var(--dsw-alias-bg-layer-1);color:var(--dsw-alias-label-primary);",
			"transition:border-color .13s ease,background-color .13s ease}",
			".dan-card:hover{background:var(--dsw-alias-interactive-bg-hover)}",
			".dan-card.is-active{border-color:var(--dan-card-accent,var(--dsw-alias-brand-primary))}",
			".dan-card:disabled{opacity:.6;cursor:progress}",
			".dan-card-mark{flex:0 0 auto;display:flex;align-items:center;justify-content:center;",
			"width:38px;height:38px;border-radius:10px;",
			"background:var(--dan-card-accent,var(--dsw-alias-brand-primary));",
			"color:var(--dsw-alias-label-primary-inverted)}",
			".dan-card-portrait{flex:none;width:56px;height:56px;border-radius:50%;object-fit:contain;",
			"border:2px solid var(--dan-card-accent,var(--dsw-alias-brand-primary));",
			"box-shadow:0 2px 8px color-mix(in srgb,var(--dan-card-accent) 30%,transparent);",
			"transition:transform .15s ease}",
			".dan-card:hover .dan-card-portrait{transform:translateY(-2px) scale(1.06)}",
			".nl-hero-portrait{position:absolute;left:100%;bottom:-40px;margin-left:12px;",
			"width:180px;height:auto;max-height:300px;object-fit:contain;object-position:bottom;",
			"opacity:.16;pointer-events:none;user-select:none;",
			"filter:drop-shadow(0 4px 16px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 30%,transparent));}",
			"@media (max-width:900px){.nl-hero-portrait{display:none}}",
			".nl-hero-stamp{position:absolute;left:100%;bottom:210px;margin-left:120px;",
			"width:88px;height:88px;object-fit:contain;transform:rotate(6deg);",
			"pointer-events:none;user-select:none;opacity:.9;",
			"filter:drop-shadow(0 3px 10px color-mix(in srgb,var(--dan-accent,var(--dsw-alias-brand-primary)) 35%,transparent));}",
			"@media (max-width:900px){.nl-hero-stamp{display:none}}",
			".dan-card-body{display:flex;flex-direction:column;gap:2px;min-width:0}",
			".dan-card-name{font-size:13px;font-weight:600}",
			".dan-card-en{font-size:11px;color:var(--dsw-alias-label-tertiary)}",
			".dan-card-tag{font-size:11px;color:var(--dsw-alias-label-secondary);margin-top:2px}",
			".dan-card-badge{position:absolute;top:8px;right:8px;font-size:10px;padding:1px 6px;",
			"border-radius:9999px;background:var(--dan-card-accent,var(--dsw-alias-brand-primary));",
			"color:var(--dsw-alias-label-primary-inverted)}",
			".dan-note{min-height:16px;margin-top:10px;font-size:12px;color:var(--dsw-alias-label-secondary)}",
			".dan-page-foot{margin-top:6px;font-size:11px;color:var(--dsw-alias-label-tertiary)}",
			".dan-legal{margin-top:12px;font-size:11px;line-height:1.6;color:var(--dsw-alias-label-tertiary)}",
		].join("");

		/* 行内运行指示器那几行文案是写死的，槽位里没有它们的位置。 */
		function installRunningLabel() {
			var ours = "深度求索中";
			var replacement = "思考中";
			var originals = [];
			var observer = null;

			function targets() {
				var out = [];
				var nodes = document.querySelectorAll("[data-chat-running]");
				for (var i = 0; i < nodes.length; i++) {
					var t = (nodes[i].textContent || "").trim();
					if (t === ours) out.push(nodes[i]);
				}
				return out;
			}

			function paint(node) {
				if (node.getAttribute("data-nl-running") !== null) return;
				originals.push({ node: node, text: node.textContent });
				node.setAttribute("data-nl-running", "1");
				node.textContent = replacement;
			}

			function repaint() {
				var list = targets();
				for (var i = 0; i < list.length; i++) paint(list[i]);
			}

			var timer = null;
			function schedule() {
				if (timer !== null) return;
				timer = setTimeout(function () { timer = null; repaint(); }, 120);
			}

			repaint();
			observer = new MutationObserver(schedule);
			observer.observe(document.documentElement, { childList: true, subtree: true, characterData: true });

			return function () {
				if (observer !== null) observer.disconnect();
				if (timer !== null) clearTimeout(timer);
				for (var i = originals.length - 1; i >= 0; i--) {
					try {
						if (originals[i].node.isConnected) originals[i].node.textContent = originals[i].text;
						originals[i].node.removeAttribute("data-nl-running");
					} catch (e) { /* 节点可能已经被换掉 */ }
				}
				originals = [];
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
		var PORTRAITS = {
			kanade: "assets/characters/res017_no002-normal.png",
			mafuyu: "assets/characters/res018_no002-normal.png",
			ena:    "assets/characters/res019_no002-normal.png",
			mizuki: "assets/characters/res020_no002-normal.png",
		};

		function avatarUrl(src) {
			return ROUTE_ASSET + "?path=" + encodeURIComponent(src);
		}

		function CharacterAvatar(props) {
			var size = (props && props.size) || 24;
			var withAccent = !!(props && props.withAccent);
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

			return h("img", {
				className: "nl-avatar",
				src: src,
				alt: (character && character.name) || "avatar",
				width: size,
				height: size,
				style: {
					width: size + "px",
					height: size + "px",
					borderRadius: "50%",
					objectFit: "cover",
					display: "block",
					border: withAccent
						? "1.5px solid var(--dan-accent, var(--dsw-alias-brand-primary))"
						: undefined,
				},
				onError: function () { setFailedSrc(src); },
			});
		}

		function CharacterName() {
			var state = useBrandState();
			var chars = useCharacters();
			var character = state ? characterById(chars, state.character) : null;
			return h("span", { className: "dan-name" },
				(character && character.wordmark) || (character && character.name) || "25時");
		}

		function HeroBrandMark() {
			var state = useBrandState();
			var chars = useCharacters();
			var character = state ? characterById(chars, state.character) : null;
			var stampRef = React.useRef(null);
			var children = [h(CharacterAvatar, { key: "nl-avatar", size: 32, withAccent: true })];

			var portrait = character && PORTRAITS[character.id];
			if (portrait) {
				children.push(h("img", {
					key: "nl-portrait",
					className: "nl-hero-portrait",
					src: avatarUrl(portrait),
					alt: "",
					loading: "eager",
				}));
				var stamps = STAMPS[character.id];
				if (stamps && stamps.length) {
					if (!stampRef.current || stampRef.current.id !== character.id) {
						stampRef.current = {
							id: character.id,
							pick: stamps[Math.floor(Math.random() * stamps.length)],
						};
					}
					children.push(h("img", {
						key: "nl-stamp",
						className: "nl-hero-stamp",
						src: avatarUrl("assets/stamps/" + character.id + "/" + stampRef.current.pick + ".png"),
						alt: "",
						loading: "eager",
					}));
				}
			}
			return h("div", { className: "nl-hero-wrap", style: { position: "relative" } }, children);
		}

		function apply(ctx) {
			/* 当前角色在内存里，供 DOM 改写器同步读取（它们的回调不是 React 渲染）。 */
			var current = { character: null, skin: null };

			function syncRoot() {
				var state = stateCache.value;
				if (!state) return;
				var character = characterById(charsCache.value, state.character);
				current.character = character;
				current.skin = state.skin || null;
				paintRoot(character, current.skin);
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
						return h(CharacterAvatar, { size: (props && props.size) || 24, withAccent: false });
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
					{ name: "settings.section", id: "nightcode-brand", order: 52, label: "25时角色" },
					BrandSection,
				);
			});
		}

		exports.name = "dsh-nightcode-brand";
		exports.inject = ["slots"];
		exports.apply = apply;
		return module.exports;
	},
});
