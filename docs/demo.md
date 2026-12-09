# Démonstration Campus-Sim · 6 min 35

La personne à l'écran suit les gestes. La voix peut être répartie entre les quatre membres pour refléter leurs contributions réelles. Préparer Streamlit en mode Hors ligne et ouvrir Evaluation.ipynb avant de lancer l'enregistrement. Utiliser uniquement les exemples fictifs ci-dessous.

## Reproduire la démo avant de filmer

Ouvrir le terminal **PowerShell** de l'IDE à la racine du dossier, là où se trouvent `app.py` et `requirements.txt`. Sous Windows, vérifier Python avec `py -3 --version`. Utiliser Python 3.11 ou 3.12. Si seule la commande `python` fonctionne, remplacer `py -3` par `python`.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Ouvrir l'adresse affichée dans le terminal, généralement `http://localhost:8501`. Garder le terminal ouvert. L'installation initiale peut nécessiter Internet. Dans la barre latérale **Routage**, sélectionner **Hors ligne**. La démo ci-dessous fonctionne sans Ollama.

À chaque nouveau scénario, **effacer le contenu du champ Demande**, coller le bloc indiqué et sélectionner la panne simulée avant de cliquer **Démarrer**. Le texte gris affiché dans un champ vide est un exemple. Les blocs contiennent uniquement le texte à coller. Les statuts techniques se lisent dans le dernier événement de **Trace d'exécution**.

### 1. Retrouver la procédure Wi-Fi

1. Dans **Demande**, coller :

   ```text
   Guide eduroam
   ```

2. Dans **Panne simulée du diagnostic**, choisir **none**. Cliquer **Démarrer**.
3. Sous **Résultat validé.**, repérer `source: WIFI-01` et la procédure. Dans **Trace d'exécution**, chercher `skill: search`, puis l'appel `tool: lookup`. Le dernier statut est `done`.

### 2. Préciser le VPN et récupérer après un timeout

1. Remplacer le contenu de **Demande** par ces deux lignes :

   ```text
   Panne VPN ou wifi
   Symptôme: code 27
   ```

2. Choisir **once**, puis cliquer **Démarrer**. Sous la zone de reprise, un nouveau champ intitulé **Précisez un seul équipement parmi Wi-Fi, VPN et imprimante.** apparaît.
3. Taper uniquement `VPN` dans ce nouveau champ, puis cliquer **Préciser**. Cette action reprend la tâche en cours avec le même ID.
4. Sous **Résultat validé.**, repérer `source: VPN-01` et le champ `finding` contenant `code 27`. Dans la trace, le premier `diagnostic` produit `tool_error` avec `attempt: 1`. Le deuxième produit `tool_result` et le dernier statut est `done`. Le timeout est simulé et s'observe directement dans la trace.

### 3. Observer l'arrêt après deux tentatives

1. Remplacer le contenu de **Demande** par :

   ```text
   Panne VPN
   Symptôme: code 27
   ```

2. Choisir **always**, puis cliquer **Démarrer**.
3. L'écran affiche **Exécution interrompue. Consultez la trace.** Le résultat partiel contient `VPN-01` et sa procédure. Dans la trace, repérer deux événements `tool_error` pour `diagnostic`, aux tentatives 1 et 2, puis le statut final `failed`. C'est l'arrêt attendu.

### 4. Rouvrir et autoriser un brouillon de ticket

1. Remplacer le contenu de **Demande** par :

   ```text
   Ticket imprimante
   Symptôme: feuille coincée
   ```

2. Choisir **none**, puis cliquer **Démarrer**. Attendre la question **Autorisez-vous la création du brouillon local ?** et copier l'identifiant affiché sous la question. À ce stade, le dernier statut est `approval`.
3. Recharger l'onglet du navigateur en gardant le serveur Streamlit ouvert. Coller l'identifiant dans **ID de la tâche à reprendre** et cliquer **Ouvrir**. La question d'approbation réapparaît.
4. Cliquer **Autoriser**. Chercher `source: PRINT-01` et le champ `ticket` avec **feuille coincée**. La trace contient `lookup`, puis `draft`, et se termine par `done`.

Si l'écran diffère, vérifier le mode **Hors ligne**, la valeur **none / once / always**, et le saut de ligne avant `Symptôme:`. Si une clarification apparaît, utiliser le champ et le bouton **Préciser** sous la zone de reprise.

### Reproduire les chiffres du notebook


Dans un **deuxième** terminal PowerShell, depuis le même dossier, reproduire l'évaluation et les tests.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe evaluate.py --split dev --output evidence/dev.json
.\.venv\Scripts\python.exe evaluate.py --output evidence/test.json
```

Attendu sur les 20 cas de test en mode hors ligne : 20 succès pour le harnais, 6 pour le pipeline fixe. Les temps peuvent varier d'une machine à l'autre. Ouvrir `Evaluation.ipynb` dans l'IDE avec un noyau Python pour afficher le récapitulatif et les traces, ou ouvrir directement `evidence/test.json`. Les tests et l'évaluation peuvent aussi s'exécuter avec `py -3` avant l'installation de Streamlit.

### Variante Ollama

Installer Ollama pour Windows, lancer l'application Ollama, puis exécuter ces commandes dans le terminal.

```powershell
ollama pull qwen2.5:3b
ollama list
.\.venv\Scripts\python.exe evaluate.py --model qwen2.5:3b --output evidence/test-ollama.json
```

Dans Streamlit, sélectionner **Ollama** puis laisser `qwen2.5:3b` dans le champ du modèle. La comparaison Ollama écrit dans un fichier distinct. Ses résultats restent à mesurer et peuvent différer du mode hors ligne.


| Temps | Écran | Narration prête à lire |
| --- | --- | --- |
| 0:00–0:40 | Afficher l'accueil Campus-Sim puis le schéma du rapport. | « Campus-Sim est un assistant de support pour un campus fictif. Une demande passe par un harnais qui contrôle la compétence choisie, les outils disponibles et la façon de reprendre une tâche. Notre corpus couvre le Wi-Fi, le VPN et l'impression. » |
| 0:40–1:25 | Saisir « Guide eduroam », cliquer Démarrer. Agrandir le résultat et la trace. | « La demande est reconnue comme une recherche documentaire. Le résultat cite WIFI-01. On peut suivre la décision de routage, l'appel lookup et sa sortie. C'est cette sortie qui fournit le texte de la procédure. » |
| 1:25–2:25 | Saisir « Panne VPN ou wifi » puis, sur une autre ligne, « Symptôme: code 27 ». Sélectionner once et démarrer. Préciser VPN. | « La demande mentionne deux équipements. Le système attend une précision, puis reprend la tâche avec le même identifiant. Le diagnostic rencontre le premier timeout simulé. La trace montre la relance et le diagnostic rendu. » |
| 2:25–3:20 | Relancer « Panne VPN » avec « Symptôme: code 27 » et choisir always. Examiner les deux tentatives. | « Quand la panne persiste, le système utilise sa seule relance puis passe à l'état d'échec. La procédure déjà récupérée reste visible. On peut distinguer ce qui a fonctionné et la cause de l'arrêt dans les événements. » |
| 3:20–4:20 | Lancer « Ticket imprimante » puis « Symptôme: feuille coincée ». Choisir none. Copier l'ID, recharger l'onglet, rouvrir la tâche, puis cliquer Autoriser. | « Ici, le workflow se met en pause avant de générer le brouillon. L'identifiant permet de retrouver la tâche ouverte depuis SQLite. Après validation, l'outil prépare un ticket local et la trace enregistre le résultat. » |
| 4:20–5:45 | Montrer le notebook, le récapitulatif test et un résultat brut. | « Le jeu comporte six cas de développement et vingt cas de test. Hors ligne, le pipeline fixe réussit six cas et le harnais vingt. Le harnais déclenche des diagnostics et rencontre les trois timeouts injectés. Un échec contrôlé peut être un scénario réussi quand l'arrêt et l'information partielle étaient attendus. » |
| 5:45–6:35 | Revenir aux slides de limites et de conclusion. | « L'expérience porte sur des demandes synthétiques et un corpus fixe. Elle mesure les transitions, les outils et la reprise. La prochaine mesure consiste à remplacer le routeur hors ligne par Ollama et à répliquer l'évaluation sur d'autres formulations. » |

Avant de publier la vidéo, vérifier que les traces sont lisibles, que les quatre voix participent, que le minutage final reste entre cinq et huit minutes et que les chiffres correspondent à la version des preuves filmée.
