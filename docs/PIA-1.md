# PIA-1 : fiche technique (v0.1)

> Puce hypothétique. Aucun chiffre n'a été mesuré : ce sont des estimations, avec leurs hypothèses.

Une carte PCIe qui génère environ **60 à 500 mots par seconde** avec les grands modèles ouverts.
Pour générer du texte, ce qui compte n'est pas le calcul mais la **vitesse de lecture de la mémoire** :
la puce met donc 128 Go de HBM4 à 8 To/s juste à côté du calcul.

## Fiche technique

| Élément | Valeur | Ce que ça veut dire |
|---|---|---|
| Gravure | TSMC N2 (calcul), N3 (E/S) | Procédé le plus dense ; l'E/S n'en a pas besoin |
| Construction | Chiplets sur interposeur CoWoS-L | Meilleur rendement qu'une puce géante |
| Puce de calcul | ≈ 600 mm² | Sous la limite d'une gravure (≈ 830 mm²) |
| Cœurs matriciels | 4 096, en 64 grappes | Multiplications de matrices (≈ 90 % du travail) |
| Formats | FP4 (MXFP4/NVFP4), FP6, FP8, BF16 | Moins de bits = moins de mémoire lue = plus rapide |
| Calcul | 2 000 TOPS FP4, 1 000 FP8, 250 BF16 | Lit un long texte d'entrée en 1 à 2 s |
| Moteur d'attention | 64 unités exponentielle/softmax | Accélère l'attention |
| SRAM | 256 Mo (≈ 100 mm²) | Tampons et petit modèle « brouillon » |
| Mémoire | 128 Go HBM4, 4 piles, 8 To/s | Modèle et cache KV |
| Contrôle | 8 cœurs RISC-V 64 bits | Planification sans le CPU du PC |
| Liaison PC | PCIe 6.0 x16 + CXL 3, 64 Go/s par sens | Charge 40 Go en ≈ 0,6 s |
| Liens puce-à-puce | 4 ports × 400 Go/s | Relier 2 à 8 cartes |
| Consommation | 350 W typique, 400 W max | Comme une grosse carte graphique |
| Format | Carte PCIe double largeur | PC de bureau (Intel Core Ultra) |

## Schéma de blocs

```
┌──────────────────────────── Puce de calcul N2 (≈ 600 mm²) ────────────────────────────┐
│  Contrôleurs HBM4 ×2 (piles 1-2)            Contrôleurs HBM4 ×2 (piles 3-4)            │
│  ───────────────────── Réseau interne maillé, ≈ 16 To/s ─────────────────────────────  │
│  [ 64 grappes de cœurs matriciels FP4/FP8 — 2 000 TOPS ]   [ Moteur d'attention ]      │
│  [ SRAM 256 Mo ]   [ Gestion du cache KV paginé ]   [ Routeur MoE ]   [ Vecteurs ]     │
│  [ 8 × RISC-V ]                                                                        │
└──────────────────────── Lien vers la puce d'E/S (PCIe 6 / CXL 3) ─────────────────────┘
```

Surface estimée : cœurs matriciels ≈ 250 mm², SRAM ≈ 100, interfaces HBM ≈ 80, attention/vecteurs ≈ 60,
réseau et contrôle ≈ 40, reste ≈ 70.

## Sept choix de conception pour les modèles de langage

1. **Plus de mémoire, moins de calcul** : ≈ 250 opérations par octet lu (contre > 1 000 sur les puces de serveur).
2. **FP4 natif avec mise à l'échelle par bloc** (16 ou 32 valeurs) : moitié moins de mémoire qu'en FP8.
3. **Moteur d'attention dédié** : exponentielle et softmax en matériel, attention par tuiles en SRAM.
4. **Cache KV paginé et compressé** (FP8/FP4) : 128 000 jetons de contexte sans gaspillage.
5. **Routeur MoE matériel** : choix des experts et préchargement de leurs poids.
6. **Décodage spéculatif en SRAM** : un modèle brouillon (≤ 400 M paramètres) propose, le grand vérifie.
7. **Liens puce-à-puce intégrés** pour dépasser 128 Go.

## Estimations papier (un utilisateur)

Méthode : débit utile (70 % de 8 To/s) ÷ poids actifs en FP4, puis 60 % de ce plafond. 1 jeton ≈ 0,7 mot.

| Modèle | Actifs | Taille FP4 | Tient ? | Mots/s estimés |
|---|---:|---:|---|---:|
| Mistral Small 24B | 24 G | 14 Go | Oui | ≈ 170 |
| Llama 3.3 70B | 70 G | 39 Go | Oui | ≈ 60 |
| gpt-oss-120b | 5,1 G / 117 G | 66 Go | Oui | ≈ 490 |
| Qwen3 235B | 22 G / 235 G | 132 Go | Non, 2 puces | ≈ 190 |

Le simulateur (étape 2) trouve des vitesses de 1,2 à 2,6 fois plus élevées avec un bon logiciel :
ces estimations étaient prudentes. Voir [`../simulateur/resultats.md`](../simulateur/resultats.md).

## Comparaison (chiffres publics approximatifs)

| Puce | Mémoire | Débit | FP4 dense | Conso. | Llama 70B |
|---|---:|---:|---:|---:|---:|
| **PIA-1 (hypothétique)** | 128 Go | 8 To/s | 2 000 TOPS | 350 W | ≈ 60 mots/s |
| NVIDIA RTX 5090 | 32 Go | 1,8 To/s | ≈ 1 700 | 575 W | ne tient pas |
| NVIDIA H100 SXM | 80 Go | 3,35 To/s | — | 700 W | ≈ 14 mots/s (FP8) |
| NVIDIA B200 | 180-192 Go | 8 To/s | ≈ 9 000 | 1 000 W | ≈ 60 mots/s |

PIA-1 ne bat pas les puces de serveur en calcul brut : elle vise la même vitesse de génération
pour un utilisateur, à bien plus faible consommation, dans un PC.
