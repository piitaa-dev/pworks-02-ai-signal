#!/bin/sh
# Wrapper Plug & Play pour OpenAI Codex CLI (macOS — zéro Python, zéro daemon !)
# Ajoutez dans ~/.zshrc :
#   alias codex='"/Users/pierre/Documents/Projets IA/feux de traffic pour claude/adapters/codex/codex_signal.sh"'

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SEND="$SCRIPT_DIR/../../plug_and_play/macos/pworks_send.sh"

"$SEND" --mode direct CODEX:RED
trap '"$SEND" --mode direct CODEX:GREEN' EXIT

command codex "$@"
