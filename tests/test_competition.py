# -*- coding: utf-8 -*-
"""Les décisions compétitives d'une séquence (competition.py) : qui décide, sur quel contrat, quels choix, et la phrase."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import competition as K

# la donne 17 du 20/11/2026 : Nord donneur, personne vulnérable ; la séquence du coach
D = dict(n=17, donneur="N", vul="Personne",
         mains={"N": "R862 X AR5 AD854", "E": "94 AV72 63 VX973", "S": "DVX73 D863 VX87 -", "O": "A5 R954 D942 R62"})
SEQ = ["1♣", "passe", "1♠", "contre", "4♠", "5♥", "contre", "passe", "passe", "passe"]

# qui décide : Est sur 4♠ (il parle juste après, et 5♥ est au palier le plus bas sur 4♠), puis Sud sur 5♥
assert K.points_de_decision(D, SEQ) == [(5, "E", "4♠", "S"), (6, "S", "5♥", "E")]
# un saut est un soutien, pas une décision de compétition : 1♥ – 2♣ – 4♥ ; seul le camp qui défend décide
D2 = dict(D, donneur="E")
assert [s for _, s, _, _ in K.points_de_decision(D2, ["passe", "1♥", "2♣", "4♥", "passe", "passe", "passe"])] == ["E"]
# une seule couleur nommée : rien à juger
assert K.points_de_decision(D, ["1♣", "passe", "1♠", "passe", "2♠", "passe", "passe", "passe"]) == []

# les choix : au-dessus de leur manche, notre surenchère est comptée contrée
assert K.options(D, SEQ, 5, "E", "4♠", "S") == [("passe", "4♠", "S", -1), ("contre", "4♠X", "S", -1), ("5♥", "5♥X", "E", 1)]
assert K.options(D, SEQ, 6, "S", "5♥", "E") == [("passe", "5♥", "E", -1), ("contre", "5♥X", "E", -1), ("5♠", "5♠X", "S", 1)]
# sous le palier 3, un contre est d'appel : pas un choix de défense ; Sud n'a pas trois cartes dans une couleur du camp
assert K.options(D, ["1♣", "1♥", "passe", "2♥", "passe"], 2, "S", "1♥", "E") == [("passe", "1♥", "E", -1)]

assert K.plus_bas("♥", "4♠") == "5♥" and K.plus_bas("♠", "4♥") == "4♠" and K.plus_bas("♣", "7SA") is None
assert K.vul_txt({"vul": "N-S"}, "NS") == "vulnérables contre non vulnérables"
assert K.vul_txt({"vul": "Personne"}, "EO") == "non vulnérables"

# ce que montre chaque joueur quand Est doit parler, lu par le système (pas les mains réelles : Nord a 16 H)
m = K.lecture(D, SEQ, 5, "E")
assert m["N"]["pts"] == [18, 21] and m["N"]["L"]["♠"] == 4 and m["S"]["L"]["♠"] >= 4 and m["O"]["pts"][0] >= 11, m
# les donnes imaginées depuis Est : sa main telle quelle, Nord à 16 H au moins (18 – 2) avec quatre piques
w = K.mondes(D, "E", m, n=20)
H = lambda x: sum(K.PTS.get(c, 0) for c in x.replace(" ", ""))
assert len(w) == 20 and all(x["E"] == D["mains"]["E"] for x in w)
assert all(16 <= H(x["N"]) <= 22 and len(x["N"].split()[0]) >= 4 for x in w)
assert all(sorted("".join(x[s] for s in "NESO").replace(" ", "").replace("-", "")) ==
           sorted("".join(D["mains"][s] for s in "NESO").replace(" ", "").replace("-", "")) for x in w)

# la phrase, sur une décision déjà pesée (sans solveur)
x = dict(siege="E", camp="EO", sur="4♥", sur_decl="S", choisi="passe", mondes=40, gagne=.7,
         options=[dict(appel="passe", contrat="4♥", declarant="S", score=-388, imp=0.0, mieux=.5),
                  dict(appel="contre", contrat="4♥X", declarant="S", score=-538, imp=-3.4, mieux=.2),
                  dict(appel="5♣", contrat="5♣X", declarant="O", score=-730, imp=-6.0, mieux=.1)])
t = K.phrase({"vul": "N-S"}, x)
assert t == ("Décision compétitive : Est, sur 4♥ de Sud (E-O non vulnérables contre vulnérables), vu de sa main et des "
             "enchères : 4♥ gagne 70 % du temps. Le coach passe, le bon choix : contrer coûtait 3,4 IMP, 5♣ contré "
             "6,0 IMP en moyenne."), t
x["options"][1]["imp"] = 7.0
assert K.phrase({"vul": "N-S"}, x).endswith("Le coach passe, mais contrer rapportait 7,0 IMP de plus en moyenne.")
assert "70 % du temps" in K.phrase({"vul": "N-S"}, x, "MP")

# avec le solveur : la donne 17 (deux décisions, chacune pesée sur des donnes imaginées)
xs = K.decisions(D, SEQ, n=20)
assert xs and all(x["mondes"] >= 10 and x["choisi"] in [o["appel"] for o in x["options"]] for x in xs), xs
print("competition : ok")
