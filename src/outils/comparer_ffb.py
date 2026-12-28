# -*- coding: utf-8 -*-
"""Les enchères et les entames du coach face à celles de la FFB (les brochures de l'Université du Bridge), donne
par donne. Un outil de développeur, lancé à la main : la mesure de « 2026-12-13-encheres-du-coach-face-a-la-ffb »
(planning/). Les séances de référence sont dans systems/<système>/ffb/donnes-ffb/*.yaml (ignorés par git).

    .venv/bin/python -I -X utf8 src/outils/comparer_ffb.py                 # toutes les séances : le bilan
    .venv/bin/python -I -X utf8 src/outils/comparer_ffb.py -v              # et chaque enchère qui diffère, avec la raison du coach
    .venv/bin/python -I -X utf8 src/outils/comparer_ffb.py -v 4 18         # ces donnes seulement
    .venv/bin/python -I -X utf8 src/outils/comparer_ffb.py fichier.yaml INVITE_VUL=0   # un drapeau du moteur, comme banc_encheres

Une séance peut porter des « avis » (systems/sef-2024/reference/, les donnes enchéries par Claude) : une enchère du coach
jugée « deux » (elle se défend aussi) compte comme identique.

Trois mesures (et, avec -v, le tableau du camp du joueur à chaque écart : encheres.tableau_du_camp) :
1. le contrat : celui du coach, enchérissant seul, est-il celui de la FFB (même déclarant, ou au moins même camp) ;
2. les enchères : à chaque tour de la séquence FFB, le coach ferait-il la même enchère (les précédentes imposées) ;
3. l'entame : celle des règles (entames.yaml) contre le contrat et les enchères de la FFB.
Le bilan sert à juger un changement avec le banc (banc_encheres, 2 × 20 000) : on garde ce qui gagne sur les deux.
"""
import glob, os, sys

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(ICI); RACINE = os.path.dirname(SRC)
sys.path.insert(0, SRC)
ROT = "NESO"
DOUBLES = ("contre", "surcontre")


def camp(s): return "NS" if s in "NS" else "EO"


def contrat_de(seq, donneur):
    """Le contrat et le déclarant d'une séquence depuis le donneur : ("4♠X", "N"), ou ("passe", None)."""
    i0 = ROT.index(donneur); dernier = par = None; dbl = 0; nommees = []
    for k, b in enumerate(seq):
        s = ROT[(i0 + k) % 4]
        if b == "passe": continue
        if b == "contre": dbl = 1
        elif b == "surcontre": dbl = 2
        else: dernier, par, dbl = b, s, 0; nommees.append((s, b[1:]))
    if not dernier: return "passe", None
    decl = next(s for s, c in nommees if camp(s) == camp(par) and c == dernier[1:])
    return dernier + "X" * dbl, decl


def lire(chemin):
    from ruamel.yaml import YAML
    y = YAML(typ="safe").load(open(chemin, encoding="utf-8"))
    for d in y["donnes"]:
        d["encheres"] = d["encheres"].split()
        d["systeme"] = y.get("systeme", "sef-2024")
        d["source"] = os.path.basename(chemin)
    return y["donnes"]


def comparer(d):
    import encheres, jeu
    r = encheres.encherir(d)
    ffb = d["encheres"]
    c_ffb, decl_ffb = contrat_de(ffb, d["donneur"])
    c_co, decl_co = r["contrat"] or "passe", r["declarant"]
    if (c_co, decl_co) == (c_ffb, decl_ffb): contrat = "="
    elif c_co == c_ffb and decl_co and decl_ffb and camp(decl_co) == camp(decl_ffb): contrat = "≈"   # l'autre main du camp
    else: contrat = "≠"
    i0 = ROT.index(d["donneur"]); ecarts = []
    for k, b in enumerate(ffb):
        rk = encheres.encherir(d, imposees=ffb[:k], arret=ROT[(i0 + k) % 4])
        sien = rk["conseil"]["enchere"] if rk.get("a_vous") else "passe"
        if sien != b:
            s = ROT[(i0 + k) % 4]; p = ROT[(ROT.index(s) + 2) % 4]
            eux = list(dict.fromkeys(x[1:] for j, x in enumerate(ffb[:k]) if x[0].isdigit() and x[1:] != "SA"
                                     and camp(ROT[(i0 + j) % 4]) != camp(s)))
            t = encheres.tableau_du_camp(encheres.Main(d["mains"][s]), rk["montre"][p], eux)
            if any(a["tour"] == k + 1 and a["avis"] == "deux" and a["coach"] == sien for a in d.get("avis") or ()): continue
            ecarts.append((k, s, b, sien, rk.get("conseil", {}).get("texte", ""), encheres.tableau_texte(t)))
    entame = None
    if d.get("entame") and decl_ffb:
        carte = jeu.entame_et_defense(d, c_ffb, decl_ffb, ffb)["entame"]["carte"]
        entame = (d["entame"], carte)
    return dict(n=d["n"], ffb=(c_ffb, decl_ffb), coach=(c_co, decl_co), seq_coach=r["encheres"], contrat=contrat,
                encheres=(len(ffb) - len(ecarts), len(ffb)), ecarts=ecarts, entame=entame)


def court(seq):
    return " ".join({"passe": "–", "contre": "X", "surcontre": "XX"}.get(b, b) for b in seq)


def main(argv):
    import encheres
    verbeux = "-v" in argv
    fichiers = [a for a in argv if a.endswith((".yaml", ".yml"))] \
        or sorted(glob.glob(os.path.join(RACINE, "systems", "*", "ffb", "donnes-ffb", "*.yaml")))
    nums = {int(a) for a in argv if a.isdigit()}
    for a in argv:
        if "=" in a:
            k, v = a.split("=", 1); setattr(encheres, k, eval(v))
    tot = dict(donnes=0, egal=0, camp=0, enc=0, enc_tot=0, ent=0, ent_tot=0)
    for f in fichiers:
        donnes = [d for d in lire(f) if not nums or d["n"] in nums]
        print(f"\n{os.path.basename(f)}")
        for d in donnes:
            encheres.choisir_systeme(d["systeme"])
            x = comparer(d)
            tot["donnes"] += 1; tot["egal"] += x["contrat"] == "="; tot["camp"] += x["contrat"] in "=≈"
            tot["enc"] += x["encheres"][0]; tot["enc_tot"] += x["encheres"][1]
            e = x["entame"]
            if e: tot["ent_tot"] += 1; tot["ent"] += e[0] == e[1]
            f_c, c_c = " ".join(filter(None, x["ffb"])), " ".join(filter(None, x["coach"]))
            ent = f"   entame FFB {e[0]}, coach {e[1]}" if e and e[0] != e[1] else ""
            print(f"  {x['n']:>2} {x['contrat']}  FFB {f_c:8} coach {c_c:8} enchères {x['encheres'][0]}/{x['encheres'][1]}{ent}")
            if verbeux:
                print(f"       FFB   : {court(d['encheres'])}\n       coach : {court(x['seq_coach'])}")
                for k, s, b, sien, raison, tableau in x["ecarts"]:
                    print(f"       tour {k + 1:>2} {s} : FFB {b}, coach {sien} ({raison})\n               tableau : {tableau}")
    n = tot["donnes"] or 1
    print(f"\nContrat de la FFB : {tot['egal']}/{tot['donnes']} (même camp : {tot['camp']}) · enchères identiques : "
          f"{tot['enc']}/{tot['enc_tot']} ({100 * tot['enc'] // max(tot['enc_tot'], 1)} %) · entames : {tot['ent']}/{tot['ent_tot']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
