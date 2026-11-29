"""Lance toutes les simulations et écrit les résultats.

Utilisation :  python3 lancer.py
Résultats   :  resultats.md et resultats.json dans le même dossier.
"""
import contextlib
import json
import os
import simulateur as S
from modeles import MODELES
from puces import PIA6, cartes_pia1

ICI = os.path.dirname(os.path.abspath(__file__))

# Estimations « sur papier » publiées dans les fiches PIA-1 et PIA-6 (mots/s)
ESTIMATIONS = {
    ("Mistral Small 24B", "PIA-1"): 170,
    ("Llama 3.3 70B", "PIA-1"): 60,
    ("gpt-oss-120b", "PIA-1"): 490,
    ("Qwen3 235B-A22B", "PIA-1"): 190,
    ("Inkling-Small", "PIA-1"): 300,
    ("Inkling", "PIA-1"): 100,
    ("Llama 3.3 70B", "PIA-6"): 190,
    ("Inkling-Small", "PIA-6"): 780,
    ("Inkling", "PIA-6"): 290,
}


@contextlib.contextmanager
def prudent():
    """Scénario prudent : logiciel moins bien optimisé que prévu."""
    ancien = (S.EFF_MEMOIRE, S.FRAIS_COUCHE)
    S.EFF_MEMOIRE, S.FRAIS_COUCHE = 0.60, 5e-6
    try:
        yield
    finally:
        S.EFF_MEMOIRE, S.FRAIS_COUCHE = ancien


def r(x, pas=10):
    return int(round(x / pas) * pas)


def main():
    lignes, donnees = [], {"principal": [], "contexte": [], "utilisateurs": [], "sensibilite": []}
    for m in MODELES:
        k = S.cartes_minimum(m)
        for nom_conf, puce in [("PIA-1", cartes_pia1(k)), ("PIA-6", PIA6)]:
            res = S.simuler(m, puce)
            with prudent():
                res_p = S.simuler(m, puce)
            est = ESTIMATIONS.get((m.nom, nom_conf))
            d = dict(modele=m.nom, config=nom_conf, materiel=puce.nom,
                     tient=res.tient, memoire_go=round(res.memoire_utilisee / 1e9),
                     jetons_s=round(res.jetons_s), mots_s=r(res.mots_s()),
                     mots_s_prudent=r(res_p.mots_s()),
                     estimation=est,
                     ecart=None if not est else round(100 * (res.mots_s() / est - 1)),
                     part_echanges=round(100 * res.part_echanges),
                     lecture_entree=r(S.lecture_entree(m, puce), 100))
            donnees["principal"].append(d)

    # contexte long : Llama 70B sur PIA-1, Inkling sur PIA-6
    from puces import PIA1
    for m, puce in [(MODELES[1], PIA1), (MODELES[5], PIA6)]:
        for c in [2048, 8192, 32768, 131072]:
            res = S.simuler(m, puce, contexte=c)
            donnees["contexte"].append(dict(modele=m.nom, materiel=puce.nom, contexte=c,
                                            mots_s=r(res.mots_s()), tient=res.tient))
    # plusieurs utilisateurs : Inkling sur PIA-6
    for u in [1, 4, 16, 64, 128]:
        res = S.simuler(MODELES[5], PIA6, utilisateurs=u, tirages=10)
        donnees["utilisateurs"].append(dict(utilisateurs=u, mots_s_chacun=r(res.mots_s(), 1),
                                            mots_s_total=r(res.debit_total * 0.7),
                                            tient=res.tient))
    # sensibilité aux frais fixes par couche
    for f in [1e-6, 2e-6, 5e-6]:
        S.FRAIS_COUCHE = f
        for m, puce in [(MODELES[2], PIA6), (MODELES[5], PIA6), (MODELES[1], cartes_pia1(1))]:
            res = S.simuler(m, puce)
            donnees["sensibilite"].append(dict(frais_us=f * 1e6, modele=m.nom,
                                               materiel=puce.nom, mots_s=r(res.mots_s())))
    S.FRAIS_COUCHE = 2e-6

    with open(os.path.join(ICI, "resultats.json"), "w") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=1)

    out = ["# Résultats du simulateur PIA", "",
           "Un utilisateur, conversation de 8 192 jetons, poids en NVFP4, cache KV en FP8.", "",
           "| Modèle | Matériel | Mémoire | Mots/s simulés (bon logiciel) | Mots/s simulés (prudent) | Estimation papier | Écart (bon logiciel) | Frais+échanges | Lecture entrée (jetons/s) |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for d in donnees["principal"]:
        tient = "" if d["tient"] else " (ne tient pas)"
        est = "" if d["estimation"] is None else d["estimation"]
        ec = "" if d["ecart"] is None else f'{d["ecart"]:+d} %'
        out.append(f'| {d["modele"]} | {d["materiel"]}{tient} | {d["memoire_go"]} Go | {d["mots_s"]} | {d["mots_s_prudent"]} | {est} | {ec} | {d["part_echanges"]} % | {d["lecture_entree"]} |')
    out += ["", "## Contexte long", "", "| Modèle | Matériel | Contexte | Mots/s |", "|---|---|---:|---:|"]
    out += [f'| {d["modele"]} | {d["materiel"]} | {d["contexte"]} | {d["mots_s"]} |' for d in donnees["contexte"]]
    out += ["", "## Plusieurs utilisateurs (Inkling sur PIA-6)", "", "| Utilisateurs | Mots/s chacun | Mots/s au total |", "|---:|---:|---:|"]
    out += [f'| {d["utilisateurs"]} | {d["mots_s_chacun"]} | {d["mots_s_total"]} |' for d in donnees["utilisateurs"]]
    out += ["", "## Sensibilité aux frais fixes par couche", "", "| Frais (µs) | Modèle | Matériel | Mots/s |", "|---:|---|---|---:|"]
    out += [f'| {d["frais_us"]:g} | {d["modele"]} | {d["materiel"]} | {d["mots_s"]} |' for d in donnees["sensibilite"]]
    with open(os.path.join(ICI, "resultats.md"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
