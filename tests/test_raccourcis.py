# -*- coding: utf-8 -*-
"""Bridge Coach devenu Je bridge (2.0), puis J'ai bridge (2.1) : les raccourcis Windows renommés, l'icône remplacée ; rien dans un dossier de
développement ; les séances .bc.json renommées .jb.json une fois, et l'inverse pour revenir à une version 1.x."""
import os, sys, tempfile
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESSAI = tempfile.mkdtemp(prefix="essai-raccourcis-")
os.environ["BRIDGE_COACH_DONNEES"] = ESSAI
sys.path.insert(0, os.path.join(ICI, "src"))
import raccourcis, rapport

assert not raccourcis.a_faire(ICI)                         # un dépôt Git, une instance d'essai : rien à renommer

# Windows (simulé dans des dossiers d'essai) : les .lnk prennent le nouveau nom, l'icône de .installeur est remplacée
prog, menu, bureau = (os.path.join(ESSAI, x) for x in ("prog", "menu", "bureau"))
for x in (os.path.join(prog, ".installeur"), os.path.join(prog, "src"), menu, bureau): os.makedirs(x)
open(os.path.join(prog, ".installeur", "icone.ico"), "wb").write(b"ancienne")
open(os.path.join(prog, "src", "icone.ico"), "wb").write(b"neuve")
open(os.path.join(menu, "Bridge Coach.lnk"), "wb").write(b"m"); open(os.path.join(bureau, "Je bridge.lnk"), "wb").write(b"b")
open(os.path.join(bureau, "Bridge Coach.lnk"), "wb").write(b"vieux")       # les deux anciens : le plus récent reste
fait = raccourcis.windows(prog, menu=menu, dossiers_bureau=[bureau])
assert open(os.path.join(prog, ".installeur", "icone.ico"), "rb").read() == b"neuve"
assert sorted(os.listdir(menu)) == ["J'ai bridge.lnk"] and os.listdir(bureau) == ["J'ai bridge.lnk"]
assert open(os.path.join(bureau, "J'ai bridge.lnk"), "rb").read() == b"b"
assert raccourcis.windows(prog, menu=menu, dossiers_bureau=[bureau]) == []   # une deuxième fois : plus rien à faire
assert fait
# Mac : sans « Je bridge.app » ni « Bridge Coach.app », rien
assert raccourcis.mac(prog, applications=os.path.join(ESSAI, "Applications")) == []

# les séances : .bc.json devient .jb.json (versions/ et corbeille comprises), sauf si le nom est pris ; puis l'inverse
d = os.path.join(rapport.SEANCES, "2026-11"); os.makedirs(os.path.join(d, "versions"))
for f in ("a.bc.json", "versions/a-v-2026-11-01-101010.bc.json", "b.bc.json", "b.jb.json"):
    open(os.path.join(d, f), "w").write(f)
c = os.path.join(rapport.DONNEES, "corbeille", "2026-11-02-x"); os.makedirs(c); open(os.path.join(c, "x.bc.json"), "w").write("x")
assert rapport.renommer_extension(rapport.ANCIEN_BC, rapport.BC) == 3
assert sorted(os.listdir(d)) == ["a.jb.json", "b.bc.json", "b.jb.json", "versions"]   # b.jb.json existait : b.bc.json reste
assert os.listdir(os.path.join(d, "versions")) == ["a-v-2026-11-01-101010.jb.json"] and os.listdir(c) == ["x.jb.json"]
assert rapport.renommer_extension(rapport.BC, rapport.ANCIEN_BC) == 3                 # retour à une 1.x : b.bc.json gardé tel quel
assert "a.bc.json" in os.listdir(d) and os.listdir(c) == ["x.bc.json"]
assert rapport.nom_seance("/x/2026-11-05-tournoi.bc.json") == "tournoi" == rapport.nom_seance("/x/tournoi.jb.json")
print("ok")
