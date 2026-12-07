# Qwen4 / Volta — suivi exécuté le 7 décembre 2026

## Décision

**Flash Attention apporte un gain utile sur les longs documents. Le patch Volta testé n'apporte pas de bénéfice supplémentaire établi.**
Conserver le moteur amont comme référence ; le profil accéléré reste un candidat de test, sans déploiement automatique.

La clôture de la première campagne est réconciliée dans [QWEN4-FINAL-BASELINE.md](QWEN4-FINAL-BASELINE.md). Les résultats intermédiaires de 09:40 restent conservés comme historique.

## Conditions

Qwen4-35B-A3B UD-Q4_K_XL, même modèle et même SHA llama.cpp `6606b17dd38199a6320ea788536ab14007ebe60c`. CUDA 12.9, sm70, deux V100 SXM2 16 Go à 200 W, split 1:1, tables en RAM, MTP désactivé, texte seulement, température 0, seed 42. Aucun modèle distant.

Compilation séparée du patch `nbatch_V2 64 → 128` pour la ligne Volta DKQ=DV=256/ncols=64 ; compilation réussie en 611,4 s. Le code original est resté intact. Le modèle expose 16 têtes Q, 2 têtes KV, dimensions K/V 256. Les journaux confirment FA enabled/disabled. La sélection précise du kernel modifié n'a pas été tracée par un profiler CUDA : **pas de preuve directe que cette ligne domine notre charge**.

Une même extraction de trois repères est répétée trois fois par configuration. Pour le petit contexte, trois requêtes avec réutilisation du prompt complètent les trois requêtes sans cache. La charge varie par longueur, sans changer les poids ni le prompt entre profils d'une longueur donnée. Il s'agit de médianes de temps total de réponse, pas de débits directement comparables à un autre modèle/benchmark.

## Flash Attention et longueur

| Document, hors enveloppe chat | Contexte configuré | FA OFF | FA ON | FA ON + patch | Réponses conformes |
|---|---:|---:|---:|---:|---:|
| 6 099 tokens (6 122 avec enveloppe) | 8 192 | 4,253 s | 4,104 s | 4,082 s | 3/3 par profil sans cache |
| 12 285 tokens | 16 384 | 7,810 s | 7,276 s | 7,257 s | 3/3 par profil |
| 49 152 tokens | 65 536 | **38,207 s** | **29,266 s** | 29,498 s | 3/3 par profil |

FA ON réduit ici le temps d'environ **3,5 %, 6,8 % et 23,4 %** respectivement. Le patch gagne environ 0,5 % sur le petit cas mais perd environ 0,8 % sur le grand : écart trop faible/incohérent pour justifier une variante maintenue séparément. Ce résultat ne réfute pas le [ticket tiers](https://github.com/ggml-org/llama.cpp/issues/32810), qui porte sur une autre configuration.

Le retour de contrôle OFF à petit contexte donne 4,260 s, proche des 4,253 s initiaux. Les requêtes sans cache déclarent zéro token en cache ; les répétitions chaudes réutilisent 6 118 tokens et tournent autour de 0,91–0,94 s. C'est un gain de réutilisation du prompt, pas un gain intrinsèque du kernel.

## Cache KV et taille des lots

| FA ON, petit document | Batch / microbatch | Médiane sans cache | Réponses conformes |
|---|---:|---:|---:|
| KV F16 | 256 / 128 | 4,104 s | 6/6, froid + chaud |
| KV Q8_0 | 256 / 128 | 4,154 s | 6/6 |
| KV F16 | 2 048 / 512 | 3,231 s | 6/6 |
| KV F16 | 2 048 / 2 048 | **3,088 s** | 6/6 |

Le réglage combiné FA ON / batch 2048 / microbatch 2048 est **27,4 % plus rapide que la référence OFF 256/128** sur ce cas. Cela cumule plusieurs changements ; seule la comparaison 512 → 2048 isole le microbatch, avec un gain d'environ 4,4 % à batch identique.

Q8 ne gagne pas de vitesse ici et économise seulement environ 42/38 Mio de VRAM sur les deux cartes à ce contexte. Le microbatch 2048 augmente les pics VRAM par rapport à 128, d'environ 624/430 Mio. Aucune conclusion universelle sur Q8 aux contextes plus grands.

Trois sondes de distribution du premier token conservent le même choix top-1 dans tous les profils. Écart absolu maximal de probabilité sur les IDs communs du top-10 : environ **0,024 avec FA**, **0,112 avec KV Q8**, contre zéro pour le contrôle OFF répété. Ce petit échantillon ne démontre ni équivalence numérique complète ni maintien de qualité générale. Les 60 extractions documentaires du lot sont conformes.

## Délégation locale

Le [rapport Memory Engine](https://github.com/toytoy68/Eidolon-Memory-Engine/blob/research/veille-followup-2026-12-07/docs/research/2026-12-07-executed-memory-delegation.md) contient les corpus, décisions et erreurs.

Après clarification du contrat et sur 18 cas nouveaux : Qwen choisit 18/18 bonnes actions, avec 16/18 objets entièrement conformes ; Gemma3:4b obtient 11/18 bonnes actions et 7/18 objets conformes. Les deux erreurs Qwen portent sur la forme canonique des valeurs. Ces résultats n'évaluent pas Gemma4.

Une proposition de test produite par Qwen échoue d'abord car elle suppose une fixture pytest absente. Après retour de l'erreur, Qwen corrige le fichier ; **le test réparé passe** après revue. Codex orchestre cette boucle : ce n'est pas encore une mission autonome du moteur Core, et aucune écriture de mémoire ou permission n'est confiée au modèle.

## AgentPerf local

Source `ArtificialAnalysis/aa-agentperf-local`, commit `e1258d8a266d482d94fa58cba4c5df0135d1ffd3`, version 0.4.0, environnement Python séparé et dépendances figées dans les preuves.

Premier essai bloqué par l'absence du tokenizer o200k_base lorsque le client n'a accès qu'au loopback. Le fichier public est ensuite préchargé (SHA `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`), sans ouvrir le réseau du benchmark. Le second essai reste sous `IPAddressDeny=any` / `IPAddressAllow=localhost`.

**aa-mini-v1 : 6/6 tours réussis, zéro échec, environ 22,015 s**, 1 536 tokens de sortie comptés par le serveur. Premier token médian ~325 ms ; débit bout en bout indiqué ~69,91 tok/s. Aucun appel de commande rejoué, aucun envoi de résultats externe.

Le contexte observé est 8 192 ; l'outil classe correctement le run comme réduit et non comparable au benchmark complet à 65 536. Le précontrôle ignore_eos reste indéterminé, mais les six tours atteignent leur longueur sans avertissement de sortie courte. **Ce replay mesure la vitesse, pas la qualité ni l'autonomie de l'agent.**

## État final et limites

19 sessions surveillées, aucun déclenchement de garde. Maxima des sessions : GPU 36/33 °C, HBM 39/39 °C, CPU 46,75 °C. Plafonds 200 W inchangés. Les services habituels Core, communication, Darme et tunnel mémoire sont actifs ; les ports isolés 18084/18085 sont fermés et les V100 sont libérées. WALL-E n'a pas été sollicité.

La mesure Shelly reste celle de l'installation partagée en amont de l'onduleur ; aucun chiffre d'énergie propre au seul modèle n'est affirmé ici. Les journaux et télémétries sont archivés avec les premières tentatives en échec.

Restent à qualifier avant adoption générale : vision et MTP combinés avec FA, autres répartitions GPU, taille des lots sur de longs contextes, qualité sur davantage de tâches et cas limites. Le placement RAM reste celui de la référence ; aucune prétention de comparaison PLE tout-GPU. DCGM réel et OAuth/MCP complet restent des essais d'intégration distincts, suivis dans le dépôt Core.

## Reproduction

Sources et prompts dans `scripts/`, patch dans `volta.patch`, résultats détaillés dans `volta-summary.json`. Les scripts conservent les chemins de ce banc et le modèle local existant. Toute reprise doit créer de nouveaux dossiers/unités pour ne pas écraser les preuves. Les poids, runtimes et corpus de production ne sont pas redistribués.


## Complément : profils combinés, MCP et DCGM

Voir [les résultats du lot suivant](COMBINED-RESULTS.md) : 308 requêtes évaluées, compromis MTP/document, régression de décision mémoire avec les grands lots, lecture DCGM de base et limites des contrôles OAuth. Ce complément ne remplace pas les mesures ci-dessus.
