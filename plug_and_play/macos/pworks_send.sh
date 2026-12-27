#!/bin/sh
# ==============================================================================
# P / WORKS 02 — Envoi Plug & Play USB-C pour macOS (ZÉRO Python, ZÉRO daemon !)
# ==============================================================================
# Écrit directement la commande (ex: "CLAUDE:RED\n", "AGY:ORANGE\n") sur le port
# USB-C Série natif de l'ESP32-C3 (/dev/cu.usbmodem*).
#
# Modes supportés :
#   pworks_send.sh --mode direct CLAUDE:RED
#   pworks_send.sh --mode claude RED
#   pworks_send.sh --mode antigravity          (lit le JSON stdin, répond "{}")
#   pworks_send.sh --mode codex '<json>'
#
# Sécurité fail-open : quitte toujours avec code 0 même si le feu est débranché.
# ==============================================================================

MODE="direct"
ARG=""
if [ "$1" = "--mode" ]; then
  MODE="$2"
  ARG="$3"
else
  ARG="$1"
fi

# 1. Traduction de l'événement en commande "AGENT:COLOR"
CMD=""
case "$MODE" in
  direct)
    CMD="$ARG"
    ;;
  claude)
    if [ -n "$ARG" ]; then
      CMD="CLAUDE:$ARG"
    else
      PAYLOAD=$(cat 2>/dev/null)
      case "$PAYLOAD" in
        *PermissionRequest*|*permission_prompt*|*elicitation_dialog*) CMD="CLAUDE:ORANGE" ;;
        *Stop*|*SessionEnd*)                                          CMD="CLAUDE:GREEN" ;;
        *UserPromptSubmit*|*PreToolUse*|*PostToolUse*)                CMD="CLAUDE:RED" ;;
      esac
    fi
    ;;
  antigravity)
    PAYLOAD=$(cat 2>/dev/null)
    case "$PAYLOAD" in
      *\"PreToolUse\"*ask_question*|*\"PreToolUse\"*ask_custom_permission*)   CMD="AGY:ORANGE" ;;
      *\"PostToolUse\"*ask_question*|*\"PostToolUse\"*ask_custom_permission*) CMD="AGY:RED" ;;
      *\"SessionStart\"*|*\"Stop\"*)                                          CMD="AGY:GREEN" ;;
      *\"PreInvocation\"*)                                                    CMD="AGY:RED" ;;
    esac
    ;;
  codex)
    PAYLOAD="$ARG"
    [ -z "$PAYLOAD" ] && PAYLOAD=$(cat 2>/dev/null)
    case "$PAYLOAD" in
      *approval*|*permission*|*input*) CMD="CODEX:ORANGE" ;;
      *complete*|*done*|*stop*)        CMD="CODEX:GREEN" ;;
      *start*|*turn*)                  CMD="CODEX:RED" ;;
    esac
    ;;
esac

# 2. Recherche du port USB-C ESP32-C3 (avec cache rapide /tmp/pworks02_port)
send_usb() {
  [ -z "$1" ] && return 0
  CACHE="/tmp/pworks02_port"
  PORT=""

  # Utilise le port mis en cache s'il existe encore
  if [ -f "$CACHE" ]; then
    CAND=$(cat "$CACHE" 2>/dev/null)
    [ -e "$CAND" ] && PORT="$CAND"
  fi

  # Sinon, détecte le premier port USB-C ESP32-C3 (/dev/cu.usbmodem*)
  if [ -z "$PORT" ]; then
    for dev in /dev/cu.usbmodem*; do
      if [ -e "$dev" ]; then
        PORT="$dev"
        printf "%s" "$PORT" > "$CACHE" 2>/dev/null
        break
      fi
    done
  fi

  # Envoi direct à 115200 bauds (sans bloquer si débranché)
  if [ -n "$PORT" ] && [ -w "$PORT" ]; then
    ( stty -f "$PORT" 115200 cs8 -cstopb -parenb -hupcl 2>/dev/null
      printf "%s\n" "$1" > "$PORT" 2>/dev/null ) &
  fi
}

send_usb "$CMD"

# Contrat strict Antigravity : toujours renvoyer "{}" sur stdout
if [ "$MODE" = "antigravity" ]; then
  printf '{}\n'
fi

exit 0
