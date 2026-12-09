# Campus-Sim · Domain Specific Agent Harness

Assistant de support informatique pour un campus fictif. Il retrouve une procédure Wi-Fi, VPN ou imprimante, déroule un diagnostic simulé ou prépare un ticket local après approbation.

## Démarrage

Python 3.11+ est recommandé. Depuis la racine du dossier, sous PowerShell :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Sous macOS/Linux, utiliser `.venv/bin/python`. Hors ligne, après installation des dépendances, choisir **Hors ligne** dans Streamlit. Pour Ollama, installer et démarrer Ollama, télécharger le modèle avec `ollama pull qwen2.5:3b`, puis sélectionner **Ollama**. L'application contacte la boucle locale sur le port 11434. Une installation Internet initiale peut être nécessaire.

## Vérification et évaluation

```powershell
python -m unittest -v
python evaluate.py --split dev --output evidence/dev.json
python evaluate.py --output evidence/test.json
python evaluate.py --model qwen2.5:3b --output evidence/test-ollama.json
```

Les trois premières commandes fonctionnent avec la bibliothèque standard. Le notebook [Evaluation.ipynb](Evaluation.ipynb) présente les résultats et les traces, et peut recalculer la comparaison hors ligne avec un noyau Python. La base SQLite locale se crée au premier lancement de Streamlit. Garder l'ID d'une tâche permet de la rouvrir dans l'interface.

## Livrables

| Élément | Emplacement |
| --- | --- |
| Rapport de projet | [docs/rapport.md](docs/rapport.md) |
| Explication détaillée destinée à l'équipe | [docs/guide-humain.md](docs/guide-humain.md) |
| Prompt autonome de transfert | [docs/prompt-reprise.md](docs/prompt-reprise.md) |
| Script vidéo avec actions écran et voix | [docs/demo.md](docs/demo.md) |
| Support de soutenance | [docs/soutenance.html](docs/soutenance.html) |
| Scénarios annotés | [data/scenarios.json](data/scenarios.json) |
| Sorties et traces | [evidence/test.json](evidence/test.json) et [evidence/dev.json](evidence/dev.json) |
| Exemple de configuration | [config.example.toml](config.example.toml) |

Les paramètres Streamlit se règlent dans la barre latérale. L'exemple TOML documente les réglages, et les limites sont passées au constructeur Python. Le rapport, les diapositives et le prompt doivent suivre les prochaines mesures et les contributions réelles de l'équipe.

## Publication GitHub

Voir le [guide GitHub](docs/github.md) pour initialiser et publier le dépôt depuis l'IDE.
