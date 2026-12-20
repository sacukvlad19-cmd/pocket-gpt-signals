#!/bin/sh

python -u bot.py &
BOT_PID=$!

gunicorn --bind "0.0.0.0:${PORT:-10000}" server:app &
WEB_PID=$!

trap 'kill "$BOT_PID" "$WEB_PID" 2>/dev/null' INT TERM EXIT

while kill -0 "$BOT_PID" 2>/dev/null && kill -0 "$WEB_PID" 2>/dev/null; do
    sleep 2
done

echo "Один із процесів зупинився." >&2
exit 1
