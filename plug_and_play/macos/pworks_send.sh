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

# Extrait la valeur d'une clé JSON simple "key": "value" en pur POSIX sh (zéro fork)
# Cibler la clé exacte évite les faux positifs sur "input-messages" (Codex) ou le texte d'un prompt.
extract_json_str() {
  case "$1" in
    *\""$2"\"*)
      rest=${1#*\""$2"\"}
      rest=${rest#*:}
      rest=${rest#*\"}
      printf "%s" "${rest%%\"*}"
      ;;
  esac
}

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
      EV=$(extract_json_str "$PAYLOAD" "hook_event_name")
      NOTIF=$(extract_json_str "$PAYLOAD" "notification_type")
      case "$EV" in
        PermissionRequest)                          CMD="CLAUDE:ORANGE" ;;
        Notification)
          case "$NOTIF" in
            permission_prompt|elicitation_dialog)   CMD="CLAUDE:ORANGE" ;;
          esac
          ;;
        Stop|SessionEnd)                            CMD="CLAUDE:GREEN" ;;
        UserPromptSubmit|PreToolUse|PostToolUse)    CMD="CLAUDE:RED" ;;
      esac
    fi
    ;;
  antigravity)
    if [ -n "$ARG" ]; then
      CMD="AGY:$ARG"
      cat >/dev/null 2>&1
    else
      PAYLOAD=$(cat 2>/dev/null)
      EV=$(extract_json_str "$PAYLOAD" "hookEventName")
      case "$EV" in
        PreToolUse)
          case "$PAYLOAD" in
            *ask_question*|*ask_custom_permission*) CMD="AGY:ORANGE" ;;
          esac
          ;;
        PostToolUse)
          case "$PAYLOAD" in
            *ask_question*|*ask_custom_permission*) CMD="AGY:RED" ;;
          esac
          ;;
        SessionStart|Stop)                          CMD="AGY:GREEN" ;;
        PreInvocation)                              CMD="AGY:RED" ;;
      esac
    fi
    ;;
  codex)
    PAYLOAD="$ARG"
    [ -z "$PAYLOAD" ] && PAYLOAD=$(cat 2>/dev/null)
    EV_TYPE=$(extract_json_str "$PAYLOAD" "type" | tr '[:upper:]' '[:lower:]')
    case "$EV_TYPE" in
      *approval*|*permission*|*input*) CMD="CODEX:ORANGE" ;;
      *complete*|*done*|*stop*)        CMD="CODEX:GREEN" ;;
      *start*|*turn*)                  CMD="CODEX:RED" ;;
    esac
    ;;
esac

# 2. Recherche du port USB-C ESP32-C3 (avec cache rapide /tmp/pworks02_port)
find_espressif_port() {
  # Priorise un périphérique Espressif officiel (VID 0x303a = 12346) si ioreg le remonte
  if command -v ioreg >/dev/null 2>&1; then
    ESP_MODEM=$(ioreg -r -c IOUSBHostDevice -l 2>/dev/null | awk '
      /"idVendor" = 12346/ { esp = 1 }
      /"idVendor" =/ && !/"idVendor" = 12346/ { esp = 0 }
      esp && /"IOCalloutDevice" = "\/dev\/cu\.usbmodem/ {
        sub(/.*"IOCalloutDevice" = "/, ""); sub(/".*/, ""); print; exit
      }
    ')
    if [ -n "$ESP_MODEM" ] && [ -e "$ESP_MODEM" ]; then
      printf "%s" "$ESP_MODEM"
      return 0
    fi
  fi

  # Repli : premier /dev/cu.usbmodem* présent
  for dev in /dev/cu.usbmodem*; do
    if [ -e "$dev" ]; then
      printf "%s" "$dev"
      return 0
    fi
  done
}

send_usb() {
  [ -z "$1" ] && return 0
  CACHE="/tmp/pworks02_port"
  PORT=""

  # Utilise le port mis en cache s'il existe encore
  if [ -f "$CACHE" ]; then
    CAND=$(cat "$CACHE" 2>/dev/null)
    [ -e "$CAND" ] && PORT="$CAND"
  fi

  if [ -z "$PORT" ]; then
    PORT=$(find_espressif_port)
    [ -n "$PORT" ] && printf "%s" "$PORT" > "$CACHE" 2>/dev/null
  fi

  # Ouvre le port UNE SEULE FOIS sur FD 3 pour conserver -hupcl (évite tout reset DTR/RTS de l'ESP32-C3)
  # et détache stdout/stderr pour ne jamais bloquer le runner de hook.
  if [ -n "$PORT" ] && [ -w "$PORT" ]; then
    (
      exec 3<>"$PORT" || exit 0
      stty 115200 cs8 -cstopb -parenb -hupcl raw <&3 2>/dev/null
      printf "%s\n" "$1" >&3 2>/dev/null
    ) >/dev/null 2>&1 &
  fi
}

send_usb "$CMD"

# Contrat strict Antigravity : toujours renvoyer "{}" sur stdout
if [ "$MODE" = "antigravity" ]; then
  printf '{}\n'
fi

exit 0
