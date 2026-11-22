"""Les incohérences d'une séance importée, et leur correction (2026-11-22, la donne 4 du 20 novembre : 5♠ joué par
Ouest, saisi par Sud ; un passe manquait dans les enchères du Bridgemate, si bien que la séquence menait bien à Sud et
que rien ne le signalait).

    controler(data)  -> [{n, table, tour, texte, declarant}] : l'entame absente de la main de l'entameur (sûr : le
                        déclarant probable est celui dont l'entameur est le voisin de gauche), ou un déclarant qui fait
                        3 levées ou plus au-dessus du double mort (probable)
    messages(data)   -> les mêmes, en phrases, pour data["alertes"]
    rectifier_declarant(data, n, table, declarant, note="")
                     -> corrige le déclarant d'une table et refait la marque de la donne (score, IMP, %, écart au par,
                        double mort) et les totaux des paires ; la correction est notée dans data["corrections"], que
                        le réimport rejoue (rejouer)

    replacer_paires(data, vers) -> les paires renumérotées quand les noms ont été saisis aux mauvaises places dans le
                        Bridgemate ({numéro Bridgemate: vraie paire}), noté dans session.places_corrigees (rejouer aussi)

Les données sont celles du .jb.json : marche pour un .bws, les pages de la FFB ou un PBN.
"""
from bws_extract import imp, score, vul_of

SUITE = {"N": "E", "E": "S", "S": "O", "O": "N"}          # l'entameur est à gauche du déclarant
AVANT = {v: k for k, v in SUITE.items()}
NOM = {"N": "Nord", "E": "Est", "S": "Sud", "O": "Ouest"}
COULEURS = "♠♥♦♣"
EN = {"♠": "S", "♥": "H", "♦": "D", "♣": "C", "SA": "NT"}
ECART_DM = 5                                              # levées au-dessus du double mort : à vérifier (3 en signalait trop)


def contrat(c):
    """'5♠X' -> (5, '♠', 1) ; None pour un passe ou un contrat illisible."""
    if not c or c.lower().startswith("passe"): return None
    d = len(c) - len(c.rstrip("X"))
    c = c[:len(c) - d]
    try: return int(c[0]), c[1:], d
    except ValueError: return None


def tient(main, carte):
    """La carte (« ♥D ») est-elle dans la main (« 872 DVX96 96 A87 ») ?"""
    if not main or not carte or carte[0] not in COULEURS: return None
    couleurs = main.split()
    if len(couleurs) != 4: return None
    return carte[1:] in couleurs[COULEURS.index(carte[0])].replace("-", "")


def lieu(t):
    return f"table {t['table']}"


def controler(data):
    """[{n, table, tour, genre, texte, declarant}] ; genre, du plus grave au moins grave :
    "declarant"  l'entame et le double mort désignent un déclarant de l'autre camp : la marque est fausse ;
    "partenaire" ils désignent le partenaire du déclarant : la marque est juste, seuls les bilans du déclarant changent ;
    "entame"     l'entame n'est chez aucun entameur possible pour ce contrat : sans doute mal saisie ;
    "double_mort" le déclarant fait ECART_DM levées ou plus au-dessus du double mort, sans entame pour trancher.
    declarant : le déclarant probable, quand la correction est sûre (declarant, partenaire), sinon None."""
    out = []
    for d in data.get("donnes") or []:
        mains, dms = d.get("mains") or {}, d.get("dm") or {}
        for t in d.get("tables") or []:
            decl, pc, lev = t.get("declarant"), contrat(t.get("contrat")), t.get("levees")
            if decl not in SUITE or not pc: continue
            base = dict(n=d["n"], table=t.get("table"), tour=t.get("tour"))
            tete = f"Donne {d['n']}, {lieu(t)} : {t['contrat']} par {NOM[decl]}"
            e = t.get("entame")
            if e and mains and tient(mains.get(SUITE[decl]), e) is False:
                qui = next((s for s in "NESO" if tient(mains.get(s), e)), None)
                prob = AVANT[qui] if qui else None
                dm = dms.get(pc[1], {}).get(prob) if prob else None
                if prob and lev is not None and dm is not None and abs(dm - lev) <= 2:
                    meme = prob == SUITE[SUITE[decl]]
                    texte = (f"{tete}, mais l'entame {e} est chez {NOM[qui]} : le déclarant était {NOM[prob]} "
                             f"({lev} levées, le double mort en donne {dm} à {NOM[prob]})."
                             + (" La marque ne change pas : même camp." if meme else
                                " La marque de la donne est fausse."))
                    out.append(dict(base, genre="partenaire" if meme else "declarant", texte=texte, declarant=prob))
                else:
                    out.append(dict(base, genre="entame", declarant=None,
                                    texte=f"{tete} : l'entame {e} n'est pas dans la main de {NOM[SUITE[decl]]}, "
                                          "et aucun autre déclarant ne va avec le nombre de levées : l'entame est "
                                          "sans doute mal saisie."))
                continue
            if lev is not None and t.get("dm") is not None and lev - t["dm"] >= ECART_DM:
                out.append(dict(base, genre="double_mort", declarant=None,
                                texte=f"{tete} : {lev} levées, le double mort n'en donne que {t['dm']} à "
                                      f"{NOM[decl]}. Le déclarant ou le résultat sont-ils bien saisis ?"))
    rang = {"declarant": 0, "partenaire": 1, "entame": 2, "double_mort": 3}
    return sorted(out, key=lambda x: (rang[x["genre"]], x["n"]))


def messages(data):
    return [x["texte"] for x in controler(data)]


def remarquer(data, n, t):
    """Les marques d'une donne : score N-S, IMP (deux tables face à face, sinon au datum), %, écart au par."""
    d = next(x for x in data["donnes"] if x["n"] == n)
    tables = d["tables"]
    for x in tables:
        pc = contrat(x.get("contrat"))
        if pc is None or x.get("levees") is None: continue
        if x is t:
            cote = "NS" if x["declarant"] in "NS" else "EW"
            s = score(pc[0], EN[pc[1]], pc[2], vul_of(d["vul"], cote), x["levees"])
            x["score_ns"] = s if cote == "NS" else -s
            x["dm"] = (d.get("dm") or {}).get(pc[1], {}).get(x["declarant"], x.get("dm"))
    sc = [x.get("score_ns") for x in tables]
    if None in sc: return d
    if len(tables) == 2:
        i = imp(sc[0] - sc[1]); imps = [i, -i]
    else:
        datum = round(sum(sc) / len(sc) / 10) * 10
        imps = [imp(s - datum) for s in sc]
    for x, i in zip(tables, imps):
        autres = [y["score_ns"] for y in tables if y is not x]
        x["imp_ns"] = i
        if autres:
            pts = sum(2 if x["score_ns"] > o else 1 if x["score_ns"] == o else 0 for o in autres)
            x["pct_ns"] = round(100 * pts / (2 * len(autres)), 1)
        par = (d.get("par") or {}).get("score_ns")
        x["ecart_par_imp"] = imp(x["score_ns"] - par) if par is not None else imp(x["score_ns"])
    return d


def apports(t):
    """Ce qu'une table compte dans les totaux de ses paires : {paire: {imp, pct, decl_ecart, …}}."""
    ns, eo = str(t.get("paire_ns") or ""), str(t.get("paire_eo") or "")
    out = {ns: dict(imp=t.get("imp_ns") or 0, pct=t.get("pct_ns")),
           eo: dict(imp=-(t.get("imp_ns") or 0), pct=None if t.get("pct_ns") is None else 100 - t["pct_ns"])}
    if t.get("levees") is not None and t.get("dm") is not None and t.get("declarant") in SUITE:
        dec, df = (ns, eo) if t["declarant"] in "NS" else (eo, ns)
        out[dec].update(decl_ecart=t["levees"] - t["dm"], decl_n=1)
        out[df].update(def_ecart=t["dm"] - t["levees"], def_n=1)
    return out


def nb_pct(data, p):
    return sum(1 for d in data.get("donnes") or [] for t in d.get("tables") or []
               if t.get("pct_ns") is not None and p in (str(t.get("paire_ns")), str(t.get("paire_eo"))))


def rectifier_declarant(data, n, table, declarant, note=""):
    """Le déclarant d'une table corrigé, sa donne remarquée, les totaux des paires suivis par différence (un total
    officiel lu sur la page de la FFB reste juste). Renvoie la correction notée dans data["corrections"]."""
    import datetime
    if declarant not in SUITE: raise ValueError(f"déclarant inconnu : {declarant}")
    d = next((x for x in data["donnes"] if x["n"] == n), None)
    if d is None: raise ValueError(f"pas de donne {n}")
    t = next((x for x in d["tables"] if str(x.get("table")) == str(table)), None)
    if t is None: raise ValueError(f"pas de table {table} à la donne {n}")
    avant_decl = t["declarant"]
    if avant_decl == declarant: return None
    avant = {id(x): apports(x) for x in d["tables"]}
    t["declarant"] = declarant
    remarquer(data, n, t)
    if t.get("encheres"):
        t["encheres_ok"] = False
        t["encheres_msg"] = f"le déclarant corrigé est {NOM[declarant]} : la séquence enregistrée menait à {NOM[avant_decl]}"
    paires = data.get("paires") or {}
    for x in d["tables"]:
        for p, nv in apports(x).items():
            vx = avant[id(x)].get(p, {})
            q = paires.get(p)
            if not p or q is None: continue
            for k in ("imp", "decl_ecart", "decl_n", "def_ecart", "def_n"):
                if k in q or k in nv or k in vx:
                    q[k] = (q.get(k) or 0) + (nv.get(k) or 0) - (vx.get(k) or 0)
            if q.get("pct") is not None and nv.get("pct") is not None and vx.get("pct") is not None:
                m = nb_pct(data, p)
                if m: q["pct"] = round(q["pct"] + (nv["pct"] - vx["pct"]) / m, 1)
    corr = dict(donne=n, table=t["table"], declarant=declarant, avant=avant_decl, note=note,
                le=datetime.date.today().isoformat())
    data.setdefault("corrections", []).append(corr)
    data["alertes"] = [a for a in data.get("alertes") or [] if not a.startswith(f"Donne {n}, {lieu(t)} :")]
    data["alertes"].append(f"Donne {n}, {lieu(t)} : déclarant corrigé, {NOM[declarant]} et non {NOM[avant_decl]}"
                           + (f" ({note})" if note else "") + ".")
    return corr


def replacer_paires(data, vers, note=""):
    """Les résultats d'une paire Bridgemate passent à la vraie paire (2026-11-21, à la main ; 2026-11-22, ici, pour que
    le réimport les refasse) : paire_ns / paire_eo et leurs noms dans les tables, les tours (session.rondes), et les
    totaux de data["paires"] (le nom reste celui de la vraie paire, comme data["joueurs"], déjà rangé par vraie paire)."""
    tout = {str(k): str(v) for k, v in (vers or {}).items()}
    vers = {k: v for k, v in tout.items() if k != v}
    if not vers: return
    if sorted(vers) != sorted(vers.values()): raise ValueError("les places doivent s'échanger entre paires")
    v = lambda p: vers.get(str(p), p) if p not in (None, "") else p
    paires = data.get("paires") or {}
    j = data.get("joueurs") or {}
    nom = lambda p: (paires.get(str(p)) or {}).get("nom") or "/".join(x.get("initiales", "") for x in j.get(str(p), [])) or str(p)
    for d in data.get("donnes") or []:
        for t in d.get("tables") or []:
            t["paire_ns"], t["paire_eo"] = v(t.get("paire_ns")), v(t.get("paire_eo"))
            if t["paire_ns"] not in (None, ""): t["nom_ns"] = nom(t["paire_ns"])
            if t["paire_eo"] not in (None, ""): t["nom_eo"] = nom(t["paire_eo"])
    for r in (data.get("session") or {}).get("rondes") or []:
        r["ns"], r["eo"] = v(r.get("ns")), v(r.get("eo"))
    if paires:
        avant = {k: dict(p) for k, p in paires.items()}
        for k, p in avant.items():
            if k in vers and vers[k] in paires:
                paires[vers[k]] = dict(p, nom=avant[vers[k]].get("nom", p.get("nom")))
    data.setdefault("session", {})["places_corrigees"] = dict(bridgemate_vers_paire=tout, note=note)


def rejouer(data, corrections, places=None):
    """Un réimport : les corrections déjà faites sur la séance sont refaites (les places d'abord, puis les déclarants,
    dans l'ordre où elles ont été faites), celles qui ne s'appliquent plus oubliées."""
    if places and places.get("bridgemate_vers_paire"):
        try: replacer_paires(data, places["bridgemate_vers_paire"], places.get("note", ""))
        except ValueError: pass
    for c in corrections or []:
        try: rectifier_declarant(data, c["donne"], c["table"], c["declarant"], c.get("note", ""))
        except (ValueError, KeyError): pass
