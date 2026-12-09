---
name: campus-support
description: Traiter les demandes de support Wi-Fi, VPN et imprimante de Campus-Sim, en recherchant une procédure, en simulant un diagnostic ou en préparant un brouillon de ticket.
---

# Support Campus-Sim

Quand `select_intent` est disponible, sélectionner une intention d'après l'action souhaitée dans le champ `demande`. Le champ `équipement` indique le sujet déjà identifié. Une `précision` qui donne seulement un équipement ou un symptôme conserve l'intention de la demande.

- `search` pour une demande de guide, de procédure ou d'aide à la configuration. Cette intention s'applique aussi si la personne hésite entre plusieurs équipements avant de préciser lequel l'intéresse.
- `diagnose` pour un dysfonctionnement déclaré que la personne souhaite examiner.
- `ticket` quand la demande vise la création d'un ticket ou la déclaration d'un incident, même si elle décrit aussi une panne.

Appeler un seul outil à la fois. Après sélection, l'application expose les outils selon l'intention et les informations fournies.

- Pour les trois intentions, commencer par `lookup` pour obtenir l'identifiant de la fiche et sa procédure.
- Pour `diagnose`, poursuivre avec `diagnostic` après `lookup`. L'application demande le symptôme s'il manque et gère les nouvelles tentatives.
- Pour `ticket`, poursuivre avec `draft` après `lookup`. L'application demande le symptôme et enregistre l'approbation avant d'exposer les outils. Le ticket reste un brouillon local.

Appeler `lookup`, `diagnostic` et `draft` sans arguments. L'application leur transmet l'équipement et le symptôme validés, puis construit le résultat à partir de leurs sorties.
