# -*- coding: utf-8 -*-
"""Le dessin de la table, partagé par le programme de bureau (src/interface/, NiceGUI) et le site (jaibridge-web,
Django) : le CSS des cartes et de la table, l'étui, les cartons d'enchères posés devant chaque joueur, les mains
cachées, la grille des enchères, le nom d'un joueur. Du HTML et du CSS seulement : ni NiceGUI ni Django, aucun état
de page ; ce que la page sait (le joueur qui réfléchit, le Stop, l'Alerte…) arrive en paramètre. Sorti de
interface/commun.py et interface/table.py le 2026-11-29, sans changer un caractère du HTML produit.
"""
import html as h_
import re  # noqa: F401 — gardé pour les fonctions déplacées

SIEGE = {"N": "Nord", "E": "Est", "S": "Sud", "O": "Ouest"}
COUL_BOITE = {"SA": "sa", "♠": "pique", "♥": "coeur", "♦": "carreau", "♣": "trefle"}   # les couleurs des cartons
ETUI = (135, 240, 30, 14)          # les côtés de l'étui (9:16), l'épaisseur des bandes, le texte
# l'étui en filigrane pendant le jeu de la carte : quelques nuances du feutre de la table, sans rouge ni vert
ETUI_PALE = {"fond": "var(--bc-feutre-600)", "bord": "var(--bc-feutre-500)", "rouge": "var(--bc-feutre-500)",
             "vert": "var(--bc-feutre-500)", "encre": "var(--bc-feutre-200)"}
LARGEUR_CARTON = {"bid": 89, "carre": 50}                  # .carton.bid, .carton.carre
VU_CARTON = {"bid": 58, "carre": 36}                       # ce qui dépasse d'un carton recouvert : son indice, ou son onglet
ORDRE_MAIN = "♠♥♣♦"                                        # noir, rouge, noir, rouge


CARTE_L, PAS_CARTE = 55, 33       # une carte (.carte, 55 px) et ce qu'en montre la suivante (55 − 22)
LIGNE_CARTES = 6                  # une ligne d'une main sur le côté : la place de six cartes, fixe ; au-delà, elles se serrent
LARGEUR_LIGNE = CARTE_L + (LIGNE_CARTES - 1) * PAS_CARTE
DENOMS = ["♣", "♦", "♥", "♠", "SA"]


def serrer(n):
    """Une ligne d'une main sur le côté : (style, classe). Sa largeur est fixe, celle de LIGNE_CARTES cartes ; au-delà,
    les cartes se chevauchent davantage, et leurs chiffres rapetissent quand il ne reste que peu de place (« serre »)."""
    if n <= LIGNE_CARTES: return "", ""
    pas = (LARGEUR_LIGNE - CARTE_L) / (n - 1)
    return f"--marge:{pas - CARTE_L:.1f}px", " serre" * (pas < 26)


def largeur_main(cartes, grande):
    """La largeur d'une main en ligne : chaque couleur 55 px + 33 par carte de plus (chaque carte déborde de −22 px,
    .carte), l'espace entre les couleurs et ce que dépasse la dernière."""
    groupes = [len(v) for v in cartes.values() if v]
    if not groupes: return 0
    g, fin = (30, 22) if grande else (26, 16)
    return sum(CARTE_L + (n - 1) * PAS_CARTE - 22 for n in groupes) + (len(groupes) - 1) * g + fin


def contenu_boite(seq_vues, donneur, siege, ok, tout_voir=False):
    """Ce que montre la boîte à enchères : (rangées, tout). Les enchères encore possibles, à partir du palier le plus
    bas, quatre paliers au plus (tout : tous les paliers sont montrés, sinon un bouton « Plus… »).
    Comme une vraie boîte : votre dernière enchère et tous les cartons en dessous sont sortis (posés sur la table) ;
    ceux que les enchères des autres ont dépassés restent, en gris pâle. rangées : [[(enchère, état)]], état « ok »,
    « depassee » ou « vide ». ok : les enchères possibles (jouer.legales)."""
    rang = lambda b: int(b[0]) * 5 + DENOMS.index(b[1:])
    i0 = "NESO".index(donneur)
    miennes = [b for k, b in enumerate(seq_vues) if "NESO"[(i0 + k) % 4] == siege and b and b[:1].isdigit()]
    sortis = rang(miennes[-1]) if miennes else 0
    legaux = sorted({int(b[0]) for b in ok if b[0].isdigit()})
    if not legaux: return [], True
    presents = [n for n in range(1, 8) if any(rang(f"{n}{den}") > sortis for den in DENOMS)]
    niveaux = [n for n in presents if n >= legaux[0] - 1]   # au plus un palier tout en gris au-dessus des cartons
    tout = tout_voir or len(niveaux) <= 4
    montres = niveaux if tout else niveaux[:4]
    return [[(f"{n}{den}", "ok" if f"{n}{den}" in ok else "depassee" if rang(f"{n}{den}") > sortis else "vide")
             for den in DENOMS] for n in montres], tout


def lettres(m):
    """Un mot écrit tout le long du bord du carton."""
    return "".join(f"<b>{c}</b>" for c in m)


def face(r):
    """Sur une carte à jouer, le dix s'écrit 10 (X dans les textes)."""
    return "<span class='dix'>10</span>" if r == "X" else r


CSS_CARTES = """
/* Les mesures de la table (l'utilisateur, 2026-11-16) : une seule proportion, celle de la carte (55 de large, 2:3 comme une vraie, coin de 6 px),
   et une seule échelle d'espaces, comme Bootstrap (0,25 / 0,5 / 1 / 1,5 / 3 rem). Le tapis fait huit cartes de côté, une
   main sur un côté quatre cartes de large, son coin quatre coins de carte. */
:root { --sp-1: .25rem; --sp-2: .5rem; --sp-3: 1rem; --sp-4: 1.5rem; --sp-5: 3rem;
  --carte-l: 55px; --carte-h: calc(var(--carte-l) * 3 / 2); --carte-r: 6px;   /* 2:3 (l'utilisateur, 2026-11-16) */
  --table-cote: calc(5 * var(--carte-h)); --table-large: calc(var(--table-cote) + 84px); --haut-mort: 100px;   /* la table : cinq hauteurs de carte de côté, carrée pendant les enchères (l'utilisateur, 2026-11-30, l'essai C) */
  --table-r: calc(4 * var(--carte-r)); }
/* La table de Jouer, Démo et Revoir : une boîte de taille fixe (--W × --H : le tapis le plus large, deux côtés, le tapis le
   plus haut, une rangée de cartes en haut et en bas), mise à l'échelle par le CSS seul de la place que lui laisse la
   fenêtre (.zone-table, un conteneur : 100cqw × 100cqh). tan(atan2(a, b)) donne le nombre a / b. Rien ne se mesure : la
   table ne change pas de taille quand les mains se vident (elle tremblait en fin de donne avec l'ancien script). */
@property --echelle { syntax: '<number>'; inherits: true; initial-value: 1; }
/* la colonne de la table remplit la fenêtre : 109 px = la barre du haut et la marge de la page (53) + les marges du bas (56) */
div:has(> .zone-table) { height: calc(100dvh / var(--zoom, 1) - 109px); }
.zone-table { flex: 1 1 0; min-height: 200px; container-type: size; overflow: hidden; --cotes: calc(2 * var(--carte-l)); }
.zone-table.ouverte { --cotes: calc(4 * var(--carte-l)); }   /* les mains des côtés visibles */
.cadre-table { --W: calc(var(--table-large) + 2 * var(--cotes) + 2 * var(--sp-2));
  --H: calc(var(--table-cote) + var(--haut-mort) + 2 * var(--carte-h) + 2 * var(--sp-3) + var(--sp-2));
  --echelle: clamp(.45, min(tan(atan2(100cqw, var(--W))), tan(atan2(100cqh, var(--H)))), 2.4);
  width: calc(var(--W) * var(--echelle)); height: calc(var(--H) * var(--echelle)); margin: 0 auto; }
.ajuste { width: var(--W); height: var(--H); transform: scale(var(--echelle)); transform-origin: 0 0; }
.grille-table { width: 100%; height: 100%; display: grid; align-items: center; column-gap: var(--sp-2); row-gap: var(--sp-3);
  grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); grid-template-rows: minmax(0, 1fr) auto auto; }
.grille-table > .rang-haut, .grille-table > .rang-bas { grid-column: 1 / 4; }
.grille-table > .rang-haut { align-self: end; }              /* la main du haut contre la table, l'espace libre au-dessus */
.grille-table > .rang-bas { align-self: start; }
.grille-table > .rang-bas.en-retrait { margin-top: var(--sp-2); }   /* votre main, un peu en retrait de la table */
.grille-table .nom-joueur.deux { white-space: normal; }      /* un long nom sur un côté passe à la ligne */
/* la place d'une main : une carte de haut au moins (un éventail de dos, 60 px de large, sur un côté), quatre rangées quand
   les mains des côtés sont visibles ; vide, elle garde sa taille */
.emplacement { display: flex; min-height: var(--carte-h); }
.main-cote { position: relative; }                       /* un côté : la main centrée sur la table, son nom au-dessus */
.main-cote > .nom-cote { position: absolute; bottom: calc(100% + var(--sp-2)); left: 0; }   /* le nom et la main : liés (2) */
.items-end > .main-cote > .nom-cote { left: auto; right: 0; text-align: right; }   /* à gauche de la table : le nom finit au bord de la main, il ne passe pas sous la table (« Donneur ») */
.emplacement.haut { align-items: flex-end; } .emplacement.bas { align-items: flex-start; }
.emplacement.gauche, .emplacement.droite { min-width: 60px; align-items: center; }
/* les mains des côtés montrées : leurs couleurs se chevauchent de haut en bas, chaque rangée laisse voir le rang et la
   couleur de ses cartes et un peu plus (--vu-rangee sur la hauteur d'une carte, bordure comprise ; l'utilisateur,
   2026-11-29 : la place gagnée revient aux cartes) */
.zone-table.ouverte { --vu-rangee: 66px; --carte-pleine: calc(var(--carte-h) + 6px); }
.zone-table.ouverte .emplacement.gauche, .zone-table.ouverte .emplacement.droite {
  min-height: calc(var(--carte-pleine) + 3 * var(--vu-rangee)); min-width: calc(4 * var(--carte-l)); }
/* les quatre mains montrées : sans panneau derrière (essayés le 2026-11-29, retirés le 2026-11-30 : la place entre les
   mains, leur chevauchement et l'ombre des cartes suffisent à les séparer, et l'on garde un dessin sobre) ;
   la table garde sa taille du début à la fin (l'utilisateur, 2026-11-30 : les mêmes proportions partout) */
.zone-table.ouverte .emplacement.gauche > .nicegui-column > * + *,
.zone-table.ouverte .emplacement.droite > .nicegui-column > * + * { margin-top: calc(var(--vu-rangee) - var(--carte-pleine) - var(--sp-1)); }
::-webkit-scrollbar { width: 14px; height: 14px; background: transparent; }
::-webkit-scrollbar-thumb { background: var(--bc-tapis-300); border-radius: 7px; border: 2px solid transparent; background-clip: padding-box; }
::-webkit-scrollbar-thumb:hover { background-color: var(--bc-tapis-400); }
::-webkit-scrollbar-track, ::-webkit-scrollbar-corner { background: transparent; }
* { scrollbar-color: var(--bc-tapis-300) transparent; }
.entree-barre { width: 100%; justify-content: flex-start; border-radius: 8px; padding: 4px 12px; font-weight: 400;
  color: var(--bc-tapis-900); min-height: 32px; }
.entree-barre.choisie { background: var(--bc-tapis-200); font-weight: 600; }
.entree-barre .q-btn__content { text-align: left; justify-content: flex-start; line-height: 1.3; padding: 2px 0; }
.entree-barre.aide-sujet { height: auto; min-height: 32px; padding-top: 6px; padding-bottom: 6px; flex-shrink: 0; }   /* un sujet sur deux lignes ne déborde pas */
.carte { width: var(--carte-l); height: var(--carte-h); margin-right: -22px; padding: 2px 4px; background: var(--bc-blanc); border: 1px solid var(--bc-tapis-300);
  border-radius: 6px; font-size: 26px; line-height: 1; font-weight: 700; color: var(--bc-tapis-900);
  box-shadow: 0 1px 3px rgba(0,0,0,.25); }   /* une ombre légère : chaque carte se détache (l'utilisateur, 2026-11-29) */
/* la couleur sous le rang, un peu plus petite que lui : 87,5 %, le « small » de Bootstrap (l'utilisateur, 2026-11-30 ;
   75 %, la proportion d'une vraie carte, essayé d'abord) */
.carte .enseigne { font-size: .875em; }   /* une seule taille partout :
   les mains, le mort, le pli (l'utilisateur, 2026-11-11) ; le bloc de la table grandit avec la fenêtre (.cadre-table).
   Le rang et la couleur en 26 px (20 avant), toujours en haut à gauche, dans la part visible d'une carte recouverte
   (33 px) : lisibles à plus de 70 ans (l'utilisateur, 2026-11-29) */
.carte .dix { letter-spacing: -2px; margin-left: -1px; }   /* le 10 tient dans la part visible */
.carte.r { color: var(--bc-coeur-600); }
.carte { position: relative; }
.carte .dm { position: absolute; left: -6px; top: -12px; min-width: 26px; padding: 1px 5px;   /* le coin visible, même recouverte */
  border-radius: 9px; font-size: 15px; font-weight: 800; color: var(--bc-blanc); text-align: center; line-height: 1.25; z-index: 2;
  box-shadow: 0 0 0 2px var(--bc-blanc); }   /* démonstration, double mort : les levées du déclarant avec cette carte */
.carte .dm.mieux { background: var(--bc-trefle-700); } .carte .dm.moins { background: var(--bc-coeur-600); }
.carte.jouable { cursor: pointer; }
.tapis .carte:not(.jouable), .dos { cursor: default; }   /* une carte qu'on ne joue pas, une main de dos : rien ne s'y passe (2026-11-18) */   /* sans couleur : rien ne dit quelles cartes sont permises (comme à la table) */
.carte.secoue { animation: secoue .45s ease-in-out; border-color: var(--bc-coeur-600); }   /* une carte qui ne peut pas être jouée */
@keyframes secoue { 0%, 100% { transform: translateX(0); } 20%, 60% { transform: translateX(-7px); } 40%, 80% { transform: translateX(7px); } }
.carte.jouable:hover { transform: translateY(-6px); }
.tableau-seances { display: grid; width: 100%; align-items: center; column-gap: 12px; padding: 0 6px; min-height: 30px;   /* Ouvrir une séance, */
  grid-template-columns: 20px minmax(0, 1fr) 128px 112px 52px minmax(0, .6fr) 92px 28px; font-size: var(--fs-liste);   /* comme l'Explorateur */
  color: var(--bc-tapis-900); border: 1px solid transparent; }
.entete-seances { min-height: 30px; font-size: var(--fs-petit); color: var(--bc-tapis-700); border-bottom: 1px solid var(--bc-tapis-200); }
.entete-seances > * { padding: 0 2px; } .entete-seances > :hover { color: var(--bc-tapis-900); }
.entete-seances > .actif { font-weight: 700; color: var(--bc-tapis-900); }
.entete-seances > :nth-child(5), .entete-seances > :nth-child(7) { text-align: right; }
.ligne-seance { cursor: pointer; }
.liste-seances { container-type: inline-size; }
@container (max-width: 820px) {   /* texte grand ou fenêtre étroite : la colonne Type s'efface, le nom garde sa place */
  .liste-seances .tableau-seances { grid-template-columns: 20px minmax(0, 1fr) 128px 0 44px minmax(0, .6fr) 92px 28px; }
  .liste-seances .tableau-seances > :nth-child(4) { visibility: hidden; overflow: hidden; } }
.encheres-reco > :last-child { flex: 1 1 280px; min-width: 260px; }
.ligne-seance:hover { background: var(--bc-pique-50); border-color: var(--bc-pique-100); }   /* la ligne sous la souris */
.ligne-seance.ouverte { background: var(--bc-pique-100); border-color: var(--bc-pique-300); }   /* la séance ouverte : sélectionnée */
.ligne-seance .icone-seance { color: var(--bc-tapis-600); }
.ligne-seance .titre-seance { color: var(--bc-tapis-900); }
.groupe-seances { display: flex; align-items: center; gap: 4px; margin: 10px 0 2px; padding: 0 2px; font-size: var(--fs-texte);
  color: var(--bc-pique-800); }
.groupe-seances .trait { flex: 1; height: 1px; background: var(--bc-tapis-200); margin-left: 8px; }
.groupe-seances:hover { color: var(--bc-pique-600); }
.ligne-seance .poubelle { opacity: 0; transition: opacity .15s; }      /* la corbeille seulement sur la ligne survolée */
.ligne-seance:hover .poubelle, .ligne-seance .poubelle:focus-visible { opacity: 1; }
.carte.terne { background: var(--bc-tapis-100); border-color: var(--bc-tapis-200); color: var(--bc-tapis-400); }   /* pas jouable : terne mais opaque,
   les cartes en dessous ne se voient pas au travers */
.carte.r.terne { color: var(--bc-coeur-300); }
.colonne-mort .carte { margin-right: 0; }
.colonne-mort > * + * { margin-top: calc(26px - var(--carte-h)); }   /* chaque carte montre 26 px de la précédente (PAS_COLONNE) */
.ligne-mort > :last-child .carte { margin-right: 0; }   /* le mort sur un côté : une ligne par couleur, chevauchée comme une main
   (chaque carte est seule dans son enveloppe : c'est la dernière enveloppe de la ligne qui compte) */
.nom-joueur { display: flex; align-items: center; gap: 6px; font-size: calc(18px / max(var(--echelle, 1), .75)); color: var(--bc-tapis-800);
  white-space: nowrap; }   /* la table rapetisse (--echelle) : le nom grandit d'autant, d'un tiers au plus, pour rester lisible */
.nom-joueur.tour { color: var(--bc-tapis-900); font-weight: 700; text-decoration: underline 3px var(--bc-trefle-700); text-underline-offset: 5px; }
.nom-joueur.tour.pense-doux { text-decoration: none; animation: doux 1.4s ease-in-out infinite; }   /* un robot réfléchit */
@keyframes doux { 50% { opacity: .45; } }
.nom-joueur .siege-lbl { font-weight: 800; letter-spacing: .5px; color: var(--bc-tapis-900); }
/* la place écrite comme sur l'étui (le site, l'utilisateur 2026-11-29 : l'étui quitte la table au premier carton) : en
   capitales, blanc sur rouge si son camp est vulnérable, sur vert sinon ; le donneur « Donneur », en couleur sur blanc */
.siege-lbl.bande { display: inline-block; padding: 1px 10px; border-radius: 5px; color: var(--bc-blanc) !important;
  background: var(--bc-success); border: 2px solid var(--bc-success); }
.siege-lbl.bande.vul { background: var(--bc-danger); border-color: var(--bc-danger); }
.siege-lbl.bande.donneur { background: var(--bc-blanc); color: var(--bc-success) !important; }
.siege-lbl.bande.donneur.vul { color: var(--bc-danger) !important; }
/* à qui le tour : sa place et son nom ensemble sur un fond jaune plein, sans halo (le texte reste net ; l'utilisateur,
   2026-11-14). Le fond déborde de 8 px de chaque côté (marge négative) : le texte ne bouge pas quand il s'allume */
.nom-joueur { padding: 2px 8px; margin: 0 -8px; border-radius: 6px; transition: background .2s; }
.nom-joueur.a-jouer { background: var(--bc-jaune-200); color: var(--bc-tapis-900); }
.nom-joueur.a-jouer .siege-lbl { color: var(--bc-tapis-900); }
.nom-joueur.deux { display: block; line-height: 1.2; }   /* à l'ouest, aligné contre la table (à droite) */
.enc-sens { position: relative; cursor: pointer; text-decoration: underline dotted var(--bc-tapis-400); text-underline-offset: 4px; }
.enc-sens .bulle { display: none; position: absolute; top: calc(100% + 4px); left: 0; z-index: 30; width: 230px; padding: 8px 10px;
  background: var(--bc-blanc); border: 1px solid var(--bc-tapis-200); border-radius: 8px; box-shadow: 0 4px 14px rgba(0,0,0,.18); text-align: left;
  font-size: 16px; line-height: 1.35; font-weight: 400; color: var(--bc-tapis-900); white-space: normal; }
.enc-sens.c1 .bulle { left: -60px; } .enc-sens.c2 .bulle { left: auto; right: -60px; } .enc-sens.c3 .bulle { left: auto; right: 0; }
.enc-sens:hover .bulle, .enc-sens.ouverte .bulle { display: block; }
.dite { position: relative; display: inline-block; }        /* une enchère de la grille : ses marques au coin, sans l'élargir */
.marques { position: absolute; left: calc(100% + 1px); top: -3px; display: flex; gap: 1px; }
.marques i { font-style: normal; font-weight: 700; font-size: 11px; line-height: 15px; width: 15px; text-align: center; border-radius: 4px; color: var(--bc-blanc); background: var(--bc-pique-700); }
.marques i.m-s { background: var(--bc-coeur-600); } .carton .marques i { font-size: 13px; line-height: 18px; width: 18px; border: 1px solid var(--bc-blanc); }
.carte.gagnante { box-shadow: 0 0 0 2px var(--bc-jaune-400), 0 0 14px color-mix(in srgb, var(--bc-jaune-400) 55%, transparent); transform: translateY(-3px);
  transition: box-shadow .3s, transform .3s; }   /* la carte qui gagne le pli : une lueur dorée, discrète */
.carte.vers-bas { animation: vers-bas .45s ease-in forwards; } .carte.vers-haut { animation: vers-haut .45s ease-in forwards; }
.carte.vers-gauche { animation: vers-gauche .45s ease-in forwards; } .carte.vers-droite { animation: vers-droite .45s ease-in forwards; }
@keyframes vers-bas { to { transform: translateY(150px) scale(.3); opacity: 0; } }
@keyframes vers-haut { to { transform: translateY(-150px) scale(.3); opacity: 0; } }
@keyframes vers-gauche { to { transform: translateX(-170px) scale(.3); opacity: 0; } }
@keyframes vers-droite { to { transform: translateX(170px) scale(.3); opacity: 0; } }
/* la carte qui a commencé le pli : rien (bord noir puis petite flèche essayés, pas compris : l'utilisateur, 2026-11-11) */
.carte-sens { position: relative; cursor: help; pointer-events: auto; }   /* le pli est dans un calque sans souris : la bulle s'ouvre quand même */
.etiquette-signal { position: absolute; white-space: nowrap; z-index: 5; padding: calc(2px / var(--echelle, 1)) calc(8px / var(--echelle, 1));
  background: var(--bc-blanc); color: var(--bc-tapis-900); border: 1px solid var(--bc-tapis-300); border-radius: 6px;
  font-size: calc(16px / var(--echelle, 1)); font-weight: 600; line-height: 1.3; box-shadow: 0 2px 6px rgba(0,0,0,.15); }
/* l'étiquette hors de la croix du pli : au-dessus de la carte du haut, dessous pour les autres (sur un côté, à côté de la
   carte, elle couvrait la main de ce joueur : 2026-11-22) */
.etiquette-signal.e-bas { top: calc(100% + 4px); left: 50%; transform: translateX(-50%); }
.etiquette-signal.e-gauche { top: calc(100% + 4px); left: 0; }      /* vers le milieu de la table, jamais sur la main */
.etiquette-signal.e-droite { top: calc(100% + 4px); right: 0; }
.etiquette-signal.e-haut { bottom: calc(100% + 4px); left: 50%; transform: translateX(-50%); }
.carte-sens .bulle { display: none; position: absolute; top: calc(100% + 6px); left: 50%; transform: translateX(-50%); z-index: 40;
  width: calc(240px / var(--echelle, 1)); padding: calc(8px / var(--echelle, 1)) calc(10px / var(--echelle, 1));
  background: var(--bc-blanc); border: 1px solid var(--bc-tapis-200); border-radius: 8px; box-shadow: 0 4px 14px rgba(0,0,0,.18);
  font-size: calc(16px / var(--echelle, 1)); line-height: 1.35; font-weight: 400; color: var(--bc-tapis-900); white-space: normal; }
  /* dans la table mise à l'échelle (.cadre-table, --echelle), la bulle garde sa vraie taille : 16 px à l'écran */
.carte-sens:hover .bulle, .carte-sens.ouverte .bulle { display: block; }
.carte.vide { width: 28px; border: none; background: none; margin-right: 0; padding: 4px 0 3px 6px; color: var(--bc-tapis-300); }   /* une chicane : la couleur
   en gris pâle, là où elle serait sur une carte, sous le rang (invisible) : alignée sur les autres couleurs (l'utilisateur, 2026-11-13) */
.carte.vide .rang-vide { visibility: hidden; }
.eventail .groupe { margin-right: 26px; }
.eventail .groupe:last-child { margin-right: 16px; }
.groupe.colonne .carte, .ligne-mort .carte { margin-right: var(--marge, -22px); }   /* serrer() : une longue couleur */
.groupe.colonne.serre .carte, .ligne-mort.serre .carte { font-size: 16px; padding-left: 3px; }
.groupe.colonne > :last-child .carte { margin-right: 0; }
.ajuste .carte { position: relative; z-index: 1; }      /* sur la table, les cartes passent au-dessus de l'étui en filigrane */
.groupe.colonne .dix { letter-spacing: -1px; }             /* le 10 tient dans la part visible de la carte */  /* sinon la ligne paraît plus courte : à gauche, elle passerait sous la table */
.dos { width: 32px; height: 46px; border-radius: 4px; border: 2px solid var(--bc-blanc); outline: 1px solid var(--bc-pique-200);
  background: repeating-linear-gradient(45deg, var(--bc-pique-300) 0 3px, var(--bc-pique-200) 3px 6px); }
.plis-gardes { display: flex; align-items: center; min-height: 30px; }
.plis-gardes .dos { width: 20px; height: 28px; border-width: 1px; border-radius: 3px; flex: none; }
.plis-gardes .dos.couche { width: 28px; height: 20px; }   /* comme en duplicate : vers le partenaire gagné, en travers perdu */
.plis-gardes .dos + .dos { margin-left: -9px; }           /* chaque carte posée en partie sur la précédente */
.plis-gardes .dos[onclick] { pointer-events: auto; cursor: pointer; }   /* la dernière carte : voir le dernier pli */
.plis-gardes .dos:not(.gagne) { background: var(--bc-tapis-200); outline-color: var(--bc-tapis-300); }   /* perdu : gris uni, pas le dos des mains cachées */
.plis-gardes .dos.gagne { background: repeating-linear-gradient(45deg, var(--bc-trefle-600) 0 3px, var(--bc-trefle-500) 3px 6px); outline-color: var(--bc-trefle-800); }
.plis-gardes.colonne { flex-direction: column; min-height: 0; min-width: 30px; }
.compte-plis { position: absolute; left: calc(100% + 8px); top: 50%; transform: translateY(-50%); min-width: 24px; height: 24px;
  padding: 0 6px; border-radius: 12px; background: var(--bc-trefle-600); color: var(--bc-blanc); font-size: 15px; font-weight: 700; line-height: 24px;
  text-align: center; box-sizing: border-box; }   /* hors de la rangée : elle reste centrée */
.plis-gardes.colonne .dos + .dos { margin-left: 0; margin-top: -9px; }
.plis-gardes.colonne .compte-plis { left: 50%; top: calc(100% + 8px); transform: translateX(-50%); }   /* sous la colonne */
.compte-plis.autre { background: var(--bc-coeur-600); }
/* la levée qui vient d'être gagnée : le cercle reste, l'ancien nombre monte et sort, le nouveau monte à sa place */
.compte-plis.roule { overflow: hidden; }
.compte-plis .pile { display: block; animation: compte-monte .45s ease-out forwards; }
.compte-plis .pile span { display: block; height: 24px; }
@keyframes compte-monte { from { transform: translateY(0); } to { transform: translateY(-24px); } }   /* les levées de l'autre camp en rouge, les vôtres en vert (l'utilisateur, 2026-11-11) */
.plis-gardes.adverse .dos.gagne { background: repeating-linear-gradient(45deg, var(--bc-coeur-600) 0 3px, var(--bc-coeur-500) 3px 6px); outline-color: var(--bc-coeur-800); }
.main-grande .groupe { margin-right: 30px; }
.main-grande .groupe:last-child { margin-right: 22px; }   /* juste ce que dépasse la dernière carte : le trait s'arrête avec elle */
/* à vous d'enchérir ou de jouer : les cartes à jouer (votre main, ou le mort quand vous en jouez) luisent en jaune ;
   ni les noms ni les mains des robots (l'utilisateur, 2026-11-11) */
/* le mort s'étale (l'utilisateur, 2026-11-30) : la table grandit d'abord jusqu'à sa taille du jeu de la carte (depuis
   --table-cote-encheres, sa taille pendant les enchères, quand la page la donne), puis le mort
   pose ses couleurs une à une, l'atout d'abord, comme à la table */
.tapis.grandit-h { animation: tapis-grandit-h .7s ease-out; }
.tapis.grandit-l { animation: tapis-grandit-l .7s ease-out; }
@keyframes tapis-grandit-h { from { height: var(--table-cote-encheres, var(--table-cote)); width: var(--table-cote-encheres, var(--table-cote)); } }
@keyframes tapis-grandit-l { from { width: var(--table-cote-encheres, var(--table-cote)); height: var(--table-cote-encheres, var(--table-cote)); } }
.mort-table.pose > * { animation: pose-mort .45s ease-out both; }
.mort-table.pose-gauche > *, .mort-table.pose-droite > * { animation-name: pose-mort-cote; }
.mort-table.pose > :nth-child(1) { animation-delay: .8s; } .mort-table.pose > :nth-child(2) { animation-delay: 1.15s; }
.mort-table.pose > :nth-child(3) { animation-delay: 1.5s; } .mort-table.pose > :nth-child(4) { animation-delay: 1.85s; }
@keyframes pose-mort { from { opacity: 0; transform: translateY(-36px); } to { opacity: 1; transform: none; } }
@keyframes pose-mort-cote { from { opacity: 0; transform: scale(.85); } to { opacity: 1; transform: none; } }
/* le mort sur la table, une couleur toute jouée : sa place reste, de la taille d'une carte, un contour léger et la couleur
   (l'utilisateur, 2026-11-30 : le contour vert doit avoir la taille d'une carte) */
.mort-table .carte.vide { width: var(--carte-l); height: var(--carte-h); margin-right: 0; padding: 2px 4px; box-sizing: border-box;
  border: 1px dashed color-mix(in srgb, var(--bc-blanc) 45%, transparent); border-radius: 6px; background: none; box-shadow: none;
  color: color-mix(in srgb, var(--bc-blanc) 55%, transparent); }
.mort-table .carte.vide .rang-vide { visibility: hidden; }
.main-grande.a-vous { filter: drop-shadow(0 0 6px color-mix(in srgb, var(--bc-jaune-300) 90%, transparent)); }
.mort-table.a-vous { filter: drop-shadow(0 0 7px color-mix(in srgb, var(--bc-trefle-200) 95%, transparent)); }   /* sur le feutre, une lueur vert clair (l'utilisateur, 2026-11-30) */
/* à qui le tour (vous ou un joueur du programme) : un petit triangle sur le bord de la table, tourné vers ce joueur */
.fleche-tour { position: absolute; width: 0; height: 0; z-index: 4; pointer-events: none; }
.fleche-tour.bas { bottom: -10px; left: 50%; transform: translateX(-50%); border: 9px solid transparent; border-bottom: 0;
  border-top: 10px solid var(--q-primary); }
.fleche-tour.haut { top: -10px; left: 50%; transform: translateX(-50%); border: 9px solid transparent; border-top: 0;
  border-bottom: 10px solid var(--q-primary); }
.fleche-tour.gauche { left: -10px; top: 50%; transform: translateY(-50%); border: 9px solid transparent; border-left: 0;
  border-right: 10px solid var(--q-primary); }
.fleche-tour.droite { right: -10px; top: 50%; transform: translateY(-50%); border: 9px solid transparent; border-right: 0;
  border-left: 10px solid var(--q-primary); }
.onglet.eteint { background: var(--bc-tapis-200) !important; color: var(--bc-tapis-400) !important; }
.onglet.indice { background: var(--bc-blanc); color: var(--bc-trefle-700); display: flex; align-items: center; gap: 2px; }
.sa { color: var(--bc-tapis-900); background: var(--bc-tapis-100); } .pique { color: var(--bc-pique-800); background: var(--bc-pique-100); }
.coeur { color: var(--bc-coeur-600); background: var(--bc-coeur-100); } .carreau { color: var(--bc-carreau-500); background: var(--bc-jaune-50); }
.trefle { color: var(--bc-trefle-600); background: var(--bc-trefle-100); }
/* les cartons d'enchères posés sur la table, comme de vrais cartons de boîte à enchères : dessinés à l'endroit pour qui les
   lit en face (.face), retournés pour celui qui les pose ; chaque joueur les pose de gauche à droite devant lui (.cadre,
   tourné selon sa place), le dernier sur le précédent : on voit encore la bande de droite (pour le lecteur) des autres */
.cadre { position: absolute; transform-origin: 0 100%; display: flex; align-items: flex-end; }
.pile { display: flex; align-items: flex-end; }
.carton { position: relative; flex: none; }
.carton .face { position: absolute; inset: 0; transform: rotate(180deg); border-radius: 5px;
  box-shadow: 0 0 3px rgba(0,0,0,.25); }   /* une ombre égale de tous côtés : les cadres tournent */
.carton.derniere .face { box-shadow: 0 0 9px 1px rgba(0,0,0,.32); }   /* la dernière enchère de chacun ressort un peu */
/* posés sur la table comme les vrais : tournés d'un quart de tour par rapport à la boîte. Vu du lecteur (.face) : les
   enchères plus larges que hautes, le niveau et la couleur sur la bande de droite ; PASS, X, XX presque carrés, le
   nom le long du bord droit, l'onglet (sans texte) sur le bord gauche. La bande de droite reste visible sous le suivant */
.carton.bid { width: 89px; height: 50px; }   /* 16:9 (l'utilisateur, 2026-11-16) */ .carton.bid .face { background: var(--bc-blanc); border: 1px solid var(--bc-tapis-300); }
.carton.bid .grand { position: absolute; right: 5px; top: 0; bottom: 0; display: flex; align-items: center;
  font-weight: 700; line-height: 1; }                     /* le niveau, la couleur à sa droite : « 1♦ » sur une ligne */
.carton.bid .grand b { font-size: 26px; } .carton.bid .grand i { font-style: normal; font-size: 24px; margin-left: 1px; }
.carton.bid .grand i.sa { font-size: 26px; font-weight: 700; background: none; margin-left: 1px; }   /* SA de la taille du chiffre */
.carton.bid.sa .grand { color: var(--bc-tapis-900); } .carton.bid.pique .grand { color: var(--bc-pique-800); }
.carton.bid.coeur .grand { color: var(--bc-coeur-600); } .carton.bid.carreau .grand { color: var(--bc-carreau-500); }
.carton.bid.trefle .grand { color: var(--bc-trefle-600); }
.carton.carre { width: 50px; height: 50px; }   /* carrés, avec leur onglet (l'utilisateur, 2026-11-16) */ .carton.carre .face { color: var(--bc-blanc); border: 2px solid var(--bc-blanc); box-shadow: 0 1px 4px rgba(0,0,0,.45); }   /* le bord blanc sépare deux cartons pareils, et le PASS vert du feutre vert (2026-11-30) */
.carton .tab { position: absolute; left: -10px; top: 6px; width: 10px; min-height: 20px;
  border-radius: 3px 0 0 3px; background: inherit; border: 2px solid var(--bc-blanc); border-right: 0; }
.carton .tab.gauche { top: auto; bottom: 6px; }
.carton .base { position: absolute; right: 3px; top: 3px; bottom: 3px; width: 22px; display: flex; flex-direction: column;
  align-items: center; justify-content: space-between; font-weight: 800; line-height: 1; }
.carton .base b { writing-mode: vertical-rl; }            /* chaque lettre tournée : le mot se lit le long du bord droit */
.carton .base.mot { font-size: 13px; } .carton .base.croix { font-size: 22px; justify-content: space-around; }
.carton .base.croix b + b { margin-top: -2px; }
.carton.passe .face { background: var(--bc-trefle-600); } .carton.contre .face { background: var(--bc-coeur-600); }
.carton.surcontre .face { background: var(--bc-pique-700); } .carton.stop .face { background: var(--bc-coeur-600); }
.carton.alerte .face { background: var(--bc-pique-700); }
.carton:not(.derniere) .face { filter: saturate(.75) brightness(1.04) contrast(.88); }   /* les précédentes un peu effacées, sans cadre */
.carton[data-sens] { cursor: help; }
.carton .marques { right: 0; top: -9px; }                 /* au coin, sur la part du carton qui reste visible sous le suivant */
.cadre.droit .carton .marques { right: auto; left: 57px; transform: translateX(-100%); } .cadre.droit .carton.carre .marques { left: 34px; }
.bulle-carton { position: fixed; z-index: 50; display: none; max-width: 320px; padding: 8px 12px; border-radius: 8px;
  background: var(--bc-blanc); color: var(--bc-tapis-900); border: 1px solid var(--bc-tapis-200); font-size: 16px; line-height: 1.35;
  box-shadow: 0 4px 14px rgba(0,0,0,.25); pointer-events: none; }   /* le sens d'un carton, à l'endroit, au-dessus de la table */
.cadre .a-part { margin-right: 14px; }      /* Stop et Alerte : posés à gauche de la rangée, pas parmi les enchères */
/* droites (l'utilisateur, 2026-11-30) : les cartons du haut et du bas à l'endroit pour qui regarde l'écran, de gauche à
   droite ; l'indice (le niveau et la couleur ; PASS, X, XX écrits en travers) passe à gauche, la part qui reste visible
   sous le carton suivant, l'onglet à droite. Ceux des côtés restent tournés d'un quart de tour */
.cadre.droit .carton .face { transform: none; }
.cadre.droit .carton.bid .grand { right: auto; left: 6px; }
.cadre.droit .carton .base { right: auto; left: 4px; top: auto; bottom: 6px; width: auto; flex-direction: row; gap: 0; }
.cadre.droit .carton .base b { writing-mode: horizontal-tb; }
.cadre.droit .carton .base.croix { bottom: 10px; }
.cadre.droit .carton .tab { left: auto; right: -10px; border-radius: 0 3px 3px 0; border-right: 2px solid var(--bc-blanc); border-left: 0; }
.cadre.droit .carton .tab.gauche { top: 6px; bottom: auto; }
.cadre.droit.haut .carton.arrive-bas { animation-name: arrive-haut; }
@keyframes tourne { from { transform: rotate(180deg); } to { transform: none; } }   /* la table, d'un demi-tour (TOURNE) */
.carton.arrive-bas, .carte.arrive-bas { animation: arrive-bas .5s ease-out; }
.carton.arrive-haut, .carte.arrive-haut { animation: arrive-haut .5s ease-out; }
.carton.arrive-gauche, .carte.arrive-gauche { animation: arrive-gauche .5s ease-out; }
.carton.arrive-droite, .carte.arrive-droite { animation: arrive-droite .5s ease-out; }
@keyframes arrive-bas { from { transform: translateY(110px); opacity: 0; } 30% { opacity: 1; } to { transform: none; } }
@keyframes arrive-haut { from { transform: translateY(-110px); opacity: 0; } 30% { opacity: 1; } to { transform: none; } }
@keyframes arrive-gauche { from { transform: translateX(-110px); opacity: 0; } 30% { opacity: 1; } to { transform: none; } }
@keyframes arrive-droite { from { transform: translateX(110px); opacity: 0; } 30% { opacity: 1; } to { transform: none; } }
.boite-encheres { background: var(--bc-coeur-600); border-radius: 12px; padding: 8px; }
.boite-encheres.en-attente { opacity: .45; pointer-events: none; filter: saturate(.5); }   /* pas votre tour : grisée */
.ratelier { background: var(--bc-pique-50); border-radius: 6px; padding: 6px; display: flex; flex-direction: column; gap: 4px; }
.tirette { width: 46px; height: 30px; display: flex; align-items: center; justify-content: center; border-radius: 4px;
  font-size: 16px; font-weight: 700; border: 1px solid rgba(0,0,0,.18); cursor: pointer; }
.tirette:hover { filter: brightness(.93); transform: translateY(-2px); }
.tirette.vide { visibility: hidden; }
.tirette.depassee { background: var(--bc-tapis-100); color: var(--bc-tapis-300); border-color: var(--bc-tapis-200); cursor: default; }   /* dépassée : en gris pâle */
.tirette.depassee:hover { filter: none; transform: none; }
.tirette.autres { width: auto; color: var(--bc-tapis-700); background: var(--bc-blanc); font-weight: 600; font-size: 15px; color: var(--bc-tapis-900); }
.compartiment { margin-top: 8px; background: var(--bc-coeur-700); border-radius: 6px; padding: 6px 6px 6px; align-items: center; }
.onglet { position: relative; min-width: 58px; height: 38px; margin-top: 11px; padding: 0 6px; border-radius: 4px;
  font-size: 16px; font-weight: 700; color: var(--bc-blanc); display: flex; align-items: center; justify-content: center; cursor: pointer; }
.onglet[data-tab]::before { content: ""; position: absolute; top: -9px; right: 3px; height: 10px; min-width: 20px;
  padding: 0 3px; border-radius: 3px 3px 0 0; font-size: 8px; line-height: 12px; background: inherit; color: inherit; }
.compartiment > :last-child .onglet { min-width: 72px; }   /* le second rang : Stop et Alerte, sous Passe, X, XX */
.onglet.passe { background: var(--bc-trefle-600); } .onglet.contre { background: var(--bc-coeur-500); } .onglet.surcontre { background: var(--bc-pique-700); }
.onglet.eteint { cursor: default; }
.onglet:not(.eteint):hover { filter: brightness(.93); transform: translateY(-2px); }   /* comme les cartons d'enchères au survol */
.onglet.stop { background: var(--bc-coeur-600); border: 2px solid var(--bc-blanc); }   /* bordé de blanc : il se voit sur le rouge de la boîte */ .onglet.stop.pose { outline: 3px solid var(--bc-jaune-300); }
.onglet.alerte { background: var(--bc-pique-700); } .onglet.alerte.pose { outline: 3px solid var(--bc-jaune-300); }
@keyframes pense { 50% { opacity: .35; } }
.pense { animation: pense 1s ease-in-out infinite; }
"""

JS_ECHELLE = """<script>
// L'échelle de la table quand le CSS se trompe (2026-12-06 : Safari 26.6 sur un Mac de 1376 × 714 dessinait la table à
// moitié de sa taille, la fenêtre à moitié vide ; Safari 27 et Chrome calculent juste). Le script mesure la place (.zone-table)
// et la boîte de la table (.ajuste : --W × --H) et ne touche à rien quand --echelle est déjà la bonne valeur, à 2 % près.
(function () {
  var vues = new WeakSet(), prevu = false;
  function regle(c) {
    var z = c.closest('.zone-table'), a = c.querySelector('.ajuste');
    if (!z || !a) return;
    c.style.removeProperty('--echelle');
    var W = a.offsetWidth, H = a.offsetHeight;
    if (!W || !H || !z.clientWidth || !z.clientHeight) return;
    var bas = c.closest('.page-jeu') && matchMedia('(orientation: landscape) and (max-height: 500px)').matches ? .3 : .45;
    var voulu = Math.max(bas, Math.min(z.clientWidth / W, z.clientHeight / H, 2.4));
    var css = parseFloat(getComputedStyle(c).getPropertyValue('--echelle'));
    if (!(Math.abs(css - voulu) < .02 * voulu)) c.style.setProperty('--echelle', voulu.toFixed(4));
    if (window.ResizeObserver && !vues.has(z)) { vues.add(z); new ResizeObserver(plus_tard).observe(z); }
  }
  function tout() { prevu = false; document.querySelectorAll('.cadre-table').forEach(regle); }
  function plus_tard() { if (!prevu) { prevu = true; requestAnimationFrame(tout); } }
  function debut() {
    tout();
    new MutationObserver(plus_tard).observe(document.body, {childList: true, subtree: true});   // htmx, NiceGUI
    addEventListener('resize', plus_tard);
  }
  if (document.body) debut(); else document.addEventListener('DOMContentLoaded', debut);
})();
</script>"""

JS_SENS = """<script>
// Le sens d'une enchère de la grille : la bulle s'ouvre au survol (CSS) ; un clic la garde ouverte, un autre clic (sur elle
// ou ailleurs) la ferme. Utile au doigt, à la télécommande, et pour les mains moins sûres.
document.addEventListener('click', function (e) {
  var td = e.target.closest && e.target.closest('.enc-sens, .carte-sens');
  document.querySelectorAll('.enc-sens.ouverte, .carte-sens.ouverte').forEach(function (x) { if (x !== td) x.classList.remove('ouverte'); });
  if (td) td.classList.toggle('ouverte');
});
</script>"""

JS_CARTONS = """<script>
// Le sens d'un carton posé sur la table (data-sens) : une bulle au survol, toujours à l'endroit, même pour un carton tourné ;
// au doigt, un toucher l'ouvre, un autre (ailleurs) la ferme (l'utilisateur, 2026-11-30).
(function () {
  var b = null, tenue = false;
  function montre(el) {
    if (!b) { b = document.createElement('div'); b.className = 'bulle-carton'; document.body.appendChild(b); }
    b.textContent = el.getAttribute('data-sens');
    var r = el.getBoundingClientRect();
    b.style.display = 'block';
    var x = Math.max(8, Math.min(innerWidth - b.offsetWidth - 8, r.left + r.width / 2 - b.offsetWidth / 2));
    var y = r.top - b.offsetHeight - 8; if (y < 8) y = r.bottom + 8;
    b.style.left = x + 'px'; b.style.top = y + 'px';
  }
  function cache() { if (b) b.style.display = 'none'; tenue = false; }
  document.addEventListener('mouseover', function (e) {
    var el = e.target.closest && e.target.closest('[data-sens]');
    if (el) montre(el); else if (!tenue) cache();
  });
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-sens]');
    if (el) { montre(el); tenue = true; } else cache();
  });
})();
</script>"""

JS_GLISSE = r"""<script>
// Une carte qui change de place glisse de l'ancienne à la nouvelle : celle que vous jouez de votre main ou du mort vers la
// table, et celles qui se resserrent derrière elle. La page note où est chaque carte visible (data-c : couleur et rang) ;
// après chaque redessin, une carte déjà vue ailleurs part de là (la technique FLIP). Une carte d'une main cachée n'a pas
// de place connue : elle garde son glissement depuis le bord du joueur (arrive-*). Changer de donne oublie les places.
(function () {
  var places = new Map(), donne = null, envol = new Set(), calme = false, prevu = false;
  function ou(el) {                            // la place d'une carte dans la table, en unités de la table : quand la table
    var t = el.closest('.ajuste'), r = el.getBoundingClientRect();   // change d'échelle (.cadre-table), rien ne bouge
    if (!t) return {x: r.left, y: r.top, w: r.width};
    var c = t.getBoundingClientRect(), e = c.width / (t.offsetWidth || c.width) || 1;
    return {x: (r.left - c.left) / e, y: (r.top - c.top) / e, w: r.width};
  }
  function suivreVol() {                       // pendant le vol, la place notée est la place vue : un redessin repart d'ici
    envol.forEach(function (el) {
      if (!el.isConnected) { envol.delete(el); return; }
      places.set(el.getAttribute('data-c'), ou(el));
    });
    if (envol.size) requestAnimationFrame(suivreVol);
  }
  function noter() {
    prevu = false;
    var t = document.querySelector('.ajuste[data-donne]'), d = t ? t.getAttribute('data-donne') : null;
    if (d !== donne) { places.clear(); donne = d; }
    // la table tourne (le demi-tour du début du jeu de la carte) : les places vues sont à l'envers ; notées, toutes les
    // cartes volaient ensuite par le centre jusqu'à leur vraie place (l'utilisateur, 2026-12-07). On les note à la fin du tour.
    var g = t && t.querySelector('.grille-table');
    if (g && g.getAnimations && g.getAnimations().some(function (a) { return a.animationName === 'tourne' && a.playState !== 'finished'; })) {
      places.clear(); g.addEventListener('animationend', plusTard, {once: true}); return;
    }
    var vues = new Map(), vols = [];
    document.querySelectorAll('[data-c]').forEach(function (el) {
      var k = el.getAttribute('data-c');
      if (envol.has(el)) { vues.set(k, places.get(k)); return; }
      var m = el.closest('.mort-table.pose');        // le mort s'étale : sa place se note quand il est posé, il ne vole pas
      if (m && m.getAnimations && m.getAnimations({subtree: true}).some(function (a) {
        return /^pose-mort/.test(a.animationName) && a.playState !== 'finished'; })) return;
      var avant = places.get(k);
      if (avant && !calme && /arrive-/.test(el.className)) {   // déjà vue ailleurs : pas de glissement depuis le bord,
        el.className = el.className.replace(/\s*arrive-\S+/g, ''); el.style.animationDelay = '';   // et il fausserait la mesure
      }
      var p = ou(el); if (!p.w) return;
      vues.set(k, p);
      if (!avant || calme) return;
      var dx = avant.x - p.x, dy = avant.y - p.y;               // en unités de la table : la translation de la carte
      if (Math.abs(dx) < 2 && Math.abs(dy) < 2) return;
      vols.push({el: el, dx: dx, dy: dy, d: Math.hypot(dx, dy)});
    });
    // au pas des cartes des défenseurs (arrive-* : 110 px en 0,5 s, ease-out) : 0,5 s au moins, plus pour un long trajet ;
    // toutes ensemble, le temps du plus long : les cartes qui se resserrent arrivent avec celle posée sur la table
    var duree = Math.min(800, Math.max(500, Math.max.apply(null, vols.map(function (v) { return v.d; }).concat([0])) * 4.5));
    vols.forEach(function (v) {
      var el = v.el;
      el.style.position = el.style.position || 'relative'; el.style.zIndex = 5;
      var a = el.animate([{transform: 'translate(' + v.dx + 'px,' + v.dy + 'px)'}, {transform: 'none'}],
                         {duration: duree, easing: 'ease-out'});
      envol.add(el);
      a.onfinish = a.oncancel = function () { envol.delete(el); el.style.zIndex = ''; };
    });
    places = vues; calme = false;
    if (vols.length) requestAnimationFrame(suivreVol);
  }
  function plusTard() { if (!prevu) { prevu = true; requestAnimationFrame(noter); } }
  window.addEventListener('resize', function () { calme = true; plusTard(); });   // la fenêtre change : rien ne vole
  document.addEventListener('animationend', function (e) { if (/^pose-mort/.test(e.animationName)) plusTard(); });
  document.addEventListener('DOMContentLoaded', function () {
    new MutationObserver(plusTard).observe(document.body, {childList: true, subtree: true});
    plusTard();
  });
})();
</script>"""


def rouge(t):
    """Cœurs et carreaux en rouge, pour le HTML."""
    return str(t).replace("♥", '<span style="color:var(--bc-coeur-600)">♥</span>').replace("♦", '<span style="color:var(--bc-coeur-600)">♦</span>')


def nom_html(nom, deux_lignes=False, droite=False, etat="", siege="", une_ligne=False, bande=None, lettre=False):
    """Le nom d'un joueur près de ses cartes, discret (l'utilisateur, 2026-11-11 : pas de bandeau ni de photo) : une
    ligne en gris foncé. bande : (vulnérable, donneur) : la place écrite comme sur l'étui (le site). lettre : le donneur
    garde son nom, suivi de « (D) », comme dans la grille des enchères (le bureau, l'utilisateur, 2026-12-28)."""
    import html as h_
    cls = "siege-lbl" + (" bande" + " vul" * bande[0] + " donneur" * (bande[1] and not lettre) if bande else "")
    # le donneur : « Donneur » seul, comme sur l'étui (l'utilisateur, 2026-11-30 : pas « SUD · DONNEUR »)
    lbl = ("Donneur" if bande and bande[1] and not lettre else SIEGE[siege].upper()) if siege else ""
    if lettre and siege and bande and bande[1]: lbl += " (D)"
    tete = f"<div class='{cls}'>{lbl}</div>" if siege else ""   # la place, en gras, au-dessus du nom
    if une_ligne:                                        # le mort étalé en haut ou en bas : « OUEST Prénom NOM » sur une ligne,
        mots = (nom or "").split()                       # ses cartes centrées dessous ; le prénom d'abord, comme sur deux lignes
        k = next((i for i, m in enumerate(mots) if not m.isupper()), len(mots)) or 1
        nom = " ".join(mots[k:] + mots[:k])
        return (f"<div class='nom-joueur {etat}' style='text-align:center;white-space:nowrap'>"
                + (f"<span class='{cls}'>{lbl}</span>" if siege else "")   # l'écart : le gap de .nom-joueur
                + f"{h_.escape(nom)}</div>")
    if deux_lignes:                                      # sur deux lignes : le prénom, puis le NOM (l'utilisateur, 2026-11-11)
        mots = (nom or "").split()
        k = next((i for i, m in enumerate(mots) if not m.isupper()), len(mots)) or 1
        bas, haut = " ".join(mots[:k]), " ".join(mots[k:])   # le prénom d'abord, le NOM dessous (se lit mieux : l'utilisateur)
        if not haut: haut, bas = bas, ""
        return (f"<div class='nom-joueur deux {etat}' style='text-align:{'right' if droite else 'left'}'>{tete}"
                + (f"<div>{h_.escape(haut)}</div>" if haut else "")
                + (f"<div>{h_.escape(bas)}</div>" if bas else "") + "</div>")
    return f"<div class='nom-joueur {etat}'>{h_.escape(nom or '')}</div>"


def sauts(seq):
    """Les rangs des enchères qui sautent un palier (celles qu'un Stop précède), comme jouer.saut."""
    dens = ("♣", "♦", "♥", "♠", "SA"); out, n0, d0 = set(), 1, -1    # la dernière enchère : son palier, sa dénomination
    for k, b in enumerate(seq):
        if b[:1].isdigit() and b[1:] in dens:
            n, x = int(b[0]), dens.index(b[1:])
            if n > (n0 if x > d0 else n0 + 1): out.add(k)
            n0, d0 = n, x
    return out


def marques_html(alerte, stop):
    """Les petites marques au coin d'une enchère, dans la grille et sur son carton : A blanc sur bleu, alertée ; S blanc
    sur rouge, un saut précédé du Stop (l'utilisateur, 2026-12-28 ; le « A » de la grille, retiré le 2026-11-18, revient)."""
    return ("<span class='marques'>" + "<i class='m-a'>A</i>" * bool(alerte) + "<i class='m-s'>S</i>" * bool(stop) + "</span>") if alerte or stop else ""


def grille_html(enc, vul=None, qui=None, sens=None, joueur=None, donneur=None):
    """Une grille d'enchères Ouest Nord Est Sud (lignes d'une analyse, standard ou expert). vul : la vulnérabilité de
    la donne ; chaque place est alors soulignée d'un trait épais, rouge si vulnérable, vert sinon. qui : "coach" ou
    "expert", l'en-tête au fond de qui recommande ces enchères (build_pdf.AVIS), comme dans le PDF.
    sens : {rang dans la séquence: (siège, texte, alertée)} ; une enchère qui a un sens s'ouvre en bulle au survol, et
    reste ouverte d'un clic (JS_SENS) ; une enchère alertée porte un petit « A » bleu, un saut un « S » rouge (marques_html ; l'utilisateur, 2026-11-11 : le sens
    sur l'enchère elle-même, plutôt qu'une liste à part). joueur : la place de l'élève, sa colonne teintée de vert pâle
    (le site, l'utilisateur, 2026-11-30). donneur : sa place ; « (D) » suit alors son nom, et les noms des joueurs
    vulnérables sont en rouge et en gras, comme sur le site au téléphone (l'utilisateur, 2026-12-28 : la grille dit le
    donneur et la vulnérabilité, plus besoin de les écrire à part)."""
    teinte = lambda k: ";background:var(--bc-trefle-100)" if joueur and "ONES"[k] == joueur else ""
    rouge_ = lambda s: vul == "Tous" or vul == ("N-S" if s in "NS" else "E-O")
    trait = lambda s: "" if vul is None else \
        f";width:25%;border-bottom:6px solid {'var(--bc-coeur-600)' if rouge_(s) else 'var(--bc-trefle-600)'}"
    nom = lambda s: "" if vul is None or not donneur else \
        ";color:var(--bc-coeur-600);font-weight:700" if rouge_(s) else ";color:var(--bc-trefle-700);font-weight:400"
    pad = "2px 0;white-space:nowrap" if donneur else "2px 10px"
    pad_c = "1px 2px" if donneur else "1px 10px"             # « passe » quatre fois tient dans la barre de droite
    fond = ""
    if qui:                                       # "reco" : vert pâle, les enchères recommandées ; "autre" : gris, celles du coach
        from build_pdf import GRILLE
        fond = f";background:{GRILLE[qui][0]}"
    tete = "".join(f"<th style='padding:{pad};text-align:center{trait(s)}{nom(s)}{fond or teinte(k)}'>{SIEGE[s]}{' (D)' if s == donneur else ''}</th>"
                   for k, s in enumerate("ONES"))
    import html as h_
    debut = sum(1 for c in (enc[0] if enc else []) if c == "–")      # les cases avant le donneur
    dits = sauts([c for r in enc for c in r][debut:]) if sens else ()
    def case(i, c):
        m = i - debut in dits
        x = (sens or {}).get(i - debut) if c not in ("", "–", "?") else None
        if not x or not (x[1] or x[2]):
            return f"<td style='padding:{pad_c};text-align:center{teinte(i % 4)}'><span class='dite'>{rouge(c)}{marques_html(False, m)}</span></td>"
        siege, texte, alerte = x
        bulle = (f"<b>{'Alerte — ' if alerte else ''}{SIEGE[siege]} {rouge(c)}</b>" + (f" : {rouge(h_.escape(texte))}" if texte else ""))
        cote = f" c{i % 4}"                                     # la colonne : la bulle reste dans la grille
        return (f"<td class='enc-sens{cote}' style='padding:{pad_c};text-align:center{teinte(i % 4)}'><span class='dite'>{rouge(c)}{marques_html(alerte, m)}</span>"
                f"<span class='bulle'>{bulle}</span></td>")
    corps = "".join("<tr>" + "".join(case(ri * 4 + ci, c) for ci, c in enumerate(r)) + "</tr>" for ri, r in enumerate(enc))
    large = "" if vul is None else ";width:100%" + ("" if donneur else ";table-layout:fixed")   # quatre colonnes égales, sauf « Ouest (D) » s'il lui faut plus
    return f"<table style='border-collapse:collapse;font-size:16px{large}'><tr>{tete}</tr>{corps}</table>"


def etui(d, places, petit=False, pale=False, pense=None):
    """L'étui de la donne au centre, comme un vrai étui : Nord et Sud toujours sur les petits côtés (debout quand
    Nord-Sud sont en haut et en bas, couché sinon), leurs bandes sur toute la largeur, Est et Ouest entre elles ;
    chaque nom se lit depuis sa place, en capitales, blanc sur rouge si son camp est vulnérable, sur vert sinon ; le
    donneur écrit « Donneur » en rouge ou vert sur blanc ; le joueur qui réfléchit clignote. pale : pendant le jeu de la
    carte, l'étui reste sur la table en filigrane, ses couleurs à peine plus foncées que la table (ETUI_PALE)."""
    v = d["vul"]; vul = lambda x: v == "Tous" or v == ("N-S" if x in "NS" else "E-O")
    l, L, h, f = (84, 149, 22, 12) if petit else ETUI      # l × L : l'étui (9:16), h : épaisseur des bandes
    haut, gauche, droite, bas = places
    debout = haut in "NS"
    W, H = (l, L) if debout else (L, l)
    if debout:                                            # grid-area : ligne, colonne, ligne de fin, colonne de fin
        place = {haut: "1 / 1 / 2 / 4", bas: "3 / 1 / 4 / 4", gauche: "2 / 1 / 3 / 2", droite: "2 / 3 / 3 / 4"}
    else:                                                 # Nord et Sud à gauche et à droite, Est-Ouest entre eux
        place = {gauche: "1 / 1 / 4 / 2", droite: "1 / 3 / 4 / 4", haut: "1 / 2 / 2 / 3", bas: "3 / 2 / 4 / 3"}
    P = ETUI_PALE
    def bande(x):
        teinte = (P["rouge"] if vul(x) else P["vert"]) if pale else "var(--bc-danger)" if vul(x) else "var(--bc-success)"
        blanc = P["fond"] if pale else "var(--bc-blanc)"
        if x == d["donneur"]:                             # le donneur : « Donneur » en couleur sur blanc
            nom, fond, encre = "Donneur", f"{blanc};border:2px solid {teinte}", P["encre"] if pale else teinte
        else:                                             # les autres : le nom en capitales, blanc sur la couleur
            nom, fond, encre = SIEGE[x].upper(), teinte, P["encre"] if pale else "var(--bc-blanc)"
        if x in (haut, bas):
            forme = "width:100%;height:100%;" + ("transform:rotate(180deg);" if x == haut else "")
        else:
            forme = "width:100%;height:100%;writing-mode:vertical-rl;" + ("transform:rotate(180deg);" if x == droite else "")   # le haut des lettres vers le centre, loin du lecteur
        return (f"<div class='{'pense' if pense == x else ''}' style='grid-area:{place[x]};{forme}display:flex;"
                f"align-items:center;justify-content:center;border-radius:5px;font-size:{f}px;font-weight:700;color:{encre};"
                f"box-sizing:border-box;background:{fond}'>{nom}</div>")
    return (f"<div title='En rouge les camps vulnérables, en vert les autres' style='display:grid;box-sizing:border-box;"
            f"width:{W}px;height:{H}px;grid-template-columns:{h}px 1fr {h}px;grid-template-rows:{h}px 1fr {h}px;gap:4px;"
            f"padding:6px;border-radius:8px;" + (f"background:{P['fond']};border:1px solid {P['bord']}'>" if pale else
            "background:var(--bc-tapis-200);border:1px solid var(--bc-tapis-300);box-shadow:0 1px 2px rgba(0,0,0,.12)'>") +
            f"{bande(haut)}{bande(gauche)}{bande(droite)}{bande(bas)}</div>")


def tapis_encheres(d, places, vues, recent=None, stop=None, alertes=(), pense=None, avec_etui=True, centrer=False, droites=False,
                   sens=None, alertees=None):
    """Les enchères posées devant chaque joueur, comme les cartons d'une boîte à enchères ; la dernière ressort, l'étui
    au centre. vues : les enchères à montrer, depuis le donneur ; recent : (le dernier carton vient d'être posé, depuis
    combien de secondes) pour son glissement ; stop : le siège qui a posé le Stop ; alertes : les sièges qui ont posé
    l'Alerte ; pense : le joueur qui réfléchit (son nom clignote sur l'étui). avec_etui : faux pour une table sans étui
    (l'utilisateur, 2026-11-29). centrer : chaque rangée centrée devant son joueur (elle s'élargit des deux côtés), au lieu
    de partir de la moitié de l'étui (l'utilisateur, 2026-11-30 : « plus centrés »). droites : les cartons du haut et du
    bas à l'endroit pour qui regarde l'écran, leurs rangées de gauche à droite ; ceux des côtés restent tournés d'un quart
    de tour (l'utilisateur, 2026-11-30 : ce qui se lit le mieux à l'écran, plutôt que la vraie table). sens : {rang dans
    la séquence: texte} : ce que montre chaque enchère, dans une bulle au survol du carton (JS_CARTONS ; l'utilisateur,
    2026-11-30 : la grille n'est plus là pendant les enchères). alertees : les rangs des enchères qui portent le « A »
    (marques_html) ; None : celles dont le sens commence par « Alerte »."""
    import html as h_
    devant = {x: [] for x in "NESO"}
    rangs = {x: [] for x in "NESO"}
    i0 = "NESO".index(d["donneur"])
    for k, b in enumerate(vues):
        devant["NESO"[(i0 + k) % 4]].append(b); rangs["NESO"[(i0 + k) % 4]].append(k)
    sens = sens or {}
    if alertees is None: alertees = {k for k, t in sens.items() if t.startswith("Alerte")}
    dits = sauts(vues)
    dernier = "NESO"[(i0 + len(vues) - 1) % 4] if vues else None
    nouveau, ecoule = recent or (False, 0)
    def carton(b, recent, k, derniere=False, avant=None, rang=None):
        """Un carton, dessiné à l'endroit pour qui le lit en face : la bande de droite (le niveau et la couleur, ou le
        nom) reste visible sous le carton suivant ; Passe, X et XX sont presque carrés, avec leur onglet."""
        cls = " derniere" * derniere + " recent" * recent
        retard = ""
        if recent and nouveau:                           # depuis le bord du joueur (le cadre est tourné vers lui)
            cls += " arrive-bas"; retard = f";animation-delay:-{ecoule:.2f}s"
        if b in ("passe", "contre", "surcontre"):        # le nom écrit le long de la base, l'onglet en haut à droite
            tab, corps = {"passe": ("PASS", f"<span class='base mot'>{lettres('PASS')}</span>"),   # PASS, même en France
                          "contre": ("X", "<span class='base croix'><b>X</b></span>"),
                          "surcontre": ("XX", f"<span class='base croix'>{lettres('XX')}</span>")}[b]
            face = f"<span class='tab'></span>{corps}"   # l'onglet sans texte : rien à choisir dans une boîte ici
            cls = f" carre {b}" + cls
        else:
            n, den = b[0], b[1:]
            c = COUL_BOITE.get(den, "sa")
            face = (f"<span class='grand'><b>{n}</b>"
                    f"<i class='{'sa' if den == 'SA' else ''}'>{den}</i></span>")
            cls = f" bid {c}" + cls
        marge = f";margin-left:-{LARGEUR_CARTON[avant] - VU_CARTON[avant]}px" if avant else ""   # le carton d'avant en dépasse de VU_CARTON
        bulle = f" data-sens='{h_.escape(sens[rang], quote=True)}'" if rang in sens else ""
        return f"<div class='carton{cls}'{bulle} style='z-index:{k + 1}{marge}{retard}'><div class='face'>{face}{marques_html(rang in alertees, rang in dits)}</div></div>"
    def a_part(x):
        """Stop et Alerte : posés devant le joueur, à gauche de sa rangée, pas parmi les enchères."""
        out = ""
        if x == stop:
            out += "<div class='carton carre stop a-part derniere'><div class='face'><span class='tab gauche'></span><span class='base mot'>"+lettres('STOP')+"</span></div></div>"
        if x in alertes:
            out += "<div class='carton carre alerte a-part derniere'><div class='face'><span class='tab'></span><span class='base mot'>"+lettres('ALERT')+"</span></div></div>"
        return out
    def pile(x, ou):
        """Les cartons d'un joueur, posés de gauche à droite devant lui, retournés (à l'endroit pour son partenaire,
        qui les lit de droite à gauche), le dernier dessus. La rangée part d'un point fixe, à la même distance du bord
        pour les quatre joueurs : un carton de plus s'ajoute au bout, les autres ne bougent pas. Le cadre est dessiné
        comme pour le joueur du bas, puis tourné vers la place du joueur (origine : le coin bas-gauche de la rangée)."""
        bs = devant[x]
        forme = lambda b: "carre" if b in ("passe", "contre", "surcontre") else "bid"
        cartons = "".join(carton(b, x == dernier and k == len(bs) - 1, k, k == len(bs) - 1, forme(bs[k - 1]) if k else None,
                                 rangs[x][k]) for k, b in enumerate(bs))
        sep = a_part(x)
        if centrer:                                      # la moitié de la rangée : les cartons recouverts n'en montrent qu'une part
            large = sum(VU_CARTON[forme(b)] for b in bs[:-1]) + (LARGEUR_CARTON[forme(bs[-1])] if bs else 0)
            dec = (large + (86 if sep else 0)) / 2
        else:
            dec = 120 + (86 if sep else 0)               # Stop ou Alerte posé : la rangée commence un peu plus à gauche
        pos = {"bas": f"left:calc(50% - {dec}px);bottom:{bord}px",
               "haut": (f"left:calc(50% - {dec}px);top:{bord}px" if droites else
                        f"left:calc(50% + {dec}px);bottom:calc(100% - {bord}px);transform:rotate(180deg)"),
               "gauche": f"left:{bord}px;bottom:calc(50% + {dec}px);transform:rotate(90deg)",
               "droite": f"left:calc(100% - {bord}px);bottom:calc(50% - {dec}px);transform:rotate(-90deg)"}[ou]
        droit = " droit " + ou if droites and ou in ("haut", "bas") else ""   # à l'endroit pour l'écran (le haut : glisse d'en haut)
        return f"<div class='cadre{droit}' style='{pos}'>{sep}<div class='pile'>{cartons}</div></div>"
    haut, gauche, droite, bas = places
    bord = 24                                          # la distance au bord de la table (l'onglet dépasse un peu)
    return (f"<div style='position:absolute;inset:0'>"
            f"{pile(haut, 'haut')}{pile(bas, 'bas')}{pile(gauche, 'gauche')}{pile(droite, 'droite')}"
            + (f"<div style='position:absolute;left:50%;top:50%;transform:translate(-50%,-50%)'>{etui(d, places, pense=pense)}</div>"
               if avec_etui else "") + "</div>")


def dos_html(ou, n):
    """Une main cachée : n dos de cartes en éventail fermé, tenu par le joueur (les cartes tournent autour du coin
    qu'il tient) ; l'éventail est tourné vers le centre de la table."""
    if n <= 0: return ""
    m = (n - 1) / 2
    cartes = "".join(f"<div class='dos' style='position:absolute;left:19px;top:10px;transform-origin:50% 100%;"
                     f"transform:rotate({(k - m) * 4:.1f}deg)'></div>" for k in range(n))
    tour = {"haut": 180, "gauche": 90, "droite": -90}.get(ou, 0)
    l, h = (60, 70) if ou in ("gauche", "droite") else (70, 60)   # la place prise, une fois l'éventail tourné
    return (f"<div style='position:relative;width:{l}px;height:{h}px'><div style='position:absolute;left:50%;top:50%;"
            f"width:70px;height:60px;transform:translate(-50%,-50%) rotate({tour}deg)'>{cartes}</div></div>")


# ------------------------------------------------------------------------------------------------------------------
# Pour le site (jaibridge-web) : les mêmes dessins en HTML seul, là où le programme de bureau construit des éléments
# NiceGUI cliquables (table.eventail, table.table, jouer_encheres.boite_encheres). Mêmes classes, même CSS (CSS_CARTES) ;
# CSS_NICEGUI imite les quelques classes de mise en page que NiceGUI et Tailwind donnent au programme de bureau.

CSS_NICEGUI = """
.nicegui-row { display: flex; flex-direction: row; align-items: flex-start; flex-wrap: wrap; gap: 1rem; }
.nicegui-column { display: flex; flex-direction: column; align-items: flex-start; gap: 1rem; }
.nicegui-row.no-wrap { flex-wrap: nowrap; }
.gap-0 { gap: 0 !important; } .gap-1 { gap: .25rem !important; } .gap-2 { gap: .5rem !important; } .gap-3 { gap: .75rem !important; } .gap-4 { gap: 1rem !important; }
.items-center { align-items: center !important; } .items-end { align-items: flex-end !important; }
.items-start { align-items: flex-start !important; } .justify-center { justify-content: center !important; }
.w-full { width: 100%; }
"""


def mains_cartes(texte):
    """« ARX62 A3 AR X842 » (♠ ♥ ♦ ♣, « - » pour une chicane) -> {couleur: rangs}, comme les mains de Jouer."""
    return {c: ("" if p == "-" else p) for c, p in zip("♠♥♦♣", texte.split())}


def carte_html(coul, r, classe="", attrs=""):
    """Une carte à jouer, comme table.carte_el : le rang en haut, la couleur dessous. attrs : ce qui la rend cliquable
    (hx-post… sur le site)."""
    return f"<div data-c='{coul}{r}' class='carte{' r' if coul in '♥♦' else ''}{classe}'{' ' + attrs if attrs else ''}>{face(r)}<br/><span class='enseigne'>{coul}</span></div>"


def main_html(cartes, grande=False, a_vous=False, colonnes=False, depart=None, jouables=None, attrs=None, interdite=None):
    """Une main en cartes, comme table.eventail : {couleur: rangs}. En ligne, un petit espace entre les couleurs ; en
    colonnes (une main sur le côté), une couleur par ligne, chaque ligne de la largeur de six cartes. grande : la main
    du joueur, plus grande, qui luit quand c'est à lui (a_vous). jouables : les cartes (couleur, rang) qu'on peut jouer,
    cliquables (attrs(couleur, rang) : leurs attributs), les autres ternes ; None : aucune carte à jouer. interdite :
    les attributs des autres, qui restent normales et tremblent au clic (le site, l'utilisateur 2026-11-30)."""
    cls = " main-grande" * grande + " a-vous" * (grande and a_vous)
    def carte(coul, r):
        if jouables is None: return carte_html(coul, r)
        if (coul, r) in jouables: return carte_html(coul, r, " jouable", attrs(coul, r) if attrs else "")
        return carte_html(coul, r, "", interdite(coul, r)) if interdite else carte_html(coul, r, " terne")
    out = ["<div class='nicegui-column gap-1'>" if colonnes else
           f"<div class='nicegui-row no-wrap items-end gap-0 eventail{cls}' style='min-width:{largeur_main(depart or cartes, grande)}px'>"]
    for coul in ORDRE_MAIN:
        rangs = cartes.get(coul, "")
        if colonnes and not rangs:
            out.append(f"<div class='nicegui-row no-wrap gap-0' style='width:{LARGEUR_LIGNE}px;'>"
                       f"<div class='carte vide'><span class='rang-vide'>A</span><br/><span class='enseigne'>{coul}</span></div></div>")
            continue
        if not rangs: continue
        style, serre = serrer(len(rangs)) if colonnes else ("", "")
        out.append(f"<div class='nicegui-row no-wrap gap-0 groupe{' colonne' if colonnes else ''}{serre}'"
                   + (f" style='width:{LARGEUR_LIGNE}px;{style}'" if colonnes else "") + ">"
                   + "".join(carte(coul, r) for r in rangs) + "</div>")
    return "".join(out) + "</div>"


def ordre_mort(atout):
    """Les couleurs du mort, de sa droite à sa gauche (de gauche à droite à l'écran) : l'atout d'abord, le trèfle à
    sans-atout ; puis noir et rouge en alternant, les majeures le plus à gauche possible (l'utilisateur, 2026-12-28)."""
    return list({"♠": "♠♥♣♦", "♥": "♥♠♦♣", "♦": "♦♠♥♣"}.get(atout, "♣♥♠♦"))


def mort_html(cartes, atout, cote="haut", jouables=None, attrs=None, a_vous=False, poser=False, interdite=None):
    """Le mort étalé sur la table, comme table.mort_etale du bureau, en HTML : en haut (ou en bas), une colonne par
    couleur, la plus forte carte en haut, chacune montrant 26 px de la précédente ; l'atout à gauche (à la droite du mort),
    puis les couleurs en alternant noir et rouge (ordre_mort). Sur un côté, une ligne par couleur, la plus forte vers le mort, l'atout
    à sa droite. jouables, attrs : comme main_html (le site, l'utilisateur 2026-11-30). poser : le mort vient d'être
    étalé, ses couleurs sont posées une à une (l'animation pose-mort)."""
    def carte(coul, r):
        if jouables is None: return carte_html(coul, r)
        if (coul, r) in jouables: return carte_html(coul, r, " jouable", attrs(coul, r) if attrs else "")
        return carte_html(coul, r, "", interdite(coul, r)) if interdite else carte_html(coul, r, " terne")
    vide = lambda coul: f"<div class='carte vide'><span class='rang-vide'>A</span><br/><span class='enseigne'>{coul}</span></div>"
    ordre = ordre_mort(atout)
    luit = " a-vous" * a_vous + f" pose pose-{cote}" * poser
    if cote in ("gauche", "droite"):
        if cote == "gauche": ordre = ordre[::-1]          # le mort à gauche regarde vers la droite : sa droite est en bas
        out = [f"<div class='nicegui-column gap-1 mort-table mort-cote {'items-start' if cote == 'gauche' else 'items-end'}{luit}'>"]
        for coul in ordre:
            rangs = list(cartes.get(coul, "")) or [None]
            if cote == "droite": rangs = rangs[::-1]      # à droite, la plus forte contre le bord
            style, serre = serrer(len(cartes.get(coul, "")))
            out.append(f"<div class='nicegui-row no-wrap gap-0 ligne-mort{serre}' style='{style}'>"
                       + "".join(vide(coul) if r is None else carte(coul, r) for r in rangs) + "</div>")
        return "".join(out) + "</div>"
    out = [f"<div class='nicegui-row no-wrap items-start gap-3 mort-table{luit}'>"]
    for coul in ordre:
        rangs = cartes.get(coul, "")
        out.append("<div class='nicegui-column gap-0 colonne-mort'>"
                   + ("".join(carte(coul, r) for r in rangs) if rangs else vide(coul)) + "</div>")
    return "".join(out) + "</div>"


def boite_html(rangees, tout, ok, attrs=lambda b: "", actif=True, stop=None, alerte=None):
    """La boîte à enchères, comme jouer_encheres.boite_encheres : rangees, tout = contenu_boite(…) ; attrs(enchère) :
    les attributs qui la rendent cliquable (hx-post… sur le site), « autres » pour « Plus… », « stop »
    et « alerte » pour leurs onglets. stop, alerte : posés ou non ; None (les deux) : la boîte sans eux."""
    h = [f"<div class='boite-encheres{'' if actif else ' en-attente'}'><div class='ratelier'>"]
    for rangee in rangees:
        h.append("<div class='nicegui-row gap-1 no-wrap'>")
        for b, etat in rangee:
            if etat == "ok": h.append(f"<div class='tirette {COUL_BOITE[b[1:]]}' {attrs(b)}>{b}</div>")
            elif etat == "depassee": h.append(f"<div class='tirette depassee'>{b}</div>")
            else: h.append("<div class='tirette vide'></div>")
        h.append("</div>")
    if not tout: h.append(f"<div class='tirette autres' {attrs('autres')}>Plus…</div>")
    h.append("</div><div class='nicegui-column gap-1 compartiment'><div class='nicegui-row gap-1 no-wrap justify-center w-full'>")
    for b, nom in (("passe", "PASS"), ("contre", "X"), ("surcontre", "XX")):
        h.append(f"<div class='onglet {b}{'' if b in ok else ' eteint'}' data-tab='{nom}' {attrs(b) if b in ok else ''}>{nom}</div>")
    h.append("</div>")
    if stop is not None or alerte is not None:            # le second rang, comme sur le bureau : ce ne sont pas des enchères
        h.append("<div class='nicegui-row gap-1 no-wrap justify-center w-full'>"
                 f"<div class='onglet stop{' pose' if stop else ''}' data-tab='S' title='Avant un saut' {attrs('stop')}>STOP</div>"
                 f"<div class='onglet alerte{' pose' if alerte else ''}' data-tab='A' title='Votre partenaire a fait une "
                 f"enchère conventionnelle : alertez avant votre enchère' {attrs('alerte')}>ALERT</div></div>")
    return "".join(h) + "</div></div>"


def places_depuis(bas):
    """(haut, gauche, droite, bas) autour du joueur du bas : son partenaire en face, son adversaire de gauche à gauche."""
    i = "NESO".index(bas)
    return "NESO"[(i + 2) % 4], "NESO"[(i + 1) % 4], "NESO"[(i + 3) % 4], bas


def table_html(d, places, mains, centre="", tour=None, ouvert=False, noms=None, bandes=False, sur_table=None, mort="",
               grandir=False):
    """La table, comme table.table sans mort étalé (les enchères, ou les quatre mains montrées) : le tapis carré au
    centre (centre : l'étui et les cartons, tapis_encheres), les mains autour (mains : {siège: HTML}), le nom et la place
    de chacun, en jaune pour celui qui doit parler (tour). La boîte se met à l'échelle de sa place par le CSS seul.
    bandes : les places écrites comme sur l'étui (vulnérabilité, donneur). sur_table : la position (« haut », « gauche »…)
    du mort étalé sur la table (mort : son HTML, mort_html) ; la table est alors plus haute que large (le mort en haut ou
    en bas) ou plus large que haute (sur un côté), comme dans table.table du bureau ; son nom reste hors du tapis.
    grandir : la table passe de carrée à sa forme du jeu de la carte (au moment où le mort s'étale)."""
    haut, gauche, droite, bas = places
    noms = noms or {}
    v = d["vul"]
    bande = lambda x: (v == "Tous" or v == ("N-S" if x in "NS" else "E-O"), x == d["donneur"]) if bandes else None
    etat = lambda x: " a-jouer" if tour == x else ""
    place = lambda x, ou: "" if ou == sur_table else f"<div class='emplacement {ou}'>{mains.get(x, '')}</div>"
    def ligne(x, ou):
        nom = nom_html(noms.get(x, ""), etat=etat(x), siege=x, une_ligne=True, bande=bande(x))
        # la place et sa main : deux choses liées, l'espace 2 (l'utilisateur, 2026-11-30 : 1 la même chose, 2 liées, 3 distinctes)
        if ou == "haut": return f"<div class='nicegui-column items-center gap-2'><div style='margin-top:var(--sp-3)'>{nom}</div>{place(x, ou)}</div>"
        return f"<div class='nicegui-column items-center gap-2'>{place(x, ou)}{nom}</div>"
    def cote(x, ou):
        if ou == sur_table:                                  # le mort sur ce côté : son nom seul, hors du tapis
            return nom_html(noms.get(x, ''), deux_lignes=True, droite=ou == "gauche", etat=etat(x), siege=x, bande=bande(x))
        return (f"<div class='main-cote'><div class='nom-cote'>{nom_html(noms.get(x, ''), deux_lignes=True, etat=etat(x), siege=x, bande=bande(x))}</div>"
                f"{place(x, ou)}</div>")
    forme = ("width:var(--table-large);height:var(--table-cote);" if sur_table in ("gauche", "droite") else
             "width:var(--table-cote);height:calc(var(--table-cote) + var(--haut-mort));" if sur_table in ("haut", "bas") else
             "width:var(--table-cote);height:var(--table-cote);")
    if sur_table == "haut": centre = f"<div style='position:absolute;left:0;right:0;top:var(--sp-3);display:flex;justify-content:center;z-index:2'>{mort}</div>" + centre
    elif sur_table == "bas": centre += f"<div style='position:absolute;left:0;right:0;bottom:var(--sp-3);display:flex;justify-content:center;z-index:2'>{mort}</div>"
    elif sur_table in ("gauche", "droite"):
        centre += (f"<div style='position:absolute;{'left' if sur_table == 'gauche' else 'right'}:var(--sp-3);top:50%;"
                   f"transform:translateY(-50%);z-index:2'>{mort}</div>")
    tapis = (forme + "background:var(--bc-table);border:1px solid var(--bc-feutre-800);"
             "border-radius:var(--table-r);padding:var(--sp-3);justify-content:space-between;position:relative;box-sizing:border-box")
    return (f"<div class='w-full zone-table{' ouverte' if ouvert else ''}'><div class='cadre-table'>"
            f"<div class='ajuste' data-donne='{d['n']}-{bas}'><div class='grille-table'>"
            f"<div class='nicegui-column items-center rang-haut'>{ligne(haut, 'haut')}</div>"
            f"<div class='nicegui-column items-end'>{cote(gauche, 'gauche')}</div>"
            f"<div class='nicegui-column items-center gap-4 tapis{(' grandit-' + ('l' if sur_table in ('gauche', 'droite') else 'h')) if grandir and sur_table else ''}' style='{tapis}'>{centre}</div>"
            f"<div class='nicegui-column items-start'>{cote(droite, 'droite')}</div>"
            f"<div class='nicegui-column items-center rang-bas en-retrait'>{ligne(bas, 'bas')}</div>"
            "</div></div></div></div>")
