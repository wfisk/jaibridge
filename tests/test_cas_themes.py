# -*- coding: utf-8 -*-
"""Les situations des thèmes, les donnes « presque » et la note (cas_themes, donnes.chercher_cas).  .venv/bin/python -I tests/test_cas_themes.py"""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import cas_themes as K, commentaires, donnes as D

assert set(K.DESCRIPTIONS) == set(D.THEMES)               # la souris sur un thème : une description pour chacun
assert set(K.CAS) <= set(D.META) and set(K.PRESQUE) <= set(D.META)
# une donne sur six environ, à partir de quatre ; les cas à tour de rôle
for n, k in ((3, 0), (4, 1), (9, 1), (10, 2), (36, 6)):
    x = D.distribuer_cas(["Stayman"] * n, random.Random(1))
    assert sum(q == "presque" for _t, q in x) == k, (n, x)
x = [q for _t, q in D.distribuer_cas(["Drury"] * 7, random.Random(2)) if q != "presque"]
assert sorted(x) == list(range(6))                        # sept donnes de Drury : une « presque », les six cas une fois
x = D.distribuer_cas(["Stayman + L'impasse"] * 2 + ["Squeeze"], random.Random(1))
assert [t for t, _q in x] == ["Stayman", "Stayman", "Squeeze"] and x[2][1] is None

# deux thèmes, quatre donnes chacun : mélangés, jamais trois de suite, et pas toujours le même ordre
ordres = [tuple(D.melanger(["Stayman"] * 4 + ["Barrage"] * 4, random.Random(g))) for g in range(20)]
assert all(sorted(o) == ["Barrage"] * 4 + ["Stayman"] * 4 and not any(len(set(o[i:i + 3])) == 1 for i in range(6)) for o in ordres)
assert len(set(ordres)) > 5 and D.melanger(["Stayman"] * 4, random.Random(1)) == ["Stayman"] * 4 and D.melanger([], random.Random(1)) == []


def donne(n, theme, quoi, graine=5):
    n, t, mains, ok, chances, plus = D.chercher_cas((n, theme, graine, 60, (theme, quoi)))
    e = D.Essai(dict(n=n, donneur=D.SIEGES[(n - 1) % 4], vul=D.VUL16[(n - 1) % 16], mains=mains))
    assert ok and t == theme and 0 <= plus["accord"] <= 100, (theme, quoi)
    return e, plus, D.donne_complete(n, t, mains, ok, chances=chances, plus=plus)


e, p, d = donne(1, "Stayman", 1)                          # une majeure, et le fit
assert D.stayman(e) and e.contrat[1] in "♥♠"
assert p["cas"] == K.CAS["Stayman"][1][0] and "Le thème « Stayman »" in commentaires.commentaire(d)
for th in ("Stayman", "Drury", "Contre d'appel", "Contre Spoutnik", "Barrage"):
    e, p, d = donne(3, th, "presque")
    assert p.get("presque") and not (D.drury_tout(e) if th == "Drury" else D.THEMES[th](e)), (th, e.seq)
    assert f"Presque « {th} »" in commentaires.commentaire(d) and d["theme"] == th
e, p, d = donne(2, "Contre Spoutnik", 0)                  # un vrai Spoutnik, pas un contre punitif
assert any(n == "spoutnik" for _i, _s, b, n, _nom in D.conventions(e) if b == "contre")
e, p, d = donne(2, "Drury", 4, 1)
assert p["cas"] == "Enchère de rencontre" or D.drury_tout(e)
# une donne modifiée oublie ce que le thème en disait
import edition
x = edition.finir(dict(d)); assert "cas" not in x and "accord" not in x and x["theme"] == "Drury"
print("ok")
