# -*- coding: utf-8 -*-
"""Remplit la réserve de donnes (banque.py), thème par thème :

    nice .venv/bin/python -I -X utf8 src/outils/remplir_banque.py [--nombre=100] [--processus=5] [--minutes=30] [thèmes…]

Il continue où il en était : on peut l'arrêter et le relancer. Chaque numéro de 1 à N a son donneur, sa vulnérabilité (les seize
cas du club) et sa situation : les cas du thème à tour de rôle, un numéro sur six « presque ». Une ligne écrite par donne."""
import json, multiprocessing, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import banque, donnes

DELAI = 240                                                # secondes au plus pour une donne
MIEUX, CANDIDATES = 9, 12                                  # plus exigeant qu'en direct (donnes.py : 3 s, six donnes)


def voulues(theme, nombre):
    """[(n, cas)] : ce que la réserve d'un thème doit contenir ; les numéros impossibles sont sautés (Sacrifice, « Tous »)."""
    out, j, n = [], 0, 0; cas = donnes.cas_de(theme); presque = donnes.presque_de(theme)
    while len(out) < nombre:
        n += 1
        if donnes.impossible(theme, donnes.VUL16[(n - 1) % 16]): continue
        if presque and len(out) % 6 == 5: out.append((n, "presque")); continue
        out.append((n, (j + j // max(1, len(cas))) % len(cas) if cas else None)); j += 1
    return out


def une(arg):
    theme, n, quoi, graine = arg
    t = time.time(); donnes.MIEUX, donnes.CANDIDATES = MIEUX, CANDIDATES
    n, garde, mains, trouve, chances, plus = donnes.chercher_cas((n, theme, graine, DELAI, (theme, quoi)))
    if not trouve or garde != theme: return theme, n, None, time.time() - t
    texte = donnes.texte_de(dict(mains=mains, donneur=donnes.SIEGES[(n - 1) % 4], vul=donnes.VUL16[(n - 1) % 16]))
    noms = [nom for nom, _t in donnes.cas_de(theme)]
    cas = "presque" if plus.get("presque") else noms.index(plus["cas"]) if plus.get("cas") in noms else None
    x = dict(id=banque.identite(texte), n=n, donne=texte, cas=cas, montre=plus.get("cas", ""), accord=round(plus.get("accord", 0)))
    if chances: x["chances"] = chances
    if theme in donnes.SOUPLE and cas != "presque" and not donnes.THEMES[theme](donnes.Essai(donnes.lire_texte(texte))): x["souple"] = True
    return theme, n, x, time.time() - t


def main():
    opt = {a[2:].split("=")[0]: a.split("=")[1] for a in sys.argv[1:] if a.startswith("--")}
    tous = [t for _g, ts in donnes.GROUPES for t in ts]
    themes = [a for a in sys.argv[1:] if not a.startswith("--")] or tous
    assert all(t in tous for t in themes), [t for t in themes if t not in tous]
    nombre, fin = int(opt.get("nombre", 100)), time.time() + 60 * float(opt.get("minutes", 30))
    os.makedirs(banque.DOSSIER, exist_ok=True)
    travail = []
    for t in themes:
        la = {x["n"] for x in banque.lire(t)}
        travail.append([(t, n, q, random.SystemRandom().randrange(2 ** 31)) for n, q in voulues(t, nombre) if n not in la])
    # un peu de chaque thème à la fois : arrêté en route, tous en ont
    file = [x for i in range(nombre) for t in travail for x in t[i:i + 1]]
    print(f"{len(file)} donnes à trouver, {len(themes)} thèmes", flush=True)
    temps = {}
    with multiprocessing.get_context("spawn").Pool(int(opt.get("processus", 5))) as p:
        for k, (t, n, x, duree) in enumerate(p.imap_unordered(une, file), 1):
            temps.setdefault(t, []).append((duree, bool(x)))
            if x:
                with open(banque.fichier(t), "a", encoding="utf-8") as f: f.write(json.dumps(x, ensure_ascii=False) + "\n")
            if time.time() > fin: print("temps écoulé : relancer pour continuer"); p.terminate(); break
    for t, x in temps.items():
        print(f"{t:28} {sum(b for _, b in x):4} trouvées sur {len(x):4}, {sum(d for d, _ in x) / len(x):6.1f} s l'une ; "
              f"{len(banque.lire(t))} dans la réserve", flush=True)


if __name__ == "__main__":
    main()
