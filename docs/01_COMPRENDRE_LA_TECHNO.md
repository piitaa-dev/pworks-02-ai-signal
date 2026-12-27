# Comprendre la technologie de P / WORKS 02 (Guide débutant)

Ce guide explique simplement **chaque brique matérielle et logicielle** qui fait fonctionner ton feu de signalisation, sans jargon inutile.

---

## 1. Le cerveau dans le boîtier : l'ESP32-C3 SuperMini

Un **ESP32-C3** est un tout petit ordinateur (microcontrôleur) grand comme un timbre-poste qui possède :
- Un processeur RISC-V (160 MHz),
- Un port **USB-C** qui sert à la fois pour l'**alimentation 5 V**, la **programmation (flash)** et la **communication Série**,
- Une puce **Bluetooth Low Energy (BLE 5.0)** et Wi-Fi intégrée,
- Des broches appelées **GPIO** (*General Purpose Input/Output*) qui envoient ou reçoivent des signaux électriques.

> **Pourquoi du C++ Arduino sur l'ESP32 ?**  
> Sur une petite carte qui n'a pas Windows ni macOS, on écrit un programme très léger appelé **firmware** (notre fichier `.ino`). Il contient deux fonctions principales :
> - `setup()` : s'exécute **une seule fois** à l'allumage (allume le Bluetooth, initialise les LEDs, joue le chenillard).
> - `loop()` : tourne **en boucle infinie** des centaines de fois par seconde (écoute les commandes reçues et anime doucement la LED active).

---

## 2. Les 3 LEDs WS2812B et la résistance de 330 Ω

Une LED classique ne sait faire qu'une seule couleur et demande un fil par LED.  
Une LED **WS2812B** (souvent appelée *NeoPixel*) est une **LED intelligente** : elle contient une minuscule puce à l'intérieur !
- Elle se branche en **chaîne** avec seulement **3 fils** : `5V` (alimentation), `GND` (masse) et `DIN → DOUT` (données).
- Par **un seul fil** (`GPIO4`), l'ESP32 envoie 3 paquets de couleurs `(Rouge, Vert, Bleu)` à toute vitesse : la LED n° 0 garde le 1er paquet et passe les suivants à la LED n° 1, qui passe le dernier à la LED n° 2 !
- **Pourquoi la résistance de 330 Ω sur le fil DATA ?** Elle joue le rôle d'amortisseur électrique : elle évite les parasites sur le signal numérique et protège la première LED lors du branchement USB-C.

```text
ESP32-C3                    LED 0 (Vert/bas)        LED 1 (Orange/milieu)    LED 2 (Rouge/haut)
  5V   ────────────────────────► 5V ──────────────────────► 5V ───────────────────► 5V
  GND  ────────────────────────► GND ─────────────────────► GND ──────────────────► GND
  GPIO4 ──[ 330 Ω ]────────────► DIN ─── DOUT ────────────► DIN ─── DOUT ─────────► DIN
```

---

## 3. Les deux routes de communication : USB-C Série vs Bluetooth BLE

Notre boîtier comprend exactement les mêmes ordres texte simples (`RED`, `ORANGE`, `GREEN`, `DEMO`, `BRIGHT:90`) par **deux canaux en même temps** :

| Canal | Comment ça marche ? | Quand il est utilisé |
|---|---|---|
| **USB-C Série (115 200 bauds)** | L'ESP32 apparaît comme un « port série » USB virtuel (`/dev/cu.usbmodem…` sur Mac, `COM…` sur Windows). Le PC envoie du texte suivi d'un retour à la ligne (`RED\n`). | Prioritaire dès que le câble USB-C est branché sur ton Mac/PC (ou sur le hub USB intégré à l'écran Dell Thunderbolt). Zéro latence, fonctionne même si le Bluetooth est bloqué par l'IT ! |
| **Bluetooth BLE (`PWORKS-02`)** | Le BLE fonctionne comme un **casier numérique (GATT)** : l'ESP32 expose un *Service* (un meuble) contenant une *Caractéristique* (un tiroir) identifiés par deux codes uniques (UUID). Le pont Python écrit simplement `"RED"` dans ce tiroir ! | Automatique dès que le feu est alimenté par un chargeur mural ou un port USB-C d'écran sans données. |

> **Astuce pro dans notre code :** au démarrage, le pont Python envoie `PING` sur chaque port USB détecté. Si la carte répond `PONG PWORKS-02`, il sait immédiatement que c'est ton feu — tu n'as jamais besoin de chercher le nom du port !

---

## 4. Pourquoi un « Pont » Python sur l'ordinateur (`pworks_bridge.py`) ?

Tu pourrais te demander : *pourquoi Claude Code, Codex et Antigravity ne parlent-ils pas directement en Bluetooth à l'ESP32 ?*

Pour **3 très bonnes raisons** :
1. **Vitesse (< 15 ms au lieu de 3 secondes) :** Établir une connexion Bluetooth depuis zéro prend 2 à 3 secondes. Si chaque outil ouvrait le Bluetooth à chaque commande, ton assistant IA serait ralenti en permanence ! Avec le pont qui tourne en arrière-plan, la connexion reste ouverte et les hooks lui envoient un micro-message local (`http://127.0.0.1:47821`) en quelques millisecondes.
2. **Arbitrage multi-agents (`ORANGE > ROUGE > VERT`) :** Le pont garde en mémoire un petit tableau avec l'état de chaque outil :
   ```python
   agents = {
       "claude":      "RED",     # travaille
       "antigravity": "ORANGE",  # attend ta réponse !
       "codex":       "GREEN",   # libre
   }
   ```
   Il applique la priorité (`ORANGE` gagne sur `RED`, qui gagne sur `GREEN`) et n'envoie le nouvel ordre à l'ESP32 que si la couleur finale change.
3. **Mode Simulateur intégré :** Sans matériel branché, `python3 bridge/pworks_bridge.py --simulate` affiche ton feu directement dans le terminal pour tout tester et apprendre !

---

## 5. Comment fonctionnent les « Hooks » des agents IA ?

Un **Hook** (« crochet » en anglais), c'est simplement un **événement automatique** : tu dis à ton assistant IA *« à chaque fois que tu commences à réfléchir, lance ce petit script ; quand tu attends ma réponse, lance-le avec ORANGE ; quand tu as fini, lance-le avec GREEN »*.

| Moment | Claude Code | OpenAI Codex CLI | Google Antigravity | Couleur envoyée |
|---|---|---|---|---|
| Début de réflexion / outil | `UserPromptSubmit` / `PreToolUse` | Wrapper de session | `PreInvocation` | **🔴 `RED`** |
| Question / Validation requise | `PermissionRequest` / `Notification` | `notify` (`approval`) | `PreToolUse` (`ask_question` / `ask_custom_permission`) | **🟠 `ORANGE`** |
| Tâche terminée / Prêt | `Stop` | `notify` (`agent-turn-complete`) | `Stop` / `SessionStart` | **🟢 `GREEN`** |

> **Sécurité absolue (*Fail-open*) :** si tu oublies de lancer `pworks_bridge.py`, notre script `notify_state.py` ne plante pas — il s'arrête silencieusement en quelques millisecondes (`exit 0`) pour ne **jamais bloquer** Claude Code, Codex ou Antigravity.
