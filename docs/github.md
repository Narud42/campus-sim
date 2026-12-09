# Publier Campus-Sim sur GitHub

1. Sur GitHub, créer un dépôt vide nommé `campus-sim`. Sélectionner **Private** pour travailler en groupe, puis laisser les options README, licence et .gitignore désactivées. Copier l'URL HTTPS du dépôt.
2. Ouvrir PowerShell dans le dossier du projet depuis l'IDE, à côté de `app.py`. Initialiser le dépôt local et préparer le premier commit.

```powershell
git init -b main
git add .gitignore README.md app.py harness.py ollama_router.py evaluate.py test_harness.py requirements.txt config.example.toml Evaluation.ipynb data docs evidence
git status --short
git diff --cached --stat
git commit -m "Initial Campus-Sim project"
```

La commande sélectionne les sources et les livrables et laisse le PDF de l'énoncé et l'archive ZIP dans le dossier local. Si Git demande l'identité de l'auteur, exécuter `git config user.name "Prénom Nom"` et `git config user.email "ton-adresse@example.com"` avant de relancer le commit.

3. Remplacer `TON_COMPTE` par ton identifiant GitHub ou utiliser l'URL HTTPS copiée. Se connecter à GitHub si Git le demande.

```powershell
git remote add origin https://github.com/TON_COMPTE/campus-sim.git
git remote -v
git push -u origin main
```

4. Recharger la page du dépôt pour vérifier le commit et les fichiers. Depuis **Settings → Collaborators**, inviter les membres de l'équipe avec leurs identifiants GitHub.

Pour publier une mise à jour, ajouter les fichiers modifiés avec `git add`, créer un commit et lancer `git push`.

Documentation de référence · [Importer un projet local sur GitHub](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)
