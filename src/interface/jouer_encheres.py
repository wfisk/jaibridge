# -*- coding: utf-8 -*-
"""Jouer : la donne en cours, les enchères, la boîte à enchères, le magnétophone.
Les noms de la page (état, fonctions de tous les modules de l'interface) sont dans F (interface.commun) :
fenetre.construire les y range à chaque ouverture de la page."""
from interface.commun import *  # noqa: F401,F403 — les outils communs et F


def siege_de(d, k):
    return jouer.ROT[(jouer.ROT.index(d["donneur"]) + k) % 4]


def jeu_depart(c, d, siege=None, reprendre=True):
    """Ouvre la donne d : là où vous l'aviez laissée (enchères, cartes jouées : jouer.en_cours), sinon au début."""
    x = jouer.en_cours(base_seance(c), d["n"]) if reprendre else None
    if x:
        try:
            return F.jeu_reprendre(c, d, x)
        except Exception:
            pass                                       # un état illisible : la donne repart du début
    if not siege and place_jouer() == "joueur":        # comme un joueur de la séance : sa place à cette donne
        pj = moi.place_du_joueur(lire_seance(c), d, joueur_jouer())
        siege = pj["siege"] if pj else None
    siege = siege or jouer.siege_choisi(place_jouer(), d, lire_analyses(c))   # l'option choisie dans Options
    if (F.jeu.get("futur") or {}).get("cle") != [c, d["n"]]: F.jeu["futur"] = None   # la suite gardée d'une autre donne
    seq, ex, ind, al = jouer.avancer_alertes(d, [], siege)
    F.jeu.update(cle=(c, d["n"]), siege=siege, seq=seq, ex=ex, indice=ind, alertes=al, voir_indice=False, garde=False, d=d,
               affiche=0, vus=0, revele=False, pense=None, partie=None, pli_vu=None, revoir=None, partie_de=None, msg="", garde_jeu=False, sans_jouer=False,
               attend=True, depart_auto=None)          # les enchères partent quand vous appuyez sur « Commencer » (magneto) ;
    # depart_auto oublié : des enchères refaites de la même longueur ne lançaient plus le jeu de la carte (2026-12-07)
    F.jeu_garder()


def jeu_commencer():
    """« Commencer » : les enchères du programme apparaissent une à une jusqu'à votre tour."""
    if not F.jeu.get("attend"): return
    F.jeu["attend"] = False; F.jeu_garder(); F.vue_jouer.refresh()   # gardé : en revenant, la donne est commencée
    background_tasks.create(F.reveler())


PAUSE_BOUTON = 1.0                   # secondes : après un premier ⏮ ou ⏩ (deux temps), le bouton se repose


def a_joue(d, p):
    """Avez-vous déjà posé une carte (la vôtre, ou celle du mort que vous tenez) ? Celles des robots ne comptent pas."""
    q = carte.Partie(d, p.contrat, p.decl, F.jeu["seq"], humain=F.jeu["siege"])
    cartes = [(cc, r) for pli, _ in p.plis for _x, cc, r in pli] + [(cc, r) for _x, cc, r in p.pos.pli]
    for x in cartes[len(q.pos.jouees):]:
        if q.au_joueur(): return True
        q.poser(x)
    return False


def jeu_au_debut(c, d):
    """⏮ : pendant le jeu de la carte, d'abord le début du jeu de la carte (les enchères restent) ; une seconde fois,
    ou pendant les enchères, la donne au début, avant les enchères (elles repartent avec ▶). Remplace « Reprendre le
    jeu de la carte » (l'utilisateur, 2026-11-11). Le début du jeu : vous n'avez encore rien joué, même si les robots ont
    joué après l'entame (il fallait reculer d'un pas entre les deux ⏮ : l'utilisateur, 2026-12-28)."""
    F.futur_noter(); F.jeu["rapide"] = None
    p = F.jeu.get("partie")
    if p and F.a_joue(d, p):
        F.jeu["debut_a"] = time.monotonic(); F.carte_demarrer(d); return
    F.jeu_depart(c, d, F.jeu["siege"], reprendre=False); F.vue_jouer.refresh()


def jeu_reculer(c, d):
    """◀ : votre dernière enchère ou votre dernière carte reprise, avec ce que le programme a joué après elle. Au
    début du jeu de la carte : la fin des enchères ; avant votre première enchère : le début de la donne."""
    p, s = F.jeu["partie"], F.jeu["siege"]
    if F.jeu.get("pense") or F.jeu.get("pli_vu") or F.jeu["affiche"] < len(F.jeu["seq"]): return   # le programme réfléchit
    F.futur_noter()
    if p:
        cartes = [(cc, r) for pli, _ in p.plis for _x, cc, r in pli] + [(cc, r) for _x, cc, r in p.pos.pli]
        q = carte.Partie(d, p.contrat, p.decl, F.jeu["seq"], humain=s)
        debut = len(q.pos.jouees)                   # l'entame du programme, déjà posée
        miennes = []
        for k, x in enumerate(cartes[debut:], debut):
            if q.au_joueur(): miennes.append(k)
            q.poser(x)
        garde = cartes[:miennes[-1]] if miennes else []
        F.jeu_reprendre(c, d, dict(siege=s, seq=list(F.jeu["seq"]), cartes=[cc + r for cc, r in garde],
                                 pensees=[z for z in p.pensees if z.get("n", 0) < len(garde)]))
        F.jeu["garde_jeu"] = False
        if not F.jeu.get("partie"): F.jeu["depart_auto"] = (c, d["n"], len(F.jeu["seq"]))   # revenu aux enchères : pas de départ seul
    else:
        ks = [k for k in range(len(F.jeu["seq"])) if F.siege_de(d, k) == s]
        if not ks: F.jeu_au_debut(c, d); return
        seq, ex, ind, al = jouer.avancer_alertes(d, F.jeu["seq"][:ks[-1]], s)
        F.jeu.update(seq=seq, ex=ex, indice=ind, alertes=al, voir_indice=False, tout_voir=False, affiche=len(seq), garde=False,
                   sans_jouer=False, attend=False, note="", depart_auto=None)   # votre enchère reprise : le jeu repartira
    F.jeu_garder(); F.vue_jouer.refresh()


def boutons_pas(debut, recul, avance=None, ok_debut=True, ok_recul=True, ok_avance=True, aide_recul="Un pas en arrière (←)",
                aide_avance="Un pas en avant (→)", lire=None, fin=None, ok_lire=True, en_lecture=False, aide_lire="",
                aide_fin="", arret=None, aide_debut="Au début", rapide=False):
    """Les mêmes boutons dans Jouer et Revoir : ⏮ au début, ‹ un pas en arrière, › un pas en avant (une carte,
    une enchère). avance None : pas de ›. Quatre, comme un magnétoscope, dans Jouer et, depuis le 2026-12-27, dans Revoir
    (demo_lire ; votre partie rejouée en garde trois) (l'utilisateur, 2026-12-08 : « only four buttons… rewind,
    step back, play and step forward ») : ⏮ ‹ ▶ › ; ▶ lit tout seul et devient ⏸, et pendant la lecture › devient ⏩,
    qui va directement où vous en étiez, ou à la fin de la donne dans Revoir (« to fast forward click play and then fast forward »).
    arret (Revoir) : (un arrêt est ici, le geste, ce que dit la bulle, possible) : le petit drapeau au bout de la bande."""
    with ui.row().classes("w-full gap-0 no-wrap magneto"):   # une bande de la largeur de la barre, comme sur le site (2026-12-27)
        def bouton(nom, geste, dit, ok=True):
            with ui.button(on_click=geste).props(f'outline aria-label="{dit}"') as b_:
                ui.html(picto(nom), sanitize=False).classes("flex")
            b_.tooltip(dit).set_enabled(ok); return b_
        def bouton_repos(nom, geste, dit, ok, quand):    # ⏮ et ⏩ vont en deux temps : entre les deux, une seconde de repos,
            repos = PAUSE_BOUTON - (time.monotonic() - F.jeu.get(quand, -99))   # qu'un double clic n'aille pas d'un coup au bout
            b_ = bouton(nom, geste, dit, ok and repos <= 0)                     # (l'utilisateur, 2026-12-28)
            async def rendre():                          # pas de ui.timer : la barre peut être redessinée avant la fin
                await asyncio.sleep(repos)
                if not b_.is_deleted: b_.set_enabled(True)
            if ok and repos > 0: background_tasks.create(rendre())
        bouton_repos("debut", debut, aide_debut, ok_debut, "debut_a")
        bouton("arriere", recul, aide_recul, ok_recul)
        if lire is not None:                           # ▶ lit tout seul, ⏸ l'arrête
            bouton("pause" if en_lecture else "lecture", lire, "Arrêter" if en_lecture else aide_lire, ok_lire or en_lecture)
        if lire is not None and (en_lecture or rapide) and fin is not None:   # pendant la lecture, et après un premier ⏩
            bouton_repos("fin", fin, aide_fin, True, "fin_a")
        elif avance is not None:
            bouton("avant", avance, aide_avance, ok_avance)
        if arret is not None:                          # un drapeau discret : utile en préparant, il ne gêne pas en classe
            ici, geste, dit, ok = arret                # (l'utilisateur, 2026-12-28)
            with ui.button(icon="flag" if ici else "outlined_flag", on_click=geste).props(f'outline aria-label="{dit}"') as b_:
                b_.tooltip(dit)
            b_.classes("drapeau" + (" pose" if ici else "")).set_enabled(ok)


def magneto(c, d):
    """En haut de la barre de droite : ⏮ au début de la donne, ‹ reprendre votre dernière enchère ou carte ; une donne
    qui attend se commence d'un clic sur la table (elles ne partent pas toutes seules : l'utilisateur, 2026-11-11 ;
    plus de bouton depuis le 2026-11-30)."""
    p = F.jeu["partie"]
    occupe = bool(F.jeu.get("pense") or F.jeu.get("pli_vu") or F.jeu["affiche"] < len(F.jeu["seq"]))
    rien = F.jeu.get("attend") and not p
    lecture = bool(F.jeu.get("lecture"))
    suite = F.futur_reste() and not occupe and not lecture   # où vous en étiez, plus loin : › ▶ ⏩ y mènent (2026-12-07)
    if rien:                                       # une donne neuve : un seul bouton, comme sur le site ; un clic sur la table fait
        ui.button("Commencer", icon="play_arrow", on_click=F.jeu_commencer).props("unelevated no-caps") \
            .classes("w-full text-base")   # de même, et la touche → (l'utilisateur, 2026-12-27) ; actif même quand un robot parle le premier
        return
    # au tout début, › commence les enchères (l'utilisateur, 2026-12-08 : « step forward should be active to start the bidding »)
    F.boutons_pas(lambda: F.jeu_au_debut(c, d), lambda: F.jeu_reculer(c, d), avance=lambda: F.jeu_un_pas(c, d),
                ok_debut=not rien and not occupe and not lecture,
                aide_debut="Au début du jeu de la carte" if p and F.a_joue(d, p) else "Au début des enchères", ok_recul=not rien and not occupe and not lecture,
                aide_recul="Reprendre votre dernière enchère ou votre dernière carte",
                ok_avance=suite or (rien and not occupe),
                aide_avance="Commencer les enchères (→)" if rien else "Un pas en avant : votre enchère ou votre carte suivante (→)",
                lire=lambda: F.jeu_lire(c, d), fin=lambda: F.jeu_a_la_fin(c, d), ok_lire=suite, en_lecture=lecture,
                aide_lire="Rejouer tout seul jusqu'où vous en étiez",
                aide_fin="À la fin des enchères" if F.encheres_a_finir() else "Directement où vous en étiez",
                rapide=suite and not p and F.jeu.get("rapide") == ("jouer", c, d["n"], len(F.jeu["seq"])))


def jeu_reprendre(c, d, x):
    """La donne telle qu'elle était : enchères refaites par le moteur, puis les cartes reposées une à une."""
    seq, ex, ind, al = jouer.avancer_alertes(d, x["seq"], x["siege"])
    p = None
    if x.get("cartes"):
        c_, decl = jouer.contrat(seq, d["donneur"])
        p = carte.Partie(d, c_, decl, seq, humain=x["siege"])
        for k in x["cartes"][1 if p.pos.jouees else 0:]: p.poser((k[0], k[1:]))   # l'entame du programme est déjà posée
        if x.get("reclame"): p.reclame = True; p.pos.gagnes = x.get("gagnes", p.pos.gagnes)
        p.pensees = list(x.get("pensees") or [])       # ce que pensaient les joueurs, gardé avec la donne
    F.jeu.update(cle=(c, d["n"]), siege=x["siege"], seq=seq, ex=ex, indice=ind, alertes=al, voir_indice=False, garde=ind is None, d=d,
               affiche=len(seq), vus=len(seq), revele=False, pense=None, partie=p, pli_vu=None, revoir=None, partie_de=None, msg="", garde_jeu=bool(p and p.fini()),
               sans_jouer=bool(x.get("sans_jouer")), attend=bool(x.get("attend")) and not x.get("cartes"))
    if "futur" in x: F.jeu["futur"] = x["futur"]       # où vous en étiez avant de revenir en arrière
    if F.jeu["attend"]: F.jeu["affiche"] = 0            # pas encore commencé : rien sur la table
    if p and not p.fini(): background_tasks.create(F.carte_defense())   # si le programme avait la main


def jeu_garder():
    """Garde la donne en cours telle quelle (jouer.garder_en_cours) : on la retrouve en revenant, même plus tard."""
    if not F.jeu.get("cle"): return
    c, n = F.jeu["cle"]; p = F.jeu.get("partie")
    cartes = [cc + r for pli, _ in p.plis for _x, cc, r in pli] + [cc + r for _x, cc, r in p.pos.pli] if p else []
    fu = F.jeu.get("futur")
    if fu and (not F.dans_futur(list(F.jeu["seq"]), cartes, fu)
               or (list(F.jeu["seq"]) == fu["seq"] and len(cartes) >= len(fu["cartes"]))):
        F.jeu["futur"] = fu = None                       # une autre enchère ou carte que la suite gardée, ou arrivé
    try:
        jouer.garder_en_cours(base_seance(c), n, dict(siege=F.jeu["siege"], seq=list(F.jeu["seq"]), cartes=cartes,
                              reclame=bool(p and p.reclame), gagnes=p.pos.gagnes if p else 0, sans_jouer=bool(F.jeu.get("sans_jouer")),
                              pensees=list(p.pensees) if p else [], attend=bool(F.jeu.get("attend") and not p), futur=fu))
    except OSError:
        pass


# ---------------------------------------------------------------- en avant : là où vous en étiez
# ⏮ et ‹ gardent d'abord la donne telle qu'elle était (jeu["futur"] : enchères, cartes, pensées) ; › la refait d'un pas
# (votre enchère ou votre carte suivante, puis celles des robots, comme pendant le jeu ; la flèche →), ▶ pas à pas toute
# seule, ⏩ (› pendant la lecture) d'un coup. Une autre enchère ou une autre carte que celle gardée l'oublie (jeu_garder). L'utilisateur, 2026-12-07 : « we
# should be able to step back, rewind, step forward, play and fast forward on a deal ».
def dans_futur(seq, cartes, fu):
    """La donne (seq, cartes) est-elle un début de la suite gardée fu ?"""
    if seq != fu["seq"][:len(seq)]: return False
    if cartes and seq != fu["seq"]: return False
    return cartes == fu["cartes"][:len(cartes)]


def futur_noter():
    """Avant de revenir en arrière : garde où vous en êtes, sauf si une suite plus longue, dont c'est le début, l'est déjà."""
    if not F.jeu.get("cle"): return
    c, n = F.jeu["cle"]; p = F.jeu.get("partie")
    cartes = [cc + r for pli, _ in p.plis for _x, cc, r in pli] + [cc + r for _x, cc, r in p.pos.pli] if p else []
    seq = list(F.jeu["seq"])
    fu = F.jeu.get("futur")
    if fu and fu.get("siege") == F.jeu["siege"] and F.dans_futur(seq, cartes, fu): return
    if not cartes and not any(F.siege_de(F.jeu["d"], k) == F.jeu["siege"] for k in range(len(seq))): return   # rien de vous
    F.jeu["futur"] = dict(cle=[c, n], siege=F.jeu["siege"], seq=seq, cartes=cartes, pensees=list(p.pensees) if p else [],
                          reclame=bool(p and p.reclame), gagnes=p.pos.gagnes if p else 0)


def futur_reste():
    """Y a-t-il une suite gardée plus loin que la donne telle qu'elle est ?"""
    fu = F.jeu.get("futur")
    if not fu or fu.get("siege") != F.jeu.get("siege") or fu.get("cle") != list(F.jeu.get("cle") or []): return False
    p = F.jeu.get("partie")
    cartes = [cc + r for pli, _ in p.plis for _x, cc, r in pli] + [cc + r for _x, cc, r in p.pos.pli] if p else []
    seq = list(F.jeu["seq"])
    return F.dans_futur(seq, cartes, fu) and (len(seq) < len(fu["seq"]) or len(cartes) < len(fu["cartes"]))


async def attendre_calme():
    """Attend que les robots aient fini (enchères qui s'affichent, carte en réflexion, pli qu'on ramasse)."""
    while F.jeu.get("pense") or F.jeu.get("pli_vu") or F.jeu.get("revele") or F.jeu["affiche"] < len(F.jeu["seq"]):
        await asyncio.sleep(.1)


async def jeu_un_pas(c, d):
    """› : un pas vers où vous en étiez : votre enchère suivante (les robots répondent un à un), le début du jeu de la
    carte, ou votre carte suivante suivie de celles des robots, telles qu'elles avaient été jouées."""
    if F.jeu.get("attend"):                            # la donne attend : les enchères commencent (› au tout début aussi)
        F.jeu_commencer(); await F.attendre_calme(); return
    if not F.futur_reste(): return
    F.jeu["rapide"] = None
    fu = F.jeu["futur"]; p = F.jeu.get("partie"); seq = list(F.jeu["seq"])
    if len(seq) < len(fu["seq"]):                       # votre enchère suivante
        b = fu["seq"][len(seq)]
        seq2, ex, ind, al = await run.io_bound(jouer.avancer_alertes, d, seq + [b], F.jeu["siege"])
        if not F.dans_futur(seq2, [], fu): return
        F.jeu.update(seq=seq2, ex=ex, indice=ind, alertes=al, voir_indice=False, tout_voir=False, note="", avis_coach=None,
                     affiche=len(seq) + 1); F.vue_jouer.refresh()
        F.jeu_garder(); await F.reveler(); return
    if not p:                                          # les enchères finies : le jeu de la carte commence
        F.jeu["depart_auto"] = (c, d["n"], len(seq)); F.carte_demarrer(d)
        await asyncio.sleep(.2); await F.attendre_calme(); return
    cartes = fu["cartes"]
    def suivante():
        k = len(p.pos.jouees)
        return (cartes[k][0], cartes[k][1:]) if k < len(cartes) else None
    x = suivante()
    if x is None or not p.au_joueur(): return
    reste = F.TOURNE - (time.monotonic() - F.jeu.get("tourne", -99))   # la table finit de tourner
    if reste > 0: await asyncio.sleep(reste)
    F.jeu["msg"] = ""; F.jeu["avis_coach"] = None
    await F.carte_poser(x)                             # votre carte
    while F.jeu.get("partie") is p and not p.fini() and not p.au_joueur():
        x = suivante()
        if x is None: break                            # au-delà de la suite gardée : les robots jouent eux-mêmes
        F.jeu["pense"] = p.au_trait(); F.vue_jouer.refresh()
        await asyncio.sleep(.8 if p.pos.pli else 1.1)
        F.jeu["pense"] = None
        await F.carte_poser(x)
    if F.jeu.get("partie") is p:
        n_ = len(p.pos.jouees)
        p.pensees = [z for z in fu.get("pensees") or [] if z.get("n", 0) < n_] or p.pensees   # ce que pensaient les robots
        if not p.fini() and not p.au_joueur(): background_tasks.create(F.carte_defense())
        F.jeu_garder(); F.coach_prevoir(p)


async def jeu_lire(c, d):
    """▶ : les pas l'un après l'autre jusqu'où vous en étiez ; ⏸ (le même bouton) arrête."""
    if F.jeu.get("lecture"):
        F.jeu["lecture"] = False; F.vue_jouer.refresh(); return
    F.jeu["lecture"] = True; F.vue_jouer.refresh()
    try:
        while F.jeu.get("lecture") and F.futur_reste() and F.jeu.get("cle") == (c, d["n"]):
            await F.jeu_un_pas(c, d)
            await F.attendre_calme()
            await asyncio.sleep(.6)
    finally:
        F.jeu["lecture"] = False; F.vue_jouer.refresh()


def encheres_a_finir():
    """Sur la bande, y a-t-il des enchères à revoir avant des cartes ? (à dire encore, ou pas encore sur la table) : ⏩ s'arrête
    alors d'abord à la fin des enchères."""
    fu = F.jeu.get("futur") or {}
    return bool(fu.get("cartes") and not F.jeu.get("partie")
                and (len(F.jeu["seq"]) < len(fu["seq"]) or F.jeu["affiche"] < len(F.jeu["seq"])))


def jeu_a_la_fin(c, d):
    """⏩ (› pendant la lecture) : d'abord la fin des enchères, si vous aviez joué des cartes ; puis, une seconde après au
    plus tôt, où vous en étiez (l'utilisateur, 2026-12-28)."""
    fu = F.jeu.get("futur")
    if not F.futur_reste(): return
    F.jeu["lecture"] = False
    if F.encheres_a_finir():
        F.jeu_reprendre(c, d, dict(siege=fu["siege"], seq=list(fu["seq"]), cartes=[], pensees=[]))
        F.jeu.update(futur=fu, depart_auto=(c, d["n"], len(fu["seq"])),   # pas de départ seul : ⏩, ▶ ou › continuent
                     fin_a=time.monotonic(), rapide=("jouer", c, d["n"], len(fu["seq"])))
        F.jeu_garder(); F.vue_jouer.refresh(); return
    F.jeu["rapide"] = None
    F.jeu_reprendre(c, d, dict(siege=fu["siege"], seq=list(fu["seq"]), cartes=list(fu["cartes"]), pensees=fu.get("pensees") or [],
                               reclame=fu.get("reclame"), gagnes=fu.get("gagnes")))
    if not fu["cartes"]: F.jeu["depart_auto"] = (c, d["n"], len(fu["seq"]))   # gardé à la fin des enchères : pas de départ seul
    F.jeu["futur"] = None; F.jeu_garder(); F.vue_jouer.refresh()


def reflexion(ex, k):
    """Le temps de réflexion d'un joueur avant son enchère : 0,9 s d'ordinaire, plus long plus on monte (1,5 s au
    palier de 3 et pour un contre, 1,9 s à la manche, 2,6 s au chelem) ; 1,3 s de plus quand une autre enchère
    convenait aussi (le texte de la règle le dit)."""
    b, t_ = (ex[k][1], ex[k][2] or "") if k < len(ex) else ("passe", "")
    serree = "convenait aussi" in t_ or "était possible" in t_ or "Décision serrée" in t_
    palier = int(b[0]) if b[:1].isdigit() else 0
    pause = 2.6 if palier >= 6 else 1.9 if palier >= 4 else 1.5 if palier == 3 or b in ("contre", "surcontre") else 0.9
    return pause + (1.3 if serree else 0)               # une décision serrée : encore un peu plus


async def reveler():
    """Les enchères du programme apparaissent une à une, avec un temps de réflexion."""
    if F.jeu["revele"]: return
    F.jeu["revele"] = True
    try:
        while F.jeu["affiche"] < len(F.jeu["seq"]):
            if F.jeu["seq"][F.jeu["affiche"]] is not None and F.siege_de(F.jeu["d"], F.jeu["affiche"]) == F.jeu["siege"]:
                F.jeu["affiche"] += 1; continue             # la vôtre : tout de suite
            F.jeu["pense"] = F.siege_de(F.jeu["d"], F.jeu["affiche"]); F.vue_jouer.refresh()
            await asyncio.sleep(F.reflexion(F.jeu["ex"], F.jeu["affiche"]))
            F.jeu["affiche"] += 1; F.jeu["pense"] = None; F.vue_jouer.refresh()
    finally:
        F.jeu["revele"] = False


def sens_jouer(jusqu_a=None):
    """{rang: (siège, sens, alertée)} des enchères de la donne en cours, pour grille_html. Pour un joueur dont vous ne
    voyez pas les cartes, seulement ce que l'enchère montre, pas sa main (sens_public ; l'utilisateur, 2026-11-18)."""
    al = set(F.jeu.get("alertes") or [])
    vus = F.sieges_vus()
    return {k: (x, (t_ or "") if x in vus else sens_public(t_ or ""), k in al) for k, (x, b, t_) in enumerate(F.jeu["ex"][:jusqu_a])}


def sieges_vus():
    """Les mains que le joueur voit dans Jouer : la sienne ; le mort une fois l'entame faite ; toutes à la fin."""
    vus = {F.jeu.get("siege") or "S"}
    p = F.jeu.get("partie")
    if p:
        if p.fini(): return set("NESO")
        if p.pos.jouees: vus.update((p.decl, PART_[p.decl]) if F.jeu.get("siege") in (p.decl, PART_[p.decl]) else (PART_[p.decl],))
    return vus


def saut(d, b):
    """L'enchère b saute-t-elle un palier ? (jouer.saut, partagé avec le site)"""
    return jouer.saut(F.jeu["seq"], d["donneur"], b)


def avis_enchere(b, k, ex):
    """L'avis du coach quand votre enchère b n'est pas la sienne, ou None : sa propre enchère et ce qu'elle montre, ce
    que la vôtre montrerait, et si la décision était serrée (le texte de sa règle nomme votre enchère)."""
    ind = F.jeu.get("indice") or {}
    sienne = ind.get("enchere")
    if not sienne or sienne == b: return None
    texte = ind.get("texte") or ""
    sens = next((t_ for x, bb, t_ in ex[k:k + 1] if t_), "")
    sens = re.sub(r"^votre enchère\s*:\s*", "", sens)        # « votre enchère : pas d'ouverture » -> « pas d'ouverture »
    nom = lambda e: {"passe": "Passe", "contre": "Contre", "surcontre": "Surcontre"}.get(e, e)
    serree = (any(m in texte for m in ("convenait aussi", "était possible", "Décision serrée"))
              and (nom(b) in texte or b in texte))
    pourquoi = f"Le coach dirait <b>{rouge(nom(sienne))}</b> : {rouge(texte)}"
    votre = f"Votre <b>{rouge(nom(b))}</b>" + (f" montrerait : {rouge(sens)}." if sens else " n'est pas dans le système du coach ici.")
    tete = "Décision serrée : le coach hésitait avec votre enchère." if serree else "Le coach aurait dit autre chose."
    return dict(genre="enchere", mien=b, coach=sienne, serree=serree, tete=tete, lignes=[pourquoi, votre],
                ou=(F.jeu.get("cle"), len(F.jeu["seq"])), nom_mien=nom(b), nom_coach=nom(sienne))


async def jeu_annonce(d, b, force=False, du_coach=False):
    if F.jeu["affiche"] < len(F.jeu["seq"]) or b not in jouer.legales(F.jeu["seq"], d["donneur"]): return
    F.jeu["avis_coach"] = None
    notes = []                                          # l'entraînement à l'alerte et au Stop
    k = len(F.jeu["seq"])
    seq, ex, ind, al = await run.io_bound(jouer.avancer_alertes, d, F.jeu["seq"] + [b], F.jeu["siege"])
    # l'Alerte, comme à la FFB : c'est le partenaire de celui qui fait l'enchère conventionnelle qui alerte. Votre
    # partenaire vient d'en faire une : le carton Alerte d'abord, avant toute enchère, même Passe (l'utilisateur,
    # 2026-11-18 : « le coach doit insister pour que le premier carton posé soit l'Alerte »). Vos propres enchères
    # conventionnelles, c'est le robot votre partenaire qui les alerte.
    kp = k - 2
    a_alerter = kp >= 0 and kp in set(F.jeu.get("alertes") or [])
    if du_coach and a_alerter: F.jeu["alerte"] = True    # « Prendre » l'enchère du coach : il pose l'Alerte pour vous,
    if du_coach and F.saut(d, b): F.jeu["stop"] = True     # et son Stop avant un saut
    if a_alerter and not F.jeu.get("alerte"):
        sens = sens_public(next((t_ for x, bb, t_ in F.jeu["ex"][kp:kp + 1] if t_), ""))
        F.jeu["note"] = (f"Votre partenaire a dit {F.jeu['seq'][kp]}" + (f" ({sens})" if sens else "") +
                       " : une enchère conventionnelle. C'est à vous de l'alerter : posez d'abord le carton Alerte, "
                       "puis votre enchère.")
        F.vue_jouer.refresh(); return
    if not force and coach_arrete():                    # pas l'enchère du coach : il vous arrête et dit pourquoi
        avis = F.avis_enchere(b, k, ex)
        if avis:
            F.jeu["avis_coach"] = avis; F.vue_jouer.refresh(); return
    if F.jeu.get("alerte") and not a_alerter:
        notes.append("L'Alerte est pour une enchère conventionnelle de votre partenaire, et la sienne ne l'était pas : "
                     "pas besoin d'alerter.")
    if F.saut(d, b) and not F.jeu.get("stop"): notes.append(f"{b} est un saut : on pose d'abord le Stop.")
    elif F.jeu.get("stop") and not F.saut(d, b): notes.append("Le Stop annonce un saut ; cette enchère n'en est pas un.")
    F.jeu.update(note=" ".join(notes), stop=False, alerte=False)
    F.jeu.update(seq=seq, ex=ex, indice=ind, alertes=al, voir_indice=False, tout_voir=False, affiche=F.jeu["affiche"] + 1); F.vue_jouer.refresh()
    F.jeu_garder()
    await F.reveler()


def ordre_jouer(data):
    """Les donnes dans l'ordre où les jouer : celui où le joueur choisi les a jouées (Options), sinon par numéro."""
    donnes = data["donnes"]
    if place_jouer() == "joueur" and lire_etat().get("ordre_joueur"):
        donnes = moi.ordre_des_donnes(data, moi.paires(data, joueur_jouer()))
    return [x["n"] for x in donnes if not x.get("a_completer")]


def jeu_suivante(data, d):
    if F.jeu.get("mode") != "jouer":                  # la donne suivante s'ouvre pour être jouée (choisie dans la liste : le mode reste)
        F.jeu["mode"] = "jouer"; ecrire_etat(mode_jouer="jouer")
    ns = F.ordre_jouer(data)
    k = ns.index(d["n"]); F.aller(f"d{ns[(k + 1) % len(ns)]}")


def boite_encheres(d, actif=True):
    """Les enchères encore possibles, à partir du palier le plus bas, quatre paliers au plus ; le dernier bouton,
    « … », montre les autres. Les enchères dépassées ne s'affichent pas. actif=False : pendant que les autres
    enchérissent, la boîte reste là, grisée (l'utilisateur, 2026-11-11 : la barre ne saute pas à chaque tour)."""
    seq_v = F.jeu["seq"][:F.jeu["affiche"]]               # les enchères déjà montrées, pas celles que les robots vont dire
    ok = jouer.legales(seq_v, d["donneur"])          # grisée, la boîte ne se clique pas (.en-attente : pointer-events)
    # dessin.contenu_boite, partagé avec le site ; des boutons sur fond neutre, plus une boîte rouge (CSS_BARRE_JOUER, 2026-12-28)
    rangees, tout = dessin.contenu_boite(seq_v, d["donneur"], F.jeu["siege"], ok, F.jeu.get("tout_voir"))
    if not rangees: return
    with ui.element("div").classes("boite-encheres" + ("" if actif else " en-attente")):
        with ui.element("div").classes("ratelier"):
            for rangee in rangees:
                with ui.row().classes("gap-1 no-wrap"):
                    for b, etat_ in rangee:                  # ♣ ♦ ♥ ♠ SA : l'ordre des enchères
                        if etat_ == "ok":
                            ui.html(f"<div class='tirette {F.COUL_BOITE[b[1:]]}'>{b}</div>", sanitize=False) \
                                .on("click", lambda b=b: F.jeu_annonce(d, b))
                        elif etat_ == "depassee":          # dépassée par les autres : encore dans la boîte, en gris
                            ui.html(f"<div class='tirette depassee'>{b}</div>", sanitize=False)
                        else:
                            ui.html("<div class='tirette vide'></div>", sanitize=False)
            if not tout:
                ui.html("<div class='tirette autres'>Plus…</div>", sanitize=False) \
                    .on("click", lambda: (F.jeu.update(tout_voir=True), F.vue_jouer.refresh()))
        with ui.column().classes("gap-1 compartiment"):             # dessous : Passe, X ou XX, Stop, Alerte, sur une ligne
          with ui.row().classes("gap-1 no-wrap justify-center w-full"):
            for b, nom, tab in (("passe", "PASS", "PASS"), ("contre", "X", "X"), ("surcontre", "XX", "XX")):
                el = ui.html(f"<div class='onglet {b}{'' if b in ok else ' eteint'}' data-tab='{tab}'>{nom}</div>", sanitize=False)
                if b in ok: el.on("click", lambda b=b: F.jeu_annonce(d, b))
          # Stop et Alerte : à leur suite (l'utilisateur, 2026-11-11) : ce ne sont pas des enchères
          with ui.row().classes("gap-1 no-wrap justify-center w-full"):
            ui.html(f"<div class='onglet stop{' pose' if F.jeu.get('stop') else ''}' data-tab='S' title='Avant un saut'>STOP</div>", sanitize=False) \
                .on("click", lambda: (F.jeu.update(stop=not F.jeu.get("stop")), F.vue_jouer.refresh()))
            # Alerte : posée quand votre partenaire vient de faire une enchère conventionnelle, avant votre enchère
            # (la règle FFB : le partenaire alerte ; l'utilisateur, 2026-11-18)
            ui.html(f"<div class='onglet alerte{' pose' if F.jeu.get('alerte') else ''}' data-tab='A' "
                    "title='Votre partenaire a fait une enchère conventionnelle : alertez avant votre enchère'>ALERT</div>", sanitize=False) \
                .on("click", lambda: (F.jeu.update(alerte=not F.jeu.get("alerte")), F.vue_jouer.refresh()))


NOMS = ("siege_de", "jeu_depart", "jeu_commencer", "a_joue", "encheres_a_finir", "jeu_au_debut", "jeu_reculer", "boutons_pas", "magneto", "jeu_reprendre", "jeu_garder", "reflexion", "reveler", "dans_futur", "futur_noter", "futur_reste", "attendre_calme", "jeu_un_pas", "jeu_lire", "jeu_a_la_fin", "sens_jouer", "sieges_vus", "saut", "avis_enchere", "jeu_annonce", "ordre_jouer", "jeu_suivante", "boite_encheres",)   # rangés dans F par fenetre.construire
