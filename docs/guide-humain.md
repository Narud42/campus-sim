# Guide de lecture pour l'équipe

Campus-Sim reçoit une demande d'assistance portant sur le Wi-Fi, le VPN ou une imprimante du campus fictif. La personne peut demander une procédure existante, signaler un problème ou demander un brouillon de ticket. Pour reproduire un diagnostic, saisir « Panne VPN », puis sur une deuxième ligne « Symptôme: code 27 ».

Le workflow Python attribue l'identifiant de tâche, détecte l'équipement et traite les ambiguïtés. Deep Agents charge le skill `campus-support` et appelle les outils autorisés. En mode Ollama, le modèle choisit l'intention et appelle les outils. En mode hors ligne, un modèle déterministe rejoue les parcours dans le même graphe. Le workflow valide les appels et tient le budget. Les procédures proviennent des trois fiches de `data/kb.json`.

## Ce qui se passe à l'écran

1. Une procédure Wi-Fi doit produire la référence WIFI-01 et un texte de procédure.
2. Une panne VPN suivie d'un symptôme lance une recherche et un diagnostic. Avec la panne simulée « once », un timeout apparaît dans la trace avant la relance réussie.
3. Un ticket en attente affiche une demande d'approbation. Copier son ID, rouvrir la tâche et l'autoriser matérialise la reprise persistante. Refuser donne le statut declined.
4. Si deux équipements figurent dans la demande, préciser un seul nom. Avec la panne « always », le diagnostic s'arrête après deux tentatives et laisse visible la procédure récupérée.

## Lecture du code et des preuves

Commencer dans `app.py` pour suivre les actions Streamlit, puis dans `Harness.run` et `Harness.advance` pour voir les transitions. `support_agent.py` configure Deep Agents et `skills/campus-support/SKILL.md` décrit les parcours. `Harness.call` valide et trace un appel. `evaluate.py` compare les sorties du harnais et du pipeline fixe aux annotations de `data/scenarios.json`. Le notebook affiche les preuves et permet de refaire le calcul.

Sur le jeu de test synthétique, le harnais a réussi 20 scénarios sur 20 en mode hors ligne et lors du dernier essai avec `qwen3:4b-instruct`. Le pipeline fixe en a réussi 6 sur 20 dans chaque mode. Une panne durable peut être un succès d'évaluation si le système s'arrête exactement comme attendu. Les trois erreurs du harnais sont des timeouts injectés dans deux scénarios. Le pipeline fixe s'arrête après sa recherche documentaire.

## Maintien des livrables

À chaque évolution, mettre à jour le rapport et le prompt de reprise. Régénérer les preuves si le code ou les scénarios changent et vérifier les chiffres dans les slides et le script. Avant le gel final, ajouter les contributions réellement faites par chaque membre, vérifier l'installation sur une autre machine et réserver une partie du discours à chacun.
