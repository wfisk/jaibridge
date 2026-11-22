# -*- coding: utf-8 -*-
"""Les décisions compétitives d'une séquence, jugées à la table (2026-11-22, un membre : « l'analyse cherche le meilleur
contrat à jouer plus que le bon contrat de défense ; savoir quand défendre, contrer ou laisser jouer, selon la
vulnérabilité et le coût en IMP »).

Quand les deux camps nomment une couleur, deux décisions comptent :
  - le camp qui défend le contrat final : le joueur qui parle juste après lui (passer, contrer, ou monter d'un palier
    dans sa couleur) ;
  - le camp qui joue, quand son contrat passe au-dessus de celui des adversaires : le joueur qui l'a nommé (passer et
    défendre le leur, le contrer, ou jouer le sien).
Chaque choix se pèse sur MONDES_VUS donnes imaginées depuis la main du joueur qui décide et les enchères jusque-là,
lues par le système des robots (encheres.montre ; la lecture simple de jeu.lire_encheres ne voyait pas un 4♠ à 18+) :
jamais les autres mains réelles ; chaque contrat au double mort dans ces donnes, en supposant que les enchères
s'arrêtent là. Au-dessus de leur manche, notre surenchère est comptée contrée (un sacrifice).

    decisions(d, seq)  -> [{siege, camp, sur, choisi, options: [{appel, contrat, declarant, score, imp, mieux}], mondes}]
                          options vues du camp qui décide ; imp : IMP moyens face au choix fait ; mieux : part des
                          donnes où l'option fait mieux que ce choix (pour les match-points)
    phrase(d, x, marque="IMP") -> « Décision compétitive : … » (le texte des « notes »)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bws_extract import imp, vul_of
import donnes

SIEGES = "NESO"
SUIV = {"N": "E", "E": "S", "S": "O", "O": "N"}
NOM = {"N": "Nord", "E": "Est", "S": "Sud", "O": "Ouest"}
RANG = ("♣", "♦", "♥", "♠", "SA")
MANCHE = {"♣": 5, "♦": 5, "♥": 4, "♠": 4, "SA": 3}
SEUIL_IMP = 1.0                                   # un écart moyen plus petit : « les deux se valent »
PALIER_PUNITIF = 3                                # plus bas, un contre est d'appel : pas une option de défense


def camp(s): return "NS" if s in "NS" else "EO"


def naturelle(b): return bool(b) and b[0].isdigit()


def rang(b): return (int(b[0]), RANG.index(b[1:].rstrip("X")))


def sieges(d, seq):
    k = SIEGES.index(d["donneur"])
    return [(i, SIEGES[(k + i) % 4], b) for i, b in enumerate(seq)]


def declarant(d, seq, cote, den):
    """Le premier du camp à avoir nommé la dénomination."""
    return next((s for _, s, b in sieges(d, seq) if camp(s) == cote and naturelle(b) and b[1:] == den), None)


def plus_bas(den, au_dessus):
    """Le palier le plus bas où den passe au-dessus du contrat au_dessus ("4♥") ; None au-delà de 7."""
    n = next((k for k in range(1, 8) if (k, RANG.index(den)) > rang(au_dessus)), None)
    return f"{n}{den}" if n else None


def manche_ou_plus(c): return int(c[0]) >= MANCHE[c[1:].rstrip("X")]


def couleur_du_camp(d, seq, cote, avant, main):
    """La dernière couleur (pas SA) nommée par le camp, où celui qui décide a au moins trois cartes ; None sinon."""
    for i, s, b in reversed(sieges(d, seq)):
        if i < avant and camp(s) == cote and naturelle(b) and b[1:] != "SA":
            if len(donnes.suites(main)[b[1:]]) >= 3: return b[1:]
    return None


def points_de_decision(d, seq):
    """[(indice de l'appel, siège, contrat adverse sur lequel il décide, déclarant de ce contrat)] : au plus deux."""
    a = sieges(d, seq)
    if len({camp(s) for _, s, b in a if naturelle(b)}) != 2: return []
    fin = [(i, s, b) for i, s, b in a if naturelle(b)]
    i_c, s_c, c = fin[-1]
    cote = camp(s_c)
    out = []
    # le camp qui défend : celui qui parle juste après le contrat final
    j = i_c + 1
    if j < len(a):
        out.append((j, a[j][1], c, declarant(d, seq, cote, c[1:])))
    # le camp qui joue : au-dessus d'un contrat adverse
    leur = [(i, s, b) for i, s, b in fin if i < i_c and camp(s) != cote]
    if leur:
        _, s_l, b_l = leur[-1]
        if c == plus_bas(c[1:], b_l):                     # au palier le plus bas : une enchère de compétition ;
            out.append((i_c, s_c, b_l, declarant(d, seq, camp(s_l), b_l[1:])))   # un saut est un soutien, pas jugé ici
    return sorted(out)


def options(d, seq, i, s, sur, sur_decl):
    """Les choix du joueur s à l'appel i, face au contrat adverse sur : [(appel, contrat, déclarant, sens)] ; sens = +1
    quand le contrat est le nôtre."""
    nous = camp(s)
    contre_ok = int(sur[0]) >= PALIER_PUNITIF and not any(b in ("contre", "surcontre") for b in seq[seq.index(sur) + 1:i])
    out = [("passe", sur, sur_decl, -1)]
    if contre_ok: out.append(("contre", sur + "X", sur_decl, -1))
    fait = seq[i]
    if naturelle(fait) and rang(fait) > rang(sur):          # le camp qui joue : son contrat est le choix fait
        cx = fait + ("X" if manche_ou_plus(sur) else "")
        out.append((fait, cx, declarant(d, seq[:i + 1], nous, fait[1:]) or s, +1))
    else:
        den = couleur_du_camp(d, seq, nous, i, d["mains"][s])
        b = plus_bas(den, sur) if den else None
        if b:
            cx = b + ("X" if manche_ou_plus(sur) else "")
            out.append((b, cx, declarant(d, seq[:i], nous, den) or s, +1))
    return out


COULEURS = ("♠", "♥", "♦", "♣")
ORDRE = "ARDVX98765432"
PTS = {"A": 4, "R": 3, "D": 2, "V": 1}


def lecture(d, seq, i, s):
    """Ce que chaque joueur a montré quand s doit parler (encheres.montre : le sens de chaque enchère dans le système,
    jamais la main réelle)."""
    from encheres import encherir
    r = encherir(d, imposees=seq[:i], arret=s)
    return r.get("montre") or {}


def mondes(d, s, montre, n=donnes.MONDES_VUS, graine=None, essais=40000):
    """n donnes imaginées : la main de s telle quelle, les trois autres au hasard, fidèles à ce qu'ils ont montré (points
    à -2 / +1 près : une zone peut compter des points de longueur ; longueurs minimales). Moins de n si elles sont rares."""
    import random
    rnd = random.Random(d.get("n", 0) if graine is None else graine)
    vues = {(c, r) for c, p in zip(COULEURS, d["mains"][s].split()) for r in p.replace("-", "")}
    reste = [(c, r) for c in COULEURS for r in ORDRE if (c, r) not in vues]
    autres = [x for x in SIEGES if x != s]
    out = []
    for _ in range(essais):
        rnd.shuffle(reste)
        mains, ok = {}, True
        for k, x in enumerate(autres):
            lot = reste[13 * k:13 * k + 13]
            m = montre.get(x) or {}
            lo, hi = (m.get("pts") or [0, 40])
            h = sum(PTS.get(r, 0) for _, r in lot)
            if not lo - 2 <= h <= hi + 1 or any(sum(1 for c_, _ in lot if c_ == c) < v for c, v in (m.get("L") or {}).items()):
                ok = False; break
            mains[x] = " ".join("".join(r for r in ORDRE if (c, r) in lot) or "-" for c in COULEURS)
        if ok:
            mains[s] = d["mains"][s]; out.append(mains)
            if len(out) >= n: break
    return out


def peser(d, i, s, opts, seq, n=None):
    """Les scores moyens de chaque option sur les donnes imaginées depuis la main de s."""
    w0 = mondes(d, s, lecture(d, seq, i, s), **({"n": n} if n else {}))
    if len(w0) < donnes.MONDES_VUS // 4: return None, 0
    mondes_ = w0
    dens = {c.rstrip("X")[1:] for _, c, _, _ in opts}
    w = donnes.levees_dm(mondes_, dens)
    vul = d["vul"]
    scores = [[sens * donnes.marque(c, decl, vul, t[c.rstrip("X")[1:]][decl]) for _, c, decl, sens in opts] for t in w]
    _, c0, d0, _ = opts[0]                                # passer : leur contrat
    gagne = sum(t[c0[1:]][d0] >= int(c0[0]) + 6 for t in w) / len(w) if w else 0
    return (scores, gagne), len(w)


def decisions(d, seq, n=None):
    if not d.get("mains") or not seq: return []
    out = []
    for i, s, sur, sur_decl in points_de_decision(d, seq):
        if sur_decl is None or i >= len(seq): continue
        opts = options(d, seq, i, s, sur, sur_decl)
        if len(opts) < 2: continue
        fait = seq[i]
        k = next((j for j, (a, _, _, _) in enumerate(opts) if a == fait), None)
        if k is None: continue                               # un autre appel (une autre couleur…) : pas jugé ici
        pese, m = peser(d, i, s, opts, seq, n)
        if not pese: continue
        scores, gagne = pese
        res = []
        for j, (a, c, decl, sens) in enumerate(opts):
            sc = [x[j] for x in scores]
            ecarts = [x[j] - x[k] for x in scores]
            res.append(dict(appel=a, contrat=c, declarant=decl, score=round(sum(sc) / m),
                            imp=round(sum(imp(e) for e in ecarts) / m, 1),
                            mieux=round(sum(1 if e > 0 else .5 if e == 0 else 0 for e in ecarts) / m, 2)))
        out.append(dict(siege=s, camp=camp(s), sur=sur, sur_decl=sur_decl, choisi=fait, options=res, mondes=m,
                        gagne=round(gagne, 2)))
    return out


def vul_txt(d, cote):
    nous, eux = vul_of(d["vul"], cote), vul_of(d["vul"], "EO" if cote == "NS" else "NS")
    v = lambda x: "vulnérables" if x else "non vulnérables"
    return v(nous) if nous == eux else f"{v(nous)} contre {v(eux)}"


def nombre(v, n=1): return format(v, f".{n}f").replace(".", ",")


def libelle(x, o):
    if o["appel"] == "passe": return "passer"
    if o["appel"] == "contre": return "contrer"
    c = o["contrat"]
    return c.rstrip("X") + (" contré" if c.endswith("X") else "")


def phrase(d, x, marque="IMP"):
    """« Décision compétitive : Est, sur 4♥ de Sud (E-O non vulnérables contre vulnérables), vu de sa main et des
    enchères : 4♥ gagne 60 % du temps. Le coach passe, le bon choix : contrer coûtait 3,1 IMP en moyenne, 5♣ contré
    6,0 IMP. » Les IMP sont des moyennes face au choix du coach, sur les donnes imaginées."""
    fait = next(o for o in x["options"] if o["appel"] == x["choisi"])
    autres = [o for o in x["options"] if o is not fait]
    imp_ = marque == "IMP"
    val = (lambda o: o["imp"]) if imp_ else (lambda o: o["mieux"] - .5)
    meilleur = max(autres, key=val)
    choix = {"passe": "Le coach passe", "contre": "Le coach contre"}.get(fait["appel"], f"Le coach dit {fait['appel']}")
    t = (f"Décision compétitive : {NOM[x['siege']]}, sur {x['sur']} de {NOM[x['sur_decl']]} "
         f"({x['camp'][0]}-{x['camp'][1:]} {vul_txt(d, x['camp'])}), vu de sa main et des enchères : {x['sur']} gagne "
         f"{round(x['gagne'] * 20) * 5} % du temps. ")
    if val(meilleur) < (SEUIL_IMP if imp_ else .1):
        if imp_:
            couts = ", ".join(f"{libelle(x, o)} {'coûtait ' if k == 0 else ''}{nombre(-o['imp'])} IMP"
                              for k, o in enumerate(sorted(autres, key=val, reverse=True)) if o["imp"] < 0)
            t += f"{choix}, le bon choix" + (f" : {couts} en moyenne." if couts else ".")
        else:
            t += f"{choix}, le bon choix : il fait mieux que les autres choix la plupart du temps."
    elif imp_:
        t += f"{choix}, mais {libelle(x, meilleur)} rapportait {nombre(meilleur['imp'])} IMP de plus en moyenne."
    else:
        t += f"{choix}, mais {libelle(x, meilleur)} faisait mieux {round(meilleur['mieux'] * 100)} % du temps."
    return t
