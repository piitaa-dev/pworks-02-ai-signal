# Guide Git & GitHub pour débutant — Projet P / WORKS 02

## 1. Git vs GitHub : quelle différence ?

- **Git** est un logiciel installé **localement sur ton Mac** (il est déjà installé : `git 2.50`). C'est une **machine à remonter le temps** pour ton dossier projet : à chaque étape clé, tu prends un « instantané » appelé **commit**.
- **GitHub** est un site web (comme un Google Drive spécialisé pour le code) où tu envoies une copie de ton historique Git (**push**) — en **Privé** (visible uniquement par toi) ou en **Public** (open-source).

### Pourquoi c'est génial pour P / WORKS 02 ?
1. **Droit à l'erreur :** tu modifies le firmware pour tester un nouvel effet lumineux, ça ne compile plus → 1 commande et tu reviens exactement à la version qui marchait hier.
2. **Synchronisation Mac ↔ Dell Pro Windows :** tu codes sur ton Mac, tu fais `git push` ; au bureau sur ton Dell Pro, tu fais `git pull` et tout arrive à jour instantanément.
3. **Sauvegarde hors-site :** si ton Mac tombe en panne, ton code, tes scripts CAO Build123d, tes STL et tes guides sont en sécurité sur GitHub.
4. **Dépôt léger grâce au `.gitignore` :** on ne versionne pas les gros fichiers `.mp4` (20+ Mo) ni `.blend` — ils restent sur ton disque et Git reste ultra-rapide.

---

## 2. Les 5 commandes Git à connaître (95 % de l'usage quotidien)

Imagine Git en **3 zones** :
1. **Ton dossier** (là où tu édites les fichiers),
2. **Le carton de préparation** (*staging* : `git add`),
3. **L'archive locale** (*commit* : `git commit`), puis **GitHub** (`git push`).

```bash
# 1. Voir ce qui a été modifié ou ajouté
git status

# 2. Voir exactement quelles lignes de code ont changé
git diff

# 3. Mettre tes changements dans le carton de préparation
git add .

# 4. Enregistrer un instantané dans l'historique avec un message clair
git commit -m "Ajoute le mode DEMO sur le firmware ESP32"

# 5. Envoyer ton historique sur GitHub (et récupérer sur un autre PC avec git pull)
git push
git pull
```

### Bonus : revenir en arrière si tu as cassé un fichier
```bash
# Voir la liste de tes anciens commits
git log --oneline

# Annuler les modifications non commitées sur un fichier précis
git checkout -- firmware/pworks02_signal/pworks02_signal.ino
```

---

## 3. Relier ce projet à ton dépôt GitHub Privé (en 2 minutes)

Une fois le dépôt Git local initialisé dans `feux de traffic pour claude/` :

1. Connecte-toi sur [github.com/new](https://github.com/new).
2. Nomme le dépôt par exemple **`pworks-02-ai-signal`**.
3. Coche **Private** *(ne coche pas « Add a README » ni « .gitignore », on les a déjà créés !)*.
4. Clique sur **Create repository**, puis copie l'URL HTTPS (ex. `https://github.com/TON_PSEUDO/pworks-02-ai-signal.git`).
5. Lance ces 3 commandes dans ton Terminal :
   ```bash
   cd "/Users/pierre/Documents/Projets IA/feux de traffic pour claude"
   git remote add origin https://github.com/TON_PSEUDO/pworks-02-ai-signal.git
   git branch -M main
   git push -u origin main
   ```
   *(Lors du premier `git push`, macOS te demandera de t'authentifier sur GitHub dans le navigateur ou avec un Personal Access Token, puis le mémorisera dans ton trousseau.)*

Plus tard, sur ton **Dell Pro Windows**, tu pourras récupérer tout le projet en une seule commande :
```powershell
git clone https://github.com/TON_PSEUDO/pworks-02-ai-signal.git
```
