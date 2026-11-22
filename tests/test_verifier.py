# -*- coding: utf-8 -*-
"""Les incohérences de saisie d'une séance (verifier.py) et la correction d'un déclarant : la donne 4 du 20/11/2026,
5♠ joué par Ouest mais saisi par Sud (un passe manquait dans les enchères du Bridgemate)."""
import copy, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import verifier as V

DM = {"SA": {"N": 5, "S": 5, "E": 7, "O": 7}, "♠": {"N": 3, "S": 3, "E": 10, "O": 9},
      "♥": {"N": 7, "S": 7, "E": 6, "O": 6}, "♦": {"N": 4, "S": 4, "E": 9, "O": 9}, "♣": {"N": 7, "S": 7, "E": 6, "O": 6}}


def table(k, ns, eo, contrat, decl, levees, dm, score, imp, pct, entame="♥D"):
    return dict(table=k, paire_ns=ns, paire_eo=eo, contrat=contrat, declarant=decl, entame=entame, levees=levees,
                dm=dm, score_ns=score, imp_ns=imp, pct_ns=pct, ecart_par_imp=0,
                encheres=["1♠", "passe", "2SA", "passe", "5♣", "passe", "5♦", "5♠", "passe", "passe", "passe"],
                encheres_ok=True, encheres_msg="ok")


def seance():
    d = dict(n=4, donneur="O", vul="Tous", dm=DM, par={"score_ns": -620},
             mains={"N": "872 DVX96 96 A87", "E": "V95 R532 2 RV952", "S": "A6 A8 DX83 DX643", "O": "RDX43 74 ARV754 -"},
             tables=[table(1, "6", "3", "4♠", "O", 9, 9, 100, 1, 50.0),
                     table("2 (tour 3)", "1", "4", "5♠", "S", 9, 3, -200, -7, 0.0),
                     table("2 (tour 4)", "5", "2", "5♠", "O", 8, 9, 300, 6, 100.0)])
    paires = {k: dict(imp=0, pct=50.0, decl_ecart=0, decl_n=0, def_ecart=0, def_n=0, nom="AB/CD") for k in "123456"}
    paires["1"].update(imp=-7, pct=0.0, decl_ecart=6, decl_n=1)
    paires["4"].update(imp=7, pct=100.0, def_ecart=-6, def_n=1)
    return dict(session={"date": "20/11/2026"}, donnes=[d], paires=paires, alertes=[])


# l'entame ♥D est chez Nord : à gauche d'Ouest, pas de Sud ; Ouest fait 9 levées, son double mort : la marque est fausse
data = seance()
c = V.controler(data)
assert [(x["n"], x["table"], x["genre"], x["declarant"]) for x in c] == [(4, "2 (tour 3)", "declarant", "O")], c
assert "est chez Nord" in c[0]["texte"] and "fausse" in c[0]["texte"]

# la correction : Ouest chute de deux vulnérable, +200 pour N-S ; au datum (100 + 200 + 300) / 3 = 200
corr = V.rectifier_declarant(data, 4, "2 (tour 3)", "O", "entame")
t = data["donnes"][0]["tables"]
assert [x["score_ns"] for x in t] == [100, 200, 300]
assert [x["imp_ns"] for x in t] == [-3, 0, 3]
assert [x["pct_ns"] for x in t] == [0.0, 50.0, 100.0]
assert t[1]["dm"] == 9 and t[1]["declarant"] == "O" and t[1]["encheres_ok"] is False
assert corr["avant"] == "S" and data["corrections"] == [corr]
p = data["paires"]
assert p["1"]["imp"] == 0 and p["4"]["imp"] == 0 and p["6"]["imp"] == -4 and p["3"]["imp"] == 4   # -3 au lieu de +1
assert p["1"]["pct"] == 50.0 and p["4"]["pct"] == 50.0                       # une seule table chacune ici
assert p["1"]["decl_n"] == 0 and p["1"]["def_n"] == 1 and p["4"]["decl_n"] == 1 and p["4"]["decl_ecart"] == 0
assert V.controler(data) == []                                               # plus rien à signaler
assert any("déclarant corrigé, Ouest et non Sud" in a for a in data["alertes"])
assert V.rectifier_declarant(data, 4, "2 (tour 3)", "O") is None             # déjà fait : rien ne change

# un réimport refait la correction
neuve = seance()
V.rejouer(neuve, data["corrections"])
assert [x["score_ns"] for x in neuve["donnes"][0]["tables"]] == [100, 200, 300]
V.rejouer(neuve, [dict(donne=9, table=1, declarant="N")])                    # une donne qui n'existe plus : oubliée

# le partenaire (Nord saisi pour Sud) : même camp, la marque ne change pas
data = seance()
data["donnes"][0]["tables"] = [table(1, "6", "3", "2♠", "E", 9, 10, -140, 0, 50.0, entame="♥D")]
x = V.controler(data)[0]
assert x["genre"] == "partenaire" and x["declarant"] == "O", x
V.rectifier_declarant(data, 4, 1, "O")
assert data["donnes"][0]["tables"][0]["score_ns"] == -140

# une entame qu'aucun déclarant n'explique : l'entame est mal saisie, pas de correction proposée
data = seance()
data["donnes"][0]["tables"] = [table(1, "6", "3", "5♦", "S", 12, 4, 0, 0, 50.0, entame="♥D")]
x = V.controler(data)[0]
assert x["genre"] == "entame" and x["declarant"] is None, x

# 5 levées au-dessus du double mort, entame juste : à vérifier
data = seance()
data["donnes"][0]["tables"] = [table(1, "6", "3", "1SA", "S", 10, 5, 180, 0, 50.0, entame="♠R")]
assert [x["genre"] for x in V.controler(data)] == ["double_mort"]

# les paires saisies aux mauvaises places : les résultats de la paire Bridgemate 1 sont ceux de la paire 3, etc.
data = seance()
data["session"]["rondes"] = [dict(tour=3, table="2", ns="1", eo="4", donnes=[4])]
for k, nom in zip("123456", ("AA/BB", "CC/DD", "EE/FF", "GG/HH", "II/JJ", "KK/LL")): data["paires"][k]["nom"] = nom
vers = {"1": "3", "2": "1", "3": "5", "4": "4", "5": "2", "6": "6"}
V.replacer_paires(data, vers, "noms aux mauvaises places")
t = data["donnes"][0]["tables"]
assert [(x["paire_ns"], x["paire_eo"]) for x in t] == [("6", "5"), ("3", "4"), ("2", "1")]
assert t[1]["nom_ns"] == "EE/FF" and t[0]["nom_eo"] == "II/JJ"
assert data["session"]["rondes"][0]["ns"] == "3"
assert data["paires"]["3"]["imp"] == -7 and data["paires"]["3"]["nom"] == "EE/FF" and data["paires"]["1"]["imp"] == 0
assert data["session"]["places_corrigees"]["bridgemate_vers_paire"] == vers
try: V.replacer_paires(seance(), {"1": "2"}); assert False
except ValueError: pass                                                  # une place prise deux fois : refusé

# un réimport : les places d'abord, puis les déclarants (ici, le déclarant a été corrigé après les places)
neuve = seance()
V.rejouer(neuve, [dict(donne=4, table="2 (tour 3)", declarant="O")], data["session"]["places_corrigees"])
assert neuve["donnes"][0]["tables"][1]["paire_ns"] == "3" and neuve["donnes"][0]["tables"][1]["score_ns"] == 200
assert neuve["paires"]["3"]["imp"] == 0 and neuve["paires"]["5"]["imp"] == 4 and neuve["paires"]["2"]["imp"] == -3

assert V.tient("872 DVX96 96 A87", "♥X") and V.tient("RDX43 74 ARV754 -", "♣2") is False
assert V.contrat("5♠XX") == (5, "♠", 2) and V.contrat("passe") is None
print("verifier : ok")
