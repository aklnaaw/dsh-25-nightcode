#!/usr/bin/env bash
# 用 headless Chrome 截图 scripts/render/out/*/{light,dark}.html
set -euo pipefail
cd "$(dirname "$0")"
CHROME="${CHROME:-/opt/google/chrome/chrome}"
PROFILE="${PWD}/.chrome-profile"
mkdir -p "$PROFILE"
for ch in kanade mafuyu ena mizuki; do
  for theme in light dark; do
    "$CHROME" --headless=new --disable-gpu --hide-scrollbars --no-sandbox \
      --user-data-dir="$PROFILE" \
      --force-device-scale-factor=1 --window-size=1440,900 \
      --virtual-time-budget=9000 \
      --screenshot="out/$ch/$theme.png" \
      "file://$(pwd)/out/$ch/$theme.html" >/dev/null 2>&1
    echo "shot: $ch/$theme.png"
  done
done
