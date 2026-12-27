# Adaptateur Google Antigravity — P / WORKS 02

Antigravity supporte nativement les **Lifecycle Hooks** via `~/.gemini/config/hooks.json` (global pour tous vos projets) ou `.agents/hooks.json` (local à un projet).

## Installation rapide (1 commande sur macOS)
Pour l'activer **sur tous tes projets Antigravity**, copie `hooks.json` dans `~/.gemini/config/hooks.json` (ou fusionne la clé `"pworks-02-signal"` si le fichier existe déjà) :

```bash
mkdir -p ~/.gemini/config
cp "/Users/pierre/Documents/Projets IA/feux de traffic pour claude/adapters/antigravity/hooks.json" ~/.gemini/config/hooks.json
```

*(Pour le désactiver temporairement sans le supprimer, passe simplement `"enabled": false` dans le fichier !)*

## Correspondance des états natifs Antigravity
- **`SessionStart` / `Stop`** → 🟢 **VERT** (Antigravity prêt / tour terminé)
- **`PreInvocation`** → 🔴 **ROUGE** (Antigravity réfléchit / appelle le modèle)
- **`PreToolUse` (`ask_question|ask_custom_permission`)** → 🟠 **ORANGE** (Antigravity te pose une question ou demande une autorisation)
- **`PostToolUse` (`ask_question|ask_custom_permission`)** → 🔴 **ROUGE** (tu viens de répondre, il reprend son travail)
