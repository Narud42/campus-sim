# Campus-Sim

## Problème et périmètre

Le support reçoit des demandes de nature différente et doit établir ce qu'il peut faire avant d'exécuter un outil. Campus-Sim traite trois services fictifs, le Wi-Fi, le VPN et l'impression. Le projet étudie l'effet d'un harnais sur l'exécution, la reprise et la lisibilité des décisions.

## Architecture et workflow

```mermaid
flowchart LR
    UI[Streamlit] --> H[Workflow Python]
    H <--> S[(SQLite)]
    H --> C[Constructeur de contexte]
    C --> R[Routeur Ollama ou hors ligne]
    R --> H
    H --> K[Registre des compétences]
    K --> T[Registre des outils validés]
    T --> D[Corpus et diagnostic simulé]
    T --> H
    H --> E[Résultat et trace]
```

Une nouvelle demande reçoit un identifiant. Le workflow vérifie sa longueur, recherche des motifs simples de secrets et identifie l'équipement dans le texte. Une demande ambiguë reste en clarification. Le routeur sélectionne une compétence par catégorie et le harnais valide cette valeur avant de lire son registre. Diagnostic et ticket exigent un symptôme. Pour un ticket, le workflow attend une décision humaine avant d'appeler les outils. Une décision ou une précision reprend le même identifiant dans SQLite. Les états terminaux sont `done`, `failed`, `blocked` et `declined`.

Le registre associe recherche à `lookup`, diagnostic à `lookup` suivi de `diagnostic`, ticket à `lookup` suivi de `draft`. Les entrées sont vérifiées par type et domaine. Les sorties doivent suivre le schéma enregistré, et la référence documentaire doit correspondre au corpus. Par défaut, le budget cumulé est de quatre appels, avec au plus une relance après un timeout. Une erreur persistante rend la tâche `failed` et conserve les éléments obtenus. Journal, limites et résultat sont enregistrés avec l'état.

## Données et choix de modèle

Le corpus comprend trois procédures entièrement synthétiques, identifiées par WIFI-01, VPN-01 et PRINT-01. Une recherche par alias suffit à ce périmètre. Le routeur hors ligne utilise des règles sur les mots-clés. Le mode Ollama vise un petit modèle local configurable, proposé à qwen2.5:3b. Son rôle est limité à la classification de la demande en trois compétences, sous contrat JSON. Le contenu métier provient des outils et du corpus.

## Protocole expérimental

Six exemples sont réservés au développement et vingt à l'évaluation. Chaque scénario fixe le statut final, la compétence quand elle est observable, les champs attendus, la source et les appels utiles. Certains spécifient un fragment attendu, une action humaine ou une panne. La référence est un pipeline fixe à une recherche, qui partage le routeur et le corpus avec le harnais. Les deux bras reçoivent la même demande initiale. La reprise interactive est une capacité du harnais et fait partie du comportement évalué.

Le succès exige la correspondance des annotations observables. Les erreurs d'outil comptent les timeouts. Les appels superflus dépassent le multiensemble des appels attendus. La latence mesure le traitement local complet, y compris les reprises éventuelles, hors temps humain.

| Test hors ligne, 20 cas | Pipeline fixe | Harnais |
| --- | ---: | ---: |
| Scénarios réussis | 6/20 | 20/20 |
| Appels d'outil | 19 | 22 |
| Appels superflus | 6 | 0 |
| Erreurs d'outil | 0 | 3 |

Le pipeline fixe n'exécute que la recherche documentaire, ce qui explique son absence de timeouts. Le harnais récupère après la panne transitoire du cas test-15. Dans test-16, deux timeouts épuisent les tentatives du diagnostic et produisent un échec attendu avec la procédure partielle. Les sorties complètes, le nombre d'appels et les latences sont dans evidence/test.json.

## Limites et améliorations

Les résultats mesurent la couverture d'un ensemble synthétique construit dans ce projet. Ils dépendent du choix d'un pipeline volontairement simple et ne mesurent pas la qualité du routeur Ollama, qui reste à tester. Les alias et le format du symptôme limitent la variété linguistique. Le diagnostic simule une observation et le ticket reste un brouillon. Le filtre de secrets reconnaît quelques motifs et les demandes conservées restent dans le fichier local SQLite. Augmenter le corpus, faire annoter indépendamment un lot de demandes et exécuter la comparaison Ollama amélioreraient la portée de l'étude.

## Contributions et usage de l'IA

Codex a préparé l'implémentation initiale, les tests, les scénarios, les documents et les scripts. Les quatre membres doivent renseigner ici leurs contributions réelles, les décisions qu'ils ont vérifiées et leur usage de l'IA avant remise. Répartition proposée pour la validation humaine : domaine et corpus, orchestration, évaluation, interface et soutenance.
