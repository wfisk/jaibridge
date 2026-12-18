# -*- coding: utf-8 -*-
"""La mise à jour sur une copie du programme : une bonne version se pose, une version abîmée est retirée."""
import io, os, subprocess, sys, tempfile, zipfile
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ICI, "src"))
import maj

assert maj.plus_recente(["v1.9", "v1.10", "essai", "v1.2"]) == "1.10" and maj.plus_recente(["essai"]) is None
assert maj.cle("1.10") > maj.cle("1.9")
sommes = "ab12  bridge-coach-1.5.zip\ncd34 *Bridge-Coach.pkg\n"
assert maj.empreinte_de(sommes, "bridge-coach-1.5.zip") == "ab12" and maj.empreinte_de(sommes, "Bridge-Coach.pkg") == "cd34"
assert maj.empreinte_de(sommes, "autre.zip") is None
import hashlib
maj.verifier(b"x", hashlib.sha256(b"x").hexdigest(), "x")
try: maj.verifier(b"y", hashlib.sha256(b"x").hexdigest(), "y"); raise AssertionError("empreinte fausse acceptée")
except ValueError: pass

fichiers = subprocess.run(["git", "ls-files"], cwd=ICI, capture_output=True, text=True).stdout.split()
python = os.path.join(ICI, ".venv", "bin", "python") if os.name != "nt" else os.path.join(ICI, ".venv", "Scripts", "python.exe")


def archive(version, abimer=False):
    """Une archive comme celles de GitHub : un dossier bridge-coach-<version>/ avec le programme."""
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for f in fichiers:
            texte = open(os.path.join(ICI, f), "rb").read()
            if f == "src/rapport.py" and abimer: texte += b"\n)\n"
            z.writestr(f"bridge-coach-{version}/{f}", texte)
        z.writestr(f"bridge-coach-{version}/VERSION", version + "\n")
    return b.getvalue()


def copie():
    r = tempfile.mkdtemp(prefix="essai-maj-")
    for f in fichiers:
        os.makedirs(os.path.dirname(os.path.join(r, f)) or r, exist_ok=True)
        open(os.path.join(r, f), "wb").write(open(os.path.join(ICI, f), "rb").read())
    open(os.path.join(r, "VERSION"), "w").write("1.0\n")
    os.makedirs(os.path.join(r, ".venv")); open(os.path.join(r, ".venv", "temoin"), "w").write("x")
    return r


r = copie()
assert maj.poser(archive("1.1"), r, python=python, journal=lambda t: None)
assert maj.version_locale(r) == "1.1" and os.path.exists(os.path.join(r, ".venv", "temoin"))
# l'ancien programme est gardé : la mise à jour peut être annulée, une fois, sans rien télécharger
a = maj.annulable(r)
assert a and a["avant"] == "1.0" and a["apres"] == "1.1"
assert maj.annuler(r, python=python, journal=lambda t: None)
assert maj.version_locale(r) == "1.0" and os.path.exists(os.path.join(r, ".venv", "temoin"))
assert not os.path.exists(os.path.join(r, ".ancien-programme")) and maj.annulable(r) is None
try: maj.annuler(r, python=python, journal=lambda t: None); raise AssertionError("annulée deux fois")
except ValueError: pass

r = copie()
assert not maj.poser(archive("1.2", abimer=True), r, python=python, journal=lambda t: None)
assert maj.version_locale(r) == "1.0" and os.path.exists(os.path.join(r, ".venv", "temoin"))
assert b"\n)\n" not in open(os.path.join(r, "src", "rapport.py"), "rb").read()

# J'ai bridge (2.1) : le dépôt wfisk/jaibridge ; l'archive jaibridge-X.Y.zip, sinon jebridge-X.Y.zip (2.0), sinon
# bridge-coach-X.Y.zip (1.x)
import json
assert maj.DEPOT == "wfisk/jaibridge"
for noms, attendu in ((["jaibridge-2.1.zip", "jebridge-2.1.zip", "bridge-coach-2.1.zip"], "jaibridge-2.1.zip"),
                      (["jebridge-2.1.zip", "bridge-coach-2.1.zip"], "jebridge-2.1.zip"), (["bridge-coach-2.1.zip"], "bridge-coach-2.1.zip")):
    contenu = {n: n.encode() for n in noms}
    pages = {"https://api.github.com/repos/wfisk/jaibridge/releases/tags/v2.1":
             json.dumps({"assets": [{"name": n, "browser_download_url": "u/" + n} for n in noms + ["SHA256SUMS"]]}).encode(),
             "u/SHA256SUMS": "".join(f"{hashlib.sha256(v).hexdigest()}  {n}\n" for n, v in contenu.items()).encode()}
    pages.update({"u/" + n: v for n, v in contenu.items()})
    vrai, maj.lire = maj.lire, lambda url, delai=20: pages[url]
    try: assert maj.archive_verifiee("2.1", journal=lambda t: None) == attendu.encode()
    finally: maj.lire = vrai
# l'application Mac rouverte : « J'ai bridge.app », sinon une ancienne pas encore renommée, sinon aucune
d = tempfile.mkdtemp(prefix="essai-applications-")
assert maj.application_mac(d) is None
os.makedirs(os.path.join(d, "Bridge Coach.app")); assert maj.application_mac(d).endswith("Bridge Coach.app")
os.makedirs(os.path.join(d, "Je bridge.app")); assert maj.application_mac(d).endswith("Je bridge.app")
os.makedirs(os.path.join(d, "J'ai bridge.app")); assert maj.application_mac(d).endswith("J'ai bridge.app")
print("ok")

# Lancé comme l'application le lance (python -I, depuis un autre dossier) : il doit se charger. De la 2.0.0 à la 2.4.0,
# « import identite » échouait sous -I et la mise à jour ne commençait jamais (2026-12-18).
import subprocess, tempfile
r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "maj.py")],
                   cwd=tempfile.gettempdir(), capture_output=True, text=True)
assert r.returncode == 2 and "usage" in r.stdout, (r.returncode, r.stderr[-300:])
print("maj.py se lance sous -I : ok")
