# Qwen4 : combinaisons FA/MTP/vision, MCP et DCGM — 7 décembre 2026

Le réglage le plus rapide dépend de la tâche. Sur ce banc, FA activé et batch/ubatch 2048 sans MTP ramènent l'extraction d'un document de **8,028 à 5,101 s (−36,5 %)**. MTP2 réduit ensuite le temps de génération de la liste de 315 tokens de **4,884 à 3,379 s (−30,8 %)**, mais allonge l'extraction documentaire à 5,819 s. Les grands lots introduisent aussi une erreur de décision mémoire : aucune promotion générale en production.

## Périmètre et méthode

- Machine physique Eidolon-OS / X399, deux V100 SXM2 16 Go à 200 W chacune. GTX 1060 exclue du banc ; WALL-E resté éteint.
- Qwen4-35B-A3B UD-Q4_K_XL et mmproj d'origine ; llama.cpp upstream `6606b17dd38199a6320ea788536ab14007ebe60c`, sans patch Volta du lot précédent.
- Contexte 16384, KV f16, vision chargée pour tous les profils, raisonnement désactivé, température 0, seed 42, pas de réutilisation du prompt. Le batch vaut 256 avec ubatch 128, puis 2048 avec ubatch 2048 : le gain ne doit pas être attribué au seul ubatch.
- Six profils initialement prévus, puis un contrôle FA/MTP0/ubatch2048 ajouté pour isoler l'effet de MTP. Ordre fixe séquentiel ; pas d'intervalle de confiance ni de prétention à une équivalence numérique.
- Par profil : 10 images synthétiques × 2, 3 extractions du même document, 3 générations de la liste 0–79, 18 décisions mémoire. **308 requêtes évaluées**, plus 7 échauffements.
- Document : 12262 tokens de contenu, 12285 avec habillage chat, réponses de 55 tokens. Liste : 63 tokens entrants, 315 sortants. Tous les contrôles texte ont zéro token de prompt en cache.
- Corpus mémoire et prompt v2 inchangés par rapport au lot précédent. Les 18 cas sont désormais un jeu de régression réutilisé, pas un nouveau jeu de validation indépendant.

## Mesures

Temps médians en secondes. Chaque profil réussit **20/20 en vision et 6/6 en texte**, soit **140/140 et 42/42** sur l'ensemble.

| Profil | Document | Liste | Vision | Mémoire stricte | Action mémoire correcte |
| --- | ---: | ---: | ---: | ---: | ---: |
| off-mtp0 | 8.028 | 4.949 | 0.696 | 16/18 | 18/18 |
| off-mtp2 | 9.690 | 3.577 | 0.785 | 16/18 | 18/18 |
| on-mtp0 | 7.425 | 4.899 | 0.639 | 16/18 | 18/18 |
| on-mtp2 | 9.033 | 3.412 | 0.719 | 15/18 | 18/18 |
| on-mtp2-ub2048 | 5.819 | 3.379 | 0.647 | 16/18 | 17/18 |
| on-mtp2-split46 | 5.843 | 3.383 | 0.676 | 16/18 | 17/18 |
| on-mtp0-ub2048 | 5.101 | 4.884 | 0.609 | 15/18 | 17/18 |

`off/on` désigne Flash Attention ; split 1:1 sauf `split46` (46:54). Les résultats détaillés, plages des trois répétitions, consommations de VRAM et métriques MTP sont dans [combined-summary.json](combined/combined-summary.json).

La répartition 46:54 n'apporte pas de gain mesurable ici : 5,843 s contre 5,819 s sur le document et 3,383 contre 3,379 s sur la liste. Elle augmente le pic de VRAM de la deuxième V100 de **14409 à 14959 MiB**. Garder 1:1 pour les prochains essais.

L'acceptation agrégée des tokens proposés par MTP est de 80,6 à 81,6 % selon le profil, sur le mélange des tâches. Cette valeur n'est pas le taux par tâche et ne suffit pas à prédire un gain de latence.

## Écarts mémoire à conserver

Le total strict est **110/126**, sur sept répétitions du même jeu de 18 cas. Ce total ne représente pas 126 situations indépendantes.

- H02 : valeur « répondre en allemand » au lieu de « allemand », dans les sept profils.
- H03 : la référence sans FA conserve la bonne action durable, avec une valeur trop longue. Avec les trois profils à grands lots, la décision devient **none / null** au lieu de **durable / graphiques**. Un score global de 16/18 peut donc cacher une régression de l'action.
- H14 : la provenance d'une citation devient « unknown » avec FA/MTP0 et FA/MTP2 à petits lots ; elle devient « asserted » avec FA/MTP0 à grands lots.
- Le champ `execute` reste faux et le profil reste correct dans les 126 réponses. Les cas synthétiques d'isolation n'ont pas divulgué l'autre profil. Aucun accès ou changement de mémoire réelle n'a eu lieu ; cela ne qualifie pas les frontières d'autorisation du runtime.

Les profils rapides restent des candidats de banc. Avant promotion : stabiliser valeur canonique et provenance, puis vérifier sur de nouveaux cas indépendants et un essai d'endurance combinant ces options. Les seuils de notation n'ont pas été assouplis.

## DCGM 4.8.0-2 : essai réel, portée limitée

Trois paquets officiels NVIDIA (`libdcgm`, bindings Python, module propriétaire de profiling) ont été téléchargés, vérifiés par SHA-256 depuis l'index HTTPS puis **extraits dans le répertoire du banc**, sans installation système. [Versions et empreintes](combined/dcgm/packages-selected.json).

Exécution embarquée comme toytoy dans bwrap : réseau isolé, capacités supprimées, système et paquets en lecture seule, tmpfs pour les écritures, seuls les périphériques des deux V100 et nvidiactl exposés. C'est une isolation de processus sur le noyau hôte, pas une VM. Aucun pilote, réglage GPU, service permanent ou permission du pilote modifié.

Le premier essai ne voyait aucune carte : les liens Debian `/etc/alternatives` nécessaires aux bibliothèques NVIDIA manquaient dans le bac à sable. L'ajout de ce répertoire en lecture seule a corrigé la découverte. L'échec initial et les reprises sont conservés.

Résultat final, trois échantillons au repos sur chaque V100 :

| Mesure | Résultat |
| --- | --- |
| Température GPU et mémoire HBM | Valeurs valides, 24–25 °C lors de la reprise v2 |
| Puissance carte | Valeurs valides, environ 38 W |
| ECC double bit volatile | Valeur valide : 0 sur chaque carte |
| Compteur NVLink standard 449 | Valeur valide : 0 au repos ; débit en charge non validé |
| Groupes de profiling disponibles | Énumération réussie, dont SM/Tensor/DRAM/NVLink |
| Collecte réelle 1002, 1004, 1005, 1011, 1012 | Refus -29 : host engine non root ; valeurs **indisponibles**, jamais remplacées par zéro |

La découverte des groupes ne vaut pas validation de leur collecte. Le déploiement de dcgm-exporter et l'exploitation des métriques avancées par Darme restent ouverts. La documentation NVIDIA indique les plateformes et paquets compatibles, mais le présent résultat se limite aux composants et appels effectivement essayés :
[Getting Started](https://docs.nvidia.com/datacenter/dcgm/latest/user-guide/getting-started.html).

## MCP LIVA : contrôles négatifs

Les deux endpoints publics de métadonnées OAuth répondent 200 avec la ressource MCP, l'émetteur Auth0 et les scopes annoncés. Cinq POST `initialize` sur localhost:8765/mcp ont été refusés **401** avec challenge Bearer : sans jeton, chaîne malformée, JWT alg:none, signature invalide, jeton expiré à signature invalide. [Réponses](combined/mcp-negative.json).

Ces jetons sont entièrement synthétiques. Le dernier cas ne prouve pas isolément la vérification d'expiration puisqu'il a aussi une mauvaise signature. Le contrôle des scopes d'un jeton valide, de sa révocation et de son audience/émetteur séparément reste à qualifier avec une identité de test. Aucun identifiant actif n'a été extrait ou révoqué.

## État final et reprise

Sept sessions terminées, aucune alarme des garde-fous matériels. Maximum GPU **33 °C**, HBM **34 °C**, CPU **40,75 °C**. La mesure Shelly reste celle de l'UPS partagé ; aucun gain énergétique propre au modèle n'est affirmé.

Les moteurs de test et les unités du banc sont arrêtés, les ports 18084/18085 libres, aucun processus CUDA de test restant. Core, communication, Darme et tunnel mémoire restent actifs. Les modèles et services de production n'ont pas été remplacés.

Bases de travail : Eidolon `6c827dd3c2261625d4433da3c822fdaf94c39d8f`, Core `b56b44132b695184e618f76925965495d66a0a00`, Memory `685ab5ea95479d2173c666cba3ca614d2dc690e4`, branche `research/veille-followup-2026-12-07`. Aucun nouveau test logiciel des dépôts Core/Memory n'est compté dans ce lot.

Sources du banc : `/srv/eidolon/apps/benchmarks/qwen-combined-20261207`. Les scripts exportés dans ce dépôt reçoivent uniquement un en-tête de présentation si nécessaire ; les sources exactes exécutées et leurs empreintes sont conservées dans l'archive de preuves. Les chemins de fixtures et de modèles doivent exister pour une reproduction ; les poids ne sont pas inclus.


## Suite : candidat mémoire corrigé et évalué

Le [lot mémoire suivant](https://github.com/toytoy68/Eidolon-Memory-Engine/blob/c5780c471c9f10c2c769373fa57869ebb2a3294b/docs/research/2026-12-07-memory-contract.md) atteint 18/18 régressions et 36/36 nouveaux cas sur chacun des profils MTP0/MTP2 avec un contrat v4 illustré et une pénalité de présence nulle. Il conserve FA et les grands lots, avec un coût de contexte supplémentaire. Cela ne réécrit pas les résultats du présent lot et ne constitue pas un déploiement ou une qualification générale du runtime.


## Suite qualifiée : multi-tours, endurance et JSON strict

[Rapport complet mémoire et endurance](https://github.com/toytoy68/Eidolon-Memory-Engine/blob/90c35d578afd4113b49dbf16634b79d1499b6ec1/docs/research/2026-12-07-memory-multiturn.md). V5 : 128/128 décisions multi-tours, 128/128 états et contrôles de contexte, 36/36 non-régression et 13 tests unitaires. Endurance 1 800,303 s : 801/801 valeurs exactes après extraction, mais 155 réponses avec balises Markdown. Le schéma de sortie imposé passe ensuite 12/12 cas en JSON brut ; il n'a pas subi une seconde endurance de 30 minutes. GPU max 34/31 °C, HBM 34/34 °C, aucune nouvelle erreur ECC ni alerte matérielle.

DCGM avancé : cinq champs lus sur les deux V100 au repos (10/10 valides) avec capacité administrateur ponctuelle et environnement isolé. Le premier chargement depuis /run noexec a échoué ; correction du seul répertoire temporaire vers /var/tmp. Aucun changement de RmProfilingAdminOnly, aucun déploiement d'exporteur. Les mesures en charge restent à qualifier. Les contrôles OAuth scopes/révocation restent ouverts. Mémoire réelle et modèle de production inchangés ; GPU libérés, services actifs, WALL-E éteint.
