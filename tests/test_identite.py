# -*- coding: utf-8 -*-
"""J'ai bridge (2.1) : ce que les membres voient ne dit plus « Bridge Coach » ni « Je bridge », sauf pour nommer un ancien
nom ou les dossiers cachés qui gardent le premier (réglages, programme sur Mac)."""
import os, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ICI, "src"))
import identite

assert identite.NOM == "J'ai bridge" and identite.ANCIENS_NOMS == ("Je bridge", "Bridge Coach")
assert identite.DEPOT == "wfisk/jaibridge" and identite.SITE == "https://jaibridge.fr"
assert identite.ARCHIVES == ("jaibridge", "jebridge", "bridge-coach")
VUS = ["help/index.html", "README.md", "LICENSE", "installer/notes-de-version.md", "installer/mac/ressources/bienvenue.html",
       "installer/mac/ressources/fin.html", "installer/mac/distribution.xml", "bridge-coach.exemple.ini", "installer.bat",
       "installer.sh"] + [os.path.join("src", "interface", f) for f in os.listdir(os.path.join(ICI, "src", "interface")) if f.endswith(".py")]
PERMIS = ("anciennement", "avant la 2.0", "Application Support/Bridge Coach", "%APPDATA%\\Bridge Coach", "déjà Bridge Coach",
          "son ancien nom", "ses anciens noms", "ANCIENS_NOMS", "2.0.0", "avant la 2.1", "`jebridge-fichiers`",
          "aux anciens noms du programme", "pour les liens déjà envoyés")
restes = [f"{f}:{i}: {l.strip()[:90]}" for f in VUS for i, l in enumerate(open(os.path.join(ICI, f), encoding="utf-8"), 1)
          if ("Bridge Coach" in l or "Je bridge" in l or "jebridge" in l) and not any(p in l for p in PERMIS)]
assert not restes, "\n".join(restes)
print("ok")
