#!/usr/bin/env bash
# Start/stop the in-process PYRA Master + Dot service.
# Dot is not a separate process. It is served by Master at /dot/v1/*.
# Run this from a desktop terminal so WAYLAND_DISPLAY is inherited.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AGENT_OS="$ROOT/agent-os"
PY="$AGENT_OS/.venv/bin/python"
RUN="$ROOT/.run"
PIDFILE="$RUN/pyra-master.pid"
LOG="$RUN/pyra-master.log"
HOST="${PYRA_HOST:-127.0.0.1}"
PORT="${PYRA_PORT:-8765}"
BASE="http://${HOST}:${PORT}"

mkdir -p "$RUN"

health() {
  curl -sf --max-time 2 "$BASE/healthz" >/dev/null 2>&1 \
    && curl -sf --max-time 2 "$BASE/dot/v1/health" >/dev/null 2>&1
}

cmd="${1:-status}"
case "$cmd" in
  start)
    if health; then
      echo "PYRA Master+Dot already healthy at $BASE"
      exit 0
    fi
    if [[ ! -x "$PY" ]]; then
      echo "SERVICE_START_FAILED: missing $PY" >&2
      exit 1
    fi
    if [[ -z "${WAYLAND_DISPLAY:-}" && -z "${DISPLAY:-}" ]]; then
      echo "WARNING: no WAYLAND_DISPLAY or DISPLAY. Desktop launch will be unavailable." >&2
      echo "Start this script from the graphical session, not a bare SSH shell." >&2
    fi
    cd "$AGENT_OS"
    PYTHONPATH="$AGENT_OS" nohup "$PY" -m master.api >>"$LOG" 2>&1 &
    echo $! >"$PIDFILE"
    for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
      if health; then
        echo "PYRA Master+Dot ready at $BASE (pid $(cat "$PIDFILE"))"
        echo "session: WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-} DISPLAY=${DISPLAY:-} XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-}"
        exit 0
      fi
      if ! kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
        echo "SERVICE_START_FAILED: process exited. Last log lines:" >&2
        tail -n 40 "$LOG" >&2 || true
        exit 1
      fi
      sleep 0.5
    done
    echo "SERVICE_START_FAILED: health check timed out. See $LOG" >&2
    tail -n 40 "$LOG" >&2 || true
    exit 1
    ;;
  stop)
    if [[ -f "$PIDFILE" ]]; then
      kill "$(cat "$PIDFILE")" 2>/dev/null || true
      rm -f "$PIDFILE"
    fi
    # Also stop a Master that was started without the pidfile.
    if command -v fuser >/dev/null 2>&1; then
      fuser -k "${PORT}/tcp" >/dev/null 2>&1 || true
    fi
    for _ in 1 2 3 4 5 6 7 8 9 10; do
      if ! health; then
        echo "stopped"
        exit 0
      fi
      sleep 0.3
    done
    echo "stopped (health still responding)" >&2
    exit 1
    ;;
  status)
    if health; then
      echo "healthy $BASE"
      curl -sf --max-time 2 "$BASE/healthz"; echo
      curl -sf --max-time 2 "$BASE/dot/v1/health"; echo
      exit 0
    fi
    echo "SERVICE_UNAVAILABLE: Master+Dot not healthy at $BASE"
    exit 1
    ;;
  *)
    echo "usage: $0 {start|stop|status}" >&2
    exit 2
    ;;
esac
