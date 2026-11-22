# -*- coding: utf-8 -*-
"""Le conseil du coach : ce que le programme ajoute, à la table, après son plan, sa défense et ses enchères.

Il voit ce qu'un joueur voit à la table : le déclarant sa main, le mort, l'entame et les enchères ; le défenseur sa main,
le mort et les enchères. Les mains cachées viennent du modèle (modele.py) : des donnes imaginées fidèles aux enchères et
à l'entame, pondérées. Jamais la donne réelle, jamais le double mort. Le texte suit build_pdf.MARQUE_COACH.

    conseil_plan(d, contrat, decl, entame, encheres)     -> texte ou "" (le déclarant)
    conseil_defense(d, contrat, decl, entame, encheres)  -> texte ou "" (l'entameur, le mort étalé)
    conseil_troisieme(d, contrat, decl, entame, encheres) -> texte ou "" (le partenaire de l'entameur, au premier pli)
    conseil_encheres(r)                                  -> texte ou "" (les décisions serrées du moteur ; pas dans
                                                           l'analyse standard : ses explications les disent déjà)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jeu
from jeu import COULEURS, PART, LHO, RHO

NOMS = {"N": "Nord", "S": "Sud", "E": "Est", "O": "Ouest"}
ART = {"A": "l'", "R": "le ", "D": "la ", "V": "le "}
NETTE = .65          # une place d'honneur se dit à partir de 65 % d'un côté
POURCENT = lambda p: f"{round(p * 20) * 5:.0f} %"     # par pas de 5 : le modèle n'est pas plus précis


def _modele(d, obs, encheres, jouees=(), mort=None):
    import modele
    return modele.Modele(d, obs, encheres, jouees, mort=mort, graine=7)


def _pts(p, x):
    moy, bas, haut = p[x]["H"]
    return f"{bas} H" if bas == haut else f"{bas} à {haut} H"


def conseil_plan(d, contrat, decl, entame, encheres, sans_impasse=False, morceaux=False):
    """Le conseil du coach au déclarant : les points des défenseurs, la chance de chaque impasse d'après les enchères,
    la place probable des honneurs qui manquent, et à SA la main dangereuse. sans_impasse : le plan dit déjà que le
    contrat ne dépend pas d'une impasse ; les impasses que les enchères ne départagent pas ne se disent pas.
    morceaux=True : {"points", "impasses": {couleur: (phrase seule, phrase courte après l'étape du plan)}, "honneurs",
    "danger"}, pour que redaction_plan place chaque impasse après l'étape qui la propose."""
    vide = {"points": "", "impasses": {}, "honneurs": [], "danger": ""}
    if not entame or contrat == "passe": return vide if morceaux else ""
    mort = PART[decl]; g, dr = LHO[decl], RHO[decl]
    try:
        p = _modele(d, decl, encheres, [(g, entame["carte"])], mort=mort).prediction()
    except Exception:
        return vide if morceaux else ""
    if p.get("efficace", 0) < 8: return vide if morceaux else ""   # trop peu de donnes imaginées comptent : rien de sûr
    den = contrat.rstrip("X")[1:]
    s_dec, s_mort = jeu.suites(d["mains"][decl]), jeu.suites(d["mains"][mort])
    out = dict(vide, impasses={}, honneurs=[])
    a_parle = {x for x in _parleurs(encheres, d["donneur"]) if x}
    if a_parle & {g, dr}:
        out["points"] = f"Les enchères donnent à {NOMS[g]} {_pts(p, g)} et à {NOMS[dr]} {_pts(p, dr)}."
    vus = set()
    sa_entame = contrat[1:].rstrip("X") == "SA" and entame["carte"][0]   # à SA, la couleur d'entame est ouverte par la
    for c in COULEURS:                                     # défense : pas d'impasse à y conseiller (donne 13 du 19/11)
        if c == sa_entame: continue                        # les impasses du plan, et leur chance d'après les enchères
        for texte, hs, qui in jeu.impasses((decl, s_dec), (mort, s_mort), c):
            q = 1.0
            for h in hs: q *= p[qui]["cartes"].get((c, h), 0)
            vus.update((c, h) for h in hs)
            noms = " et ".join(f"{ART[h]}{c}{h}" for h in hs)
            if q >= NETTE: avis = "faites-la"
            elif q <= 1 - NETTE: avis = "cherchez d'abord une autre ligne (jeu en tête, mise en main, défausse)"
            else:
                if sans_impasse: continue
                pron = "les" if len(hs) > 1 else "la" if hs == "D" else "le"
                out["impasses"][c] = (f"L'impasse à {c} demande {noms} en {NOMS[qui]} : rien dans les enchères ne {pron} place ; "
                                      "tentez d'abord les autres chances et gardez-la pour la fin.",
                                      f"Rien dans les enchères ne {pron} place : gardez cette impasse pour la fin.")
                continue
            out["impasses"][c] = (f"L'impasse à {c} demande {noms} en {NOMS[qui]} : d'après les enchères, environ {POURCENT(q)} ; {avis}.",
                                  f"D'après les enchères, elle réussit environ {POURCENT(q)} du temps : {avis}.")
    for c in COULEURS:                                     # les honneurs qui manquent ailleurs : de quel côté ?
        nous = s_dec[c] + s_mort[c]
        if len([h for h in "ARDV" if h in nous]) < 2: continue
        for h in "ARD":
            if h in nous or (c, h) in vus or c + h == entame["carte"].replace("10", "X"): continue   # l'entame est connue
            if not any(h2 in nous for h2 in "ARDV"[("ARD".index(h)) + 1:]): continue   # rien en dessous à protéger
            qg = p[g]["cartes"].get((c, h), 0); qd = p[dr]["cartes"].get((c, h), 0)
            tot = qg + qd
            if tot < .5: continue                          # (une carte déjà jouée)
            x, q = (g, qg / tot) if qg >= qd else (dr, qd / tot)
            if q >= NETTE:
                out["honneurs"].append(f"{ART[h].capitalize()}{c}{h} est plutôt en {NOMS[x]} (environ {POURCENT(q)}).")
    if den == "SA" and int(contrat[0]) <= 3:               # la main dangereuse : celle qui affranchit sa longue (au chelem,
        c = entame["carte"][0]                             # céder la main, c'est chuter : rien à dire)
        L = p[g]["L"][c][1]; q5 = sum(v for k, v in L.items() if k >= 5)
        if q5 >= .6:
            out["danger"] = (f"Main dangereuse : {NOMS[g]}, qui a sans doute cinq cartes à {c} ou plus ({POURCENT(q5)}) : "
                             f"s'il faut céder la main, la céder à {NOMS[dr]}.")
    if morceaux: return out
    return " ".join([out["points"]] + [x[0] for x in out["impasses"].values()] + out["honneurs"] + [out["danger"]]).strip()


def _parleurs(encheres, donneur):
    """Pour chaque enchère, le siège qui l'a faite s'il a dit autre chose que passe (sinon None)."""
    rot = ["N", "E", "S", "O"]; i0 = rot.index(donneur)
    return [rot[(i0 + i) % 4] if b != "passe" else None for i, b in enumerate(encheres)]


def _tete(x):
    """Les honneurs de tête qui se suivent depuis l'as dans une couleur (« AR8 » -> 2, « RD5 » -> 0)."""
    k = 0
    for r in "ARDVX":
        if r in x: k += 1
        else: break
    return k


def _sequence(x):
    """La tête de séquence d'une couleur (deux honneurs qui se suivent parmi A R D V), ou None : « RD843 » -> « R »."""
    for h, h2 in zip("ARDV", "RDVX"):
        if h in x and h2 in x: return h
    return None


def conseil_defense(d, contrat, decl, entame, encheres):
    """Le conseil du coach à la défense, vu de l'entameur une fois le mort étalé, en quelques phrases : le compte d'après
    les enchères ; la couleur d'entame (ne pas offrir une coupe au mort) ; la course quand le mort a une longue qui
    fournira des défausses (changer tout de suite pour sa meilleure séquence) ; sinon l'atout contre les coupes, ou
    attendre. Il ne voit que sa main, le mort et les enchères."""
    if not entame or contrat == "passe": return ""
    mort = PART[decl]; g = LHO[decl]; part = PART[g]
    den = contrat.rstrip("X")[1:]; atout = den if den in COULEURS else None
    try:
        p = _modele(d, g, encheres, [(g, entame["carte"])], mort=mort).prediction()
    except Exception:
        return ""
    if p.get("efficace", 0) < 8: return ""
    s_moi, s_mort = jeu.suites(d["mains"][g]), jeu.suites(d["mains"][mort])
    c0, h0 = entame["carte"][0], entame["carte"][1:].replace("10", "X")
    phrases = [f"{NOMS[g]} compte : le déclarant {_pts(p, decl)}, {NOMS[part]} {_pts(p, part)}."]
    # la couleur d'entame : après les levées de tête, le mort coupe-t-il ?
    tetes = _tete(s_moi[c0])
    coupe = atout and c0 != atout and s_mort.get(atout) and len(s_mort[c0]) <= tetes   # rejouer l'entame offrirait une coupe
    if atout and c0 != atout and s_mort.get(atout) and 0 < len(s_mort[c0]) <= tetes:
        cartes = " et ".join(f"{c0}{r}" for r in s_moi[c0][:len(s_mort[c0])])
        phrases.append(f"Après {cartes}, ne pas jouer un {'troisième' if len(s_mort[c0]) == 2 else 'autre'} {c0} : le mort coupe.")
    elif atout and c0 != atout and s_mort.get(atout) and len(s_mort[c0]) == 0:
        phrases.append(f"Le mort n'a plus de {c0} : ne pas continuer la couleur, il couperait.")
    elif atout and c0 != atout and s_mort.get(atout) and len(s_mort[c0]) == 1:   # donne 1 du 18/11 : ♥D, ♥2 sec au mort
        coupe = True
        phrases.append(f"Le mort n'avait qu'un {c0} : ne pas continuer la couleur, il couperait.")
    # le déclarant court dans la couleur d'entame (un contrôle nommé alors que nous avons l'as et le roi) : ne pas
    # continuer, le roi serait coupé et affranchirait les honneurs du mort (l'expert, donne 3 du 17/11/2026)
    court_decl = sum(v for k, v in p[decl]["L"][c0][1].items() if k <= 1) if atout and c0 != atout else 0
    if court_decl >= .6 and not coupe and h0 == "A" and "R" in s_moi[c0]:
        coupe = True                                       # pas de « continuer » plus bas
        phrases.append(f"Les enchères montrent {c0} court chez le déclarant (singleton ou chicane) : après {c0}A, ne pas "
                       f"jouer {c0}R, il serait coupé{' et affranchirait les honneurs du mort' if any(h in s_mort[c0] for h in 'DV') else ''}.")
    # à sans-atout : sa longue est l'arme ; la continuer à chaque prise de main, et garder ses reprises pour l'encaisser
    if not atout and len(s_moi[c0]) >= 5:
        reprises = [f"{c}{r}" for c in COULEURS if c != c0 for r in s_moi[c][:1] if r in "AR"]
        phrases.append(f"La longue de {NOMS[g]} à {c0} est l'arme de la défense : la rejouer à chaque prise de main pour "
                       "l'affranchir" + (f", et garder ses reprises ({', '.join(reprises)}) pour l'encaisser." if reprises else "."))
    # la course : une longue du mort qui fournira des défausses (ou des levées à SA), si le camp du déclarant en a les têtes
    def menace(c):
        tetes_camp = sum(h in s_mort[c] for h in "ARD") + sum(p[decl]["cartes"].get((c, h), 0) for h in "ARD" if h not in s_mort[c])
        return len(s_mort[c]) >= 4 and tetes_camp >= 1.7   # 07/11 : 1,9 et 1,8 vraies menaces, 1,6 non
    longue = max((c for c in COULEURS if c != atout and c != c0 and menace(c)), key=lambda c: len(s_mort[c]), default=None)
    if longue and not atout:
        n = len(s_mort[longue])
        phrases.append(f"Le mort a {NOMBRES.get(n, n).replace('une', 'un') if n < 5 else n} {jeu.NOM_C[longue]} qui donneront des "
                       "levées au déclarant : la défense doit affranchir les siennes avant.")
    elif longue:
        n = len(s_mort[longue])
        phrases.append(f"Le mort a {NOMBRES.get(n, n).replace('une', 'un') if n < 5 else n} {jeu.NOM_C[longue]} : une fois "
                       f"affranchis, ils donneront {'une défausse' if not atout or n == 4 else 'des défausses'} au déclarant ; "
                       "la défense doit prendre ses levées avant.")
        sequences = [c for c in COULEURS if c not in (atout, longue, c0) and _sequence(s_moi[c])   # jamais la couleur
                     and not any(h in s_mort[c] for h in "ARDV"[:"ARDV".index(_sequence(s_moi[c]))])]   # d'entame (05/11)
        if sequences:
            c = max(sequences, key=lambda c: len(s_moi[c]))
            h = _sequence(s_moi[c]); h2 = "ARDVX"["ARDV".index(h) + 1]
            if h == "A":                                   # l'as et le roi : deux levées à prendre, rien à affranchir
                phrases.append(f"Changer tout de suite pour {ART[h]}{c}{h} et {ART[h2]}{c}{h2}, à encaisser avant.")
            else:
                phrases.append(f"Changer tout de suite pour {ART[h]}{c}{h}, pour affranchir {ART[h2] if h2 != 'X' else 'le '}{c}{h2} avant.")
        elif _sequence(s_moi[c0]) and not coupe:           # la seule séquence est celle d'entame : la continuer
            phrases.append(f"Continuer {c0} à chaque prise de main, pour faire ses levées avant.")
        elif coupe and len(s_mort.get(atout, "")) >= 2:    # le mort coupe la couleur d'entame : l'atout réduit ses coupes
            phrases.append("Rejouer atout à chaque prise de main, pour réduire les coupes du mort.")
        else:
            phrases.append("Encaisser ses levées dès que possible.")
    elif not atout: pass                                   # à SA, la longue d'entame a déjà dit le plan
    elif atout and any(len(s_mort[c]) <= 1 for c in COULEURS if c != atout) and len(s_mort.get(atout, "")) >= 2:
        court = [c for c in COULEURS if c != atout and len(s_mort[c]) <= 1]
        phrases.append(f"Le mort est court à {' et à '.join(court)} avec des atouts : rejouer atout à chaque prise de main, "
                       "pour réduire ses coupes.")
    else:
        phrases.append("Le mort n'a ni longue ni coupe : rien ne presse, laisser le déclarant ouvrir les couleurs.")
    return " ".join(phrases)


def conseil_troisieme(d, contrat, decl, entame, encheres):
    """Le troisième joueur au premier pli (2026-11-22, un membre : « l'analyse du jeu en défense pourrait être
    approfondie, à cartes cachées ») : il voit sa main, le mort, l'entame et la carte du mort, rien d'autre. Sa carte
    est celle que jouent les robots (carte.Partie.carte_defense : les donnes qu'il imagine d'après ce qu'il voit, puis
    ses habitudes et ses signaux, signaux.py), avec leur raison (carte.justification). Rien quand la carte est forcée,
    ou que ses cartes se valent sans rien dire au partenaire."""
    if not entame or contrat == "passe" or not d.get("mains"): return ""
    import carte
    mort, troisieme = PART[decl], PART[LHO[decl]]
    try:
        p = carte.Partie(d, contrat, decl, encheres)
        if p.premiere() is None: return ""
        regle = entame["carte"]
        if carte.carte_fr(*p.premiere()) != regle: return ""          # une autre entame que celle des règles : pas la même donne
        m = p.carte_robot(); p.poser(m)                      # le mort : le choix du déclarant
        if p.au_trait() != troisieme: return ""
        x = p.carte_robot(); pz = p.pensees[-1]; p.poser(x)
    except Exception:
        return ""
    pourquoi = carte.justification(pz, decl)
    dit = not pz.get("force") and (pz.get("signal") or pz.get("habitude") or "se valent" not in pourquoi)
    debut = f"Au premier pli, le mort fournit {carte.carte_fr(*m)} ; {NOMS[troisieme]}, troisième, joue {carte.carte_fr(*x)}."
    suite = _deuxieme_pli(p, decl)
    if dit: return f"{debut} {pourquoi} {suite}".strip()
    return f"{debut} {suite}" if suite else ""               # le premier pli dit quand même, pour que la suite se lise


def _deuxieme_pli(p, decl):
    """La suite du premier pli : le déclarant fournit, puis celui qui a pris la main. Un défenseur en main : ce qu'il a lu
    dans le signal de son partenaire (carte.Partie.demande, signaux.phrase) et la carte qu'il joue, avec sa raison ; le
    déclarant en main : ce que l'entameur retient du signal, pour sa prochaine main. Rien si le signal ne dit rien et
    que la carte est forcée ou sans raison à dire."""
    import carte
    g = LHO[decl]
    try:
        y = p.carte_robot(); p.poser(y)                      # le déclarant, quatrième
        main = p.au_trait()
        if p.fini(): return ""
        dem = p.demande(main) if not p.camp(main) else p.demande(g)
        if p.camp(main):                                     # le déclarant a pris
            return (f"Le déclarant prend le pli. {NOMS[g]} retient le signal : {dem['texte']}") if dem else ""
        z = p.carte_robot(); pz = p.pensees[-1]
        compte = _compte(p, main, decl)
    except Exception:
        return ""
    lu = f"{dem['texte']} " if dem else ""
    lu += f"{compte} " if compte else ""
    pourquoi = carte.justification(pz, decl)
    couleur = _changer(p, pz)
    if couleur and not pz.get("signal"):                    # la couleur, puis la carte dans la couleur (l'habitude)
        pourquoi = couleur + (f" {pz['habitude']}" if pz.get("habitude") else "")
    if not dem and not compte and (pz.get("force") or "se valent" in pourquoi): return ""
    suivi = " : il suit la demande" if dem and z[0] == dem["couleur"] and "demande" not in pourquoi else ""
    if lu: return f"{NOMS[main]} prend le pli. {lu}{NOMS[main]} joue {carte.carte_fr(*z)}{suivi}. {pourquoi}".strip()
    return f"{NOMS[main]} prend le pli et joue {carte.carte_fr(*z)}. {pourquoi}".strip()


ECART_COULEUR = 3   # sur 16 donnes imaginées : en dessous, continuer ou changer se valent, rien à dire


def _changer(p, pz):
    """Continuer la couleur d'entame ou changer (2026-11-22) : les scores des cartes du défenseur en main au deuxième
    pli (carte.Partie.carte_defense : combien de donnes imaginées chaque carte fait chuter), regroupés par couleur, la
    meilleure carte de chacune. Une phrase quand la meilleure couleur dépasse les autres d'au moins ECART_COULEUR
    donnes ; "" sinon."""
    sc, n = pz.get("scores") or {}, pz.get("mondes") or 0
    if not sc or not n or not p.plis: return ""
    c0 = p.plis[0][0][0][1]                                 # la couleur d'entame
    par = {}
    for k, (chute, _) in sc.items(): par[k[0]] = max(par.get(k[0], 0), chute)
    if len(par) < 2: return ""
    best = max(par, key=lambda c: (par[c], c == c0))
    autre = max((c for c in par if c != best), key=lambda c: par[c])
    if par[best] - par[autre] < ECART_COULEUR: return ""
    if best == c0:
        return (f"Continuer à {c0} : le contrat chute {par[best]} fois sur {n} donnes imaginées, au mieux {par[autre]} "
                f"en changeant de couleur.")
    cont = f", continuer à {c0} seulement {par[c0]}" if c0 in par else ""
    return f"Changer pour {best} : le contrat chute {par[best]} fois sur {n} donnes imaginées{cont}."


URGENT = .25       # part des donnes imaginées où rendre la main au déclarant fait gagner un contrat qui chutait
PASSIF = .85       # part où rendre la main ne coûte aucune levée à la défense
ESPOIR = .15       # en dessous, le contrat gagne presque toujours : rien à dire du compte


def _compte(p, s, decl):
    """Le compte du défenseur s, en main au deuxième pli (la défense de compte, 2026-11-22). Dans les donnes qu'il vient
    d'imaginer pour choisir sa carte (carte.Partie._vus_mondes : sa main, le mort, les enchères, le premier pli), le
    solveur sur la position compare les levées de la défense si elle joue au mieux maintenant, et si le déclarant (ou
    le mort) prend la main : quand rendre la main fait souvent gagner le contrat, la défense doit prendre ses levées
    tout de suite ; quand cela ne coûte presque jamais rien, rien ne presse (défense passive). "" sinon, sans donnes
    imaginées, ou quand le contrat gagne presque toujours."""
    import carte
    from endplay.types import Deal, Denom, Player
    from endplay.dds import solve_board
    mondes = getattr(p, "_vus_mondes", None) or []
    if len(mondes) < 8 or len(p.plis) != 1: return ""
    lettre = dict(zip("SHDC", COULEURS))
    joue = {}
    for x, j in zip(p.pos.sieges, p.pos.jouees): joue.setdefault(x, set()).add(carte.carte_fr(lettre[j[0]], j[1:]))
    reste = lambda main, x: " ".join("".join(r for r in (cs if cs != "-" else "") if f"{c}{r}" not in joue.get(x, ())) or "-"
                                    for c, cs in zip(COULEURS, main.split()))
    nous, eux = p.levees()
    faut = 14 - p.besoin - eux                              # les levées qui manquent à la défense pour faire chuter
    if faut <= 0: return ""
    atout = {"♠": Denom.spades, "♥": Denom.hearts, "♦": Denom.diamonds, "♣": Denom.clubs, "SA": Denom.nt}[p.den]
    pl = dict(zip("NESO", (Player.north, Player.east, Player.south, Player.west)))
    reste_n = 13 - len(p.plis)
    espoir = coute = rien = 0
    for m in mondes:
        dd = Deal(jeu._pbn({x: reste(m[x], x) for x in "NESO"})); dd.trump = atout
        dd.first = pl[s]
        maintenant = max(t for _, t in solve_board(dd))      # la défense en main : ses levées au mieux
        apres = reste_n
        for x in (decl, PART[decl]):                         # le déclarant en main, dans l'une ou l'autre
            dd.first = pl[x]
            apres = min(apres, reste_n - max(t for _, t in solve_board(dd)))
        espoir += maintenant >= faut
        coute += maintenant >= faut > apres
        rien += apres >= maintenant
    n = len(mondes)
    if espoir / n < ESPOIR: return ""
    if coute / n >= URGENT:
        return (f"{NOMS[s]} compte : s'il prend la main, le déclarant fait ses levées avant la défense dans "
                f"{round(coute / n * 20) * 5} % des donnes imaginées. La défense doit prendre les siennes tout de suite.")
    if rien / n >= PASSIF:
        return (f"{NOMS[s]} compte : rendre la main au déclarant ne coûte rien à la défense. Rien ne presse : ne rien "
                "ouvrir pour lui (défense passive).")
    return ""


def conseil_encheres(r):
    """Le conseil du coach sur les enchères : les appels où le système en offrait deux (le moteur le dit dans son
    explication : « … convenait aussi, mais vient après dans le système »), en une phrase chacun. r : encheres.encherir."""
    import re
    out = []
    for s, b, x in r.get("explications") or []:
        m = re.search(r"(\S+) \(([^)]*)\) convenait aussi", x or "")
        if m and b != "passe":
            out.append(f"{NOMS.get(s, s)} {b} plutôt que {m[1]} ({m[2]})")
    if not out: return ""
    return ("Décision serrée" if len(out) == 1 else "Décisions serrées") + " (l'autre enchère vient après dans le système) : " \
        + " ; ".join(out) + "."


MOT = ((.9, "presque sûr"), (.7, "probable"), (.4, "ouvert"), (.15, "difficile"), (0, "très difficile"))
NOMBRES = {1: "une", 2: "deux", 3: "trois", 4: "quatre"}
COULEUR_DE = {v: k for k, v in jeu.NOM_C.items()}          # « Piques » -> ♠


def _action(e, c_imp):
    """Une étape du plan (texte de jeu.compter_plan) en quelques mots du joueur : (couleur ou None, action ou None, phrase
    entière à garder telle quelle ou None). c_imp : les impasses dont le coach donne la chance, à ne pas redire."""
    import re
    m = re.match(r"<b>([^<]+?) ?:</b>\s*(.*)", e)
    if not m: return None, None, re.sub(r"<[^>]+>", "", e)
    titre, reste = m[1], m[2].rstrip(".")
    c = COULEUR_DE.get(titre.lower())
    if titre == "Atout":
        return "atout", re.sub(r" \(il en restera assez pour couper\)", "", reste.split(" : ")[-1].split(".")[0]), None
    if titre == "Coupes": return None, f"couper {reste}", None
    if titre == "Premier pli": return None, "au premier pli, " + reste[0].lower() + reste[1:], None
    if titre in ("En réserve", "Levée manquante", "Levées manquantes"): return "reserve", reste, None
    if c:
        if reste.startswith("les affranchir"): return c, f"affranchir les {c}", None
        if reste.startswith("céder la main"): return c, f"céder un {c} pour affranchir la couleur", None
        if reste.startswith("à attaquer"): return c, f"jouer les {c}", None
        if reste.startswith("à couper"): return c, f"couper les {c}" + reste[len("à couper"):], None
        if "impasse" in reste:
            h = re.search(r"a (?:le |la |l')([♠♥♦♣][ARDV])", reste)
            return c, f"faire l'impasse au {h[1]}" if h else f"faire l'impasse à {c}", None
        if reste.startswith("attention au blocage"): return c, None, f"Attention au blocage à {c} : " + reste.split(". ", 1)[-1] + "."
        return c, f"jouer les {c} ({reste.split('.')[0]})", None
    return None, None, re.sub(r"<[^>]+>", "", e).rstrip(".") + "."


def redaction_plan(d, contrat, decl, entame, encheres):
    """Le plan de jeu du programme, rédigé par le coach en quelques phrases, comme un avis : le verdict (et l'enjeu, ou
    ce qui manque), le plan dans l'ordre de jeu, la chance qui reste quand il manque des levées, puis ce que disent les
    enchères. Les morceaux viennent de jeu.plan_de_jeu(parties=True) : rien de nouveau n'est calculé."""
    import re
    p = jeu.plan_de_jeu(d, contrat, decl, entame, encheres, simuler=True, parties=True)
    a, inf = p["essai"], p["infos"]; need = inf.get("need", int(contrat[0]) + 6); reste = inf.get("reste", 0)
    taux = a["taux"] if a else (1 if reste <= 0 else .3)
    mot = next(m for x, m in MOT if taux >= x)
    pct = f" (environ {10 * round(taux * 10)} % sur nos essais)" if a and .15 <= taux < .9 else ""
    manque = f"il manque {NOMBRES.get(reste, reste)} levée{'s' if reste > 1 else ''}"
    phrases = []
    # 1. le verdict
    if inf.get("sa"):
        v = f"Contrat {mot}{pct} : {inf['ks']} levées sûres, il en faut {need}"
        if inf.get("k", 0) > inf["ks"]: v += f" ; {inf['k']} avec des partages normaux"
        v += f", {manque}." if reste > 0 else "."
    else:
        perd = inf.get("perdantes", "")                    # les perdantes, et ce qui s'en va : coupes au mort, défausses
        nc = sum((inf.get("coupes") or {}).values()); nd = inf.get("defausses", 0)
        if perd and nc: perd += f", dont {NOMBRES.get(nc, nc).replace('une', 'un')} à couper {inf.get('coupe_ou', 'au mort')}"
        if perd and nd: perd += f" ; {NOMBRES.get(nd, nd)} défausse{'s' if nd > 1 else ''} sur les {inf.get('defausse_sur', '')}"
        v = f"Contrat {mot}{pct}" + (f" : {manque}" if reste > 0 else "")
        v += f" (perdantes : {perd})." if perd and reste > 0 else "."
        if reste <= 0 and perd: v += f" Perdantes : {perd}."
    if reste <= 0 and a and taux >= .9 and a.get("levees", 0) >= need + .4 and need < 13:
        v = v[:-1] + f" ; l'enjeu est la {need + 1}e levée."
    if reste <= 0 and a and taux < .4:                     # le compte y est, l'essai dit non : dire pourquoi
        v += (" Le compte y est avec des partages normaux, mais il faut céder la main pour affranchir ses levées : la "
              "défense a le temps de prendre les siennes d'abord.")
    phrases.append(v)
    # 2. le plan, dans l'ordre de jeu
    c_ = conseil_plan(d, contrat, decl, entame, encheres, sans_impasse="ne dépend pas d'une impasse" in (p["fin"] or ""), morceaux=True)
    actions, a_part, reserve, a_affranchir = [], [], [], []
    coupe = next((x for x in p["etapes"] if x.startswith("<b>Coupes")), None)
    for e in p["etapes"]:
        e = re.sub(r" \([NSEO] a montré [^)]*\)", "", e)
        c, act, entiere = _action(e, c_["impasses"])
        if c == "reserve": reserve.append(act); continue
        if c == "atout":                                   # l'ordre atout / coupes, tel que le compte l'a choisi
            act = re.sub(r" \(il en restera assez pour couper\)", "", inf.get("conseil") or act)
            if inf.get("en_tete"): act = act.replace("faire tomber les atouts", "tirer les atouts en tête, sans impasse")
        if c == "atout" and coupe:                         # « faire les coupes » : dire lesquelles, une seule fois
            act = act.replace("faire les coupes", _action(coupe, {})[1]).replace("faire d'abord les coupes", "d'abord " + _action(coupe, {})[1])
        elif e is coupe: continue
        if c and c in jeu.COULEURS and act and "affranchir" in act: a_affranchir.append(c)
        if act and act not in actions: actions.append(act)
        if entiere: a_part.append(entiere)
    fusion = []                                            # « jouer les ♣, jouer les ♦ » -> « jouer les ♣ et les ♦ »
    for act in actions:
        if fusion and act.startswith("jouer les ") and fusion[-1].startswith("jouer les ") and "(" not in act + fusion[-1]:
            fusion[-1] += " et les " + act[len("jouer les "):]
        else: fusion.append(act)
    actions = fusion
    if actions:
        plan = actions[0] if len(actions) == 1 else ", ".join(actions[:-1]) + ", puis " + actions[-1]
        phrases.append(plan[0].upper() + plan[1:] + ".")
    phrases += a_part
    dites_imp = set()
    # 3. la chance qui reste, quand il manque des levées : les impasses en réserve et les couleurs à affranchir
    if reste > 0:
        besoins = []
        for r in reserve:                                  # l'impasse en réserve, avec sa chance d'après les enchères
            for h in re.findall(r"a (?:le |la |l')([♠♥♦♣][ARDV])", r):
                ch = re.search(r"environ (\d+ %)", c_["impasses"].get(h[0], ("", ""))[0])
                besoins.append(f"réussir l'impasse au {h}" + (f" (d'après les enchères, environ {ch[1]})" if ch else ""))
                if ch: dites_imp.add(h[0])
        mort = PART[decl]
        for c in a_affranchir:                             # la couleur à affranchir : le partage qu'il faut
            n = len(jeu.suites(d["mains"][decl])[c] + jeu.suites(d["mains"][mort])[c])
            if 13 - n >= 4 and not jeu.sans_partage(jeu.suites(d["mains"][decl])[c], jeu.suites(d["mains"][mort])[c]):
                besoins.append(f"trouver les {c} {jeu.partage_favorable(13 - n)}")
        if besoins:
            ph = "Il faut " + (besoins[0] if len(besoins) == 1 else ", ".join(besoins[:-1]) + " et " + besoins[-1]) + "."
            if a and taux < .15: ph += " Même alors, une bonne défense trouve presque toujours la parade."
            phrases.append(ph)
        elif a and taux < .15: phrases.append("Contre une bonne défense, rien ne suffit : limiter la chute, ou compter sur une erreur.")
    # 4. ce que disent les enchères
    for c, (seule, courte) in c_["impasses"].items():
        if c not in dites_imp and not (reste > 0 and "rien dans les enchères" in seule.lower()):
            phrases.append(seule)
    phrases += [c_["points"]] + c_["honneurs"] + [c_["danger"]]
    return " ".join(x.strip() for x in phrases if x and x.strip())
