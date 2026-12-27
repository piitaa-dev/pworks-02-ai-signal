#!/usr/bin/env bash
# Wrapper léger pour OpenAI Codex CLI (macOS / Linux) :
# Passe automatiquement le feu au ROUGE pendant que Codex tourne,
# puis repasse au VERT dès que vous quittez ou qu'un tour se termine (via notify).
#
# Astuce : ajoutez dans ~/.zshrc :
#   alias codex='"/Users/pierre/Documents/Projets IA/feux de traffic pour claude/adapters/codex/codex_signal.sh"'

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
NOTIFY="$SCRIPT_DIR/../../bridge/notify_state.py"

python3 "$NOTIFY" --mode direct --agent codex --state RED
trap 'python3 "$NOTIFY" --mode direct --agent codex --state GREEN' EXIT

command codex "$@"
