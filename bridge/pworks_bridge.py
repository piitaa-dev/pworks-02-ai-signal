#!/usr/bin/env python3
"""
==============================================================================
 P / WORKS 02 — Pont Universel Multi-Agents (macOS & Windows)
 "Crafted to Work."
==============================================================================

Rôle de ce programme :
  1. Il tourne discrètement sur ton Mac ou ton Dell Pro Windows et écoute les
     notifications de tes 3 agents IA (Claude Code, Codex, Antigravity) via un
     mini-serveur local ultra-rapide (http://127.0.0.1:47821).
  2. Il arbitre la couleur affichée selon la priorité intelligente :
       ORANGE (attente réponse) > ROUGE (réflexion) > VERT (disponible)
  3. Il envoie l'ordre au boîtier P / WORKS 02 en mode Hybride Auto :
       - Priorité 1 : USB-C Série (auto-détecté via PING -> PONG PWORKS-02)
       - Priorité 2 : Bluetooth BLE (appareil "PWORKS-02")
       - Mode --simulate : Affiche le feu dans ton terminal sans matériel !

Exemples de lancement :
  python3 bridge/pworks_bridge.py --simulate   # Tester aujourd'hui sans carte
  python3 bridge/pworks_bridge.py              # Mode Hybride Auto (USB + BLE)
  python3 bridge/pworks_bridge.py --ble        # Forcer Bluetooth BLE uniquement
==============================================================================
"""

import argparse
import asyncio
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# --- Paramètres réseau & Bluetooth (identiques au firmware .ino) ---
HOST = "127.0.0.1"
PORT = 47821
BLE_DEVICE_NAME = "PWORKS-02"
BLE_CHAR_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8"

# Priorité des états (plus le chiffre est grand, plus il est prioritaire)
STATE_PRIORITY = {
    "GREEN": 1,
    "RED": 2,
    "ORANGE": 3,
}
VALID_STATES = {"GREEN", "RED", "ORANGE", "DEMO", "OFF"}

# Si un agent reste bloqué sur RED ou ORANGE plus de 10 min (ex. terminal fermé brutalement),
# il repasse automatiquement à GREEN pour ne pas laisser le feu bloqué.
AGENT_TIMEOUT_SECONDS = 600


# ==============================================================================
# 1. CERVEAU D'ARBITRAGE MULTI-AGENTS (Priorité ORANGE > ROUGE > VERT)
# ==============================================================================
class TrafficStateEngine:
    def __init__(self, timeout_s: int = AGENT_TIMEOUT_SECONDS):
        self._lock = threading.Lock()
        # Dictionnaire : { "claude": ("RED", timestamp), "antigravity": ("GREEN", timestamp) }
        self.agents: dict[str, tuple[str, float]] = {}
        self.manual_override: str | None = None  # Pour DEMO ou OFF manuels
        self.timeout_s = timeout_s
        self.last_resolved = "GREEN"
        self.brightness = 90
        self.transport_label = "Initialisation..."

    def update_agent(self, agent: str, state: str) -> tuple[str, bool]:
        """Met à jour l'état d'un agent et retourne (état_final, a_changé)."""
        state = state.upper().strip()
        agent = agent.lower().strip() or "default"
        now = time.time()

        with self._lock:
            if state in ("DEMO", "OFF"):
                self.manual_override = state
            else:
                self.manual_override = None
                if state in STATE_PRIORITY:
                    self.agents[agent] = (state, now)

            resolved = self._resolve_locked(now)
            changed = (resolved != self.last_resolved)
            self.last_resolved = resolved
            return resolved, changed

    def check_timeouts(self) -> tuple[str, bool]:
        """Repasse en GREEN tout agent silencieux depuis plus de timeout_s."""
        now = time.time()
        with self._lock:
            expired = [
                a for a, (st, ts) in self.agents.items()
                if st in ("RED", "ORANGE") and (now - ts) > self.timeout_s
            ]
            for a in expired:
                self.agents[a] = ("GREEN", now)
            resolved = self._resolve_locked(now)
            changed = (resolved != self.last_resolved)
            self.last_resolved = resolved
            return resolved, changed

    def _resolve_locked(self, now: float) -> str:
        if self.manual_override:
            return self.manual_override
        if not self.agents:
            return "GREEN"
        # Choisit l'état ayant la priorité la plus élevée : ORANGE (3) > RED (2) > GREEN (1)
        best = "GREEN"
        for st, _ in self.agents.values():
            if STATE_PRIORITY.get(st, 0) > STATE_PRIORITY.get(best, 0):
                best = st
        return best

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "resolved": self.last_resolved,
                "manual_override": self.manual_override,
                "brightness": self.brightness,
                "transport": self.transport_label,
                "agents": {k: v[0] for k, v in self.agents.items()},
            }


# ==============================================================================
# 2. AFFICHAGE VISUEL DANS LE TERMINAL (Tableau de bord + Simulateur)
# ==============================================================================
def render_terminal_dashboard(engine: TrafficStateEngine, clear: bool = True):
    snap = engine.snapshot()
    st = snap["resolved"]

    r_dot = "🔴" if st in ("RED", "DEMO") else "⚫"
    o_dot = "🟠" if st in ("ORANGE", "DEMO") else "⚫"
    g_dot = "🟢" if st in ("GREEN", "DEMO") else "⚫"

    labels = {
        "RED":    "ROUGE  — Un agent réfléchit / travaille",
        "ORANGE": "ORANGE — Validation / réponse attendue !",
        "GREEN":  "VERT   — Tous les agents sont disponibles",
        "DEMO":   "DÉMO   — Défilement automatique 3 états",
        "OFF":    "ÉTEINT — Extinction manuelle",
    }

    if clear and sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")

    print("╔══════════════════════════════════════════════════════╗")
    print("║        P / WORKS 02  —  Crafted to Work.            ║")
    print("╠══════════════════════════════════════════════════════╣")
    print(f"║  Connexion  : {snap['transport']:<38} ║")
    print(f"║  Serveur    : http://{HOST}:{PORT:<24} ║")
    print("╠══════════════════════════════════════════════════════╣")
    print(f"║        ┌─────┐                                       ║")
    print(f"║        │ {r_dot}  │   État actif : {st:<22} ║")
    print(f"║        │ {o_dot}  │   {labels.get(st, ''):<36} ║")
    print(f"║        │ {g_dot}  │   Luminosité : {snap['brightness']:>3}/255                ║")
    print(f"║        └─────┘                                       ║")
    print("╠══════════════════════════════════════════════════════╣")
    print("║  Agents connectés (Priorité : ORANGE > RED > GREEN)  ║")
    if not snap["agents"]:
        print("║    (en attente d'un premier signal d'agent...)       ║")
    else:
        for name, ast in sorted(snap["agents"].items()):
            icon = {"RED": "🔴", "ORANGE": "🟠", "GREEN": "🟢"}.get(ast, "⚪")
            print(f"║    {icon} {name:<14} : {ast:<30} ║")
    print("╚══════════════════════════════════════════════════════╝")
    print("  Ctrl+C pour quitter.")
    sys.stdout.flush()


# ==============================================================================
# 3. TRANSPORTS MATÉRIELS : USB-C SÉRIE + BLUETOOTH BLE (Hybride Auto)
# ==============================================================================
class HybridHardwareTransport:
    """Envoie les commandes texte à l'ESP32 via USB-C Série, BLE, ou Simulateur."""

    def __init__(self, mode: str, engine: TrafficStateEngine):
        self.mode = mode  # "auto", "serial", "ble", "simulate"
        self.engine = engine
        self.serial_conn = None
        self.ble_client = None
        self.ble_loop = None
        self._cmd_lock = threading.Lock()

        # Importation optionnelle pour permettre --simulate sans rien installer
        try:
            import serial
            import serial.tools.list_ports
            self._serial_mod = serial
            self._list_ports = serial.tools.list_ports
        except ImportError:
            self._serial_mod = None
            self._list_ports = None

        try:
            import bleak
            self._bleak = bleak
        except ImportError:
            self._bleak = None

    def connect(self):
        if self.mode == "simulate":
            self.engine.transport_label = "SIMULATEUR (sans carte ESP32)"
            return

        if self.mode in ("auto", "serial"):
            if self._try_connect_serial():
                return

        if self.mode in ("auto", "ble"):
            if self._try_connect_ble():
                return

        # Repli propre en simulateur si la carte n'est pas encore branchée
        self.engine.transport_label = "SIMULATEUR (boîtier non détecté)"

    def _try_connect_serial(self) -> bool:
        if not self._serial_mod:
            return False
        ports = list(self._list_ports.comports())
        for p in ports:
            # Filtre rapide sur les ports USB courants macOS / Windows / Linux
            desc = f"{p.device} {p.description}".lower()
            if not any(k in desc for k in ("usb", "acm", "com", "esp", "serial", "jtag")):
                continue
            try:
                ser = self._serial_mod.Serial(p.device, 115200, timeout=0.6)
                time.sleep(0.15)
                ser.reset_input_buffer()
                ser.write(b"PING\n")
                resp = ser.readline().decode("utf-8", errors="ignore").strip()
                if "PONG PWORKS-02" in resp:
                    self.serial_conn = ser
                    self.engine.transport_label = f"USB-C Série ({p.device})"
                    return True
                ser.close()
            except Exception:
                continue
        return False

    def _try_connect_ble(self) -> bool:
        if not self._bleak:
            return False
        # Lance une boucle asyncio dédiée pour maintenir la connexion BLE ouverte
        ready = threading.Event()
        result = {"ok": False}

        def ble_worker():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            self.ble_loop = loop
            ok = loop.run_until_complete(self._ble_connect_async())
            result["ok"] = ok
            ready.set()
            if ok:
                loop.run_forever()

        t = threading.Thread(target=ble_worker, daemon=True)
        t.start()
        ready.wait(timeout=10.0)
        return result["ok"]

    async def _ble_connect_async(self) -> bool:
        device = await self._bleak.BleakScanner.find_device_by_name(BLE_DEVICE_NAME, timeout=6.0)
        if not device:
            return False
        client = self._bleak.BleakClient(device)
        await client.connect()
        if client.is_connected:
            self.ble_client = client
            self.engine.transport_label = f"Bluetooth BLE ({BLE_DEVICE_NAME})"
            return True
        return False

    def send_command(self, cmd: str):
        """Envoie la commande (ex: 'RED', 'BRIGHT:90') sur le canal actif."""
        with self._cmd_lock:
            # 1. USB-C Série
            if self.serial_conn is not None:
                try:
                    self.serial_conn.write(f"{cmd}\n".encode("utf-8"))
                    return
                except Exception:
                    try:
                        self.serial_conn.close()
                    except Exception:
                        pass
                    self.serial_conn = None
                    self.engine.transport_label = "USB-C déconnecté — reconnexion..."
                    self.connect()

            # 2. Bluetooth BLE
            if self.ble_client is not None and self.ble_loop is not None:
                try:
                    fut = asyncio.run_coroutine_threadsafe(
                        self.ble_client.write_gatt_char(BLE_CHAR_UUID, cmd.encode("utf-8"), response=False),
                        self.ble_loop,
                    )
                    fut.result(timeout=2.0)
                    return
                except Exception:
                    self.ble_client = None
                    self.engine.transport_label = "BLE déconnecté — reconnexion..."
                    self.connect()


# ==============================================================================
# 4. MINI-SERVEUR HTTP LOCAL (reçoit les signaux des hooks en < 5 ms)
# ==============================================================================
def make_handler(engine: TrafficStateEngine, transport: HybridHardwareTransport, quiet: bool):
    class SignalHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            # Coupe les logs HTTP bruyants pour garder le tableau de bord propre
            return

        def _send_json(self, code: int, payload: dict):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/status":
                self._send_json(200, engine.snapshot())
            else:
                self._send_json(404, {"error": "not_found"})

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception:
                self._send_json(400, {"error": "invalid_json"})
                return

            if self.path == "/state":
                agent = str(data.get("agent", "default"))
                state = str(data.get("state", "GREEN")).upper()
                if state not in VALID_STATES:
                    self._send_json(400, {"error": f"invalid_state:{state}"})
                    return
                resolved, changed = engine.update_agent(agent, state)
                if changed:
                    transport.send_command(resolved)
                if not quiet:
                    render_terminal_dashboard(engine)
                self._send_json(200, {"ok": True, "resolved": resolved, "changed": changed})
                return

            if self.path == "/brightness":
                val = max(5, min(255, int(data.get("value", 90))))
                engine.brightness = val
                transport.send_command(f"BRIGHT:{val}")
                if not quiet:
                    render_terminal_dashboard(engine)
                self._send_json(200, {"ok": True, "brightness": val})
                return

            self._send_json(404, {"error": "not_found"})

    return SignalHandler


# ==============================================================================
# 5. POINT D'ENTRÉE PRINCIPAL
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(description="P / WORKS 02 — Pont universel Multi-Agents")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--simulate", action="store_true", help="Mode simulateur dans le terminal (sans carte)")
    group.add_argument("--serial", action="store_true", help="Forcer la connexion USB-C Série uniquement")
    group.add_argument("--ble", action="store_true", help="Forcer la connexion Bluetooth BLE uniquement")
    parser.add_argument("--port", type=int, default=PORT, help=f"Port HTTP local (défaut {PORT})")
    parser.add_argument("--quiet", action="store_true", help="Désactiver l'affichage tableau de bord")
    args = parser.parse_args()

    mode = "simulate" if args.simulate else ("serial" if args.serial else ("ble" if args.ble else "auto"))

    engine = TrafficStateEngine()
    transport = HybridHardwareTransport(mode=mode, engine=engine)
    transport.connect()
    transport.send_command("GREEN")

    # Tâche de fond qui vérifie le timeout de sécurité toutes les 15 secondes
    def watchdog():
        while True:
            time.sleep(15)
            resolved, changed = engine.check_timeouts()
            if changed:
                transport.send_command(resolved)
                if not args.quiet:
                    render_terminal_dashboard(engine)

    threading.Thread(target=watchdog, daemon=True).start()

    server = ThreadingHTTPServer((HOST, args.port), make_handler(engine, transport, args.quiet))
    if not args.quiet:
        render_terminal_dashboard(engine)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt propre du pont P / WORKS 02.")
        server.shutdown()


if __name__ == "__main__":
    main()
