# -*- coding: utf-8 -*-
"""La table dessinée : les plis, l'étui, les cartons d'enchères, les mains, le mort.
Les noms de la page (état, fonctions de tous les modules de l'interface) sont dans F (interface.commun) :
fenetre.construire les y range à chaque ouverture de la page."""
from interface.commun import *  # noqa: F401,F403 — les outils communs et F


def rangees_plis(p, places, garder):
    """Les plis gardés : une seule rangée par camp (l'utilisateur, 2026-11-11), la vôtre en bas, et celle d'un
    adversaire (le premier retenu par garder(x) : à gauche, sinon à droite ou en face ; jamais le mort), chacune avec
    son nombre de levées. Votre partenaire et le second adversaire n'en montrent pas."""
    vus, h = set(), ""
    for x, ou in sorted(zip(places, ("haut", "gauche", "droite", "bas")),
                        key=lambda xo: ("bas", "gauche", "droite", "haut").index(xo[1])):
        if not garder(x) or p.camp(x) in vus: continue
        h += F.plis_gardes(p, x, ou); vus.add(p.camp(x))
    return h


def plis_gardes(p, x, ou, compte=True):
    """Les cartes du joueur x retournées devant lui sur la table, près de son bord, dans l'ordre, chacune en partie sur
    la précédente, comme en duplicate : vers son partenaire si son camp a gagné le pli, en travers sinon."""
    plis = p.plis
    if plis and F.jeu.get("pli_vu") is plis[-1]: plis = plis[:-1]   # le pli encore sur la table n'est pas encore gardé ni compté
    joues = len(plis)
    if getattr(p, "reclame", False) and joues < 13:        # les levées réclamées, posées au camp qui les a prises (2026-12-28)
        a_eux = p.pos.gagnes > sum(p.camp(g) for _, g in plis)
        plis = plis + [(None, p.decl if a_eux else carte.LHO[p.decl])] * (13 - joues)
    gagne = lambda g: p.camp(g) == p.camp(x)
    if not any(gagne(g) for _, g in plis): return ""   # pas de « 0 » : la rangée d'un camp vient avec sa première levée (2026-11-13)
    cote = ou in ("gauche", "droite")
    forme = lambda g: ("couche" if gagne(g) else "") if cote else ("" if gagne(g) else "couche")
    ici = {"bas": "bottom:12px;left:50%;transform:translateX(-50%)", "haut": "top:20px;left:50%;transform:translateX(-50%)",
           "gauche": "left:12px;top:50%;transform:translateY(-50%)", "droite": "right:12px;top:50%;transform:translateY(-50%)"}[ou]
    return (f"<div class='plis-gardes{' colonne' if cote else ''}{'' if ou == 'bas' else ' adverse'}' style='position:absolute;{ici}' "
            f"title='Vert, vers le partenaire : pli gagné ; gris, en travers : pli perdu'>"
            + "".join(f"<div class='dos {forme(g)}{' gagne' if gagne(g) else ''}"
                      + ("' title='Voir le dernier pli' onclick=\"emitEvent('dernier_pli')\"" if k == joues - 1 else "'")
                      + "></div>" for k, (_, g) in enumerate(plis))   # gagné : vert ; la dernière : voir le dernier pli
            + (F.compte_html(sum(gagne(g) for _, g in plis), ou, F.roule_depuis(p.camp(x))) if compte else "")
            + "</div>")      # au bout de chaque rangée : les levées de ce camp (l'utilisateur, 2026-11-11 : aussi pour la défense)


def roule_depuis(camp):
    """Depuis combien de secondes le compte de ce camp roule (None : il ne roule pas) : un autre rafraîchissement
    pendant ce temps reprend l'animation où elle en est, sans la recommencer."""
    m = F.jeu.get("compte_monte")
    if not m or m[0] != camp: return None
    e = time.monotonic() - m[1]
    return e if e < .45 else None


def compte_html(n, ou, roule=None):
    """Le cercle des levées d'un camp ; roule (secondes écoulées) : il vient d'en gagner une, le nombre monte de n-1 à n."""
    r = roule is not None and n
    cls = "compte-plis" + ("" if ou == "bas" else " autre") + (" roule" if r else "")
    txt = (f"<span class='pile' style='animation-delay:-{roule:.2f}s'><span>{n - 1}</span><span>{n}</span></span>"
           if r else str(n))
    return f"<div class='{cls}' title='Les levées de ce camp'>{txt}</div>"


def carte_posee(c, r, ou=None, ecoule=None, premiere=False, bulle="", cote="", etiquette=""):
    """Une carte jouée, comme dans les mains ; ou : le côté d'où elle glisse quand elle vient d'être posée. premiere :
    la carte qui a commencé le pli, bordée de noir ; bulle : ce qu'en pensait le joueur, au survol (Revoir)."""
    anim = f" arrive-{ou}" if ou else ""
    if F.jeu.get("ramasse"): anim = f" vers-{F.jeu['ramasse']}"          # le pli ramassé, vers les plis gardés du gagnant
    elif F.jeu.get("gagnante") == (c, r): anim += " gagnante"           # la carte qui gagne le pli
    retard = f";animation-delay:-{ecoule:.2f}s" if ou else ""
    h = (f"<div data-c='{c}{r}' class='carte{' r' if c in '♥♦' else ''}{f' premiere p-{cote}' if premiere and cote else ''}{anim}' "
         f"style='margin:0{retard}'>{F.face(r)}<br/><span class='enseigne'>{c}</span></div>")
    if etiquette:                                   # le signal du robot, du côté extérieur de la croix (option voir_signaux)
        h += f"<span class='etiquette-signal e-{cote or 'bas'}'>{etiquette}</span>"
        if not bulle: h = f"<div style='position:relative'>{h}</div>"
    return f"<div class='carte-sens'>{h}<span class='bulle'>{bulle}</span></div>" if bulle else h


def pli_cartes(p, places, posees, derniere=None, ecoule=0, mort=None, bulles=None, etiquettes=None):
    """Les cartes du pli, chacune sur la table juste devant le joueur qui l'a posée, comme les cartons des enchères ;
    celle du mort aussi (mort : son siège, quand il est étalé sur la table : la croix évite ses cartes)."""
    haut, gauche, droite, bas = places
    cote = {haut: "haut", gauche: "gauche", droite: "droite", bas: "bas"}
    h = ""
    premier = next(iter(posees), None)              # posees suit l'ordre du pli : la première carte l'a commencé
    # les quatre cartes en croix serrée, au centre de la place libre (l'utilisateur, 2026-11-13 : alignées et près du
    # centre, pour les voir d'un coup d'œil), celle du mort aussi : le mort étalé en haut (en bas) prend le haut (le bas)
    # de la table, la croix descend (monte) ; sur un côté, elle s'en écarte de la moitié de la largeur ajoutée
    mort_ou = cote.get(mort)
    cx = {"gauche": f"calc(50% + {(LARGEUR_TABLE_LARGE_PX - COTE_TABLE_PX) // 2}px)",
          "droite": f"calc(50% - {(LARGEUR_TABLE_LARGE_PX - COTE_TABLE_PX) // 2}px)"}.get(mort_ou, "50%")
    cy = "50%"
    if mort_ou in ("haut", "bas"):                  # à mi-chemin entre le bas de la plus longue colonne du mort (au début de la
        longue = max(len(c.replace("-", "")) for c in p.d["mains"][mort].split())   # donne : la croix ne bouge pas quand le
        bas_mort = F.HAUT_NOM_MORT + F.CARTE_H + (longue - 1) * F.PAS_COLONNE              # mort se vide) et vos plis gardés
        milieu = (bas_mort + F.HAUTEUR_TABLE_HAUTE - F.BORD_PLIS) / 2                    # (l'utilisateur, 2026-11-13)
        cy = f"{milieu:.0f}px" if mort_ou == "haut" else f"{F.HAUTEUR_TABLE_HAUTE - milieu:.0f}px"
    ici_ = {"haut": f"left:{cx};top:calc({cy} - {F.CROIX_DY}px)", "bas": f"left:{cx};top:calc({cy} + {F.CROIX_DY}px)",
            "gauche": f"left:calc({cx} - {F.CROIX_DX}px);top:{cy}", "droite": f"left:calc({cx} + {F.CROIX_DX}px);top:{cy}"}
    for x, (c, r) in posees.items():
        vient = cote[x] if x == derniere else None
        ici = ici_[cote[x]] + ";transform:translate(-50%,-50%)"
        h += (f"<div style='position:absolute;{ici};z-index:3'>"
              f"{F.carte_posee(c, r, vient, ecoule, premiere=x == premier, bulle=(bulles or {}).get(x, ''), cote=cote[x], etiquette=(etiquettes or {}).get(x, ''))}</div>")
    return h


def pli_en_cours(p):
    """(posées {siège: (couleur, rang)}, le siège de la carte qui vient d'arriver ou None, depuis combien de temps)."""
    pli = F.jeu["pli_vu"][0] if F.jeu["pli_vu"] else p.pos.pli
    posees = {s: (c, r.translate(carte.FR)) for s, c, r in pli}
    n = len(p.pos.jouees)                          # une carte vient d'être posée : elle glisse depuis le bord du joueur
    if n > F.jeu.get("cartes_vues", 0): F.jeu["carte_arrive"] = (n, time.monotonic())
    F.jeu["cartes_vues"] = n
    n_, t_ = F.jeu.get("carte_arrive") or (0, 0)
    ecoule = time.monotonic() - t_
    return posees, (pli[-1][0] if pli and n_ == n and ecoule < .5 else None), ecoule


def pli_html(p, places, mort=None):
    """Le pli en cours, chaque carte devant le joueur qui l'a posée, et les plis gardés."""
    posees, derniere, ecoule = F.pli_en_cours(p)
    etiquettes, bulles = {}, {}
    if voir_signaux():                               # les signaux des robots (option de l'onglet Jouer)
        for x, (e, t) in carte.signaux_vus(p.pensees, posees).items():
            etiquettes[x] = e; bulles[x] = f"<b>{SIEGE[x]}</b> : {rouge(t)}"
    return (f"<div style='position:absolute;inset:0;pointer-events:none'>"
            f"{F.pli_cartes(p, places, posees, derniere, ecoule, mort, bulles=bulles, etiquettes=etiquettes)}"
            + F.rangees_plis(p, places, lambda x: x == places[3] or (p.camp(x) != p.camp(places[3]) and x != p.mort()))
            + "</div>")   # les vôtres, ceux des adversaires (pas du mort : il est étalé)


def etui(d, places, petit=False, pale=False):
    """L'étui de la donne au centre (dessin.etui) ; le joueur qui réfléchit clignote."""
    return dessin.etui(d, places, petit, pale, pense=F.jeu.get("pense"))


def tapis_encheres(d, places, vues=None, alertees=()):
    """Les enchères posées devant chaque joueur (dessin.tapis_encheres), avec l'état de la page : le carton qui vient
    d'être posé glisse, le Stop et l'Alerte posés devant leur joueur. vues, alertees : les enchères à montrer, les rangs des alertées (Revoir) ;
    sinon celles de la donne jouée."""
    demo_ = vues is not None
    if vues is None: vues = F.jeu["seq"][:F.jeu["affiche"]]
    if len(vues) > F.jeu.get("vus", 0): F.jeu["arrive"] = (len(vues), time.monotonic())   # un carton vient d'être posé
    F.jeu["vus"] = len(vues)
    n_, t_ = F.jeu.get("arrive") or (0, 0)
    ecoule = time.monotonic() - t_                       # la table se redessine souvent : le glissement reprend où il en était
    nouveau = n_ == len(vues) and ecoule < .5
    stop, alertes = None, set()
    if not demo_:
        if F.jeu.get("stop"): stop = F.jeu["siege"]
        if F.jeu.get("alerte"): alertes.add(F.jeu["siege"])
        vu = F.jeu.get("affiche", len(F.jeu.get("seq") or [])) - 1
        ex = F.jeu.get("ex") or []
        if vu >= 0 and vu in set(F.jeu.get("alertes") or []) and vu < len(ex) and PART_[ex[vu][0]] != F.jeu["siege"]:
            alertes.add(PART_[ex[vu][0]])                # le robot partenaire de l'enchère conventionnelle l'alerte
    # Jouer : l'étui sur la table jusqu'à votre première enchère, puis les places, écrites comme sur l'étui, disent le
    # donneur et la vulnérabilité (l'utilisateur, 2026-11-29, comme sur le site) ; Revoir le garde
    i0 = "NESO".index(d["donneur"])
    etui_ = demo_ or not any("NESO"[(i0 + k) % 4] == F.jeu.get("siege") for k in range(len(vues)))
    # ce que montre chaque enchère, au survol de son carton : la grille n'est plus là pendant les enchères (2026-12-27)
    # l'enchère conventionnelle de votre partenaire, c'est à vous de l'alerter : rien ne le dit avant que vous l'ayez fait
    al_ = set(F.jeu.get("alertes") or []) if not demo_ else set(alertees)
    if not demo_ and not F.jeu.get("alerte"):
        al_ -= {k for k in al_ if k + 2 >= len(vues) and "NESO"[(i0 + k) % 4] == PART_[F.jeu["siege"]]}
    sens = {} if demo_ else {k: ("Alerte — " if k in al_ else "") + f"{SIEGE[x]} {vues[k]} : {t_}"
                             for k, (x, t_, _al) in F.sens_jouer(len(vues)).items() if t_}
    return dessin.tapis_encheres(d, places, vues, (nouveau, ecoule), stop, alertes, pense=F.jeu.get("pense"), avec_etui=etui_,
                                 centrer=True, droites=True, sens=sens, alertees=al_)   # chaque rangée centrée devant son joueur ; le haut et le bas à
                                                               # l'endroit, de gauche à droite (l'utilisateur, 2026-11-30)


def carte_el(coul, r, jouables, sur_clic):
    rouge_ = " r" if coul in "♥♦" else ""
    ok = jouables is not None and (coul, r) in jouables
    m = F.marques_dm.get((coul, r))
    badge = f"<span class='dm {'mieux' if m[1] else 'moins'}'>{m[0]}</span>" if m else ""
    tremble = " secoue" if F.jeu.get("secoue") == (coul, r) else ""
    el = ui.html(f"<div data-c='{coul}{r}' class='carte{rouge_}{' jouable' if ok else ' terne' if jouables is not None else ''}{tremble}'>{F.face(r)}<br/><span class='enseigne'>{coul}</span>{badge}</div>",
                 sanitize=False)
    if ok: el.on("click", lambda x=(coul, r): sur_clic(x))


DUREE_POSE = 1.7                     # secondes : les quatre couleurs du mort posées l'une après l'autre (mort_pose)


def mort_pose(cartes):
    """Le mort vient-il de s'étaler ? Le retard de ses couleurs en secondes (négatif : la table redessinée reprend où elle
    en était), ou None. Comme sur le site, l'atout d'abord (l'utilisateur, 2026-12-28) ; seulement au passage de « pas encore de mort » à
    « ses treize cartes » (table le note), jamais en arrivant au milieu d'une donne."""
    n, _ = F.jeu.get("mort_vu") or (None, False)
    total = sum(map(len, cartes.values()))
    if F.jeu.get("mort_avant") == (n, False) and total == 13:   # après le demi-tour de la table, s'il n'est pas fini
        F.jeu["mort_pose"] = max(time.monotonic(), F.jeu.get("tourne", -99) + F.TOURNE)
    F.jeu["mort_vu"] = (n, True); F.jeu["mort_avant"] = None
    e = time.monotonic() - F.jeu.get("mort_pose", -99)
    return -e if e < DUREE_POSE and total >= 12 else None


def reste_pose():
    """Combien de secondes le mort met encore à s'étaler : la carte suivante l'attend."""
    return max(0, F.jeu.get("mort_pose", -99) + DUREE_POSE - time.monotonic())


def mort_etale(cartes, jouables, sur_clic, atout, cote="haut", posee="", a_vous=False):
    """Le mort étalé comme à la table : une colonne par couleur, la plus forte carte en haut, l'atout à gauche
    (à la droite du mort), puis les couleurs en alternant noir et rouge (dessin.ordre_mort). Sur un côté (cote « gauche » ou « droite »),
    une ligne par couleur, la plus forte carte vers le mort, l'atout toujours à sa droite. posee : la carte que le
    mort vient de jouer, juste à côté de ses cartes, du côté du centre ; a_vous : c'est à vous de jouer du mort (souligné)."""
    posee = ""                                     # sa carte jouée est dans le pli en croix (pli_cartes, 2026-11-13)
    depart = F.mort_pose(cartes)
    pose = f" pose pose-{cote}" if depart is not None else ""
    retard = lambda coul: f"animation-delay:{depart + .2 + .35 * dessin.ordre_mort(atout).index(coul):.2f}s" if pose else ""
    ordre = dessin.ordre_mort(atout)
    if cote in ("gauche", "droite"):
        if cote == "gauche": ordre = ordre[::-1]          # le mort à gauche regarde vers la droite : sa droite est en bas
        with ui.row().classes("no-wrap items-center gap-3"):
            if cote == "droite" and posee: ui.html(posee, sanitize=False)
            with ui.column().classes("gap-1 mort-table mort-cote " + ("items-start" if cote == "gauche" else "items-end")
                                     + " a-vous" * a_vous + pose):
                for coul in ordre:
                    style, serre = F.serrer(len(cartes.get(coul, "")))   # une longue couleur se serre, comme dans une main
                    with ui.row().classes("no-wrap gap-0 ligne-mort" + serre).style(style + ";" + retard(coul)):
                        rangs = list(cartes.get(coul, "")) or [None]
                        if cote == "droite": rangs = rangs[::-1]    # à droite, la plus forte contre le bord
                        for r in rangs:
                            if r is None: ui.html(f"<div class='carte vide'><span class='rang-vide'>A</span><br/><span class='enseigne'>{coul}</span></div>", sanitize=False)
                            else: F.carte_el(coul, r, jouables, sur_clic)
            if cote == "gauche" and posee: ui.html(posee, sanitize=False)
        return
    with ui.column().classes("items-center gap-3"):
        if cote == "bas" and posee: ui.html(posee, sanitize=False)   # le mort en bas (la démonstration) : sa carte vers le centre
        with ui.row().classes("no-wrap items-start gap-3 mort-table" + " a-vous" * a_vous + pose):
            for coul in ordre:
                with ui.column().classes("gap-0 colonne-mort").style(retard(coul)):
                    if not cartes.get(coul):
                        ui.html(f"<div class='carte vide'><span class='rang-vide'>A</span><br/><span class='enseigne'>{coul}</span></div>", sanitize=False)
                    for r in cartes.get(coul, ""):
                        F.carte_el(coul, r, jouables, sur_clic)
        if posee and cote != "bas": ui.html(posee, sanitize=False)


serrer = dessin.serrer               # une ligne d'une main sur le côté (dessin.py)
largeur_main = dessin.largeur_main   # la largeur d'une main en ligne (dessin.py)


def eventail(cartes, jouables=None, sur_clic=None, colonnes=False, grande=False, a_vous=False, cote="", depart=None):
    """Une main en cartes : {couleur: rangs français du plus fort au plus faible}. En ligne, un petit espace entre les
    couleurs ; en colonnes (une main sur le côté), une couleur par ligne. jouables : les cartes cliquables ;
    grande : votre main, plus grande, qui luit quand c'est à vous.
    Place fixe (l'utilisateur, 2026-11-13 : rien ne doit bouger pendant qu'on joue) : sur un côté, chaque ligne a la
    largeur de six cartes, alignée à gauche ; en haut ou en bas, la main garde la
    largeur de sa main au début de la donne (depart), et ses cartes restent centrées
    quand on les joue (l'utilisateur, 2026-12-28 ; avant, elles se resserraient depuis la gauche)."""
    cls = " main-grande" * grande + " a-vous" * (grande and a_vous)
    contre = ""                     # alignées à gauche aussi pour le joueur de gauche : plus lisible (l'utilisateur, 2026-11-13)
    with (ui.column().classes("gap-1") if colonnes else
          ui.row().classes("no-wrap items-end gap-0 eventail" + cls).style(f"min-width:{F.largeur_main(depart or cartes, grande)}px")):
        for coul in F.ORDRE_MAIN:
            rangs = cartes.get(coul, "")
            if colonnes and not rangs:
                with ui.row().classes("no-wrap gap-0").style(f"width:{LARGEUR_LIGNE}px;{contre}"):
                    ui.html(f"<div class='carte vide'><span class='rang-vide'>A</span><br/><span class='enseigne'>{coul}</span></div>", sanitize=False)
                continue
            if not rangs: continue                         # une chicane en ligne : rien, pas même une marge
            style, serre = F.serrer(len(rangs)) if colonnes else ("", "")
            with ui.row().classes("no-wrap gap-0 groupe" + (" colonne" if colonnes else "") + serre) \
                    .style((f"width:{LARGEUR_LIGNE}px;{contre}{style}") if colonnes else ""):
                for r in rangs: F.carte_el(coul, r, jouables, sur_clic)


def dos(ou, n):
    """Une main cachée (dessin.dos_html)."""
    if n <= 0: return
    ui.html(dessin.dos_html(ou, n), sanitize=False)


def table(d, places, contenu, centre=None, sur_table=(), tour=None, ouvert=True, clic=None, clic_partout=False):
    """La table, une grande surface vert clair : l'étui, les cartons, le pli et le mort posé dessus ; les mains des
    joueurs autour. contenu(siège, position) dessine une place ; sur_table : les positions posées sur la table (le mort) ;
    tour : le siège qui doit enchérir ou jouer. ouvert : des mains visibles sur les côtés (Revoir, les mains
    montrées) : les côtés ont la place de quatre cartes, sinon de deux (les mains cachées de Jouer). clic : un clic sur le
    tapis lui-même, hors des cartes qu'on joue (Revoir : un pas en avant ; Jouer : ramasser le pli fini).
    Le dessin est une boîte de taille fixe (CSS : .cadre-table, en largeurs de carte et en --sp-*) que le CSS met à
    l'échelle de la place disponible : sa taille ne dépend jamais des cartes qui restent (la table tremblait en fin de
    donne quand un script la mesurait ; l'utilisateur, 2026-11-16 : la mise en page au CSS seul)."""
    F.jeu["mort_avant"] = F.jeu.get("mort_vu"); F.jeu["mort_vu"] = (d["n"], False)   # le mort s'étale-t-il ? (mort_pose)
    haut, gauche, droite, bas = places
    large = "gauche" in sur_table or "droite" in sur_table          # le mort sur un côté : la table en 16:9
    haute = "haut" in sur_table or "bas" in sur_table               # le mort en haut ou en bas : la table plus haute que large
    forme = ("width:var(--table-large);height:var(--table-cote);" if large else
             "width:var(--table-cote);height:calc(var(--table-cote) + var(--haut-mort));" if haute else
             "width:var(--table-cote);height:var(--table-cote);")
    with ui.element("div").classes("w-full zone-table" + (" ouverte" if ouvert else "")), \
            ui.element("div").classes("cadre-table"), \
            ui.element("div").classes("ajuste").props(f'data-donne="{d["n"]}-{bas}"'):   # JS_GLISSE : la donne
        ecoule = time.monotonic() - F.jeu.get("tourne", -99)   # la table qui tourne : le demi-tour reprend où il en était
        tourne = f"animation:tourne {F.TOURNE}s ease-in-out;animation-delay:-{ecoule:.2f}s" if ecoule < F.TOURNE else ""
        noms = F.jeu.get("noms") or {}
        v = d["vul"]; vul = lambda x: v == "Tous" or v == ("N-S" if x in "NS" else "E-O")
        bande = lambda x: (vul(x), x == d["donneur"])   # les places écrites comme sur l'étui (l'utilisateur, 2026-11-29)
        def emplacement(x, ou):                      # la place d'une main, gardée même vide (.emplacement) : les noms et
            with ui.element("div").classes("emplacement " + ou):   # la table ne bougent pas quand les cartes s'en vont
                contenu(x, ou)
        def place(x, ou):                            # sa place (NORD…) et son nom (s'il est connu), discrets, près de sa main
            nom_x = noms.get(x, "")
            # à qui le tour : son nom et ses cartes luisent en jaune, vous comme les robots (l'utilisateur, 2026-11-11 :
            # ni triangle, ni soulignement, ni gras)
            etat = " a-jouer" if tour == x else ""; qui = ""   # à qui le tour : sa place (NORD…) sur fond jaune (2026-11-14)
            if ou in ("haut", "bas"):                 # sa main, ou le mort étalé, seule : son nom est sur le bord (nom_bord)
                with ui.column().classes("items-center" + (" w-full" if ou in sur_table else "") + qui):
                    if ou in sur_table: contenu(x, ou)
                    else: emplacement(x, ou)
            elif ou in sur_table:                    # le mort étalé sur un côté de la table : son nom hors du tapis, dans
                with ui.column().classes("items-start gap-1" + qui):   # la marge de ce côté (nom_mort, 2026-11-13)
                    contenu(x, ou)
            else:                                    # au-dessus de la main, aligné à gauche sur ses cartes ; la main seule
                with ui.element("div").classes("main-cote" + qui):   # centrée sur le milieu de la table, le nom posé
                    ui.html(nom_html(nom_x, deux_lignes=True, etat=etat, siege=x, bande=bande(x), lettre=True), sanitize=False).classes("nom-cote")   # juste
                    emplacement(x, ou)                                  # au-dessus (l'utilisateur, 2026-11-17)
        with ui.element("div").classes("grille-table" + ("" if sur_table else " encheres")).style(tourne):   # trois colonnes : la table au milieu, les côtés égaux
            def nom_bord(x, ou):                     # en haut : à cheval sur le bord de la table, comme un chevalet ; en bas : sous la main,
                h = nom_html(noms.get(x, ""), siege=x, une_ligne=True, etat=(" a-jouer" if tour == x else "") + (" nomme" if noms.get(x) else ""),
                             bande=bande(x), lettre=True)   # sans prendre de hauteur aux cartes (l'utilisateur, 2026-12-28)
                ui.html(h, sanitize=False).classes("nom-bord " + ou + (" mort" if ou in sur_table else ""))
            with ui.column().classes("items-center rang-haut"):
                if "haut" not in sur_table: place(haut, "haut")
            with ui.column().classes("items-end"):
                if "gauche" not in sur_table: place(gauche, "gauche")
                else: ui.html(nom_html(noms.get(gauche, ""), deux_lignes=True, droite=True, siege=gauche, bande=bande(gauche), lettre=True,
                                       etat=" a-jouer" if tour == gauche else ""), sanitize=False)
            with ui.column().classes("items-center gap-4 tapis").style(       # la table, carrée comme une vraie, à la taille de la fenêtre
                    f"{forme}background:var(--bc-table);border:1px solid var(--bc-feutre-800);border-radius:var(--table-r);padding:var(--sp-3);"   # le feutre vert billard (2026-11-30)
                    "justify-content:space-between;position:relative;box-sizing:border-box"
                    + (";cursor:pointer" if clic else "")) as tapis_:
                if clic: tapis_.on("click" if clic_partout else "click.self", lambda: clic())   # le tapis seul : jamais une carte
                # qu'on joue ; clic_partout : n'importe où sur la table, l'étui compris (« commencer les enchères »)
                nom_bord(haut, "haut"); nom_bord(bas, "bas")
                if "haut" in sur_table: place(haut, "haut")
                for ou, x in (("gauche", gauche), ("droite", droite)):   # le mort d'un côté : sur la table, contre son bord
                    if ou in sur_table:
                        with ui.element("div").style(f"position:absolute;{'left' if ou == 'gauche' else 'right'}:var(--sp-3);"
                                                     "top:50%;transform:translateY(-50%);z-index:2"):
                            place(x, ou)
                if centre: centre()
                # plus de triangle sur le bord de la table : seules vos cartes luisent quand c'est à vous (.a-vous)
                if "bas" in sur_table: place(bas, "bas")
            with ui.column().classes("items-start"):
                if "droite" not in sur_table: place(droite, "droite")
                else: ui.html(nom_html(noms.get(droite, ""), deux_lignes=True, siege=droite, bande=bande(droite), lettre=True,
                                       etat=" a-jouer" if tour == droite else ""), sanitize=False)
            with ui.column().classes("items-center rang-bas" + ("" if "bas" in sur_table else " en-retrait")):
                if "bas" not in sur_table: place(bas, "bas")             # votre main, un peu en retrait de la table


NOMS = ("rangees_plis", "plis_gardes", "roule_depuis", "compte_html", "carte_posee", "pli_cartes", "pli_en_cours", "pli_html", "etui", "tapis_encheres", "carte_el", "mort_pose", "reste_pose", "mort_etale", "serrer", "largeur_main", "eventail", "dos", "table",)   # rangés dans F par fenetre.construire
