# Guide de lecture pour l'équipe

Campus-Sim reçoit une demande d'assistance portant sur le Wi-Fi, le VPN ou une imprimante du campus fictif. La personne peut demander une procédure existante, signaler un problème ou demander un brouillon de ticket. Pour reproduire un diagnostic, saisir « Panne VPN », puis sur une deuxième ligne « Symptôme: code 27 ».

Le harnais est le code qui gouverne l'exécution autour du routeur. Il attribue l'identifiant de tâche, détecte l'équipement et traite les ambiguïtés. Il fixe les outils autorisés pour chaque compétence, vérifie les valeurs échangées et respecte le budget. Ollama donne uniquement le nom de la compétence. En hors ligne, une fonction de règles produit ce même type de décision. Les procédures proviennent des trois fiches de data/kb.json.

## Ce qui se passe à l'écran

1. Une procédure Wi-Fi doit produire la référence WIFI-01 et un texte de procédure.
2. Une panne VPN suivie d'un symptôme lance une recherche et un diagnostic. Avec la panne simulée « once », un timeout apparaît dans la trace avant la relance réussie.
3. Un ticket en attente affiche une demande d'approbation. Copier son ID, rouvrir la tâche et l'autoriser matérialise la reprise persistante. Refuser donne le statut declined.
4. Si deux équipements figurent dans la demande, préciser un seul nom. Avec la panne « always », le diagnostic s'arrête après deux tentatives et laisse visible la procédure récupérée.

## Lecture du code et des preuves

Commencer dans app.py pour suivre les actions Streamlit, puis dans Harness.run et Harness.advance pour voir les transitions. Les registres SKILLS et TOOLS définissent les actions disponibles. Harness.call valide et trace un appel. ollama_router.py constitue l'adaptateur local. evaluate.py exécute les deux configurations et compare les sorties à data/scenarios.json. Le notebook affiche les preuves et permet de refaire le calcul.

Les résultats hors ligne sont de 20 succès sur 20 pour le harnais et de 6 sur 20 pour le pipeline fixe. Une panne durable peut être un succès d'évaluation si le système s'arrête exactement comme attendu. Les trois erreurs du harnais sont des timeouts injectés dans deux scénarios. Le pipeline fixe s'arrête après sa recherche documentaire et n'atteint pas le diagnostic. Ces observations illustrent les comportements sur un jeu synthétique. Le modèle Ollama, l'utilisation en conditions réelles et la portée des conclusions doivent être vérifiés séparément.

## Maintien des livrables

À chaque évolution, mettre à jour le rapport et le prompt de reprise. Régénérer les preuves si le code ou les scénarios changent et vérifier les chiffres dans les slides et le script. Avant le gel final, ajouter les contributions réellement faites par chaque membre, vérifier l'installation sur une autre machine et réserver une partie du discours à chacun.
