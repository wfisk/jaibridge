# -*- coding: utf-8 -*-
"""Revoir (le jeu du coach, pas à pas : demo.py ; « Démo » jusqu'au 2026-12-27) et ses points d'arrêt (le quiz jusqu'au 2026-12-28), et votre partie rejouée : les moments clés.
Les noms de la page (état, fonctions de tous les modules de l'interface) sont dans F (interface.commun) :
fenetre.construire les y range à chaque ouverture de la page."""
from interface.commun import *  # noqa: F401,F403 — les outils communs et F


# ---------------------------------------------------------------- la démonstration (un cours sur grand écran)
def demo_de(c, d):
    """La démonstration de la donne (demo.Demo), gardée tant qu'on reste sur la même donne."""
    if F.jeu.get("demo_cle") != (c, d["n"]):
        import demo
        F.jeu.update(demo=demo.Demo(d, lire_analyses(c)), demo_cle=(c, d["n"]), pas=0, demo_msg="",
                     demo_quatre=False, demo_dm=False)    # chaque donne commence comme à la table : votre main, puis le mort
        F.jeu["arrets"] = jouer.arrets(base_seance(c), d["n"], F.jeu["demo"].seq)
        background_tasks.create(F.demo_fond(F.jeu["demo"]))
    return F.jeu["demo"]


async def demo_fond(m):
    """Les robots jouent toute la donne d'avance, en tâche de fond, pendant que l'enseignant parle : ▶ n'attend plus
    (l'utilisateur, 2026-11-18 : Démo et Revoir étaient lents ; aucune pause ajoutée). Une carte à la fois ; « et si… »
    (essayer) repart de la carte jouée, et le calcul d'avance le suit."""
    t0 = time.monotonic(); n0 = len(m.cartes)
    while F.jeu.get("demo") is m and not m.fini():
        try:
            if not await run.io_bound(m.calculer, len(m.cartes)): break
        except Exception:
            break
    n = len(m.cartes) - n0
    if n > 4 and m.fini(): noter_temps(f"Démo : les {n} cartes calculées d'avance (en tout)", time.monotonic() - t0)


def dernier_pas(m):
    """Le dernier pas de la donne montrée : une fois tout joué (ou passé), un pas de plus que la dernière carte ramasse le pli
    et montre les quatre mains du début, comme à la fin de Jouer (l'utilisateur, 2026-12-28)."""
    return m.n_pas() + (1 if m.fini() else 0)


async def demo_aller(k):
    """Va au pas k (0 : rien d'annoncé) ; une carte pas encore jouée est calculée (les robots réfléchissent)."""
    m = F.jeu.get("demo")
    if not m or F.jeu.get("demo_occupe"): return
    F.jeu["rapide"] = None
    k = max(0, k); avant = F.jeu.get("pas", 0)
    if k == avant + 1 and k <= m.n_pas() + 1:           # un pli fini reste sur la table tant qu'on en parle ; il part vers
        await F.demo_ramasser(m, avant)                   # son gagnant quand on avance (l'utilisateur, 2026-11-13)
        if F.jeu.get("demo") is not m or F.jeu.get("pas", 0) != avant: return   # une autre donne, une carte essayée entre-temps
    if k > m.n_pas():                                  # une carte de plus : le robot réfléchit
        j = k - m.n_encheres - 1
        if m.fini():                                  # tout est joué : les quatre mains
            F.jeu["pas"] = F.dernier_pas(m); F.vue_jouer.refresh(); return
        q = m.position(len(m.cartes) - 1)
        F.jeu.update(demo_occupe=True, demo_msg=f"{SIEGE[q.au_trait()]} réfléchit…"); F.vue_jouer.refresh()
        try:
            ok = await run.io_bound(m.calculer, j)
        finally:
            F.jeu.update(demo_occupe=False, demo_msg="")
        if F.jeu.get("demo") is not m or F.jeu.get("pas", 0) != avant: return
        if not ok: k = m.n_pas()
    F.jeu["pas"] = min(k, m.n_pas()); F.vue_jouer.refresh()


def demo_en_lecture():
    """La lecture (▶) de la donne montrée est-elle en route ?"""
    x = F.jeu.get("demo_lit")
    return bool(x) and x["m"] is F.jeu.get("demo")


def demo_arreter():
    """Arrête la lecture ; vrai si elle était en route."""
    oui = F.demo_en_lecture(); F.jeu["demo_lit"] = None
    if oui: F.vue_jouer.refresh()
    return oui


async def demo_lire():
    """▶ : les enchères puis les cartes l'une après l'autre jusqu'à la fin ; ⏸ (le même bouton) arrête. Comme sur le site
    (l'utilisateur, 2026-12-27) : un pas toutes les 1,2 s, un peu plus quand un pli part vers son gagnant. Elle s'arrête
    à chaque point d'arrêt ; ▶ repart ensuite."""
    if F.demo_arreter(): return
    m = F.jeu.get("demo")
    if not m or F.jeu.get("demo_occupe") or F.jeu.get("demo_suite"): return
    jeu_ = F.jeu; moi_ = jeu_["demo_lit"] = dict(m=m); entree = F.vue.get("entree")
    def continue_():                                   # ni ⏸, ni une autre donne, un autre mode, un autre onglet
        return F.jeu is jeu_ and jeu_.get("demo_lit") is moi_ and jeu_.get("demo") is m and jeu_.get("mode") == "revoir" \
            and F.vue.get("entree") == entree and F.sur_jouer()
    try:
        while continue_():
            avant = jeu_.get("pas", 0)
            if m.fini() and avant >= F.dernier_pas(m): break
            await F.demo_aller(avant + 1)
            k = jeu_.get("pas", 0)
            if k == avant or (m.fini() and k >= F.dernier_pas(m)): break
            if k in F.arrets(m): break                     # un point d'arrêt : la classe répond
            await asyncio.sleep(max(1.2, F.reste_pose() + .4))   # le mort finit de s'étaler
    finally:
        if jeu_.get("demo_lit") is moi_: jeu_["demo_lit"] = None
        if F.jeu is jeu_: F.vue_jouer.refresh()


async def demo_fin():
    """⏩ (› pendant la lecture) : d'abord la fin des enchères, puis, une seconde après au plus tôt, la fin de la donne
    (l'utilisateur, 2026-12-28) ; ou le point d'arrêt suivant, s'il vient avant (la fin le dirait)."""
    F.jeu["demo_lit"] = None
    m = F.jeu.get("demo")
    if not m: return
    while F.jeu.get("demo_occupe"): await asyncio.sleep(.1)   # la carte en cours finit d'arriver
    if F.jeu.get("demo") is not m: return
    pas = F.jeu.get("pas", 0); suivant = next((x for x in F.arrets(m) if x > pas), None)
    if m.decl and pas < m.n_encheres and (suivant is None or suivant > m.n_encheres):
        F.jeu.update(pas=m.n_encheres, fin_a=time.monotonic(), rapide=("revoir", id(m), m.n_encheres)); F.vue_jouer.refresh(); return
    F.jeu["rapide"] = None
    if not m.fini() and (suivant is None or suivant > m.n_pas()):                                  # les robots n'ont pas encore joué toute la donne
        F.jeu.update(demo_occupe=True, demo_msg="Les robots finissent la donne…"); F.vue_jouer.refresh()
        try: await run.io_bound(m.calculer, 51)
        finally: F.jeu.update(demo_occupe=False, demo_msg="")
        if F.jeu.get("demo") is not m: return
    F.jeu["pas"] = F.dernier_pas(m) if suivant is None else min(suivant, m.n_pas()); F.vue_jouer.refresh()


async def demo_pas(k):
    """Un bouton, une flèche ou un clic de l'utilisateur : arrête la lecture, puis va au pas k."""
    F.demo_arreter(); await F.demo_aller(k)


async def demo_debut():
    """⏮ : d'abord le début du jeu de la carte (les enchères finies), puis, une seconde après au plus tôt, le début des
    enchères (l'utilisateur, 2026-12-28), comme dans Jouer."""
    m = F.jeu.get("demo")
    if m and m.decl and F.jeu.get("pas", 0) > m.n_encheres:
        F.jeu["debut_a"] = time.monotonic(); await F.demo_pas(m.n_encheres)
    else: await F.demo_pas(0)


async def demo_clic():
    """Un clic sur le tapis : pendant la lecture, une pause, comme sur le site ; sinon un pas en avant."""
    if not F.demo_arreter(): await F.demo_aller(F.jeu.get("pas", 0) + 1)


def arrets(m):
    """Les points d'arrêt de la donne montrée, dans l'ordre : les pas où la lecture (▶) s'arrête, pour demander à la classe
    ce qu'elle ferait (l'utilisateur, 2026-12-28, à la place du quiz : le professeur les choisit)."""
    return (F.jeu.get("arrets") or []) if m and m is F.jeu.get("demo") else []


def arret_basculer(c, d, m, k):
    """« Ajouter un arrêt ici » / « Enlever cet arrêt » ; gardés avec la donne (jouer.garder_arrets)."""
    ps = set(F.arrets(m)) ^ {k}
    F.jeu["arrets"] = sorted(ps)
    try: jouer.garder_arrets(base_seance(c), d["n"], m.seq, F.jeu["arrets"])
    except OSError: ui.notify("L'arrêt n'a pas pu être enregistré.", type="warning")
    F.vue_jouer.refresh()


def a_qui(m, k):
    """« À Ouest de parler. », « À Nord de jouer. » : qui décide après le pas k ; "" à la fin."""
    if k < m.n_encheres: return f"À {SIEGE[jouer.ROT[(jouer.ROT.index(m.d['donneur']) + k) % 4]]} de parler."
    if not m.decl: return ""
    q = m.position(k - m.n_encheres - 1)
    if q.fini(): return ""
    s = q.au_trait()
    if k == m.n_encheres: return f"À {SIEGE[s]} d'entamer."
    return f"À {SIEGE[m.decl]} de jouer une carte du mort." if s == q.mort() else f"À {SIEGE[s]} de jouer."


def drapeau(c, d, m, k, fin, lit):
    """Le drapeau des boutons (boutons_pas, arret) : mettre ou ôter un arrêt au pas montré ; la bulle dit combien il y en a."""
    ps = F.arrets(m); ici = k in ps
    dit = "Enlever cet arrêt" if ici else "Ajouter un arrêt ici"
    if ps: dit += f" ({len(ps)} arrêt{'s' if len(ps) > 1 else ''} dans cette donne)"
    return ici, lambda: F.arret_basculer(c, d, m, k), dit, 0 < k and not fin and not lit and not F.jeu.get("demo_occupe")


def question_arret(m, k, lit):
    """Sous les boutons, sur un arrêt : qui doit décider, en grand pour la classe."""
    if k in F.arrets(m) and not lit and F.a_qui(m, k):
        ui.html(f"<div style='font-size:var(--fs-titre);line-height:1.35'><b>{F.a_qui(m, k)}</b><br/>Que feriez-vous à sa place ?</div>",
                sanitize=False).classes("w-full rounded-xl p-3").style(
            "background:var(--bc-highlight-bg-subtle,var(--bc-jaune-50));border:1px solid var(--bc-highlight-border-subtle,var(--bc-jaune-200))")


async def demo_ramasser(m, k):
    """Le pas k a terminé un pli et l'on avance : la carte gagnante luit, puis les quatre cartes partent vers le joueur qui
    l'a gagné, comme dans Jouer ; ensuite seulement la carte suivante (l'utilisateur, 2026-11-13)."""
    c = k - m.n_encheres
    if c <= 0 or c % 4 or c > 52: return
    q = m.position(c - 1)
    if not q.plis: return
    pli, g = q.plis[-1]
    F.jeu.update(demo_occupe=True, gagnante=next(((cc, r.translate(carte.FR)) for x_, cc, r in pli if x_ == g), None))
    try:
        F.vue_jouer.refresh(); await asyncio.sleep(.35)
        if F.jeu.get("pas") != k or F.jeu.get("demo") is not m: return
        F.jeu["ramasse"] = dict(zip(F.jeu.get("demo_places") or (), ("haut", "gauche", "droite", "bas"))).get(g, "bas")
        F.vue_jouer.refresh(); await asyncio.sleep(.45)
    finally:
        F.jeu.update(demo_occupe=False, gagnante=None, ramasse=None); F.vue_jouer.refresh()


def demo_arrivee(m, k):
    """(la carte du pas k glisse-t-elle encore vers la table, depuis combien de temps) : seulement quand on vient d'avancer
    d'un pas ; en arrière ou d'un saut, elle est posée. Comme pli_en_cours dans Jouer : la table se redessine souvent, le
    glissement reprend où il en était. Une carte d'une main visible part de sa place (JS_GLISSE) ; celles des
    adversaires, cachées, apparaissaient sans glisser (l'utilisateur, 2026-12-28)."""
    vu = F.jeu.get("demo_arrive")
    if not vu or vu[0] is not m or vu[1] != k:
        un_pas = bool(vu) and vu[0] is m and k == vu[1] + 1
        vu = F.jeu["demo_arrive"] = (m, k, time.monotonic() if un_pas else -99)
    ecoule = time.monotonic() - vu[2]
    return ecoule < .5 and not F.jeu.get("ramasse"), ecoule


async def demo_pli(k):
    """▶ : pendant le jeu, la carte suivante et, si elle est de votre camp (vous ou votre partenaire, le joueur du bas et
    celui d'en face), la carte de l'adversaire qui suit dans le même pli : une entame adverse seule, puis les deux cartes
    suivantes, puis la dernière (l'utilisateur, 2026-11-13 : moins de clics, mais pas tout le pli). Pendant les
    enchères : l'enchère suivante, que l'enseignant commente une à une."""
    m = F.jeu.get("demo")
    if not m or F.jeu.get("demo_occupe") or F.jeu.get("demo_suite"): return
    cible = k + 1                                     # Maj + → : jusqu'à la fin du pli (l'utilisateur, 2026-11-18 :
    if k >= m.n_encheres:                             # un seul pas sur → et le bouton ›, le pli entier au clavier)
        j = k - m.n_encheres                          # cartes déjà montrées
        cible = m.n_encheres + (j // 4 + 1) * 4
    F.jeu["demo_suite"] = True
    try:
        while F.jeu.get("pas", 0) < cible and F.jeu.get("demo") is m:
            avant = F.jeu.get("pas", 0)
            if m.fini() and avant >= F.dernier_pas(m): break
            await F.demo_aller(avant + 1)
            if F.jeu.get("pas", 0) == avant: break        # plus rien à jouer
            # pas de pause ajoutée : elle ne sert qu'à Jouer, cartes cachées (l'utilisateur, 2026-11-13)
    finally:
        F.jeu["demo_suite"] = False; F.vue_jouer.refresh()


def revue_de(p, d, cartes):
    """La revue de votre partie rejouée, calculée une fois en tâche de fond : chaque carte au double mort (ce qu'elle
    coûte : carte.analyse_jeu), la carte qui gardait la levée pour chaque carte coûteuse de votre camp, puis l'avis du
    coach sur chacune de vos cartes qui ne l'a pas encore (carte.avis_programme). Renvoie ce qui est déjà prêt."""
    r = F.jeu.get("revue")
    if r and r["p"] is p: return r
    r = F.jeu["revue"] = dict(p=p, a=None, mieux={})
    async def calcul():
        try:
            r["a"] = await run.io_bound(carte.analyse_jeu, d, p.contrat, p.decl, cartes)
            if F.jeu.get("revue") is r: F.vue_jouer.refresh()
            for x in r["a"]["cartes"]:
                if x["perte"] > 0 and p.camp(x["siege"]) == p.camp(p.humain):
                    r["mieux"][x["k"]] = await run.io_bound(carte.meilleure_carte, d, p.contrat, p.decl, cartes, x["k"])
            if F.jeu.get("revue") is r: F.vue_jouer.refresh()
            for z in p.pensees:                       # vos cartes : l'avis du coach, s'il n'a pas été gardé en jouant
                if F.jeu.get("revue") is not r: return
                if z.get("humain") and not z.get("avis") and 0 < z["n"] < len(cartes):
                    z["avis"] = await run.io_bound(carte.avis_programme, d, p.contrat, p.decl, p.encheres, p.humain, cartes, z["n"])
                    if F.jeu.get("revoir") == z["n"]: F.vue_jouer.refresh()
            F.jeu_garder()
        except Exception:
            pass
    background_tasks.create(calcul())
    return r


def moments_cles(p, cartes, r):
    """Les cartes qui ont compté, dans l'ordre : l'entame, chaque carte de votre camp qui a coûté une levée (cartes
    vues), chaque levée offerte par l'adversaire, les techniques que le coach nomme sur vos cartes, les coups.
    [(k, genre, texte)] ; genre : entame | perte | cadeau | coach | coup."""
    out = [(0, "entame", f"L'entame : {rouge(carte.carte_fr(*cartes[0]))} ({SIEGE[carte.LHO[p.decl]]})")]
    a = (r or {}).get("a") or {}
    for x in a.get("cartes") or []:
        if x["perte"] <= 0 or x["k"] == 0: continue
        if p.camp(x["siege"]) == p.camp(p.humain):
            out.append((x["k"], "perte", f"{rouge(x['carte'])} coûte {'une levée' if x['perte'] == 1 else str(x['perte']) + ' levées'}"))
        else:
            out.append((x["k"], "cadeau", f"{SIEGE[x['siege']]} offre une levée ({rouge(x['carte'])})"))
    for z in p.pensees:
        av = z.get("avis") if z.get("humain") else None
        if av and av.get("technique") and av["carte"] != z["carte"]:
            out.append((z["n"], "coach", f"Le coach : {rouge(av['carte'])}, {rouge(av['technique'][0])}"))
    for co in a.get("coups") or []:
        if co["type"] in ("squeeze", "mise en main"):
            out.append((co["k"], "coup", f"{co['type'].capitalize()} sur {SIEGE[co['joueur']]}"))
    vus, propre = set(), []
    for m in sorted(out, key=lambda m: m[0]):
        if (m[0], m[1]) in vus: continue
        vus.add((m[0], m[1])); propre.append(m)
    return propre


def bande_plis(p, cartes, r, k):
    """Les 13 plis en une bande : vert, gagné par votre camp ; gris, perdu ; un point rouge où une carte de votre camp a
    coûté une levée. Un clic va au début de ce pli ; le pli montré est encadré."""
    pertes = {x["pli"] for x in (((r or {}).get("a") or {}).get("cartes") or [])
              if x["perte"] > 0 and p.camp(x["siege"]) == p.camp(p.humain)}
    with ui.element("div").classes("w-full").style("display:grid;grid-template-columns:repeat(13,minmax(0,1fr));gap:3px"):
        for i, (pli, g) in enumerate(p.plis):
            gagne = p.camp(g) == p.camp(p.humain)
            ici = k // 4 == i
            fond = "var(--bc-trefle-500)" if gagne else "var(--bc-tapis-300)"
            bord = "2px solid var(--bc-noir)" if ici else "2px solid transparent"
            point = ("<span style='position:absolute;top:-3px;right:-3px;width:8px;height:8px;border-radius:50%;"
                     "background:var(--bc-coeur-600)'></span>") if i + 1 in pertes else ""
            ui.html(f"<div style='position:relative;height:24px;border-radius:4px;background:{fond};border:{bord};"
                    f"color:var(--bc-blanc);font-size:11px;font-weight:700;display:flex;align-items:center;justify-content:center;"
                    f"cursor:pointer' title='Pli {i + 1}{' : gagné' if gagne else ' : perdu'}'>{i + 1}{point}</div>", sanitize=False) \
                .on("click", lambda i=i: F.revoir_aller(4 * i))


def revoir_aller(k):
    """Votre partie rejouée : à la carte k (bornée)."""
    n = F.jeu.get("revoir_n") or 1
    F.jeu["revoir"] = max(0, min(n - 1, k)); F.vue_jouer.refresh()


async def revoir_pli(k, n):
    """Votre partie rejouée, ▶ : les cartes jusqu'à la fin du pli en cours, une à une (k : la dernière carte montrée, n : le nombre de cartes)."""
    if F.jeu.get("revoir_suite"): return
    cible = min(n - 1, ((k + 1) // 4 + 1) * 4 - 1)
    F.jeu["revoir_suite"] = True
    try:
        if F.jeu.get("partie_de"):                     # tout le pli d'un coup : pas de pause ajoutée (2026-11-13)
            F.jeu["revoir"] = cible; F.vue_jouer.refresh()
    finally:
        F.jeu["revoir_suite"] = False


async def demo_essayer(m, j, x):
    """Double mort : l'enseignant joue une autre carte à la place de la carte j + 1 ; la suite repart de là."""
    F.jeu["demo_lit"] = None
    try: await run.io_bound(m.essayer, j, x)
    except ValueError: return
    F.jeu["pas"] = m.n_encheres + j + 2; F.vue_jouer.refresh()
    background_tasks.create(F.demo_fond(m))           # la nouvelle suite se calcule d'avance, elle aussi


async def encheres_clavier(cle):
    """Enchérir au clavier, dans Jouer : un chiffre puis T K C P S (1 puis C = 1♥), Entrée = passe, X = contre,
    R = surcontre, Échap efface le chiffre tapé. Le chiffre attendu s'affiche sous la boîte (jeu["clavier"])."""
    if F.jeu.get("partie") or F.jeu.get("attend") or not F.jeu.get("d") or not F.jeu.get("cle") \
            or F.mode_de(F.jeu["cle"][0], F.jeu["d"]) != "jouer": return     # le mode montré, pas celui gardé
    d = F.jeu["d"]; k = cle.upper() if len(cle) == 1 else cle
    appel = None
    if k.isdigit() and "1" <= k <= "7":
        F.jeu["clavier"] = k; F.vue_jouer.refresh(); return
    if k == "Escape" and F.jeu.get("clavier"):
        F.jeu["clavier"] = None; F.vue_jouer.refresh(); return
    if k in F.COULEUR_TOUCHE and F.jeu.get("clavier"): appel = F.jeu["clavier"] + F.COULEUR_TOUCHE[k]
    elif k == "Enter": appel = "passe"
    elif k == "X": appel = "contre"
    elif k == "R": appel = "surcontre"
    if not appel: return
    F.jeu["clavier"] = None
    if appel not in jouer.legales(F.jeu["seq"], d["donneur"]):
        F.jeu["note"] = f"{appel} n'est pas possible ici."; F.vue_jouer.refresh(); return
    await F.jeu_annonce(d, appel)


async def demo_touche(e):
    """Le clavier : ← → (et Page précédente / suivante d'une télécommande de présentation) dans la démonstration ;
    les enchères au clavier dans Jouer (encheres_clavier)."""
    if not e.action.keydown or not F.sur_jouer(): return
    cle = e.key.name if hasattr(e.key, "name") else str(e.key)
    maj_ = bool(getattr(getattr(e, "modifiers", None), "shift", False))   # → : un pas (une carte) ; Maj + → : tout le pli (2026-11-18)
    mode = F.mode_de(F.jeu["cle"][0], F.jeu["d"]) if F.jeu.get("cle") and F.jeu.get("d") else None
    if F.jeu.get("mode") != "revoir" and mode == "partie" and cle in ("ArrowRight", "PageDown", "ArrowLeft", "PageUp") and F.jeu.get("revoir_n"):
        k, n = F.jeu.get("revoir", 0), F.jeu["revoir_n"]
        if cle in ("ArrowRight", "PageDown") and maj_: await F.revoir_pli(k, n); return
        F.revoir_aller(k + (1 if cle in ("ArrowRight", "PageDown") else -1)); return
    if F.jeu.get("mode") != "revoir":
        if cle == "ArrowRight" and F.jeu.get("cle") and F.jeu.get("d") and not F.jeu.get("lecture") \
                and (F.futur_reste() or (F.jeu.get("attend") and not F.jeu.get("partie"))) \
                and F.mode_de(F.jeu["cle"][0], F.jeu["d"]) == "jouer":   # Jouer : → un pas vers où vous en étiez
            occupe = F.jeu.get("pense") or F.jeu.get("pli_vu") or F.jeu.get("revele") or F.jeu["affiche"] < len(F.jeu["seq"])
            if not occupe: await F.jeu_un_pas(F.jeu["cle"][0], F.jeu["d"])
            return
        return await F.encheres_clavier(cle)
    if not F.jeu.get("demo"): return
    if cle in ("ArrowRight", "PageDown") and maj_: F.demo_arreter(); await F.demo_pli(F.jeu.get("pas", 0)); return
    if F.jeu.get("demo_suite"): return
    if cle in ("ArrowRight", "PageDown"): await F.demo_pas(F.jeu.get("pas", 0) + 1)
    elif cle in ("ArrowLeft", "PageUp"): await F.demo_pas(F.jeu.get("pas", 0) - 1)


def vue_demo(c, d, data):
    """Votre main, puis le mort après l'entame (« Les quatre mains » les ouvre) ; l'enseignant avance (→) et recule (←) dans les enchères recommandées,
    puis dans le jeu de la carte des robots ; la barre de droite dit ce que pense le joueur du pas montré. Double
    mort : sous chaque carte jouable, les levées du déclarant ; un clic sur une carte l'essaie."""
    m = F.demo_de(c, d)
    pas = max(0, min(F.jeu.get("pas", 0), F.dernier_pas(m))); F.jeu["pas"] = pas
    revele = pas > m.n_pas(); k = min(pas, m.n_pas())     # revele : la donne finie, les quatre mains du début
    F.noter_en_cours(c, d, k > 0 and not revele)   # la liste se cache jusqu'à la fin
    # les onglets prennent les flèches quand ils ont le focus : on le leur ôte, ← → restent à la démonstration
    ui.run_javascript("var a = document.activeElement; if (a && a.closest && a.closest('.q-tabs')) a.blur()")
    bas = F.siege_pour(c, d) or m.decl or "S"             # la même place en bas que dans Jouer (l'utilisateur, 2026-11-11)
    if m.decl and bas == jouer.PART[m.decl] and k > m.n_encheres:
        bas = m.decl                                    # le mort n'est jamais en bas : dès l'entame, le déclarant passe devant vous
    vu = F.jeu.get("demo_bas_vu")                          # et la table tourne d'un demi-tour, comme dans Jouer
    if vu and vu[:2] == (c, d["n"]) and vu[2] != bas: F.jeu["tourne"] = time.monotonic()
    F.jeu["demo_bas_vu"] = (c, d["n"], bas)
    places = (jouer.PART[bas], jouer.ROT[(jouer.ROT.index(bas) + 1) % 4], jouer.ROT[(jouer.ROT.index(bas) + 3) % 4], bas)
    F.jeu["demo_bas"] = bas
    F.jeu["demo_places"] = places                         # pour ramasser le pli vers son gagnant (demo_ramasser)
    en_jeu = k > m.n_encheres                          # une carte au moins est jouée
    j = k - m.n_encheres - 1                           # la dernière carte montrée
    q = m.position(j) if m.decl and k >= m.n_encheres else None
    arrive, ecoule = F.demo_arrivee(m, k)
    F.marques_dm.clear()
    # la donne comme à la table (l'utilisateur, 2026-12-27, et au départ de chaque donne depuis le 2026-12-28) : pendant les
    # enchères, votre main seule ; le mort après l'entame. Ni double mort, ni pensées ou avis qui diraient les mains cachées.
    deux = not F.jeu.get("demo_quatre") and not revele
    cachee = lambda x: deux and x != bas and not (en_jeu and x == jouer.PART[m.decl])
    voir_dm = F.jeu.get("demo_dm") and not deux and q is not None and not q.fini()
    if voir_dm:
        v = m.dm(j)
        if v:
            best = (max if q.camp(q.au_trait()) else min)(v.values())
            F.marques_dm.update({(x[0], x[1].translate(carte.FR)): (t, t == best) for x, t in v.items()})
    jouables = set(F.marques_dm) if voir_dm else None
    clic = lambda y: F.demo_essayer(m, j, (y[0], y[1].translate(carte.EN)))
    with ui.row().classes("w-full no-wrap items-start gap-4").style(f"padding-right:{LARGEUR_PANNEAU}"):
        with ui.column().classes("grow min-w-0 gap-2 relative"):
            F.outils_table(d)
            if q is None or not en_jeu:                 # les enchères : les mains entières, les cartons sur la table
                def contenu(x, ou):
                    if cachee(x): F.dos(ou, 13); return
                    if q is not None and voir_dm and x == q.au_trait():   # l'entame au double mort
                        F.eventail(F.mains_fr(d, x), jouables, clic, colonnes=ou in ("gauche", "droite"), cote=ou, grande=x == bas, depart=F.mains_fr(d, x))
                    else:
                        F.eventail(F.mains_fr(d, x), colonnes=ou in ("gauche", "droite"), cote=ou, grande=x == bas, depart=F.mains_fr(d, x))
                F.table(d, places, contenu, lambda: ui.html(F.tapis_encheres(d, places, m.seq[:k], m.alertes), sanitize=False),
                      tour=None if k >= m.n_encheres else jouer.ROT[(jouer.ROT.index(d["donneur"]) + k) % 4],
                      clic=F.demo_clic, ouvert=not deux)
            else:
                pli = q.pos.pli or (q.plis[-1][0] if q.plis else [])   # un pli fini reste sur la table jusqu'au pas suivant
                posees = {} if revele else {x: (cc, r_.translate(carte.FR)) for x, cc, r_ in pli}
                bulles = {}                                 # au survol d'une carte du pli : pourquoi celle-là
                for idx in range((j // 4) * 4, j + 1):
                    z = m.pensees[idx]
                    if cachee(z["siege"]): continue
                    bulles[z["siege"]] = (f"<b>{SIEGE[z['siege']]} {'entame' if idx == 0 else 'joue'} {rouge(z['carte'])}</b><br>"
                                          + (rouge(z["entame"]) if z.get("entame") else
                                             "La carte essayée : les robots reprennent de là." if z.get("essai") else
                                             rouge(carte.justification(z, m.decl))))
                etiquettes = ({x: e for x, (e, _) in carte.signaux_vus(m.pensees[(j // 4) * 4:j + 1], posees).items()}
                              if voir_signaux() else {})   # les signaux des robots (option de l'onglet Jouer)
                def centre():
                    ui.html(f"<div style='position:absolute;inset:0;pointer-events:none'><div style='position:absolute;left:50%;top:50%;"
                            f"transform:translate(-50%,-50%);z-index:0'></div>"
                            f"{F.pli_cartes(q, places, posees, pli[-1][0] if arrive and pli else None, ecoule, q.mort(), bulles=bulles, etiquettes=etiquettes)}"
                            + F.rangees_plis(q, places, lambda x: x != q.mort())   # les plis gardés, comme dans Jouer (pas le mort)
                            + "</div>", sanitize=False)
                tour = None if q.fini() else q.au_trait()
                def contenu(x, ou):
                    reste = {kk: "".join(r_.translate(carte.FR) for r_ in vv) for kk, vv in q.pos.reste[x].items()}
                    jx = jouables if x == tour else None
                    if revele:
                        if x == q.mort(): F.mort_etale(F.mains_fr(d, x), None, None, q.den, ou)
                        else: F.eventail(F.mains_fr(d, x), colonnes=ou in ("gauche", "droite"), cote=ou, grande=x == bas)
                        return
                    if cachee(x): F.dos(ou, sum(len(r_) for r_ in reste.values())); return
                    if x == q.mort():
                        F.mort_etale(reste, jx, clic, q.den, ou,
                                   F.carte_posee(*posees[x], premiere=x == next(iter(posees), None), bulle=bulles.get(x, ""), cote=ou)
                                   if x in posees else "")
                    else:
                        F.eventail(reste, jx, clic, colonnes=ou in ("gauche", "droite"), cote=ou, grande=x == bas, depart=F.mains_fr(d, x))
                F.table(d, places, contenu, centre, ouvert=not deux,
                      sur_table=[ou for x, ou in zip(places, ("haut", "gauche", "droite", "bas")) if x == q.mort()],
                      tour=tour, clic=F.demo_clic)   # un clic sur le tapis : un pas, ou une pause pendant la lecture
        with F.panneau_droit():
            F.appliquer_plein()
            F.tete_donne(d)
            fin = revele
            # les quatre boutons de magnétoscope du site et de Jouer : ⏮ ‹ ▶ › ; pendant la lecture, ⏸ et ⏩ (2026-12-27)
            lit = F.demo_en_lecture()
            libre = not fin and not F.jeu.get("demo_occupe") and not F.jeu.get("demo_suite")
            F.boutons_pas(F.demo_debut, lambda: F.demo_pas(pas - 1), lambda: F.demo_pas(pas + 1),
                        ok_debut=k > 0 and not F.jeu.get("demo_occupe"), ok_recul=k > 0 and not F.jeu.get("demo_occupe"),
                        aide_debut="Au début du jeu de la carte" if m.decl and k > m.n_encheres else "Au début des enchères",
                        lire=F.demo_lire, fin=F.demo_fin, ok_lire=libre, en_lecture=lit,
                        aide_lire="Lecture : les enchères et les cartes s'enchaînent",
                        aide_fin=("À la fin des enchères" if m.decl and k < m.n_encheres and not any(k < x <= m.n_encheres for x in F.arrets(m))
                                  else "Au prochain arrêt" if any(x > k for x in F.arrets(m)) else "À la fin de la donne"),
                        rapide=libre and F.jeu.get("rapide") == ("revoir", id(m), pas),
                        ok_avance=libre, aide_avance=("Les quatre mains (→)" if m.fini() and k >= m.n_pas() else "Une carte (→ ; Maj + → : tout le pli)" if k >= m.n_encheres
                                                      else "L'enchère suivante (→)"),
                        arret=F.drapeau(c, d, m, k, m.fini() and k >= m.n_pas(), lit))
            src = {"expert": "de l'Expert", "standard": "du Coach", "moteur": "du moteur"}[m.source]
            n_ = min(k, m.n_encheres); i0 = jouer.ROT.index(d["donneur"])
            grille_demo = lambda: ui.html(grille_html(jouer.grille(m.seq[:n_], d["donneur"]), d.get("vul"), donneur=d["donneur"],
                                          sens={i: (jouer.ROT[(i0 + i) % 4], m.explications[i] if i < len(m.explications) else "", i in m.alertes)
                                                for i in range(n_)})
                                          .replace("border-collapse:collapse", "border-collapse:separate;border-spacing:4px 0"),
                                          sanitize=False)
            if F.jeu.get("demo_msg"): ui.label(F.jeu["demo_msg"]).classes("text-base pense")
            F.question_arret(m, k, lit)
            with ui.element("div").classes("w-full grille-barre"):   # la grille des enchères,
                grille_demo()       # juste sous les boutons, aussi pendant le jeu : elle dit le contrat
            with ui.column().classes("w-full gap-0" + (" hidden" if revele else "")):   # (tout est ouvert à la fin) sous les boutons, pas au-dessus de la table : la place va aux cartes
                ui.switch("Les quatre mains", value=not deux,
                          on_change=lambda ev: (F.jeu.update(demo_quatre=bool(ev.value)), F.vue_jouer.refresh())).classes("text-base") \
                    .tooltip("Ouvre aussi les mains cachées. La donne suivante recommence avec votre main seule.")
                if m.decl and k >= m.n_encheres and not deux:   # dès la fin des enchères
                    ui.switch("Double mort", value=bool(F.jeu.get("demo_dm")),
                              on_change=lambda ev: (F.jeu.update(demo_dm=ev.value), F.vue_jouer.refresh())).classes("text-base") \
                        .tooltip("Sous chaque carte jouable : les levées du déclarant au double mort (en vert la meilleure). "
                                 "Un clic sur une carte l'essaie.")
            if k == m.n_encheres and m.notes and m.decl and not deux:     # la fin des enchères : l'avis de qui les recommande
                ui.html(f"<div style='font-size:16px'><b>L'avis {src} :</b> {rouge(m.notes)}</div>", sanitize=False)
            if k == m.n_encheres and not m.decl:
                ui.label("La donne se passe : rien à montrer au jeu de la carte.").classes("text-base")
            # les cartes du pli et leur raison : sur la table, au survol de chaque carte (l'utilisateur, 2026-11-11 :
            # pas de répétition dans la barre)
    F.marques_dm.clear()


NOMS = ("demo_de", "demo_fond", "dernier_pas", "demo_aller", "demo_en_lecture", "demo_arreter", "demo_lire", "demo_fin", "demo_pas", "demo_debut", "demo_clic", "arrets", "arret_basculer", "a_qui", "drapeau", "question_arret", "demo_ramasser", "demo_arrivee", "demo_pli", "revue_de", "moments_cles", "bande_plis", "revoir_aller", "revoir_pli", "demo_essayer", "encheres_clavier", "demo_touche", "vue_demo",)   # rangés dans F par fenetre.construire
