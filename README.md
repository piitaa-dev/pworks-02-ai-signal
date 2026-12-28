# P / WORKS 02 — Feu de Signalisation IA Plug & Play (`Crafted to Work.`)

Un feu de signalisation de bureau minimaliste imprimé en 3D (Bambu Lab P2S), pincé bord à bord (`0,0 mm`) sur le coin supérieur droit de votre écran, qui affiche en temps réel l'état de **Claude Code**, **OpenAI Codex CLI** et **Google Antigravity** — **sans aucun logiciel ni script à lancer en arrière-plan sur macOS ou Windows**.

```text
  🔴 ROUGE   (respiration douce)  → Un agent réfléchit / exécute une tâche
  🟠 ORANGE  (pulsation douce)    → Un agent attend votre réponse / validation
  🟢 VERT    (fixe permanent)     → Tous vos agents sont disponibles
```

Priorité multi-agents **embarquée directement dans l'ESP32-C3** : **`ORANGE > ROUGE > VERT`** (+ timeout sécurité 10 min).

---

## Architecture Plug & Play USB-C (Mode principal — Zéro daemon !)

```text
[ Claude Code ] ──┐
[ Codex CLI   ] ──┼─► plug_and_play/ (sh natif Mac ou PowerShell natif Win)
[ Antigravity ] ──┘            │  (Zéro Python, zéro installation, zéro processus en fond)
                               ▼
                 USB-C direct (PC ou hub USB de l'écran Dell Thunderbolt)
                               │
                               ▼
                  [ ESP32-C3 SuperMini ]
                   Arbitrage ORANGE > ROUGE > VERT embarqué
                   GPIO4 ─ 330 Ω ─ 3× WS2812B
```

- **Rien à lancer le matin :** branchez le câble USB-C du feu à l'arrière de votre écran Dell (relié en Thunderbolt au Dell Pro 16" ou au Mac) et il fonctionne immédiatement.
- **Zéro dépendance sur PC pro Windows :** `plug_and_play/windows/pworks_send.ps1` utilise uniquement PowerShell + `.NET` natifs de Windows (détection auto du port COM Espressif `VID_303A`).
- **Mode Simulateur & Bluetooth BLE conservés en bonus** dans `bridge/` si vous voulez tester sans carte (`python3 bridge/pworks_bridge.py --simulate`) ou piloter en sans-fil BLE plus tard.

---

## Installation rapide (3 étapes, 1 seule fois)

### 1. Flasher l'ESP32-C3 SuperMini
1. Ouvrez `firmware/pworks02_signal/pworks02_signal.ino` dans **Arduino IDE**.
2. Installez **Adafruit NeoPixel** (`version >= 1.12.3`, *Gestionnaire de bibliothèques*).
3. Sélectionnez **ESP32C3 Dev Module** et vérifiez ces deux options dans **Tools (Outils)** :
   - **USB CDC On Boot : `Enabled`** *(obligatoire pour le Plug & Play USB-C)*
   - **Partition Scheme : `Huge APP (3MB No OTA/1MB SPIFFS)`** *(obligatoire avec la pile BLE)*
4. Cliquez sur **Téléverser**, puis **fermez le Moniteur Série d'Arduino IDE** une fois le test terminé pour libérer le port USB-C aux hooks.

### 2. Activer les hooks de vos agents (copier-coller 1 fois)
- **Claude Code :** fusionnez `adapters/claude-code/settings_hooks.json` *(Mac)* ou `settings_hooks_windows.json` *(Windows)* dans `~/.claude/settings.json`.
- **Google Antigravity :** copiez `adapters/antigravity/hooks.json` *(Mac)* ou `hooks_windows.json` *(Windows)* dans `~/.gemini/config/hooks.json`.
- **OpenAI Codex CLI :** ajoutez la ligne de `adapters/codex/config_snippet.toml` dans `~/.codex/config.toml`.

### 3. Tester dès aujourd'hui avant la soudure (mode Simulateur)
```bash
# Terminal 1 : feu virtuel
python3 bridge/pworks_bridge.py --simulate
# Terminal 2 : scénario multi-agents
python3 bridge/test_demo.py
```

---

## Guides pédagogiques & assemblage (Rev 6)
- [docs/schema_soudage_pworks_02.png](docs/schema_soudage_pworks_02.png) — Schéma de câblage & guide de soudage pas à pas (ESP32-C3 SuperMini + 330 Ω + 3× WS2812B).
- [docs/emplacement_composants_pworks_02.png](docs/emplacement_composants_pworks_02.png) — Guide visuel 3D d'implantation interne Rev 6 (LEDs posées par l'arrière + coupe latérale + baie ESP32).
- [docs/01_COMPRENDRE_LA_TECHNO.md](docs/01_COMPRENDRE_LA_TECHNO.md) — Comprendre l'ESP32-C3, les WS2812B, l'USB-C Plug & Play, le BLE et les Hooks.
- [docs/02_GUIDE_GIT_DEBUTANT.md](docs/02_GUIDE_GIT_DEBUTANT.md) — Comprendre Git & GitHub + les 5 commandes du quotidien.
