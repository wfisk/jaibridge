# -*- coding: utf-8 -*-
"""L'éditeur de donnes (séances d'entraînement et tapées) et les versions d'un fichier.
Les noms de la page (état, fonctions de tous les modules de l'interface) sont dans F (interface.commun) :
fenetre.construire les y range à chaque ouverture de la page."""
from interface.commun import *  # noqa: F401,F403 — les outils communs et F


def page_versions(c):
    """Les versions gardées d'une séance modifiable, pour revenir en arrière."""
    vs = edition.versions(c)
    ui.label("Versions précédentes").classes("text-base font-bold mt-4")
    ui.label("Chaque modification est enregistrée aussitôt. Une copie de la séance est gardée avant les changements, "
             "au plus toutes les 10 minutes (les 20 dernières).").classes("text-base text-gray-700")
    if not vs: ui.label("Aucune pour l'instant.").classes("text-base text-gray-700")
    for v in vs[:20]:
        try: nb = len(edition.lire(v)["donnes"])
        except Exception: nb = 0
        with ui.row().classes("items-center gap-4"):
            ui.label(f"{quand(v)} · {nb} donne{'s' if nb > 1 else ''}").classes("text-base")
            ui.button("Restaurer", on_click=lambda v=v: F.restaurer(c, v)).props("flat dense no-caps")


def restaurer(c, v):
    if not libre(): ui.notify("Un calcul est en cours : attendez qu'il se termine."); return
    edition.restaurer(c, v); F.jeu["cle"] = None; ui.notify("Version restaurée ; la version d'avant est gardée elle aussi.")
    F.vue_seance.refresh(); F.barre_seance.refresh(); F.vue_analyse.refresh()


def editeur_donne(c, d):
    """La donne d'une séance modifiable : les quatre mains en champs (une couleur par champ), enregistrées à chaque
    changement ; donneur, vulnérabilité, compléter au hasard, supprimer."""
    n = d["n"]
    def change():                                      # la donne n'est plus la même : sa partie en cours dans Jouer est oubliée
        jouer.garder_en_cours(base_seance(c), n, None); jouer.garder_arrets(base_seance(c), n, [], []); F.jeu["cle"] = None; F.jeu["futur"] = None
    with ui.row().classes("items-center gap-4"):
        ui.select({s: SIEGE[s] for s in "NESO"}, value=d["donneur"], label="Donneur",
                  on_change=lambda e: (edition.regler(c, n, donneur=e.value), change(), maj(), resultat.refresh())).classes("w-32")
        ui.select(["Personne", "N-S", "E-O", "Tous"], value=d["vul"], label="Vulnérabilité",
                  on_change=lambda e: (edition.regler(c, n, vul=e.value), change(), maj(), resultat.refresh())).classes("w-36")
    ui.label("Tapez les cartes de chaque couleur (A R D V X 9 … 2, ou 10) ; une couleur vide est une chicane. "
             "Tout est enregistré dès que vous quittez un champ.").classes("text-base text-gray-700")
    tetes = {}

    def main_ed(s):
        with ui.column().classes("gap-1"):
            tetes[s] = ui.label("").classes("text-base font-bold text-gray-700")
            for k, coul in enumerate("♠♥♦♣"):
                v = d["mains"][s].split()[k]
                champ = ui.input(value="" if v == "-" else v).props(f'dense outlined prefix="{coul}"').classes("w-44")
                champ.on("blur", lambda e, s=s, k=k, champ=champ: poser(s, k, champ))
                champ.on("keydown.enter", lambda e, s=s, k=k, champ=champ: poser(s, k, champ))

    with ui.grid(columns="repeat(3, 190px)").classes("gap-3 items-start mt-2"):
        ui.label(""); main_ed("N"); ui.label("")
        main_ed("O"); centre = ui.label("").classes("text-base text-gray-700 whitespace-pre-line self-center"); main_ed("E")
        ui.label(""); main_ed("S"); ui.label("")
    msg = ui.label("").classes("text-base text-red-800")

    @ui.refreshable
    def resultat():                                   # la barre de droite : la donne et ses modes, « Terminer », le par
        dd = edition.donne_de(edition.lire(c), n)
        F.tete_donne(dd)
        if not dd.get("a_completer"):
            ui.button("Terminer", icon="check", on_click=lambda: F.terminer()).props("unelevated no-caps").classes("w-full text-base")
        else:
            ui.button("Compléter au hasard", icon="casino", on_click=lambda: completer()).props("unelevated no-caps").classes("w-full text-base")
        ui.button("Supprimer la donne", icon="delete", on_click=lambda: F.demander_suppression(c, n)).props("outline no-caps color=red").classes("w-full")
        if dd.get("par"): ui.html(f"<div style='font-size:var(--fs-texte)'>{par_html(dd)}</div>", sanitize=False)
    with F.panneau_droit(): resultat()

    def maj():
        dd = edition.donne_de(edition.lire(c), n)
        nb, doubles, restantes = edition.etat(dd)
        for s in "NESO":
            k = len(edition.cartes(dd["mains"][s]))
            tetes[s].text = f"{SIEGE[s]} · {edition.points(dd['mains'][s])} H · {k} carte{'s' if k > 1 else ''}"
        centre.text = "Donne complète" if nb == 52 and not doubles else \
            f"{52 - nb} cartes à placer :\n" + "\n".join(f"{c_} {' '.join(r) or '—'}" for c_, r in restantes.items())
        msg.text = ("En double : " + ", ".join(f"{c_}{r}" for c_, r in doubles)) if doubles else msg.text

    def poser(s, k, champ):
        dd = edition.donne_de(edition.lire(c), n); avant = dd.get("a_completer", False); mains = dict(dd["mains"])
        try:
            v = edition.poser_couleur(c, n, s, k, champ.value)
            champ.value = "" if v == "-" else v; msg.text = ""
        except ValueError as ex:
            msg.text = f"{SIEGE[s]}, {'♠♥♦♣'[k]} : {ex}"
        maj()
        if edition.donne_de(edition.lire(c), n)["mains"] != mains: F.vue["edition"] = n; change()   # reste ouverte une fois complète
        if avant != edition.donne_de(edition.lire(c), n).get("a_completer", False):   # complète, ou plus complète
            resultat.refresh(); F.barre_seance.refresh()

    def completer():
        try:
            edition.completer_au_hasard(c, n)
        except ValueError as ex:
            msg.text = str(ex); return
        F.vue["edition"] = n; change()
        F.vue_seance.refresh(); F.barre_seance.refresh()
    maj()


def modifier(c, n):
    """« Modifier la donne » : si elle a une analyse de l'expert, on prévient d'abord qu'elle sera mise de côté."""
    if edition.a_analyse_expert(c, n):
        F.confirmation_m.n = n; F.confirmation_m.open()
    else:
        F.ouvrir_editeur(n)


def ouvrir_editeur(n):
    if not libre(): ui.notify("Un calcul est en cours : attendez qu'il se termine."); return
    F.vue["edition"] = n; F.redessiner()


def modifier_quand_meme():
    F.confirmation_m.close(); F.ouvrir_editeur(F.confirmation_m.n)


def terminer():
    F.vue["edition"] = None; F.redessiner()            # le mode d'avant ; le coach refait l'analyse de la donne (analyser_seul)


def demander_suppression(c, n):
    garde = edition.importee(lire_seance(c) or {})      # un tournoi déverrouillé garde les numéros de ses étuis
    F.confirmation.n = n; F.confirmation_texte.text = f"Supprimer la donne {n} ? " + (
        "Les autres donnes gardent leur numéro." if garde else "Les donnes suivantes prendront le numéro d'avant.")
    F.confirmation.open()


def supprimer():
    c, n = F.choix["chemin"], F.confirmation.n
    F.confirmation.close()
    if not libre(): ui.notify("Un calcul est en cours : attendez qu'il se termine."); return
    edition.supprimer_donne(c, n); F.vue["edition"] = None; F.jeu["cle"] = None   # les numéros ont changé
    data = lire_seance(c)
    reste = [d["n"] for d in data["donnes"]] if data else []
    F.vue["entree"] = f"d{min([k for k in reste if k >= n] or [max(reste)])}" if reste else "seance"
    F.redessiner()


def ajouter():
    if not libre(): ui.notify("Un calcul est en cours : attendez qu'il se termine."); return
    n = edition.ajouter_donne(F.choix["chemin"])
    F.aller(f"d{n}")


def creer_vide():
    c = edition.nouvelle_seance()
    n = edition.ajouter_donne(c)
    F.choisir(c); F.onglets.set_value(F.o_donnes); F.aller(f"d{n}")


def vue_montree():
    """L'onglet Donnes réunit la séance, le jeu et l'analyse (l'utilisateur, 2026-12-27) : « jouer » (Jouer, Revoir,
    Options, Classement), « analyse » (Analyse, l'expert) ou « donnes » (la séance, les joueurs, une donne à modifier) ;
    None sur un autre onglet."""
    if F.onglets.value not in (F.o_donnes, "Donnes"): return None
    c = F.choix["chemin"]; data = lire_seance(c)
    if not data: return "donnes"
    e = F.entree_effective(data)
    if e in ("options", "classement"): return "jouer"
    if e == "expert": return "analyse"
    if not e.startswith("d"): return "donnes"
    return {"modifier": "donnes", "analyse": "analyse"}.get(F.mode_de(c, next(d for d in data["donnes"] if f"d{d['n']}" == e)), "jouer")


def sur_analyse():
    return F.vue_montree() == "analyse"


def sur_jouer():
    return F.vue_montree() == "jouer"


def sur_donnes():
    return F.vue_montree() == "donnes"


def sur_aide():
    return F.onglets.value in (F.o_aide, "Aide")


NOMS = ("page_versions", "restaurer", "editeur_donne", "modifier", "ouvrir_editeur", "modifier_quand_meme", "vue_montree", "terminer", "demander_suppression", "supprimer", "ajouter", "creer_vide", "sur_analyse", "sur_jouer", "sur_donnes", "sur_aide",)   # rangés dans F par fenetre.construire
