# Campus-Sim · Domain Specific Agent Harness

Assistant de support informatique pour un campus fictif. Il retrouve une procédure Wi-Fi, VPN ou imprimante, déroule un diagnostic simulé ou prépare un ticket local après approbation.

Deep Agents charge le [skill `campus-support`](skills/campus-support/SKILL.md) et appelle les outils de support. Le code Python valide les appels et gère le budget, les relances, les décisions humaines et la reprise SQLite. Le mode **Hors ligne** rejoue les parcours avec un modèle déterministe. Le mode **Ollama** utilise le même graphe avec `ChatOllama`.

## Démarrage

Utiliser Python 3.11 ou plus récent. Depuis la racine du dossier, sous PowerShell, créer l’environnement virtuel et lancer Streamlit.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Sous macOS/Linux, utiliser `.venv/bin/python`. Le mode **Hors ligne** est disponible dès l’installation des dépendances.

## Installer Ollama sur Windows

Installer Ollama avec WinGet ou avec l’installateur officiel. [Télécharger Ollama](https://ollama.com/download/windows)

```powershell
winget install --id Ollama.Ollama --exact --source winget --scope user
```

Ouvrir un nouveau terminal PowerShell pour prendre en compte le `PATH` et télécharger le modèle local.

```powershell
ollama --version
ollama pull qwen3:4b-instruct
ollama list
Invoke-RestMethod http://127.0.0.1:11434/api/tags
```

Si l’API ne répond pas, ouvrir Ollama depuis le menu Démarrer ou lancer `ollama serve` dans un terminal dédié. Dans Streamlit, sélectionner **Ollama** sous **Exécution** et garder le modèle par défaut `qwen3:4b-instruct`. Tester avec `Procédure Wi-Fi` ou avec `Panne VPN` suivi d’une ligne `Symptôme: code 42`. [Fiche du modèle](https://ollama.com/library/qwen3:4b-instruct)

## Vérification et évaluation

```powershell
python -m unittest -v
python evaluate.py --split dev --output evidence/dev.json
python evaluate.py --output evidence/test.json
python evaluate.py --model qwen3:4b-instruct --output evidence/test-ollama.json
```

Après installation des dépendances, les trois premières commandes fonctionnent hors ligne. La commande `--model` compare le graphe Deep Agents à un pipeline fixe qui utilise Ollama pour la classification, puis fait une recherche. Le notebook peut recalculer la comparaison hors ligne. Les fichiers `evidence/dev.json` et `evidence/test.json` contiennent les mesures de la version initiale jusqu’à leur régénération. La base SQLite locale se crée au premier lancement de Streamlit. Garder l'ID d'une tâche permet de la rouvrir dans l'interface. [Notebook d’évaluation](Evaluation.ipynb)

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
