#!/bin/bash

BOT_PID=""

# -----------------------------
# CLEAN EXIT HANDLER
# -----------------------------
cleanup() {
    echo ""
    echo "Caught Ctrl+C — stopping bot safely..."

    if [ -n "$BOT_PID" ] && kill -0 "$BOT_PID" 2>/dev/null; then
        echo "Sending SIGTERM to bot (PID $BOT_PID)..."
        kill "$BOT_PID"

        # wait up to ~2 seconds for graceful shutdown
        for i in {1..10}; do
            if ! kill -0 "$BOT_PID" 2>/dev/null; then
                break
            fi
            sleep 0.2
        done

        # if still running → force kill
        if kill -0 "$BOT_PID" 2>/dev/null; then
            echo "Bot did not stop — forcing kill (SIGKILL)..."
            kill -9 "$BOT_PID" 2>/dev/null
        fi
    fi

    echo "Exiting script."
    exit 0
}

# trap Ctrl+C (SIGINT)
trap cleanup SIGINT

# -----------------------------
# MAIN LOOP
# -----------------------------
while true; do
    echo "Starting bot..."

    python3 chrome_bot-0.02.py &
    BOT_PID=$!

    # Random runtime ~8 minutes (center-weighted)
    SLEEP_TIME=$(( (RANDOM % 30 + RANDOM % 30) + 250 ))
    echo "Running for $SLEEP_TIME seconds (~8 min)"

    sleep $SLEEP_TIME

    echo "Stopping bot..."

    kill "$BOT_PID"

    # wait up to ~2 seconds
    for i in {1..10}; do
        if ! kill -0 "$BOT_PID" 2>/dev/null; then
            break
        fi
        sleep 0.2
    done

    # force kill if needed
    if kill -0 "$BOT_PID" 2>/dev/null; then
        echo "Force killing bot..."
        kill -9 "$BOT_PID" 2>/dev/null
    fi

    # Small random pause (0.5–2 sec)
    PAUSE=$(awk -v min=0.5 -v max=2 'BEGIN{srand(); print min+rand()*(max-min)}')
    echo "Restarting in $PAUSE seconds..."
    sleep $PAUSE
done
