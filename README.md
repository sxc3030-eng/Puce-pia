# PIA : une puce pensée pour faire tourner les grands modèles de langage

PIA est un projet de **conception sur papier** de puces d'accélération d'IA, optimisées pour la
génération de texte par les grands modèles de langage (transformeurs denses et MoE).

> **À lire d'abord.** Ces puces n'existent pas. Rien n'a été gravé, fabriqué ni mesuré.
> Tous les chiffres sont des **estimations** calculées à partir d'hypothèses écrites noir sur blanc
> dans les documents et dans le code. Les chiffres des puces du marché et des modèles viennent
> de sources publiques, cités à titre de comparaison.

## Les deux puces

| | PIA-1 | PIA-6 |
|---|---|---|
| Forme | Carte PCIe pour PC | Station à côté du PC (câble PCIe 6) |
| Puces de calcul | 1 × 600 mm², TSMC N2 | 6 × 400 mm², TSMC N2, un seul boîtier |
| Mémoire | 128 Go HBM4, 8 To/s | 768 Go HBM4E, 30 To/s |
| Calcul FP4 dense | 2 000 TOPS | 9 600 TOPS |
| Consommation | ≈ 350 W | ≈ 1,9 kW, refroidissement liquide |
| Cible | Modèles jusqu'à ≈ 120 G paramètres | Modèles de ≈ 1 000 G paramètres (Inkling) |

## Vitesses simulées (un utilisateur, mots par seconde)

Plage : scénario prudent → scénario « bon logiciel ». Voir [`simulateur/resultats.md`](simulateur/resultats.md).

| Modèle | Matériel | Mots/s simulés | Estimation papier |
|---|---|---:|---:|
| Mistral Small 24B | PIA-1 | 230 – 320 | 170 |
| Llama 3.3 70B | PIA-1 | 80 – 110 | 60 |
| gpt-oss-120b | PIA-1 | 860 – 1 280 | 490 |
| Qwen3 235B-A22B | 2 × PIA-1 | 220 – 320 | 190 |
| Inkling-Small | PIA-6 | 720 – 1 020 | 780 |
| Inkling | PIA-6 | 260 – 350 | 290 |

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| [`docs/PIA-1.md`](docs/PIA-1.md) | Fiche technique de la PIA-1 : architecture, schéma de blocs, choix de conception |
| [`docs/PIA-6.md`](docs/PIA-6.md) | Plans de la PIA-6 : boîtier, liens, énergie, produit, logiciel, fabrication, coûts, risques |
| [`simulateur/`](simulateur/) | Simulateur Python couche par couche (aucune dépendance) |
| [`pages/`](pages/) | Les mêmes documents en pages HTML illustrées (à ouvrir dans un navigateur) |

## Lancer le simulateur

```
cd simulateur
python3 lancer.py
```

## Et Claude ?

Le projet est né de la question « peut-on optimiser une puce pour faire tourner Claude ? ».
Les poids et la taille de Claude ne sont pas publics : la puce est donc optimisée pour la même
famille de modèles et testée sur des modèles ouverts de tailles connues.

## Prochaines étapes

1. ✅ Fiches techniques (PIA-1, PIA-6)
2. ✅ Simulateur Python
3. Cœur matriciel FP4 en Verilog, testé sur FPGA
4. Dossier investisseurs

## Licence

Code et documents sous [licence MIT](LICENSE). Conçu avec l'aide de Claude (Anthropic).
