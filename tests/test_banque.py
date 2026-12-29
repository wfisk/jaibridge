# -*- coding: utf-8 -*-
"""La réserve de donnes : .venv/bin/python -I tests/test_banque.py"""
import json, os, random, sys, tempfile
ESSAI = tempfile.mkdtemp(); os.environ["BRIDGE_COACH_DONNEES"] = ESSAI
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))


def main():
    import banque, donnes, rapport
    assert rapport.CONFIG.startswith(ESSAI)
    # chaque fichier : les donnes se lisent, l'id vient de la donne, pas de doublon, un fichier par thème
    tous = [t for _g, ts in donnes.GROUPES for t in ts]
    assert len({banque.fichier(t) for t in tous}) == len(tous)
    noms = {os.path.basename(banque.fichier(t)): t for t in tous}
    vraie = banque.DOSSIER
    for f in sorted(x for x in os.listdir(vraie) if x.endswith(".jsonl")) if os.path.isdir(vraie) else []:
        t = noms[f]; ls = banque.lire(t)
        assert len({x["id"] for x in ls}) == len(ls), f
        for x in ls:
            d = donnes.lire_texte(x["donne"])
            assert x["id"] == banque.identite(x["donne"]) and donnes.texte_de(d) == x["donne"], (f, x["id"])
            assert x["cas"] == "presque" or x["cas"] is None or 0 <= x["cas"] < len(donnes.cas_de(t)), (f, x)
    # tourner la table : les mêmes mains, le donneur voulu, la vulnérabilité du même côté
    d = dict(donneur="E", mains=dict(N="n", E="e", S="s", O="o"))
    assert banque.tourner(d, "S") == dict(E="n", S="e", O="s", N="o") and banque.tourner(d, "E") == d["mains"]
    assert banque.relative("N", "N-S") == banque.relative("E", "E-O") == (True, False)
    assert banque.relative("S", "E-O") == (False, True) and banque.relative("O", "Tous") == (True, True)
    # choisir, sur une petite réserve faite ici
    banque.DOSSIER = tempfile.mkdtemp()
    ls = []
    for n in (1, 2):
        n_, _t, mains, ok, _c, plus = donnes.chercher_cas((n, "Barrage", n, 40, ("Barrage", None)))
        assert ok
        x = donnes.texte_de(dict(mains=mains, donneur=donnes.SIEGES[n - 1], vul=donnes.VUL16[n - 1]))
        ls.append(dict(id=banque.identite(x), n=n, donne=x, cas=None, montre=plus.get("cas", ""), accord=80))
    open(banque.fichier("Barrage"), "w", encoding="utf-8").write("\n".join(json.dumps(x) for x in ls) + "\n")
    un = banque.choisir(8, "Barrage")                       # donne 8 : Ouest donneur, personne vulnérable, comme la 1 (Nord)
    assert un[3] and un[5]["banque"] == ls[0]["id"]
    assert un[2]["O"] == donnes.lire_texte(ls[0]["donne"])["mains"]["N"]
    assert banque.choisir(8, "Barrage", deja=[ls[0]["id"]]) is None     # déjà donnée ; l'autre n'a pas la bonne vulnérabilité
    assert banque.choisir(1, "Stayman") is None
    # la recherche ne trouve rien : la réserve ; déjà donnée et rien d'autre : elle revient, plutôt qu'une donne au hasard
    vrai, donnes.chercher_cas = donnes.chercher_cas, lambda a: (a[0], a[1], donnes.tirer(random.Random(1)), False, None, {})
    try:
        assert banque.donner((1, "Barrage", 3, 40, ("Barrage", None)))[5]["banque"] == ls[0]["id"]
        assert banque.donner((1, "Barrage", 3, 40, ("Barrage", None)), [ls[0]["id"]])[5]["banque"] == ls[0]["id"]
        assert not banque.donner((1, "Stayman", 3, 40, ("Stayman", None)))[3]
    finally: donnes.chercher_cas = vrai
    neuve = banque.donner((1, "Barrage", 3, 40, ("Barrage", None)))
    assert neuve[3] and "banque" not in neuve[5]             # d'habitude : une donne neuve
    banque.noter_prises([("Barrage", "a"), ("Barrage", "a"), ("Squeeze", "b")])
    assert banque.prises() == {"Barrage": ["a"], "Squeeze": ["b"]} and banque.fichier_prises().startswith(ESSAI)
    banque.DOSSIER = vraie
    print("ok")


if __name__ == "__main__":
    main()
