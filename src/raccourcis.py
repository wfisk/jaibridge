# -*- coding: utf-8 -*-
"""Bridge Coach devenu Je bridge (2.0), puis J'ai bridge (2.1) : au lancement, les raccourcis des versions d'avant prennent
le nouveau nom et la nouvelle icône, sans rien demander. Chaque étape regarde ce qui existe : refaite à chaque lancement,
elle ne fait rien une fois tout renommé (rien à retenir dans etat.json).

Windows : les raccourcis « Je bridge.lnk » et « Bridge Coach.lnk » du Bureau et du menu Démarrer deviennent
« J'ai bridge.lnk » (même cible, bridge-coach.bat) ; l'icône copiée par l'installateur dans .installeur\\icone.ico est
remplacée (les mises à jour ne touchent jamais .installeur) ; le nom dans Paramètres, Applications aussi.
Mac : raccourci-mac.sh --remplacer crée « J'ai bridge.app » et son lien sur le Bureau, met la nouvelle dans le Dock à la
place de l'ancienne, et retire « Je bridge.app » ou « Bridge Coach.app » quand elle ne tourne plus (au lancement suivant
sinon : c'est elle qui a ouvert le programme).

Pas dans un dossier de développement (dépôt Git) ni dans une instance d'essai (BRIDGE_COACH_DONNEES) : rien n'y est
installé pour les membres. Une erreur ne gêne jamais l'ouverture : elle est écrite dans le journal, c'est tout.
"""
import glob, os, shutil, subprocess, sys
import identite, maj

RACINE = maj.RACINE
ID_WINDOWS = "{B43767D5-8686-4A7E-9C07-840BC82ABE02}_is1"   # l'AppId de bridge-coach.iss : l'entrée de Paramètres, Applications


def a_faire(racine=RACINE):
    return not maj.est_depot_git(racine) and not os.environ.get("BRIDGE_COACH_DONNEES")


def bureaux():
    """Les dossiers Bureau possibles (OneDrive le déplace souvent)."""
    h = os.path.expanduser("~")
    return [d for d in (os.path.join(h, "Desktop"), *glob.glob(os.path.join(h, "OneDrive*", "Desktop")),
                        *glob.glob(os.path.join(h, "OneDrive*", "Bureau"))) if os.path.isdir(d)]


def windows(racine=RACINE, menu=None, dossiers_bureau=None):
    """Renomme les raccourcis et remplace l'icône ; renvoie ce qui a été fait (une liste de textes)."""
    fait = []
    icone = os.path.join(racine, ".installeur", "icone.ico")
    neuve = os.path.join(racine, "src", "icone.ico")
    if os.path.isfile(icone) and os.path.isfile(neuve) and open(icone, "rb").read() != open(neuve, "rb").read():
        shutil.copyfile(neuve, icone); fait.append("icône")
    menu = menu or os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs")
    for d in [menu] + (dossiers_bureau if dossiers_bureau is not None else bureaux()):
        neuf = os.path.join(d, identite.NOM + ".lnk")
        for vieux in (os.path.join(d, n + ".lnk") for n in identite.ANCIENS_NOMS):
            if os.path.isfile(vieux):
                if os.path.exists(neuf): os.remove(vieux)
                else: os.replace(vieux, neuf)
                fait.append(neuf)
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{ID_WINDOWS}",
                                0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as k:
                if winreg.QueryValueEx(k, "DisplayName")[0] in identite.ANCIENS_NOMS:
                    winreg.SetValueEx(k, "DisplayName", 0, winreg.REG_SZ, identite.NOM); fait.append("Applications")
        except OSError:
            pass                                           # installé à la main (installer.bat) : pas d'entrée
    return fait


def mac(racine=RACINE, applications="/Applications"):
    """L'application « J'ai bridge » à la place de « Je bridge » ou « Bridge Coach » ; renvoie ce qui a été fait."""
    neuve = os.path.join(applications, identite.NOM + ".app")
    if not any(os.path.isdir(os.path.join(applications, n + ".app")) for n in identite.ANCIENS_NOMS): return []
    subprocess.run([os.path.join(racine, "raccourci-mac.sh"), "--remplacer"], check=True, capture_output=True,
                   stdin=subprocess.DEVNULL, timeout=120)
    return [neuve]


def migrer(journal=print):
    if not a_faire(): return []
    try:
        fait = windows() if sys.platform == "win32" else mac() if sys.platform == "darwin" else []
        if fait: journal(f"{identite.NOM} : raccourcis renommés ({', '.join(fait)})")
        return fait
    except Exception as ex:                                # jamais bloquant
        journal(f"{identite.NOM} : raccourcis non renommés ({type(ex).__name__} : {ex})")
        return []
