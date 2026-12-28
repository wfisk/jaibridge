# -*- coding: utf-8 -*-
"""Les situations de chaque thème d'entraînement (l'utilisateur, 2026-12-28 : de la variété, une note, et des donnes
« presque »). Pour donnes.creer :

    CAS      {thème: ((ce que montre la donne, test), …)} : les donnes d'une série prennent un cas chacune, à tour de rôle
    PRESQUE  {thème: (la raison, test)} : la situation ressemble au thème, mais il ne s'applique pas (environ 1 donne sur 6) ;
             un bon élève doit aussi le voir
    note(e, theme)   de 0 à 100 : la donne est-elle un bon exemple ?

Les tests reçoivent un donnes.Essai ; ils ne regardent que les enchères du moteur et les mains (rapides : une donne en
quelques millisecondes). Ce module n'importe pas donnes (donnes l'importe)."""
from bws_extract import SEAT, SN, imp, par, score, vul_of
from encheres import encherir
from encheres.main import Main

COULEURS = "♠♥♦♣"
MAJEURES = "♠♥"
SIEGES = "NESO"
MANCHE = {"SA": 3, "♠": 4, "♥": 4, "♦": 5, "♣": 5}


class Vue:
    """La donne vue depuis l'ouverture : w les enchères dès l'ouverture, m(i) la main de celui qui fait la i-ème."""

    def __init__(self, e):
        self.e = e
        i = next((i for i, b in enumerate(e.seq) if b != "passe"), len(e.seq))
        self.w = e.seq[i:]; self.k = (SIEGES.index(e.d["donneur"]) + i) % 4; self.avant = i
        self.c = e.contrat.rstrip("X"); self.palier = 0 if self.c == "passe" else int(self.c[0]); self.den = self.c[1:] if self.palier else ""
        self.natures = [n for n, _nom in e.enc.get("conventions", [])][i:]

    def b(self, i): return self.w[i] if i < len(self.w) else ""

    def nature(self, i): return self.natures[i] if i < len(self.natures) else ""

    def m(self, i): return Main(self.e.mains[SIEGES[(self.k + i) % 4]])

    @property
    def muets(self):
        """Le camp qui n'a pas ouvert n'a rien dit."""
        return all(b == "passe" for b in self.w[1::2])

    @property
    def manche(self): return bool(self.palier) and self.palier >= MANCHE[self.den]

    def fit(self, i):
        a, b = self.m(i), self.m(i + 2)
        return max(a.L[c] + b.L[c] for c in COULEURS)

    def points(self): return self.m(0).hcp + self.m(2).hcp


def _un(b): return b[:1] == "1" and b[1:] != "SA"         # une ouverture de 1 à la couleur


def _maj(m): return max(m.L[c] for c in MAJEURES)


def _faibles(m): return sorted(m.L.values(), reverse=True)


def _saut(b, apres):
    """b, une couleur, à saut au-dessus de l'enchère apres."""
    rang = ("♣", "♦", "♥", "♠", "SA").index
    if not b[:1].isdigit() or b[1:] == "SA": return False
    return int(b[0]) > int(apres[0]) + (0 if rang(b[1:]) > rang(apres[1:]) else 1)


def _sa(v, *reponses): return v.b(0) == "1SA" and v.b(1) == "passe" and v.b(2) in reponses


def _passe_avec_six(v):
    """Un joueur a passé avant l'ouverture avec une majeure sixième et 5 à 10 H : pas un deux faible."""
    return any(_maj(v.m(-j)) == 6 and 5 <= v.m(-j).hcp <= 10 for j in range(1, v.avant + 1))


def _manche_en_vue(v, den):
    return v.muets and v.den in den and 0 < v.palier < MANCHE[v.den] and 22 <= v.points() <= 24 and not _gagne(v, MANCHE[v.den])


def _gagne(v, palier): return v.e.dm[v.den][v.e.decl] >= palier + 6


def _manche_seulement(v, points):
    """Une manche, avec beaucoup de points, et pas un chelem manqué."""
    return v.muets and v.manche and v.palier <= 5 and v.points() >= points and not _gagne(v, 6)


def _par_ouverture(sa_, un_):
    return ((sa_, lambda v: v.b(0)[1:] == "SA"), (un_, lambda v: v.b(0)[:1] == "1" and v.b(0)[1:] != "SA" and v.muets))


CAS = {
    # --- ouvrir et répondre
    "Évaluer sa main": (("une ouverture minimum", lambda v: _un(v.b(0)) and v.m(0).hcp <= 12),
                        ("dix ou onze points : passer d'abord", lambda v: v.avant and any(10 <= v.m(-j).hcp <= 11 for j in range(1, v.avant + 1)))),
    "Soutien de la majeure": (("un soutien simple, et on s'arrête", lambda v: v.muets and v.b(2)[:1] == "2" and not v.manche),
                              ("un soutien simple, et l'ouvreur va plus loin", lambda v: v.muets and v.b(2)[:1] == "2" and v.manche),
                              ("un soutien à saut", lambda v: v.muets and v.b(2)[:1] == "3"),
                              ("la manche directe", lambda v: v.muets and v.b(2)[:1] == "4")),
    "Barrage": (("un deux faible, que l'on joue", lambda v: v.b(0)[:1] == "2" and v.muets and v.b(2) == "passe"),
                ("un deux faible, soutenu", lambda v: v.b(0)[:1] == "2" and v.b(2)[1:] == v.b(0)[1:]),
                ("un deux faible, le partenaire interroge", lambda v: v.b(0)[:1] == "2" and v.b(2) == "2SA"),
                ("un barrage au palier de 3", lambda v: v.b(0)[:1] == "3"),
                ("un barrage au palier de 4", lambda v: v.b(0)[:1] == "4")),
    "Roudi": (("la réponse 2♦ : pas trois cartes", lambda v: v.b(8) == "2♦"), ("la réponse 2♥", lambda v: v.b(8) == "2♥"),
              ("la réponse 2♠", lambda v: v.b(8) == "2♠")),
    "Quatrième couleur forcing": (("la manche à Sans-Atout", lambda v: v.c == "3SA"), ("un contrat à la couleur", lambda v: v.den and v.den != "SA")),
    "Troisième couleur forcing": (("un contrat à Sans-Atout", lambda v: v.den == "SA"), ("un contrat à la couleur", lambda v: v.den and v.den != "SA")),
    # --- autour de Sans-Atout
    "Enchères à SA": (("1SA, et le répondant passe", lambda v: v.b(0) == "1SA" and v.muets and v.b(2) == "passe"), ("1SA, puis Stayman", lambda v: _sa(v, "2♣")),
                      ("1SA, puis Texas", lambda v: _sa(v, "2♦", "2♥")), ("1SA, une invitation à 2SA", lambda v: _sa(v, "2SA")),
                      ("1SA, la manche directe", lambda v: _sa(v, "3SA")), ("l'ouverture de 2SA", lambda v: v.b(0) == "2SA")),
    "Stayman": (("l'ouvreur n'a pas de majeure", lambda v: v.b(4) == "2♦"),
                ("une majeure, et le fit", lambda v: v.b(4) in ("2♥", "2♠") and v.den == v.b(4)[1:]),
                ("une majeure, mais pas de fit", lambda v: v.b(4) in ("2♥", "2♠") and v.den != v.b(4)[1:]),
                ("l'ouvreur a les deux majeures", lambda v: v.b(4) == "2SA")),
    "Texas": (("une main faible : on s'arrête", lambda v: v.b(4)[:1] == "2" and v.b(6) == "passe"), ("une invitation", lambda v: v.b(4)[:1] == "2" and v.b(6) == "2SA"),
              ("la manche, au choix de l'ouvreur", lambda v: v.b(6) == "3SA"), ("une deuxième couleur", lambda v: v.b(4)[:1] == "2" and v.b(6) in ("3♣", "3♦")),
              ("l'ouvreur saute : quatre atouts et un maximum", lambda v: v.b(4)[:1] == "3")),
    "Texas mineur": (("une main faible : on s'arrête", lambda v: v.palier and not v.manche), ("la manche ou mieux", lambda v: v.manche)),
    "Misère dorée": (("l'ouvreur n'a pas de majeure", lambda v: "2♦" in v.w[3:6]), ("l'ouvreur a l'autre majeure", lambda v: "2♦" not in v.w[3:6])),
    "Après 2SA": (("un Stayman", lambda v: v.b(2) == "3♣"), ("un Texas", lambda v: v.b(2) in ("3♦", "3♥")),
                  ("une autre réponse", lambda v: v.b(2) not in ("3♣", "3♦", "3♥"))),
    "Convention 2012": (("après 1SA", lambda v: v.b(0) == "1SA"), ("après 2SA", lambda v: v.b(0) == "2SA")),
    # --- manches et chelems
    "Manche à SA": _par_ouverture("après une ouverture à Sans-Atout", "après une ouverture à la couleur"),
    "Manche en majeure": _par_ouverture("après une ouverture à Sans-Atout", "après une ouverture à la couleur")
        + (("après une intervention", lambda v: not v.muets),),
    "Petit chelem": (("un chelem à la couleur", lambda v: v.den != "SA"), ("un chelem à Sans-Atout", lambda v: v.den == "SA")),
    "Chelem": (("un chelem à la couleur", lambda v: v.den != "SA"), ("un chelem à Sans-Atout", lambda v: v.den == "SA")),
    # --- enchères à deux camps
    "Intervention": (("une couleur au palier de 1", lambda v: _un(v.b(0)) and v.b(1)[:1] == "1" and v.b(1) != "1SA"),
                     ("une couleur au palier de 2", lambda v: _un(v.b(0)) and v.b(1)[:1] == "2" and v.b(1) != "2SA" and not _saut(v.b(1), v.b(0)) and v.b(1)[1:] != v.b(0)[1:]),
                     ("l'intervention à 1SA", lambda v: _un(v.b(0)) and v.b(1) == "1SA"),
                     ("une intervention à saut", lambda v: _un(v.b(0)) and _saut(v.b(1), v.b(0)) and _faibles(v.m(1))[0] >= 6)),
    "Contre d'appel": (("le partenaire répond au plus bas", lambda v: _direct(v) and v.b(2) == "passe" and v.b(3)[:1].isdigit() and not _haut(v)),
                       ("le partenaire a du jeu", lambda v: _direct(v) and v.b(2) == "passe" and _haut(v)),
                       ("le répondant parle aussi", lambda v: _direct(v) and v.b(2) not in ("passe", ""))),
    "Contre Spoutnik": (("l'autre majeure", lambda v: v.b(0) in ("1♣", "1♦") and v.b(1) in ("1♥", "1♠")),
                        ("après une ouverture majeure", lambda v: v.b(0) in ("1♥", "1♠")),
                        ("au palier de 2 ou 3", lambda v: v.b(1)[:1] in ("2", "3"))),
    "Réveil": (("par un contre", lambda v: v.b(3) == "contre"), ("par une couleur", lambda v: v.b(3)[1:] in COULEURS and v.b(3)[:1].isdigit()),
               ("par Sans-Atout", lambda v: v.b(3)[1:] == "SA")),
    "Michaels et bicolores": (("le cue-bid : 2 dans leur couleur", lambda v: _un(v.b(0)) and v.nature(1) == "bicolore" and v.b(1) == "2" + v.b(0)[1:]),
                              ("2SA", lambda v: _un(v.b(0)) and v.nature(1) == "bicolore" and v.b(1) == "2SA"),
                              ("un autre bicolore", lambda v: _un(v.b(0)) and v.nature(1) == "bicolore" and v.b(1) != "2SA" and v.b(1)[1:] != v.b(0)[1:])),
    "Enchères disputées": (("on s'arrête à une partielle", lambda v: v.palier and not v.manche), ("un camp va à la manche", lambda v: v.manche)),
    "Défense contre 1SA": (("2♣, les majeures, tout de suite", lambda v: v.b(1) == "2♣"), ("2♣, les majeures, en réveil", lambda v: v.b(3) == "2♣"),
                           ("2SA, les mineures", lambda v: "2SA" in (v.b(1), v.b(3)))),
    "Défense contre les barrages": (("par un contre", lambda v: _apres_barrage(v) == "contre"), ("par Sans-Atout", lambda v: _apres_barrage(v)[1:] == "SA"),
                                    ("par une couleur", lambda v: _apres_barrage(v)[:1].isdigit() and _apres_barrage(v)[1:] != "SA")),
    # --- jeu de la carte
    **{t: (("à Sans-Atout", lambda v: v.den == "SA"), ("à l'atout", lambda v: v.den not in ("", "SA")))
       for t in ("Compter ses levées", "Jeu de la carte", "L'impasse", "Entame décisive")},
}


def _direct(v): return _un(v.b(0)) and v.b(1) == "contre"


def _haut(v):
    """La réponse au contre est à saut, un cue-bid, 2SA ou plus."""
    b = v.b(3)
    return b[:1].isdigit() and (_saut(b, v.b(0)) or b[1:] == v.b(0)[1:] or b in ("2SA", "3SA"))


def _apres_barrage(v): return next((b for b in v.w[1:] if b != "passe"), "")


def _muet_avec(v, i, test):
    """Le joueur de la i-ème enchère passe avec une main que test accepte."""
    return v.b(i) == "passe" and test(v.m(i))


PRESQUE = {
    "Soutien de la majeure": ("le répondant n'a que deux cartes dans la majeure : pas de soutien direct",
        lambda v: v.b(0) in ("1♥", "1♠") and v.muets and v.m(2).L[v.b(0)[1:]] == 2 and v.m(2).hcp >= 6 and v.b(2) != "passe"),
    "Barrage": ("une majeure sixième, mais pas la main d'un deux faible : le joueur passe d'abord", _passe_avec_six),
    "Drury": ("le partenaire a déjà passé, mais n'a pas la main du Drury",
        lambda v: v.avant >= 2 and v.b(0) in ("1♥", "1♠") and v.muets and v.b(2) != "passe" and (v.m(2).L[v.b(0)[1:]] >= 3 or v.m(2).hcp >= 10)),
    "Roudi": ("la situation du 2♣ Roudi, mais le répondant a mieux à dire",
        lambda v: v.b(0) in ("1♣", "1♦") and v.b(2) in ("1♥", "1♠") and v.b(4) == "1SA" and v.muets and v.b(6) != "2♣" and v.m(2).L[v.b(2)[1:]] >= 5),
    "Quatrième couleur forcing": ("trois couleurs nommées, mais le répondant peut choisir le contrat tout de suite",
        lambda v: v.muets and v.b(4)[:1].isdigit() and len({v.b(0)[1:], v.b(2)[1:], v.b(4)[1:]} & set(COULEURS)) == 3 and v.b(2)[:1] == "1" and v.m(2).hcp >= 10),
    "Troisième couleur forcing": ("le répondant a du jeu, mais il peut conclure sans la troisième couleur",
        lambda v: v.muets and v.b(0) in ("1♣", "1♦") and v.b(2) in ("1♥", "1♠") and v.b(4) == "2" + v.b(0)[1:] and v.m(2).hcp >= 10),
    "Enchères à SA": ("une main régulière qui n'a pas les points de l'ouverture de 1SA",
        lambda v: _un(v.b(0)) and v.muets and v.m(0).reguliere and v.m(0).hcp in (13, 14, 18, 19) and _maj(v.m(0)) <= 4),
    "Stayman": ("le répondant n'a pas de majeure quatrième, ou pas assez de points",
        lambda v: _sa(v, "passe", "2SA", "3SA") and v.muets and (_maj(v.m(2)) <= 3 and v.m(2).hcp >= 8 or _maj(v.m(2)) == 4 and 4 <= v.m(2).hcp <= 7)),
    "Texas": ("la majeure du répondant n'a que quatre cartes : pas de Texas",
        lambda v: v.b(0) == "1SA" and v.muets and _maj(v.m(2)) == 4 and v.m(2).hcp >= 5),
    "Texas mineur": ("une mineure cinquième, mais Sans-Atout reste le bon contrat",
        lambda v: _sa(v, "passe", "2SA", "3SA") and v.muets and max(v.m(2).L[c] for c in "♦♣") >= 5),
    "Misère dorée": ("cinq cartes dans une majeure, mais une main trop faible : un simple Texas",
        lambda v: _sa(v, "2♦", "2♥") and v.b(6) == "passe" and v.m(2).hcp >= 5),
    "Après 2SA": ("le répondant n'a rien à chercher en majeure : il conclut à 3SA", lambda v: v.b(0) == "2SA" and v.b(2) == "3SA"),
    "Convention 2012": ("le fit après le Stayman, mais pas de chelem en vue",
        lambda v: v.b(0) in ("1SA", "2SA") and v.muets and v.b(2)[1:] == "♣" and v.b(4)[1:] in MAJEURES and v.b(6) == "4" + v.b(4)[1:]),
    "Manche à SA": ("presque assez de points : on s'arrête avant la manche", lambda v: _manche_en_vue(v, ("SA",))),
    "Manche en majeure": ("un fit, mais pas assez de points pour la manche", lambda v: _manche_en_vue(v, MAJEURES)),
    "Manche en mineure": ("un fit mineur : 3SA est meilleur, ou la manche est trop loin",
        lambda v: v.muets and v.fit(0) >= 9 and max(v.m(0).L[c] + v.m(2).L[c] for c in "♦♣") >= 9 and (v.c == "3SA" or v.den in ("♦", "♣") and v.palier in (3, 4))),
    "Petit chelem": ("beaucoup de points, mais pas assez pour le chelem : on s'arrête à la manche", lambda v: _manche_seulement(v, 28)),
    "Blackwood": ("un fit et beaucoup de points, mais pas de Blackwood : la manche suffit",
        lambda v: v.den != "SA" and "4SA" not in v.w and _manche_seulement(v, 28)),
    "Chelem": ("beaucoup de points, mais pas assez pour le chelem : on s'arrête à la manche", lambda v: _manche_seulement(v, 29)),
    "Grand chelem": ("un petit chelem, pas un grand : il manque quelque chose", lambda v: v.muets and v.palier == 6 and v.points() >= 31 and _gagne(v, 6) and not _gagne(v, 7)),
    "Intervention": ("une couleur cinquième, mais une main qui ne permet pas d'intervenir",
        lambda v: _un(v.b(0)) and _muet_avec(v, 1, lambda m: _faibles(m)[0] == 5 and m.hcp >= 7)),
    "Contre d'appel": ("de l'ouverture, mais pas la bonne forme pour contrer",
        lambda v: _un(v.b(0)) and v.b(1) != "contre" and v.m(1).hcp >= 12 and v.b(1) == "passe"),
    "Contre Spoutnik": ("du jeu après l'intervention, mais une meilleure enchère que le contre",
        lambda v: _un(v.b(0)) and v.b(1)[:1].isdigit() and v.b(1)[1:] in COULEURS and v.b(2) not in ("contre", "passe") and v.m(2).hcp >= 8),
    "Réveil": ("le dernier joueur a un peu de jeu, mais il a raison de passer",
        lambda v: _un(v.b(0)) and v.b(1) == v.b(2) == v.b(3) == "passe" and v.m(3).hcp >= 7),
    "Michaels et bicolores": ("deux couleurs, mais 5-4 seulement : une intervention simple",
        lambda v: _un(v.b(0)) and v.b(1)[:1].isdigit() and v.b(1)[1:] in COULEURS and _faibles(v.m(1))[:2] == [5, 4]),
    "Défense contre 1SA": ("du jeu après leur 1SA, mais pas un bicolore : on passe",
        lambda v: v.b(0) == "1SA" and _muet_avec(v, 1, lambda m: m.hcp >= 11)),
    "Défense contre les barrages": ("du jeu après leur barrage, mais pas de bonne enchère : on passe",
        lambda v: v.b(0)[:1] in ("2", "3") and v.b(0) not in ("2♣", "2♦") and v.b(0)[1:] != "SA" and _muet_avec(v, 1, lambda m: m.hcp >= 12)),
}

COMPETITION = {"Intervention", "Contre d'appel", "Contre Spoutnik", "Réveil", "Michaels et bicolores", "Enchères disputées",
               "Partielle disputée", "Défense contre 1SA", "Défense contre les barrages", "Sacrifice"}


def note(e, theme):
    """De 0 à 100. 40 points : des enchères nettes, les mêmes avec un point de plus ou de moins dans chaque main (pas une
    décision au point près) ; 35 : un contrat raisonnable (l'écart avec le par, 12 IMP au plus) ; 25 : une séquence simple
    (le camp adverse muet si le thème n'est pas à deux camps, peu d'enchères). Un choix de donne, pas une vérité."""
    v = Vue(e)
    if v.e.enc.get("statut") != "complète": return 0
    pareil = [encherir(e.d, bruit={s: x})["encheres"] == e.seq for s in SIEGES for x in (-1, 1)]
    ecart = 0
    if v.palier:
        en = {"N": "N", "E": "E", "S": "S", "O": "W"}; k = {"SA": "NT", "♠": "S", "♥": "H", "♦": "D", "♣": "C"}
        he = {SEAT[en[s]] + SN[k[c]]: t for c, x in e.dm.items() for s, t in x.items()}
        he.update({SEAT[en[s]] + "Hcp": Main(e.mains[s]).hcp for s in SIEGES})
        ici = score(v.palier, SN[k[v.den]], len(e.contrat) - len(v.c), vul_of(e.d["vul"], "NS" if e.decl in "NS" else "EO"), e.dm[v.den][e.decl])
        ecart = abs(imp((ici if e.decl in "NS" else -ici) - par(he, e.d["vul"], en[e.d["donneur"]])["score_ns"]))
    actives = sum(b != "passe" for b in v.w)
    simple = 1 - max(0, actives - 6) / 8
    if theme.split(" + ")[0] not in COMPETITION and not v.muets: simple -= .6
    return round(40 * sum(pareil) / 8 + 35 * (1 - min(ecart, 12) / 12) + 25 * max(0, min(1, simple)))


# Ce qu'est chaque thème, en une ou deux phrases simples : montré quand la souris passe sur son nom (l'utilisateur, 2026-12-28)
DESCRIPTIONS = {
    "Évaluer sa main": "Ouvrir ou passer ? Des mains de 10 à 12 points, où il faut compter ses points et regarder ses couleurs.",
    "Soutien de la majeure": "Votre partenaire ouvre de 1♥ ou 1♠ et vous avez un fit : soutenir à 2, à 3 ou à 4 selon votre force.",
    "Barrage": "Une longue couleur et peu de points : ouvrir haut (un deux faible, 3 ou 4) pour gêner les adversaires.",
    "Drury": "Vous avez passé, puis votre partenaire ouvre de 1♥ ou 1♠ : 2♣ annonce un fit et une belle main, et demande s'il a une vraie ouverture.",
    "Troisième couleur forcing": "L'ouvreur a répété sa mineure : le répondant nomme la couleur juste au-dessus, sans la promettre, pour en savoir plus.",
    "Quatrième couleur forcing": "Trois couleurs sont déjà nommées : dire la quatrième ne la promet pas, elle demande à l'ouvreur de décrire sa main.",
    "Roudi": "Après 1♣ ou 1♦, une majeure, puis 1SA de l'ouvreur : 2♣ lui demande s'il a trois cartes dans la majeure, et un minimum ou un maximum.",
    "Enchères à SA": "L'ouverture de 1SA ou de 2SA, et toutes les réponses : passer, inviter, la manche, le Stayman, le Texas.",
    "Stayman": "Votre partenaire ouvre de 1SA : 2♣ lui demande s'il a quatre cartes à cœur ou à pique.",
    "Texas": "Votre partenaire ouvre de 1SA et vous avez cinq cartes ou plus dans une majeure : vous dites la couleur juste en dessous, et il nomme la vôtre.",
    "Texas mineur": "Votre partenaire ouvre à Sans-Atout et vous avez une longue mineure : une enchère conventionnelle la lui montre.",
    "Misère dorée": "Sur 1SA, une majeure cinquième et une main un peu juste pour la manche : le Stayman, puis votre majeure, que l'ouvreur peut passer.",
    "Après 2SA": "Votre partenaire ouvre de 2SA : Stayman, Texas, ou une enchère de chelem, un palier plus haut qu'après 1SA.",
    "Convention 2012": "Après le Stayman, vous avez trouvé le fit et pensez au chelem : dire l'autre majeure au palier de 3 l'annonce à l'ouvreur.",
    "Manche à SA": "Trouver le contrat de 3SA : assez de points à deux et pas de fit en majeure.",
    "Manche en majeure": "Trouver le contrat de 4♥ ou de 4♠ : un fit et assez de points à deux.",
    "Manche en mineure": "Trouver le contrat de 5♣ ou de 5♦, quand 3SA ne serait pas un bon contrat.",
    "Blackwood": "Avant un chelem, 4SA demande combien d'as (et le roi d'atout) a le partenaire. Parfois, il faut s'arrêter à 5.",
    "Petit chelem": "Demander un contrat de 6 : douze levées à faire.",
    "Chelem": "Demander un contrat de 6 ou de 7 : reconnaître les mains qui le permettent.",
    "Grand chelem": "Demander un contrat de 7 : les treize levées.",
    "Intervention": "L'adversaire a ouvert et vous avez une bonne couleur, ou une main de Sans-Atout : entrer dans les enchères.",
    "Contre d'appel": "L'adversaire a ouvert et vous avez du jeu, avec les autres couleurs : contrer demande à votre partenaire de choisir.",
    "Contre Spoutnik": "Votre partenaire ouvre et l'adversaire intervient : votre contre annonce du jeu, le plus souvent avec quatre cartes dans une majeure.",
    "Réveil": "L'adversaire ouvre et les deux joueurs suivants passent : faut-il parler, ou le laisser jouer ?",
    "Michaels et bicolores": "L'adversaire a ouvert et vous avez deux longues couleurs : les montrer toutes les deux en une seule enchère.",
    "Enchères disputées": "Les deux camps enchérissent : savoir jusqu'où monter, et quand laisser jouer l'adversaire.",
    "Partielle disputée": "Les deux camps ont à peu près la même force : se battre pour un petit contrat, sans monter trop haut.",
    "Défense contre 1SA": "L'adversaire ouvre de 1SA : 2♣ (Landy) montre les deux majeures, 2SA les deux mineures.",
    "Défense contre les barrages": "L'adversaire ouvre haut, avec un deux faible ou un barrage : contrer, nommer une couleur ou dire Sans-Atout.",
    "Sacrifice": "Demander un contrat que l'on va chuter, parce qu'il coûte moins cher que la manche de l'adversaire.",
    "Compter ses levées": "Avant de jouer la première carte, compter les levées sûres et celles qui manquent.",
    "L'impasse": "Il manque une levée : la gagner en jouant vers un honneur, si celui de l'adversaire est bien placé.",
    "Jeu de la carte": "Il manque une levée pour gagner le contrat, et elle existe : à vous de trouver comment.",
    "Hold-up": "À Sans-Atout, ne pas prendre tout de suite avec l'as, pour couper la communication entre les deux adversaires.",
    "Mise en main": "Donner la main à un adversaire au bon moment : quoi qu'il rejoue, il vous offre une levée.",
    "Squeeze": "Jouer ses gagnantes jusqu'à ce qu'un adversaire doive jeter une carte utile.",
    "Jeu de la carte avancé": "Des contrats qui demandent un beau coup : squeeze, mise en main, laisser-passer ou coup à blanc.",
    "Entame décisive": "La première carte de la défense décide du contrat : la bonne entame le fait chuter, une autre le laisse gagner.",
    "Aléatoire": "Des donnes tirées au hasard, comme au club.",
}
