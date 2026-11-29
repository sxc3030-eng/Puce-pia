"""Caractéristiques des puces simulées (tirées des fiches PIA-1 et PIA-6)."""
from dataclasses import dataclass


@dataclass
class Puce:
    nom: str
    puces_de_calcul: int        # nombre de puces de calcul qui travaillent ensemble
    debit_par_puce: float       # octets/s de mémoire HBM par puce de calcul
    memoire_par_puce: float     # octets
    tops_fp4_par_puce: float    # opérations/s FP4 dense
    lien_debit: float           # octets/s entre puces de calcul
    lien_latence: float         # secondes par échange collectif (synchronisation comprise)
    mode: str                   # "unique", "pipeline" (cartes en série) ou "parallele"
    sram: float = 0             # octets

    @property
    def memoire_totale(self):
        return self.memoire_par_puce * self.puces_de_calcul


GO, TO = 1e9, 1e12

PIA1 = Puce("PIA-1", 1, 8 * TO, 128 * GO, 2000 * TO, 0, 0, "unique", sram=256e6)


def cartes_pia1(n):
    """n cartes PIA-1 reliées par câble (liens puce-à-puce externes de 400 Go/s)."""
    if n == 1:
        return PIA1
    return Puce(f"{n} × PIA-1", n, 8 * TO, 128 * GO, 2000 * TO,
                lien_debit=400 * GO, lien_latence=3e-6, mode="pipeline", sram=256e6)


PIA6 = Puce("PIA-6", 6, 5 * TO, 128 * GO, 1600 * TO,
            lien_debit=4 * TO, lien_latence=1.5e-6, mode="parallele", sram=128e6)
