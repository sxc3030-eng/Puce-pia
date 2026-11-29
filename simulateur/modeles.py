"""Description couche par couche des modèles de langage testés.

Les tailles viennent des fiches publiques des modèles (Hugging Face).
Pour Inkling (grand), le nombre de couches et la largeur ne sont pas publiés :
ils sont SUPPOSÉS, puis la taille des experts est calculée pour retrouver
les totaux publiés (975 milliards de paramètres, 41 milliards actifs).
"""
from dataclasses import dataclass, field


@dataclass
class Modele:
    nom: str
    couches: int
    largeur: int            # dimension cachée (hidden size)
    tetes: int              # têtes d'attention (requêtes)
    tetes_kv: int           # têtes clé/valeur (GQA)
    dim_tete: int
    vocab: int
    ffn: int = 0            # largeur du FFN dense (0 si MoE pur)
    experts: int = 0        # nombre d'experts routés (0 = modèle dense)
    experts_actifs: int = 0 # experts choisis par jeton (top-k)
    experts_partages: int = 0
    ffn_expert: int = 0     # largeur d'un expert
    fenetre: int = 0        # attention à fenêtre glissante (0 = aucune)
    global_tous_les: int = 1  # 1 couche globale toutes les N couches (si fenêtre)
    mots_par_jeton: float = 0.7
    note: str = ""
    suppose: list = field(default_factory=list)

    # --- paramètres par couche -------------------------------------------
    def p_attention(self):
        q = self.largeur * self.tetes * self.dim_tete
        kv = 2 * self.largeur * self.tetes_kv * self.dim_tete
        o = self.tetes * self.dim_tete * self.largeur
        return q + kv + o

    def p_expert(self):
        return 3 * self.largeur * self.ffn_expert      # SwiGLU : 3 matrices

    def p_ffn_dense(self):
        return 3 * self.largeur * self.ffn

    @property
    def moe(self):
        return self.experts > 0

    def p_embeddings(self):
        return 2 * self.vocab * self.largeur           # entrée + sortie

    def p_total(self):
        par_couche = self.p_attention()
        if self.moe:
            par_couche += (self.experts + self.experts_partages) * self.p_expert()
        else:
            par_couche += self.p_ffn_dense()
        return self.couches * par_couche + self.p_embeddings()

    def p_actifs(self):
        par_couche = self.p_attention()
        if self.moe:
            par_couche += (self.experts_actifs + self.experts_partages) * self.p_expert()
        else:
            par_couche += self.p_ffn_dense()
        # seule la matrice de sortie (vocabulaire) est lue en entier par jeton
        return self.couches * par_couche + self.vocab * self.largeur

    def couche_globale(self, i):
        if not self.fenetre:
            return True
        return (i + 1) % self.global_tous_les == 0 or i == self.couches - 1

    def kv_par_jeton_couche(self, octets=1.0):
        return 2 * self.tetes_kv * self.dim_tete * octets


MODELES = [
    Modele("Mistral Small 24B", couches=40, largeur=5120, tetes=32, tetes_kv=8,
           dim_tete=128, vocab=131072, ffn=32768, note="dense"),
    Modele("Llama 3.3 70B", couches=80, largeur=8192, tetes=64, tetes_kv=8,
           dim_tete=128, vocab=128256, ffn=28672, note="dense"),
    Modele("gpt-oss-120b", couches=36, largeur=2880, tetes=64, tetes_kv=8,
           dim_tete=64, vocab=201088, experts=128, experts_actifs=4,
           ffn_expert=2880, fenetre=128, global_tous_les=2, note="MoE"),
    Modele("Qwen3 235B-A22B", couches=94, largeur=4096, tetes=64, tetes_kv=4,
           dim_tete=128, vocab=151936, experts=128, experts_actifs=8,
           ffn_expert=1536, note="MoE"),
    Modele("Inkling-Small", couches=42, largeur=4096, tetes=32, tetes_kv=8,
           dim_tete=128, vocab=200000, experts=256, experts_actifs=6,
           experts_partages=2, ffn_expert=2072, fenetre=512, global_tous_les=6,
           note="MoE",
           suppose=["têtes d'attention 32/8", "vocabulaire 200 000",
                    "largeur d'expert 2072 (calée sur 276 G au total)"]),
    Modele("Inkling", couches=60, largeur=7168, tetes=64, tetes_kv=8,
           dim_tete=128, vocab=200000, experts=256, experts_actifs=6,
           experts_partages=2, ffn_expert=2930, fenetre=512, global_tous_les=6,
           note="MoE",
           suppose=["60 couches", "largeur 7168", "têtes 64/8",
                    "largeur d'expert 2930 (calée sur 975 G au total)"]),
]
