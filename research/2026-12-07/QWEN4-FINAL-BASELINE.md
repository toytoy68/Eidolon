# Référence Qwen4 clôturée — 7 décembre 2026

Le suivi réalisé à 09:40–09:45 était un instantané intermédiaire. Il est conservé comme historique, sans servir de classement final.

## Référence figée

Phases A à E terminées. Rapport final : `Qwen4-Eidolon-campagne-complete-2026-12-07.md`.
SHA-256 : `b17b13d2dd69b73f48cfeaa6f8d5105340693ee47d82ac0a0eab560110f22cdc`.
Archive des preuves : `8d350e2dc895300aea6a00a27eb9efd7bf6b9536fd517d972171bc0c13015538`.
Ces deux empreintes ont été relues avant le nouveau lot.

- Qwen4-35B-A3B UD-Q4_K_XL, llama.cpp `6606b17dd38199a6320ea788536ab14007ebe60c`, CUDA 12.9, sm70, deux V100 16 Go à 200 W chacune.
- Attention flash désactivée, placement des tables en RAM ; contextes configurés 8 192 à 65 536, environ 49 141 tokens documentaires au plus haut palier. Trois réponses conformes par palier.
- MTP2 validé sur les cas de la campagne ; le gain de 34 % d'un microtest déterministe n'est pas une accélération universelle.
- B4 : Qwen rapide 3/3 correctifs fonctionnels et minimaux. Qwen raisonnement 3/3 fonctionnels, 1/3 minimal. Les premières erreurs de banc ne valent pas résultats finaux.
- Vision synthétique fixe : 10/10 pour Qwen et Gemma4 ; WALL-E reste éteint cette semaine.
- Endurance 30 min 09 s : 227/243 contrats conformes, dont HP/HC 49/61. La calculatrice arithmétique seule ne résout pas la classification métier.
- Aucun déclenchement de garde ; maxima de la campagne : GPU 36 °C, HBM 45 °C, CPU 46,5 °C.

## Corrections de mesure à conserver

Le banc a corrigé les retours d'outils Ollama (`tool_name`) et la lecture de fichiers sans ajout d'un saut de ligne. Les cas concernés ont été rejoués, les originaux conservés. Les contrôles documentaires, de polarité vocale et d'artefacts ont fait l'objet de corrections documentées ; fonctionnalité et minimalité restent séparées.

Les anciens 37/45 et 2/6 du suivi matinal ne sont donc pas des résultats consolidés. La référence de production Gemma3:4b n'avait pas les mêmes capacités d'outils ; elle ne permet pas de classer équitablement les agents.

## Suite

La campagne originale n'est pas relancée ni réécrite. Les expériences Flash Attention sont dans un nouveau dossier et font l'objet de [VOLTA-RESULTS.md](VOLTA-RESULTS.md). Aucune promotion de modèle, modification de pilote ou intégration en production ne découle automatiquement de ces tests.
