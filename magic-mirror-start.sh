#!/usr/bin/env bash
# Local (non-Docker) development launcher. For production Raspberry Pi startup,
# Docker Compose and a systemd-managed Chromium kiosk will be configured later.
set -Eeuo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"
CHROMIUM="$(command -v chromium || command -v chromium-browser || true)"

if [[ ! -x "$PROJECT_DIR/.venv/bin/python" ]]; then
  echo "Python virtual environment not found. Create it with: python3 -m venv .venv" >&2
  exit 1
fi
if [[ -z "$CHROMIUM" ]]; then
  echo "Chromium was not found. Install Chromium or run the frontend manually." >&2
  exit 1
fi

cleanup() {
  [[ -n "${BACKEND_PID:-}" ]] && kill "$BACKEND_PID" 2>/dev/null || true
  [[ -n "${FRONTEND_PID:-}" ]] && kill "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

cd "$PROJECT_DIR"
"$PROJECT_DIR/.venv/bin/python" backend/main.py &
BACKEND_PID=$!
(cd "$PROJECT_DIR/frontend" && npm start) &
FRONTEND_PID=$!

printf 'Waiting for MagicMirror frontend'
for _ in $(seq 1 60); do
  if curl --silent --fail http://127.0.0.1:3000/ >/dev/null; then
    break
  fi
  printf '.'
  sleep 1
done
printf '\n'
if ! curl --silent --fail http://127.0.0.1:3000/ >/dev/null; then
  echo "Frontend did not become ready. Check the server logs." >&2
  exit 1
fi

"$CHROMIUM" --kiosk --noerrdialogs --disable-infobars http://127.0.0.1:3000/
