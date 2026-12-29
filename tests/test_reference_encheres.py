# -*- coding: utf-8 -*-
"""Les corrections tirées des donnes de référence (2026-12-28), et le format de ces donnes.
    .venv/bin/python -I -X utf8 tests/test_reference_encheres.py"""
import glob, os, sys
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
import encheres as E
P = "passe"


def dit(main, seq, donneur="N", vul="Personne", part="222 222 2222 222"):
    s = "NESO"[("NESO".index(donneur) + len(seq)) % 4]
    d = dict(donneur=donneur, vul=vul, mains={x: main if x == s else part for x in "NESO"})
    return E.encherir(d, imposees=seq, arret=s)["conseil"]["enchere"]


# deux clés manquent, la réponse est 5 dans l'atout : on passe
assert dit("AX752 V D3 RV932", ["1♥", P, "1♠", P, "3♠", P, "4♣", P, "4♦", P, "4SA", P, "5♠", P], donneur="S") == P
# une majeure 4e se nomme au palier de 1 ; sur 1♠ le contre reste le Spoutnik
assert dit("RDX5 74 A932 V85", ["1♣", "1♥"]) == "1♠" and dit("RDX5 74 A932 V85", ["1♣", "1♦"]) == "1♠"
assert dit("74 RDX5 A932 V85", ["1♣", "1♦"]) == "1♥" and dit("74 RDX5 A932 V85", ["1♣", "1♠"]) == "contre"
# 1SA en 5-4-2-2, contre avec les deux majeures 4e, transferts sur 1SA – 2♣ – 2SA, préférence
assert dit("A8 AR62 D8 DV964", []) == "1SA"
assert dit("A876 DX72 RV2 A9", ["1♦"]) == "contre"
assert dit("D5 8762 VX85 AD8", ["1SA", P, "2♣", P, "2SA", P]) == "3♣"
assert dit("AR73 AV54 D92 R9", ["1SA", P, "2♣", P, "2SA", P, "3♣", P], part="D5 8762 VX85 AD8") == "4♥"
assert dit("D5 76542 A85 842", ["1♠", P, "1SA", P, "2♦", P]) == "2♠"

# ce que la réserve de donnes a montré (2026-12-29) : on ne passe pas sur une enchère forcing ; pas de fuite à 2SA ; pas de
# couleur 4e au palier de 5 ; (1♠) 2♠ bicolore (3♦) : leur couleur n'est pas la nôtre
assert dit("AR DVX6 AX6 R762", [P, "1SA", "2SA", "3♠", P], donneur="O", part="DV732 A94 D43 D3") != P
assert dit("A9743 - VX62 D765", [P, P, "1SA", P, "2♣", P, "2♥", P, "2♠", P, P, "contre"], donneur="E", part="RVX AD87 94 AV93") == P
assert dit("D D852 RV43 D843", ["2♠", "contre", "4♠"]) == P
assert dit("AR954 V7542 983 -", ["1♠", "2♠", "3♦"]) == "3♥"

for f in glob.glob(os.path.join(RACINE, "systems", "*", "reference", "*.yaml")):
    from ruamel.yaml import YAML
    d = YAML(typ="safe").load(open(f, encoding="utf-8"))
    for x in d["donnes"]:
        cartes = [c + r for m in x["mains"].values() for c, k in zip("PCKT", m.split()) for r in k if r != "-"]
        assert len(cartes) == len(set(cartes)) == 52, (f, x["n"])
        s = x["encheres"].split() if isinstance(x["encheres"], str) else x["encheres"]
        assert s[-3:] == [P] * 3, (f, x["n"])
        assert all(a["avis"] in ("sef", "deux", "suite") for a in x.get("avis") or ())
print("ok")
