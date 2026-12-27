# Adaptateur Claude Code — P / WORKS 02

## Installation (macOS & Windows)
1. Ouvrez votre fichier de configuration global Claude Code :
   - **macOS :** `~/.claude/settings.json`
   - **Windows :** `%USERPROFILE%\.claude\settings.json`
2. Copiez le bloc `"hooks"` contenu dans `settings_hooks.json` et fusionnez-le dans votre `settings.json`.
   - *(Sur Windows, remplacez `python3` par `python` et adaptez le chemin vers `bridge\notify_state.py`.)*
3. Lancez `python3 bridge/pworks_bridge.py` (ou `--simulate` pour tester sans boîtier).

## Correspondance des états
- **`UserPromptSubmit` / `PreToolUse`** → 🔴 **ROUGE** (Claude réfléchit ou exécute un outil)
- **`PermissionRequest` / `Notification` (`permission_prompt`, `elicitation_dialog`)** → 🟠 **ORANGE** (Claude attend votre accord ou une réponse)
- **`Stop`** → 🟢 **VERT** (Claude a terminé et attend votre prochain prompt)
