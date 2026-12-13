# -*- coding: utf-8 -*-
"""Aide à écrire l'analyse de l'expert dans Claude Code, à partir du fichier « Préparer pour l'expert »
(<séance>.ai.json). Un outil de développeur, lancé à la main : ni l'application ni rapport.py ne s'en servent.

L'expert n'écrit que son propre texte, dans un fichier Python court ; l'outil fait le reste.

  1. voir : chaque donne, lisible (mains, tables, double mort, par, analyse du coach) et, pour le contrat du coach,
     l'entame de la règle et les levées du déclarant après chaque entame :
        .venv/bin/python -I -X utf8 src/outils/expert.py voir seance.ai.json [donne…]
  2. dd : une position au double mort, les meilleures cartes du joueur qui a la main et ses levées à venir :
        … expert.py dd seance.ai.json 7 3SA S ♠2 ♠3 ♠D ♠A
  3. encheres : les enchères des robots dans le système de la séance, avec la raison de chacune, après les enchères
     données (depuis le donneur), pour voir ce que le système fait d'une séquence :
        … expert.py encheres seance.ai.json 3 1♠ passe 2♥
  4. construire : lit le texte de l'expert, vérifie chaque donne et écrit <séance>-expert.json à côté du .ai.json :
        … expert.py construire seance.ai.json texte.py [sortie.json]

Le système de la séance est celui de l'analyse du coach (« sef-simplifie » : SEF simplifié) ; voir le rappelle en
tête avec les conventions qu'il ne joue pas, et construire signale un texte qui en nomme une.

Le texte de l'expert (texte.py) définit D = {n: dict(enc=[[…]], notes="…", entame=("E", "♣4"), defense="…",
plan="…", comm="…", membres={"encheres": {"texte": "…", "mode": "ajout"}, "plan": {…}, "defense": {…}})}, une clé par
donne ; « membres » : ce que lit le rapport des membres (le coach, sans l'expert, avec ces textes « Pour aller plus loin »
ou à la place de son conseil ; consigne n° 10 de interface/commun.py) ; defense et plan ne portent que l'avis de l'expert : l'outil met devant le
conseil du coach (analyse_standard) et « <br/><b>Avis de l'expert :</b> ». Les mains sont recopiées de la séance,
le titre et le système viennent de la séance. Un .json au même format que D est accepté aussi.

Vérifié pour chaque donne : la grille (quatre colonnes, « – » avant le donneur, enchères qui montent, contre et
surcontre à leur place), l'entame à gauche du déclarant avec une carte de sa main (comme l'import de l'application),
l'entame comparée à la règle (entames.yaml), les cartes écrites sans le symbole de la couleur, les noms de fichiers
du programme dans le texte, et les levées au double mort du contrat après l'entame (à recopier dans « comm »).
"""
import sys, os, re, json, runpy
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # src/ (les outils sont dans src/outils/)
from comparer import final, ROT, GRID
from jeu import LHO, PART, entame_regle, couleurs_nommees, levees_par_entame, suites, _donne_dds

AVIS = "<br/><b>Avis de l'expert :</b> "
CLES = ("enc", "notes", "entame", "defense", "plan", "comm")
ORDRE = ["♣", "♦", "♥", "♠", "SA"]
COULEUR = r"(?:pique|cœur|carreau|trèfle)s?"
SIEGE = {"N": "Nord", "E": "Est", "S": "Sud", "O": "Ouest"}


# ---------------------------------------------------------------- lecture
def lire(chemin):
    """Le fichier « Préparer pour l'expert » : (seance, analyse du coach {n: …}, conventions que le système ne joue pas)."""
    d = json.load(open(chemin, encoding="utf-8"))
    coach = d.get("analyse_standard", {})
    return d["seance"], coach, conventions_coupees(d.get("documents", {}), coach.get("systeme") or "sef-2024")


def conventions_coupees(documents, systeme):
    """La liste « sans: » du regles-<système>.yaml joint (SEF simplifié…), ou [] pour le SEF 2024."""
    texte = documents.get(f"regles-{systeme}.yaml", "")
    m = re.search(r"^sans:\s*\[(.*?)\]", texte, re.M | re.S)
    return [x.strip() for x in m[1].split(",") if x.strip()] if m else []


def donnes(seance):
    return {str(x["n"]): x for x in seance["donnes"]}


NOM_SYSTEME = {"sef-2024": "SEF", "sef-simplifie": "SEF simplifié"}


def titre(seance, systeme="sef-2024"):
    s = seance.get("session", {})
    marque = "match-points" if "match" in str(s.get("marque", "")).lower() else "IMP"
    return f"Analyse des donnes – séance du {s.get('date', '?')} – Système {NOM_SYSTEME.get(systeme, systeme)}, marque {marque}"


def sequence(enc, donneur):
    """Les enchères depuis le donneur, la grille Ouest/Nord/Est/Sud lue ligne par ligne."""
    cells = [c for r in enc for c in r]
    return [c for c in cells[GRID.index(donneur):] if c not in ("", "–")]


# ---------------------------------------------------------------- vérifications
def verifier_grille(enc, donneur):
    """Liste des fautes de la grille (vide si elle est bonne)."""
    fautes = []
    if not (isinstance(enc, list) and enc and all(isinstance(r, list) and len(r) == 4 for r in enc)):
        return ["la grille n'est pas faite de lignes de quatre colonnes"]
    cells = [c for r in enc for c in r]
    k = GRID.index(donneur)
    if cells[:k] != ["–"] * k: fautes.append(f"il faut {k} « – » avant le donneur ({SIEGE[donneur]})")
    seq = sequence(enc, donneur)
    if "–" in cells[k:]: fautes.append("« – » après le donneur")
    if "" in cells[k:k + len(seq)]: fautes.append("une case vide au milieu des enchères")
    der = None; der_qui = None; contre = 0
    for i, b in enumerate(seq):
        qui = ROT[(ROT.index(donneur) + i) % 4]
        m = re.fullmatch(r"([1-7])(♣|♦|♥|♠|SA)", b)
        if m:
            rang = (int(m[1]), ORDRE.index(m[2]))
            if der and rang <= der: fautes.append(f"{b} de {SIEGE[qui]} ne monte pas")
            der = rang; der_qui = qui; contre = 0
        elif b == "contre":
            if not der_qui or der_qui in (qui, PART[qui]) or contre: fautes.append(f"contre de {SIEGE[qui]} impossible")
            contre = 1
        elif b == "surcontre":
            if contre != 1 or der_qui not in (qui, PART[qui]): fautes.append(f"surcontre de {SIEGE[qui]} impossible")
            contre = 2
        elif b != "passe":
            fautes.append(f"enchère inconnue « {b} »")
    fin = seq[-3:] if der else seq[-4:]
    if len(seq) < 4 or any(x != "passe" for x in fin): fautes.append("les enchères ne finissent pas par les passes")
    return fautes


def cartes_sans_symbole(texte):
    """Les groupes de cartes écrits sans le symbole devant (« AR à cœur », « RX64 », « AR♣ »)."""
    t = re.sub(r"<[^>]+>", " ", texte)
    t = re.sub(r"[♠♥♦♣][ARDVX0-9]+", " ", t)              # les cartes bien écrites
    out = re.findall(r"\b(?=[ARDVX0-9]*[ARDVX])(?=[ARDVX0-9]*\d|[ARDVX]{2,})[ARDVX0-9]{2,}\b(?![♠♥♦♣])(?!\s*H\b)", t)
    out += re.findall(r"\b[0-9]*[ARDVX][ARDVX0-9]*[♠♥♦♣]", t)   # « AR♣ » ; « 4♥ » est une enchère
    return [x for x in out if not re.fullmatch(r"\d+", x)]


def mots_interdits(texte):
    """Ce qu'un membre ne doit pas lire : les fichiers du programme."""
    return [m for m in ("regles.yaml", "entames.yaml", "systeme.md", "entames.md", "analyse_standard", "double mort « dm »")
            if m in texte]


def levees_apres_entame(d, contrat, decl, carte):
    """Levées du déclarant au double mort après cette entame, ou None (sans endplay)."""
    den = contrat[1:]
    t = levees_par_entame(d["mains"], den, decl)
    return None if t is None or carte not in t else 13 - t[carte]


def demande(contrat):
    return int(contrat[0]) + 6


def verifier(d, x, coupees=()):
    """(contrat, déclarant, lignes du rapport, fautes) pour le texte x de la donne d ; coupees : les conventions que
    le système de la séance ne joue pas (un texte qui les nomme est signalé, à relire)."""
    fautes, notes = [], []
    manque = [k for k in CLES if k not in x]
    if manque: fautes.append("il manque " + ", ".join(manque))
    enc = x.get("enc", [])
    fautes += verifier_grille(enc, d["donneur"])
    contrat, decl, dbl = final(enc, d["donneur"]) if not fautes else ("passe", None, 0)
    e = x.get("entame")
    if isinstance(e, (list, tuple)): e = {"joueur": e[0], "carte": e[1]}
    if contrat != "passe" and isinstance(e, dict):
        meneur = LHO[decl]; carte = e.get("carte", "")
        if e.get("joueur") != meneur:
            fautes.append(f"{contrat} est joué par {SIEGE[decl]} : c'est {SIEGE[meneur]} qui entame, pas {e.get('joueur')}")
        elif not (carte[:1] in "♠♥♦♣" and carte[1:] and carte[1:] in suites(d["mains"][meneur])[carte[0]]):
            fautes.append(f"{carte} n'est pas dans la main de {SIEGE[meneur]} ({d['mains'][meneur]})")
        else:
            nom = couleurs_nommees(sequence(enc, d["donneur"]), d["donneur"])
            regle = entame_regle(d["mains"][meneur], contrat[1:], partenaire=nom[PART[meneur]],
                                 adverses=nom[decl] + nom[PART[decl]], palier=int(contrat[0]),
                                 declarant=nom[decl], mort=nom[PART[decl]])
            if regle[0] != carte:
                notes.append(f"entame {carte} ; la règle donne {regle[0]} ({regle[1]}) : le dire dans « defense »")
            lv = levees_apres_entame(d, contrat, decl, carte)
            if lv is not None:
                notes.append(f"au double mort après {carte} : {lv} levées ({lv - demande(contrat):+d})".replace("(+0)", "(=)"))
    if x.get("jeu") and contrat != "passe" and not fautes:   # le jeu de la carte recommandé (2026-12-08)
        fautes_jeu, notes_jeu = verifier_jeu(d, contrat, decl, sequence(enc, d["donneur"]), x)
        fautes += fautes_jeu; notes += notes_jeu
    for k in ("notes", "defense", "plan", "comm"):
        t = x.get(k, "") or ""
        if not isinstance(t, str): fautes.append(f"« {k} » n'est pas un texte"); continue
        for c in cartes_sans_symbole(t): fautes.append(f"« {k} » : {c} sans le symbole de la couleur devant")
        for m in mots_interdits(t): fautes.append(f"« {k} » : « {m} » ne se montre pas aux membres")
        for c in coupees:
            if c.lower() in t.lower(): notes.append(f"« {k} » nomme « {c} », que le système de la séance ne joue pas : à relire")
    fautes += verifier_membres(x, coupees, notes)
    return contrat, decl, notes, fautes


VOIX_EXPERT = r"\bl'expert\b|\ble coach (a raison|a tort|oublie|se trompe)|\bavis de l'expert"


def verifier_membres(x, coupees=(), notes=None):
    """Le bloc « membres » (le rapport des membres, 2026-12-13) : pour encheres, plan et defense, un texte dans la voix du
    coach (jamais « l'expert », « le coach a raison ») et un mode « ajout » ou « remplace ». Renvoie les fautes ; une
    donne sans « membres » est signalée dans notes (le rapport des membres sera celui du coach seul)."""
    m = x.get("membres"); fautes = []
    if m is None:
        if notes is not None: notes.append("pas de « membres » : le rapport des membres montrera le coach seul")
        return fautes
    if not isinstance(m, dict): return ["« membres » n'est pas un dictionnaire"]
    for k in ("encheres", "plan", "defense"):
        v = m.get(k, {"texte": ""})
        t, mode = (v, "ajout") if isinstance(v, str) else ((v or {}).get("texte", ""), (v or {}).get("mode", "ajout"))
        if not isinstance(t, str) or mode not in ("ajout", "remplace"):
            fautes.append(f"« membres.{k} » : un texte et un mode « ajout » ou « remplace »"); continue
        if re.search(VOIX_EXPERT, t, re.I): fautes.append(f"« membres.{k} » parle de l'expert ou juge le coach : le texte se lit seul")
        for c in cartes_sans_symbole(t): fautes.append(f"« membres.{k} » : {c} sans le symbole de la couleur devant")
        for w in mots_interdits(t): fautes.append(f"« membres.{k} » : « {w} » ne se montre pas aux membres")
        for c in coupees:
            if notes is not None and c.lower() in t.lower(): notes.append(f"« membres.{k} » nomme « {c} », que le système ne joue pas : à relire")
    return fautes


def verifier_jeu(d, contrat, decl, seq, x):
    """Le « jeu » recommandé : (fautes, notes). Une faute : une carte qui ne peut pas être jouée, ou une première carte
    qui n'est pas l'entame. Les notes : les levées du déclarant au bout, et chaque carte qui, au double mort, donne une
    levée de moins à son camp que la meilleure : à relire (était-ce visible à la table ? sinon, la garder)."""
    import carte as carte_
    from demo import jeu_recommande
    fautes, notes = [], []
    cartes, faute = jeu_recommande(d, contrat, decl, seq, x["jeu"])
    if faute: fautes.append("jeu : " + faute)
    e = x.get("entame")
    e = e[1] if isinstance(e, (list, tuple)) else (e or {}).get("carte") if isinstance(e, dict) else None
    if cartes and e and carte_.carte_fr(*cartes[0]) != e:
        fautes.append(f"jeu : la première carte ({carte_.carte_fr(*cartes[0])}) n'est pas l'entame ({e})")
    if fautes or not cartes: return fautes, notes
    p = carte_.Partie(d, contrat, decl, seq, humain=carte_.LHO[decl]); couts = []
    for k, c in enumerate(cartes):
        s = p.au_trait()
        try: v = p.pos.valeurs()
        except Exception: v = {}
        if c not in v:                                  # une carte équivalente : sa voisine que le solveur a gardée
            memes = [y for y in v if y[0] == c[0]]
            if memes: v[c] = v[min(memes, key=lambda y: abs(carte_.RANGS.index(y[1]) - carte_.RANGS.index(c[1])))]
        if c in v and len(v) > 1:
            pour = (lambda y: y) if p.camp(s) else (lambda y: 13 - y)
            perte = max(pour(y) for y in v.values()) - pour(v[c])
            if perte > 0: couts.append(f"pli {k // 4 + 1}, {s} {carte_.carte_fr(*c)} (−{perte})")
        p.poser(c)
    gagnes = p.pos.gagnes
    notes.append(f"jeu : {len(cartes)} cartes, " + ("le déclarant fait " if len(cartes) == 52 else "jusque-là, le déclarant a ")
                 + f"{gagnes} levée{'s' if gagnes > 1 else ''}")
    if couts: notes.append("jeu : au double mort, une levée de moins pour son camp : " + ", ".join(couts)
                           + " (à relire : était-ce visible à la table ?)")
    return fautes, notes


def jeu_par_plis(jeu):
    """Le jeu en plis de quatre cartes, comme le fichier rendu l'écrit."""
    from demo import cartes_du_jeu
    c = cartes_du_jeu(jeu)
    return [c[i:i + 4] for i in range(0, len(c), 4)]


# ---------------------------------------------------------------- construire
def lire_texte(chemin):
    if chemin.endswith(".json"):
        D = json.load(open(chemin, encoding="utf-8"))
    else:
        D = runpy.run_path(chemin)["D"]
    return {str(k): v for k, v in D.items()}


def avec_avis(coach, expert):
    """Le conseil du coach puis l'avis de l'expert ; sans avis (une donne passée), le conseil seul."""
    return (coach or "") + (AVIS + expert if expert else "")


def construire(seance, coach, D, coupees=()):
    """(le fichier de l'expert, {n: (contrat, déclarant, notes, fautes)}, donnes sans texte)."""
    dn = donnes(seance); cd = coach.get("donnes", {}); systeme = coach.get("systeme") or "sef-2024"
    out = {"titre_pied": titre(seance, systeme), "systeme": systeme,
           "note_encheres": "Enchères recommandées choisies à la table (sans double mort).", "donnes": {}}
    rapport = {}
    for n in sorted(D, key=int):
        x = D[n]
        if n not in dn:
            rapport[n] = ("passe", None, [], [f"la donne {n} n'est pas dans la séance"]); continue
        rapport[n] = verifier(dn[n], x, coupees)
        e = x.get("entame")
        if isinstance(e, (list, tuple)): e = {"joueur": e[0], "carte": e[1]}
        c = cd.get(n, {})
        out["donnes"][n] = {"mains": dn[n]["mains"], "enc": x.get("enc"), "notes": x.get("notes", ""), "entame": e,
                            "defense": avec_avis(c.get("defense"), x.get("defense")),
                            "plan": avec_avis(c.get("plan"), x.get("plan")),
                            "comm": x.get("comm", "")}
        if x.get("membres"): out["donnes"][n]["membres"] = x["membres"]   # les textes du rapport des membres (2026-12-13)
        if x.get("jeu"):                                   # le jeu de la carte recommandé, pli par pli, et ses notes
            out["donnes"][n]["jeu"] = jeu_par_plis(x["jeu"])
            if x.get("jeu_notes"): out["donnes"][n]["jeu_notes"] = {str(k): v for k, v in x["jeu_notes"].items()}
    manquent = sorted(set(dn) - set(D), key=int)
    return out, rapport, manquent


def sortie_par_defaut(chemin_ai):
    b = os.path.basename(chemin_ai)
    b = b[:-len(".ai.json")] if b.endswith(".ai.json") else os.path.splitext(b)[0]
    return os.path.join(os.path.dirname(os.path.abspath(chemin_ai)), b + "-expert.json")


# ---------------------------------------------------------------- voir, dd
def voir(seance, coach, nums=None, coupees=()):
    systeme = coach.get("systeme") or "sef-2024"
    lignes = [titre(seance, systeme)]
    if coupees: lignes.append("Conventions que ce système ne joue pas : " + ", ".join(coupees))
    lignes.append("")
    for n, d in donnes(seance).items():
        if nums and n not in nums: continue
        lignes.append(f"=== DONNE {n}   donneur {d['donneur']}   vul {d['vul']}   H {d.get('hcp')}")
        for s in "NESO": lignes.append(f"  {s} : {d['mains'][s]}")
        for t in d.get("tables", []):
            score = f"{t.get('pct_ns')} %" if t.get("pct_ns") is not None else f"{t.get('imp_ns')} IMP"
            lignes.append(f"  T{t['table']} N-S {t['nom_ns']} E-O {t['nom_eo']} : {t['contrat']} {t['declarant']} "
                          f"{t['resultat']}, entame {t['entame']}, {t['levees']} levées (dm {t['dm']}), "
                          f"{t['score_ns']} N-S, {score} | {' '.join(t['encheres'])}"
                          + ("" if t.get("encheres_ok", True) else "  !! " + str(t.get("encheres_msg"))))
        lignes.append("  DM " + " ; ".join(f"{den} " + " ".join(f"{k}{v}" for k, v in x.items())
                                          for den, x in d.get("dm", {}).items()))
        lignes.append(f"  PAR {d.get('par')}")
        a = coach.get("donnes", {}).get(n, {})
        if a:
            lignes.append("  COACH " + " | ".join(" ".join(r) for r in a.get("enc", [])))
            contrat, decl, _ = final(a.get("enc", []), d["donneur"])
            if contrat != "passe":
                t = levees_par_entame(d["mains"], contrat[1:], decl)
                if t:
                    par = {}
                    for c, v in t.items(): par.setdefault(13 - v, []).append(c)
                    lignes.append(f"  {contrat} {decl}, levées après chaque entame de {LHO[decl]} : "
                                  + " ; ".join(f"{k} : {' '.join(v)}" for k, v in sorted(par.items())))
            for k in ("notes", "entame", "defense", "plan", "vues", "comm"):
                lignes.append(f"  {k} : {a.get(k)}")
        lignes.append("")
    return "\n".join(lignes)


def dd(d, contrat, decl, jouees):
    """Les cartes du joueur qui a la main après jouees, et les levées que son camp fera encore."""
    from endplay.dds import solve_board
    from endplay.types import Card
    en = str.maketrans({"R": "K", "D": "Q", "V": "J", "X": "T"}); fr = str.maketrans({"K": "R", "Q": "D", "J": "V", "T": "X"})
    jeu = _donne_dds(d["mains"], contrat[1:], decl)
    for c in jouees: jeu.play(Card(c.translate(en)))
    qui = "NESO"["NESW".index(jeu.curplayer.name[0].upper())]
    return [(str(c).translate(fr), t) for c, t in solve_board(jeu)], qui


def encheres_robots(d, systeme, imposees=()):
    """Les enchères des robots dans le système de la séance, après les enchères imposées (depuis le donneur) :
    [(siège, enchère, raison)] et le contrat."""
    import encheres
    r = encheres.encherir(dict(d, systeme=systeme), imposees=list(imposees))
    i0 = ROT.index(d["donneur"])
    raison = lambda e: e[2] if isinstance(e, (list, tuple)) else e
    return ([(ROT[(i0 + k) % 4], b, raison(e)) for k, (b, e) in enumerate(zip(r["encheres"], r["explications"]))],
            f"{r.get('contrat')} {r.get('declarant') or ''}".strip())


def main(argv):
    if len(argv) < 3 or argv[1] not in ("voir", "dd", "construire", "encheres"):
        print(__doc__); return 2
    seance, coach, coupees = lire(argv[2])
    if argv[1] == "voir":
        print(voir(seance, coach, set(argv[3:]) or None, coupees)); return 0
    if argv[1] == "encheres":
        systeme = coach.get("systeme") or "sef-2024"
        seq, contrat = encheres_robots(donnes(seance)[argv[3]], systeme, argv[4:])
        for k, (qui, b, e) in enumerate(seq):
            print(f"  {'*' if k < len(argv) - 4 else ' '} {qui} {b:8} {e}")
        print(f"  contrat : {contrat}   ({systeme} ; * : enchère imposée)")
        return 0
    if argv[1] == "dd":
        n, contrat, decl, jouees = argv[3], argv[4], argv[5], argv[6:]
        cartes, qui = dd(donnes(seance)[n], contrat, decl, jouees)
        print(f"à jouer : {qui} ; levées de son camp à venir")
        for c, t in cartes: print(f"  {c} {t}")
        return 0
    D = lire_texte(argv[3])
    out, rapport, manquent = construire(seance, coach, D, coupees)
    print(out["titre_pied"])
    nfautes = 0
    for n, (contrat, decl, notes, fautes) in rapport.items():
        print(f"donne {n} : {contrat} {decl or ''}".rstrip())
        for x in notes: print("   ", x)
        for x in fautes: print("    FAUTE :", x)
        nfautes += len(fautes)
    if manquent: print("donnes sans texte :", ", ".join(manquent))
    if nfautes:
        print(f"{nfautes} faute(s) : rien n'est écrit."); return 1
    dest = argv[4] if len(argv) > 4 else sortie_par_defaut(argv[2])
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("écrit :", dest); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
