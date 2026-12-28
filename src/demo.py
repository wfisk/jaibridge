# -*- coding: utf-8 -*-
"""La démonstration d'une donne, pour un cours : les quatre mains ouvertes, l'enseignant avance (→) et recule (←) dans
les enchères puis dans le jeu de la carte ; à chaque pas, ce que pense le joueur. Les enchères sont la séquence
recommandée (l'Expert, sinon le Coach, sinon le moteur) avec le sens de chaque enchère. L'entame est celle de cette
analyse ; le jeu de la carte, celui que l'Expert recommande (« jeu », depuis le 2026-12-08), puis, au-delà ou sans
lui, les robots aux quatre places (carte.Partie), une carte à la fois, quand on avance. Le double mort de chaque carte jouable
se lit à tout moment (dm), et l'enseignant peut essayer une autre carte (essayer) : la suite repart de là.

Tout ici est des données (des dict, du texte), sans écran : une version web (les élèves sur leur téléphone) pourra
servir les mêmes pas et les mêmes questions.

    m = Demo(d, analyses)        # analyses : (standard, expert) du .jb.json, ou (None, None)
    m.n_encheres                 # les pas d'enchères (0 … n_encheres - 1), puis les cartes
    m.etape(k)                   # {"type": "enchere"|"carte"|"fin", …} ; une carte se calcule à la demande
    m.position(j)                # la Partie après la carte j (j = -1 : avant l'entame)
    m.dm(j)                      # {(couleur, rang): levées du déclarant} pour qui joue la carte j + 1
    m.essayer(j, carte)          # la carte j + 1 remplacée ; les cartes suivantes sont oubliées
"""
import threading
import carte, jouer
from encheres import encherir

SOURCES = {"expert": "l'Expert", "standard": "le Coach", "moteur": "le moteur d'enchères"}


def cartes_du_jeu(jeu):
    """Le « jeu » d'une analyse -> [« ♥6 », …] dans l'ordre joué. Il s'écrit par plis ([["♥6", "♥3", "♥X", "♥4"], …]),
    en liste plate, ou en texte (« ♥6 ♥3 ♥X ♥4 / ♠D ♠R ♠A ♠2 »). ValueError si ce n'en est pas un."""
    if isinstance(jeu, str): jeu = jeu.replace("/", " ").replace("|", " ").split()
    if not isinstance(jeu, list): raise ValueError("le jeu n'est ni une liste de plis ni un texte")
    plat = []
    for i, x in enumerate(jeu):
        if isinstance(x, list):
            if len(x) != 4 and i != len(jeu) - 1: raise ValueError(f"le pli {i + 1} n'a pas quatre cartes")
            plat += x
        else: plat.append(x)
    if not all(isinstance(x, str) for x in plat): raise ValueError("une carte du jeu n'est pas un texte")
    return [x.strip().replace("10", "X") for x in plat]


def jeu_recommande(d, contrat, decl, seq, jeu):
    """Rejoue le « jeu » d'une analyse : (cartes [(couleur, rang anglais)], faute). La faute (en français) dit la
    première carte qui ne peut pas être jouée ; les cartes d'avant sont rendues. Les plis se suivent : chacun part du
    joueur qui a gagné le précédent, et chaque joueur fournit."""
    from coups import EN
    try: fr = cartes_du_jeu(jeu)
    except ValueError as e: return [], str(e)
    if not decl: return [], "pas de contrat : pas de jeu de la carte"
    p = carte.Partie(d, contrat, decl, seq, humain=carte.LHO[decl])   # humain : l'entame n'est pas posée d'office
    out = []
    for k, x in enumerate(fr):
        if p.fini(): return out, f"le jeu continue après la dernière levée ({x})"
        s = p.au_trait()
        c = (x[:1], x[1:].translate(EN))
        if not x[:1] or x[:1] not in "♠♥♦♣" or c not in p.legales():
            dans = bool(c[1]) and c[1] in p.pos.reste[s].get(c[0], "")
            return out, (f"pli {k // 4 + 1}, carte {k % 4 + 1} : {x} ne peut pas être jouée par {carte.NOMS[s]}"
                         + (" : il doit fournir" if dans else " : elle n'est pas dans sa main"))
        p.poser(c); out.append(c)
    return out, None


def analyse_recommandee(d, analyses):
    """(source, l'analyse de la donne) : l'Expert d'abord, sinon le Coach ; (None, {}) sans enchères recommandées."""
    for nom, a in (("expert", (analyses or (None, None))[1]), ("standard", (analyses or (None, None))[0])):
        x = ((a or {}).get("donnes") or {}).get(str(d["n"])) or {}
        if x.get("enc"): return nom, x
    return None, {}


def sequence_recommandee(d, analyses):
    """(séquence depuis le donneur, source, notes) : l'Expert d'abord, sinon le Coach, sinon le moteur."""
    for nom, a in (("expert", (analyses or (None, None))[1]), ("standard", (analyses or (None, None))[0])):
        x = ((a or {}).get("donnes") or {}).get(str(d["n"])) or {}
        if x.get("enc"):
            return jouer.sequence(x["enc"], d["donneur"]), nom, x.get("notes") or ""
    return encherir(d)["encheres"], "moteur", ""


def _entame_de(x):
    """(couleur, rang anglais) de l'entame d'une analyse, ou None."""
    from coups import EN
    c = ((x or {}).get("entame") or {}).get("carte") if isinstance((x or {}).get("entame"), dict) else None
    return (c[:1], c[1:].translate(EN)) if isinstance(c, str) and len(c) >= 2 else None


class Demo:
    def __init__(self, d, analyses=None):
        self.d = d
        self.seq, self.source, self.notes = sequence_recommandee(d, analyses)
        try:
            r_ = encherir(d, imposees=self.seq); ex = r_["explications"][:len(self.seq)]
            self.alertes = {k for k in r_.get("alertes") or [] if k < len(self.seq)}   # le « A » au coin (dessin.marques_html)
            # (siège, enchère, sens) : on garde le sens
            self.explications = [(x[2] if isinstance(x, (list, tuple)) and len(x) > 2 else str(x or "")) for x in ex]
        except Exception:
            self.explications, self.alertes = [""] * len(self.seq), set()
        self.contrat, self.decl = jouer.contrat(self.seq, d["donneur"])
        self.n_encheres = len(self.seq)
        self.cartes, self.pensees = [], []                # le jeu calculé jusqu'ici, et ce que pensait chaque joueur
        self._verrou = threading.Lock()                   # les robots calculent en tâche de fond (app.demo_fond) et à la demande
        self._partie = None
        if self.decl:
            self._partie = self._neuve()
            _, x = analyse_recommandee(d, analyses) if self.source != "moteur" else (None, {})
            self.jeu_source = None                         # « expert » quand les cartes suivent le jeu recommandé
            entame = _entame_de(x)
            if entame and entame in self._partie.legales():   # l'entame de l'analyse (sinon celle des règles)
                self._partie.poser(entame)
            else:
                self._partie.poser(self._partie.entame)    # l'entame, par les règles d'entame
            self.cartes = list(self._cartes_de(self._partie))
            self.pensees = [self._pensee_entame(x)]
            if x.get("jeu"):
                cartes, _ = jeu_recommande(d, self.contrat, self.decl, self.seq, x["jeu"])
                if cartes and cartes[0] == self.cartes[0]:
                    notes = x.get("jeu_notes") or {}
                    for j, c in enumerate(cartes[1:], start=1):
                        s = self._partie.au_trait()
                        self._partie.poser(c); self.cartes.append(c)
                        self.pensees.append(dict(n=j, siege=s, carte=carte.carte_fr(*c), humain=False,
                                                 role="declarant" if self._partie.camp(s) else "defense", plan="", coups=[],
                                                 signal=None, suit=None, croyance=[], mondes=0, force=False, scores={},
                                                 texte=str(notes.get(str(j // 4 + 1)) or "") if j % 4 == 0 else "",
                                                 recommande=True))
                    self.jeu_source = self.source

    def _neuve(self):
        """Une Partie au début, l'entame pas encore jouée (humain = l'entameur : elle n'est pas posée d'office ; les
        robots jouent toutes les places quand on appelle carte_robot)."""
        return carte.Partie(self.d, self.contrat, self.decl, self.seq, humain=carte.LHO[self.decl])

    # ---------------------------------------------------------------- les pas
    def _cartes_de(self, p):
        lettre = dict(zip("SHDC", carte.COULEURS))
        return [(lettre[j[0]], j[1:]) for j in p.pos.jouees]

    def _pensee_entame(self, x=None):
        from jeu import entame_et_defense
        e = entame_et_defense(self.d, self.contrat, self.decl, self.seq)
        meneur = carte.LHO[self.decl]
        fr = carte.carte_fr(*self.cartes[0])
        pourquoi = e["pourquoi"].replace(f"{meneur} entame", f"{carte.NOMS[meneur]} entame")
        if e["entame"]["carte"] != fr:            # l'analyse entame autrement que la règle
            note = str(((x or {}).get("jeu_notes") or {}).get("1") or "")
            qui = SOURCES.get(self.source, "l'analyse")
            pourquoi = f"{carte.NOMS[meneur]} entame {fr}, la carte de {qui}." + (" " + note if note else "")
        return dict(n=0, siege=meneur, carte=fr, humain=False, role="defense", plan="",
                    coups=[], signal=None, suit=None, croyance=[], mondes=0, force=False, scores={},
                    entame=pourquoi)

    def fini(self):
        return not self.decl or (self._partie is not None and self._partie.fini() and len(self.cartes) == len(self._partie.pos.jouees))

    def calculer(self, j):
        """Joue les robots jusqu'à la carte j comprise (0 : l'entame) ; renvoie False si la donne finit avant. Une carte
        à la fois sous le verrou : la tâche de fond qui calcule d'avance et « et si… » (essayer) ne se marchent pas dessus."""
        while True:
            with self._verrou:
                if len(self.cartes) > j: return True
                p = self._partie
                if p is None or p.fini(): return False
                x = p.carte_robot()                        # garde sa pensée dans p.pensees
                p.poser(x)
                self.cartes.append(x)
                self.pensees.append(p.pensees[-1])

    def etape(self, k):
        """Le pas k : une enchère (k < n_encheres), puis une carte (calculée si besoin), puis la fin."""
        if k < self.n_encheres:
            i0 = jouer.ROT.index(self.d["donneur"])
            return dict(type="enchere", k=k, siege=jouer.ROT[(i0 + k) % 4], appel=self.seq[k],
                        explication=self.explications[k] if k < len(self.explications) else "")
        j = k - self.n_encheres
        if not self.decl or not self.calculer(j):
            return dict(type="fin", k=k)
        return dict(type="carte", k=k, j=j, siege=self.pensees[j]["siege"], carte=self.cartes[j], pensee=self.pensees[j])

    def n_pas(self):
        """Le nombre de pas connus (les cartes non encore calculées n'y sont pas)."""
        return self.n_encheres + len(self.cartes)

    # ---------------------------------------------------------------- la position, le double mort, « et si… »
    def position(self, j):
        """Une Partie neuve après les cartes 0 … j (j = -1 : avant l'entame, les mains entières)."""
        q = self._neuve()
        for x in self.cartes[:j + 1]: q.poser(x)
        return q

    def dm(self, j):
        """Au double mort, pour le joueur qui joue la carte j + 1 : {(couleur, rang anglais): levées finales du
        déclarant}, toutes les cartes jouables (une carte équivalente vaut sa voisine de la même couleur)."""
        q = self.position(j)
        if q.fini(): return {}
        v = q.pos.valeurs()
        out = {}
        for x in q.legales():
            if x in v: out[x] = v[x]; continue
            memes = [y for y in v if y[0] == x[0]]           # la carte de la même suite que le solveur a gardée
            if memes:
                rangs = carte.RANGS
                out[x] = v[min(memes, key=lambda y: abs(rangs.index(y[1]) - rangs.index(x[1])))]
        return out

    def essayer(self, j, x):
        """La carte j + 1 devient x (jouable à ce moment) ; les robots reprendront de là quand on avancera."""
        with self._verrou:
            self._essayer(j, x)

    def _essayer(self, j, x):
        q = self.position(j)
        if x not in q.legales(): raise ValueError(f"{carte.carte_fr(*x)} ne peut pas être jouée")
        s = q.au_trait()
        q.poser(x)
        self._partie = q
        self.cartes = self.cartes[:j + 1] + [x]
        self.pensees = self.pensees[:j + 1] + [dict(n=j + 1, siege=s, carte=carte.carte_fr(*x), humain=True,
                                                     role="declarant" if q.camp(s) else "defense", plan="", coups=[],
                                                     signal=None, suit=None, croyance=[], mondes=0, force=False,
                                                     scores={}, essai=True)]
