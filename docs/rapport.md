# Campus-Sim

## Problème et périmètre

Le support reçoit des demandes de nature différente et doit établir ce qu'il peut faire avant d'exécuter un outil. Campus-Sim traite trois services fictifs, le Wi-Fi, le VPN et l'impression. Le projet étudie l'effet d'un harnais sur l'exécution, la reprise et la lisibilité des décisions.

## Architecture et workflow

```mermaid
flowchart LR
    UI[Streamlit] --> H[Workflow Python]
    H <--> S[(SQLite)]
    H <--> A[LangChain Deep Agents]
    K[Skill campus-support] --> A
    A <--> M[ChatOllama ou modèle déterministe]
    A --> T[Outils validés par le workflow]
    T --> D[Corpus et diagnostic simulé]
    T --> H
    H --> E[Résultat et trace]
```

Une nouvelle demande reçoit un identifiant. Le workflow vérifie sa longueur, recherche des motifs simples de secrets et identifie l'équipement dans le texte. Une demande ambiguë reste en clarification. Deep Agents charge le skill `campus-support` et utilise `select_intent` pour choisir le parcours. Le workflow vérifie l'intention et expose les outils autorisés. Diagnostic et ticket exigent un symptôme. Pour un ticket, le workflow attend une décision humaine avant d'appeler les outils. Une décision ou une précision reprend le même identifiant dans SQLite. Les états terminaux sont `done`, `failed`, `blocked` et `declined`.

Le registre associe recherche à `lookup`, diagnostic à `lookup` suivi de `diagnostic`, ticket à `lookup` suivi de `draft`. Les entrées sont vérifiées par type et domaine. Les sorties doivent suivre le schéma enregistré, et la référence documentaire doit correspondre au corpus. Par défaut, le budget cumulé est de quatre appels, avec au plus une relance après un timeout. Une erreur persistante rend la tâche `failed` et conserve les éléments obtenus. Journal, limites et résultat sont enregistrés avec l'état.

## Données et choix de modèle

Le corpus comprend trois procédures entièrement synthétiques, identifiées par WIFI-01, VPN-01 et PRINT-01. Une recherche par alias suffit à ce périmètre. En mode hors ligne, un modèle déterministe utilise les mots-clés et rejoue les appels dans le graphe. Le mode Ollama utilise `ChatOllama` avec `qwen3:4b-instruct` par défaut pour sélectionner l'intention et appeler les outils autorisés. Le contenu métier provient des outils et du corpus.

## Protocole expérimental

Six exemples sont réservés au développement et vingt à l'évaluation. Chaque scénario fixe le statut final, la compétence quand elle est observable, les champs attendus, la source et les appels utiles. Certains spécifient un fragment attendu, une action humaine ou une panne. La référence classe la demande et effectue une recherche dans le même corpus. En mode hors ligne les deux bras partagent les mêmes règles de classification. Avec Ollama, ils utilisent le même modèle, avec des instructions et des mécanismes d'appel propres à leur workflow. Les deux bras reçoivent la même demande initiale. La reprise interactive est une capacité du harnais et fait partie du comportement évalué.

Le succès exige la correspondance des annotations observables. Les erreurs d'outil comptent les timeouts. Les appels superflus dépassent le multiensemble des appels attendus. La latence mesure le traitement local complet, y compris les reprises éventuelles, hors temps humain.

| Test hors ligne, 20 cas | Pipeline fixe | Harnais |
| --- | ---: | ---: |
| Scénarios réussis | 6/20 | 20/20 |
| Appels d'outil | 19 | 22 |
| Appels superflus | 6 | 0 |
| Erreurs d'outil | 0 | 3 |

Le pipeline fixe n'exécute que la recherche documentaire, ce qui explique son absence de timeouts. Le harnais récupère après la panne transitoire du cas test-15. Dans test-16, deux timeouts épuisent les tentatives du diagnostic et produisent un échec attendu avec la procédure partielle. Les mêmes statuts et nombres d'appels ont été vérifiés avec Deep Agents. Le fichier `evidence/test.json` contient les mesures de la version initiale. `python evaluate.py` recalcule les mesures pour la version courante.

Avec Ollama 0.40.21 et `qwen3:4b-instruct`, le dernier passage du harnais a réussi 6 cas de développement sur 6 et 20 cas de test sur 20. Sur les cas de test, il a effectué 22 appels, dont aucun superflu, et traité les trois timeouts injectés. Le pipeline fixe a réussi 6 cas de test sur 20. La configuration des instructions a été ajustée après observation d'un cas de clarification du lot de test. Ce score décrit le comportement sur le corpus du projet après ces ajustements.

## Limites et améliorations

Les résultats portent sur un ensemble synthétique construit dans ce projet et sur un pipeline de référence simple. Les alias et le format du symptôme limitent la variété linguistique. Le diagnostic simule une observation et le ticket reste un brouillon. Le filtre de secrets reconnaît quelques motifs et les demandes conservées restent dans le fichier local SQLite. Un lot indépendant de demandes annotées permettrait d'évaluer la généralisation des parcours.

## Contributions et usage de l'IA

Codex a préparé l'implémentation initiale, les tests, les scénarios, les documents et les scripts. Les quatre membres doivent renseigner ici leurs contributions réelles, les décisions qu'ils ont vérifiées et leur usage de l'IA avant remise. Répartition proposée pour la validation humaine : domaine et corpus, orchestration, évaluation, interface et soutenance.
