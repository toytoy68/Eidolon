# Qwen4 / V100 — suivi et confrontation aux retours GitHub (7 décembre 2026)

**Observation en lecture seule sur Eidolon-OS à 09:40–09:45 Europe/Paris.** Campagne vivante ; ne pas relancer, suspendre, corriger ou mettre à jour le moteur pendant l'essai. Les résultats décrivent l'état observé et non la fin des tests.

## Contrôle effectué

- Hôte `eidolon-os` accessible ; orchestrateur `eidolon-qwen4-full-master2-20261207.service` **active/running** depuis 08:58:33.
- Répertoire réel `/srv/eidolon/apps/benchmarks/qwen4-20261207/full-20261207` ; `campaign-state.json` annonçait `production-reference/running`, tandis que le log du sous-test `phase-production-reference.log` contenait déjà `PRODUCTION_REFERENCE_COMPLETE` : le sous-processus de récupération/phase suivante n'est pas nécessairement terminé. Ne pas traiter les fichiers intermédiaires comme un bilan final.
- Télémétrie instantanée : GTX 1060 2 Mio / 0 %, V100 GPU 1 ~9206 Mio / 95 % / 195,39 W / 35°C, V100 GPU 2 ~1 Mio / 0 % / 38,27 W / 24°C. Caps V100 : 200 W chacune. Ces températures ne sont **pas des maxima sur l'ensemble de la campagne**.
- `phase-a.json` : contexte 8192, 16384, 32768 et 65536, 3/3 tests marqués passed à chaque palier ; trois configurations MTP, 3/3 chacune. Vérifier le contexte réellement *consommé*, la qualité et les réglages avant qualification.
- `phase-b.json` : en excluant les répétitions exploratoires (rep=-1), Qwen 37/45 succès stricts, Gemma 30/45 (34/45 de contenu correct). Ces décomptes mélangent familles de tâche et configurations : **ne pas déduire une supériorité générale**.
- `phase-c.json` : 2/6 succès par moteur sur B4 ; une erreur d'outil Qwen, cinq Gemma. Scénarios de réparation de code à examiner. 
- `phase-production-reference.json` : 24/45 strictement réussis sur Gemma3 de production, `tool_capability=false` pour 45 cas ; référence non équivalente à une comparaison « outils autorisés identiques ».
- Premier smoke-test API `native-api-smoke.json` a échoué (`copied_exactly=false`) ; second `native-api-smoke-v2.json` passe les trois critères. L'unité systemd de la première tentative reste en failed — ne pas masquer l'historique.
- Aucun fichier `a1-guard-trip.json` trouvé au contrôle. N'est pas une garantie d'absence de tout incident logiciel.

## Concordance avec GitHub

[Report #33899](https://github.com/ggml-org/llama.cpp/discussions/33899), 6 décembre : 2×V100 SXM2 16 GiB, Qwen4-35B-A3B UD-Q4_K_M, CUDA 12.8, llama.cpp b12971, Flash Attention ON, cache KV Q8_0, split 46/54, PLE en RAM, MTP OFF. Sur une seule requête de 7926 tokens : 67,81 tok/s prompt et 61,41 tok/s génération. Le contexte de 344064 était configuré, pas testé intégralement.

Chez Eidolon : 2×V100 SXM2 16 GiB NVLink ; UD-Q4_K_XL (donc comparaison non iso-modèle), CUDA 12.9, SHA moteur 6606b17dd38199a6320ea788536ab14007ebe60c, Flash Attention OFF au premier lot, MTP OFF initialement, 68–80 tok/s au premier lot selon profil. Les tests A étendent ensuite contexte et MTP. Pas de comparaison directe des débits : moteurs, quantifications, conditions, cache et longueurs de sortie diffèrent.

[Ticket #32810](https://github.com/ggml-org/llama.cpp/issues/32810) : une régression Volta Flash Attention sur certaines formes DKQ=DV=256, avec patch ciblé `nbatch_V2` 64→128, documentée sur configurations V100. Les gains sont des résultats **tiers** et ne sont pas automatiquement transposables à Qwen4/UD-Q4_K_XL ni au mode Flash Attention OFF de la première campagne.

## Décisions et études ultérieures — pas d'exécution concurrente

**Après clôture, sauvegarde et vérification de la campagne en cours seulement :**
1. Archiver la version exacte, les hashes, paramètres et indicateurs du cycle actuel comme baseline ; traiter les tests qui ont échoué, notamment JSON non strict et réparations B4.
2. Préparer sur compilation **séparée** la comparaison Flash Attention OFF / ON / ON+patch Volta ; contrôler que la ligne de kernel modifiée est bien activée pour le modèle, comparer justesse numérique et débit prefill à cache froid/chaud.
3. Isoler variables : répartition GPU, PLE en RAM, KV Q8 vs autre, contexte réellement traité, MTP OFF/ON, microbatch 512 vs 2048 et 1 requête vs conversations successives ; ne pas cumuler les changements dans une même comparaison.
4. Si stabilité et isolation confirmées, étudier AA-AgentPerf-Local en mode local avec prompts synthétiques, aucune publication cloud. Mesurer durée d'une mission complète et énergie (Shelly multipériphérique = énergie de prise, pas énergie imputable au seul Qwen).
5. Avant toute montée en puissance, fixer seuils ECC/Xid, températures, mémoire GPU, durée et politique de rollback. Ne pas ajouter de jobs GPU pendant le cycle en cours.

**Aucun remplacement de Gemma, déploiement, modification de pilotes, WOL ou reconfiguration matérielle autorisé par cette étude.**


## Mise à jour après clôture et nouveau lot

Cet instantané de 09:40 est historique. Voir [la référence finale vérifiée](QWEN4-FINAL-BASELINE.md), puis [les nouveaux résultats Volta et délégation locale](VOLTA-RESULTS.md). La campagne originale est terminée ; ses résultats intermédiaires ne constituent pas le classement final.
