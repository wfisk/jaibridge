# -*- coding: utf-8 -*-
"""L'analyse du coach des donnes de la réserve (banque.py), faite d'avance, et ce qu'elle a coûté face au par :

    nice .venv/bin/python -I -X utf8 src/outils/analyser_banque.py [--processus=5] [--minutes=30] [--scores] [thèmes…]
    .venv/bin/python -I -X utf8 src/outils/analyser_banque.py --bilan          # les écarts, sans rien calculer

banque/analyses/<thème>.jsonl, une ligne par donne : {"id", "moteur", "contrat", "declarant", "levees" (double mort), "score",
"par", "imp" (score face au par, vu du camp qui déclare : négatif, le coach fait moins bien), "secondes", "analyse"}. « moteur » :
l'empreinte des règles et du code qui décident ; quand elle change, l'analyse est à refaire, et l'outil la refait. Le double mort
et le par voient toutes les cartes : un écart désigne une donne à relire, jamais une faute à lui seul.
--scores : le contrat et son score seulement (moins d'une seconde par donne) ; sans, l'analyse écrite aussi (de 20 à 60 s).
Pas dans git pour l'instant (.gitignore) : environ 3 Ko par donne."""
import glob, hashlib, json, multiprocessing, os, sys, time
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SRC)
import banque, donnes

DOSSIER = os.path.join(banque.DOSSIER, "analyses")


def empreinte():
    h = hashlib.md5()
    fs = sorted(glob.glob(os.path.join(SRC, "encheres", "*.py"))) + [os.path.join(SRC, x + ".py") for x in
        ("jeu", "coach", "modele", "lignes", "coups", "entames", "competition", "commentaires", "signaux")] \
        + [os.path.join(os.path.dirname(SRC), "systems", "sef-2024", x) for x in ("regles.yaml", "entames.yaml")]
    for f in fs:
        if os.path.exists(f): h.update(open(f, "rb").read())
    return h.hexdigest()[:8]


def fichier(theme): return os.path.join(DOSSIER, os.path.basename(banque.fichier(theme)))


def lire(theme):
    """{id: la dernière analyse}."""
    try:
        with open(fichier(theme), encoding="utf-8") as f: return {x["id"]: x for x in map(json.loads, f)}
    except OSError: return {}


def une(arg):
    theme, x, moteur, scores = arg
    import classement, rapport
    from bws_extract import imp
    from commentaires import commentaire
    t = time.time(); d = donnes.lire_texte(x["donne"])
    d = donnes.donne_complete(x["n"], theme, d["mains"], True, d["donneur"], d["vul"], x.get("chances"))
    try:
        a = None
        if not scores: a = rapport.encheres_auto(d); a["comm"] = commentaire(d)
    except Exception as e:
        return theme, dict(id=x["id"], moteur=moteur, erreur=f"{type(e).__name__} : {e}")
    from encheres import encherir
    r = encherir(d); c, decl = r["contrat"], r["declarant"]
    out = dict(id=x["id"], moteur=moteur, contrat=c, declarant=decl, levees=None, score=0, par=d["par"]["score_ns"])
    if c != "passe":
        out["levees"] = d["dm"][c[1:].rstrip("X")][decl]
        out["score"] = classement.score_ns(d, c, decl, out["levees"])
    e = imp(out["score"] - out["par"])
    out["imp"] = e if c == "passe" or decl in "NS" else -e
    if c == "passe": out["imp"] = -abs(e)
    out["secondes"] = round(time.time() - t, 1)
    return theme, dict(out, analyse=a) if a else out


def bilan(themes):
    print(f"{'':28} {'faites':>6} {'erreurs':>7} {'IMP/par':>8} {'chute 2+':>8} {'manche ou chelem manqué':>24}")
    pires = []
    for t in themes:
        ls = [x for x in lire(t).values()]
        bonnes = [x for x in ls if "erreur" not in x]
        if not ls: continue
        chute = [x for x in bonnes if x["levees"] is not None and x["levees"] < int(x["contrat"][0]) + 6 - 1]
        manque = [x for x in bonnes if x["imp"] <= -9 and x not in chute]
        moy = sum(x["imp"] for x in bonnes) / max(1, len(bonnes))
        print(f"{t:28} {len(ls):6} {len(ls) - len(bonnes):7} {moy:8.1f} {len(chute):8} {len(manque):24}")
        pires += [(x["imp"], t, x["id"], x["contrat"], x["declarant"], x["levees"], x["par"]) for x in bonnes]
    print("\nLes plus grands écarts (à relire) :")
    for p in sorted(pires, key=lambda p: p[0])[:40]: print("  ", *p)


def main():
    opt = {a[2:].split("=")[0]: a.split("=")[-1] for a in sys.argv[1:] if a.startswith("--")}
    themes = [a for a in sys.argv[1:] if not a.startswith("--")] or [t for _g, ts in donnes.GROUPES for t in ts]
    scores = "scores" in opt
    if "bilan" in opt: bilan(themes); return
    moteur, fin = empreinte(), time.time() + 60 * float(opt.get("minutes", 30))
    os.makedirs(DOSSIER, exist_ok=True); listes = []
    for t in themes:
        faites = lire(t); fait = lambda x: x and x["moteur"] == moteur and (scores or "analyse" in x or "erreur" in x)
        listes.append([(t, x, moteur, scores) for x in banque.lire(t) if not fait(faites.get(x["id"]))])
    file = [x for i in range(max(map(len, listes), default=0)) for l in listes for x in l[i:i + 1]]
    print(f"{len(file)} donnes à analyser", flush=True); n = 0; t0 = time.time()
    with multiprocessing.get_context("spawn").Pool(int(opt.get("processus", 5))) as p:
        for t, x in p.imap_unordered(une, file):
            with open(fichier(t), "a", encoding="utf-8") as f: f.write(json.dumps(x, ensure_ascii=False) + "\n")
            n += 1
            if time.time() > fin: print("temps écoulé : relancer pour continuer"); p.terminate(); break
    print(f"{n} analysées en {time.time() - t0:.0f} s", flush=True); bilan(themes)


if __name__ == "__main__":
    main()
