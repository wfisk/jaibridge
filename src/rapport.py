# -*- coding: utf-8 -*-
"""Produit les PDF d'une séance en une seule commande.

Usage : ./rapport.sh [séance.bws] [--sans-analyse] [--avec-noms] [--importer]
--importer : seulement le fichier J'ai bridge (.jb.json), sans analyse ni rapport.
--nom=… --titre=… : le nom du fichier et le titre de la séance importée (sinon ceux que propose fichiers.py).
--rapports : seulement les PDF, depuis les analyses déjà enregistrées (après l'import d'une analyse de l'expert).
--analyse-seule : l'analyse standard, enregistrée dans la séance, sans les PDF (l'onglet Analyse ; les PDF se font
dans l'onglet Rapports, avec --rapports).
Toute séance devient d'abord un fichier J'ai bridge, <nom>.jb.json : tout ce que les rapports demandent
(la séance, les joueurs, les donnes, les résultats de chaque table). Il s'importe d'un .bws, d'une feuille
de route PDF de FFBClubNet (feuille_route.py : mains, contrats, entames et résultats, sans enchères ; le
double mort est calculé), d'un .pbn (pbn.py : les donnes, et une table jouée quand il la donne) ou d'une séance simulée ; un .jb.json se relit tel quel (l'ancien -donnes.json aussi).

Deux dossiers, réglés dans bridge-coach.ini : celui de Bridgemate, où le programme lit les .bws, et le dossier
de travail (seances/, rapports/), hors du dossier où le programme est installé. Le .ini est à une place fixe (dossier_des_reglages).

Sans fichier : liste les .bws du dossier de Bridgemate indiqué dans bridge-coach.ini,
les plus récents d'abord, dix à la fois ; on tape le numéro (Entrée = 1, le plus récent).

Rangement, un dossier par mois (date de la séance), sans sous-dossier par séance ; pas
d'espace dans les noms (remplacés par des tirets) :
  seances/AAAA-MM/   le nom d'origine (Bridgemate porte déjà la date) : <nom>.bws (copie),
                     <nom>.jb.json (la séance et ses analyses : "analyses" {"standard" : celle du programme,
                     refaite à chaque fois ; "expert" : celle rédigée par Claude}), versions/ (copies datées)
  rapports/AAAA-MM/  seulement les PDF, précédés de la date (l'ordre alphabétique suit les niveaux,
                     diff entre les deux analyses qu'il compare) :
                     <date>-<nom>-analyse[-<initiales de la paire>].pdf (« -SS-AR » : la paire de « Vous êtes » ; l'analyse du programme et le conseil du coach ; avec une analyse
                         rédigée par Claude, la sienne et l'avis de l'expert, le coach avant lui),
                     <date>-<nom>-comparaison.pdf (programme et expert comparés, comparer.py ; seulement avec une analyse
                         rédigée ; -diff.pdf avant le 09/11/2026).
--sans-analyse : l'analyse sans l'avis de l'expert (= --niveau=coach).
Avec --rapports, les options de l'onglet Rapports, en trois groupes (2026-11-13) :
  les donnes : toutes, --a-revoir (celles où vous pouviez faire mieux) ou --donnes=1,4,7 (celles-là ; une seule :
      <date>-<nom>-donne-N.pdf, plusieurs : -donnes-1-4-7.pdf) ; l'ordre (numéro ou ordre joué) est celui d'etat.json ;
  --niveau=faits|coach|expert : la version courte, sans commentaires (résultats, enchères aux tables, enchères recommandées, double mort et par : -resume.pdf),
      l'analyse du coach (avec ce que l'IA a écrit pour les membres), ou le coach et l'expert (le défaut) ;
  --pages=champ,parcours,synthese,noms,comparaison : les pages en plus (« Vous face au champ », votre parcours,
      la synthèse des contrats, la page des joueurs, le rapport à part « Le Coach face à l'Expert ») ; sans --pages :
      toutes sauf noms (--avec-noms l'ajoute).
Avant la 1.4, -standard.pdf, -expert.pdf et -archive.pdf : refaire les rapports les remplace par -analyse.pdf.

Les joueurs : dans le .jb.json, "joueurs" {paire: [{"initiales", "nom"}, …]}, le nom complet facultatif
(le .bws le donne ; une feuille de route n'a que ce que <nom>-paires.json apporte). Les rapports restent en
initiales ; --avec-noms ajoute une page d'ouverture avec les noms complets.
"""
import sys, os, re, json, shutil, subprocess, tempfile, time, atexit
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)


sys.path.insert(0, ICI)                                # -I : le dossier du script n'est pas dans le chemin
from moi import dossier_des_reglages                   # un lieu fixe, propre à l'ordinateur (moi.py)


CONFIG = os.path.join(dossier_des_reglages(), "bridge-coach.ini")


def reglage(cle, defaut):
    """Une valeur de [dossiers] dans bridge-coach.ini ; le fichier peut ne pas exister encore."""
    import configparser
    c = configparser.ConfigParser(interpolation=None)
    c.read(CONFIG, encoding="utf-8")
    return os.path.expanduser(c.get("dossiers", cle, fallback=defaut))


# Les fichiers de l'utilisateur vivent hors du programme : jamais dans le dépôt git.
# Sans réglage (le tout premier lancement : bridge-coach.ini n'est copié qu'après) : le dossier d'avant la 2.0 s'il existe,
# sinon celui de bridge-coach.exemple.ini, pour que le premier lancement et les suivants rangent au même endroit.
DEFAUT_DONNEES = next((d for d in ("~/Documents/bridge-coach-files", "~/Documents/jebridge-fichiers")   # 1.x, 2.0 : gardés
                       if os.path.isdir(os.path.expanduser(d))), "~/Documents/jaibridge-fichiers")
DONNEES = os.environ.get("BRIDGE_COACH_DONNEES") or reglage("fichiers", DEFAUT_DONNEES)
RAPPORTS = os.path.join(DONNEES, "rapports")
BC = ".jb.json"                                           # le fichier J'ai bridge d'une séance (depuis la 2.0)
ANCIEN_BC = ".bc.json"                                    # celui des versions 1.x (Bridge Coach) : renommé une fois (migrer)
ANCIEN = "-donnes.json"                                   # son ancien nom, encore lu
VERSION = 1
SEANCES = os.path.join(DONNEES, "seances")
sys.path.insert(0, ICI)
from bws_extract import extraire, JOUEURS, LICENCES
from commentaires import commentaire
from encheres import encherir
from jeu import entame_et_defense, plan_de_jeu, apres_coup, LHO
import coups
import lignes
import multiprocessing


def encheres_auto(d, marque="IMP"):
    """Grille Ouest/Nord/Est/Sud et explications des enchères calculées (moteur SEF, étape 1), puis les décisions
    compétitives de la séquence (competition.py, 2026-11-22), jugées pour la marque de la séance."""
    r = encherir(d)
    k = ["O", "N", "E", "S"].index(d["donneur"])
    cells = ["–"] * k + r["encheres"]
    cells += [""] * (-len(cells) % 4)
    grille = [cells[i:i + 4] for i in range(0, len(cells), 4)]
    lignes = [f"<b>{s} {b}</b> : {x}" for s, b, x in r["explications"] if b != "passe" and x]
    if r["contrat"] != "passe":
        lignes.append(f"Contrat : <b>{r['contrat']} par {r['declarant']}</b>.")
    if r["statut"] != "complète": lignes.append(f"Séquence {r['statut']}.")
    lignes += r["notes"]
    if d.get("mains") and r["statut"] == "complète":      # passer, contrer ou surenchérir, vu de la main qui décide
        import competition
        try:
            lignes += [competition.phrase(d, x, marque) for x in competition.decisions(d, r["encheres"])]
        except Exception as e:                             # un commentaire en moins, jamais une analyse en moins
            print(f"Décision compétitive, donne {d.get('n')} : {e}", file=sys.stderr)
    import coach
    from build_pdf import MARQUE_COACH
    avec_coach = lambda texte, conseil: texte + (MARQUE_COACH + " " + conseil if conseil else "")   # le conseil du coach
    out = {"enc": grille, "notes": "<br/>".join(lignes)}   # les décisions serrées y sont déjà (« … convenait aussi »)
    if r["contrat"] != "passe" and d.get("mains"):         # entame, défense et plan de jeu (jeu.py)
        ed = entame_et_defense(d, r["contrat"], r["declarant"], r["encheres"])
        out.update(entame=ed["entame"],
                   defense=avec_coach("", " ".join(x for x in (ed["pourquoi"],                      # la défense : le coach,
                       coach.conseil_troisieme(d, r["contrat"], r["declarant"], ed["entame"], r["encheres"]),   # raison de l'entame
                       coach.conseil_defense(d, r["contrat"], r["declarant"], ed["entame"], r["encheres"])) if x)),   # d'abord, puis le 1er pli
                   plan=avec_coach("", coach.redaction_plan(d, r["contrat"], r["declarant"], ed["entame"], r["encheres"])),   # tout le plan : le coach
                   vues=cartes_vues(d, r["contrat"], r["declarant"], ed["entame"]))
    return out


def conseil_pour(d, enc, entame=None):
    """Le conseil du coach (plan et défense) pour un autre contrat que le sien : celui des enchères enc (grille Ouest,
    Nord, Est, Sud, comme dans une analyse), avec l'entame donnée ({"joueur", "carte"}) ou celle des règles. Pour que
    l'expert commente toujours le coach, même quand il ne joue pas le contrat du programme (l'utilisateur, 2026-11-10).
    {} pour une donne passée ou incomplète."""
    import coach
    from build_pdf import MARQUE_COACH
    from comparer import final, GRID
    if not d.get("mains"): return {}
    c, decl, dbl = final(enc, d["donneur"])
    if c == "passe" or not decl: return {}
    cells = [x for row in enc for x in row]
    appels = [x for x in cells[GRID.index(d["donneur"]):] if x not in ("", "–")]
    contrat = c + "X" * dbl
    ed = entame_et_defense(d, contrat, decl, appels)
    lead, pourquoi = ed["entame"], ed["pourquoi"]
    if entame and entame.get("carte") and entame.get("carte") != (lead or {}).get("carte"):
        lead, pourquoi = entame, ""                         # l'entame de l'expert : la raison des règles ne vaut plus
    defense = " ".join(x for x in (pourquoi, coach.conseil_troisieme(d, contrat, decl, lead, appels),
                                   coach.conseil_defense(d, contrat, decl, lead, appels)) if x)
    plan = coach.redaction_plan(d, contrat, decl, lead, appels)
    return {k: MARQUE_COACH + " " + v for k, v in (("plan", plan), ("defense", defense)) if v}


def coach_pour_expert(d, a_exp, a_std):
    """L'analyse de l'expert d'une donne, avec le conseil du coach (pris dans l'analyse standard) avant chaque avis de
    l'expert, en plan et en défense, même quand l'expert joue un autre contrat (l'utilisateur, 2026-11-10 : un seul
    passage chez Claude) : le coach parle alors du sien, nommé en tête (« Pour 4♥ par Nord : »), et l'expert le commente.
    Un plan que l'expert a écrit lui-même (analyses d'avant) est gardé tel quel. L'analyse rangée ne change pas."""
    from build_pdf import MARQUE_AVIS, MARQUE_COACH, SEAT, decouper_avis
    from comparer import final
    if not (a_exp and a_std and a_exp.get("enc") and a_std.get("enc")): return a_exp
    out = dict(a_exp, enc_coach=a_std["enc"],              # les enchères du coach, montrées à côté quand elles diffèrent,
               notes_coach=a_std.get("notes") or "")      # et ses explications, avant l'avis de l'expert (2026-12-13)
    ce, cs = final(a_exp["enc"], d["donneur"]), final(a_std["enc"], d["donneur"])
    autre = ce[:2] != cs[:2]                                # l'expert joue un autre contrat (même de l'autre camp)
    for k in ("plan", "defense"):
        coach = decouper_avis(a_std.get(k) or "")[1]
        texte = out.get(k) or ""
        if not coach or not texte or "Le conseil du coach" in texte:
            continue
        prog, _, avis = texte.partition(MARQUE_AVIS)
        if prog.strip() and autre:                         # une analyse d'avant : l'expert y a écrit son propre plan ; gardé
            continue
        out[k] = MARQUE_COACH + " " + coach + (MARQUE_AVIS + avis if avis else "")
    if autre:                                              # le coach parle de son contrat : on le nomme en tête de son conseil
        c, decl = cs[0] + "X" * cs[2], cs[1]
        for k in ("plan", "defense"):
            t = out.get(k) or ""
            if decl and MARQUE_COACH in t and "<i>Pour " not in t:
                out[k] = t.replace(MARQUE_COACH, MARQUE_COACH + f" <i>Pour {c} par {SEAT[decl]} :</i>", 1)
    return out


MARQUE_PLUS = "<br/><b>Pour aller plus loin :</b> "    # le paragraphe que l'IA ajoute au conseil du coach (rapport des membres)


def texte_membres(m, k):
    """(texte, mode) du bloc « membres » de l'expert pour k (encheres, plan, defense) : mode « ajout » (après le conseil du
    coach) ou « remplace » (à sa place) ; ("", "ajout") s'il n'y en a pas."""
    v = (m or {}).get(k)
    if isinstance(v, dict): return (v.get("texte") or "").strip(), "remplace" if v.get("mode") == "remplace" else "ajout"
    return (v or "").strip() if isinstance(v, str) else "", "ajout"


def coach_pour_membres(d, a_std, a_exp, vues=None):
    """Le rapport des membres (2026-12-13) : l'analyse du coach, sans l'expert, avec ce que l'IA a écrit pour les membres
    (le bloc « membres » de l'analyse de l'expert) : un paragraphe « Pour aller plus loin » après le conseil du coach, ou
    un texte à sa place quand le coach se trompe. Quand l'expert recommande d'autres enchères, ce sont les siennes, avec
    son texte pour les membres ; un autre contrat ou une autre entame : son plan et sa défense. Sans bloc « membres »
    (analyses d'avant), ou s'il manque un texte que le contrat rend nécessaire : le coach seul. vues : les cartes vues
    du contrat de l'expert. Renvoie (analyse de la donne, True si l'IA y a ajouté quelque chose)."""
    from build_pdf import MARQUE_COACH, decouper_avis
    from comparer import final
    m = (a_exp or {}).get("membres")
    if not (a_std and a_exp and isinstance(m, dict) and a_exp.get("enc") and a_std.get("enc")): return a_std, False
    norm = lambda g: [[x for x in r] for r in g if any(x for x in r)]
    meme_enc = norm(a_exp["enc"]) == norm(a_std["enc"])
    ce, cs = final(a_exp["enc"], d["donneur"]), final(a_std["enc"], d["donneur"])
    autre = (ce[0][1:], ce[1]) != (cs[0][1:], cs[1])       # une autre dénomination ou un autre déclarant (le palier seul
    autre_entame = autre or (a_exp.get("entame") != a_std.get("entame"))   # ne change ni le plan ni la défense)
    te, me = texte_membres(m, "encheres"); tp, mp = texte_membres(m, "plan"); td, md = texte_membres(m, "defense")
    if (not meme_enc and not te) or (autre and not tp) or (autre_entame and not td and (a_exp.get("defense") or a_std.get("defense"))):
        return a_std, False                                # il manque ce qui irait avec les enchères de l'expert
    out = dict(a_std, auto=True)
    def avec(texte_std, t, mode, forcer):
        prog, coach, _ = decouper_avis(texte_std or "")
        if not t: return texte_std
        if forcer or mode == "remplace": return (prog if not forcer else "") + MARQUE_COACH + " " + t
        return (texte_std or "") + MARQUE_PLUS + t
    if not meme_enc: out["enc"] = a_exp["enc"]
    out["notes"] = avec(a_std.get("notes"), te, me, not meme_enc)
    out["plan"] = avec(a_std.get("plan"), tp, mp, autre)
    if a_exp.get("entame"): out["entame"] = a_exp["entame"]
    out["defense"] = avec(a_std.get("defense"), td, md, autre_entame)
    if a_exp.get("comm"):                                  # le commentaire de l'expert, sans les phrases qui parlent du coach
        phrases = re.split(r"(?<=[.!?])\s+", a_exp["comm"])  # ou de l'expert (ses enchères ne sont pas dans ce rapport)
        garde = " ".join(p for p in phrases if not re.search(r"\b(coach|l'expert)\b", re.sub(r"<[^>]+>", "", p), re.I))
        if garde.strip(): out["comm"] = garde
    if autre and vues: out["vues"] = vues
    return out, bool(te or tp or td)


def avec_texte_membres(x, a_exp):
    """Le rapport du développeur : à la fin de chaque avis de l'expert, ce que l'IA a écrit pour les membres (à relire)."""
    from build_pdf import MARQUE_AVIS
    m = (a_exp or {}).get("membres")
    if not isinstance(m, dict): return x
    x = dict(x)
    for k, cle in (("encheres", "notes"), ("plan", "plan"), ("defense", "defense")):
        t, mode = texte_membres(m, k)
        if not t: continue
        quoi = "à la place du conseil du coach" if mode == "remplace" else "après le conseil du coach"
        ajout = f"<br/><b>Dans le rapport des joueurs ({quoi}) :</b> {t}"   # « joueurs » plutôt que « membres » (l'utilisateur, 2026-12-13)
        x[cle] = (x.get(cle) or "") + (ajout if cle == "notes" or MARQUE_AVIS in (x.get(cle) or "") else MARQUE_AVIS + ajout)
    return x


def joindre(*textes):
    """Les textes non vides, sans répéter une phrase déjà dite."""
    out = []
    for t in textes:
        if t and t not in " ".join(out): out.append(t)
    return " ".join(out)


def entame_valide(d, decl, carte):
    """La carte est-elle dans la main de l'entameur (à gauche du déclarant) ? « ♦A », « ♠X »…"""
    try:
        return carte[1:] in d["mains"][LHO[decl]].split()["♠♥♦♣".index(carte[0])]
    except (KeyError, IndexError, ValueError):
        return False


def cartes_vues(d, contrat, decl, entame):
    """La dernière section d'une donne : ce que le contrat recommandé donne, toutes cartes vues."""
    if not entame_valide(d, decl, entame.get("carte", "")):    # une analyse mal écrite : on ne rejoue pas une carte absente
        print(f"ATTENTION donne {d['n']} : entame {entame.get('carte')} absente de la main de {LHO[decl]} "
              f"(l'entameur, à gauche de {decl}) : cartes vues sautées")
        return ""
    return " ".join(x for x in (apres_coup(d, contrat, decl, entame),
                                coups.phrase(d["mains"], contrat, decl, entame["carte"])) if x)


def coups_tables(d):
    """Squeeze, mise en main, laisser-passer et coup à blanc dans les contrats les plus joués."""
    vus = {}
    for t in d.get("tables", []):
        e = t.get("entame") or None
        if not t.get("declarant") or not t.get("contrat", "")[:1].isdigit(): continue   # donne passée : pas de jeu
        if e and not entame_valide(d, t["declarant"], e): e = None   # entame mal saisie
        k = (t["contrat"], t["declarant"], e)
        vus[k] = vus.get(k, 0) + 1
    return joindre(*[coups.phrase(d["mains"], *k) for k, _ in sorted(vus.items(), key=lambda x: -x[1])[:2]])


def preparer_donnees():
    """Au premier lancement : les réglages et le dossier de l'utilisateur ; l'ancien rangement est mis à jour."""
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    migrer()
    os.makedirs(SEANCES, exist_ok=True); os.makedirs(RAPPORTS, exist_ok=True)
    if not os.path.exists(CONFIG): shutil.copy(os.path.join(RACINE, "bridge-coach.exemple.ini"), CONFIG)


def migrer():
    """Une fois : reports/ devient rapports/ (les PDF y passent) et chaque <nom>-donnes.json devient <nom>.jb.json,
    avec sa source et ses joueurs (<nom>-paires.json y est fondu puis retiré) ; les analyses rangées à part entrent
    dans leur .jb.json (fondre_analyses)."""
    ancien = os.path.join(DONNEES, "reports")
    if os.path.isdir(ancien):
        for r, _, fs in os.walk(ancien):
            for f in fs:
                if f == ".DS_Store": continue
                cible = os.path.join(RAPPORTS, os.path.relpath(os.path.join(r, f), ancien))
                os.makedirs(os.path.dirname(cible), exist_ok=True)
                os.replace(os.path.join(r, f), cible)
        shutil.rmtree(ancien, ignore_errors=True)
    for f in glob_seances("*" + ANCIEN):
        base = f[:-len(ANCIEN)]
        if os.path.exists(base + BC): continue
        data = json.load(open(f, encoding="utf-8"))
        source, origine = source_d_origine(base)
        entete(data, source, origine)
        paires = base + "-paires.json"
        if os.path.exists(paires): fondre_paires(data, json.load(open(paires, encoding="utf-8")))
        ecrire_bc(data, base + BC)
        os.remove(f)
        if os.path.exists(paires): os.remove(paires)
    fondre_analyses()
    renommer_extension(ANCIEN_BC, BC)


def renommer_extension(avant, apres):
    """Les séances de seances/ (versions/ et brouillon compris) et de la corbeille passent de l'extension avant à apres,
    sauf si le nouveau nom est pris. Au premier lancement de la 2.0 : .bc.json devient .jb.json ; « Annuler la mise à
    jour » vers une version 1.x fait l'inverse d'abord (onglet_fichier), pour qu'elle retrouve ses séances."""
    n = 0
    for dossier in (SEANCES, os.path.join(DONNEES, "corbeille")):
        for r, _, fs in os.walk(dossier):
            for f in fs:
                if f.endswith(avant) and not os.path.exists(os.path.join(r, f[:-len(avant)] + apres)):
                    os.replace(os.path.join(r, f), os.path.join(r, f[:-len(avant)] + apres)); n += 1
    return n


def source_d_origine(base):
    """(type, fichier) de l'original rangé à côté d'une séance : le .bws, la feuille de route .pdf (son nom peut
    avoir des espaces), sinon un entraînement ou une source inconnue."""
    nom = os.path.basename(base)
    if nom.startswith("entrainement-"): return "entrainement", nom
    for f in sorted(os.listdir(os.path.dirname(base))):
        ext = os.path.splitext(f)[1].lower()
        if ext in (".bws", ".pdf", ".pbn") and nom_seance(f) == nom:
            return {".bws": "bws", ".pdf": "feuille-de-route", ".pbn": "pbn"}[ext], f
    return "inconnue", nom


def glob_seances(motif):
    import glob
    return sorted(glob.glob(os.path.join(glob.escape(SEANCES), "*", motif)))


def entete(data, source, fichier):
    """Le format, sa version et d'où vient la séance ; joueurs : la liste vide si rien n'est connu."""
    import datetime
    data["format"] = "bridge-coach"; data["version"] = VERSION
    data.setdefault("source", {"type": source, "fichier": fichier,
                               "importe": datetime.datetime.now().isoformat(timespec="seconds")})
    data.setdefault("joueurs", {})
    data.setdefault("alertes", [])
    for k, p in data.get("paires", {}).items():           # les initiales connues, sans nom complet
        if k not in data["joueurs"] and p.get("nom"):
            data["joueurs"][k] = [{"initiales": x} for x in p["nom"].split("/")]


def ecrire_bc(data, chemin):
    """Le fichier J'ai bridge, champs d'en-tête en premier, les analyses à la fin. Écrit sous un nom provisoire puis
    mis à sa place d'un coup : une coupure en cours d'écriture ne laisse jamais un fichier à moitié écrit."""
    import datetime
    if isinstance(data.get("fichier"), dict): data["fichier"]["modifie_le"] = datetime.datetime.now().isoformat(timespec="seconds")
    tete = {k: data[k] for k in ("format", "version", "fichier", "source", "session", "joueurs") if k in data}
    corps = dict(tete, **{k: v for k, v in data.items() if k not in tete and k != "analyses"})
    if data.get("analyses"): corps["analyses"] = data["analyses"]
    provisoire = chemin + ".provisoire"
    with open(provisoire, "w", encoding="utf-8") as f: json.dump(corps, f, ensure_ascii=False, indent=1)
    os.replace(provisoire, chemin)


# ---------------------------------------------------------------- les analyses, rangées dans le .jb.json
ANALYSES = ("standard", "expert")       # "standard" : celle du programme, refaite à chaque fois ; "expert" : celle de Claude


def lire_bc(chemin):
    return json.load(open(chemin, encoding="utf-8"))


def analyse_de(chemin, quoi):
    """L'analyse "standard" ou "expert" de la séance ({"systeme", "donnes": {…}, "fait_le"…}), ou None."""
    try:
        return (lire_bc(chemin).get("analyses") or {}).get(quoi)
    except (OSError, ValueError):
        return None


def ecrire_analyse(chemin, quoi, an, dater=True):
    """Range l'analyse dans le .jb.json (None la retire). Le fichier d'avant est d'abord copié dans versions/ :
    toujours pour l'analyse de l'expert, qui ne se refait pas ; au plus toutes les 10 minutes sinon. dater : "fait_le"
    devient maintenant (False quand on retire seulement des donnes, comme après une donne modifiée)."""
    import datetime, edition
    edition.garder_version(chemin, force=quoi == "expert")
    data = lire_bc(chemin); ans = data.setdefault("analyses", {})
    if an is None:
        ans.pop(quoi, None)
    else:
        an = dict(an)
        if dater or "fait_le" not in an: an["fait_le"] = datetime.datetime.now().isoformat(timespec="seconds")
        ans[quoi] = an
        if dater:
            import fichiers
            fichiers.journal(data, "Analyse du coach faite" if quoi == "standard" else "Analyse de l'expert ajoutée")
    ecrire_bc(data, chemin)


def fondre_standard(chemin, neuves, vide, fini=True):
    """Ajoute à l'analyse du coach celles de quelques donnes : {"4": (la donne lue, son analyse)}. Une donne changée depuis
    (mains, donneur, vulnérabilité, numéro) est laissée : son analyse n'est plus la bonne. vide : l'en-tête d'une première
    analyse ; fini : la dernière fois (la date et le journal)."""
    data = lire_bc(chemin); la = {str(d["n"]): d for d in data["donnes"]}
    memes = lambda a, b: b is not None and all(a.get(k) == b.get(k) for k in ("mains", "donneur", "vul"))
    bonnes = {n: a for n, (d, a) in neuves.items() if memes(d, la.get(n))}
    an = (data.get("analyses") or {}).get("standard") or dict(vide, donnes={})
    donnes = {k: v for k, v in dict(an.get("donnes") or {}, **bonnes).items() if k in la}
    ecrire_analyse(chemin, "standard", dict(an, donnes=donnes), dater=fini)


def fondre_analyses():
    """Une fois : les anciens <nom>-standard.json et <nom>-expert.json entrent dans leur .jb.json ; eux et les copies
    -expert-avant-<date>.json vont dans versions/, sous leur nom (rien n'est effacé)."""
    import datetime, glob
    for c in glob_seances("*" + BC):
        base = c[:-len(BC)]
        vieux = [(q, base + f"-{q}.json") for q in ANALYSES if os.path.exists(base + f"-{q}.json")]
        avant = glob.glob(glob.escape(base) + "-expert-avant-*.json")
        if not vieux and not avant: continue
        data = lire_bc(c); ans = data.setdefault("analyses", {})
        for q, f in vieux:
            if q in ans: continue
            try:
                an = json.load(open(f, encoding="utf-8"))
            except ValueError:
                continue                                    # illisible : il part dans versions/ tel quel
            an.setdefault("fait_le", datetime.datetime.fromtimestamp(os.path.getmtime(f)).isoformat(timespec="seconds"))
            ans[q] = an
        if not ans: data.pop("analyses")
        ecrire_bc(data, c)
        rangement = os.path.join(os.path.dirname(c), "versions")
        os.makedirs(rangement, exist_ok=True)
        for f in [f for _, f in vieux] + avant:
            os.replace(f, os.path.join(rangement, os.path.basename(f)))


def noms_complets(data):
    """{paire: [nom, nom]} pour --avec-noms : seulement les paires dont les deux noms sont connus."""
    return {k: [j["nom"] for j in v] for k, v in data.get("joueurs", {}).items()
            if v and all(j.get("nom") for j in v)}


def dossier_configure():
    """Le dossier de Bridgemate, où chercher les .bws. Le programme ne fait qu'y lire : il travaille sur une copie.
    Un chemin relatif part du dossier de l'utilisateur."""
    d = reglage("bridgemate", "~/Documents/bridgemate-files")
    return d if os.path.isabs(d) else os.path.join(DONNEES, d)


def date_du_fichier(f):
    """Pour le tri : la date que porte le nom (Bridgemate : …23102026… = 23/10/2026 ; ou AAAA-MM-JJ),
    sinon la date du fichier."""
    import datetime
    nom = os.path.basename(f)
    m = re.search(r"(\d{4})-(\d\d)-(\d\d)", nom)
    if m: return f"{m[1]}-{m[2]}-{m[3]}"
    for m in re.finditer(r"(?=(\d\d)(\d\d)(20\d\d))", nom):     # JJMMAAAA
        try: return datetime.date(int(m[3]), int(m[2]), int(m[1])).isoformat()
        except ValueError: pass
    return datetime.datetime.fromtimestamp(os.path.getmtime(f)).strftime("%Y-%m-%d")


def seances_du_dossier(dossier):
    """Les .bws du dossier, sous-dossiers compris, du plus récent au plus ancien."""
    return sorted((os.path.join(r, f) for r, _, fs in os.walk(dossier) for f in fs if f.lower().endswith(".bws")),
                  key=lambda f: (date_du_fichier(f), os.path.getmtime(f)), reverse=True)


def nom_seance(chemin):
    """Le nom de la séance dans seances/ et rapports/ : sans extension, sans date en tête, sans espace."""
    base = os.path.basename(chemin)
    for ext in (BC, ANCIEN_BC, ANCIEN, ".json", ".bws", ".pdf", ".pbn", ".html"):   # .jb.json (.bc.json avant la 2.0), .bws, séance simulée .json, feuille de route .pdf, .pbn, page FFB
        if base.lower().endswith(ext): base = base[:-len(ext)]; break
    base = re.sub(r"^\d{4}-\d\d-\d\d-", "", base)        # déjà rangée : pas de date en double
    return re.sub(r"\s+", "-", base.strip())               # pas d'espace dans les noms de fichier


def nom_court(nom):
    """Le nom de la séance dans rapports/, après la date mise en tête : sans la date qu'il contient, et
    l'heure qui la suit passe devant (entrainement-2026-11-01-224232 → 224232-entrainement)."""
    m = re.search(r"-?\d{4}-\d\d-\d\d(?:-(\d{6}))?(?=-|$)", nom)
    if not m: return nom
    reste = (nom[:m.start()] + nom[m.end():]).strip("-")
    return "-".join(x for x in (m[1], reste) if x) or nom


def choisir_seance():
    """Liste les .bws du dossier configuré (sous-dossiers compris), du plus récent au plus ancien,
    dix à la fois."""
    dossier = dossier_configure()
    if not os.path.isdir(dossier):
        raise SystemExit(f"Dossier introuvable : {dossier} (à régler dans {CONFIG})")
    fichiers = seances_du_dossier(dossier)
    if not fichiers:
        raise SystemExit(f"Aucun fichier .bws dans {dossier} (dossier réglé dans {CONFIG})")
    debut = 0
    while True:
        page = fichiers[debut:debut + 10]
        print(f"Fichiers .bws dans {dossier}, du plus récent au plus ancien :")
        for k, f in enumerate(page, 1):
            print(f"  {k:2}  {date_du_fichier(f)}  {os.path.relpath(f, dossier)}")
        suite = debut + 10 < len(fichiers)
        try:
            r = input(f"Numéro (1–{len(page)}, Entrée = 1{', s = suivants' if suite else ''}, q = quitter) : ").strip().lower()
        except EOFError:
            r = ""
        if r == "q": raise SystemExit(0)
        if r == "s" and suite: debut += 10; continue
        if r == "": return page[0]
        if r.isdigit() and 1 <= int(r) <= len(page): return page[int(r) - 1]
        print("Réponse non comprise.")


FICHIER_NOMS = []                                         # --avec-noms : le JSON provisoire des noms


def fondre_paires(data, paires):
    """<nom>-paires.json (feuille de route) : {"6": "AM/BD", …, "noms": {"6": ["nom", "nom"]}} : les initiales
    partout, et les noms complets dans "joueurs"."""
    noms = paires.get("noms", {})
    ini = {k: v for k, v in paires.items() if k != "noms"}
    for d in data["donnes"]:
        for t in d["tables"]:
            t["nom_ns"] = ini.get(str(t["paire_ns"]), t["nom_ns"])
            t["nom_eo"] = ini.get(str(t["paire_eo"]), t["nom_eo"])
    for k, p in data.get("paires", {}).items():
        p["nom"] = ini.get(k, p["nom"])
    joueurs = data.setdefault("joueurs", {})
    for k in set(ini) | set(noms):
        i = (ini.get(k) or "").split("/") if ini.get(k) else []
        n = noms.get(k, [])
        joueurs[k] = [dict({"initiales": i[x]} if x < len(i) else {}, **({"nom": n[x]} if x < len(n) else {}))
                      for x in range(max(len(i), len(n)))]


def joueurs_bws(data, complets, licences=None):
    """Les joueurs d'une séance tirée d'un .bws : initiales de "paires", nom complet et numéro de licence FFB du .bws (en
    mémoire). La licence reconnaît un joueur mieux que son nom (accents, nom d'usage) ; elle reste sur l'ordinateur."""
    out = {}
    licences = licences or {}
    for k, p in data.get("paires", {}).items():
        if not p.get("nom"): continue
        n = complets.get(k, []); lic = licences.get(k, [])
        out[k] = [dict({"initiales": x}, **({"nom": n[i]} if i < len(n) else {}),
                       **({"licence": lic[i]} if i < len(lic) and lic[i] else {})) for i, x in enumerate(p["nom"].split("/"))]
    return out


def donnes_pretes(chemin):
    """Le contenu d'un fichier J'ai bridge (.jb.json, ou l'ancien -donnes.json), ou None pour un autre fichier. Une séance simulée est
    aussi un .json, mais sans "donnes" : ce sont les tables d'un .bws."""
    if not chemin.lower().endswith(".json"): return None
    try:
        data = json.load(open(chemin, encoding="utf-8"))
    except ValueError:
        raise SystemExit(f"{os.path.basename(chemin)} n'est pas un fichier de données lisible.")
    if not isinstance(data, dict) or "tables" in data: return None
    if data.get("donnes") == [] and "date" in data.get("session", {}):
        raise SystemExit("Cette séance n'a encore aucune donne : ajoutez-en dans l'onglet Donnes.")
    if not data.get("donnes") or "date" not in data.get("session", {}):
        raise SystemExit(f"{os.path.basename(chemin)} n'est pas un fichier de données lisible.")
    data.setdefault("alertes", [])
    return data


def verifier_fichier(chemin):
    """Un .bws est une base Access. Les sauvegardes de FFBClubNet portent aussi l'extension .bws,
    mais ce sont des archives 7-Zip protégées par un mot de passe : on le dit clairement."""
    if chemin.lower().endswith(".json"): return
    debut = open(chemin, "rb").read(32)
    if debut[:2] == b"7z":
        raise SystemExit(f"{os.path.basename(chemin)} n'est pas un vrai .bws : c'est une archive 7-Zip (sauvegarde "
                         "FFBClubNet), protégée par un mot de passe.\nIl faut le .bws d'origine de Bridgemate "
                         "Control Software, ou l'extraire de l'archive avec son mot de passe.")
    if b"Standard Jet DB" not in debut and b"Standard ACE DB" not in debut:
        raise SystemExit(f"{os.path.basename(chemin)} n'est pas un fichier Bridgemate (.bws) lisible.")


class Chrono:
    """Le temps de chaque étape de l'analyse, écrit dans rapports/derniere-analyse.txt : de quoi voir ce qui est lent
    sur un autre ordinateur (nombre de cœurs, mémoire, processus du solveur, repli sur un seul cœur)."""
    def __init__(self):
        self.debut = self.t = time.time(); self.etapes = []

    def etape(self, nom):
        maintenant = time.time(); self.etapes.append((nom, maintenant - self.t)); self.t = maintenant

    def ecrire(self, n):
        import datetime, platform
        self.etape("fin (rapport expert et comparaison)")
        total = time.time() - self.debut
        lignes_txt = [f"Analyse du {datetime.datetime.now():%d/%m/%Y %H:%M}", f"Système : {platform.platform()}",
                      f"Python : {platform.python_version()}", f"Cœurs : {os.cpu_count()}, mémoire : {lignes._memoire():.1f} Go, disponible : {lignes._memoire(libre=True):.1f} Go, "
                      f"processus du solveur : {lignes.nb_processus()}",
                      "Repli sur un seul cœur : " + (", ".join(lignes.REPLIS) if lignes.REPLIS else "non"),
                      f"Total : {total / 60:.1f} min pour {n} donnes", ""]
        lignes_txt += [f"{nom:<40} {s:7.1f} s" for nom, s in self.etapes if s >= 0.05]
        try:
            os.makedirs(RAPPORTS, exist_ok=True)
            with open(os.path.join(RAPPORTS, "derniere-analyse.txt"), "w", encoding="utf-8") as f: f.write("\n".join(lignes_txt) + "\n")
        except OSError:
            pass


def main():
    if os.environ.get("BRIDGE_COACH_DOUCEMENT") and hasattr(os, "nice"): os.nice(10)   # l'analyse lancée toute seule : après vous
    lignes.PARALLELE = True                                # le déclarant simulé, sur tous les cœurs
    preparer_donnees()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    choisi = {k: a.split("=", 1)[1] for a in sys.argv[1:] for k in ("--nom", "--titre", "--date", "--donne", "--donnes", "--niveau", "--pages") if a.startswith(k + "=")}
    seule = int(choisi["--donne"]) if choisi.get("--donne", "").isdigit() else None   # avec --rapports : une seule donne, à imprimer
    sans = "--sans-analyse" in sys.argv; avec_noms = "--avec-noms" in sys.argv; importer = "--importer" in sys.argv
    rapports_seuls = "--rapports" in sys.argv; analyse_seule = "--analyse-seule" in sys.argv
    a_revoir = "--a-revoir" in sys.argv                    # avec --rapports : le rapport des donnes à revoir seulement
    niveau = choisi.get("--niveau") or ("coach" if sans else "expert")   # faits | coach | expert
    if niveau not in ("faits", "coach", "expert"):
        raise SystemExit(f"Niveau inconnu : {niveau} (faits, coach ou expert).")
    sans = niveau != "expert"
    choix_n = [seule] if seule else [int(x) for x in re.split(r"[ ,;]+", choisi.get("--donnes", "")) if x.isdigit()]
    pages = set(filter(None, choisi["--pages"].split(","))) if "--pages" in choisi \
        else {"champ", "parcours", "synthese", "comparaison"} | ({"noms"} if avec_noms else set())
    avec_noms = "noms" in pages and not seule
    if not args: args = [choisir_seance()]
    if len(args) == 1 and os.path.isdir(args[0]):         # un dossier : les pages du site de la FFB qu'il contient
        import ffb_html
        try: args = [ffb_html.pages_du_tournoi(args[0])[1][0]]
        except ffb_html.ErreurFFB as ex: raise SystemExit(str(ex))
    if len(args) != 1 or not os.path.isfile(args[0]):
        raise SystemExit("Usage : ./rapport.sh [séance.bws] [--sans-analyse] [--avec-noms] [--importer] [--rapports] [--analyse-seule] "
                         "[--a-revoir] [--donne=N] [--donnes=1,4,7] [--niveau=faits|coach|expert] [--pages=champ,parcours,synthese,noms,comparaison]")

    bws = os.path.abspath(args[0])
    source = {".bws": "bws", ".pdf": "feuille-de-route", ".json": "simulation", ".pbn": "pbn", ".html": "ffb-html",
              ".htm": "ffb-html"}.get(os.path.splitext(bws)[1].lower(), "inconnue")
    import fichiers
    origine = fichiers.nom_d_origine(bws)
    if bws.lower().endswith(".pdf"):
        import ffb_pdf
        if ffb_pdf.est_page_ffb(bws): source = "ffb-pdf"   # une page « Donne n° » du site de la FFB, imprimée en PDF
    if source == "feuille-de-route":                       # feuille de route FFBClubNet : devient une séance JSON
        from feuille_route import convertir
        T, _ = convertir(bws)
        bws = os.path.join(tempfile.mkdtemp(), nom_seance(bws) + ".json")
        json.dump({"format": "tables Bridgemate (feuille de route FFBClubNet)", "tables": T},
                  open(bws, "w"), ensure_ascii=False)
    nom = nom_seance(bws)
    originel = os.path.abspath(args[0])                    # le fichier importé, avant toute conversion

    if source == "ffb-pdf":                                # la même page, imprimée en PDF (ffb_pdf.py)
        import ffb_pdf
        try:
            pret, data = None, ffb_pdf.seance(bws, date=choisi.get("--date"))
        except ffb_pdf.ErreurFFB as ex:
            raise SystemExit(str(ex))
    elif source == "ffb-html":                             # les pages de résultats du site de la FFB
        import ffb_html
        try:
            pret, data = None, ffb_html.seance(bws, date=choisi.get("--date"))   # --date=AAAA-MM-JJ : pages sans date
        except ffb_html.ErreurFFB as ex:
            raise SystemExit(str(ex))
        nom = ffb_html.reference(bws) or nom
    elif bws.lower().endswith(".pbn"):                     # PBN : les donnes (et une table jouée quand il la donne)
        from pbn import seance as seance_pbn, ErreurPBN
        try:
            pret, data = None, seance_pbn(bws)
        except ErreurPBN as ex:
            raise SystemExit(f"{os.path.basename(bws)} : {ex}")
    else:
        verifier_fichier(bws)
        pret = donnes_pretes(bws)
        data = pret or extraire(bws)
    if not pret and bws.lower().endswith(".bws"):          # l'heure du tournoi, pour le titre proposé
        try:
            from bws_extract import lire as lire_bws
            h = (lire_bws(bws).get("Session") or [{}])[0].get("Time")
            if h: data["session"]["heure"] = h.strftime("%H:%M")
        except Exception:
            pass
    j, m, a = data["session"]["date"].split("/")
    date = f"{a}-{m}-{j}"
    DATA = os.path.join(SEANCES, f"{a}-{m}"); SORTIE = os.path.join(RAPPORTS, f"{a}-{m}")
    if pret and bws.endswith(BC) and os.path.dirname(os.path.dirname(bws)) == os.path.abspath(SEANCES):
        DATA = os.path.dirname(bws); nom = os.path.basename(bws)[:-len(BC)]   # déjà rangée : elle reste où elle est, sous son nom
    if not pret:                                           # un import : le nom et le titre choisis, sinon ceux proposés
        titre = choisi.get("--titre") or (fichiers.entete(fichiers.deja_importe(originel)).get("session", {}).get("titre")
                                          if fichiers.deja_importe(originel) else None) \
                or fichiers.titre_propose(data, source)
        deja = fichiers.deja_importe(originel)
        nom = fichiers.nettoyer_nom(choisi["--nom"]) if choisi.get("--nom") else \
            os.path.basename(deja)[:-len(BC)] if deja else fichiers.nom_libre(DATA, fichiers.nom_propose(data, titre, source))
    os.makedirs(DATA, exist_ok=True); os.makedirs(SORTIE, exist_ok=True)
    fichier = lambda suite: os.path.join(DATA, nom + suite)   # seances : le nom choisi (la date d'abord)
    donnes = seance = fichier(BC)                          # donnes peut devenir une copie provisoire ; seance reste le fichier
    if not pret:                                           # importée : le fichier J'ai bridge se fait ici
        data["joueurs"] = joueurs_bws(data, {str(k): v for k, v in JOUEURS.items()}, {str(k): v for k, v in LICENCES.items()})
        entete(data, source, origine)
        fichiers.nouvel_entete(data, source, originel, titre)
        if os.path.exists(donnes):                         # réimport : les noms complets déjà saisis restent
            ancien = json.load(open(donnes, encoding="utf-8"))
            avant = ancien.get("joueurs", {})
            for k, v in data["joueurs"].items():
                for j, w in zip(v, avant.get(k, [])):
                    if w.get("nom") and not j.get("nom"): j["nom"] = w["nom"]
            ans = ancien.get("analyses")
            if ans: data["analyses"] = ans                 # réimport : les analyses restent
            s_av = ancien.get("session") or {}
            if s_av.get("marque_choisie"):                 # réimport : la marque choisie sur la page Séance reste
                data["session"].update(marque=s_av["marque"], marque_choisie=True)
            if isinstance(ancien.get("fichier"), dict):    # réimport : le fichier garde sa naissance et son histoire
                data["fichier"] = dict(ancien["fichier"], journal=ancien["fichier"].get("journal", []))
                fichiers.journal(data, f"Réimportée de {os.path.basename(originel)}")
            import edition
            edition.garder_version(donnes, force=True)
            import verifier                                # réimport : les déclarants corrigés le restent
            verifier.rejouer(data, ancien.get("corrections"), s_av.get("places_corrigees"))
        import verifier                                    # les incohérences de saisie (entame, double mort)
        deja = set(data["alertes"])
        data["alertes"] += [m for m in verifier.messages(data) if m not in deja]
    else:
        entete(data, "inconnue", origine)
    for paires in (fichier("-paires.json"), os.path.join(DATA, nom_seance(originel) + "-paires.json")):
        if os.path.exists(paires):                         # feuille de route : initiales (et noms) à part
            fondre_paires(data, json.load(open(paires, encoding="utf-8"))); break
    if avec_noms:
        complets = noms_complets(data)
        if not complets: raise SystemExit("Les noms complets des joueurs ne sont pas disponibles pour cette séance.")
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)     # jamais dans seances/
        json.dump(complets, tmp, ensure_ascii=False); tmp.close()
        atexit.register(os.unlink, tmp.name)
        FICHIER_NOMS.append(tmp.name)
    # l'original n'est pas copié : une fois importé, la séance n'en a plus besoin (l'utilisateur, 2026-11-12)
    print(f"Séance : {donnes}")
    partielle = analyse_seule and bool(choix_n) and pret   # --analyse-seule --donnes=… : ces donnes-là, fondues dans l'analyse
    if not partielle: ecrire_bc(data, donnes)              # (la séance peut être modifiée pendant ce temps : pas réécrite ici)
    if importer:                                           # --importer : le fichier J'ai bridge seulement
        print(f"Fichier prêt : {donnes}", flush=True)
        return
    a_finir = [d["n"] for d in data["donnes"] if d.get("a_completer")]
    if a_finir:                                            # donnes en cours de saisie : ni analyse ni rapport
        print(f"Donnes à compléter, laissées de côté : {', '.join(map(str, a_finir))}")
        data["donnes"] = [d for d in data["donnes"] if not d.get("a_completer")]
        if not data["donnes"]: raise SystemExit("Aucune donne complète dans cette séance : complétez-en au moins une.")
        tmp = tempfile.NamedTemporaryFile("w", suffix=BC, delete=False)   # les rapports lisent ce fichier-ci
        json.dump(data, tmp, ensure_ascii=False); tmp.close(); atexit.register(os.unlink, tmp.name)
        donnes = tmp.name
    print(f"{len(data['donnes'])} donnes, séance du {data['session']['date']}, {data['session']['tables']} tables")
    for x in data["alertes"]: print("ALERTE :", x)

    # analyse automatique (enchères SEF + commentaire), toujours régénérée et enregistrée
    # vues : tout ce qui demande de voir les cartes, en dernière section (jamais dans le plan)
    chrono = Chrono()
    tables = {str(d["n"]): coups_tables(d) for d in data["donnes"] if not partielle or d["n"] in choix_n}
    chrono.etape("coups des tables (cartes vues)")
    if rapports_seuls:                                     # --rapports : les PDF depuis les analyses enregistrées
        auto = analyse_de(seance, "standard")
        if not auto and niveau == "faits" and not a_revoir: auto = {"donnes": {}}   # les faits : pas besoin d'analyse
        elif not auto:
            raise SystemExit("Pas encore d'analyse standard pour cette séance : lancez d'abord l'analyse.")
        manquent = [str(d["n"]) for d in data["donnes"] if str(d["n"]) not in auto.get("donnes", {})]
        if manquent and auto.get("donnes"):
            raise SystemExit(f"L'analyse standard manque pour {'la donne' if len(manquent) == 1 else 'les donnes'} "
                             f"{', '.join(manquent)} : relancez l'analyse standard.")
        print("Analyse standard reprise")
    else:
        auto = {"systeme": os.environ.get("BRIDGE_COACH_SYSTEME") or "sef-2024", "automatique": True, "donnes": {}}   # celui des robots
        import moi                                         # la marque de la séance, pour les décisions compétitives
        if partielle:
            choisies = [d for d in data["donnes"] if d["n"] in choix_n]
            neuves = {}
            for k, d in enumerate(choisies, 1):
                print(f"Donne {k} sur {len(choisies)}", flush=True)
                x = encheres_auto(d, moi.marque(data)); n = str(d["n"])
                x["vues"] = joindre(x.get("vues"), tables[n])
                neuves[n] = (d, dict(x, comm=commentaire(d))); chrono.etape(f"donne {n}")
                if k % 4 == 0 or k == len(choisies):       # rangées au fur et à mesure : une analyse arrêtée n'est pas perdue
                    fondre_standard(seance, neuves, auto, fini=k == len(choisies)); neuves = {}
            chrono.ecrire(len(choisies)); print("Analyse prête", flush=True)
            return
        for k, d in enumerate(data["donnes"], 1):
            print(f"Donne {k} sur {len(data['donnes'])}", flush=True)   # l'application en fait sa barre de progression
            x = encheres_auto(d, moi.marque(data)); n = str(d["n"])
            x["vues"] = joindre(x.get("vues"), tables[n])
            auto["donnes"][n] = dict(x, comm=commentaire(d))
            chrono.etape(f"donne {n}")
        ecrire_analyse(seance, "standard", auto)
        print(f"Analyse automatique rangée dans {os.path.basename(seance)}")
        if analyse_seule:                                  # --analyse-seule : l'analyse, sans les PDF (onglet Rapports)
            chrono.ecrire(len(data["donnes"])); print("Analyse prête", flush=True)
            return

    import moi
    pour = moi.initiales(data).replace("/", "-")           # le rapport d'une paire porte ses initiales (« SS-AR ») : celui de chacune reste
    pdf = lambda quoi: os.path.join(SORTIE, f"{date}-{nom_court(nom)}-{quoi}{'-' + pour if pour and quoi.endswith(('analyse', 'a-revoir', 'resume', 'releve')) else ''}.pdf")
    connues = {d["n"] for d in data["donnes"]}
    if any(n not in connues for n in choix_n):
        raise SystemExit(f"Donne inconnue dans cette séance : {', '.join(str(n) for n in choix_n if n not in connues)}.")
    extra = {"pages": sorted(pages)}                       # pour build_pdf : les pages en plus, les donnes choisies
    if choix_n: extra["choix"] = choix_n
    if a_revoir: extra["a_revoir"] = True
    def nom_pdf(base):                                     # le nom du PDF : les donnes choisies, sinon le genre du rapport
        if len(choix_n) == 1: return f"donne-{choix_n[0]}"
        if choix_n: return "donnes-" + "-".join(str(n) for n in choix_n)
        return "a-revoir" if a_revoir else base
    if a_revoir and not pour:
        raise SystemExit("Les donnes à revoir sont celles de votre paire : choisissez d'abord « Vous êtes ».")
    if niveau == "faits":                                  # la version courte (-resume…, -releve avant le 14/11) : l'analyse du
        quoi = nom_pdf("resume")                           # coach ne sert qu'à choisir les donnes à revoir
        ex = (analyse_de(seance, "expert") or {}).get("donnes", {})   # les enchères recommandées restent, celles de
        reco = {}                                          # l'expert s'il y en a, sinon du coach (l'utilisateur, 2026-11-14)
        for d in data["donnes"]:
            n = str(d["n"])
            if (ex.get(n) or {}).get("enc"): reco[n] = {"enc": ex[n]["enc"], "qui": "expert"}
            elif (auto.get("donnes", {}).get(n) or {}).get("enc"): reco[n] = {"enc": auto["donnes"][n]["enc"], "qui": "coach"}
        quoi = quoi if quoi == "resume" else "resume-" + quoi
        construire_pdf(donnes, dict(extra, faits=True, reco_enc=reco), auto, pdf(quoi))
        ancien = pdf(quoi.replace("resume", "releve"))     # le même rapport sous son ancien nom : remplacé
        if os.path.exists(ancien): os.remove(ancien)
        chrono.etape("version courte"); chrono.ecrire(len(data["donnes"])); return
    an = analyse_de(seance, "expert")
    redigee = bool(an and an.get("donnes"))
    def anciens():                                         # avant la 1.4 : -standard et -expert, que -analyse remplace, et le
        for q in ("standard", "expert", "archive"):        # relevé des donnes (-archive), abandonné : l'analyse contient tout
            if os.path.exists(pdf(q)): os.remove(pdf(q))
    if sans and redigee and niveau == "coach":             # le rapport des membres : le coach, et ce que l'IA a écrit pour
        from comparer import final                         # les membres (2026-12-13) ; l'expert n'y paraît pas
        std_d = auto.get("donnes") or {}; vu = {}; ajoutees = 0
        for d in data["donnes"]:
            n = str(d["n"]); a = an["donnes"].get(n) or {}; vues = None
            if a.get("enc") and isinstance(a.get("entame"), dict):
                c, decl, dbl = final(a["enc"], d["donneur"])
                if c != "passe": vues = joindre(cartes_vues(d, c + "X" * dbl, decl, a["entame"]), tables[n])
            x, plus = coach_pour_membres(d, std_d.get(n), a, vues)
            if x: vu[n] = dict(x, auto=True); ajoutees += plus   # auto : le coach parle, jamais « l'avis de l'expert »
        if ajoutees:
            print(f"Rapport des joueurs : le coach, avec les paragraphes de l'IA pour {ajoutees} donne(s).")
            pied = f"Analyse des donnes – séance du {data['session']['date']} – SEF, marque IMP · « Pour aller plus loin » : écrit avec une IA"
            membres = dict(auto, donnes=vu, titre_pied=pied)
            if choix_n or a_revoir:
                construire_pdf(donnes, dict(membres, **extra), membres, pdf(nom_pdf("analyse")))
                chrono.etape("rapport des donnes choisies"); chrono.ecrire(len(data["donnes"])); return
            construire_pdf(donnes, dict(membres, **extra), membres, pdf("analyse")); anciens()
            chrono.etape("rapport des membres"); chrono.ecrire(len(data["donnes"])); return
        print("L'analyse de l'expert n'a pas encore de textes pour les joueurs : le rapport des joueurs est celui du coach.")
    if sans or not redigee:                                # l'analyse du programme et le conseil du coach
        print("Sans l'avis de l'expert (--sans-analyse)" if sans and redigee
              else "Pas d'analyse de l'expert", ": l'analyse du programme seulement.")
        if choix_n or a_revoir:                            # des donnes choisies, ou celles à revoir : ce PDF-là, le reste ne
            construire_pdf(donnes, dict(extra), auto, pdf(nom_pdf("analyse")))   # bouge pas (une seule : « Imprimer cette donne »)
            chrono.etape("rapport des donnes choisies"); chrono.ecrire(len(data["donnes"])); return
        construire_pdf(donnes, dict(extra), auto, pdf("analyse")); anciens()
        if not redigee or "comparaison" not in pages:
            chrono.etape("rapports PDF"); chrono.ecrire(len(data["donnes"]))
            return
    else:                                                  # avec l'avis de l'expert : son analyse, et le coach avant lui
        from comparer import final
        for d in data["donnes"]:                           # les cartes vues du contrat de l'expert
            a = an["donnes"].get(str(d["n"]), {})
            if a.get("enc") and isinstance(a.get("entame"), dict):
                c, decl, dbl = final(a["enc"], d["donneur"])
                if c != "passe":
                    a["vues"] = joindre(cartes_vues(d, c + "X" * dbl, decl, a["entame"]), tables[str(d["n"])])
        std_d = auto.get("donnes") or {}
        an = dict(an, donnes={n: coach_pour_expert(next((d for d in data["donnes"] if str(d["n"]) == n), {"donneur": "N"}), x,
                                                   std_d.get(n)) for n, x in an["donnes"].items()})
        # le rapport du développeur (« Avec les notes du développeur », 2026-12-13) : le coach et l'expert côte à côte, les
        # deux séquences quand elles diffèrent, et ce que l'IA a écrit pour les membres ; à part du rapport des membres
        an = dict(an, donnes={n: avec_texte_membres(x, an["donnes"].get(n)) for n, x in an["donnes"].items()})
        an = dict(an, titre_pied=f"Rapport du développeur – séance du {data['session']['date']} – Système SEF, marque IMP")   # un autre nom
                                                           # que le rapport des membres (l'utilisateur, 2026-12-13) ; build_pdf met la marque de la séance
        if choix_n or a_revoir:
            construire_pdf(donnes, dict(an, **extra), auto, pdf("developpeur-" + nom_pdf("analyse")))
            chrono.etape("rapport des donnes choisies"); chrono.ecrire(len(data["donnes"])); return
        construire_pdf(donnes, dict(an, **extra), auto, pdf("developpeur"))
        if "comparaison" not in pages:
            chrono.etape("rapport d'analyse"); chrono.ecrire(len(data["donnes"])); return
    chrono.etape("rapport d'analyse"); atexit.register(chrono.ecrire, len(data["donnes"]))
    sys.stdout.flush()
    provisoire = pdf("comparaison")[:-4] + ".provisoire.pdf"
    fauto, fexpert = (provisoire_json(analyse_de(seance, q)) for q in ANALYSES)   # comparer.py lit deux fichiers
    subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(ICI, "comparer.py"), donnes, fauto, fexpert,
                    provisoire] + FICHIER_NOMS, check=True)
    remplacer(provisoire, pdf("comparaison"))
    if os.path.exists(pdf("diff")): os.remove(pdf("diff"))      # l'ancien nom de la comparaison


def provisoire_json(x):
    """Un fichier JSON provisoire, effacé à la sortie du programme ; renvoie son chemin."""
    tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
    json.dump(x, tmp, ensure_ascii=False); tmp.close(); atexit.register(os.unlink, tmp.name)
    return tmp.name


def construire_pdf(donnes, an, auto, pdf):
    """PDF de l'analyse an, complétée donne par donne par l'analyse automatique."""
    textes = an.setdefault("donnes", {})                   # le texte rédigé l'emporte
    for n, x in auto["donnes"].items():
        a = textes.setdefault(n, {})
        a.setdefault("comm", x["comm"])
        if "enc" not in a:                                 # enchères, entame et plan vont ensemble
            a.update({k: v for k, v in x.items() if k in ("enc", "notes", "entame", "defense", "plan", "vues")})
            a["auto"] = True                               # ses notes ne sont pas un avis de l'expert
    tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(an, tmp, ensure_ascii=False); tmp.close()
    sys.stdout.flush()
    # écrit sous un nom provisoire puis remplace le PDF d'un coup : avec Documents synchronisé
    # par iCloud, réécrire le fichier en place laissait parfois l'ancienne version
    provisoire = pdf[:-4] + ".provisoire.pdf"
    subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(ICI, "build_pdf.py"), donnes, tmp.name, provisoire] + FICHIER_NOMS, check=True)
    os.unlink(tmp.name)
    remplacer(provisoire, pdf)


def remplacer(provisoire, pdf):
    """Met le PDF écrit sous un nom provisoire à sa place, d'un coup, et vérifie qu'il est à jour."""
    os.replace(provisoire, pdf)
    print(f"Rapport prêt : {pdf}", flush=True)
    if abs(os.path.getmtime(pdf) - time.time()) > 120:
        print(f"ATTENTION : {os.path.basename(pdf)} n'a pas été mis à jour (synchronisation iCloud ?)")


if __name__ == "__main__":
    multiprocessing.freeze_support()                       # Windows, si le programme est empaqueté un jour
    main()
