# Prompt de reprise autonome

Tu reprends le projet académique Campus-Sim, sujet 1 « Domain Specific Agent Harness », pour une équipe de quatre étudiants. Travaille en français dans le dossier du projet. Maintiens chaque livrable au fil des changements. Le PDF GenAI_Project_Proposals.pdf, pages 1 à 3, fixe le contrat.

## Objectif et livrables

Construire un support campus fictif pour les procédures Wi-Fi, VPN et impression. Démontrer sélection de compétence, outils avec schémas, état persistant, clarification, approbation, limites, erreurs, traces et comparaison face à une référence simple. Remettre un rapport de dix pages maximum avec architecture, expériences, contributions et usage IA, un instantané source reproductible et sans secrets, Streamlit et notebook, une vidéo de cinq à huit minutes avec succès, trace et difficulté bien gérée, une évaluation annotée d'au moins vingt scénarios avec séparation dev/test, et dix à quinze slides. Chaque membre doit présenter. L'utilisateur veut en plus un guide humain détaillé, ce prompt autonome mis à jour et un script audio/écran pour l'enregistrement.

## Architecture en place

app.py expose Streamlit et garde un identifiant de tâche dans la session. Harness dans harness.py utilise SQLite, avec une ligne JSON par tâche et une écriture transactionnelle. run crée ou reprend une tâche. advance contrôle les transitions. Un état terminal est idempotent sur reprise. Une clarification ajoute du texte, peut désambiguïser l'équipement et réutilise la compétence déjà sélectionnée. L'approbation ticket exige un booléen transmis par l'interface. Les statuts sont clarify, approval, done, failed, blocked et declined. Les traces comprennent route, call, tool_result, tool_error, error et state.

Les alias des trois fiches data/kb.json identifient le sujet et lookup retourne sa source et sa procédure. Wifi correspond à WIFI-01, vpn à VPN-01, printer à PRINT-01. search appelle lookup. diagnose appelle lookup et diagnostic. ticket appelle lookup et draft après approbation. Pour diagnostic et ticket, fournir une ligne Symptôme: suivie d'une description. Les outils sont locaux, les schémas sont contrôlés, les sorties conservent leurs références. Le diagnostic est simulé, avec fault=none/once/always. Le ticket est un brouillon, sans système d'envoi. Le budget par défaut est quatre appels cumulés et une relance par timeout. Le texte est limité à 800 caractères avec filtrage simple de motifs de secrets. Aucune vraie donnée de campus ne doit être utilisée.

Le routeur hors ligne est déterministe. OllamaRouter dans ollama_router.py appelle http://127.0.0.1:11434/api/chat avec un schéma JSON de sélection de compétence et un timeout de 20 secondes. qwen2.5:3b est le modèle proposé. Le harnais garde la maîtrise des outils et de l'état. Le corpus contient trois documents synthétiques sans dépendance de recherche externe.

## Expériences et commandes

Python 3.11+ recommandé. Installer requirements.txt puis lancer python -m streamlit run app.py. Lancer python -m unittest -v, python evaluate.py --split dev --output evidence/dev.json et python evaluate.py --output evidence/test.json. Le code d'évaluation utilise la bibliothèque standard. Avec Ollama disponible, lancer python evaluate.py --model qwen2.5:3b --output evidence/test-ollama.json. Evaluation.ipynb lit les sorties et peut relancer l'évaluation hors ligne.

data/scenarios.json contient 6 cas dev et 20 test. evaluate.py compare le harnais à une recherche fixe utilisant le même routeur. Success compare statut, champs, source, compétence si annotée et fragments attendus. tool_errors compte les timeouts et unnecessary_calls les appels au-delà de ceux annotés. Résultats hors ligne vérifiés sur test : harnais 20/20, 22 appels, 0 inutile, 3 timeouts injectés. Pipeline 6/20, 19 appels, 6 inutiles, 0 timeout car il exécute seulement lookup. test-15 couvre récupération, test-16 épuisement des reprises. Les chiffres s'appliquent aux données synthétiques de cette version.

## État de livraison et reprise

Consulte README.md pour la carte des fichiers. Le rapport, le guide utilisateur, le script vidéo et la soutenance sont sous docs/. Préserver les données de test d'origine lorsque tu modifies les règles et distinguer tout nouveau lot réellement tenu à l'écart. Relancer tests et évaluation après chaque changement, intégrer les écarts dans rapport et slides, puis mettre ce prompt à jour. Les quatre parcours de docs/demo.md ont été rejoués avec Streamlit AppTest en mode hors ligne, avec une nouvelle session pour vérifier la réouverture SQLite du ticket. La mesure Ollama reste à produire et les contributions nominatives à compléter par les étudiants. Ne fabrique ni résultat, ni contribution, ni vidéo. La version finale gelée doit être créée après la validation de groupe. À la reprise, vérifie les fichiers réels et explique tout écart entre eux et ce prompt.
