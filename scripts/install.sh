#!/usr/bin/env bash
# 把皮肤拷进 $DSH_HOME/skins/。
#
# 契约：**只补缺，不覆盖**。
# 已经存在（你手改过、或是更新过的版本）的文件原样留着，所以重复跑是安全的。
# 想强制覆盖加 --force。
#
# 用法:
#   ./scripts/install.sh              # 四套全装
#   ./scripts/install.sh bocchi ryo   # 只装这两套
#   ./scripts/install.sh --force      # 覆盖已存在的文件
set -euo pipefail
cd "$(dirname "$0")/.."

DSH_HOME="${DSH_HOME:-$HOME/.dsh}"
SKINS_ROOT="$DSH_HOME/skins"

FORCE=0
WANT=()
for arg in "$@"; do
  case "$arg" in
    --force) FORCE=1 ;;
    -*) echo "未知参数: $arg" >&2; exit 2 ;;
    *) WANT+=("$arg") ;;
  esac
done

if [ ${#WANT[@]} -eq 0 ]; then
  WANT=(bocchi nijika ryo kita)
fi

mkdir -p "$SKINS_ROOT"
echo "目标: $SKINS_ROOT"

for id in "${WANT[@]}"; do
  src="skins/$id"
  if [ ! -f "$src/skin.json" ]; then
    echo "✗ 没找到皮肤目录: $src" >&2
    exit 1
  fi
  dst="$SKINS_ROOT/$id"
  mkdir -p "$dst"

  before=$(find "$dst" -type f | wc -l)
  if [ "$FORCE" = 1 ]; then
    cp -r "$src/." "$dst/"
  else
    # -n = no-clobber：只补缺，不动已存在的文件
    cp -rn "$src/." "$dst/"
  fi
  after=$(find "$dst" -type f | wc -l)
  total=$(find "$src" -type f | wc -l)
  echo "  $id  → $dst  源 $total 个文件（新增 $((after-before))，保留 $((total-(after-before)))）"
done

echo "完成。在 设置 → Claude-X（或 皮肤中心）里点中对应角色。"
echo "皮肤中心：切换即时生效；独立皮肤插件：刷新一下页面。"