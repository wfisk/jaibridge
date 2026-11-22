# -*- coding: utf-8 -*-
"""Le conseil du coach : .venv/bin/python -I tests/test_coach.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import coach

# Ouest ouvre 1SA (15–17), Nord-Sud jouent 4♠ ; AD de trèfle au mort (Nord), Sud joue vers la fourchette : l'impasse
# demande le ♣R en Ouest, qui a presque tous les points : « faites-la ».
d = dict(n=1, donneur="O", vul="Personne",
         mains=dict(N="DV4 R73 V52 AD64", E="975 V9842 X87 92", S="AR8632 A5 A43 53", O="X ADX6 RD96 RV87"))
enc = ["1SA", "passe", "passe", "2♠", "passe", "4♠", "passe", "passe", "passe"]
p = coach.conseil_plan(d, "4♠", "S", {"joueur": "O", "carte": "♦R"}, enc)
assert "♣R en Ouest" in p and "faites-la" in p, p
# à la table : la donne réelle des défenseurs ne change rien au conseil (le coach ne voit que Sud, Nord et les enchères)
autre = dict(d, mains=dict(d["mains"], E="X V9842 X87 R92", O="975 ADX6 RD96 V87"))
assert coach.conseil_plan(autre, "4♠", "S", {"joueur": "O", "carte": "♦R"}, enc) == p
# la défense : le compte vu de l'entameur
assert coach.conseil_defense(d, "4♠", "S", {"joueur": "O", "carte": "♦R"}, enc).startswith("Ouest compte : le déclarant")
# la course : 07/11 donne 13, Est entame ♣A de AR82 contre 4♥ ; le mort (Sud) a ♣DV et quatre piques 8532 : pas de 3e trèfle,
# et passer au ♦R (RD8432) avant que les piques ne donnent une défausse
d13 = dict(n=13, donneur="N", vul="Personne", mains=dict(N="AD6 RV963 A7 764", E="97 8 RD8432 AR82", S="8532 ADX72 95 DV", O="RVX4 54 VX6 X953"))
x = coach.conseil_defense(d13, "4♥", "N", {"joueur": "E", "carte": "♣A"}, ["1♥", "2♦", "3♥", "passe", "4♥", "passe", "passe", "passe"])
assert "ne pas jouer un troisième ♣" in x and "le ♦R" in x, x
# 05/11 donne 28 : Ouest entame ♥A de ARX83 contre 4♠ ; sa seule séquence est la couleur d'entame : la continuer,
# jamais « changer pour l'♥A » qu'il vient de jouer
d28 = dict(n=28, donneur="O", vul="N-S", mains=dict(N="AV3 V74 ARD752 R", E="R97 952 84 VX942", S="DX8642 D6 VX3 A6", O="5 ARX83 96 D8753"))
x = coach.conseil_defense(d28, "4♠", "S", {"joueur": "O", "carte": "♥A"},
                          ["passe", "1♦", "passe", "1♠", "passe", "3♦", "passe", "3♠", "passe", "4♠", "passe", "passe", "passe"])
assert "Changer tout de suite pour l'♥A" not in x and "Continuer ♥" in x, x
# les enchères : une décision serrée du moteur, dite en une phrase
r = {"explications": [("N", "2♦", "19 H : 11+ H, forcing. 2♣ (11+ H, forcing) convenait aussi, mais vient après dans le système")]}
assert coach.conseil_encheres(r) == "Décision serrée (l'autre enchère vient après dans le système) : Nord 2♦ plutôt que 2♣ (11+ H, forcing)."
assert coach.conseil_encheres({"explications": [("N", "passe", "rien")]}) == ""
# l'analyse de l'expert, affichée avec le conseil du coach avant son avis, sur toutes les donnes (un seul passage chez Claude)
import rapport
from build_pdf import MARQUE_AVIS, MARQUE_COACH
grille = [["–", "–", "–", "1♠"], ["passe", "4♠", "passe", "passe"], ["passe", "", "", ""]]   # donneur Sud : 4♠ par Sud
std = {"enc": grille, "entame": {"joueur": "O", "carte": "♦R"}, "plan": "Plan." + MARQUE_COACH + " Coach.", "defense": "Déf."}
exp = {"enc": grille, "entame": {"joueur": "O", "carte": "♦R"}, "plan": "Plan." + MARQUE_AVIS + " Expert.", "defense": "Déf."}
x = rapport.coach_pour_expert(dict(d, donneur="S"), exp, std)
assert x["plan"] == MARQUE_COACH + " Coach." + MARQUE_AVIS + " Expert." and x["defense"] == "Déf." and exp["plan"].endswith("Expert.")   # le plan : tout au coach
assert rapport.coach_pour_expert(dict(d, donneur="S"), dict(exp, entame={"joueur": "O", "carte": "♣2"}), std)["enc_coach"] == grille
assert rapport.coach_pour_expert(dict(d, donneur="S"), dict(exp, entame={"joueur": "O", "carte": "♣2"}), std)["plan"].startswith(MARQUE_COACH + " Coach.")
# un autre contrat (ici 3♠) : le coach parle du sien, nommé en tête ; un plan écrit par l'expert lui-même reste tel quel
autre = [["–", "–", "–", "1♠"], ["passe", "3♠", "passe", "passe"], ["passe", "", "", ""]]
y = rapport.coach_pour_expert(dict(d, donneur="S"), dict(exp, enc=autre, plan=MARQUE_AVIS + " Le coach joue 4♠."), std)
assert y["plan"] == MARQUE_COACH + " <i>Pour 4♠ par Sud :</i> Coach." + MARQUE_AVIS + " Le coach joue 4♠.", y["plan"]
assert rapport.coach_pour_expert(dict(d, donneur="S"), dict(exp, enc=autre), std)["plan"] == exp["plan"]
print("ok")
# le % du contrat recommandé, joué face aux tables : celles qu'il bat, plus la moitié de celles qu'il égale
from comparer import pct_face_aux_tables
tabs = [{"score_ns": s} for s in (420, 420, 170, -50)]
assert pct_face_aux_tables(tabs, 420) == 75.0 and pct_face_aux_tables(tabs, 450) == 100.0 and pct_face_aux_tables([], 0) is None
print("ok")
# le compte du coach, d'après l'expert du 19/11 : une couleur d'honneurs ne demande pas de partage (♥RX6 face à ♥DV) ;
# à SA, le déclarant qui joue en dernier sur l'entame avec le roi (♥RV, l'as dehors) a une levée sûre
import jeu
assert jeu.sans_partage("RX6", "DV") and jeu.sans_partage("AR", "D987")
assert not jeu.sans_partage("V982", "D7643") and not jeu.sans_partage("AR87", "D642")
_d22 = {"n": 22, "donneur": "E", "vul": "E-O", "mains": {"N": "ARV62 RV 7 AX642", "E": "73 ADX53 R982 V8",
                                                         "S": "8 987 ADX54 RD97", "O": "DX954 642 V63 53"}}
_inf = {}
jeu.compter_plan(_d22, "3SA", "N", {"joueur": "E", "carte": "♥5"}, None, infos=_inf)
_inf2 = {}
jeu.compter_plan(_d22, "3SA", "N", None, None, infos=_inf2)
assert _inf["ks"] == _inf2["ks"] + 1 and _inf["k"] >= 9, (_inf, _inf2)

# le troisième au premier pli (2026-11-22) : la donne 4 du 20/11, 4♠ par Ouest, entame ♥D de Nord, le mort a ♥R sec :
# Sud prend de l'♥A (il ne voit que sa main, le mort et l'entame)
_d4 = dict(n=4, donneur="O", vul="Tous",
           mains={"N": "872 DVX96 96 A87", "E": "V95 R532 2 RV952", "S": "A6 A8 DX83 DX643", "O": "RDX43 74 ARV754 -"})
_seq4 = ["1♠", "passe", "2♠", "passe", "passe", "passe"]
_e4 = jeu.entame_et_defense(_d4, "2♠", "O", _seq4)["entame"]
_t = coach.conseil_troisieme(_d4, "2♠", "O", _e4, _seq4)
assert _t.startswith(f"Au premier pli, le mort fournit ") and "Sud, troisième, joue ♥" in _t, _t
assert "Sud prend le pli" in _t or "Le déclarant prend le pli" in _t or "Nord prend le pli" in _t, _t   # puis le 2e pli
assert coach.conseil_troisieme(_d4, "2♠", "O", {"joueur": "N", "carte": "♣A"}, _seq4) == ""   # pas l'entame des règles
assert coach.conseil_troisieme(_d4, "passe", None, None, []) == ""

# le compte au deuxième pli : 4♠ par Ouest (la séquence du coach) ; Sud prend de l'♥A et compte ce que coûterait de
# rendre la main au déclarant (le solveur dans les donnes qu'il imagine, sur la position après le premier pli)
_seq4b = ["1♠", "passe", "2♠", "passe", "3♦", "passe", "4♠", "passe", "passe", "passe"]
_e4b = jeu.entame_et_defense(_d4, "4♠", "O", _seq4b)["entame"]
_urgent = coach.URGENT; coach.URGENT = 0                  # le seuil tient à quelques donnes imaginées : on teste le calcul
_t = coach.conseil_troisieme(_d4, "4♠", "O", _e4b, _seq4b)
coach.URGENT = _urgent
assert "Sud prend le pli" in _t and "Sud compte :" in _t and "tout de suite" in _t, _t
class _P: plis = []; _vus_mondes = []                     # sans donnes imaginées : rien à compter
assert coach._compte(_P(), "S", "O") == ""

# continuer ou changer : les scores des cartes regroupés par couleur (la donne 19 du 20/11, entame ♣8)
class _P2: plis = [([("N", "♣", "8"), ("E", "♣", "2"), ("S", "♣", "D"), ("O", "♣", "5")], "S")]
_sc = {"♠V": [0, 13], "♥R": [0, 9], "♦4": [2, 20], "♣A": [6, 38], "♣X": [1, 21]}
assert coach._changer(_P2(), {"scores": _sc, "mondes": 16}) == \
    "Continuer à ♣ : le contrat chute 6 fois sur 16 donnes imaginées, au mieux 2 en changeant de couleur."
_sc2 = {"♦8": [5, 61], "♦3": [5, 61], "♣A": [1, 48], "♠R": [1, 48]}
assert coach._changer(_P2(), {"scores": _sc2, "mondes": 16}) == \
    "Changer pour ♦ : le contrat chute 5 fois sur 16 donnes imaginées, continuer à ♣ seulement 1."
assert coach._changer(_P2(), {"scores": {"♦8": [5, 61], "♣A": [4, 48]}, "mondes": 16}) == ""   # écart trop petit
assert coach._changer(_P2(), {"scores": {"♣A": [5, 61], "♣3": [1, 40]}, "mondes": 16}) == ""   # une seule couleur

# la parité : « impaire » finit aussi par « paire » (le texte disait « nombre pair » pour une parité impaire)
import carte
assert "nombre impair" in carte.explication_signal("parité impaire", "♠2")
assert "nombre pair" in carte.explication_signal("parité paire", "♠7") and "impair" not in carte.explication_signal("parité paire", "♠7")
assert "nombre impair" in carte.explication_signal("défausse parité impaire:♦", "♦2")
assert "nombre pair" in carte.explication_signal("défausse parité paire:♦", "♦8")
print("ok")
