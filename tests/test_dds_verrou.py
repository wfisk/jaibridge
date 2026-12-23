# -*- coding: utf-8 -*-
"""Le solveur double mort, un appel à la fois, sans que l'appelant importe dds_verrou lui-même. Deux fils à la fois
recevaient les cartes l'un de l'autre : « Trying to play card not in hand » dans coups.py (le site, 2026-12-20), ou le
processus tombait. .venv/bin/python -I -X utf8 tests/test_dds_verrou.py"""
import glob, os, re, subprocess, sys

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")

# aucun module du moteur ne prend une fonction du solveur dans endplay.dds (src/outils : à la main, un seul fil)
for f in glob.glob(os.path.join(SRC, "*.py")) + glob.glob(os.path.join(SRC, "encheres", "*.py")):
    if os.path.basename(f) == "dds_verrou.py": continue
    with open(f, encoding="utf-8") as h:
        assert not re.search(r"^\s*from endplay\.dds import", h.read(), re.M), f"{f} : from dds_verrou import …"

# la donne de l'erreur, 4♥ par Nord, entame ♦A : deux fils cherchent les coups des donnes imaginées. Dans un autre
# processus : sans le verrou, le solveur peut l'arrêter net.
CODE = r'''
import sys, threading, time, traceback
sys.path.insert(0, sys.argv[1])
import coups, jeu
d = dict(n=9, donneur="N", vul="E-O", mains={"N": "DX87 ADV87 DX RX", "E": "AV3 R AR92 V9643",
                                            "S": "R52 962 873 AD52", "O": "964 X543 V654 87"})
seq = ["1♥", "contre", "2♥", "passe", "3♥", "passe", "4♥", "passe", "passe", "passe"]
mondes = jeu.donnes_du_declarant(d, "N", seq, "♦A", 60)
assert len(mondes) == 60 and all("A" in m["E"].split()[2] for m in mondes)      # l'entame reste chez l'entameur
seul = [coups.analyser(m, "♥", "N", "♦A", lignes=1) for m in mondes[:40]]
erreurs = []; vus = {}
def fil(k):
    try: vus[k] = [coups.analyser(m, "♥", "N", "♦A", lignes=1) for m in (mondes[:40] if k else mondes[:40][::-1])]
    except Exception: erreurs.append(traceback.format_exc())
fils = [threading.Thread(target=fil, args=(k,)) for k in (0, 1)]
for t in fils: t.start()
for t in fils: t.join()
assert not erreurs, erreurs[0]
assert vus[1] == seul and vus[0][::-1] == seul, "deux fils ne trouvent pas les mêmes coups qu'un seul"
'''
try:
    import endplay.dds                                     # noqa: F401
except ImportError:
    print("dds_verrou : endplay absent, rien à vérifier")
    sys.exit(0)
p = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", CODE, SRC], capture_output=True, text=True, encoding="utf-8")
assert p.returncode == 0, f"code {p.returncode}\n{p.stdout}{p.stderr}"
print("dds_verrou : OK")
