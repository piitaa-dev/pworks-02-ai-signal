# Adaptateur OpenAI Codex CLI — P / WORKS 02

Codex CLI dispose d'un événement natif `notify` dans `~/.codex/config.toml` qui signale la fin de tour (`agent-turn-complete` → 🟢 **VERT**) et les demandes d'approbation (`approval` → 🟠 **ORANGE**).

Pour avoir aussi le passage immédiat en 🔴 **ROUGE** dès que vous lancez une commande Codex, combinez les deux :

1. **Activez `notify` dans `~/.codex/config.toml`** en ajoutant la ligne de `config_snippet.toml`.
2. **(Optionnel, recommandé sur macOS)** Ajoutez un alias dans `~/.zshrc` pour le wrapper `codex_signal.sh` :
   ```bash
   chmod +x "/Users/pierre/Documents/Projets IA/feux de traffic pour claude/adapters/codex/codex_signal.sh"
   echo 'alias codex="\"/Users/pierre/Documents/Projets IA/feux de traffic pour claude/adapters/codex/codex_signal.sh\""' >> ~/.zshrc
   ```
3. **Sur Windows (PowerShell)** : ajoutez une fonction équivalente dans votre `$PROFILE` qui appelle `python ...\bridge\notify_state.py --mode direct --agent codex --state RED` avant `codex`, puis `GREEN` dans un bloc `finally`.
