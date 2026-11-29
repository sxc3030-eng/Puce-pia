# Résultats du simulateur PIA

Un utilisateur, conversation de 8 192 jetons, poids en NVFP4, cache KV en FP8.

| Modèle | Matériel | Mémoire | Mots/s simulés (bon logiciel) | Mots/s simulés (prudent) | Estimation papier | Écart (bon logiciel) | Frais+échanges | Lecture entrée (jetons/s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Mistral Small 24B | PIA-1 | 14 Go | 320 | 230 | 170 | +87 % | 4 % | 24700 |
| Mistral Small 24B | PIA-6 | 14 Go | 920 | 650 |  |  | 26 % | 118800 |
| Llama 3.3 70B | PIA-1 | 41 Go | 110 | 80 | 60 | +80 % | 2 % | 8000 |
| Llama 3.3 70B | PIA-6 | 41 Go | 340 | 240 | 190 | +77 % | 19 % | 38500 |
| gpt-oss-120b | PIA-1 | 66 Go | 1280 | 860 | 490 | +162 % | 13 % | 104700 |
| gpt-oss-120b | PIA-6 | 66 Go | 1540 | 1070 |  |  | 40 % | 502500 |
| Qwen3 235B-A22B | 2 × PIA-1 | 133 Go | 320 | 220 | 190 | +67 % | 9 % | 21600 |
| Qwen3 235B-A22B | PIA-6 | 133 Go | 510 | 360 |  |  | 34 % | 103500 |
| Inkling-Small | 2 × PIA-1 | 157 Go | 640 | 450 | 300 | +114 % | 8 % | 52400 |
| Inkling-Small | PIA-6 | 157 Go | 1020 | 720 | 780 | +30 % | 31 % | 251700 |
| Inkling | 5 × PIA-1 | 555 Go | 190 | 140 | 100 | +92 % | 3 % | 14800 |
| Inkling | PIA-6 | 555 Go | 350 | 260 | 290 | +22 % | 15 % | 71100 |

## Contexte long

| Modèle | Matériel | Contexte | Mots/s |
|---|---|---:|---:|
| Llama 3.3 70B | PIA-1 | 2048 | 110 |
| Llama 3.3 70B | PIA-1 | 8192 | 110 |
| Llama 3.3 70B | PIA-1 | 32768 | 100 |
| Llama 3.3 70B | PIA-1 | 131072 | 70 |
| Inkling | PIA-6 | 2048 | 360 |
| Inkling | PIA-6 | 8192 | 350 |
| Inkling | PIA-6 | 32768 | 350 |
| Inkling | PIA-6 | 131072 | 340 |

## Plusieurs utilisateurs (Inkling sur PIA-6)

| Utilisateurs | Mots/s chacun | Mots/s au total |
|---:|---:|---:|
| 1 | 357 | 360 |
| 4 | 170 | 680 |
| 16 | 69 | 1110 |
| 64 | 34 | 2160 |
| 128 | 29 | 3670 |

## Sensibilité aux frais fixes par couche

| Frais (µs) | Modèle | Matériel | Mots/s |
|---:|---|---|---:|
| 1 | gpt-oss-120b | PIA-6 | 1680 |
| 1 | Inkling | PIA-6 | 370 |
| 1 | Llama 3.3 70B | PIA-1 | 110 |
| 2 | gpt-oss-120b | PIA-6 | 1540 |
| 2 | Inkling | PIA-6 | 350 |
| 2 | Llama 3.3 70B | PIA-1 | 110 |
| 5 | gpt-oss-120b | PIA-6 | 1250 |
| 5 | Inkling | PIA-6 | 320 |
| 5 | Llama 3.3 70B | PIA-1 | 100 |
