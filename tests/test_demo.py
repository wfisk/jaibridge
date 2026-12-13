# -*- coding: utf-8 -*-
"""La démonstration (src/demo.py) : .venv/bin/python -I -X utf8 tests/test_demo.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import demo

d = dict(n=1, donneur="N", vul="Personne",
         mains=dict(N="AR5 D83 A92 D862", E="D43 R52 RD84 753", S="V8 AV976 V75 AX4", O="X9762 X4 X63 RV9"))
m = demo.Demo(d)
assert m.source == "moteur" and m.n_encheres == len(m.seq) and m.decl
e = m.etape(0)
assert e["type"] == "enchere" and e["siege"] == "N" and e["appel"] == m.seq[0]
c0 = m.etape(m.n_encheres)                                 # l'entame, par les règles
assert c0["type"] == "carte" and c0["j"] == 0 and c0["pensee"].get("entame")
c1 = m.etape(m.n_encheres + 1)                             # la carte suivante, jouée par un robot
assert c1["type"] == "carte" and len(m.cartes) == 2
v = m.dm(1)                                                 # le double mort pour la carte 3
q = m.position(1)
assert set(v) == set(q.legales()) and all(0 <= t <= 13 for t in v.values())
# « et si… » : une autre carte à la place de la carte 2 ; la suite est oubliée
autre = next(x for x in m.position(0).legales() if x != m.cartes[1])
m.essayer(0, autre)
assert m.cartes[1] == autre and len(m.cartes) == 2 and m.pensees[1].get("essai")
assert m.etape(m.n_encheres + 2)["type"] == "carte"        # les robots reprennent de là
print("ok")
assert all(isinstance(x, str) for x in m.explications)
print("ok explications")
# le jeu recommandé de l'expert (2026-12-08) : Démo entame et joue ses cartes, puis les robots reprennent
cartes, faute = demo.jeu_recommande(d, m.contrat, m.decl, m.seq, [])
assert faute is None and cartes == []
en = demo.carte.LHO[m.decl]
pli = []                                                  # un premier pli jouable, pris des cartes légales
q = m.position(-1)
for _ in range(4):
    x = sorted(q.legales())[0]; pli.append(x[0] + x[1].translate(demo.carte.FR)); q.poser(x)
analyses = (None, {"donnes": {"1": {"enc": demo.jouer.grille(m.seq, d["donneur"]), "entame": {"joueur": en, "carte": pli[0]},
                                    "jeu": [pli], "jeu_notes": {"1": "L'entame de l'essai."}}}})
me = demo.Demo(d, analyses)
assert me.source == "expert" and me.jeu_source == "expert" and len(me.cartes) == 4
assert [demo.carte.carte_fr(*c) for c in me.cartes] == pli and me.pensees[0]["entame"]
assert me.pensees[1].get("recommande") and me.etape(me.n_encheres + 4)["type"] == "carte" and len(me.cartes) == 5
_, faute = demo.jeu_recommande(d, m.contrat, m.decl, m.seq, [pli[1:]])
assert faute and "pli 1, carte 1" in faute
print("ok jeu recommandé")

