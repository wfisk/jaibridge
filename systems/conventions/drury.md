# Drury fitté et les réponses d'une main passée (SEF 2024, p. 19–20)

Après une ouverture de 1♥ ou 1♠ en 3e ou 4e position, le partenaire a déjà passé. L'ouverture peut être légère :
le répondant ne monte pas au palier de 3 sans quatre atouts, et il dispose de réponses à lui.

Complété le 2026-12-06 avec le livre « Les 20 conventions essentielles » (FFB, 2022, chapitre 9) là où le SEF 2024 ne
dit rien. Là où les deux diffèrent, le SEF 2024, plus récent, l'emporte (l'utilisateur, 2026-12-06).

## Le répondant (main passée)
- 2♣ Drury : artificiel et fitté (alerté) :
  - trois atouts et 11+ HLD ;
  - ou quatre atouts et 11+ HLD dans un jeu sans singleton ni chicane.
  Rien à voir avec les trèfles : une main passée ne dit jamais 2♣ naturel (après un contre adverse, si).
- 2SA : quatre atouts, un singleton ou une chicane, 11+ HLD (alerté). L'ouvreur demande la courte par 3♣ :
  - 3♦ : courte à carreau ;
  - la majeure d'ouverture : courte à trèfle ;
  - l'autre majeure : courte dans cette majeure.
- Une couleur à saut (« enchère de rencontre ») : cinq belles cartes, quatre atouts, 8–11 H. Sur 1♥ : 2♠, 3♣, 3♦ ;
  sur 1♠ : 3♣, 3♦, 3♥.
- Une couleur sans saut au palier de 2 : non forcing, six cartes (ou cinq très belles), 8–10 H, pas de fit.
- 1SA : jusqu'à 11 H, aussi avec de longs trèfles.
- 2M : le soutien simple, 6–10 HLD. 4M : la fermeture (cinq atouts, une courte).
- 3M : le SEF 2024 en fait un barrage (quatre atouts, jeu irrégulier). **Pas joué par les robots** : il perdait au banc
  (2026-12-06), ils disent 2M.
- Les Splinters demandent cinq atouts après Passe (SEF 2024) ; les robots ne les jouent pas encore.

## L'ouvreur après 2♣
- 2M : ouverture faible, pour s'arrêter là.
- 2♦ : enchère ambiguë, un espoir de manche (alertée).
- 3M : enchère de chelem.
- 4M : la manche, pour la jouer.
- Autre : enchère naturelle avec une vraie ouverture, forcing de manche (le livre) : 2♠ sur 1♥ (4+ piques), 3♣ ou 3♦
  (4+ cartes). Le répondant revient à 4M ; le chelem reste possible.

Les zones de points sont celles du moteur, le SEF ne les chiffre pas **(à confirmer)** : 2M jusqu'à 12 HL,
2♦ 13–14 HL, 4M et les couleurs naturelles 15+ HL, 3M 18+ HL.

## Le répondant après 2♦
- 2M avec trois atouts ;
- 3M avec quatre atouts.

Puis l'ouvreur **(à confirmer)** : sur 2M, la manche avec 14 HL, sinon passe ; sur 3M (neuf atouts), la manche.

## Le répondant après 3M
Il montre un contrôle (cue-bid) ou conclut à 4M ; l'ouvreur cherche le chelem (Blackwood) quand le compte y est.

## L'ouvreur après les autres réponses
- Après 2SA : 3M avec un minimum (12 HL au plus), sinon le relais 3♣ ; la courte connue, 4M avec 15+ HL ou sans
  honneur perdu en face (au plus un valet), sinon 3M (ou 4M si 3M n'est plus possible).
- Après l'enchère de rencontre : 4M avec 15+ HLD, sinon 3M.
- Après la couleur non forcing : passe jusqu'à 15 HL.

## Quand les adversaires parlent (le livre ; le SEF 2024 n'en dit rien)
- Contre du 2e joueur : le surcontre (10+ H) contient le Drury. L'ouvreur passe avec une vraie ouverture, dit 2M sans.
- Intervention du 4e joueur sur le 2♣ : l'ouvreur n'est plus obligé de parler.
  - Passe : minimum, pas d'ouverture.
  - Contre : une vraie ouverture, régulière.
  - 2M (le plus bas dans la majeure) : une bonne nouvelle (l'ouverture, une courte dans leur couleur ou un sixième atout).
  - 4M : la manche (15+ HL).

## Le moteur
regles.yaml : « 1M » (les réponses, siège 1 ou 2), « 1M - 2N » (l'ouvreur au siège 3 ou 4), « 1C - 2T - 2K »,
« 1P - 2T - 2K », les suites après 2M et 3M, « 1M - 2SA » et ses suites, « 1C - 2P | 1P - 3C | 1M - 3K | 1M - 3T »,
« 1M (contre) surcontre », « 1M - 2T (2x) ». encheres.DRURY_PLACE : après Drury, pas de recherche de chelem, sauf après
une enchère forcing de l'ouvreur (3M, une couleur naturelle). Noms des conventions (`nom:`, que le SEF simplifié coupe) :
Drury, 2SA après Passe, Rencontre après Passe, Couleur non forcing après Passe. Variantes non retenues : Drury inversé,
2♦ Drury à quatre atouts, le 2SA « quatre carreaux » du livre.
