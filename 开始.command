#!/bin/bash
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
PORT="${PORT:-4190}"
URL="http://127.0.0.1:${PORT}/"
HEALTH="${URL}health"

if ! curl -fsS "$HEALTH" >/dev/null 2>&1; then
  nohup /usr/bin/python3 "$DIR/server.py" >/tmp/gpt-video-studio.log 2>&1 &
  for _ in $(seq 1 25); do
    if curl -fsS "$HEALTH" >/dev/null 2>&1; then
      break
    fi
    sleep 0.2
  done
fi

echo "正在打开 AI不难用 · 视频创作台：$URL"
open "$URL"
