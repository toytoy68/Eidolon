# Eidolon — études hors production, 30 novembre 2026

**Statut : préparation et analyse documentaire uniquement.** Aucun déploiement, aucune mesure matérielle et aucune modification de `main`.

## Incident matériel bloquant — X399 / Eidolon-OS

Après remplacement de la carte PCIe 4×NVMe par une GTX 1060 et déplacement de la carte via riser vers le slot PCIEX16_4, la plateforme est en défaut. L'opérateur l'a éteinte volontairement et ne sera disponible que le week-end suivant. **Ne pas déclencher de Wake-on-LAN, de redémarrage, d'exécution distante ou de flash BIOS avant son retour et sa nouvelle autorisation.** Cause non déterminée.

Diagnostic **à effectuer uniquement en présence de l'opérateur** :
1. Relever symptôme exact : absence de POST, affichage, système, réseau ou erreurs PCIe ; noter Q-LED / codes BIOS.
2. Photographier le nouveau câblage et vérifier détrompage, alimentation, fixation mécanique, contacts et orientation du riser (machine hors tension).
3. Revenir provisoirement à la dernière topologie connue fonctionnelle, sans toucher aux données ; tester le POST.
4. Si POST présent : contrôler visibilité des GPU/NVMe dans UEFI puis `lspci -nnk`, `dmesg -T`, `journalctl -b`, `nvidia-smi` et état des liens PCIe.
5. Isoler par permutation **un seul paramètre à la fois** : riser, GTX 1060, slot PCIEX16_4, ancienne carte NVMe ; comparer chaque résultat.
6. Ne modifier CSM/Above 4G/IOMMU, versions BIOS ou pilotes qu'après relevé et validation explicite. Ne pas effacer de stockage.

## Campagne validée pour préparation, non pour déploiement

| Sujet | Ce qui peut être fait sur GitHub | Ce qui reste interdit/en attente |
|---|---|---|
| llama.cpp / V100 / NVLink | protocole reproductible et conditions d'arrêt | compilation / essais GPU tant que X399 indisponible |
| Graphiti 0.32.1 / Relate | contrat de comparatif et de séparation des profils | installation, lecture d'archives privées |
| Sandbox Runtime / Darme | matrice de menaces, exigences fichiers/réseau | déploiement sur NAS, permissions réelles |
| Hindsight 1.3.0 | corpus synthétique et critères de benchmark | remplacement du moteur mémoire |
| OpenHands SDK | modèle d'autorisations par conversation | adoption directe de dépendances |
| Hermes Agent | contrat de compactage réversible et versionné | remplacement des messages originaux |

## Règles des études

- 100 % local pour traitement des données Eidolon et génération de contenu ; aucun jeu de données personnel envoyé à un service externe.
- Corpus exclusivement synthétiques tant que l'isolation n'est pas prouvée.
- Ne pas considérer les résultats communautaires V100 comme des mesures Eidolon.
- Toujours fixer révision Git, configuration, versions CUDA/pilotes, modèle, empreintes et consommation lors de futurs essais.
- Chaque option est un candidat d'étude, pas une décision d'intégration.
- Branches de recherche uniquement ; revue explicite avant fusion et zéro déploiement automatique.

Documents spécialisés : consulter les branches homonymes des dépôts Eidolon-Bootstrap-Framework et Eidolon-Memory-Engine.

## Références publiques

- https://github.com/ggml-org/llama.cpp/issues/32810
- https://github.com/getzep/graphiti/releases/tag/v0.32.1
- https://github.com/vectorize-io/hindsight/releases/tag/v1.3.0
- https://github.com/anthropics/sandbox-runtime
- https://github.com/OpenHands/software-agent-sdk
- https://github.com/NousResearch/hermes-agent

*État : préparation sur dépôts uniquement ; validation sur machines non effectuée.*
