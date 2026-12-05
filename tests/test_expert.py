# -*- coding: utf-8 -*-
"""L'aide à l'analyse de l'expert (src/outils/expert.py) : la grille, l'entame, les cartes sans symbole, les
conventions que le système ne joue pas, et le fichier construit (le conseil du coach devant l'avis de l'expert).
La donne est la 7 du 03/12/2026 (3SA par Sud, entame ♠2)."""
import os, sys, json, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "outils"))
import expert as X

MAINS = {"N": "43 R94 R95 RDV43", "E": "D985 D62 X2 A872", "S": "AV7 A853 AD64 96", "O": "RX62 VX7 V873 X5"}
DONNE = {"n": 7, "donneur": "S", "vul": "Tous", "mains": MAINS, "tables": [], "dm": {}, "par": {}}
SEANCE = {"session": {"date": "03/12/2026", "marque": "match-points"}, "donnes": [DONNE]}
COACH = {"systeme": "sef-simplifie",
         "donnes": {"7": {"defense": "<br/><b>Le conseil du coach :</b> O entame ♠2.",
                          "plan": "<br/><b>Le conseil du coach :</b> Affranchir les ♣."}}}
ENC = [["–", "–", "–", "1SA"], ["passe", "3SA", "passe", "passe"], ["passe", "", "", ""]]
TEXTE = {7: dict(enc=ENC, notes="N conclut à 3SA.", entame=("O", "♠2"), defense="le coach a raison.",
                 plan="le coach oublie le laisser-passer de l'♣A.", comm="3SA chute d'une levée.")}

# la grille
assert X.verifier_grille(ENC, "S") == []
assert X.verifier_grille([["–", "–", "1SA", "passe"], ["passe", "passe", "", ""]], "S")      # un « – » de trop
assert any("monte" in f for f in X.verifier_grille([["–", "–", "–", "1SA"], ["1♥", "passe", "passe", "passe"]], "S"))
assert any("contre" in f for f in X.verifier_grille([["–", "–", "–", "1SA"], ["passe", "contre", "passe", "passe"],
                                                      ["passe", "", "", ""]], "S"))
assert any("passes" in f for f in X.verifier_grille([["–", "–", "–", "1SA"], ["passe", "3SA", "", ""]], "S"))

# les cartes sans symbole ; les enchères (4♥) et les points (12 H) ne sont pas des cartes
assert X.cartes_sans_symbole("avec RX64 à trèfle et AR♣") == ["RX64", "AR♣"]
assert X.cartes_sans_symbole("♣RX64, 4♥ par N, 12 H, la ♠D, 3SA") == []

# le titre et le système
assert X.titre(SEANCE, "sef-simplifie") == ("Analyse des donnes – séance du 03/12/2026 – Système SEF simplifié, "
                                            "marque match-points")
assert X.titre({"session": {"date": "04/12/2026", "marque": "IMP"}}).endswith("Système SEF, marque IMP")
assert X.conventions_coupees({"regles-sef-simplifie.yaml": "base: sef-2024\nsans: [Roudi, Landy,\n  Drury]\n"},
                             "sef-simplifie") == ["Roudi", "Landy", "Drury"]
assert X.conventions_coupees({}, "sef-2024") == []

# l'entame : à gauche du déclarant, une carte de sa main, comparée à la règle
_, _, notes, fautes = X.verifier(DONNE, TEXTE[7])
assert fautes == [], fautes
assert not any("la règle donne" in n for n in notes), notes                  # ♠2 est l'entame de la règle
_, _, _, fautes = X.verifier(DONNE, dict(TEXTE[7], entame=("E", "♠5")))
assert any("Ouest qui entame" in f for f in fautes), fautes
_, _, _, fautes = X.verifier(DONNE, dict(TEXTE[7], entame=("O", "♠A")))
assert any("pas dans la main" in f for f in fautes), fautes
_, _, notes, _ = X.verifier(DONNE, dict(TEXTE[7], entame=("O", "♥V")))
assert any("la règle donne ♠2" in n for n in notes), notes
_, _, notes, _ = X.verifier(DONNE, dict(TEXTE[7], notes="Le Landy ici."), ["Landy"])
assert any("Landy" in n for n in notes), notes

# le fichier construit
out, rapport, manquent = X.construire(SEANCE, COACH, {str(k): v for k, v in TEXTE.items()}, ["Landy"])
d = out["donnes"]["7"]
assert out["systeme"] == "sef-simplifie" and "SEF simplifié" in out["titre_pied"]
assert d["mains"] == MAINS and d["entame"] == {"joueur": "O", "carte": "♠2"} and manquent == []
assert d["plan"] == COACH["donnes"]["7"]["plan"] + X.AVIS + TEXTE[7]["plan"]
assert d["defense"].startswith("<br/><b>Le conseil du coach :</b>") and "Avis de l'expert" in d["defense"]

# le texte en .json, et le nom du fichier rendu
with tempfile.TemporaryDirectory() as tmp:
    p = os.path.join(tmp, "texte.json")
    json.dump({"7": dict(TEXTE[7], entame=["O", "♠2"])}, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    assert X.lire_texte(p)["7"]["entame"] == ["O", "♠2"]
assert X.sortie_par_defaut("/a/b/seance-du-2026-12-03.ai.json") == "/a/b/seance-du-2026-12-03-expert.json"
# une donne passée : pas d'avis de l'expert vide
assert X.avec_avis("", "") == "" and X.avec_avis("coach", "") == "coach"
assert X.avec_avis("coach", "avis") == "coach" + X.AVIS + "avis"

# les enchères des robots dans le système de la séance, après des enchères imposées
seq, contrat = X.encheres_robots(DONNE, "sef-simplifie", ["1SA", "passe", "3SA"])
assert [b for _, b, _ in seq[:4]] == ["1SA", "passe", "3SA", "passe"] and contrat == "3SA S", (seq, contrat)
print("test_expert : ok")
