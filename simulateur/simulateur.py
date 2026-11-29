"""Simulateur de génération de texte, couche par couche.

Pour chaque jeton généré, on parcourt les couches du modèle et on calcule :
  - les octets lus en mémoire (poids des matrices utilisées + cache KV),
  - les opérations de calcul,
  - le temps = max(temps mémoire, temps calcul) + frais fixes + échanges entre puces.
Pour les modèles MoE, le choix des experts est tiré au hasard (Monte-Carlo) :
on voit ainsi quelle puce reçoit le plus d'experts et ralentit les autres.
"""
import random
from dataclasses import dataclass

# --- hypothèses générales (modifiables) -------------------------------------
OCTETS_POIDS = 0.5625      # FP4 + un facteur d'échelle par bloc de 16 (NVFP4)
OCTETS_KV = 1.0            # cache KV en FP8
OCTETS_ACTIV = 2.0         # activations échangées en BF16
EFF_MEMOIRE = 0.80         # part du débit HBM réellement obtenue en lecture continue
EFF_CALCUL = 0.60          # part du calcul de pointe réellement utilisée
FRAIS_COUCHE = 2e-6        # s : lancement et synchronisation des noyaux, par couche
ECHANGES_PAR_COUCHE = 2    # PIA-6 : échanges collectifs par couche (attention, experts)
MARGE_MEMOIRE = 0.92       # part de la mémoire utilisable (le reste : système, tampons)


@dataclass
class Resultat:
    jetons_s: float            # jetons par seconde pour UN utilisateur
    debit_total: float         # jetons par seconde, tous utilisateurs confondus
    part_memoire: float        # part du temps limitée par la mémoire
    part_echanges: float       # part du temps passée en frais et échanges
    tient: bool
    memoire_utilisee: float

    def mots_s(self, mots_par_jeton=0.7):
        return self.jetons_s * mots_par_jeton


def memoire_necessaire(m, contexte, utilisateurs):
    poids = m.p_total() * OCTETS_POIDS
    kv = 0
    for i in range(m.couches):
        long = contexte if m.couche_globale(i) else min(contexte, m.fenetre)
        kv += long * m.kv_par_jeton_couche(OCTETS_KV)
    return poids + kv * utilisateurs


def _experts_par_puce(m, utilisateurs, n_puces, rng):
    """Tire les experts choisis par chaque utilisateur ; renvoie le nombre
    d'experts distincts à lire sur chaque puce (experts répartis en tourniquet)."""
    choisis = set()
    for _ in range(utilisateurs):
        choisis.update(rng.sample(range(m.experts), m.experts_actifs))
    compte = [0] * n_puces
    for e in choisis:
        compte[e % n_puces] += 1
    return compte


def simuler(m, puce, contexte=8192, utilisateurs=1, tirages=30, graine=1):
    rng = random.Random(graine)
    tient = memoire_necessaire(m, contexte, utilisateurs) <= puce.memoire_totale * MARGE_MEMOIRE
    n = puce.puces_de_calcul
    parallele = puce.mode == "parallele"
    division = n if parallele else 1          # en pipeline, chaque couche vit sur une seule puce
    debit = puce.debit_par_puce * EFF_MEMOIRE
    calcul = puce.tops_fp4_par_puce * EFF_CALCUL

    total, t_mem_lim, t_frais = 0.0, 0.0, 0.0
    for _ in range(tirages):
        t_jeton = 0.0
        for i in range(m.couches):
            long = contexte if m.couche_globale(i) else min(contexte, m.fenetre)
            # octets et opérations par puce pour cette couche
            o_att = m.p_attention() * OCTETS_POIDS / division
            o_kv = utilisateurs * long * m.kv_par_jeton_couche(OCTETS_KV) / division
            f_att = (2 * m.p_attention() + 4 * long * m.tetes * m.dim_tete) * utilisateurs / division
            if m.moe:
                if parallele:
                    compte = _experts_par_puce(m, utilisateurs, n, rng)
                    pire = max(compte)          # la puce la plus chargée fixe le rythme
                else:
                    compte = _experts_par_puce(m, utilisateurs, 1, rng)
                    pire = compte[0]
                o_ffn = (pire + m.experts_partages / division) * m.p_expert() * OCTETS_POIDS
                moyenne = max(1e-9, sum(compte) / n) if parallele else 1
                desequilibre = pire / moyenne if parallele else 1
                f_ffn = (2 * m.p_expert() * utilisateurs
                         * (m.experts_actifs + m.experts_partages) / division * desequilibre)
            else:
                o_ffn = m.p_ffn_dense() * OCTETS_POIDS / division
                f_ffn = 2 * m.p_ffn_dense() * utilisateurs / division
            t_mem = (o_att + o_kv + o_ffn) / debit
            t_calc = (f_att + f_ffn) / calcul
            t_couche = max(t_mem, t_calc) + FRAIS_COUCHE
            frais = FRAIS_COUCHE
            if parallele:
                o_echange = utilisateurs * m.largeur * OCTETS_ACTIV
                e = ECHANGES_PAR_COUCHE * (puce.lien_latence + o_echange / puce.lien_debit)
                t_couche += e
                frais += e
            t_jeton += t_couche
            t_frais += frais
            if t_mem >= t_calc:
                t_mem_lim += t_couche - frais
        # matrice de sortie (vocabulaire)
        t_sortie = m.vocab * m.largeur * OCTETS_POIDS / division / debit
        t_jeton += t_sortie
        if puce.mode == "pipeline":
            # passage d'une carte à la suivante
            t_jeton += (n - 1) * (puce.lien_latence + utilisateurs * m.largeur * OCTETS_ACTIV / puce.lien_debit)
        total += t_jeton
    t_moyen = total / tirages
    return Resultat(
        jetons_s=1 / t_moyen,
        debit_total=utilisateurs / t_moyen,
        part_memoire=t_mem_lim / total,
        part_echanges=t_frais / total,
        tient=tient,
        memoire_utilisee=memoire_necessaire(m, contexte, utilisateurs),
    )


def lecture_entree(m, puce, jetons=8192):
    """Vitesse de lecture du texte d'entrée (préremplissage), limitée par le calcul."""
    ops = 2 * m.p_actifs() * jetons
    for i in range(m.couches):
        long = jetons if m.couche_globale(i) else min(jetons, m.fenetre)
        ops += 2 * jetons * long * m.tetes * m.dim_tete     # attention (moitié causale)
    n = puce.puces_de_calcul if puce.mode == "parallele" else 1
    t = ops / (puce.tops_fp4_par_puce * n * EFF_CALCUL)
    return jetons / t


def cartes_minimum(m, contexte=8192, utilisateurs=1):
    from puces import cartes_pia1
    for k in range(1, 17):
        if memoire_necessaire(m, contexte, utilisateurs) <= 128e9 * k * MARGE_MEMOIRE:
            return k
    return None
