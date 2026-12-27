#!/usr/bin/env python3
"""
==============================================================================
 P / WORKS 02 — Micro-script de notification pour Hooks (< 15 ms, zéro dépendance)
==============================================================================
Ce script ultra-léger est appelé automatiquement par :
  - Claude Code      (--mode claude)
  - OpenAI Codex CLI (--mode codex)
  - Antigravity      (--mode antigravity)
  - Ou manuellement  (--agent mon_outil --state red|orange|green|demo|off)

Sécurité "fail-open" :
  Si pworks_bridge.py n'est pas lancé, ce script échoue silencieusement en
  quelques millisecondes (code retour 0) pour NE JAMAIS bloquer tes agents IA.
==============================================================================
"""

import argparse
import json
import sys
import urllib.request

BRIDGE_URL = "http://127.0.0.1:47821/state"
TIMEOUT_S = 0.25  # 250 ms max : ne bloque jamais un outil IA


def post_state(agent: str, state: str) -> None:
    payload = json.dumps({"agent": agent, "state": state.upper()}).encode("utf-8")
    req = urllib.request.Request(
        BRIDGE_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S):
            pass
    except Exception:
        # Pont éteint ou occupé : on ignore silencieusement (fail-open)
        pass


def read_stdin_json() -> dict:
    if sys.stdin.isatty():
        return {}
    try:
        raw = sys.stdin.read().strip()
        return json.loads(raw) if raw else {}
    except Exception:
        return {}


def map_antigravity_event(data: dict) -> str | None:
    """Traduit les événements natifs de hooks.json Antigravity en RED / ORANGE / GREEN."""
    ev = data.get("hookEventName", "")
    tool_name = (data.get("toolCall") or {}).get("name", "")

    if ev in ("SessionStart", "Stop"):
        return "GREEN"
    if ev == "PreToolUse" and tool_name in ("ask_question", "ask_custom_permission"):
        return "ORANGE"
    if ev == "PostToolUse" and tool_name in ("ask_question", "ask_custom_permission"):
        return "RED"
    if ev == "PreInvocation":
        return "RED"
    return None


def map_claude_event(data: dict) -> str | None:
    """Traduit les événements officiels de ~/.claude/settings.json en RED / ORANGE / GREEN."""
    ev = data.get("hook_event_name", "")
    notif_type = data.get("notification_type", "")

    if ev in ("UserPromptSubmit", "PreToolUse", "PostToolUse"):
        return "RED"
    if ev == "PermissionRequest":
        return "ORANGE"
    if ev == "Notification" and notif_type in ("permission_prompt", "elicitation_dialog"):
        return "ORANGE"
    if ev in ("Stop", "SessionEnd"):
        return "GREEN"
    return None


def map_codex_event(argv_extra: list[str], data: dict) -> str | None:
    """Traduit le payload JSON passé par Codex CLI (notify hook)."""
    payload = data
    if not payload and argv_extra:
        try:
            payload = json.loads(argv_extra[0])
        except Exception:
            payload = {}

    ev_type = str(payload.get("type", "")).lower()
    if "approval" in ev_type or "input" in ev_type or "permission" in ev_type:
        return "ORANGE"
    if "complete" in ev_type or "done" in ev_type or "stop" in ev_type:
        return "GREEN"
    if "start" in ev_type or "turn" in ev_type:
        return "RED"
    return None


def main():
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--mode", choices=["direct", "antigravity", "claude", "codex"], default="direct")
    parser.add_argument("--agent", default="manual")
    parser.add_argument("--state", default="")
    args, extra = parser.parse_known_args()

    if args.mode == "direct":
        if args.state:
            post_state(args.agent, args.state)
        return

    data = read_stdin_json()

    if args.mode == "antigravity":
        state = args.state or map_antigravity_event(data)
        if state:
            post_state("antigravity", state)
        # IMPORTANT : Antigravity attend un objet JSON strict sur stdout (protojson)
        print("{}")
        return

    if args.mode == "claude":
        state = args.state or map_claude_event(data)
        if state:
            post_state("claude", state)
        return

    if args.mode == "codex":
        state = args.state or map_codex_event(extra, data)
        if state:
            post_state("codex", state)
        return


if __name__ == "__main__":
    main()
