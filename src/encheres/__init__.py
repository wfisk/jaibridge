# -*- coding: utf-8 -*-
"""Enchères recommandées calculées sans Claude (étape 2 : les deux camps enchérissent).

    from encheres import encherir
    r = encherir(donne)      # donne = un élément de <nom>.jb.json["donnes"]
    r["encheres"]            # séquence depuis le donneur : ["1♠", "2♥", "2♠", ...]
    r["explications"]        # [(siège, enchère, explication)] pour les quatre joueurs
    r["contrat"], r["declarant"], r["statut"]   # contrat : "4♠", "3♥X"… ; statut : "complète" ou "non couverte : …"
"""
from .main import Main, COULEURS, MAJEURES
from . import sef2024 as S
from .sef2024 import Appel, Info, NonCouverte, e, rang, MANCHE, SEUIL_MANCHE, PETIT_CHELEM, GRAND_CHELEM

ROT = ["N", "E", "S", "O"]
PART = {"N": "S", "S": "N", "E": "O", "O": "E"}
DOUBLES = ("contre", "surcontre")


def camp(s): return "NS" if s in "NS" else "EO"


# ---------------------------------------------------------------- règles du fichier (systems/<système>/regles.yaml)
_SYSTEME = {}
import threading, contextvars, re, zlib, os as _os
_VERROU = threading.Lock()      # l'application les charge d'avance dans un fil à part : une seule lecture à la fois
# Le système des robots : celui de la donne (donne["systeme"]), sinon celui choisi pour tout le programme (choisir_systeme ;
# la variable d'environnement le passe aux processus de rapport.py et des bancs), sinon le SEF 2024.
SYSTEME_DEFAUT = _os.environ.get("BRIDGE_COACH_SYSTEME") or "sef-2024"
_COURANT = contextvars.ContextVar("systeme_courant", default=None)   # pendant un encherir : par fil, sans se mélanger


def choisir_systeme(nom):
    """Le système des robots pour tout le programme, et pour les processus qu'il lance."""
    global SYSTEME_DEFAUT
    SYSTEME_DEFAUT = nom or "sef-2024"; _os.environ["BRIDGE_COACH_SYSTEME"] = SYSTEME_DEFAUT


# Les options des robots (« options: » d'un regles.yaml, cochées dans Système, etat.json « options_robots ») : la
# variable d'environnement les passe aux processus de rapport.py et des bancs, comme le système.
# None : rien n'est choisi, les robots jouent les options marquées « defaut: oui ».
OPTIONS = ({x.strip() for x in _os.environ["BRIDGE_COACH_OPTIONS"].split(",") if x.strip()}
           if "BRIDGE_COACH_OPTIONS" in _os.environ else None)


def choisir_options(noms):
    """Les options que jouent les robots, pour tout le programme : les règles sont relues à la prochaine donne."""
    global OPTIONS
    OPTIONS = {str(x).strip() for x in (noms or ()) if str(x).strip()}
    _os.environ["BRIDGE_COACH_OPTIONS"] = ",".join(sorted(OPTIONS))
    with _VERROU: _SYSTEME.clear()


_YAML_LU = {}


def _regles_yaml(chemin):
    """Le regles.yaml lu, gardé tant que le fichier ne change pas : le lire prend 2 secondes (ruamel sans son module
    en C), et la page de l'application le demandait trois fois, 6 secondes avant d'apparaître."""
    import os
    cle = (chemin, os.path.getmtime(chemin))
    if cle not in _YAML_LU:
        from ruamel.yaml import YAML
        with open(chemin, encoding="utf-8") as f: y = YAML(typ="safe").load(f)
        for k in [k for k in _YAML_LU if k[0] == chemin]: del _YAML_LU[k]
        _YAML_LU[cle] = y
    return _YAML_LU[cle]


def options_du_systeme(nom=None):
    """{nom de l'option: (ce qu'elle fait, jouée par défaut, groupe « SEF » ou « hors SEF »)} : les options du regles.yaml
    du système (et de sa base), dans l'ordre du fichier."""
    import os
    racine = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out, nom, coupees = {}, nom or systeme_actif(), set()
    try:
        while nom:                                       # le système, puis sa base : ce qu'il coupe n'est pas une option
            y = _regles_yaml(os.path.join(racine, "systems", nom, "regles.yaml"))
            coupees |= {str(x).lower() for x in (y.get("sans") or [])}
            for k, v in (y.get("options") or {}).items():
                v = v if isinstance(v, dict) else {"texte": v}
                if str(k).lower() not in coupees:
                    out.setdefault(str(k), (str(v.get("texte") or ""), str(v.get("defaut", "")).lower() in ("oui", "true"),
                                            str(v.get("groupe") or "SEF")))
            nom = y.get("base")
    except Exception:
        pass
    return out


def options_jouees(nom=None):
    """Les options que les robots jouent maintenant : celles choisies, sinon celles par défaut."""
    o = options_du_systeme(nom)
    return {k for k, (_t, d, _g) in o.items() if (k in OPTIONS if OPTIONS is not None else d)}


def systeme_actif():
    return _COURANT.get() or SYSTEME_DEFAUT


def convention_active(nom):
    """La convention (le « nom: » de regles.yaml : Stayman, Spoutnik, Blackwood…) est-elle jouée dans le système actif ?
    Un système la coupe par sa liste « sans: » (un système pour débutants : le SEF sans certaines conventions)."""
    sy = systeme()
    return not (sy is not None and nom.lower() in {x.lower() for x in getattr(sy, "sans", ())})


def systeme(nom=None):
    """Les règles écrites dans systems/<nom>/regles.yaml (src/regles.py), ou None si elles ne
    peuvent pas être lues (ruamel.yaml absent, fichier en erreur : le moteur garde son code).
    La première lecture prend 2 à 3 secondes (le fichier, puis ses milliers de conditions) : l'application
    l'appelle dès son ouverture, en arrière-plan (app.precharger). Sans nom : le système actif (systeme_actif)."""
    nom = nom or systeme_actif()
    if nom in _SYSTEME: return _SYSTEME[nom]
    with _VERROU:
        return _systeme(nom)


def _systeme(nom):
    if nom not in _SYSTEME:
        import os, sys
        racine = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        sys.path.insert(0, os.path.join(racine, "src"))
        try:
            from regles import charger
            _SYSTEME[nom] = charger(os.path.join(racine, "systems", nom, "regles.yaml"), OPTIONS)
        except Exception as ex:                          # ImportError, ErreurRegles…
            print(f"(règles {nom} non lues : {ex} ; le moteur utilise son code)", file=sys.stderr)
            _SYSTEME[nom] = None
    return _SYSTEME[nom]


def cle_regles(seq, i0, s):
    """La séquence telle que l'écrit le fichier de règles, vue du camp de s : depuis l'ouverture,
    nos enchères telles quelles (passes comprises), celles des adversaires entre parenthèses
    (leurs passes omises). Ex. ('1♦', '(1♠)')."""
    debut = next(k for k, b in enumerate(seq) if b != "passe")
    nous = camp(ROT[(i0 + debut) % 4]) == camp(s)       # notre camp a ouvert
    out = []
    for k in range(debut, len(seq)):
        qui = ROT[(i0 + k) % 4]
        if camp(qui) == camp(s): out.append(seq[k])
        elif seq[k] == "surcontre" and nous and SURCONTRE_TRANSPARENT: continue   # leur surcontre sur notre contre ne
        elif seq[k] != "passe": out.append(f"({seq[k]})")                         # change pas nos enchères (SEF p. 73)
    return tuple(out)


NOM_COULEUR = {"♠": ("pique", "piques"), "♥": ("cœur", "cœurs"), "♦": ("carreau", "carreaux"), "♣": ("trèfle", "trèfles")}
NOMBRE = {2: "deux", 3: "trois", 4: "quatre", 5: "cinq", 6: "six", 7: "sept", 8: "huit", 9: "neuf", 10: "dix"}
LETTRE = {"T": "♣", "K": "♦", "C": "♥", "P": "♠"}


def decrire_main(m, r, mo):
    """« 5 H, six piques, trois cœurs, singleton carreau » : ce qui compte pour cette enchère."""
    utiles = set(mo["L"]) | {c for c in COULEURS if m.L[c] >= 5}
    if r.enchere[0].isdigit() and r.enchere[1:] in COULEURS: utiles.add(r.enchere[1:])
    morceaux = [f"{m.hcp} H"]
    for c in COULEURS:
        if m.L[c] == 0: morceaux.append(f"chicane {NOM_COULEUR[c][0]}")
        elif m.L[c] == 1: morceaux.append(f"singleton {NOM_COULEUR[c][0]}")
        elif c in utiles: morceaux.append(f"{NOMBRE.get(m.L[c], m.L[c])} {NOM_COULEUR[c][1]}")
    if mo["reg"] and m.reguliere: morceaux.append("main régulière")
    return ", ".join(morceaux)


def phrase(r, m):
    """La phrase de la règle pour cette main : une des variantes, toujours la même pour la même main (le rapport se relit
    pareil), les blancs remplis (points en chiffres, longueurs en lettres)."""
    v = r.phrase[zlib.crc32(" ".join(m.cartes.values()).encode()) % len(r.phrase)]
    n = lambda c: {0: "aucune", 1: "une"}.get(m.L[c]) or NOMBRE.get(m.L[c], str(m.L[c]))
    return v.format(H=m.hcp, HL=m.hl, nP=n("♠"), nC=n("♥"), nK=n("♦"), nT=n("♣"))


def compte_hld(m, r):
    """« HLD 7 = 5 H + 2 (courtes) » quand la règle compte en HLD."""
    import re
    if "HLD" not in r.condition.texte: return ""
    x = re.search(r"HLD\(([TKCP♠♥♦♣])\)", r.condition.texte)
    atout = LETTRE.get(x[1], x[1]) if x else r.condition.atout
    if not atout: return ""
    from regles import hld_detail
    t, h, courtes, atouts = hld_detail(m, atout)
    return f"HLD {t} = {h} H + {courtes} (courtes)" + (f" + {atouts} (atouts en plus)" if atouts else "")


def vul_vue(donne, s):
    """Les camps vulnérables vus du joueur s : () , ("nous",), ("eux",) ou ("nous", "eux")."""
    v = donne.get("vul", "Personne")
    nous_ns = s in "NS"
    out = []
    if v == "Tous" or v == ("N-S" if nous_ns else "E-O"): out.append("nous")
    if v == "Tous" or v == ("E-O" if nous_ns else "N-S"): out.append("eux")
    return tuple(out)


SA_SUR_MINEURE = True          # après (1♣) 1SA ou (1♦) 1SA, on enchérit comme si le partenaire avait ouvert de 1SA :
                               # Stayman, texas (le livre, intervention à 1SA, 1.1.2 A, 2026-12-13)


def regles_sa_mineure(cle, m, position, vul, partenaire):
    """depuis_regles, mais après notre intervention à 1SA sur une ouverture mineure : d'abord les règles de l'ouverture
    de 1SA (la séquence sans leur ouverture), puis celles de la séquence telle qu'elle est."""
    if SA_SUR_MINEURE and len(cle) >= 2 and cle[0] in ("(1♣)", "(1♦)") and cle[1] == "1SA":
        a = depuis_regles(cle[1:], m, position, vul=vul, partenaire=partenaire)
        if a is not None: return a
    return depuis_regles(cle, m, position, vul=vul, partenaire=partenaire)


def depuis_regles(cle, m, position=None, vul=(), partenaire=None):
    """L'enchère du fichier de règles pour cette séquence, en Appel, ou None (séquence non décrite).
    L'explication dit ce que la main contient, ce que l'enchère montre, le compte des points (HLD),
    le statut de la règle, et l'autre enchère que la main permettait (la règle suivante vraie)."""
    sy = systeme()
    if not sy: return None
    vraies = sy.toutes(cle, m, position, vul, partenaire)
    if not vraies: return None
    r = vraies[0]
    mo = r.condition.montre()
    if mo["pts"] and mo["pts"][1] >= 37: mo["pts"] = (mo["pts"][0], 40)   # pas de maximum : zone ouverte (40)
    if ZONE_DU_TEXTE and mo["pts"] and r.montre:   # « 8–11 H » écrit dans montre : c'est ce que le partenaire lit, même si la
        z = re.match(r"(\d+)[–-](\d+) H\b", r.montre)   # condition ne borne pas (H 8+ : la donne 1 du 12/12, 3♦ après 1♠ X lu 8–40)
        if z and mo["pts"][1] >= 37 and int(z[1]) >= mo["pts"][0] - 1: mo["pts"] = (mo["pts"][0], int(z[2]))
    if getattr(r, "phrase", None):                 # le texte écrit à la main (regles.yaml « phrase: ») : il remplace
        texte = phrase(r, m)                        # la description, le compte HLD et la note
        texte += {"à confirmer": " (à confirmer)", "SA": " (Standard American)"}.get(r.source, "")
    else:
        texte = f"{decrire_main(m, r, mo)} : {r.montre}" if r.montre else decrire_main(m, r, mo)
        compte = compte_hld(m, r)
        if compte: texte += f" ; {compte}"
        texte += {"à confirmer": " (à confirmer)", "SA": " (Standard American)"}.get(r.source, "")
        if r.note: texte += f" — {r.note}"
    autre = next((x for x in vraies[1:] if x.enchere not in (r.enchere, "passe")), None) \
        if cle != "ouverture" else None                 # ouvertures : l'ordre du système suffit
    if autre and r.enchere != "passe":
        texte += f". {autre.enchere} ({autre.montre}) convenait aussi, mais vient après dans le système"
    elif autre:
        texte += f". {autre.enchere} ({autre.montre}) était possible"
    a = Appel(r.enchere, texte, mo["pts"], mo["L"], True if mo["reg"] else None, nature=r.nature,
              atout=r.atout or (r.enchere[1:] if r.enchere[0].isdigit() and r.enchere[1:] != "SA" else None))
    a.alerte = getattr(r, "alerte", False); a.nom = getattr(r, "nom", "")
    return a


ZONE_DU_TEXTE = True           # une condition sans maximum (H 8+) prend le maximum écrit dans « montre » (8–11 H)
COMPLETER_SPOUTNIK = True      # contre Spoutnik sans longueur : la majeure libre (une seule) compte 4 cartes
COMPLETER_REPETE = True        # couleur répétée sans longueur : une carte de plus que montré, 5 au moins, 6 au plus
COMPLETER_APPEL = True         # contre d'appel sans longueur : 3 cartes dans chaque majeure non nommée


def completer(a, s, hist, infos):
    """Ce qu'une enchère du fichier de règles implique sans l'écrire (sa condition est un « ou ») : la longueur
    que les enchères suivantes du partenaire doivent connaître pour trouver le fit."""
    nommees = {b.enchere[1:] for _, b in hist if b.enchere[0].isdigit()}
    libres = [M for M in MAJEURES if M not in nommees]
    if a.enchere == "contre" and not a.L:
        if COMPLETER_SPOUTNIK and a.nature == "spoutnik" and len(libres) == 1: a.L = {libres[0]: 4}
        elif COMPLETER_APPEL and a.nature == "appel" and libres: a.L = {M: 3 for M in libres}
        return
    c = a.enchere[1:]
    if COMPLETER_REPETE and a.enchere[0].isdigit() and c in COULEURS and not (a.L or {}).get(c) \
            and a.nature not in ("controle", "soutien_lent", "demande_arret", "relais", "blackwood", "cue") \
            and any(x == s and b.enchere[1:] == c and b.nature != "relais" for x, b in hist):
        a.L = dict(a.L or {}, **{c: min(max(infos[s].L[c] + 1, 5), 6)})


def couleur_fixee(s, hist):
    """La couleur fixée par le camp de s : la dernière nommée (au palier) par s et par son partenaire, sinon None.
    C'est ce que tout joueur de club lit : 4SA après un fit nommé des deux côtés demande les clés."""
    mine = [b.enchere[1:] for x, b in hist if x == s and b.enchere[0].isdigit()]
    lui = [b.enchere[1:] for x, b in hist if x == PART[s] and b.enchere[0].isdigit()]
    return next((c for c in reversed(lui + mine) if c != "SA" and c in mine and c in lui), None)


BLACKWOOD_SANS_FIT = False     # sans fit, 4SA après une couleur naturelle : Blackwood 3041 (False : quantitatif, SEF 2024 p. 63)
                               # sur la dernière couleur nommée ; décision du joueur et de son partenaire (à confirmer)
SA_BLOQUE_6SA = 31             # sans 4SA quantitatif possible : 6SA dès ce total (0 : on reste à la manche) ; 31 : +44 / +47 IMP sur 2 × 20 000 donnes, 2026-11-18
LIMITE = ("limite", "invite", "conclusion")      # natures d'une enchère qui limite la main


def naturelle(x, b, i, nos, hist):
    """L'enchère b (rang i dans nos, les enchères du camp) est-elle une couleur ou des SA naturels ? Non : les relais
    (Stayman, texas, 2♦ sur 2♣), la réponse au Stayman ou au texas, la 4e couleur forcing, les cue-bids, contrôles,
    Blackwood, et une couleur nommée par les adversaires."""
    if not b.enchere[0].isdigit(): return False
    if b.nature in ("relais", "cue", "controle", "demande_arret", "blackwood", "rois", "spoutnik", "bicolore", "drury"): return False
    if "4e couleur" in (b.texte or ""): return False
    if i and nos[i - 1][0] != x and nos[i - 1][1].nature == "relais" \
            and any(t in (nos[i - 1][1].texte or "") for t in ("Stayman", "texas")): return False
    c = b.enchere[1:]
    return c == "SA" or not any(camp(y) != camp(x) and a.enchere[1:] == c for y, a in hist)


def couleur_sans_fit(s, hist, toujours=False):
    """Sans fit annoncé : la dernière couleur nommée naturellement par le camp de s, quand le partenaire n'a pas limité
    sa main ; 4SA la prend pour atout (Blackwood 3041). None si la dernière enchère naturelle est à SA (4SA reste
    quantitatif, même après un texas) ou si le partenaire s'est limité (systems/conventions/blackwood-3041.md)."""
    if not BLACKWOOD_SANS_FIT and not toujours: return None
    nos = [(x, b) for x, b in hist if camp(x) == camp(s) and b.enchere not in DOUBLES]
    nat = [(x, b) for i, (x, b) in enumerate(nos) if naturelle(x, b, i, nos, hist)]
    if not nat or nat[-1][1].enchere[1:] == "SA": return None
    if any(b.nature in LIMITE or (b.enchere[1:] == "SA" and (x, b) in nat) for x, b in nos if x == PART[s]): return None
    return nat[-1][1].enchere[1:]


QUATRIEME_QUANTITATIF = True   # sans fit, forte main : la 4e couleur sous 3SA, puis 4SA quantitatif sur le SA de l'ouvreur,
                               # au lieu de 6SA directement (SA_BLOQUE_6SA)


def quatrieme_couleur(m, hist, dernier):
    """Le répondant, sans fit, veut inviter au chelem à SA mais 4SA serait un Blackwood : la 4e couleur forcing du
    fichier de règles, sous 3SA, quand la séquence est décrite jusqu'aux réponses de l'ouvreur. Seulement sans
    intervention, au troisième tour. None sinon."""
    sy = systeme()
    if not sy or len(hist) != 3 or len({camp(x) for x, _ in hist}) != 1: return None
    cle = tuple(b.enchere for _, b in hist)
    r = next((r for r in sy.sequences.get(cle, []) if "4e couleur" in (r.montre or "") and r.enchere[0].isdigit()
              and rang(dernier) < rang(r.enchere) < rang("3SA")), None)
    if not r or cle + (r.enchere,) not in sy.sequences: return None
    a = Appel(r.enchere, f"{m.hcp} H, sans fit : 4e couleur forcing, pour chercher le chelem ; sur une réponse à SA, "
              "4SA sera quantitatif", (11, 40), nature="forcing")
    a.alerte = getattr(r, "alerte", False); a.nom = getattr(r, "nom", "")
    return a


def interpreter(cle, enchere, a_dire="", position=None, vul=()):
    """Ce que montre une enchère choisie par un joueur et non par le moteur : la règle du fichier qui la propose pour
    cette séquence (la première que la séquence, le siège et la vulnérabilité permettent, sans regarder la main),
    sinon une lecture naturelle. Le partenaire du joueur continue avec elle."""
    sy = systeme()
    if sy:
        from regles import sequence
        k = cle if isinstance(cle, tuple) else sequence(cle)
        ctx = {"position": position, "vul": vul}
        r = next((r for r in sy.sequences.get(k, []) if r.enchere == enchere
                  and (position is None or r.condition.possible(ctx) is not False)), None)
        if r:
            mo = r.condition.montre()
            if mo["pts"] and mo["pts"][1] >= 37: mo["pts"] = (mo["pts"][0], 40)
            a = Appel(enchere, f"votre enchère : {r.montre}" if r.montre else "votre enchère", mo["pts"], mo["L"],
                      True if mo["reg"] else None, nature=r.nature,
                      atout=r.atout or (enchere[1:] if enchere[0].isdigit() and enchere[1:] != "SA" else None))
            a.alerte = getattr(r, "alerte", False); a.nom = getattr(r, "nom", ""); a.nom = getattr(r, "nom", "")
            return a
    if enchere[0].isdigit() and enchere[1:] != "SA":
        return Appel(enchere, "votre enchère, non décrite par le système : lue comme naturelle", L={enchere[1:]: 4})
    return Appel(enchere, "votre enchère, non décrite par le système" if enchere != "passe" else "",
                 nature="appel" if enchere == "contre" else "")


def encherir(donne, bruit=None, imposees=None, arret=None):
    """Les enchères de la donne, dans le système de la donne (donne["systeme"]) ou le système actif."""
    jeton = _COURANT.set(donne.get("systeme") or SYSTEME_DEFAUT)
    try:
        return _encherir(donne, bruit, imposees, arret)
    finally:
        _COURANT.reset(jeton)


def _encherir(donne, bruit=None, imposees=None, arret=None):
    """bruit = {siège: ±points} : jugement d'un joueur plus optimiste ou plus prudent (simulations).
    imposees : les premières enchères de la séquence, depuis le donneur, déjà faites à la table (un joueur en a choisi
    certaines) ; le moteur reprend après elles. arret : le siège d'un joueur ; on s'arrête quand c'est à lui de parler,
    et « conseil » dit ce que le système lui ferait dire (le bouton Indice)."""
    imposees = list(imposees or [])
    _HUMAIN["siege"] = arret                # son partenaire robot enchérit lisiblement pour lui (DIFFERE_PAS_ETABLI)
    mains = {s: Main(donne["mains"][s]) for s in ROT}
    for s, dv in (bruit or {}).items(): mains[s].hcp += dv
    i0 = ROT.index(donne["donneur"])
    seq, expl, hist, conv = [], [], [], []   # conv : (nature, nom de la convention) de chaque enchère ; hist : [(siège, Appel)] de toutes les enchères autres que passe
    alertes = []                         # les rangs des enchères à alerter (alerte: oui dans regles.yaml)
    ecarts = []                          # les rangs où l'enchère imposée n'est pas celle du système (modele.py)
    infos = {s: Info() for s in ROT}
    global _HIST, _SEQ; _HIST = hist; _SEQ = seq
    etat = dict(dernier=None, par=None, dbl=0)   # plus haute enchère, son auteur, contre / surcontre
    ouvreur = None; statut = "complète"
    for k in range(80):
        s = ROT[(i0 + k) % 4]
        try:
            v = vul_vue(donne, s); global _VUL; _VUL = v
            if ouvreur is None: a = depuis_regles("ouverture", mains[s], k + 1, v) or S.ouverture(mains[s], k + 1)
            else:
                ip = infos[PART[s]]
                dp = next((b for x, b in reversed(hist) if camp(x) == camp(s) and b.enchere not in DOUBLES), None)
                a = suite_controles(mains[s], s, hist, infos, etat) if dp and dp.nature in ("controle", "soutien_lent") and dp is not moi_dernier(hist, s) \
                    else reponse_arret(mains[s], dp, hist, s, etat["dernier"]) if dp and dp.nature == "demande_arret" and dp is not moi_dernier(hist, s) \
                    else regles_sa_mineure(cle_regles(seq, i0, s), mains[s], k % 4 + 1, v,   # le siège (S 1-2 : main passée en réponse)
                                           {"H": ip.pts[0], "L": dict(ip.L)})   # séquence décrite dans le fichier ?
                if a is None and camp(s) == camp(ouvreur): a = cote_ouvreur(mains[s], s, hist, infos, etat, ouvreur)
                elif a is None: a = cote_defense(mains[s], s, hist, infos, etat, seq)
        except NonCouverte as ex:
            statut = f"non couverte : {ex}"; a = Appel("passe", "séquence non couverte")
        except Exception as ex:                          # jamais d'arrêt du rapport : on passe et on le dit
            statut = f"erreur : {type(ex).__name__} {ex}"; a = Appel("passe", "erreur du moteur")
        if ouvreur is not None and statut == "complète":
            a = avant_3sa(mains[s], s, a, hist, infos, etat)
            a = chelem(mains[s], s, a, hist, infos, etat)
            if a.nature == "blackwood" and a.atout and k >= len(imposees) and not convention_active("Blackwood"):
                a = Appel(f"6{a.atout}", f"chelem en vue : 6{a.atout} directement (le système ne joue pas le Blackwood)",
                          nature="conclusion", atout=a.atout)
            a = punir(mains[s], s, a, hist, infos, etat)
            a = sacrifier(mains[s], s, a, hist, infos, etat)
        if not legal(a.enchere, s, etat):
            a = Appel("passe", f"({a.enchere} n'est plus possible)")
        if k >= len(imposees) and s == arret:               # au joueur de parler : on s'arrête, avec l'avis du système
            return dict(encheres=seq, explications=expl, conventions=conv, contrat=None, declarant=None, statut=statut, notes=[], alertes=alertes, ecarts=ecarts,
                        a_vous=True, conseil=dict(enchere=a.enchere, texte=a.texte), montre=montre(infos))
        if k < len(imposees) and imposees[k] != a.enchere:   # l'enchère faite à la table, pas celle du moteur
            ecarts.append(k)
            if not legal(imposees[k], s, etat): raise ValueError(f"{imposees[k]} n'est pas possible ici")
            a = interpreter("ouverture" if ouvreur is None else cle_regles(seq, i0, s), imposees[k], position=k % 4 + 1, vul=v)
            if a.enchere == "4SA" and not a.nature:          # 4SA du joueur, une couleur fixée : Blackwood 3041
                atout = couleur_fixee(s, hist)
                if atout: a = Appel("4SA", f"votre enchère : Blackwood 3041, les clés à {atout}", nature="blackwood", atout=atout)
                elif couleur_sans_fit(s, hist):              # sans fit : la dernière couleur nommée naturellement
                    atout = couleur_sans_fit(s, hist)
                    a = Appel("4SA", f"votre enchère : Blackwood 3041 (atout {atout}, dernière couleur nommée)",
                              nature="blackwood", atout=atout)
                elif couleur_sans_fit(s, hist, toujours=True):   # SEF 2024 p. 63 : sans fit majeur, 4SA est quantitatif
                    a = Appel("4SA", "votre enchère : quantitative, sans couleur fixée (le partenaire passe avec un minimum, "
                              "dit 6SA avec un maximum)", nature="invite")
            oc_ = couleur_adverse(hist, s)
            if oc_ and a.enchere[1:] == oc_ and rang(a.enchere) < rang("3SA") and not a.nature \
                    and any(x == s and b.enchere == "contre" and b.nature == "appel" for x, b in hist) \
                    and any(x == PART[s] and b.enchere not in DOUBLES for x, b in hist):   # le joueur a contré, le partenaire
                a = Appel(a.enchere, f"votre enchère : cue-bid, demande l'arrêt à {oc_} pour jouer 3SA", nature="demande_arret")   # a répondu
            if a.enchere == "5SA" and not a.nature:          # 5SA du joueur après son Blackwood : les rois
                bw = next((b for x, b in reversed(hist) if x == s and b.nature == "blackwood"), None)
                if bw: a = Appel("5SA", f"votre enchère : demande des rois (toutes les clés réunies), atout {bw.atout}",
                                 nature="rois", atout=bw.atout)
        seq.append(a.enchere); expl.append((s, a.enchere, a.texte)); conv.append((a.nature or "", getattr(a, "nom", "") or ""))
        if getattr(a, "alerte", False): alertes.append(len(seq) - 1)
        if a.enchere != "passe":
            completer(a, s, hist, infos)
            hist.append((s, a)); infos[s].montre(a.pts, a.L, a.reguliere)
            if ouvreur is None: ouvreur = s
            if a.enchere == "contre": etat["dbl"] = 1
            elif a.enchere == "surcontre": etat["dbl"] = 2
            else: etat.update(dernier=a.enchere, par=s, dbl=0)
        if fin(seq): break
    d = etat["dernier"]
    decl = next(x for x, a in hist if camp(x) == camp(etat["par"]) and a.enchere[1:] == d[1:]) if d else None
    return dict(encheres=seq, explications=expl, conventions=conv, contrat=(d + "X" * etat["dbl"]) if d else "passe",
                declarant=decl, statut=statut, notes=[], a_vous=False, alertes=alertes, ecarts=ecarts, montre=montre(infos))


def tableau_du_camp(m, part, eux=()):
    """Le tableau du camp, vu d'un joueur : ce qu'il sait après les enchères, pour décider « où et à quelle hauteur »
    (planning/2026-12-13-encheres-du-coach-face-a-la-ffb.md, étape 2). m : sa Main ; part : ce que le partenaire a
    montré ({"pts": [min, max], "L": {couleur: min}, "reg": bool}, comme montre()) ; eux : les couleurs nommées par
    l'adversaire. Ne lit que sa main et les enchères. Pour l'instant un diagnostic (outils/comparer_ffb.py -v), qui
    ne change aucune enchère : les décisions qui le liront viendront une à une, chacune mesurée sur le banc."""
    lo, hi = part["pts"]; hi = min(hi, 40 - m.hcp)
    L = part.get("L", {})
    fits = [c for c in COULEURS if m.L[c] + L.get(c, 0) >= 8]
    fit = max(fits, key=lambda c: (c in MAJEURES, m.L[c] + L.get(c, 0), -COULEURS.index(c))) if fits else None
    valeur = valeur_fit(m, fit, L.get(fit, 0)) if fit else m.hcp + bonus_sa(m)
    den = fit if fit and (fit in MAJEURES or not part.get("reg")) else "SA"
    seuil = SEUIL_MANCHE[den]
    bas, haut = valeur + lo, valeur + hi
    zone = ("chelem probable" if bas >= PETIT_CHELEM else "chelem possible" if haut >= PETIT_CHELEM and bas >= seuil
            else "manche" if bas >= seuil else "manche possible" if haut >= seuil else "partielle")
    arrets = {c: S.arret(m, c) for c in eux}
    return dict(moi=m.hcp, valeur=valeur, partenaire=(lo, hi), fit=fit, longueurs={c: n for c, n in L.items() if n >= 4},
                total=(bas, haut), denomination=den, zone=zone, capitaine=hi - lo <= 4, arrets=arrets)


def tableau_texte(t):
    """Le tableau du camp en une ligne, comme le coach le dirait."""
    fit = f"fit {t['fit']}" if t["fit"] else "pas de fit connu"
    lo, hi = t["partenaire"]; bas, haut = t["total"]
    arr = "".join(f", arrêt {c} {'oui' if v else 'non'}" for c, v in t["arrets"].items())
    return (f"moi {t['moi']} H (vaut {t['valeur']}), partenaire {lo}–{hi}, {fit}, ensemble {bas}–{haut} "
            f"→ {t['zone']} à {t['denomination']}{arr} ; {'je suis capitaine' if t['capitaine'] else 'le partenaire décide'}")


def montre(infos):
    """Ce que chacun a montré, lu par le système (les zones des règles, jamais la main réelle) : {siège: {"pts": [min,
    max], "L": {couleur: min}, "reg": bool}}, comme jeu.lire_encheres mais avec le sens exact de chaque enchère
    (2026-11-22, competition.py : la lecture simple ne voyait pas un 4♠ à 18+)."""
    return {s: {"pts": list(i.pts), "L": dict(i.L), "reg": bool(i.reguliere)} for s, i in infos.items()}


# ---------------------------------------------------------------- vulnérabilité (placer)
_VUL = ()                      # camps vulnérables vus du joueur qui enchérit (posé par encherir)
LOI_FAV, LOI_DEF = 0, 0       # loi des levées : un palier de plus en favorable, de moins en défavorable (0 : la loi seule)


# ---------------------------------------------------------------- chelem (étape 4)
SEUIL_CHELEM_FIT = 31          # points du camp (les miens + le minimum du partenaire) avec un fit de 8+
SEUIL_CONTROLES = 28           # dès ce total avec un fit : on nomme ses contrôles avant de conclure (0 : jamais)
FIT_MONTRE = True              # le fit se lit aussi sur les longueurs montrées (Spoutnik, réponse 4e…)
SOUTIEN_LENT = True            # fit et chelem possible : soutien forcing au palier de 3 plutôt que la manche
LENT_PAS_AU_PALIER_1 = True    # sauf quand le partenaire a nommé la majeure au palier de 1 hors ouverture (1♣ – 1♦ – 1♠ ;
                               # 1♣ – 1♠ pour l'ouvreur) : là le SEF 2024 (p. 53) fait du soutien à 3 une invitation
                               # (11–12 HLD) ; la manche, ou la 4e couleur avec plus (l'utilisateur, 2026-12-20)
# Un fit montré seulement par une enchère de « fit différé » (1♥ – 2♦ : 13+, trois cœurs) n'est pas établi pour le
# partenaire, qui a entendu des carreaux : avant de nommer un contrôle, on fixe l'atout au palier de 3, forcing (soutien
# lent). Sinon le moteur nommait un contrôle (1♥ – 2♦ – 2SA – 3♦ « fit à ♥, contrôle à ♦ ») qu'aucun partenaire ne
# lirait ainsi (donne 17 du 12/11/2026, l'utilisateur).
DIFFERE_PAS_ETABLI = True       # le 2026-11-12 : +15 et -54 IMP, éteint ; remesuré le 2026-11-17 avec src/outils/banc_encheres.py
# (l'avis de l'expert, donne 5 du 17/11 : 1♠ – 2♣ – 2♦ – 3♠, l'atout avant les contrôles) : +8 et +37 IMP sur 2 × 20 000
# donnes (124 et 97 séquences changées) : allumé. Un joueur de club lit 2♥ après 1♠ – 2♣ – 2♦ comme la 4e couleur.
# Le camp du joueur humain de Jouer (arret) le suit de toute façon (son robot partenaire, et son Indice).
_HUMAIN = {"siege": None}       # le siège du joueur humain pendant un appel d'encherir (arret), sinon None
# Après son propre soutien lent (fit fixé au palier de 3, forcing), si le partenaire conclut à la manche, on peut encore
# demander les clés quand le camp a le compte du chelem (SEUIL_CHELEM_FIT) : le soutien lent n'éteint plus la recherche.
LENT_PUIS_CLES = True
# Après mon contrôle, le partenaire conclut à la manche (minimum, ou sans contrôle à montrer sous la manche) : je demande
# encore les clés si chaque couleur qu'il a sautée est contrôlée dans ma main et si le camp a le compte du chelem plus
# cette marge (None : jamais). Donnes 2096 et 2252 (graine 11) : 1♥ – 3SA fitté – 4♣ – 4♥ passe avec 19–20 H en face de 13–15.
# 2026-12-21, banc contre les réponses après contre : marge 2 +27 / −18, 0 −12 / −57, 4 +0 / +2 ; avec toutes les couleurs
# contrôlées : marge 0 +14 / +25 (15 séquences), 2 +39 / 0 (3). Gardé : 0, contrôles complets.
ARRET_PUIS_CLES = 0
ARRET_TOUT_CONTROLE = True     # …et seulement si toutes les couleurs sont contrôlées chez moi ou montrées par le partenaire
DRURY_PLACE = True             # après le 2♣ Drury du partenaire, pas de recherche de chelem
FIT_MINEUR = 8                 # avant 3SA, un fit de 8+ cartes dans la mineure du partenaire… (0 : jamais)
SEUIL_FIT_MINEUR = 29          # …et ce total : 4 de la mineure, forcing, au lieu de 3SA
MINEUR_CLES = True             # …ou 4SA (les clés) si je contrôle moi-même les trois autres couleurs (SEF 2024 p. 64–65 : contrôles
                               # vérifiés, puis le Blackwood ; vu sur 1♦ – 3♦ avec ARD2 R8 A987 RX9, 2026-12-16)
PASSE_PUNITIVE = True          # l'ouvreur recontre après 1x (2y) passe passe : le répondant peut passer (passe embusqué, 2026-11-13)
SURCONTRE_TRANSPARENT = True   # cle_regles : quand nous avons ouvert, leur surcontre est lu comme un passe
PASSE_LIMITE = 3               # placer : le partenaire qui a passé sur leur enchère a au plus son minimum + ces points
DEJA_PASSE = True              # le partenaire du contreur qui a déjà passé sur leur enchère ne revient pas au palier de 3
CONTREUR_SA = True             # le contreur régulier avec l'arrêt redemande 1SA (19–20 HL) ou 2SA (21–22 HL), SEF p. 77
CONTRE_FORT_3SA = True         # contre d'appel fort (18+), réponse en mineure : 3SA, ou le cue-bid qui demande l'arrêt (donne 20 du 12/11)
ARRET_CUE = True               # avant 3SA sans arrêt dans leur couleur : cue-bid qui demande l'arrêt
SEUIL_ACCORD = 31              # total des deux mains pour demander les clés une fois toutes les couleurs contrôlées
INVITE_LARGE = "vul"           # vulnérable, ma zone montrée large (plus de 6 points) : accepter sur le total avec le partenaire
INVITE_VUL = 1                 # …un point de moins vulnérable (manche vulnérable à l'IMP)
INVITE_MILIEU_VUL = 1          # zone étroite : accepter avec ce nombre de points de moins vulnérable
INVITE_PRECIS = 3              # zone du partenaire de cette largeur au plus, la mienne de 5 points ou plus : compter ensemble
INVITE_FORME = True            # sur une invitation dans sa couleur, fit pas encore montré : compter la forme (valeur_fit)
COURTES_SI_PART_LONG = True    # le partenaire a montré autant d'atouts que moi (5+) : mes courtes comptent
COURTES_LONG = {0: 3, 1: 1}    # {longueur: points} d'une couleur courte pour la main longue à l'atout
PART_MARGE = 0                 # part de la fourchette du partenaire comptée en plus de son minimum
MANCHES = ("3SA", "4♥", "4♠", "5♣", "5♦")


def valeur_fit(m, atout, part_l=0):
    """Ce que vaut la main une fois le fit trouvé : l'atout court compte ses courtes, le long compte aussi les siennes,
    moins cher (il n'y coupera pas toujours). part_l : les atouts montrés par le partenaire ; s'il en a montré
    autant que moi (cinq au moins), c'est lui le long et mes courtes comptent (COURTES_SI_PART_LONG)."""
    if m.L[atout] <= 4: return m.dh(atout)
    if COURTES_SI_PART_LONG and part_l >= max(5, m.L[atout]): return m.dh(atout)
    return m.hl + sum(COURTES_LONG.get(m.L[c], 0) for c in COULEURS if c != atout)


AUTONOME = True               # une couleur 7e autonome vaut un fit pour chercher le chelem (donne 1 du 18/12)

def etabli_vrai(d, mine, lui):
    """La couleur d a été nommée par les deux partenaires."""
    return d in mine and d in lui


def autonome(m, d):
    """Une couleur qui se joue seule face à une chicane : sept cartes et au plus une perdante (A R D, ou A R V X)."""
    p = m.cartes[d]
    return m.L[d] >= 7 and (all(h in p for h in "ARD") or all(h in p for h in "ARVX"))


def autonome_sans_fit(m, s, a, hist, infos, dernier):
    """Une couleur 7e autonome que le partenaire n'a pas soutenue, quand 4SA serait quantitatif (SEF 2024 : 4SA est un
    Blackwood après un fit majeur ou un palier de 4). Le livre (chelems, 2.1) : le fit est implicite. Au 2e tour, la
    4e couleur forcing ; au 3e, la couleur répétée au palier de 3, forcing, qui la fixe pour atout (le partenaire
    nomme ses contrôles) ; sinon un contrôle au palier de 4. None si rien de cela."""
    if BLACKWOOD_SANS_FIT or not AUTONOME or not (a.enchere in MANCHES or a.enchere == "passe"): return None
    mine = [b.enchere[1:] for x, b in hist if x == s and b.enchere[0].isdigit()]
    lui = {b.enchere[1:] for x, b in hist if x == PART[s] and b.enchere[0].isdigit()}
    d = next((c for c in mine if c in COULEURS and autonome(m, c)), None)
    part = infos[PART[s]]
    if not d or d in lui or part.pts[0] == 0 or any(camp(x) != camp(s) and b.enchere != "passe" for x, b in hist): return None
    if valeur_fit(m, d, 0) + part.pts[0] < SEUIL_CHELEM_FIT: return None
    if len(hist) == 3:
        return quatrieme_couleur(m, hist, dernier)
    moi = moi_dernier(hist, s)
    if moi and moi.nature == "forcing" and rang(e(3, d)) > rang(dernier):
        return Appel(e(3, d), f"{m.hcp} H, {m.L[d]} cartes à {d}, autonome : forcing, la couleur d'atout, chelem possible",
                     (valeur_fit(m, d, 0), 40), {d: m.L[d]}, nature="soutien_lent", atout=d)
    c = prochain_controle(m, d, dernier, e(6, d))
    if c and rang(c) >= rang("4♣") and rang(c) < rang(e(MANCHE[d], d)):
        return Appel(c, f"{m.hcp} H, {m.L[d]} cartes à {d}, autonome : contrôle au palier de 4, la couleur fixée",
                     (valeur_fit(m, d, 0), 40), nature="controle", atout=d)
    return None


def chelem(m, s, a, hist, infos, etat):
    """Avant de conclure à la manche (ou de passer sur la manche du partenaire) : le chelem ?
    Avec un fit : Blackwood 3041 si le camp a 31+ points (les miens, HLD si j'ai l'atout court,
    + le minimum montré par le partenaire). Sans fit, à SA : 6SA avec 33+ H, 4SA quantitatif
    avec 31–32 H. Rien si le camp a déjà parlé au palier de 4SA ou plus."""
    nos = [b for x, b in hist if camp(x) == camp(s)]
    r = cles_apres_arret(m, s, a, hist, infos, etat)
    if r: return r
    bloque = ("blackwood", "controle") if LENT_PUIS_CLES else ("blackwood", "controle", "soutien_lent")
    if not nos or any(b.nature in bloque or (b.enchere[0].isdigit() and rang(b.enchere) >= rang("4SA")) for b in nos):
        return a
    lent = any(b.nature == "soutien_lent" for b in nos)       # déjà fixé au palier de 3 : seulement les clés, plus de contrôles
    if DRURY_PLACE and any(b.nature == "drury" for x, b in hist if x == PART[s]) \
            and not any(b.nature == "forcing" for x, b in hist if x == s):   # après Drury, la réponse de l'ouvreur place le
        return a                                                           # contrat, sauf son enchère de chelem (3M, SEF 2024)
    dernier = etat["dernier"]
    r = autonome_sans_fit(m, s, a, hist, infos, dernier)
    if r: return r
    if a.enchere in MANCHES and rang(a.enchere) > rang(dernier or "passe"): cible = a.enchere
    elif a.enchere == "passe" and etat["par"] == PART[s] and etat["dbl"] == 0 and dernier in MANCHES: cible = dernier
    else: return a
    part = infos[PART[s]]; d = cible[1:]
    if part.pts[0] == 0: return a                       # le partenaire n'a rien montré
    auto = AUTONOME and d != "SA" and autonome(m, d)   # une couleur autonome : le fit est implicite (le livre, chelems, 2.1)
    if d != "SA" and (auto or m.L[d] + max(part.L[d], 3 if d in [x.enchere[1:] for y, x in hist if y == s] and a.enchere == "passe" else 0) >= 8):
        t = valeur_fit(m, d, part.L[d]) + part.pts[0] + int(PART_MARGE * (min(part.pts[1], 40) - part.pts[0]))
        mine = [b.enchere[1:] for x, b in hist if x == s]; lui = [b.enchere[1:] for x, b in hist if x == PART[s]]
        moi_i = infos[s]
        differe = (DIFFERE_PAS_ETABLI or _HUMAIN["siege"] in (s, PART[s])) and d not in mine \
            and any("fit différé" in (b.texte or "") for x, b in hist if x == s)
        etabli = (d in mine and d in lui) or (FIT_MONTRE and moi_i.L[d] + part.L[d] >= 8 and not differe) or auto
        if SEUIL_CONTROLES and t >= SEUIL_CONTROLES and a.enchere != "passe" and etabli and not lent:
            c = prochain_controle(m, d, dernier, cible)
            if c and auto and not (d in mine and d in lui) and rang(c) < rang("4♣"): c = None   # fit implicite : contrôles au palier de 4
            if c: return Appel(c, f"{m.hcp} H, fit à {d} : chelem possible, cue-bid de contrôle à {c[1:]}", (valeur_fit(m, d, part.L[d]), 40),
                               nature="controle", atout=d)
        elif SOUTIEN_LENT and not lent and SEUIL_CONTROLES and t >= SEUIL_CONTROLES and a.enchere != "passe" and d in lui and d in MAJEURES \
                and not (LENT_PAS_AU_PALIER_1 and _nommee_au_palier_1(hist, PART[s], d)) \
                and moi_i.pts[0] >= 11 and rang(e(3, d)) > rang(dernier):
            return Appel(e(3, d), f"{m.hcp} H, {m.L[d]} cartes à {d} : fit, forcing, chelem possible", (valeur_fit(m, d, part.L[d]), 40),
                         {d: 3}, nature="soutien_lent", atout=d)
        if t >= SEUIL_CHELEM_FIT and rang("4SA") > rang(dernier):
            return Appel("4SA", f"{m.hcp} H, {m.L[d]} cartes à {d} : chelem en vue ({t}+ points ensemble), "
                         f"Blackwood 3041", nature="blackwood", atout=d)
        return a
    if d == "SA" and FIT_MINEUR and rang(dernier) < rang("4♣"):
        lui = {b.enchere[1:] for x, b in hist if x == PART[s] and b.enchere[0].isdigit()}
        fits = [c for c in COULEURS if c not in MAJEURES and c in lui and m.L[c] + part.L[c] >= FIT_MINEUR]
        c = max(fits, key=lambda x: (m.L[x] + part.L[x], x == "♦"), default=None)
        if c:
            t = valeur_fit(m, c, part.L[c]) + part.pts[0]
            if MINEUR_CLES and t >= SEUIL_FIT_MINEUR and rang("4SA") > rang(dernier) \
                    and all(controle(m, x) for x in COULEURS if x != c):
                return Appel("4SA", f"{m.hcp} H, {m.L[c]} cartes à {c} : fit, {t}+ points ensemble, toutes les autres "
                             "couleurs contrôlées dans ma main : Blackwood", nature="blackwood", atout=c)
            if t >= SEUIL_FIT_MINEUR and rang(e(4, c)) > rang(dernier):
                return Appel(e(4, c), f"{m.hcp} H, {m.L[c]} cartes à {c} : fit, {t}+ points ensemble, "
                             "forcing, chelem possible (plutôt que 3SA)", (valeur_fit(m, c, part.L[c]), 40), {c: 4},
                             nature="soutien_lent", atout=c)
    if d == "SA":
        t = m.hcp + part.pts[0]
        if t >= PETIT_CHELEM and rang("6SA") > rang(dernier):
            return Appel("6SA", f"{m.hcp} H : {t}+ points ensemble, petit chelem", nature="conclusion")
        bloque_4sa = couleur_sans_fit(s, hist)           # 4SA serait un Blackwood sur la dernière couleur nommée
        if bloque_4sa and QUATRIEME_QUANTITATIF and t >= PETIT_CHELEM - 2 and part.pts[1] < 40:
            q = quatrieme_couleur(m, hist, dernier)       # la 4e couleur d'abord : sur la réponse à SA de l'ouvreur,
            if q: return q                                # 4SA redevient quantitatif
        if bloque_4sa and SA_BLOQUE_6SA and t >= SA_BLOQUE_6SA and rang("6SA") > rang(dernier):
            return Appel("6SA", f"{m.hcp} H : {t}+ points ensemble ; 4SA serait un Blackwood à {bloque_4sa} : "
                         "petit chelem", nature="conclusion")
        if t >= PETIT_CHELEM - 2 and part.pts[1] < 40 and rang("4SA") > rang(dernier) and not bloque_4sa:
            return Appel("4SA", f"{m.hcp} H : {t}–{m.hcp + part.pts[1]} points ensemble, quantitatif : "
                         "invite au chelem", nature="invite")
    return a


def cles_apres_arret(m, s, a, hist, infos, etat):
    """J'ai nommé un contrôle, le partenaire a conclu à la manche dans l'atout : 4SA (Blackwood) si les couleurs qu'il a
    sautées sont contrôlées chez moi et si le camp a SEUIL_CHELEM_FIT + ARRET_PUIS_CLES points ; sinon None."""
    if ARRET_PUIS_CLES is None or a.enchere != "passe" or etat["par"] != PART[s] or etat["dbl"]: return None
    nos = [(i, x, b) for i, (x, b) in enumerate(hist) if camp(x) == camp(s)]
    if any(b.nature == "blackwood" or (b.enchere[0].isdigit() and rang(b.enchere) >= rang("4SA")) for _, _, b in nos): return None
    mes_ctl = [(i, b) for i, x, b in nos if x == s and b.nature == "controle"]
    if not mes_ctl: return None
    i0, moi = mes_ctl[-1]; d = moi.atout
    if not d or etat["dernier"] != e(MANCHE[d], d) or hist[-1][0] != PART[s] or hist[-1][1].enchere != etat["dernier"]: return None
    if len(hist) - 1 <= i0: return None
    sautes = {c for c in COULEURS if c != d and rang(moi.enchere) < rang(e(S.plus_bas(c, moi.enchere), c)) < rang(etat["dernier"])}
    if any(not controle(m, c) for c in sautes): return None
    if ARRET_TOUT_CONTROLE:
        montres = {b.enchere[1:] for _, x, b in nos if x == PART[s] and b.nature == "controle"}
        if any(not controle(m, c) and c not in montres for c in COULEURS if c != d): return None
    part = infos[PART[s]]
    t = valeur_fit(m, d, part.L[d]) + part.pts[0]
    if t < SEUIL_CHELEM_FIT + ARRET_PUIS_CLES or rang("4SA") <= rang(etat["dernier"]): return None
    return Appel("4SA", f"{m.hcp} H, fit à {d} : {t} points ensemble malgré la manche du partenaire, Blackwood 3041",
                 nature="blackwood", atout=d)


def _nommee_au_palier_1(hist, x, d):
    """x a nommé d pour la première fois au palier de 1, et ce n'était pas l'ouverture de la donne."""
    for i, (y, b) in enumerate(hist):
        if y == x and b.enchere[1:] == d and b.enchere[0].isdigit():
            ouverture = not any(c.enchere[0].isdigit() for _, c in hist[:i])
            return b.enchere[0] == "1" and not ouverture
    return False


def controle(m, c):
    """1 : contrôle du premier tour (as, chicane) ; 2 : du deuxième (roi, singleton) ; 0 : deux perdantes rapides possibles."""
    if m.L[c] == 0 or "A" in m.cartes[c]: return 1
    return 2 if m.L[c] == 1 or "R" in m.cartes[c] else 0


CONTROLE_PALIER = 1            # palier minimum d'un contrôle ; 3 a perdu (−285, −385, −124 IMP) : le moins cher


def prochain_controle(m, d, dernier, cible):
    """Le contrôle le plus économique sous la manche, au palier CONTROLE_PALIER au moins, ou None."""
    for b in sorted((e(max(S.plus_bas(c, dernier), CONTROLE_PALIER), c) for c in COULEURS if c != d), key=rang):
        if rang(b) < rang(cible) and controle(m, b[1:]): return b
    return None


def moi_dernier(hist, s):
    return next((a for x, a in reversed(hist) if x == s and a.enchere not in DOUBLES), None)


def suite_controles(m, s, hist, infos, etat):
    """Le partenaire a nommé un contrôle. Une couleur qu'il a sautée et que je ne tiens pas : deux perdantes
    possibles, on s'arrête à la manche. Toutes tenues et assez de points : on demande les clés. Sinon je nomme
    mon contrôle suivant ; sans contrôle sous la manche, je conclus."""
    dernier = etat["dernier"]
    ctl = [(i, x, a) for i, (x, a) in enumerate(hist) if a.nature in ("controle", "soutien_lent") and camp(x) == camp(s)]
    d = ctl[-1][2].atout; cible = e(MANCHE[d], d)
    fin = lambda txt: Appel(cible, txt, nature="conclusion") if rang(cible) > rang(dernier) else Appel("passe", txt)
    montres, sautes = set(), set()                        # ce que le partenaire a montré, et ce qu'il a dénié
    for i, x, a in ctl:
        if x != PART[s] or a.nature != "controle":
            continue
        avant = next((b.enchere for _, b in reversed(hist[:i]) if b.enchere not in DOUBLES), "passe")
        sautes |= {c for c in COULEURS if c != d and c not in montres and rang(e(S.plus_bas(c, avant), c)) < rang(a.enchere)}
        montres.add(a.enchere[1:])
    sautes -= montres
    mes = {c for c in COULEURS if c != d and controle(m, c)}
    t = valeur_fit(m, d, infos[PART[s]].L[d]) + infos[PART[s]].pts[0]
    if sautes - mes: return fin(f"pas de contrôle à {' ni '.join(sorted(sautes - mes))} : la manche")
    if t < SEUIL_CONTROLES: return fin(f"{t} points ensemble : la manche")
    couverts = mes | montres
    if t >= SEUIL_ACCORD and couverts >= {c for c in COULEURS if c != d} and rang("4SA") > rang(dernier):
        return Appel("4SA", f"toutes les couleurs contrôlées, {t} points ensemble : Blackwood 3041", nature="blackwood", atout=d)
    c = prochain_controle(m, d, dernier, cible)
    if c and c[1:] not in {a.enchere[1:] for _, x, a in ctl if x == s and a.nature == "controle"}:
        return Appel(c, f"{m.hcp} H : cue-bid de contrôle à {c[1:]}", (valeur_fit(m, d, infos[PART[s]].L[d]), 40), nature="controle", atout=d)
    return fin("plus de contrôle à montrer : la manche")


PUNIR_PALIER = 3               # contre punitif de leur contrat à la couleur dès ce palier (0 : jamais)
PUNIR_POINTS = 20              # …si notre camp a ce total (mes H + le minimum du partenaire)
PUNIR_LEVEES = 2               # …et ce nombre de levées d'atout dans ma main
PUNIR_MANCHE_DEF = 0           # leur manche (ou plus) à la couleur, une enchère naturelle : contre punitif quand mes
                               # levées de défense rapides, mes levées d'atout et celles que promettent les points du
                               # partenaire font au moins les levées de chute plus cela (None : jamais). 2026-12-20,
                               # a-faire 3.4 : 0 +506 / +574 ; −0,5 +631 / +872 mais trois fois plus de pertes ; 0,5 et 1 moins


def levees_atout(m, d):
    """Les levées d'atout probables en défense : A ; R second ; D troisième ; V quatrième ; une de plus avec 5 cartes."""
    p, n = m.cartes[d], m.L[d]
    return ("A" in p) + ("R" in p and n >= 2) + ("D" in p and n >= 3) + ("V" in p and n >= 4) + (n >= 5)


def punir(m, s, a, hist, infos, etat):
    """Leur contrat à la couleur, assez haut : contre punitif avec des levées d'atout quand notre camp a la majorité
    des points. Sur le contre punitif du partenaire, on le laisse."""
    if not PUNIR_PALIER or not etat["par"] or camp(etat["par"]) == camp(s): return a
    dp = next((b for x, b in reversed(hist) if x == PART[s]), None)
    bas = etat["dernier"][1:] != "SA" and int(etat["dernier"][0]) <= 2 and m.L[etat["dernier"][1:]] <= 1
    if etat["dbl"] == 1 and dp and dp.enchere == "contre" and dp.nature == "punitif" and a.enchere != "passe" \
            and hist[-1][1] is dp and not bas:     # au palier de 1 ou 2, un singleton retire le contre (le livre
        return Appel("passe", "laisse le contre punitif du partenaire")   # « enchères compétitives », chap. 2, 4.1)
    d = etat["dernier"][1:]
    if etat["dbl"] or a.enchere != "passe" or d == "SA" or int(etat["dernier"][0]) < PUNIR_PALIER: return a
    if not any(camp(x) == camp(s) and b.enchere != "passe" for x, b in hist): return a     # nous n'avons rien dit
    leur = next((b for x, b in reversed(hist) if camp(x) != camp(s) and b.enchere == etat["dernier"]), None)
    naturel = leur is not None and leur.nature not in ARTIFICIELLES + ("blackwood",) \
        and not (leur.texte or "").startswith("réponse au Blackwood")            # pas une réponse aux clés ni un contrôle
    if PUNIR_MANCHE_DEF is not None and naturel and rang(etat["dernier"]) >= rang(e(MANCHE[d], d)):
        besoin = 13 - (6 + int(etat["dernier"][0])) + 1                   # les levées qui les font chuter
        eux_c = {b.enchere[1:] for x, b in hist if camp(x) != camp(s) and b.enchere[0].isdigit()}
        nos_c = [b.enchere[1:] for x, b in hist if camp(x) == camp(s) and b.enchere[0].isdigit() and b.enchere[1:] != "SA"]
        notre = nos_c[-1] if nos_c else None
        cote = 0                                                          # hors atout : AR 2, AD 1,5, A 1, RD 1, Rx 0,5 ;
        for x in COULEURS:                                                # dans notre couleur, l'as seul
            if x == d: continue
            p = m.cartes[x]
            if x == notre: cote += ("A" in p); continue
            if "A" in p: cote += 2 if "R" in p else 1.5 if "D" in p else 1
            elif "R" in p: cote += 1 if "D" in p else 0.5 if len(p) >= 2 else 0
        defense = cote + levees_atout(m, d) + PART_DEF * min(infos[PART[s]].pts[0], 20)
        if defense >= besoin + PUNIR_MANCHE_DEF:
            return Appel("contre", f"{m.hcp} H : {defense:.1f} levées de défense contre leur {etat['dernier']} : contre punitif",
                         nature="punitif")
    if m.L[d] < 4 or levees_atout(m, d) < PUNIR_LEVEES or m.hcp + infos[PART[s]].pts[0] < PUNIR_POINTS: return a
    return Appel("contre", f"{m.hcp} H, {m.L[d]} cartes à {d} : contre punitif", nature="punitif")


# ---------------------------------------------------------------- la défense à la couleur (sacrifice)
# Ils ont déclaré une manche ou un chelem, notre camp a un fit connu de 9+ cartes : jouer plus haut, contré, coûte-t-il
# moins que leur manche ? Jugé à la table, sur sa main et les enchères seulement : la loi des levées totales (nos atouts
# + les leurs, montrés, 8 au moins) donne nos levées s'ils gagnent juste leur contrat ; nos levées de défense (les miennes,
# et celles que promettent les points montrés par le partenaire) disent s'ils le gagnent vraiment. Jamais vulnérable contre
# non vulnérable. Les adversaires contrent un contrat qui passe au-dessus de leur manche (CONTRE_SACRIFICE).
SACRIFICE = True               # (à confirmer) 2026-11-18, src/outils/banc_encheres.py, 4 × 20 000 donnes : +494 / +356 / +521 / +383 IMP
                               # (les sacrifices seuls +13 / +81 / +85 / +24 sur 83 donnes, 13 fantômes ; le contre +1 551)
SACRIFICE_FIT = 9              # nos atouts connus (les miens + ceux montrés par le partenaire)
SACRIFICE_EGAL = "nv"          # aussi à vulnérabilité égale : True ; seulement tous non vulnérables : "nv" (tous vulnérables : −86 IMP)
SACRIFICE_SA = False           # aussi contre leur 3SA (la loi des levées ne s'y applique pas)
SACRIFICE_PRUDENCE = 0         # levées de chute ajoutées à l'estimation de la loi (elle se trompe souvent d'une levée)
SACRIFICE_PRUDENCE_5 = 1       # …et celles-ci en plus au palier de 5 ou plus (la loi y promettait une levée de trop)
SACRIFICE_MARGE = 0            # le sacrifice contré doit coûter au moins cela de moins que leur contrat
SACRIFICE_DEF = 0.0            # levées de défense du camp, en dessous de ce qu'il faut pour les faire chuter, moins cela
                               # (2026-12-20, a-faire 3.4 : 2,5 −35 / −88 ; 2 −41 / −73 ; 1,5 avant ; 1 +46 / +37 ;
                               # 0,5 +93 / +81 ; 0 +180 / +114 : en dessous, on se sacrifierait en pensant les battre)
PART_DEF = 0.15                # levées de défense par point montré par le partenaire
CONTRE_SACRIFICE = True        # ils passent au-dessus de notre manche : on contre (avec SACRIFICE)
CONTRE_SACRIFICE_POINTS = 18   # …si notre camp a ce total (mes H + le minimum du partenaire) : une manche de barrage
                               # (2♥ X 4♥, dix atouts et peu de points) n'est pas une manche qu'on comptait gagner (0 : toujours ;
                               # allumé le 2026-12-13 avec le 4M de la FFB, qu'il garde de contrer leur 5m)
ARTIFICIELLES = ("relais", "cue", "controle", "demande_arret", "blackwood", "rois", "spoutnik", "drury")


def valeur_contrat(c, vul):
    """Ce que marque un contrat gagné juste, non contré : « 4♥ » non vulnérable -> 420."""
    n, d = int(c[0]), c[1:]
    lev = n * (20 if d in "♦♣" else 30) + (10 if d == "SA" else 0)
    v = lev + (50 if lev < 100 else 500 if vul else 300)
    if n == 6: v += 750 if vul else 500
    if n == 7: v += 1500 if vul else 1000
    return v


def chute_contree(k, vul):
    """Ce que coûte une chute de k levées, contrée."""
    if k <= 0: return 0
    if vul: return 200 + 300 * (k - 1)
    return [100, 300, 500][k - 1] if k <= 3 else 500 + 300 * (k - 3)


def defense_main(m, eux, c):
    """Les levées de défense rapides de ma main contre leur contrat : AR 2, AD 1,5, A 1, RD 1, Rx 0,5 ; dans notre
    couleur (la leur sera courte), l'as seul."""
    t = 0
    for x in COULEURS:
        p = m.cartes[x]
        if x == c: t += ("A" in p); continue
        if "A" in p: t += 2 if "R" in p else 1.5 if "D" in p else 1
        elif "R" in p: t += 1 if "D" in p else 0.5 if len(p) >= 2 else 0
    return t


def sacrifier(m, s, a, hist, infos, etat):
    """Je passerais sur leur manche (ou leur chelem) : la défense à la couleur, si la loi des levées la dit bon marché
    et que notre camp n'a pas de quoi les faire chuter. Ou je laisse le sacrifice du partenaire, contré ou non ;
    ou, en face, je contre leur sacrifice au-dessus de notre manche."""
    if not SACRIFICE: return a
    dernier = etat["dernier"]
    dx = next((b for x, b in reversed(hist) if b.enchere == "contre"), None)
    if etat["dbl"] == 1 and etat["par"] and camp(etat["par"]) == camp(s) and getattr(dx, "sur_manche", False) \
            and a.enchere[0].isdigit() and a.enchere[1:] == dernier[1:]:   # contrés : pas plus haut dans la même couleur
        return Appel("passe", f"contré à {dernier} : on ne rejoue pas plus haut dans la même couleur")
    nos = [(x, b) for x, b in hist if camp(x) == camp(s) and b.enchere not in DOUBLES]
    dp = next((b for x, b in reversed(nos) if x == PART[s]), None)
    if dp and dp.nature == "sacrifice" and etat["par"] == PART[s]:
        return Appel("passe", "laisse la défense à la couleur du partenaire") if a.enchere != "passe" else a
    if (a.enchere != "passe" and legal(a.enchere, s, etat)) or not etat["par"] or camp(etat["par"]) == camp(s) or etat["dbl"]:
        return a                                          # (une enchère qui n'est plus possible vaut une passe)
    d = dernier[1:]; L = int(dernier[0])
    if CONTRE_SACRIFICE and any(b.nature != "sacrifice" and rang(e(MANCHE[b.enchere[1:]], b.enchere[1:])) <= rang(b.enchere) < rang(dernier)
                                for _, b in nos) \
            and m.hcp + infos[PART[s]].pts[0] >= CONTRE_SACRIFICE_POINTS:     # ils sont passés au-dessus de notre manche
        x = Appel("contre", "ils passent au-dessus de notre manche : contre", nature="punitif"); x.sur_manche = True
        return x
    if rang(dernier) < rang(e(MANCHE[d], d)) or (d == "SA" and not SACRIFICE_SA): return a
    if any(b.nature == "sacrifice" or int(b.enchere[0]) >= 4 for _, b in nos): return a   # le camp a déjà décidé
    nous_v, eux_v = "nous" in _VUL, "eux" in _VUL
    if nous_v and not eux_v: return a
    if nous_v == eux_v and not (SACRIFICE_EGAL is True or (SACRIFICE_EGAL == "nv" and not nous_v)): return a
    part = infos[PART[s]]
    eux_c = {b.enchere[1:] for x, b in hist if camp(x) != camp(s) and b.enchere[0].isdigit() and b.nature not in ARTIFICIELLES}
    cand = {b.enchere[1:] for _, b in nos if b.enchere[0].isdigit() and b.enchere[1:] != "SA" and b.nature not in ARTIFICIELLES} - eux_c
    cand = [c for c in cand if m.L[c] + part.L[c] >= SACRIFICE_FIT]
    if not cand: return a
    c = max(cand, key=lambda x: (m.L[x] + part.L[x], x in MAJEURES))
    nous_t = m.L[c] + part.L[c]
    eux_t = 0 if d == "SA" else max(8, sum(infos[x].L[d] for x in ROT if camp(x) != camp(s)))
    n = S.plus_bas(c, dernier)
    if n > 7: return a
    k = 6 + n - (nous_t + eux_t - (6 + L)) + SACRIFICE_PRUDENCE + (SACRIFICE_PRUDENCE_5 if n >= 5 else 0)   # notre chute s'ils gagnent juste leur contrat (+ prudence)
    defense = defense_main(m, eux_c, c) + PART_DEF * min(part.pts[0], 20)
    if defense > (13 - 6 - L) - SACRIFICE_DEF: return a    # de quoi les faire chuter : on défend
    cout, perte = chute_contree(k, nous_v), valeur_contrat(dernier, eux_v)
    if cout + SACRIFICE_MARGE > perte: return a
    prix = f"{k} de chute, contré −{cout}" if k > 0 else "contrat gagnable"
    return Appel(e(n, c), f"défense à la couleur : {nous_t} atouts à {c}, loi des levées : {prix}, contre leur "
                 f"{dernier} à {perte} ; peu de défense", L={c: m.L[c]}, nature="sacrifice")


def couleur_adverse(hist, s):
    """La couleur nommée par les adversaires, si une seule ; sinon None."""
    eux = {a.enchere[1:] for x, a in hist if camp(x) != camp(s) and a.enchere[0].isdigit() and a.enchere[1:] != "SA"}
    return next(iter(eux)) if len(eux) == 1 else None


def transformer(m, oc):
    """Le répondant, qui a passé sur l'intervention, laisse le contre de réveil de l'ouvreur : cinq cartes dans leur couleur
    (même petites : il est derrière l'intervenant), ou quatre avec deux honneurs (A R D V X), et quelques points."""
    honneurs = sum(r in m.cartes[oc] for r in "ARDVX")
    return (m.L[oc] >= 5 and m.hcp >= 5) or (m.L[oc] >= 4 and honneurs >= 2 and m.hcp >= 7)


def avant_3sa(m, s, a, hist, infos, etat):
    """3SA sans arrêt dans leur couleur : le cue-bid demande l'arrêt au partenaire. S'il ne l'a pas, on joue
    la manche dans sa couleur la plus longue. Le chelem à SA aussi (6SA, 7SA) : jamais sans savoir leur couleur
    arrêtée (2026-11-21 : avec les points de longueur du livre, 18 HL sautaient à 6SA avec quatre petites cartes chez eux)."""
    if not ARRET_CUE or a.enchere not in ("3SA", "6SA", "7SA"): return a
    oc = couleur_adverse(hist, s)
    if not oc or S.arret(m, oc): return a
    nos = [b for x, b in hist if camp(x) == camp(s)]
    if any(b.enchere[1:] == "SA" for b in nos): return a  # le partenaire ou moi avons déjà parlé à SA
    part = infos[PART[s]]
    if any(b.nature == "demande_arret" for b in nos):
        c = max((x for x in COULEURS if x != oc), key=lambda x: m.L[x] + part.L[x])
        b = e(MANCHE[c], c)
        return Appel(b, f"pas d'arrêt à {oc} : la manche à {c}", nature="conclusion") if rang(b) > rang(etat["dernier"]) else a
    c = e(S.plus_bas(oc, etat["dernier"]), oc)
    if rang(c) >= rang("3SA"): return a
    return Appel(c, f"{m.hcp} H, pas d'arrêt à {oc} : cue-bid, demande l'arrêt pour jouer 3SA", nature="demande_arret")


def reponse_arret(m, dp, hist, s, dernier):
    """Le partenaire demande l'arrêt dans leur couleur : 3SA avec l'arrêt, sinon on nomme sa couleur la plus longue."""
    oc = dp.enchere[1:]
    if S.arret(m, oc) and rang("3SA") > rang(dernier):
        return Appel("3SA", f"arrêt à {oc}", nature="conclusion")
    c = m.longue([x for x in COULEURS if x != oc])
    return Appel(e(S.plus_bas(c, dernier), c), f"pas d'arrêt à {oc} : {m.L[c]} cartes à {c}", L={c: m.L[c]})


def legal(b, s, etat):
    if b == "passe": return True
    if b == "contre": return bool(etat["dernier"]) and camp(etat["par"]) != camp(s) and etat["dbl"] == 0
    if b == "surcontre": return etat["dbl"] == 1 and camp(etat["par"]) == camp(s)
    if not (len(b) in (2, 3) and b[0] in "1234567" and b[1:] in ("SA", "♠", "♥", "♦", "♣")): return False   # « 10♠ »…
    return rang(b) > rang(etat["dernier"] or "passe")


def fin(seq):
    if len(seq) >= 4 and all(x == "passe" for x in seq): return True
    return len(seq) >= 4 and any(x != "passe" for x in seq) and seq[-3:] == ["passe"] * 3


# ---------------------------------------------------------------- les deux camps
def cote_ouvreur(m, s, hist, infos, etat, ouvreur):
    dernier = etat["dernier"]
    nos = [(x, a) for x, a in hist if camp(x) == camp(s) and a.enchere not in DOUBLES]
    eux = [a.enchere for x, a in hist if camp(x) != camp(s) and a.enchere not in DOUBLES]
    ouv = nos[0][1].enchere
    du_part = [a for x, a in hist if x == PART[s]]
    if s == ouvreur and not du_part:                      # le partenaire a passé (après un contre adverse…)
        return S.relance_ouvreur(m, ouv, eux[-1][1:] if eux else None, dernier) if (eux or etat["dbl"]) \
            else Appel("passe", "")
    if du_part and du_part[-1].enchere == "surcontre" and not any(x == PART[s] for x, _ in nos):
        return Appel("passe", "laisse le partenaire décider après son surcontre")
    if not eux:                                           # sans intervention à la couleur : système normal
        return suivante(m, s, nos, infos, dernier)
    oc = eux[-1][1:]
    if s != ouvreur and not [a for x, a in hist if x == s]:
        dp = du_part[-1] if du_part else None
        if dp and dp.enchere == "contre" and dp.nature == "appel":     # l'ouvreur a recontré : répondre
            if PASSE_PUNITIVE and etat["dbl"] == 1 and len(eux) == 1 and oc != "SA" and int(eux[0][0]) <= 3 \
                    and transformer(m, oc):               # ou laisser le contre : passe embusqué, leur couleur derrière eux
                return Appel("passe", f"{m.L[oc]} cartes à {oc} derrière l'intervenant : on laisse le contre, punitif",
                             nature="punitif")
            return S.avance_contre(m, [c for c in (x[1:] for x in eux) if c != "SA"], dernier, False)
        if dp and dp.nature == "bicolore":                 # l'ouvreur a nommé sa 2e couleur : la soutenir
            a = S.soutien_bicolore(m, dp.atout, dernier)
            if a: return a
        return S.reponse_concurrence(m, ouv, oc, dernier)
    dp = du_part[-1]
    if dp.nature == "rois": return S.reponse_rois(m, dp.atout)
    if dp.nature == "blackwood": return S.reponse_blackwood(m, dp.atout, couleurs_part(s))
    if dp.nature == "dame": return S.reponse_dame(m, dp.atout, dp.enchere)
    if len(nos) >= 2 and nos[-2][1].nature == "dame" and nos[-2][0] == s:
        return apres_dame(m, nos[-2][1].atout, nos[-1][1].enchere)
    if len(nos) >= 2 and nos[-2][1].nature == "rois" and nos[-2][0] == s:
        return apres_rois(m, nos[-2][1].atout, nos[-1][1].enchere)
    if len(nos) >= 2 and nos[-2][1].nature == "blackwood" and nos[-2][0] == s:
        return apres_blackwood(m, nos[-2][1].atout, nos[-1][1].enchere, infos[PART[s]])
    if dp.nature == "spoutnik":                           # une seule réponse au Spoutnik (pas à chaque tour : donne 839 du banc,
        i_part = max(i for i, (x, _) in enumerate(hist) if x == PART[s])   # 3♠, 4♠… 7♠ contrés, 2026-11-20)
        if not any(x == s for x, _ in hist[i_part + 1:]): return S.apres_spoutnik(m, ouv, oc, dp, dernier)
    moi = next((a for x, a in reversed(hist) if x == s and a.enchere not in DOUBLES), None)
    if moi and moi.nature == "cue": return apres_mon_cue(m, s, moi, etat, False)
    if dp.nature == "cue": return reponse_cue(m, dp, oc, dernier)
    a = soutien_apres_contre(m, s, hist, dernier)
    if a: return a
    return placer(m, s, nos or [(PART[s], dp)], infos, dernier, adverse=camp(etat["par"]) != camp(s))


RESERVE_SA = True   # pas de points empruntés en réveil quand ils s'arrêtent à SA après un échange (2026-11-13)


REPARLE_6 = True   # l'intervenant reparle au palier de 2 avec six cartes quand ils s'arrêtent à 2 sur leur fit


def cote_defense(m, s, hist, infos, etat, seq):
    dernier = etat["dernier"]
    nos = [(x, a) for x, a in hist if camp(x) == camp(s)]
    eux = [a.enchere[1:] for x, a in hist if camp(x) != camp(s) and a.enchere not in DOUBLES]
    mes = [a for x, a in nos if x == s]; du_part = [a for x, a in nos if x == PART[s]]
    adverse = camp(etat["par"]) != camp(s)
    if not mes and not du_part:                           # première action : intervention ou réveil
        if not adverse: return Appel("passe", "")
        reveil = seq[-2:] == ["passe", "passe"]
        ouv = next(a.enchere for x, a in hist if camp(x) != camp(s) and a.enchere not in DOUBLES)
        # ils se sont arrêtés à SA après un échange (1♣ – 1♠ – 1SA) : chacun a limité sa main, le partenaire n'a pas
        # les points qu'on lui emprunte en réveil (donne 2 du 13/11 : contre avec 9 H, 3♥X −800)
        emprunt = not (RESERVE_SA and reveil and len(eux) >= 2 and eux[-1] == "SA")
        return S.intervention(m, ouv, reveil, dernier, emprunt)
    if not mes:                                           # le partenaire est intervenu : avancer
        dp = du_part[-1]
        i = max(j for j, (x, _) in enumerate(hist) if x == PART[s])
        libre = any(camp(x) != camp(s) for x, _ in hist[i + 1:])
        if dp.enchere == "contre" and dp.nature == "appel":
            # j'ai déjà passé après ce contre, libéré par leur enchère : j'ai montré une main faible, je ne reviens pas
            # au palier de 3 ou plus (donne 2 de la finale du 12/12 : 1♠ X 2♠ – 3♠ – – 4♥ avec 7 H et trois cœurs)
            j = next((k for k in range(len(seq) - 1, -1, -1) if seq[k] == "contre" and (len(seq) - k) % 4 == 2), None)
            if DEJA_PASSE and j is not None and len(seq) - j > 4 and libre and m.hcp < 10 and int(dernier[0]) >= 3 - (dernier[1:] in ("♣", "♦")):
                return Appel("passe", f"{m.hcp} H : j'ai déjà passé sur leur enchère, rien de plus à dire")
            return S.avance_contre(m, [c for c in eux if c != "SA"], dernier, libre)
        if dp.enchere == "contre": return Appel("passe", "laisse le contre punitif")
        if dp.enchere[1:] == "SA": return placer(m, s, nos, infos, dernier, adverse=adverse)   # 1SA, 2SA bicolore…
        return S.avance_couleur(m, dp.enchere[1:], eux[-1] if eux else None, dernier, dp.nature == "reveil")
    dp = du_part[-1] if du_part else Appel("passe", "")
    if dp.nature == "rois": return S.reponse_rois(m, dp.atout)
    if dp.nature == "blackwood": return S.reponse_blackwood(m, dp.atout, couleurs_part(s))
    if dp.nature == "dame": return S.reponse_dame(m, dp.atout, dp.enchere)
    if len(mes) >= 1 and mes[-1].nature == "dame": return apres_dame(m, mes[-1].atout, dp.enchere)
    moi = mes[-1]
    if moi.nature == "cue": return apres_mon_cue(m, s, moi, etat, True)
    if dp.nature == "cue": return reponse_cue_intervenant(m, dp, dernier)
    if moi.nature == "appel" and du_part and len(mes) == 1 and m.hcp >= 17 and len(set(eux)) < 4:   # contre fort : montrer sa couleur
        pc = dp.enchere[1:] if dp.enchere not in DOUBLES else None
        c = m.longue([x for x in COULEURS if x not in eux])
        if m.L[c] >= 5 and c != pc and (not pc or pc == "SA" or m.L[pc] < 4):
            n = S.plus_bas(c, dernier)
            if n <= 3: return Appel(e(n, c), f"contre fort (17+) puis {m.L[c]} cartes à {c}", (17, 21), {c: m.L[c]})
    a = soutien_apres_contre(m, s, hist, dernier)
    if a: return a
    if not du_part:                                       # j'ai parlé seul : le partenaire a passé
        moi = mes[-1]
        if moi.nature == "appel" and m.hcp >= 17 and any(x not in eux for x in COULEURS):   # contre fort : nommer sa couleur
            c = m.longue([x for x in COULEURS if x not in eux])
            n = S.plus_bas(c, dernier)
            if n <= 3: return Appel(e(n, c), f"contre fort puis {m.L[c]} cartes à {c}", (17, 21), {c: 5})
        c = moi.enchere[1:]
        if REPARLE_6 and c in S.COULEURS and m.L[c] >= 6 and len(eux) >= 2 and eux[-1] == eux[-2] and eux[-1] != "SA" \
                and S.plus_bas(c, dernier) == 2:
            # ils se sont arrêtés au palier de 2 sur leur fit : l'intervenant reparle avec six cartes (donne 12 du 19/11)
            return Appel(e(2, c), f"{m.L[c]} cartes à {c} : ils s'arrêtent à 2 sur leur fit, on dispute la partielle",
                         L={c: 6}, nature="limite")
        return Appel("passe", "")
    return placer(m, s, nos, infos, dernier, adverse=adverse)


def reponse_cue(m, dp, oc, dernier):
    """Le partenaire a fait un cue-bid, forcing de manche. Fit majeur : la manche, ou le palier de 3 avec
    15+ HL (arriver lentement montre des points en plus). Mineure : l'arrêt, sinon on répète sa couleur."""
    c = dp.atout
    if c in MAJEURES:
        # la courte et l'atout en plus comptent face au cue-bid (donne 32 du 12/11 : singleton dans leur couleur)
        if max(m.hl, m.dh(c) + max(0, m.L[c] - 4)) >= 14 and rang(e(3, c)) > rang(dernier):
            return Appel(e(3, c), f"sur le cue-bid : {m.hl} HL, des points en plus", (15, 21), {c: 5})
        return Appel(e(4, c), "sur le cue-bid : la manche, sans rien de plus", (12, 14), {c: 5}, nature="conclusion")
    if S.arret(m, oc):
        if m.hcp >= 14 or rang("2SA") <= rang(dernier):
            return Appel("3SA", f"sur le cue-bid : arrêt à {oc}", (12, 21), nature="conclusion")
        return Appel("2SA", f"sur le cue-bid : arrêt à {oc}, 12–13 H", (12, 13))
    n = S.plus_bas(c, dernier)
    return Appel(e(n, c), f"sur le cue-bid : pas d'arrêt à {oc}, répète sa couleur", (12, 21), {c: 3})


def reponse_cue_intervenant(m, dp, dernier):
    """Le partenaire demande la force de mon intervention : répétition simple, moins de 13 HL ;
    avec un saut, la valeur d'une ouverture."""
    c = dp.atout; n = S.plus_bas(c, dernier)
    if n > 3: return Appel("passe", "trop haut pour répondre au cue-bid")
    if m.hl >= 13 and n <= 2: return Appel(e(n + 1, c), f"sur le cue-bid : {m.hl} HL, valeur d'une ouverture", (13, 18))
    if m.hl >= 13: return Appel(e(4, c), f"sur le cue-bid : {m.hl} HL, la manche", (13, 18), nature="conclusion")
    return Appel(e(n, c), f"sur le cue-bid : {m.hl} HL, moins qu'une ouverture", (8, 12))


def apres_mon_cue(m, s, moi, etat, intervenant):
    """J'ai fait le cue-bid, le partenaire a répondu : le contrat final. L'intervenant n'a promis qu'un tour :
    on s'arrête avec 11–12 points face à une intervention sans ouverture."""
    c = moi.atout; dernier = etat["dernier"]; part = etat["par"]
    if part == PART[s] and dernier in MANCHES: return Appel("passe", "manche atteinte")
    if intervenant:
        if m.dh(c) < 13 and part == PART[s] and int(dernier[0]) <= 2:
            return Appel("passe", "face à une intervention sans ouverture : pas de manche")
        return Appel(e(4, c), "fit, valeur de manche ensemble", nature="conclusion")
    if c in MAJEURES:
        if part == PART[s] and dernier == e(3, c) and m.hcp >= 16 and rang("4SA") > rang(dernier):   # des points en plus
            return Appel("4SA", f"{m.hcp} H face à des points en plus : Blackwood 3041", nature="blackwood", atout=c)
        return Appel(e(4, c), "la manche", nature="conclusion")
    if part == PART[s] and dernier[1:] == "SA" and rang("3SA") > rang(dernier):
        return Appel("3SA", "le partenaire a l'arrêt : la manche", nature="conclusion")
    if m.L[c] >= 3 and rang(e(5, c)) > rang(dernier):
        return Appel(e(5, c), f"pas d'arrêt : la manche à {c}", nature="conclusion")
    return Appel("3SA", "la manche, à SA faute de mieux", nature="conclusion")


def soutien_apres_contre(m, s, hist, dernier):
    """J'ai fait un contre d'appel, le partenaire a répondu dans une couleur sans sauter (0–8 H) :
    avec du soutien et des points en plus, je soutiens. Le partenaire a en moyenne 4 H ;
    comptés en HLD, il faut 21 pour la manche en majeure, 19 pour monter d'un palier."""
    mes = [a for x, a in hist if x == s]; lui = [a for x, a in hist if x == PART[s]]
    if not mes or not lui or mes[-1].enchere != "contre" or mes[-1].nature != "appel": return None
    r = lui[-1]
    if r.enchere in DOUBLES or r.enchere[1:] == "SA" or r.nature != "limite" or not r.pts or r.pts[1] > 8: return None
    c = r.enchere[1:]
    if dernier != r.enchere: return None
    if CONTRE_FORT_3SA and c not in MAJEURES and m.hcp >= 18 and not any(m.L[x] >= 5 for x in MAJEURES) \
            and rang("3SA") > rang(dernier):          # contre fort, réponse en mineure : chercher 3SA (avant_3sa fait le cue-bid
        return Appel("3SA", f"{m.hcp} H : contre fort, la manche à SA", (18, 21), nature="conclusion")   # sans arrêt)
    eux = [b.enchere[1:] for x, b in hist if camp(x) != camp(s) and b.enchere[0].isdigit() and b.enchere[1:] != "SA"]
    ouv = next((x for x, b in hist if camp(x) != camp(s)), None)          # le contre direct, à la gauche de l'ouvreur
    direct = ouv is not None and ROT.index(s) == (ROT.index(ouv) + 1) % 4    # (au réveil, d'autres zones : la FFB)
    if CONTREUR_SA and direct and m.reguliere and m.L[c] <= 3 and eux and all(S.arret(m, x) for x in eux) and 19 <= m.hl <= 22:
        sa = e(1 if m.hl <= 20 else 2, "SA")              # SEF 2024 p. 77 : 1SA 19–20 HL, 2SA 21–22 HL, réguliers, l'arrêt
        if rang(sa) > rang(dernier) and (sa[0] == "1" or rang("1SA") > rang(dernier)):   # (2SA : un saut, pas le palier forcé)
            z = (19, 20) if sa[0] == "1" else (21, 22)
            return Appel(sa, f"{m.hl} HL, régulier, l'arrêt : {z[0]}–{z[1]} HL après le contre", z, reguliere=True, nature="invite")
    if m.L[c] < 3: return None
    t = m.dh(c) + (1 if m.L[c] >= 4 else 0)
    if m.L[c] == 3 and t < 20: return None
    n = int(r.enchere[0])
    if c in MAJEURES and t >= 21 and n < 4:
        return Appel(e(4, c), f"{m.hcp} H, {m.L[c]} cartes à {c} : manche face à la réponse au contre",
                     nature="conclusion")
    if t >= 19 and n + 1 < MANCHE[c]:
        return Appel(e(n + 1, c), f"{m.hcp} H, {m.L[c]} cartes à {c} : soutien, invitation", nature="invite")
    return None


# ---------------------------------------------------------------- aiguillage
def suivante(m, s, nos, infos, dernier):
    k = len(nos)                         # enchères déjà faites par le camp
    ench = [a.enchere for _, a in nos]
    ouv = ench[0]
    part = infos[PART[s]]; moi = infos[s]
    dern_part = next((a for x, a in reversed(nos) if x == PART[s]), None)
    if dern_part is None: return Appel("passe", "le partenaire n'a pas parlé : rien à ajouter")

    if dern_part.nature == "rois":
        return S.reponse_rois(m, dern_part.atout)
    if dern_part.nature == "blackwood":
        return S.reponse_blackwood(m, dern_part.atout, couleurs_part(s))
    if dern_part.nature == "dame":
        return S.reponse_dame(m, dern_part.atout, dern_part.enchere)
    if len(nos) >= 2 and nos[-2][1].nature == "dame":
        return apres_dame(m, nos[-2][1].atout, dern_part.enchere)
    if len(nos) >= 2 and nos[-2][1].nature == "rois":
        return apres_rois(m, nos[-2][1].atout, dern_part.enchere)
    if len(nos) >= 2 and nos[-2][1].nature == "blackwood":
        return apres_blackwood(m, nos[-2][1].atout, dern_part.enchere, part)

    if k == 1:                           # réponse à l'ouverture
        if ouv in ("1♥", "1♠"): return S.reponse_majeure(m, ouv[1])
        if ouv in ("1♣", "1♦"): return S.reponse_mineure(m, ouv[1])
        if ouv == "1SA": return S.reponse_1sa(m, 1)
        if ouv == "2SA": return S.reponse_1sa(m, 2)
        if ouv == "2♣": return Appel("2♦", "relais", nature="relais")
        if ouv == "2♦": return Appel("2♥", "relais (à confirmer)", nature="relais")
        if ouv[0] in "23":                # faible ou barrage
            c = ouv[1:]
            if m.L[c] >= 2 and m.dh(c) + 8 >= SEUIL_MANCHE[c] + (0 if ouv[0] == "2" else -2):
                return Appel(e(MANCHE[c], c), "manche face au barrage", nature="conclusion")
            return Appel("passe", "pas de manche face à un barrage")
        raise NonCouverte(f"réponse à {ouv}")

    if k == 2:                           # deuxième enchère de l'ouvreur
        rep = ench[1]
        if ouv in ("1SA", "2SA"):
            p = 1 if ouv == "1SA" else 2
            if rep == e(p + 1, "♣"): return S.reponse_stayman(m, p)
            if rep == e(p + 1, "♦"): return Appel(e(p + 1, "♥"), "complète le texas", L={"♥": 2})
            if rep == e(p + 1, "♥"): return Appel(e(p + 1, "♠"), "complète le texas", L={"♠": 2})
            return accepte_ou_passe(m, nos, moi)
        if ouv in ("2♣", "2♦"):
            if m.reguliere: return Appel("2SA" if ouv == "2♣" else "2SA", "régulier, fort", reguliere=True)
            c = m.longue()
            n = S.plus_bas(c, rep)
            return Appel(e(n, c), f"{m.L[c]} cartes à {c}", L={c: 5})
        return S.redemande(m, ouv, rep, moi)

    if k == 3 and ouv in ("1SA", "2SA"):
        p = 1 if ouv == "1SA" else 2
        base = 15 if p == 1 else 20
        rep = ench[1]
        if rep in (e(p + 1, "♦"), e(p + 1, "♥")): return apres_texas(m, ench[2][1:], base, dernier)
        if rep == e(p + 1, "♣"): return apres_stayman(m, ench[2][1:], base, dernier)

    return placer(m, s, nos, infos, dernier)


# ---------------------------------------------------------------- suites de conventions
def apres_texas(m, M, base, dernier):
    h = m.hcp; t = h + base; six = m.L[M] >= 6
    if t >= PETIT_CHELEM and six: return Appel(e(6, M), "petit chelem", nature="conclusion")
    if t >= PETIT_CHELEM - 2: return Appel("4SA", "quantitatif (après un texas)", nature="invite")
    if t >= 25:
        if six or not m.reguliere: return Appel(e(4, M), "manche", nature="conclusion")
        return Appel("3SA", "manche, choix entre 3SA et 4" + M, nature="choix", atout=M) if rang("3SA") > rang(dernier) \
            else Appel(e(4, M), "manche", nature="conclusion")
    if t >= 23:
        a = Appel(e(3, M), "invitation, 6 cartes", nature="invite") if six else Appel("2SA", "invitation, 5 cartes", nature="invite", atout=M)
        if rang(a.enchere) > rang(dernier): return a
    return Appel("passe", "pas de manche")

def apres_stayman(m, rep, base, dernier):
    h = m.hcp
    if rep in MAJEURES and m.L[rep] >= 4:
        t = m.dh(rep) + base
        if t >= PETIT_CHELEM: return Appel("4SA", "Blackwood 3041, fit " + rep, nature="blackwood", atout=rep)
        if t >= 25: return Appel(e(4, rep), "manche avec le fit", nature="conclusion")
        return Appel(e(3, rep), "invitation avec le fit", nature="invite")
    t = h + base
    if t >= PETIT_CHELEM: return Appel("6SA", "petit chelem", nature="conclusion")
    if t >= 25: return Appel("3SA", "manche, pas de fit majeur", nature="conclusion")
    return Appel("2SA" if rang("2SA") > rang(dernier) else "passe", "invitation", nature="invite")


BONUS_LONGUE = {5: 1, 6: 2, 7: 3}   # points en plus à SA pour une couleur longue avec deux des trois gros honneurs


def bonus_sa(m):
    """À SA, une bonne couleur longue (deux des trois gros honneurs A R D) vaut des points de plus :
    elle fournit des levées de longueur, plus que le point par carte compté en HL."""
    return max([BONUS_LONGUE.get(min(m.L[c], 7), 0) for c in COULEURS if sum(x in "ARD" for x in m.cartes[c]) >= 2] + [0])


def accepte_ou_passe(m, nos, moi):
    """L'ouvreur de SA répond à une invitation ou à un choix du répondant."""
    a = nos[-1][1]
    lo, hi = moi.pts
    maxi = m.hcp + bonus_sa(m) >= (lo + hi) / 2
    if a.nature == "invite" and a.enchere == "4SA": return Appel("6SA" if maxi else "passe", "maximum" if maxi else "minimum")
    if a.nature == "invite": return Appel("3SA" if maxi else "passe", "maximum" if maxi else "minimum")
    return Appel("passe", "")


def couleurs_part(s):
    """Les couleurs nommées par le partenaire de s dans la donne en cours (une chicane là n'est pas utile)."""
    return {b.enchere[1:] for x, b in _HIST if x == PART[s] and b.enchere[0].isdigit() and b.enchere[1:] != "SA"}


def apres_rois(m, atout, reponse):
    """Après la réponse à 5SA (SEF 2024 p. 65 : il nomme son roi le plus économique hors l'atout, 6 dans l'atout sans
    roi, le grand chelem s'il compte treize levées) : le grand chelem quand tous les rois sont là, sinon le petit."""
    if reponse[0] == "7": return Appel("passe", "il a conclu au grand chelem", nature="conclusion")
    mes = {c for c in m.cartes if c != atout and "R" in m.cartes[c]}
    lui = {reponse[1:]} - {atout, "SA"}
    if len(mes | lui) >= 3: return Appel(e(7, atout), "toutes les clés et tous les rois : grand chelem", nature="conclusion")
    if rang(e(6, atout)) > rang(reponse): return Appel(e(6, atout), "un roi manque : petit chelem", nature="conclusion")
    return Appel("passe", "un roi manque : le petit chelem est atteint", nature="conclusion")


DENOMS_ASC = S.DENOMS          # ♣ ♦ ♥ ♠ SA
DAME_ATOUT = False             # une clé manque : vérifier la dame d'atout avant le chelem (SEF 2024 p. 65) ; +10 et −9 IMP : éteint


def apres_blackwood(m, atout, reponse, part):
    mes = m.cles(atout)
    if reponse[0] == "6" or reponse == "5SA":            # une chicane avec 1/3 clés (6x) ou 2/4 (5SA), SEF 2024 p. 64
        n = (2, 4) if reponse == "5SA" else (1, 3)
        lui = n[1] if mes + n[1] <= 5 and mes <= 2 else n[0]
        if 5 - mes - lui == 0 and m.hcp + part.pts[0] >= GRAND_CHELEM:
            return Appel(e(7, atout), "toutes les clés et sa chicane : grand chelem", nature="conclusion")
        if reponse == e(6, atout): return Appel("passe", "petit chelem", nature="conclusion")
        if rang(e(6, atout)) > rang(reponse): return Appel(e(6, atout), "petit chelem", nature="conclusion")
        return Appel(e(7, atout), "sa chicane est dans une couleur plus chère que l'atout : le grand chelem", nature="conclusion") \
            if 5 - mes - lui == 0 else Appel("passe", "petit chelem", nature="conclusion")
    n = {"5♣": (0, 3), "5♦": (1, 4), "5♥": (2, 2), "5♠": (2, 2)}[reponse]
    lui = n[1] if mes + n[1] <= 5 and mes <= 2 else n[0]
    manque = 5 - mes - lui
    if manque >= 2:
        if rang(e(5, atout)) > rang(reponse): return Appel(e(5, atout), "il manque deux clés", nature="conclusion")
        if e(5, atout) == reponse: return Appel("passe", "il manque deux clés : on s'arrête à 5" + atout, nature="conclusion")
        return Appel(e(6, atout), "il manque deux clés, mais 5" + atout + " n'est plus possible", nature="conclusion")
    if DAME_ATOUT and manque == 1 and "D" not in m.cartes[atout] and m.L[atout] + part.L[atout] < 10:
        cinq = e(5, atout)
        if reponse == "5♥":                                # deux clés sans la dame : une clé et la dame manquent
            if rang(cinq) > rang(reponse):
                return Appel(cinq, "une clé et la dame d'atout manquent : on s'arrête", nature="conclusion")
        elif reponse in ("5♣", "5♦"):                      # la dame n'est pas dite : la couleur collée la demande
            i = DENOMS_ASC.index(reponse[1]) + 1
            if DENOMS_ASC[i] == atout: i += 1
            if i < len(DENOMS_ASC) and DENOMS_ASC[i] != "SA" and rang(e(5, DENOMS_ASC[i])) < rang(e(6, atout)):
                return Appel(e(5, DENOMS_ASC[i]), f"une clé manque : la couleur collée demande la dame d'atout", nature="dame",
                             atout=atout)
    if manque == 0 and m.hcp + part.pts[0] >= GRAND_CHELEM:
        return Appel(e(7, atout), "toutes les clés, grand chelem", nature="conclusion")
    return Appel(e(6, atout), "petit chelem" + (" (une clé manque)" if manque else ""), nature="conclusion")


def apres_dame(m, atout, reponse):
    """La réponse à la demande de la dame d'atout : sans la dame, il a mis l'atout au palier le plus bas (on passe) ;
    avec, un roi ou 6 dans l'atout : le petit chelem."""
    if reponse == e(6, atout) or reponse == e(5, atout): return Appel("passe", "la réponse à la dame a fixé le contrat")
    return Appel(e(6, atout), "il a la dame d'atout : petit chelem", nature="conclusion")


# ---------------------------------------------------------------- placement du contrat
def moi_pts(m, moi):
    """La force qu'on montre en invitant : le partenaire doit pouvoir compter dessus."""
    return max(m.hcp, moi.pts[0])


ACCEPTE_MINEURE = True          # sur cette invitation en mineure : 3SA avec l'arrêt et les points, 5 en mineure avec les siens seulement
INVITE_SA_TENUE = True          # pas d'invitation à 2SA avec une courte ou une couleur découverte quand une couleur s'offre (2026-12-28)


def invite_couleur(m, s, nos, part, moi, dernier):
    """Au lieu d'inviter à 2SA avec une main irrégulière qui ne tient pas toutes les couleurs : ma couleur sixième, ou
    celle du partenaire avec un fit de huit cartes, au palier de 3 ; None s'il n'y a rien de mieux que 2SA."""
    if m.reguliere: return None
    eux = {b.enchere[1:] for x, b in _HIST if camp(x) != camp(s) and b.enchere[0].isdigit() and b.enchere[1:] in COULEURS
           and b.nature not in ARTIFICIELLES}
    trou = [c for c in COULEURS if part.L[c] < 4 and (not S.arret(m, c) if c in eux else m.L[c] <= 1 or (m.L[c] <= 2 and not S.arret(m, c)))]
    if not trou: return None
    pts = (moi_pts(m, moi), moi_pts(m, moi) + 2)
    choix = [c for c in COULEURS if c not in eux and (m.L[c] + part.L[c] >= 8 or m.L[c] >= 6)]
    for c in sorted(choix, key=lambda c: (-(m.L[c] + part.L[c]), -m.L[c])):
        if S.plus_bas(c, dernier) <= 3:
            n = max(S.plus_bas(c, dernier), 3)
            a = Appel(e(n, c), f"{m.L[c]} cartes à {c}, {'/'.join(trou)} mal tenu : la couleur plutôt que 2SA, invitation",
                      pts, {c: m.L[c]}, nature="invite")
            a.pour_sa = True                                # en mineure : le partenaire dit 3SA s'il tient leur couleur
            return a
    return None


DEJA_REFUSE = True              # pas d'invitation quand le partenaire a passé sur ma dernière enchère (2026-12-28)
MANCHE_SA_TENUE = True          # pas de 3SA avec une courte non tenue quand six cartes en majeure s'offrent


def manche_couleur(m, s, part):
    """4 dans ma majeure sixième plutôt que 3SA, avec une main irrégulière et une courte découverte."""
    if m.reguliere: return None
    trou = [c for c in COULEURS if part.L[c] < 4 and m.L[c] <= 2 and not S.arret(m, c)]
    M = m.longue(MAJEURES)
    eux = {b.enchere[1:] for x, b in _HIST if camp(x) != camp(s)}
    if not trou or m.L[M] < 6 or M in eux: return None
    return Appel(e(4, M), f"{m.L[M]} cartes à {M}, {'/'.join(trou)} mal tenu : la manche à la couleur plutôt que 3SA", nature="conclusion")


OUVREUR_12 = True              # placer : le partenaire qui a ouvert d'un compte pour 12 H au moins
INVITE_MINEURE_3SA = True      # sur une invitation dans une mineure, après mon contre d'appel : 3SA avec l'arrêt dans leur couleur et la manche à SA
_HIST = []                     # les enchères de la donne en cours (posé par _encherir), pour placer
CONCLUSION_DISPUTEE = False   # le « pour jouer » du partenaire est dépassé par eux : la loi des levées décide
QUATRIEME_SANS_ARRET = True   # placer : après ma 4e couleur forcing, sans arrêt chez moi ni chez le partenaire, pas de SA :
                              # le fit 4-3 en majeure ou le fit mineur (donne 1 de l'entraînement 4e couleur, 19/12)


FORCING_TENU = True            # placer : on ne passe jamais sur une enchère forcing du partenaire (la réserve, 2026-12-29)
SANS_FUITE_2SA = True          # placer : mon « pour jouer » à deux, passé par le partenaire puis contré : pas de fuite à 2SA


def placer(m, s, nos, infos, dernier, adverse=False):
    if SANS_FUITE_2SA and len(_SEQ) >= 6 and _SEQ[-6] == dernier and _SEQ[-5:] == ["passe", "passe", "contre", "passe", "passe"]:
        return Appel("passe", "j'ai déjà passé : le contre n'y change rien")
    a = _placer(m, s, nos, infos, dernier, adverse)
    dp = next((x for y, x in reversed(nos) if y == PART[s]), None)
    if a.enchere != "passe" or adverse or not dp: return a
    if not FORCING_TENU or dp.nature != "forcing" or dp.enchere != dernier or dernier[1:] not in COULEURS or rang(dernier) >= rang("3SA"): return a
    mien = next((x for y, x in reversed(nos) if y == s), None)
    if mien and (mien.nature in ("forcing", "relais", "cue", "demande_arret") or "couleur forcing" in (mien.texte or "")):
        return a                                           # il répond à ma question (4e couleur…) : avec un minimum, on s'arrête
    return tenir_forcing(m, dernier) or a


def tenir_forcing(m, dernier):
    """La réponse la plus simple à une enchère forcing, quand rien d'autre ne convient : le soutien, les Sans-Atout, sa couleur."""
    c = dernier[1:]; n = int(dernier[0])
    eux = {b.enchere[1:] for x, b in _HIST if b.enchere[0].isdigit() and b.enchere[1:] in COULEURS and b.nature not in ARTIFICIELLES
           and camp(x) != camp(next(y for y, z in reversed(_HIST) if z.enchere == dernier))}
    sa = Appel(e(n, "SA"), "l'enchère du partenaire est forcing : les Sans-Atout, sans fit", nature="limite")
    soutien = Appel(e(n + 1, c), f"l'enchère du partenaire est forcing : {m.L[c]} cartes à {c}", L={c: m.L[c]},
                    nature="conclusion" if n == 3 and c in MAJEURES else "limite")
    if m.L[c] >= (3 if c in MAJEURES else 4): return soutien
    if all(S.arret(m, x) for x in eux): return sa
    if m.L[c] >= 2: return soutien
    d = m.longue(); k = S.plus_bas(d, dernier)
    return Appel(e(k, d), f"l'enchère du partenaire est forcing : {m.L[d]} cartes à {d}", L={d: m.L[d]}, nature="limite") if d not in eux and k <= 4 else sa


def _placer(m, s, nos, infos, dernier, adverse=False):
    """adverse : le contrat en cours appartient aux adversaires (concurrence)."""
    part = infos[PART[s]]; moi = infos[s]
    dp = next((a for x, a in reversed(nos) if x == PART[s]), None)
    if dp is None: return Appel("passe", "le partenaire n'a pas parlé : rien à ajouter")
    if dp.nature == "conclusion" and CONCLUSION_DISPUTEE and adverse and dp.enchere[1:] in COULEURS:
        c = dp.enchere[1:]; n = S.plus_bas(c, dernier)
        # ils ont enchéri au-dessus de notre « pour jouer » : la loi des levées dit jusqu'où se battre (donne 14 du 19/11)
        if n <= 3 and m.L[c] >= 3 and m.L[c] + max(part.L[c], 5) >= n + 6:
            return Appel(e(n, c), f"{m.L[c]} cartes à {c} : loi des levées, on dispute la partielle", L={c: m.L[c]}, nature="conclusion")
        return Appel("passe", "laisse jouer l'adversaire")
    if dp.nature == "conclusion":
        M = m.longue(MAJEURES)
        if dp.enchere == "3SA" and m.L[M] >= 7 and not m.reguliere:
            return Appel(e(4, M), f"{m.L[M]} cartes à {M} : la manche à la couleur", nature="conclusion")
        return Appel("passe", "contrat fixé par le partenaire")
    if dp.nature in ("invite", "choix"):
        lo, hi = moi.pts
        d = dp.enchere[1:]
        val = m.hl + (bonus_sa(m) if d == "SA" else 0)
        if INVITE_FORME and d in COULEURS and m.L[d] + part.L[d] >= 8 \
                and d not in [a.enchere[1:] for x, a in nos if x == s]:   # fit pas encore montré : la forme compte
            val = max(val, valeur_fit(m, d, part.L[d]))
        vul = "nous" in _VUL
        large = INVITE_LARGE is True or (INVITE_LARGE == "vul" and vul)
        precis = INVITE_PRECIS and part.pts[1] - part.pts[0] <= INVITE_PRECIS and hi - lo >= 5
        if hi < 40 and not (large and hi - lo > 6) and not precis:
            maxi = val >= (lo + hi) / 2 - (INVITE_MILIEU_VUL if vul else 0)
        elif precis:                                       # le partenaire a dit sa zone à un ou deux points près (3♠ = 11–12),
            maxi = val + part.pts[0] >= SEUIL_MANCHE[d] - (INVITE_VUL if vul else 0)   # la mienne est large : compter
                                                           # ensemble (le tableau du camp ; la FFB, séance 2 donne 1 : 14 + 11)
        else:                                              # zone ouverte ou large (12–21) : compter ensemble
            maxi = val + part.pts[0] >= SEUIL_MANCHE[d] - (INVITE_VUL if vul else 0)
        if dp.nature == "choix":
            M = dp.atout
            if M is None: return Appel("passe", "3SA, choisi par le partenaire")   # après 1SA – 2♣ – 2♥ – 3♦ : pas de majeure à choisir
            return Appel(e(4, M), f"{m.L[M]} cartes à {M} : le fit, la manche à la couleur", nature="conclusion") if m.L[M] >= 3 \
                else Appel("passe", f"{m.L[M]} cartes à {M} seulement : on joue 3SA")
        if dp.enchere == "4SA": return Appel("6SA", "maximum, accepte le chelem", nature="conclusion") if maxi else Appel("passe", "minimum")
        if d == "SA" and getattr(dp, "atout", None) and m.L[dp.atout] >= 3:
            M = dp.atout
            return Appel(e(4 if maxi else 3, M), f"{m.L[M]} cartes à {M} : le fit", nature="conclusion")
        mien = next((b for x, b in reversed(_HIST) if x == s), None)        # (seulement en réponse à mon contre d'appel)
        if INVITE_MINEURE_3SA and d in "♦♣" and rang("3SA") > rang(dernier) and mien and mien.enchere == "contre" \
                and mien.nature == "appel":                                 # invitation dans une mineure : 3SA plutôt
            eux = {b.enchere[1:] for x, b in _HIST if camp(x) != camp(s) and b.enchere[0].isdigit() and b.enchere[1:] != "SA"
                   and b.nature not in ARTIFICIELLES}                       # que 5m, avec l'arrêt dans leur couleur (la FFB,
            if eux and all(S.arret(m, c) for c in eux) and m.hcp + bonus_sa(m) + part.pts[0] >= SEUIL_MANCHE["SA"]:   # donne 1 du 12/12)
                return Appel("3SA", f"{m.hcp} H, arrêt à {'/'.join(sorted(eux))} : 3SA plutôt que 5{d}", nature="conclusion")
        if ACCEPTE_MINEURE and d in "♦♣" and getattr(dp, "pour_sa", False):
            eux = {b.enchere[1:] for x, b in _HIST if camp(x) != camp(s) and b.enchere[0].isdigit() and b.enchere[1:] != "SA"
                   and b.nature not in ARTIFICIELLES}
            if rang("3SA") > rang(dernier) and all(S.arret(m, c) for c in eux) and m.hl + bonus_sa(m) + part.pts[0] >= SEUIL_MANCHE["SA"]:
                return Appel("3SA", f"{m.hcp} H" + (f", arrêt à {'/'.join(sorted(eux))}" if eux else "") + " : 3SA plutôt que 5" + d, nature="conclusion")
            maxi = max(val, valeur_fit(m, d, part.L[d])) + part.pts[0] >= SEUIL_MANCHE[d]
        if maxi:
            cible = e(MANCHE[d], d)
            if rang(cible) > rang(dernier): return Appel(cible, "accepte l'invitation", nature="conclusion")
        return Appel("passe", "refuse l'invitation")

    # couleur du contrat
    fits = [c for c in COULEURS if m.L[c] + part.L[c] >= 8]
    majs = [c for c in fits if c in MAJEURES]
    if majs: d = max(majs, key=lambda c: m.L[c] + part.L[c])
    elif m.reguliere or part.reguliere or not fits: d = "SA"
    else: d = max(fits, key=lambda c: m.L[c] + part.L[c])
    mes = m.dh(d) if d != "SA" and m.L[d] < part.L[d] else m.hl
    pmax = part.pts[1]                  # le partenaire a passé sur leur enchère alors qu'il pouvait parler : sa main est limitée
    if PASSE_LIMITE and adverse and len(_SEQ) >= 3 and _SEQ[-2] == "passe" and _SEQ[-3] not in DOUBLES + ("passe",):
        pmax = min(pmax, part.pts[0] + PASSE_LIMITE)          # (donne 15 de la finale du 12/12 : 1♥ puis passe sur 3♦)
    pmin = part.pts[0]
    if OUVREUR_12 and nos and nos[0][0] == PART[s] and nos[0][1].enchere[0] == "1" and nos[0][1].enchere[1:] != "SA":
        pmin = max(pmin, 12)                            # le partenaire a ouvert d'un : 12 H au moins (donne 17 du 18/12)
    tmin, tmax = mes + pmin, mes + min(pmax, 37)
    seuil = SEUIL_MANCHE[d]
    if d in "♦♣" and tmax >= 25 and tmin < 29:
        d, seuil = "SA", 25                         # mineure : préférer 3SA (ou l'inviter)
    if QUATRIEME_SANS_ARRET and d == "SA":
        q = [a.enchere[1:] for x, a in nos if x == s and "4e couleur" in (a.texte or "") and a.enchere[1:] in COULEURS]
        i4 = max((i for i, (x, a) in enumerate(nos) if x == s and "4e couleur" in (a.texte or "")), default=None)
        arret_part = i4 is not None and any(x == PART[s] and a.enchere[1:] == "SA" for x, a in nos[i4 + 1:])
        if q and not S.arret(m, q[-1]) and not arret_part:
            maj = [c for c in MAJEURES if m.L[c] >= 3 and part.L[c] >= 3 and m.L[c] + part.L[c] >= 7]
            mins = [c for c in "♦♣" if m.L[c] + part.L[c] >= 8]
            d2 = max(maj, key=lambda c: m.L[c] + part.L[c]) if maj else (max(mins, key=lambda c: m.L[c] + part.L[c]) if mins else None)
            if d2:                                  # sans arrêt dans la 4e couleur : la manche à la couleur
                d, seuil = d2, SEUIL_MANCHE[d2]
                mes = m.dh(d) if m.L[d] < part.L[d] else m.hl
                tmin, tmax = mes + pmin, mes + min(pmax, 37)

    if tmin >= PETIT_CHELEM:
        if d == "SA":
            cible = "7SA" if tmin >= GRAND_CHELEM else "6SA"
            return Appel(cible, "chelem à SA" , nature="conclusion") if rang(cible) > rang(dernier) else Appel("passe", "")
        if rang("4SA") > rang(dernier):
            return Appel("4SA", f"Blackwood 3041, atout {d}", nature="blackwood", atout=d)
    cible_manche = e(MANCHE[d], d)
    if tmin >= seuil:
        if MANCHE_SA_TENUE and d == "SA" and rang("3SA") > rang(dernier):
            b = manche_couleur(m, s, part)
            if b: return b
        if rang(cible_manche) > rang(dernier): return Appel(cible_manche, "manche", nature="conclusion")
        return Appel("passe", "manche atteinte")
    # le partenaire a passé sur ma dernière enchère : il a refusé la manche, leur réveil n'y change rien (1♥ – 1SA – 2♣ – – 2♠ : 2SA « invitation » avec un singleton)
    refusee = DEJA_REFUSE and len(_SEQ) >= 6 and _SEQ[-2] == "passe" and _SEQ[-3] == "passe" and _SEQ[-4] not in DOUBLES + ("passe",)
    if not refusee and tmax >= seuil and (tmin >= seuil - 3 or (tmin + tmax) / 2 >= seuil - 2):
        inv = e(MANCHE[d] - 1, d)
        if INVITE_SA_TENUE and d == "SA":
            b = invite_couleur(m, s, nos, part, moi, dernier)
            if b: return b
        if rang(inv) > rang(dernier): return Appel(inv, "invitation à la manche", (moi_pts(m, moi), moi_pts(m, moi) + 2), nature="invite")
        return Appel("passe", "trop haut pour inviter")
    # partielle : rester dans le fit s'il y en a un
    if fits: d = majs and d if majs else max(fits, key=lambda c: m.L[c] + part.L[c])
    if not fits and d == "SA" and not m.reguliere:      # sans fit : rejouer sa couleur longue
        c = m.longue()
        n = S.plus_bas(c, dernier)
        if m.L[c] >= 5 and c not in (dernier or "")[1:] and n <= 3 and not adverse:
            return Appel(e(n, c), f"sans fit, {m.L[c]} cartes à {c}", L={c: m.L[c]}, nature="conclusion")
    if adverse:                                     # concurrence : loi des levées totales
        if not fits or d == "SA": return Appel("passe", "pas de fit pour disputer la partielle")
        total = m.L[d] + part.L[d]; n = S.plus_bas(d, dernier)
        bonus = LOI_FAV if ("nous" not in _VUL and "eux" in _VUL) else -LOI_DEF if ("nous" in _VUL and "eux" not in _VUL) else 0
        if n <= min(total - 6 + bonus, 3) and rang(e(n, d)) < rang(e(MANCHE[d], d)):
            return Appel(e(n, d), f"loi des levées : {total} atouts, on dispute au palier {n}", nature="conclusion")
        return Appel("passe", "laisse jouer l'adversaire")
    if dernier[1:] == d or (d == "SA" and dernier[1:] in MAJEURES and part.L[dernier[1:]] >= 5):
        return Appel("passe", "partielle atteinte")
    if dernier[1:] in fits: return Appel("passe", "partielle dans le fit")
    cible_manche = e(MANCHE[d], d)
    n = S.plus_bas(d, dernier)
    if SANS_FUITE_2SA and d == "SA" and len(_SEQ) >= 4 and _SEQ[-1] == "contre" and _SEQ[-2] == "passe" and _SEQ[-4] == dernier:
        return Appel("passe", "contré : rien de mieux, on joue ma couleur")
    if n <= (2 if d == "SA" else 3) and rang(e(n, d)) < rang(cible_manche):
        return Appel(e(n, d), "partielle", nature="conclusion")
    return Appel("passe", "partielle, rien de mieux")
