# -*- coding: utf-8 -*-
"""La page Séance et le mode Analyse (onglet Donnes), l'expert, le Brouillon, la barre de droite d'une donne.
Les noms de la page (état, fonctions de tous les modules de l'interface) sont dans F (interface.commun) :
fenetre.construire les y range à chaque ouverture de la page."""
from interface.commun import *  # noqa: F401,F403 — les outils communs et F


def page_vide(icone, titre, texte, actions):
    """Une page encore vide dit ce qui manque et mène à l'étape suivante d'un clic (l'utilisateur, 2026-11-17) :
    une icône, un titre, une phrase, un ou deux boutons (le premier plein)."""
    with ui.column().classes("w-full items-center text-center gap-3 mt-10").style("max-width:560px;margin-left:auto;margin-right:auto"):
        ui.icon(icone, size="48px").style("color:var(--bc-tapis-400)")
        ui.label(titre).classes("font-bold").style("font-size:var(--fs-titre)")
        ui.label(texte).classes("text-base text-gray-700")
        with ui.row().classes("gap-3 justify-center"):
            for i, (nom, ic, fn) in enumerate(actions):
                ui.button(nom, icon=ic, on_click=fn).props(("unelevated" if i == 0 else "outline") + " no-caps")


def sans_seance():
    F.page_vide("style", "Aucune séance ouverte",
              "Importez un tournoi de Bridgemate, créez des donnes d'entraînement, ou rouvrez une séance déjà faite.",
              [("Créer une séance", "add", lambda: (F.onglets.set_value(F.o_fichier), F.voir_page("Fichier", "nouveau"))),
               ("Ouvrir une séance", "folder_open", lambda: (F.onglets.set_value(F.o_fichier), F.voir_page("Fichier", "ouvrir")))])


def redessiner():
    """La séance, l'entrée ou le mode a changé : la barre de gauche et la vue du mode (les autres se taisent)."""
    if F.plein["on"] and not F.sur_jouer(): F.plein["on"] = False; F.entete.set_value(True)   # « table seule » ne vaut que pour la table
    F.montrer_barre(); F.barre_seance.refresh(); F.vue_seance.refresh(); F.vue_analyse.refresh(); F.vue_jouer.refresh()
    F.montrer_controles(); F.retenir_page()


@ui.refreshable
def vue_seance():
    if not F.sur_donnes(): return                        # une donne à jouer ou à lire : vue_jouer, vue_analyse
    c = F.choix["chemin"]; data = lire_seance(c)
    if not data:
        F.sans_seance(); return
    e = F.entree_effective(data); ok, _ = edition.modifiable(c)
    with ui.column().classes("w-full gap-3 min-w-0"):
        if e == "joueurs": page_joueurs(data)
        elif e.startswith("d"):
            with ui.column().classes("w-full gap-3").style(f"padding-right:{LARGEUR_PANNEAU}"):
                F.editeur_donne(c, next(d for d in data["donnes"] if f"d{d['n']}" == e))
        else:
            F.nouveau()                                  # un tournoi Bridgemate pas encore importé : sur la page Séance seulement
            page_seance(data, c)
            if brouillon.est_brouillon(c) and data.get("donnes"):   # le Brouillon : garder le cours d'ici, pas seulement
                def vers_enregistrer():                             # depuis Fichier, Infos (2026-11-18, le cours d'essai)
                    F.infos_ui.update(copie=True, faute=""); F.onglets.set_value(F.o_fichier); F.voir_page("Fichier", "infos"); F.page_infos.refresh()
                with ui.row().classes("items-center gap-3 mt-2"):
                    ui.button("Enregistrer le cours…", icon="save_as", on_click=vers_enregistrer).props("unelevated no-caps")
                    ui.label("en fait une séance datée d'aujourd'hui, avec ces donnes et leurs analyses.").classes("text-base text-gray-700")
            F.section_analyses(c, data)
            page_alertes(data, c)
            if ok: F.page_versions(c)


def section_analyses(c, data):
    """Page Séance : l'analyse du coach (elle se fait toute seule : onglet_fichier.analyser_seul) et « Refaire l'analyse » ;
    celle de l'expert, avec ses étapes (l'entrée « expert »)."""
    if not data.get("donnes"): return
    std, exp = lire_analyses(c); n = len(data["donnes"])
    fait = lambda an: sum(1 for x in ((an or {}).get("donnes") or {}).values() if x.get("enc"))
    titre_section("L'analyse des donnes")
    with ui.row().classes("items-center gap-3"):
        ui.label(f"Le coach : {fait(std)} donne{'s' if fait(std) > 1 else ''} sur {n}" + (f", le {fait_le(std)}" if std else "")).classes("text-base")
        ui.button("Refaire l'analyse" if std else "Lancer l'analyse", icon="refresh", on_click=lambda: F.demarrer()).props("outline no-caps dense").classes("px-3")
    with ui.row().classes("items-center gap-3"):
        ui.label(f"L'expert : {fait(exp)} donne{'s' if fait(exp) > 1 else ''} sur {n}" if exp else "L'expert : pas encore demandé").classes("text-base")
        ui.button("L'analyse de l'expert…", icon="arrow_forward", on_click=lambda: F.aller("expert")).props("outline no-caps dense").classes("px-3")


@ui.refreshable
def vue_analyse():
    if not F.sur_analyse(): return
    c = F.choix["chemin"]; data = lire_seance(c)
    if not data: return
    std, exp = lire_analyses(c)
    e = F.entree_effective(data)
    if e == "expert":
        ui.button("La séance", icon="arrow_back", on_click=lambda: F.aller("seance")).props("flat no-caps dense")
        ui.label(f"Analyse de l'expert · séance du {data['session']['date']}").classes("text-lg font-bold")
        page_analyse_resume(data, exp, True)
        F.etapes_expert(c); return
    d = next((x for x in data["donnes"] if f"d{x['n']}" == e), None)
    if d is None: return
    n = str(d["n"])
    versions = [v for v, a in (("Standard", std), ("Expert", exp)) if a and (a.get("donnes") or {}).get(n, {}).get("enc")]
    F.vue["attend_analyse"] = None if versions else (c, d["n"])   # rafraichir la redessine dès que le coach l'a analysée
    if not versions:                                      # les mains et les résultats, sans attendre le coach
        with ui.column().classes("w-full gap-3 page-blanche").style(f"padding-right:{LARGEUR_PANNEAU}"):
            with ui.row().classes("w-full items-center gap-3 no-wrap rounded px-3 py-2").style("background:var(--bc-trefle-50)"):
                ui.icon("insights", size="24px").style("color:var(--bc-trefle-700)")
                if F.vue.get("sans_auto") == c or F.vue.get("auto_essai", (None,))[0] == c and not T.actif:   # arrêtée par vous, ou en panne
                    ui.label("Le coach n'a pas analysé cette donne.").classes("text-base grow")
                    ui.button("Analyser cette donne", on_click=lambda: F.demarrer([d["n"]])).props("outline no-caps dense").classes("px-3 shrink-0")
                else: ui.label("Le coach analyse la séance : ses conseils sur cette donne arrivent ici dans un moment.").classes("text-base")
            page_donne(d, moi.paires(data), moi.tour_de(data, d["n"]), recommandee(c, d), ma_table(c, d))
        with F.panneau_droit():
            F.tete_donne(d)
            if d.get("par"): ui.html(f"<div style='font-size:var(--fs-texte)'>{par_html(d)}</div>", sanitize=False)
        return
    if F.vue.get("version") not in versions: F.vue["version"] = "Expert" if "Expert" in versions else versions[0]
    a = (exp if F.vue["version"] == "Expert" else std)["donnes"][n]
    if F.vue["version"] == "Expert":                    # le conseil du coach avant l'avis de l'expert (même contrat)
        a = rapport.coach_pour_expert(d, a, (std or {}).get("donnes", {}).get(n))
        a = rapport.avec_texte_membres(a, exp["donnes"][n])   # ce que l'IA a écrit pour les membres, surligné, comme le
                                                        # rapport du développeur (l'utilisateur, 2026-12-13)
    repli = (std or {}).get("donnes", {}).get(n, {})   # l'expert reprend du programme ce qu'il n'écrit pas (cartes vues…)
    with ui.column().classes("w-full gap-3 page-blanche").style(f"padding-right:{LARGEUR_PANNEAU}"):   # une page du rapport (2027-01-02)
        page_analyse(d, a, repli, F.vue["version"], data, c, F.replis, F.retenir_page)
    with F.panneau_droit():
        F.tete_donne(d)
        if len(versions) > 1:                           # Coach | Expert, deux moitiés égales
            ui.toggle({v: NOM_VERSION[v] for v in versions}, value=F.vue["version"], on_change=lambda ev: (F.vue.update(version=ev.value), F.vue_analyse.refresh(), F.retenir_page())) \
                .props("no-caps spread toggle-color=primary").classes("w-full")
        else:
            ui.label("Analyse " + NOM_VERSION[F.vue['version']].lower().replace("coach", "du coach").replace("expert", "de l'expert")).classes("text-base font-bold")
        c_, decl = jouer.contrat(jouer.sequence(a["enc"], d["donneur"]), d["donneur"])
        lignes = [f"<b>Contrat recommandé</b> : {rouge(c_) if decl else 'passe générale'}" + (f" {SIEGE[decl]}" if decl else "")]
        e_ = a.get("entame")
        if isinstance(e_, dict) and e_.get("carte"):
            lignes.append(f"<b>Entame</b> : {rouge(e_['carte'])} ({SIEGE.get(e_.get('joueur'), e_.get('joueur', ''))})")
        if d.get("par"): lignes.append(par_html(d))
        ui.html("<div style='font-size:var(--fs-texte);line-height:1.6'>" + "<br/>".join(lignes) + "</div>", sanitize=False)
        if d.get("dm"): ui.html(dm_html(d), sanitize=False).classes("w-full")
        with ui.column().classes("w-full gap-2 mt-3"):    # sur papier pour un cours, ou une question
            ui.button("Imprimer cette donne", icon="print", on_click=lambda: F.imprimer_donne(c, d)).props("outline no-caps").classes("w-full")
            F.bouton_expert(c, d, True, analyse=True)
            if F.vue["version"] == "Standard":
                ui.button("Refaire l'analyse", icon="refresh", on_click=lambda: F.demarrer([d["n"]])).props("flat no-caps").classes("w-full")


def bouton_expert(c, d, fin_, analyse=False, pleine=True):
    """« Demander à l'expert », avec le ✦ vert de l'expert dans les rapports (l'utilisateur, 2026-11-13). pleine : sur
    toute la largeur, avec son texte (fin de donne, Analyse) ; sinon le ✦ seul, sur la ligne de l'Indice, le texte
    dans la bulle."""
    with ui.button(on_click=lambda: F.demander_expert(c, d, fin_, analyse=analyse)) \
            .props("outline no-caps" + ("" if pleine else " dense")).classes("w-full text-base" if pleine else "px-2") as b:
        ui.html(f"<span style='color:var(--bc-trefle-800);font-size:{18 if pleine else 20}px"   # le vert de l'expert (build_pdf.AVIS)
                f"{';margin-right:6px' if pleine else ''}'>✦</span>" + ("Demander à l'expert" if pleine else ""), sanitize=False)
    b.tooltip(("" if pleine else "Demander à l'expert : ") + "une question sur cette donne, ce que vous voyez"
              + ("" if fin_ else ", sans les mains cachées"))
    return b


def demander_expert(c, d, apres, analyse=False):
    """Écrit le fichier de la question (question_expert), copie le court message, et montre les trois gestes."""
    data = lire_seance(c) or {}
    p_ = None if analyse else (F.jeu.get("partie") if F.jeu.get("cle") == (c, d["n"]) else None)
    siege = (F.siege_pour(c, d) or "S") if analyse else F.jeu.get("siege") or "S"
    seq = [] if analyse else F.jeu["seq"] if apres else F.jeu["seq"][:F.jeu.get("affiche", len(F.jeu["seq"]))]
    contenu = question_expert.fichier(data, d, siege, seq, p_, apres, lire_analyses(c) if apres else (None, None),
                                      prenom_expert())
    try:
        F.question["f"] = question_expert.ecrire(c, contenu, d["n"], apres)
    except OSError:
        ui.notify("Le fichier pour l'expert n'a pas pu être écrit.", type="negative"); return
    F.question["message"] = question_expert.message(os.path.basename(F.question["f"]))
    ui.clipboard.write(F.question["message"])
    F.fenetre_question.refresh(); F.question_d.open()


def demander_qui(c):
    """Après le premier import, une fois : « Qui utilise J'ai bridge ? », parmi les joueurs de ce tournoi."""
    data = lire_seance(c) or {}
    noms_ = sorted({(j.get("nom") or "").strip() for v in (data.get("joueurs") or {}).values() for j in v} - {""}, key=str.lower)
    ecrire_etat(qui_demande=True)
    if not noms_: return
    F.qui_.update(noms=noms_, choix=None); F.fenetre_qui.refresh(); F.qui_d.open()


def c_est_moi():
    n_ = F.qui_["choix"]
    if not n_: return
    ecrire_etat(mon_nom=n_); retenir_licence(n_)
    if not moi.nom(): ecrire_etat(moi=n_)
    F.qui_d.close(); F.vue_seance.refresh(); F.resultats.refresh()
    try: F.ma_licence.refresh(); F.choix_moi.set_options(F.options_joueurs(moi.nom()), value=moi.nom() or "")
    except (NameError, AttributeError): pass
    ui.notify(f"Bonjour {question_expert.prenom_de(n_)} ! Vos tables sont maintenant surlignées.")


def imprimer_fiche(quoi):
    """La feuille de prévisions (« feuille »), la carte FFB complète (« ffb ») ou la fiche pour le partenaire
    (« partenaire ») en PDF, dans documents/, ouverte : de là on l'imprime ou on l'envoie."""
    try:
        f_ = {"feuille": fiche_conventions.pdf_feuille, "ffb": fiche_conventions.pdf_ffb,
              "partenaire": fiche_conventions.pdf_partenaire}[quoi]()
    except Exception:
        ui.notify("La fiche n'a pas pu être écrite.", type="negative"); return
    ouvrir(f_)
    ui.notify(f"La fiche est ouverte : imprimez-la depuis là. Elle est gardée dans {f_}", multi_line=True, timeout=8000)


def remettre_fiche():
    fiche_conventions.tout_remettre(); F.remettre_fiche_d.close()
    ui.notify("La carte est préremplie avec les choix standard du SEF 2024.")
    ui.navigate.reload()


def imprimer_donne(c, d):
    """La page de cette donne seule, en PDF (rapport.py --rapports --donne=N), ouverte dès qu'elle est prête."""
    if a_analyser(c):                                     # le PDF demande l'analyse de toute la séance
        ui.notify("Le coach analyse encore la séance : réessayez dans un moment."); return
    if not libre(): ui.notify("Un calcul est en cours : attendez qu'il se termine."); return
    T.__init__(0.0, "Impression"); T.genre = "imprimer"; T.seance = c; T.texte = f"Donne {d['n']} : préparation de la page"
    demarrer_travail(T, [os.path.join(ICI, "rapport.py"), c, "--rapports", f"--donne={d['n']}"]
                     + [f"--niveau={niveau_rapport()}"])
    ui.notify(f"La donne {d['n']} se prépare : le PDF s'ouvre dans un instant.")


def panneau_droit():
    """La barre de droite d'une donne, la même dans tous les modes : même largeur, même gris ; en haut, tete_donne. Renvoie
    la colonne, à remplir."""
    return ui.column().classes("gap-3 p-4 overflow-y-auto").style(
        f"position:fixed;top:var(--haut-panneau, {HAUTEUR_BARRE}px);right:0;bottom:0;width:{LARGEUR_PANNEAU};background:{GRIS_BARRE};"
        "border-left:1px solid var(--bc-tapis-200);z-index:1;overflow-x:hidden")


def brouillon_change():
    """Après un ajout ou un retrait : le compteur de la barre du haut, et les pages de la donne."""
    F.badge_brouillon.refresh()
    try: F.redessiner(); F.liste.refresh()
    except (NameError, AttributeError): pass


def brouillon_ajouter(c, n):
    k = brouillon.ajouter(c, n)
    ui.notify(f"Donne {n} ajoutée au Brouillon (donne {k} du Brouillon).")
    F.brouillon_change()


def brouillon_retirer(c, n):
    brouillon.retirer(c, n)
    if brouillon.est_brouillon(c): F.vue["entree"] = "seance"
    ui.notify("Donne retirée du Brouillon.")
    F.brouillon_change()


def menu_brouillon():
    """Le menu de « Brouillon », dans la barre du haut (l'utilisateur, 2026-12-27, au lieu d'un bouton dans la barre de
    Jouer) : ajouter la donne montrée (ou la retirer), ouvrir le Brouillon. Écrit à chaque ouverture : la donne change."""
    @ui.refreshable
    def contenu():
        c = F.choix["chemin"]; data = lire_seance(c) if c and os.path.isfile(c) else None
        e = F.entree_effective(data) if data and F.onglets.value in (F.o_donnes, "Donnes") else ""
        d = next((x for x in (data or {}).get("donnes", []) if f"d{x['n']}" == e and not x.get("a_completer")), None)
        def entree(icone, nom, aide, geste):
            with ui.menu_item(on_click=geste).classes("mode"):
                with ui.row().classes("items-center gap-3 no-wrap"):
                    ui.icon(icone, size="24px").classes("text-gray-700")
                    with ui.column().classes("gap-0"):
                        ui.label(nom).classes("nom"); ui.label(aide).classes("aide")
        if d and (brouillon.est_brouillon(c) or brouillon.numero_de(c, d["n"])):
            entree("remove_shopping_cart", f"Retirer la donne {d['n']}", "elle est dans le Brouillon", lambda: F.brouillon_retirer(c, d["n"]))
        elif d:
            entree("add_shopping_cart", f"Ajouter la donne {d['n']}", "pour préparer un cours", lambda: F.brouillon_ajouter(c, d["n"]))
        n = brouillon.nombre()
        entree("shopping_basket", "Ouvrir le Brouillon", f"{n} donne{'s' if n > 1 else ''}" if n else "il est vide", lambda: F.ouvrir_brouillon())
    with ui.menu().props("anchor='bottom right' self='top right'").classes("menu-modes") as m:
        contenu()
    m.on("before-show", contenu.refresh)


def ouvrir_brouillon():
    F.choisir(brouillon.assurer()); F.onglets.set_value(F.o_donnes)


NOMS = ("page_vide", "sans_seance", "redessiner", "vue_seance", "section_analyses", "vue_analyse", "bouton_expert", "demander_expert", "demander_qui", "c_est_moi", "imprimer_fiche", "remettre_fiche", "imprimer_donne", "panneau_droit", "brouillon_change", "brouillon_ajouter", "brouillon_retirer", "menu_brouillon", "ouvrir_brouillon",)   # rangés dans F par fenetre.construire
