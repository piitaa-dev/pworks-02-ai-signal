#!/usr/bin/env python3
"""
Script de démonstration & test automatisé du pont P / WORKS 02.
Teste la priorité multi-agents (ORANGE > ROUGE > VERT) sur Claude, Codex et Antigravity.

Usage :
  Terminal 1 : python3 bridge/pworks_bridge.py --simulate
  Terminal 2 : python3 bridge/test_demo.py
"""

import json
import time
import urllib.request

BASE = "http://127.0.0.1:47821"


def send(agent: str, state: str, label: str, pause: float = 1.8):
    req = urllib.request.Request(
        f"{BASE}/state",
        data=json.dumps({"agent": agent, "state": state}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=2.0) as resp:
        res = json.loads(resp.read().decode())
    print(f"  [{agent:11s} -> {state:6s}]  Feu résultant = {res['resolved']:6s}  | {label}")
    time.sleep(pause)


def main():
    print("=== Test scénario multi-agents P / WORKS 02 ===")
    send("claude",      "RED",    "Claude commence à réfléchir -> Feu ROUGE")
    send("antigravity", "ORANGE", "Antigravity pose une question -> ORANGE passe devant ROUGE !")
    send("antigravity", "RED",    "Tu as répondu à Antigravity -> Les deux travaillent -> ROUGE")
    send("claude",      "GREEN",  "Claude a fini, mais Antigravity travaille encore -> reste ROUGE")
    send("codex",       "ORANGE", "Codex demande une validation -> ORANGE reprend la priorité !")
    send("codex",       "GREEN",  "Codex validé & terminé, Antigravity travaille -> ROUGE")
    send("antigravity", "GREEN",  "Tout le monde a fini -> Feu VERT disponible !")
    print("=== Scénario terminé avec succès ===")


if __name__ == "__main__":
    main()
