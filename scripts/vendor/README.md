# scripts/vendor/

皮肤中心契约实现的**本地副本**，供 `validate_skins.mjs` 使用。别手改。

| 文件 | 内容 |
| --- | --- |
| `css-contract.js` | 皮肤中心的作用域改写与令牌克隆逻辑 |
| `official-tokens.js` | 官方 `--dsw-*` 令牌名单快照 |

## 为什么需要有这么一份

皮肤最终是由**皮肤中心的清洗器**改写并注入页面的。任何与它不一致的行为都会表现为
「在别处好看、装上去页面完全没变」，所以校验必须跑真东西，不能自己写一套近似实现。

环境里未必装着皮肤中心（它是可选依赖），校验器不能假设 `require` 得到它，
所以把实现作为副本放在这里。这份副本已用真实皮肤做过逐字节回归。

`validate_skins.mjs` 在能找到真实皮肤中心时，会**自动**再跑一遍原生 transform 并逐字节比对
两个输出；找不到就只用这份副本，并在开头打印一行说明。

## 它们做什么

* **加作用域**：每条选择器改写到 `html[data-dsh-skin="<id>"]` 之下。缺属性改写后的
  选择器不匹配任何元素，缺改写光有属性也没用 —— 两半缺一不可。
* **亮色令牌落到 body**：官方把 `--dsw-alias-*` 声明在 `body` 上，`:root` 会输；
  清洗器把根级声明重置成 `initial` 再克隆到 `body`，这样皮肤自己的暗色块才能盖住它。
* **兜底派生**（`deriveFallbacks`）：只对 `contributes.stylesheet` 声明的那份跑，
  且效果有限（见 `scripts/README.md` 的说明）。

## 更新时机

皮肤中心升级、或官方 `--dsw-*` 面变动时，重新拷一份即可：

```sh
cp /path/to/dsh-client-ui-skin-center/lib/{css-safety,official-tokens}.js scripts/vendor/
```

（若环境里没装，先 `dsh plugin` 装回来再拷。）