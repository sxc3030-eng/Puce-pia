# PIA-6 : plans complets (v0.1)

> Puce hypothétique, conception sur papier. Estimations, pas des mesures.

**Six puces de calcul et 768 Go dans un seul boîtier**, pour faire tourner Inkling (≈ 975 G paramètres,
41 G actifs) en entier. Possible, mais tout juste : il faut le plus grand boîtier que TSMC annonce pour 2027
(≈ 9 fois la taille d'une gravure, 12 piles HBM, support de 120 × 120 mm), ≈ 2 kW et un refroidissement liquide.

## A. Est-ce que ça tient ?

| Option | Mémoire | Conso. | Verdict |
|---|---:|---:|---|
| 6 cartes PIA-1 par câble | 768 Go | 2,1 kW | Plus simple, liens lents |
| **PIA-6, un boîtier** | 768 Go | 1,9 kW | **Retenue** : liens 10 × plus rapides |
| Puce de la taille d'une galette | ≈ 44 Go SRAM | > 15 kW | Rejetée : pas de HBM possible |

Copier 6 PIA-1 telles quelles (3 600 mm² de calcul, 24 piles) dépasserait ce que TSMC sait assembler :
on passe à 6 puces de 400 mm² et 12 piles HBM4E de 64 Go.

## B. Architecture

```
        [HBM][HBM]     [HBM][HBM]     [HBM][HBM]
       ┌──────────┐   ┌──────────┐   ┌──────────┐
       │ Calcul 1 │═══│ Calcul 2 │═══│ Calcul 3 │
 [E/S] └────╥─────┘   └────╥─────┘   └────╥─────┘ [E/S]
 PCIe 6┌────╨─────┐   ┌────╨─────┐   ┌────╨─────┐ liens
       │ Calcul 4 │═══│ Calcul 5 │═══│ Calcul 6 │
       └──────────┘   └──────────┘   └──────────┘
        [HBM][HBM]     [HBM][HBM]     [HBM][HBM]
  ═ / ║ : liens puce-à-puce de 4 To/s dans l'interposeur
```

| Une puce de calcul | Valeur |
|---|---|
| Gravure, surface | TSMC N2, 400 mm² |
| Cœurs matriciels | 2 730 (43 grappes) |
| Calcul FP4 / FP8 | 1 600 / 800 TOPS |
| SRAM | 128 Mo |
| Mémoire attachée | 2 × 64 Go HBM4E, 5 To/s |
| Contrôle | 4 RISC-V |
| **Total des 6** | **9 600 TOPS, 768 Go, 30 To/s, 768 Mo SRAM** |

Les 256 experts d'Inkling sont répartis (≈ 43 par puce) ; l'attention et les 2 experts partagés sont découpés entre les 6.

## C. Liens

| Lien | Technologie | Débit | Délai |
|---|---|---:|---:|
| Puce ↔ puce (7 liens) | UCIe dans l'interposeur | 4 To/s | ≈ 20 ns |
| Puce ↔ mémoire | HBM4E | 2,5 To/s par pile | ≈ 100 ns |
| Boîtier ↔ PC | PCIe 6.0 x16 + CXL 3 | 64 Go/s par sens | ≈ 1 µs |
| Boîtier ↔ boîtier | 8 ports série 224 Gb/s | 800 Go/s | ≈ 1 µs |

## D. Énergie et refroidissement

| Poste | Puissance |
|---|---:|
| 6 puces de calcul × 220 W | 1 320 W |
| 12 piles HBM4E × 30 W | 360 W |
| 2 puces d'E/S × 60 W | 120 W |
| Pertes de conversion | 100 W |
| **Total typique** | **1 900 W** |

- Alimentation en 48 V, puis convertisseurs sous les puces vers ≈ 0,75 V (plus de 1 700 A).
- Plaque froide en cuivre, eau ≈ 4 L/min, radiateur 3 × 360 mm.
- Une prise 120 V / 15 A ne suffit pas (≈ 1 440 W en continu) : circuit 240 V ou 20 A dédié.

## E. Produit

1. **Boîtier** 120 × 120 mm, couvercle cuivre.
2. **Module** de 20 couches, format proche OAM, convertisseurs et puce de gestion.
3. **Station** de la taille d'une tour : module, refroidissement, alimentation 2 800 W titane.
4. **Lien au PC** par câble PCIe 6 x16.

## F. Logiciel

Applications → serveur de modèles (extension vLLM / llama.cpp) → convertisseur de poids →
compilateur (répartition des experts) → bibliothèque de noyaux (FP4, attention, MoE, échanges) →
pilote Linux puis Windows → micrologiciel RISC-V.

## G. Vitesse (un utilisateur)

| Modèle | Estimation papier | Simulée (prudent – bon logiciel) |
|---|---:|---:|
| Inkling | 290 mots/s | 260 – 350 |
| Inkling-Small | 780 mots/s | 720 – 1 020 |
| Llama 3.3 70B | 190 mots/s | 240 – 340 |

**Correction après simulation :** avec plusieurs utilisateurs sur Inkling, chacun ralentit vite
(≈ moitié de la vitesse dès 4 utilisateurs, ≈ 29 mots/s chacun à 128 utilisateurs, pour ≈ 3 700 mots/s au total),
parce que plus d'experts différents doivent être lus.

## H. Fabrication et coûts (ordres de grandeur)

| Étape | Durée | Coût |
|---|---|---|
| 1. Architecture et simulateur | 6 mois | 2 à 5 M$ |
| 2. Verilog et vérification | 12 à 18 mois | équipe de 50 à 150 |
| 3. Prototype FPGA, émulation | 6 à 12 mois (en parallèle) | |
| 4. Dessin physique 2 nm | 9 à 12 mois | licences : dizaines de M$ |
| 5. Fabrication (masques) | ≈ 4 mois | 30 à 50 M$ |
| 6. Assemblage du boîtier | 2 à 3 mois | |
| 7. Mise en route et logiciel | 6 à 12 mois | |
| **Total** | **3 à 4 ans** | **500 à 900 M$** |

Coût estimé d'une station en production : **20 000 à 33 000 $**, dont plus de la moitié pour la mémoire.

## I. Risques

1. Piles HBM4E de 64 Go prévues vers 2027-2028 ; avec 48 Go, Inkling ne tient plus.
2. Capacité d'assemblage CoWoS réservée aux grands clients.
3. Rendement : une pièce défectueuse sur 18 et tout le boîtier est perdu.
4. Logiciel : l'hypothèse la plus fragile.

Sources : Tom's Hardware et TrendForce (feuille de route CoWoS de TSMC), blog Hugging Face (Inkling).
