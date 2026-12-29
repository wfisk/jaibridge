# -*- coding: utf-8 -*-
"""La réserve de donnes : pour chaque thème, des donnes trouvées et notées d'avance (l'utilisateur, 2026-12-28), dans
banque/<thème>.jsonl, une par ligne :

    {"id": "3f0c2a9b", "donne": "PARD…VVN", "cas": 2 | "presque" | null, "montre": "…", "accord": 87, "chances": {…}}

« souple » : la donne ne répond qu'à la version large du thème (donnes.SOUPLE : un squeeze que rien n'annonce) ; après les autres.
« donne » est le texte de donnes.texte_de ; « id » en vient et ne change jamais : une analyse faite d'avance pourra s'y
rattacher. Elle sert quand la recherche ne trouve rien, et d'abord pour les thèmes LENTS. Une donne déjà donnée au même
professeur (deja) ne revient pas tant qu'il en reste d'autres. Elle est tournée pour que le donneur et la vulnérabilité soient
ceux du numéro voulu, et toujours vérifiée : les règles des enchères ont pu changer depuis.

Remplir : .venv/bin/python -I -X utf8 src/outils/remplir_banque.py"""
import hashlib, json, os, random, re, unicodedata

DOSSIER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "banque")
LENTS = ("Hold-up", "Mise en main", "Squeeze", "Jeu de la carte avancé")   # la réserve d'abord : plus de 15 s par donne
ATTENTE = 40                                               # secondes : avec une réserve, on cherche une donne neuve moins longtemps
ESSAIS = 12                                                # donnes de la réserve vérifiées avant de renoncer
_LUES = {}


def fichier(theme):
    x = unicodedata.normalize("NFD", theme.lower()).encode("ascii", "ignore").decode()
    return os.path.join(DOSSIER, re.sub(r"[^a-z0-9]+", "-", x).strip("-") + ".jsonl")


def identite(texte): return hashlib.md5(texte.encode()).hexdigest()[:8]


def lire(theme):
    """Les donnes de la réserve pour ce thème ([] s'il n'y en a pas), relues si le fichier a changé."""
    f = fichier(theme)
    try: date = os.path.getmtime(f)
    except OSError: return []
    if _LUES.get(theme, (None,))[0] != date:
        with open(f, encoding="utf-8") as x: _LUES[theme] = (date, [json.loads(l) for l in x if l.strip()])
    return _LUES[theme][1]


def relative(donneur, vul):
    """(le camp du donneur est vulnérable, l'autre l'est) : ce qui compte pour les enchères, quelle que soit la place."""
    ns, eo = vul in ("N-S", "Tous"), vul in ("E-O", "Tous")
    return (ns, eo) if donneur in "NS" else (eo, ns)


def tourner(d, donneur):
    """Les mains, la table tournée pour que ce siège soit donneur."""
    k = "NESO".index(donneur) - "NESO".index(d["donneur"])
    return {"NESO"[("NESO".index(s) + k) % 4]: m for s, m in d["mains"].items()}


def choisir(n, theme, quoi=None, deja=(), rnd=random):
    """Une donne de la réserve pour le numéro n, comme donnes.chercher_cas : (n, thème, mains, True, chances, plus), plus
    avec « banque » : son id ; None s'il n'y en a pas. quoi : le cas voulu (un numéro, "presque") : d'abord ceux-là, sinon un
    autre cas du thème. deja : les id déjà donnés."""
    import donnes, cas_themes
    donneur, vul = donnes.SIEGES[(n - 1) % 4], donnes.VUL16[(n - 1) % 16]
    if donnes.COMBINE in theme or donnes.impossible(theme, vul): return None
    deja = set(deja); r = relative(donneur, vul); candidates = []
    for x in lire(theme):
        if x["id"] in deja or (x["cas"] == "presque") != (quoi == "presque"): continue
        d = donnes.lire_texte(x["donne"])
        if relative(d["donneur"], d["vul"]) == r: candidates.append((x["cas"] != quoi, bool(x.get("souple")), rnd.random(), x, d))
    base = donnes.drury_tout if theme == "Drury" else donnes.THEMES[theme]
    for *_, x, d in sorted(candidates, key=lambda y: y[:3])[:ESSAIS]:
        e = donnes.Essai(dict(n=n, donneur=donneur, vul=vul, mains=tourner(d, donneur)))
        if quoi == "presque": bonne = donnes.presque_de(theme)[1](cas_themes.Vue(e)) and not base(e)
        else: bonne = base(e) or (x.get("souple") and theme in donnes.SOUPLE and donnes.SOUPLE[theme](e))
        if not bonne: continue
        plus = {"accord": x["accord"], "banque": x["id"]}
        if x.get("montre"): plus["cas"] = x["montre"]
        if quoi == "presque": plus["presque"] = True
        return n, theme, e.mains, True, None if quoi == "presque" else e.chances, plus
    return choisir(n, theme, None, deja, rnd) if quoi == "presque" else None


def fichier_prises():
    """Les donnes de la réserve déjà données sur cet ordinateur : {thème: [id]}, à côté des réglages (le site, lui, les relit
    dans les donnes du professeur : Donne.exemple)."""
    import rapport
    return os.path.join(os.path.dirname(rapport.CONFIG), "banque-prises.json")


def prises():
    try:
        with open(fichier_prises(), encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError): return {}


def noter_prises(neuves):
    """neuves : [(thème, id)]."""
    if not neuves: return
    x = prises()
    for t, i in neuves:
        if i not in x.setdefault(t, []): x[t].append(i)
    try:
        os.makedirs(os.path.dirname(fichier_prises()), exist_ok=True)
        with open(fichier_prises(), "w", encoding="utf-8") as f: json.dump(x, f, ensure_ascii=False)
    except OSError: pass


def donner(arg, deja=(), rnd=None):
    """donnes.chercher_cas avec la réserve : d'abord elle pour un thème lent, sinon quand la recherche n'a rien trouvé. Quand
    tout a été donné et que la recherche ne trouve rien, une donne déjà vue plutôt qu'une donne au hasard."""
    import donnes
    n, theme, graine, delai, (cible, quoi) = arg
    rnd = rnd or random.Random(graine)
    if theme in LENTS:
        x = choisir(n, theme, quoi, deja, rnd)
        if x: return x
    if lire(theme): delai = min(delai, ATTENTE)
    x = donnes.chercher_cas((n, theme, graine, delai, (cible, quoi)))
    if x[3]: return x
    return (None if theme in LENTS else choisir(n, theme, quoi, deja, rnd)) or choisir(n, theme, quoi, (), rnd) or x
