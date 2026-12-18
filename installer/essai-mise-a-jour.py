# -*- coding: utf-8 -*-
"""Essai de GitHub Actions : une installation d'une version d'avant (1.19, Bridge Coach) se met à jour avec la nouvelle
archive, par son propre maj.py, comme chez les membres quand ils cliquent sur « Rechercher une mise à jour ».

    <ancien dossier>/.venv/…/python -I -X utf8 installer/essai-mise-a-jour.py <ancien dossier> <nouvelle archive.zip>

Seul le téléchargement est sauté (la nouvelle version n'est pas encore publiée pendant l'essai) : maj.poser de
l'ancienne version pose l'archive, réinstalle les bibliothèques si elles ont changé et vérifie que le programme se charge.
"""
import os, sys

dossier, archive = map(os.path.abspath, sys.argv[1:3])
sys.path.insert(0, os.path.join(dossier, "src"))
import maj                                                  # celui de l'ancienne version

avant = maj.version_locale(dossier)
ok = maj.poser(open(archive, "rb").read(), racine=dossier)
apres = maj.version_locale(dossier)
print(f"Mise à jour de {avant} vers {apres} : {'réussie' if ok else 'ÉCHEC, ancien programme remis'}")
assert ok and os.path.exists(os.path.join(dossier, "src", "identite.py")), "le nouveau programme n'est pas en place"
# La prochaine mise à jour : le maj.py posé doit se lancer comme l'application le lance (python -I, sans que son dossier
# soit dans sys.path) ; de la 2.0.0 à la 2.4.0, il s'arrêtait sur « import identite » (2026-12-18).
import subprocess, tempfile
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(dossier, "src", "maj.py")],
                   cwd=tempfile.gettempdir(), capture_output=True, text=True)
print(r.stdout.strip(), r.stderr.strip()[-300:])
assert r.returncode == 2 and "usage" in r.stdout, "le nouveau maj.py ne se lance pas comme l'application le lance"
