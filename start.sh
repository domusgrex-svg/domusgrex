#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ -f /usr/local/lib/workshop-devguard.sh ]; then
    source /usr/local/lib/workshop-devguard.sh
    devguard_acquire "${APP_PORT:-3001}"
fi
if [ ! -d .venv ]; then
    uv sync --frozen
fi
if [ ! -f frontend/dist/index.html ]; then
    npm --prefix frontend ci --legacy-peer-deps
    npm --prefix frontend run build
fi
exec uv run uvicorn backend.app:app --host 0.0.0.0 --port "${APP_PORT:-3001}" --proxy-headers --forwarded-allow-ips '*'
