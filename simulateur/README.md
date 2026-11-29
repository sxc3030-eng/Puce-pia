# Simulateur PIA (étape 2)

Ce simulateur vérifie les vitesses annoncées dans les fiches **PIA-1** et **PIA-6**.
Il calcule, jeton par jeton et couche par couche, combien d'octets la puce doit lire,
combien d'opérations elle doit faire, et combien de temps prennent les échanges entre puces.

## Lancer

Python 3.9 ou plus récent, aucune bibliothèque à installer.

```
python3 lancer.py
```

Ça affiche les résultats et écrit `resultats.md` et `resultats.json`.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `modeles.py` | Les 6 modèles décrits couche par couche (couches, largeur, têtes, experts…) |
| `puces.py` | PIA-1, plusieurs cartes PIA-1 en série, PIA-6 |
| `simulateur.py` | Le moteur : mémoire, calcul, frais fixes, échanges, tirage des experts |
| `lancer.py` | Lance toutes les expériences et écrit les résultats |

## Ce que le simulateur prend en compte

- Les poids réellement lus à chaque jeton : attention, FFN ou experts choisis, matrice de sortie.
- Le cache KV, avec l'attention à fenêtre glissante (gpt-oss, Inkling).
- Le calcul, pour savoir quand la puce cesse d'attendre la mémoire.
- Des frais fixes par couche (lancement et synchronisation).
- Pour la PIA-6 : le découpage sur 6 puces, 2 échanges par couche sur les liens de 4 To/s,
  et le **déséquilibre des experts**. Les experts choisis sont tirés au hasard et la puce
  qui en reçoit le plus ralentit toutes les autres.
- Pour plusieurs cartes PIA-1 : les couches passent d'une carte à l'autre, l'une après l'autre.

## Hypothèses (modifiables en haut de `simulateur.py`)

| Hypothèse | Bon logiciel | Prudent |
|---|---:|---:|
| Part du débit mémoire obtenue | 80 % | 60 % |
| Frais fixes par couche | 2 µs | 5 µs |
| Poids | NVFP4, 0,56 octet/paramètre | idem |
| Cache KV | FP8 | idem |
| 1 jeton | 0,7 mot | idem |

## Limites honnêtes

- Ce n'est pas une simulation au niveau des transistors : c'est un modèle de temps (« roofline ») couche par couche.
- Le choix des experts est tiré au hasard de façon uniforme. Les vrais modèles préfèrent certains experts,
  ce qui peut rendre le déséquilibre pire (ou meilleur, si on place bien les experts).
- Pour Inkling (grand), le nombre de couches et la largeur ne sont pas publiés : ils sont supposés
  (60 couches, largeur 7168), puis calés pour retrouver 975 milliards de paramètres au total et environ 41 milliards actifs.
  Le simulateur trouve 555 Go en NVFP4 au lieu des environ 600 Go annoncés (une partie du vrai fichier reste sans doute en BF16).
- Pas de décodage spéculatif : il pourrait ajouter un gain de 1,5 à 2,5 fois.
