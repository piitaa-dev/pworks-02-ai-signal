# P / WORKS 02 — Feu de Signalisation IA (`Crafted to Work.`)

Un feu de signalisation de bureau minimaliste imprimé en 3D (Bambu Lab P2S), pincé bord à bord (`0,0 mm`) sur le coin supérieur droit de votre écran, qui affiche en temps réel l'état de vos agents IA (**Claude Code**, **OpenAI Codex CLI** et **Google Antigravity**).

```text
  🔴 ROUGE   (respiration douce)  → Un agent réfléchit / exécute une tâche
  🟠 ORANGE  (pulsation douce)    → Un agent attend votre réponse / validation
  🟢 VERT    (fixe permanent)     → Tous vos agents sont disponibles
```

Priorité automatique multi-agents : **`ORANGE > ROUGE > VERT`**.

---

## Architecture en un coup d'œil

```text
[ Claude Code ] ──┐
[ Codex CLI   ] ──┼─► notify_state.py (< 15 ms) ─► [ pworks_bridge.py ] ─► USB-C Série (prioritaire)
[ Antigravity ] ──┘                                 (127.0.0.1:47821)    └─► Bluetooth BLE (secours)
                                                                                   │
                                                                                   ▼
                                                                      [ ESP32-C3 SuperMini ]
                                                                       GPIO4 ─ 330 Ω ─ 3× WS2812B
```

- **1 seul firmware** sur l'ESP32-C3 (`firmware/pworks02_signal/pworks02_signal.ino`) : vous ne reflashez jamais la carte.
- **1 pont universel macOS & Windows** (`bridge/pworks_bridge.py`) : connexion **Hybride Auto** (USB-C Série → Bluetooth BLE → mode Simulateur sans matériel).
- **3 adaptateurs prêts à l'emploi** (`adapters/claude-code`, `adapters/codex`, `adapters/antigravity`).

---

## Démarrage rapide (dès aujourd'hui, même avant la soudure !)

### 1. Tester en mode Simulateur (zéro installation)
Ouvrez un terminal dans ce dossier :
```bash
python3 bridge/pworks_bridge.py --simulate
```
Dans un second terminal, lancez la démonstration multi-agents :
```bash
python3 bridge/test_demo.py
```

### 2. Installer les bibliothèques pour le vrai boîtier (USB-C + Bluetooth)
```bash
python3 -m venv .venv
source .venv/bin/activate        # Sur Windows : .venv\Scripts\activate
pip install -r bridge/requirements.txt
python3 bridge/pworks_bridge.py  # Mode Hybride Auto (USB-C puis BLE)
```

### 3. Flasher l'ESP32-C3 SuperMini
1. Ouvrez `firmware/pworks02_signal/pworks02_signal.ino` dans **Arduino IDE**.
2. Installez la bibliothèque **Adafruit NeoPixel** (*Gestionnaire de bibliothèques*).
3. Choisissez la carte **ESP32C3 Dev Module** et activez **Tools → USB CDC On Boot: Enabled** *(indispensable pour l'USB-C Série !)*.
4. Cliquez sur **Téléverser**.

---

## Guides pédagogiques (débutant)
- [docs/01_COMPRENDRE_LA_TECHNO.md](docs/01_COMPRENDRE_LA_TECHNO.md) — Comprendre simplement l'ESP32-C3, les WS2812B, le BLE, l'USB Série, le pont HTTP et les Hooks.
- [docs/02_GUIDE_GIT_DEBUTANT.md](docs/02_GUIDE_GIT_DEBUTANT.md) — Comprendre Git et GitHub en 5 minutes + mémo des commandes essentielles.

---

## Structure du projet
- `design_v_vertical_monitor/` — CAO paramétrique Build123d (Rev 5) & STL prêts pour Bambu Studio.
- `firmware/pworks02_signal/` — Firmware Arduino C++ unique pour l'ESP32-C3 SuperMini.
- `bridge/` — Pont universel Python 3 (Hybride USB-C / BLE / Simulateur) + script de notification.
- `adapters/` — Fichiers de configuration pour **Claude Code**, **Codex** et **Antigravity**.
- `docs/` — Guides techniques et Git expliqués simplement.
