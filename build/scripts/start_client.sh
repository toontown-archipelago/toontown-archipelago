#!/usr/bin/env bash
if [ ! -t 0 ] && [ -z $SCRIPT_RELAUNCHED ]; then
    export SCRIPT_RELAUNCHED=1
    script_path="$(realpath "$0")"
    if command -v xdg-terminal-exec >/dev/null 2>&1; then
        xdg-terminal-exec "$(realpath "$0")" "$@" &
        exit 0
    else
        echo "Launched without a proper terminal, with no found default. Install xdg-terminal-exec otherwise launch through a terminal directly to set username or server ip during launch." >&2
    fi
elif [ ! -t 0 ] && [ -n $SCRIPT_RELAUNCHED ]; then
    echo "Relaunched script with a terminal emulator directly, appears to not be a terminal still. Setting username and server ip might be unavailable." >&2
fi

cd "$(dirname "$0")"

export SERVICE_TO_RUN=CLIENT
cd game

# Ensure the executable directory is in LD_LIBRARY_PATH so dynamic plugins (.so) load correctly
export LD_LIBRARY_PATH="$(pwd):${LD_LIBRARY_PATH:-}"

echo "Enter your name (default: player): "
read -r loginToken
export TTOFF_LOGIN_TOKEN=${loginToken:="player1"}

echo "Server IP (default: 127.0.0.1): "
read -r gameServer
export TTOFF_GAME_SERVER=${gameServer:="127.0.0.1"}

# Launch the Linux client executable
./launch
sleep 2
