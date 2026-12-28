# -*- coding: utf-8 -*-
"""Les donnes de référence : des donnes neuves enchéries par Claude selon le SEF 2024, à l'aveugle, pour les comparer
ensuite aux enchères du coach (2026-12-28). Un outil de développeur, lancé à la main.

    .venv/bin/python -I -X utf8 src/outils/reference_encheres.py tirer travail.json 100 GRAINE   # tire les donnes
    .venv/bin/python -I -X utf8 src/outils/reference_encheres.py mains travail.json              # les mains qui doivent parler
    .venv/bin/python -I -X utf8 src/outils/reference_encheres.py dire travail.json "k7:1S b2:P"  # les enchères, par code
    .venv/bin/python -I -X utf8 src/outils/reference_encheres.py ecrire travail.json sortie.yaml # le format de comparer_ffb.py

À l'aveugle : « mains » montre une seule main par donne (celle qui parle) et les enchères déjà faites, dans un ordre
mêlé et sous un code qui change à chaque tour ; ni le numéro de la donne, ni les autres mains, ni l'avis du coach.
La comparaison se fait après, avec comparer_ffb.py. Une donne sur quatre est « gardée de côté » : on ne règle pas les
règles dessus, elle dit seulement si les changements valent aussi ailleurs."""
import json, os, random, sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI)); sys.path.insert(1, ICI)
from banc_encheres import donne, ROT

COULEURS = dict(S="♠", H="♥", D="♦", C="♣", N="SA")
DOUBLES = dict(P="passe", X="contre", XX="surcontre")
COURT = {v: k for k, v in DOUBLES.items()} | {n + v: n + k for n in "1234567" for k, v in COULEURS.items()}
LONG = {v: k for k, v in COURT.items()}
RANG = {n + c: 5 * int(n) + i for n in "1234567" for i, c in enumerate("CDHSN")}
HONNEURS = dict(A=4, R=3, D=2, V=1)


def finie(seq):
    return len(seq) >= 4 and seq[-3:] == ["P"] * 3


def possible(seq, b):
    if b == "P": return True
    k, dernier, dbl = len(seq), None, None
    for i, x in enumerate(seq):
        if x in RANG: dernier, dbl = i, None
        elif x in ("X", "XX"): dbl = (i, x)
    if b == "X": return dernier is not None and dbl is None and (k - dernier) % 2 == 1
    if b == "XX": return bool(dbl) and dbl[1] == "X" and (k - dbl[0]) % 2 == 1
    return b in RANG and (dernier is None or RANG[b] > RANG[seq[dernier]])


def voir(main):
    m = [x if x != "-" else "" for x in main.split()]
    h = sum(HONNEURS.get(c, 0) for x in m for c in x)
    return " ".join(x or "-" for x in m), h, "".join(str(len(x)) for x in m)


def main(a):
    quoi, f = a[0], a[1]
    if quoi == "tirer":
        nb, graine = int(a[2]), int(a[3])
        if os.path.exists(f): sys.exit(f"{f} existe déjà")
        w = dict(graine=graine, tour=0, donnes=[dict(donne(graine, n), n=n + 1, seq=[]) for n in range(nb)], codes={})
    else:
        w = json.load(open(f, encoding="utf-8"))
    if quoi == "mains":
        encours = [d for d in w["donnes"] if not finie(d["seq"])]
        rnd = random.Random(f"{w['graine']}/{w['tour']}")
        rnd.shuffle(encours)
        lettres = "abcdefghjkmnpqrstuvwxyz"
        w["codes"] = {lettres[i // 9] + str(i % 9 + 1): d["n"] for i, d in enumerate(encours)}
        for i, d in enumerate(encours):
            s = ROT[(ROT.index(d["donneur"]) + len(d["seq"])) % 4]
            t, h, l = voir(d["mains"][s])
            k = len(d["seq"])
            vu = " ".join(x if (k - j) % 2 == 0 else f"({x})" for j, x in enumerate(d["seq"]))
            moi, eux = ("N-S", "E-O") if s in "NS" else ("E-O", "N-S")
            v = {"Personne": "--", "Tous": "VV", moi: "V-", eux: "-V"}[d["vul"]]
            print(f"{lettres[i // 9]}{i % 9 + 1} {t} {h}H {l} {v} | {vu or 'donneur'}")
        print(len(encours), "mains")
    if quoi == "dire":
        dites = dict(x.split(":") for x in a[2].split())
        par = {d["n"]: d for d in w["donnes"]}
        manque = set(w["codes"]) ^ set(dites)
        if manque: sys.exit(f"codes en trop ou oubliés : {sorted(manque)}")
        faux = [c for c, b in dites.items() if not possible(par[w["codes"][c]]["seq"], b)]
        if faux: sys.exit(f"enchères impossibles : {faux}")
        for c, b in dites.items(): par[w["codes"][c]]["seq"].append(b)
        w["tour"] += 1; w["codes"] = {}
        print("restent", sum(not finie(d["seq"]) for d in w["donnes"]))
    if quoi == "ecrire":
        with open(a[2], "w", encoding="utf-8") as s:
            s.write(f"# Donnes de référence tirées au hasard (graine {w['graine']}), enchéries à l'aveugle par Claude selon le SEF 2024.\n"
                    f"# Outil : src/outils/reference_encheres.py ; comparaison : src/outils/comparer_ffb.py\nsysteme: sef-2024\ndonnes:\n")
            for d in w["donnes"]:
                s.write(f"- n: {d['n']}\n  donneur: {d['donneur']}\n  vul: {d['vul']}\n  a_part: {'true' if d['n'] % 4 == 0 else 'false'}\n  mains:\n")
                for x in ROT: s.write(f"    {x}: \"{d['mains'][x]}\"\n")
                s.write(f"  encheres: {' '.join(LONG[b] for b in d['seq'])}\n")
        return
    json.dump(w, open(f, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1:])
