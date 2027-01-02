# SEF 2024 : séquences encore à écrire dans regles.yaml

Plan de travail, dans l'ordre. Chaque étape : écrire la section (en français, zones
complètes, longueurs montrées), ajouter des exemples, comparer au moteur sur des mains
au hasard, valider sur les deux séances et les 288 donnes neuves (écart moyen au par),
ne garder que ce qui ne dégrade pas, puis commit.

Mesure de départ (2 000 donnes au hasard, `couverture.py`) : 51 % des tours sans règle,
le moteur prend alors son code Python. Les fréquences guident l'ordre.

## 1. Constructif (adversaires silencieux)
- [x] 1.1 Redemande de l'ouvreur après 1M – 1SA (60)
- [x] 1.2 Suites après Stayman et texas : le répondant après 1SA – 2♣ – 2x, 1SA – 2♦ – 2♥,
      1SA – 2♥ – 2♠, et en 2SA (58)
- [x] 1.3 Le répondant après 1m – 1M – 1M' (44), 1M – 1SA – 2x (33), 1M – 2M – 3M (28)
- [x] 1.4 Réponses aux deux faibles et aux barrages : 2M (61), 3x (33) ; redemande
- [x] 1.5 Ouvertures fortes : 2♣ (relais 2♦, redemande), 2♦ forcing de manche (58, 42)

## 2. En défense, après la réponse adverse
- [x] 2.1 Quatrième position : (1m) passe (1M) (341), (1M) passe (2M) (88), (1M) passe (1SA) (74),
      (1M) passe (2m) (65), (1SA) passe (2x) (76) — surtout passe, plus les réveils utiles
- [x] 2.2 Suites de ces séquences au tour suivant
- [x] 2.3 Interventions sur 2x faible (2M) et sur 2SA ; réveil après un deux faible (en partie : réponse au contre du partenaire)

## 3. En concurrence, côté ouvreur
- [x] Cue-bids de soutien et de force (répondant, partenaire de l'intervenant, ouvreur 18–19 fitté) : voir `systeme.md`. Sur 4 000 donnes : +0,007 ± 0,013 IMP, 96 donnes concernées, aucun chelem de plus
- [x] 3.1 Le répondant après un contre d'appel : 1M (contre) (35), 1m (contre) (30) — les réponses ordinaires
      (le surcontre et les soutiens de barrage, essayés, coûtaient des points)
- [x] 3.2 Le répondant après 1m – 1M (1M') et autres interventions au 2e tour (31)
- [x] 3.3 Contre de l'adversaire sur nos deux faibles : 2M passe (contre) (28)
- [x] 3.4 (2026-11-22) La « Décision compétitive » de l'analyse (competition.py) contredit les robots deux fois le
      20/11 : donne 9, ils passent sur 4♥ qui gagne 40 % du temps (contrer, +2,9 IMP) ; donne 17, la défense à la
      couleur 5♥ sur 4♠ (qui gagne 70 % du temps) coûte 7,5 IMP de plus que passer (5♥X chute trop). À essayer
      au banc (2 × 20 000) : contre punitif des manches adverses (PUNIR_PALIER, levées de défense) et la condition
      de défense de `sacrifier` (SACRIFICE_DEF).

## 4. Chelem
- [x] 4.1 Blackwood 3041 : le moteur le déclenche partout, avant toute conclusion à la manche
      (`chelem()` dans encheres/__init__.py) ; réponses et suites restent dans le code
      (`reponse_blackwood`, `apres_blackwood`) car elles ne dépendent pas de la séquence
- [x] 4.2 Contrôles après un fit : `chelem()` les lance dès 28 points, `suite_controles()` les enchaîne, clés à 29+
      toutes couleurs contrôlées ; le fit se lit aussi sur les longueurs montrées, et `soutien_lent` (3M forcing) le
      montre avant la manche. Avec le saut 16–18 en concurrence et le cue-bid qui demande l'arrêt, sur 8 000 donnes :
      195 chelems au lieu de 125, 151 gagnés au lieu de 102, +0,035 IMP par donne (+0,021 et +0,049 sur les deux lots).
- [x] 4.3 SA quantitatifs et chelem à SA : 6SA avec 33+ H ensemble, 4SA quantitatif avec 31–32
      quand la zone du partenaire est bornée
      ; la couleur longue compte 1, 2 ou 3 points (5e, 6e, 7e) pour accepter : 7 à 10 contrats sur 4 000, neutre
      (−0,000 ± 0,010 et +0,004 ± 0,009), gardé pour les mains comme ♦ADV6532 face à 4SA
- [ ] 4.4 Ouverture de 2♣ sur les mains fortes irrégulières — en place avec HL 21–24 ; la
      condition `levees` existe, mais 2♣ sur levées de jeu n'a rien gagné (journal)

## 5. Conditions à ajouter à la grammaire
- [x] Vulnérabilité (`vul nous`, `vul eux`) pour les barrages et les interventions
- [x] Information du camp (`fit(Y) 9+`, `camp H 25+`) : dans la grammaire, le moteur passe
      ce que le partenaire a montré ; pas encore de règle qui s'en serve (essais ci-dessous)

## Journal
- 1.1–1.3 : 288 donnes neuves 5,07 → 5,00 IMP, 84 contrats au par (code : 83). Leçons :
  inviter avec 9–10 et un fit quand l'ouvreur répète (sinon des manches manquées) ;
  1SA « sans fit » exige une main sans singleton.
- Deux faibles : exiger deux honneurs dégradait le double mort (essayé, retiré) ; de même
  le soutien de barrage 2M – 3M (retiré).
- 1.4–1.5 : réponses aux deux faibles et barrages, relais 2♦ sur 2♣ et redemande, relais
  2♥ sur 2♦. Les suites du répondant après 2♣ – 2♦ – 2x coûtaient 0,07 IMP : retirées, le
  moteur garde son code (placement général) en attendant mieux.
- 2.1 : en quatrième position après leur réponse, on évite leurs deux couleurs ; 288 donnes
  neuves 5,00 → 4,99 IMP, 85 contrats au par (code : 83).
- 2.2, 2.3, 3.1 et 1.3 (suite) : 4,98 IMP, 85 au par, 203 contrats gagnants. Couverture :
  43 % des tours sans règle (51 % au départ).
- Contrats atteints (passe), réveils sur deux faible et barrage, 1SA adverse sur notre
  ouverture, l'ouvreur quand ils interviennent après notre réponse : 288 donnes neuves
  4,93 IMP, 87 au par, 212 gagnants — mieux que l'ancien code sur les trois mesures
  (4,94 ; 83 ; 205). Séance réelle 4,4 IMP (meilleur résultat), 6 tables 4,6.
  Attention aux rôles : dans 1♣ – 1♥ – (1♠), l'intervenant est Z (4e joueur), pas Y.

- 4.1 et 4.3 (contrôle du chelem avant la manche) : 1 440 donnes neuves pour l'étalonnage
  (`chelem/`, graines 7011–7040) : avec un fit de 8, le chelem gagne au double mort une fois
  sur deux dès 30 points (H du long + HLD du court). Seuil essayé de 29 à 33 sur le minimum du
  partenaire : 31 le meilleur. 5,05 → 4,95 IMP, 29 chelems demandés, 23 réussis ; les 288
  donnes de validation restent à 4,93 ; séance réelle inchangée (4,4 : ses chelems manqués sont
  un grand chelem, un 6SA à 28 H et un sacrifice).
- 5 (vulnérabilité) : `NN` `NV` `VN` `VV` (nous puis eux) et `vul nous` / `vul eux` dans la grammaire.
  Gardé : deux faibles, barrages et sauts faibles à 8–10 H en défavorable ; interventions
  au palier de 2 à 12+ H vulnérable. 1 440 donnes 4,953 → 4,931 IMP, 288 donnes
  4,927 → 4,910. Essayé et retiré : barrages à 4 avec 8 cartes (neutre), barrage à 3 avec
  6 cartes en mineure en favorable (−0,02), deux faibles à 5 H en favorable (neutre),
  interventions à 10 H non vulnérable (neutre).
- 5 (information du camp) : `fit(X)` et `camp`. Essayés et retirés : soutien « loi des
  levées » de l'avançant avec 9 atouts et 3–6 H, ou au saut avec 10 (1 440 donnes
  4,931 → 4,939) ; la clé `(1x) 2x (2x)` ajoutée à l'avance après leur soutien (neutre).
  Au double mort, disputer plus haut avec peu de points ne paie pas : les rares gains de
  partielle sont repris par les contres et les levées de chute.
- Écarts avec l'analyse experte du 23/10 (11 contrats différents) : quatre corrections, mesurées
  sur les 1 440 + 288 donnes neuves (4,920 / 4,882 au départ → 4,901 / 4,837 IMP) ; séance
  4,4 → 3,7 IMP, 9 contrats différents.
  - Gardé : une bonne couleur 5e (deux de A R D) vaut un point pour accepter une invitation à SA
    (code et règles « 1M - 2SA », « 1N - 2SA » : 13 H suffisent) ; contre d'appel fort (17+)
    sans singleton dans une majeure libre, sinon intervention au palier de 2 jusqu'à 18 H
    (au palier de 1 on reste à 16 : avec plus, contre puis couleur) ; saut à 3W de l'ouvreur
    avec 13+ H (sinon 2W) ; le contreur soutient la réponse du partenaire (HLD + 1 avec 4 atouts :
    21 pour la manche en majeure, 19 pour monter d'un palier ; 3 atouts seulement avec 20+).
  - Essayé et retiré : ouvrir 2♣ sur 9–10 levées de jeu avec 15–16 H. Mêlé au 2♣ fort, il
    abaisse la zone montrée et le répondant cesse de chercher manche et chelem (+0,10 IMP) ;
    en règle séparée, neutre. La condition `levees` reste dans la grammaire.
- 4e couleur forcing (11+ H, souvent sans arrêt) et les réponses de l'ouvreur, sur les cinq
  séquences les plus courantes : 1 440 donnes 4,901 → 4,897 IMP, validation inchangée (4,837).
- Après 2♣ – 2♦ – 2SA : le système de 2SA, deux points de moins (neutre, gardé). Les réponses du
  répondant à 2♣ – 2♦ – 2M / 3m (soutien, couleur, 2SA négatif, passe sur 3m faible) coûtaient
  0,02 à 0,10 IMP : la suite de l'ouvreur reste dans le code et ne suit pas ; retirées.
- 1♥ – 1♠ – 2♣/2♦ : le répondant (préférence, invitations, 4e couleur) et les réponses de
  l'ouvreur à la 4e couleur : 4,897 / 4,840 → 4,894 / 4,830 IMP.
- Mesure des pertes : couts.py attribue l'écart au par des donnes aux séquences jouées par le
  code ; la couverture brute (37 %) compte surtout des passes sans enjeu.
- Entames : `entames.yaml` lu par `src/entames.py` (couleur puis carte, conditions par couleur
  candidate). Mêmes entames que l'ancien code sur 50 000 mains au hasard, sauf 2 (toutes les
  couleurs possibles nommées par les adversaires : le fichier n'y entame plus un singleton).
  Rapport du 23/10 inchangé (même entame que l'expert 19/24).
- Ouvertures fortes, les deux joueurs (2♣ – 2♦ – couleur : réponses du répondant, redemande de
  l'ouvreur, suites) : 4,894 / 4,830 → 4,911 / 4,924 IMP ; majeures seules 4,899 / 4,872,
  mineures seules 4,906 / 4,882. Retiré : au double mort, le 3SA direct de l'ancien code paie
  mieux sur ces mains fortes qu'une séquence naturelle. Le surcontre et les soutiens de barrage
  après un contre d'appel ont déjà coûté deux fois : non repris.
- Entames : contre un chelem, l'as d'abord (3 entames changées, +2 levées, un contrat battu de
  plus) ; entame atout contre un bicolore essayée, sans gain (−2 levées, ou +2 et un contrat de
  moins battu).
- Séance à 6 tables : enchères expertes refaites à la table (15 contrats changés ; l'expert passe
  de 0,6 à 4,1 IMP, le programme 4,8 ; même contrat 14/24 au lieu de 10).
- Donnes 3 et 7 du 23/10 : 2SA bicolore mineur après leur soutien (1♥ – passe – 2♥ – 2SA) et
  réponse du partenaire ; l'intervenant répète une 6e avec 14+ H quand ils ont parlé après son
  partenaire. Neutre sur les donnes neuves (4,894 / 4,830), séance 3,7 → 3,6. Essayé et retiré :
  en concurrence, lire la montée au palier le plus bas comme une dispute de partielle et non une
  invitation (4,894 → 4,906).
- Vulnérabilité dans le code : loi des levées un palier plus haut en favorable, un plus bas en
  défavorable : 4,894 → 4,883 IMP (validation inchangée). Essayé et retiré : manche vulnérable
  avec un ou deux points de moins (4,919 et 4,903 : au double mort, ces manches chutent).
- Analyses expertes : « Décision serrée : … » quand deux enchères se défendaient (23/10 et
  séance à 6 tables).
- Écarts avec l'expert, entraînement du 01/11 (2026-11-02), mesurés sur 3 × 60 000 donnes neuves
  (double mort seulement là où les enchères diffèrent, contre la version précédente) :
  - Code : fit de 8+ dans la mineure du partenaire et 29+ points : 4 de la mineure, forcing, au lieu
    de 3SA, puis les contrôles (FIT_MINEUR). 3 000 et 5 000 donnes : +30 et +100 IMP.
  - Gardé : 2♣ – 2♦ – 2♥ – 2♠ avec quatre piques et deux cœurs au plus, l'ouvreur redit 3♥ avec six
    cœurs ; le reste au code. Premier essai avec trois cœurs et sans le 3♥ : −95 IMP (le fit cœur
    se perdait après 2SA). Le 3SA du répondant après la 4e couleur et le 2SA de l'ouvreur : 12+ H, ou
    11 H et quatre cartes à deux gros honneurs dans la couleur de l'ouvreur (`H(U) 5+`) ; sans les
    honneurs, la donne 7 du 01/11 chutait. Ensemble : +72, +112, +134 IMP.
  - Gardé : 2♣ – 2♦ – 2SA montre 22–23 H (le chelem se compte sur 22, pas 21) : +24, +41, +17 IMP.
    Essayé et retiré : 5-5 en majeures après 2♣ – 2♦ – 2SA (texas cœur puis 3♠, l'ouvreur choisit) :
    −22, −3, +1 IMP en plus ; la donne 18 du 01/11 seule le justifiait.
  - Essayés et retirés (réponses à 1M, 3 × 60 000 donnes) : 2 sur 1 dans une mineure 6e plus longue que
    les piques avec 11+ H, au lieu de 1♠ (−46, −26, +78 IMP) ; bicolore 6-5 à 9–10 H en 2 sur 1 au lieu
    de 1SA (+63, −21, −30). Les suites ne suivent pas : après 2♣ le répondant ne nomme pas ses piques,
    après 2♦ l'ouvreur 6-4 saute à 3♠ sans montrer ses cœurs (donnes 9 et 5 du 01/11).
- Chelems manqués (bilan-encheres.pdf : 10 donnes, −121 IMP sur 5 séances), le compte du chelem (`valeur_fit`),
  3 × 60 000 donnes neuves :
  - Gardé : quand le partenaire a montré autant d'atouts que moi (5+), mes courtes comptent (HLD) :
    +161, +147, +219 IMP (71 mieux, 28 moins bien). Donne 4 du 01/11 (2e séance) : 6♥ comme l'expert.
  - Gardé : la main longue à l'atout compte sa chicane 3 et son singleton 1 (`COURTES_LONG`) :
    {0:2, 1:1} +194, +189, +324 ; {0:3, 1:1} encore +93, +79, +27 au-dessus ; {0:3, 1:2} −388, −371, −319.
  - Seuil du chelem revu après ces comptes : 31 reste le meilleur (30 : −144 et +300 ; 32 : −565 et −413).
- Écarts des séances d'entraînement (2026-11-02), 3 × 60 000 donnes neuves :
  - Gardé (code) : l'ouvreur lit la majeure libre promise par le contre Spoutnik du fichier de règles
    (le contre n'y portait aucune longueur : 3SA au lieu du fit) : +809, +745, +868 IMP.
  - Gardé (code) : sur une invitation dans sa couleur, fit pas encore montré, la forme compte (valeur_fit) :
    +310, +270, +368.
  - Gardé (code) : vulnérable, l'invitation s'accepte un point plus bas ; une zone montrée large (12–21)
    se juge sur le total avec le partenaire : +1 317, +813, +1 308. Non vulnérable, la zone large perd
    (≈ −200) : elle reste au milieu de la zone.
  - Gardé : le soutien limite 3M avec trois atouts, sauf cinq piques sur 1♥ (1♠ d'abord) : −4, +31, +103.
    Essayé et retiré : quatre atouts exigés (−373, −371, −341 : la suite ne soutient pas plus tard).
  - Essayé et retiré : 1m – 1K – 1M, 3SA du répondant ouvert à 19+ H (+13, −84, +23), puis seulement
    régulier (−28, −30, −7) : le 4SA quantitatif qui suit coûte plus que la préférence passable.
  - Gardé : 1♥ – 2♣ – 2♦ – 2♠, quatre piques et 11+ H (−16, +8, +68). Essayés et retirés : avec lui, la
    mineure 6e d'abord au lieu de 1♠ (−79, −28, +130) ; l'ouvreur 6-4 nomme ses cœurs sur 1♠ – 2x
    (−53, +29, +14), et avec lui le bicolore 6-5 en 2 sur 1 (+19, +5, −2). Les mains 6-5 restent ainsi.
  - Trous du système, comblés « à confirmer » (choix de Claude, à valider) :
    - Gardé : sur 2SA, 4♣ / 4♦ naturels, six cartes et 9–12 H : essai de chelem, le partenaire répond par
      les contrôles (rare : −6, +24, +43 IMP ; 8–12 H et 10–12 H du même ordre).
    - Gardé : intervention naturelle sur un barrage de 3, six cartes, 10–17 H : +586, +333, +572 IMP dès
      12 H, encore +383, +222, +369 à 10 H. Plus bas gagne encore au double mort (8 H : +212, +248, +298),
      mais le moteur contre rarement pour punir : arrêté à 10 H. Avec aussi cinq cartes et 14 H, un peu moins.
    - Essayé et retiré : contre Spoutnik sur leur saut au palier de 3 (8 H : −182, −254, −121 ; 10 H :
      −64, −127, −25 ; 12 H neutre) ; reste dans le code, éteint (SPOUTNIK_3 = 0).
    - Essayé à nouveau et retiré : 5-5 en majeures après 2♣ – 2♦ – 2SA (−22, −16, −10).
- Audit (2026-11-02) : les règles qui partent souvent sans rien transmettre (condition en « ou ») —
  `completer()` dans encheres/__init__.py ajoute la longueur sous-entendue : Spoutnik, la majeure libre
  (+85, +44, +24) ; couleur répétée, une carte de plus, 5 à 6 (+20, +50, +4) ; contre d'appel, 3 cartes
  dans les majeures non nommées (+238, +46, +162). Ensemble : +356, +152, +190 IMP.
- Contre punitif général (`punir()`, filtre comme `chelem()`) : leur contrat à la couleur au palier de 3 ou plus,
  4+ atouts et deux levées d'atout, notre camp 20+ points ; le partenaire le laisse. +2 361, +2 498, +2 124 IMP
  (palier 2 : un peu plus, mais un contre au palier de 2 y est Spoutnik). Plus large gagne encore (18 points :
  +1 403 en plus ; une levée d'atout : +1 451) : ce sont les enchères de concurrence du moteur qui sont trop
  légères, pas le contre qui doit l'être. Seuils gardés : ceux du livre. Le banc d'essai punit désormais.
  `legal()` refuse un palier au-delà de 7 (« 10♠ » d'un calcul de palier).
- Drury (2026-11-02, demandé par l'utilisateur, conventions/drury.md, à confirmer) : main passée, 3+ atouts et
  10–12 HLD sur 1M en 3e ou 4e : 2♣ ; l'ouvreur 2M / 3M / 4M ; après Drury, pas de recherche de chelem
  (DRURY_PLACE). Neutre au double mort : −216, +14, +122 IMP ; gardé parce que c'est le système joué. Le moteur
  passe désormais le siège à toutes les règles (S 1-2 en réponse : main passée).
  Essayé et retiré : contrôles au palier de 3 au moins (−285, −385, −124) : le moins cher reste (CONTROLE_PALIER = 1).
- Concurrence remesurée avec le contre punitif (3 × 60 000 donnes) :
  - Intervention naturelle sur un barrage de 3 à 10 H confirmée : 12 H −364, −195, −350 ; 14 H et sans
    intervention, pire.
  - Loi des levées : sans palier de plus en favorable ni de moins en défavorable (LOI_FAV = LOI_DEF = 0) :
    +326, +363, +204 IMP ; garder le palier de moins seul, +193, +306, +162.
  - Interventions directes inchangées : au palier de 1 deux points de plus, neutre (+30, −98, −129) ; saut
    faible dès 8 H, −930, −1 111, −1 235 ; palier de 2 dès 12 H, −329, −111, −258.

## Déjà fait
Ouvertures ; réponses à 1x, 1SA, 2SA ; Stayman et texas (réponses de l'ouvreur) ;
redemandes de l'ouvreur et du répondant ; interventions directes et en réveil ;
le partenaire de l'intervenant ; l'ouvreur après une intervention ; réponses après
intervention ; 2SA bicolore mineur ; répondant après une réponse au palier de 2.

## Base rapprochée de l'expert (2026-10-31)
Différences de contrat classées par IMP sur les trois séances. Gardé après mesure sur donnes neuves
(étalonnage 4,883 → 4,860 environ, validation 4,830 inchangée ou mieux) : l'ouvreur passe sur
1M – 1SA jusqu'à 17 H régulier ; contre de réveil sur 1SA à 15+ H (au lieu de 12+) ; contre de
réveil à 12+ H après deux enchères adverses ; 3♥/3♠ forcing à 10+ H sur 1SA (2x) ; l'ouvreur passe
1SA avec 16 H ou moins après trois couleurs ; l'intervenant répète une couleur 7e. Le partenaire qui
soutient notre couleur à la manche compte pour 3 cartes dans la recherche du chelem.
Non retenu : 2♣ sur levées de jeu et 4♠ sur 3♠ en concurrence (déjà mesurés, ils coûtent).

## Élimination dans le plan (2026-10-31)
`jeu.cadre_elimination` cherche le cadre, `coups.chance_elimination` joue la ligne sur 40 donnes
imaginées contre la même ligne avec la couleur clé jouée tout de suite. 57 cadres sur 1 099 contrats
à la couleur tirés au hasard, 2 conseils ; aucun sur les trois séances. À revoir : la ligne du
déclarant est simple (pas d'impasse ailleurs, entrées limitées), ce qui peut cacher des cas.

## Réponses aux deux faibles et aux barrages (2026-11-09)
Banc nouveau : deux versions du moteur sur les mêmes donnes au hasard, écart au par (IMP) des donnes où les contrats
diffèrent. Gardé : 2M – 4M et 3M – 4M avec dix atouts ensemble (`fit(U) 10+`, loi des levées) : 20 000 donnes, 57
contrats changés, +38 IMP ; sur 3M, la manche dès 12 HLD avec deux atouts (au lieu de 15 ; 14 : +18, 13 : +29, 12 : +36,
11 : +35 ; graine 11 : 13 +44, 12 +46). Les deux ensemble : +136 IMP sur 20 000 donnes (graine 11). Donne réelle : 3♠
du 05/11 (n° 21), le partenaire A4 AX4 A9874 X95 dit maintenant 4♠.
Essayé et retiré : après 2♣ – 2♦ – 2M, le soutien à 3M forcing (3+ atouts, 6+ H) pour chercher le chelem, 4M restant
faible : +17 puis −15 IMP sur deux lots de 20 000 (neutre), bien que le 6♠ du 05/11 (n° 26) soit trouvé.

## Fit différé, contrôles et Blackwood (2026-11-12)
Donne 17 du 12/11 : après 1♥ – 2♦ (fit différé, trois cœurs) – 2SA, le moteur nommait un contrôle (3♦ « fit à ♥,
contrôle à ♦ ») qu'aucun partenaire de club ne lirait ainsi ; il devrait fixer l'atout (3♥, forcing) d'abord.
Remesuré et allumé le 2026-11-17 (`DIFFERE_PAS_ETABLI`, src/outils/banc_encheres.py, après l'avis de l'expert sur la donne 5 du 17/11) : +8 et +37 IMP sur deux lots de 20 000 donnes (124 et 97 séquences changées). Avant cela, essayé et éteint : un fit montré seulement par un fit différé n'est pas établi, d'où 3♥ forcing
avant les contrôles : +15 puis −54 IMP sur deux lots de 20 000 donnes (environ 110 séquences changées par lot) : neutre
à négatif, les suites (signature à la manche du partenaire minimum) perdent des chelems. Les enchères recommandées de
l'expert, elles, doivent rester lisibles : la consigne le demande maintenant (règle 1).
Gardé (`LENT_PUIS_CLES`) : après son propre soutien lent, demander les clés si le camp a le compte du chelem : +2 et +11 IMP
(3 séquences sur 40 000 donnes).
Corrigé (un défaut, pas un choix de système) : 4SA du joueur dans Jouer, une couleur nommée par les deux partenaires, est
lu comme Blackwood 3041 (encheres.couleur_fixee) ; le robot le passait comme une enchère naturelle.

## Concurrence sur un deux faible (2026-11-13)
Donnes 5, 20 et 29 du 12/11 : le par est 3SA, l'expert y arrive, le coach non. Trois changements, gardés, chacun mesuré
seul sur deux lots de 20 000 donnes (IMP au double mort pour le camp dont l'enchère change) :
1. Le réveil sur un deux faible (2x – passe – passe) a ses propres règles : contre dès 10 H, court dans leur couleur
   (le direct reste à 12+) ; couleur 5e au palier de 2 dès 9 H : +187 et +50 IMP (117 et 118 séquences changées).
2. Sur un deux faible, le contre d'appel passe avant une couleur au palier de 3 avec quatre cartes dans la majeure
   libre et un singleton dans la leur : +21 et +27 IMP (11 et 29 séquences).
3. Le contre fort (18+ H, sans majeure 5e) après la réponse du partenaire en mineure cherche 3SA ; sans arrêt,
   avant_3sa le change en cue-bid qui demande l'arrêt (`CONTRE_FORT_3SA`) : +66 et +106 IMP (71 et 54 séquences).
Et dans Jouer, le cue-bid du joueur dans leur couleur, après son contre et la réponse du partenaire, demande l'arrêt :
le robot dit 3SA avec l'arrêt (il passait 3♥, lu comme naturel).

## Réponse au contre d'appel : la mineure la plus longue (2026-11-13)
Donne 11 du 12/11 : après 2♠ – passe – passe – contre, Ouest (11 H, ♦832 ♣ADV9) disait 3♦ : la ligne de repli
« meilleure couleur, carreaux » passait avant les trèfles sans comparer les longueurs. Corrigé (K >= T, comme dans les
lignes 0–8 H) : +55 et +15 IMP sur deux lots de 20 000 donnes (18 et 10 séquences changées). Gardé.

## Passe embusqué : le répondant laisse le contre de réveil de l'ouvreur (2026-11-13)
Donne 18 du 12/11 : 1♦ – (2♣) – passe – (passe) – contre ; Est (9 H, ♣96542 derrière l'intervenant) sautait à 3♠ avec
trois piques, comme sur un contre d'appel à qui l'on doit répondre. Deux changements, mesurés chacun seul sur deux lots
de 20 000 donnes, gardés :
1. `PASSE_PUNITIVE` (encheres.transformer) : le répondant passe et laisse le contre, punitif, avec cinq cartes dans leur
   couleur (et 5+ H), ou quatre avec deux honneurs (et 7+ H), au palier de 3 au plus : +106 et +157 IMP (11 et 17
   séquences, 25 gagnées, 1 perdue).
2. `SAUT_4_CARTES` (sef2024.avance_contre) : sur un contre d'appel, pas de saut à 9–11 H dans une couleur de trois
   cartes : +30 et +27 IMP (11 et 13 séquences).

## 3SA sur un barrage au palier de 3 (2026-11-13)
Donne 24 du 12/11 (3♥ d'Est ; Sud ♠– ♥RD3 ♦AVX843 ♣DVX5) : le moteur n'avait que la couleur, le contre et passe. Ajouté,
avant les couleurs : 3SA avec un arrêt dans leur couleur, huit levées de jeu (cinq perdantes, `levees 8+`), 13+ H, sans
chicane ni singleton (l'entame viendrait là : l'avis de l'utilisateur sur cette donne, où la chicane à ♠ exclut 3SA ;
Sud y dit toujours 4♦). +68 et +63 IMP sur deux lots de 20 000 donnes (18 et 21 séquences changées). Gardé.
À voir : le saut à 4 en mineure dès 10 H paraît léger (la donne 24 fait 4♦ −3 ; passer était le mieux).

## Pas de réveil emprunté quand ils s'arrêtent à SA après un échange (2026-11-13)
Donne 2 du 13/11 : 1♣ – 1♠ – 1SA – passe – passe ; Sud (9 H, ♠R973 ♥X87 ♦A864 ♣D2) contrait : le code de
l'intervention sur l'ouverture « empruntait » 3 points en réveil (9 → 12 H, court à ♣ : contre d'appel). Mais l'ouvreur a
limité sa main (12–14) et le répondant la sienne (6–10) : le partenaire n'a pas ces points. Fin : 3♥X par Nord, −800.
`RESERVE_SA` (encheres.cote_defense) : pas d'emprunt quand leur dernière enchère est SA après deux enchères ou plus de
leur camp. +357 et +511 IMP sur deux lots de 20 000 donnes (232 et 266 séquences, 262 gagnées, 180 perdues). Gardé.
À voir : l'ouvreur qui dit 2SA « invitation » sur ce contre alors que son partenaire a déjà passé 1SA.

## La majeure 4e avant le fit mineur, sur un saut au palier de 3 (2026-11-14)
Donne 7 du 13/11 : 1♦ – (3♣) ; Nord (♠RD93 ♥AD9 ♦8653 ♣RD, 16 H) disait 3SA (« fit mineur, arrêt »), 8 levées au double
mort, alors que 4♠ en fait 10 (cinq tables sur six, et l'expert). Le contre (Spoutnik) venait après le fit mineur et
s'éteignait au palier de 3. Première version, le contre dès 10 H avant le fit mineur à tous les paliers : −10 et −20 IMP
sur deux lots de 20 000 donnes (117 et 123 séquences) : au palier de 1 il mène à de mauvais 3SA, et le contreur ne
reparle pas après la réponse du partenaire (1♦ (2♥) contre – 3♦ passe avec 13+ H). Gardée, la version étroite : sur un
saut au palier de 3 (les piques au palier de 3), 13+ H et une majeure 4e libre, le contre d'abord : +47 et +12 IMP
(18 et 7 séquences, 12 gagnées, 5 perdues).
À voir : le contreur Spoutnik qui a les points de la manche doit reparler après la réponse minimum du partenaire.

## L'ouvreur bicolore quand le partenaire a passé (2026-11-14)
Donne 22 du 13/11 : 1♦ – passe – passe – (1SA) ; Est (♠A ♥ARD8 ♦RVX652 ♣43, 17 H) répétait 2♦ et Ouest (♠R9643
♥VX765 ♦– ♣V85) passait : 4♥ fait 10 levées (l'expert : 2♥ puis 4♥). `relance_ouvreur` ne connaissait que « répéter sa
couleur » ou le contre fort. `BICOLORE_CONCURRENCE` (sef2024) : 16+ HL, 5+ cartes dans la couleur d'ouverture et 4+
dans une couleur libre nommable au palier de 2 : la nommer (nature bicolore) ; le partenaire qui a passé la soutient
(`soutien_bicolore`) : DH + un point par atout au-delà du 4e, 9+ la manche, 6–8 au palier de 3. +66 et +73 IMP sur
deux lots de 20 000 donnes (142 et 170 séquences, 97 gagnées, 71 perdues). Gardé.

## Répondre au 4SA quantitatif vulnérable (2026-11-14, essai rejeté)
Donne 26 du 13/11 : 1♣ – 1♦ – 1SA – 4SA ; Est (12 H, 4-3-3-3) accepte 6SA (« maximum ») : la remise vulnérable
(`INVITE_MILIEU_VUL`, faite pour la manche) baisse le seuil à 11½ dans 11–14. 6SA chute d'une (11 levées au double mort),
l'expert passe. Sans la remise sur 4SA : −195 et −143 IMP (25 et 13 séquences, presque toutes des 6SA vulnérables
gagnés puis manqués) ; au banc (IMP, double mort) le chelem vulnérable à 50 % rapporte. En match-points (la séance du
13/11) le passe de l'expert est meilleur : le moteur ne connaît pas la marque. À voir : passer session.marque au moteur.

## Les réponses au deux faible (2026-11-14)
Le fichier ne connaissait sur 2♥ / 2♠ que 4M (manche ou dix atouts) et passe. Ajouté (section « 2M ») : 2SA relais
forcing 15+ H et les réponses par paliers (minimum / maximum, couleur bonne ou non, 3SA avec ARD), le changement de
couleur forcing (14+ H, 5+ piques sur 2♥, 6+ en mineure, pas de fit) et la redemande de l'ouvreur, le 3M barrage avec
trois atouts. +139 et +108 IMP sur deux lots de 20 000 donnes (162 et 158 séquences, 119 gagnées, 94 perdues) ; le
3M barrage seul +106 / +90, le relais et les couleurs +33 / +18. Gardé.

## La rectification fittée sur un texas (2026-11-14)
1SA – 2♦ – 3♥ (1SA – 2♥ – 3♠) avec quatre atouts et 16–17 H ; le répondant dit la manche dès 5 H ou 7 HLD, au-delà
de 14 H le moteur cherche le chelem. +24 et +75 IMP sur deux lots de 20 000 donnes (68 et 79 séquences, 41 gagnées,
35 perdues ; les pertes : des chelems à 30–31 points après la rectification). Gardé.

## Les donnes du 12/11 revues avec l'expert (2026-11-14)
Quatre corrections essayées, chacune sur deux lots de 20 000 donnes contre la version du jour :
- Donne 32, gardée : sur notre cue-bid (1♥ (2♦) 3♦), l'ouvreur compte sa courte et l'atout en plus (DH + un point
  par atout au-delà du 4e, 14+ : 3♥, des points en plus) ; le cue-bidder, 16+ H, demande les clés. +6 et +46 IMP
  (23 et 26 séquences, 7 gagnées, 3 perdues). La donne arrive à 6♥.
- Donne 24, rejetée : l'intervention à 4♦ sur un barrage de 3 avec neuf levées de jeu (−41 / −42 IMP) ou 14+ H
  (−26 / −53). La main (♠– ♥RD3 ♦AVX843 ♣DVX5) compte huit levées : la mesure `levees` est trop généreuse ici
  (♥RD3 derrière le barreur vaut en défense, pas en attaque).
- Donne 15, rejetée : pas de fit mineur forcing (4♣ plutôt que 3SA) avec une main régulière : −221 / −124 IMP.
  À l'IMP, 4♣ mène à des chelems ; en match-points, 3SA serait meilleur : le moteur ne connaît pas la marque.
- Donne 20, rejetée : deux faible à 6–7 H seulement non vulnérable (tous vulnérables compris) : −245 / −39 IMP.
  Sans le 2♥, la donne finit à 5♦ par Sud (1♦ – 2♦ – 5♦) : à voir, l'ouvreur fort qui saute à 5♦ sans chercher 3SA.
Les donnes 15 et 17 (6SA plutôt que 6♥, 3SA plutôt que 5♣) attendent toujours que le moteur connaisse la marque.

## Réponse 5-4 majeur après 1m – 1♠ – 1SA (2026-11-17)
Donne 7 du 17/11 : E (17 H, 5 piques, 4 cœurs) disait 3SA ; l'expert dit 3♥, forcing, puis 3♠ (O, trois piques), 4♦
(contrôle) et 4♠. Règles « 1N - 1P - 1SA » (3♥ : 5+ piques, 4 cœurs, 13+ H), « … - 3C » (l'ouvreur : 4♥ avec quatre cœurs,
3♠ avec trois piques, sinon 3SA) et « … - 3C - 3P » (4♠, les contrôles d'abord quand le chelem est possible).
Rare : −1 et +16 IMP seule (11 et 5 séquences) ; avec l'atout fixé avant les contrôles, +14 et +53 IMP sur deux lots de
20 000 donnes (135 et 102 séquences). Gardé.

## Chelems : un état des lieux et trois défauts corrigés (2026-11-17)
Sur 6 000 donnes (banc_encheres, graine 11) : 215 chelems demandés, 149 faits au double mort, 66 chutés ; 798 chelems
faisables au double mort, dont 166 demandés, mais la plupart ne s'annoncent pas (moins de 29 H ensemble, des impasses).
Manqués avec 31+ H ensemble : 45 (0,75 % des donnes), le plus souvent 3SA sans fit clair : normal en club. Grands chelems :
un seul demandé (les robots ne demandent pas les rois ; seul le joueur de Jouer a 5SA). Le jeu du déclarant simulé : 73 des
88 chelems faisables gagnés (12,06 levées contre 12,44), les chutes surtout d'une levée, là où seul le double mort devine.
Corrigé, chacun mesuré sur deux lots de 20 000 donnes :
- « 1M - 2N - … » du répondant : la passe finale « préfère la mineure » sans borne passait 2♣ avec 24 H ; bornée à 6–12 H :
  +15 et +15 IMP (une séquence par lot).
- Sur un deux faible : avec un fit et 20+ points, le relais 2SA d'abord (plus 4M tout de suite) ; et après la réponse au
  relais, la manche s'écrit 4U (« *U » restait au palier de 3) : +141 et +64 IMP (27 et 34 séquences).
Essayé et retiré : 3SA = 18–19 H régulier après une réponse au palier de 2 (+31 et −19 IMP, des chelems en majeure perdus) ;
sans plafond « H 13+ » au 3SA du répondant (−63 et −107 IMP : les mains de 19+ trouvaient 6SA par le code général).

## Les interventions et les réveils du SEF 2024 (2026-11-19)
Le chapitre 10 du SEF 2024 (p. 66–82, photographié par le joueur ; transcription dans ffb/, hors de git) confronté à
regles.yaml, puis chaque écart essayé seul, sur deux lots de 20 000 donnes (banc_encheres, graines 11 et 12), chacun
mesuré sur le fichier qui garde les précédents.
Gardés :
- Intervention à 1SA : 16–18 HL, sans majeure 5e (était 15–18 H) : +234 et +13 IMP.
- Intervention au palier de 1 jusqu'à 18 H (le contre prenait les 17–18) : +54 et −47, neutre, gardé parce que SEF.
- Au palier de 2 : six cartes et 11–18 HL ; 2♥ sur 1♠ avec cinq beaux et 14–18 ; 2♣ naturel sur 1♣ : −50 et +135.
- Réveil : 1SA 10–13 HL sans arrêt garanti (était 12–15 H avec arrêt), 2SA 17–19 HL : −14 et +63.
- Sur 1SA : 2♣ Landy, 2SA les mineures, 3♣ naturel, avec leurs suites (le contre punitif 15+ reste) : +88 et +42.
- Sur un deux faible : 2SA 16–18 HL, le cue-bid = les mineures, 4♣ / 4♦ = mineure + autre majeure : +14 et +42 ;
  la couleur sans saut cinq belles en majeure, six en mineure, 11–18 HL : +162 et +96.
- Sur un barrage de 3 : couleur 5e 10–18 H, contre 12–18 HL avec soutien partout ou 19+, 4SA les mineures sur 3M (et
  la préférence du partenaire) : +122 et +19.
- Réponse au contre d'appel : saut avec 8–11 H (cinq cartes en mineure), 1SA 7–10, 2SA 10–11 : +146 et −10.
- Réponse à l'intervention sans fit : 1SA 8–12 HL, 2SA 13–14 HL, 3SA 15+ (avec arrêt) : +20 et −9.
- Contre de réveil dès 7 H avec un tricolore : +24 et −5 ; sur un deux faible, contre de réveil dès 9 H et 2SA
  14–17 HL : +45 et −11.
Essayés et retirés (le moteur garde autre chose que le SEF) :
- Intervention au palier de 1 dès 8 HL sans condition de qualité : +31 et −62.
- Saut au palier de 3 avec sept cartes : −40 et −247.
- Bicolores limités en perdantes selon la vulnérabilité (levées de jeu 6 / 7 / 8) : −93 et −56.
- Contre d'appel du SEF (forme 4-3 / 4-4 en majeures, pas de courte, 19+ HL toute forme) : −11 et −103 ; le seul
  « 19+ HL » à la place de 17+ H : −2 et −102.
- Réponses à l'intervention du SEF (soutien jusqu'à 11, saut = barrage seul, cue-bid dès 12 avec trois atouts) : −60 et +3.
- 1SA sans arrêt ni main régulière en réponse à l'intervention : −36 et −84.
- Contre « mineure-majeure » sur 1SA à la place du contre punitif : avec le reste du SEF, −60 et −60 (le punitif
  gagnait gros sur 1SA contré).
Pas encore écrits : les texas en face de notre intervention à 1SA ; les interventions du n° 4 après 1x – passe – 1y ;
la redemande de l'intervenant après un cue-bid ; la redemande du contreur ; le n° 3 qui parle après notre contre d'appel
(contre punitif, cue-bid naturel) ; 2SA relais et mini cue-bid face à l'intervention sur un deux faible ; 3SA et le
cue-bid à saut (mineure 7e maîtresse) ; 4SA bicolore mineur 6-5 sur une ouverture de 1.

## La concurrence, d'après l'expert sur la séance du 19/11 (2026-11-19)
Les enchères de l'expert comparées à celles des robots sur les 22 donnes du 19/11 : les robots passaient trop dans les
séquences disputées avec une main de forme. Chaque essai sur deux lots de 20 000 donnes (graines 11 et 12), mesuré sur le
fichier qui garde les précédents ; en tout +214 et +281 IMP.
Gardés :
- « 2M (contre) » : le partenaire du deux faible soutient à 3 avec trois atouts et 10- H (loi des levées) : +13 et +32
  (4M avec dix atouts aussi : −45 et +43, retiré).
- Sur leur deux faible contré d'appel, le partenaire du contreur dit 4M avec cinq cartes et 10+ DH, quand la couleur
  sans saut est au palier de 3 (sef2024.AVANCE_MANCHE = 10) : +9 et +62 (9 : −4 et +53 ; 11 : +41 et +10).
- « 1SA (2x) » : six cartes au palier de 2, même avec 0–5 H, pour jouer : +20 et +18.
- L'avance d'une intervention : six cartes au palier de 2 avec 5–9 H et au plus un singleton dans la couleur de
  l'intervenant (misfit) : +37 et +1 (sans la condition de misfit : +65 et −8).
- L'intervenant reparle au palier de 2 avec six cartes quand ils s'arrêtent à 2 sur leur fit (encheres.REPARLE_6) :
  +193 et +249.
- « 1N (1x) » : le contre Spoutnik avant le soutien de la mineure quand on n'a que quatre cartes dans la mineure :
  +31 et +18 (avant le soutien dans tous les cas : +66 et −5).
- « 3N » : 3SA avec 13–18 H et l'as ou le roi de la couleur du barrage, même sec (à confirmer) : +19 et 0 (dès 14 H :
  −3 et +8).
Essayé et retiré : sur notre « pour jouer » dépassé par eux, se battre d'après la loi des levées
(encheres.CONCLUSION_DISPUTEE) : −3 et +21.
Restent ouverts (donnes du 19/11) : le soutien 3♥ de l'invitation après qu'on s'est limité (donne 12, E invite avec 7 H) ;
accepter l'invitation en comptant la forme face à un saut sur Spoutnik (donne 16) ; les texas après un 2SA de réveil
(donne 18 : le système ne le dit pas, il faut la page) ; 1SA de l'avance avec un singleton dans la couleur de
l'intervenant (donne 19).

## Le livre SEF 2024, pp. 8–29 (ouvertures, réponses, 1SA, deux faibles), scan du 2026-11-20
Le texte relu page à page (transcription privée dans ffb/, jamais dans git) et comparé à regles.yaml. Chaque écart essayé
sur deux lots de 20 000 donnes (graines 11 et 12), mesuré sur le fichier qui garde les précédents ; en tout +723 et +705 IMP.
Gardés :
- Ouverture de 1SA avec 15–16 H et une majeure 5e en 5-3-3-2 (p. 24) : +22 et +55 ; avec une mineure 6e en 6-3-2-2 :
  +62 et +48 ; les deux ensemble +84 et +103. Le 5-4-2-2 mineure 5e et quatre cœurs ou carreaux : −38 et +66, pas gardé.
- Sur le Stayman, 2SA = les deux majeures 4e, puis les transferts 3♣/3♦ (proposition de manche) et 4♣/4♦ (manche)
  (p. 25) : +89 et +66.
- Les texas mineurs 2♠ (trèfles) et 3♣ (carreaux) avec une mineure 6e et 0–7 H (p. 26) : +9 et +97. Pas encore écrits :
  les mains de manche avec une courte et les mains de chelem (la courte nommée après la rectification, 3SA, 4SA).
- L'ouvreur accepte le soutien limite 3M dès 13 HL (14 avant) : +176 et +110 (un essai de contrôle à côté du 2SA fitté).
- Le contre Spoutnik dès 8 HL (p. 14 et 22 ; 6 H avant) : +203 et +98. La donne 16 du 19/11 (6 H) soutient donc 2♣.
- Deux faibles dès 5 H (p. 29 ; 6 avant), toujours 8 H vulnérable contre non vulnérable : +78 et +78.
- Le surcontre avec 10+ H après leur contre d'appel (p. 13 et 21), et le partenaire du contreur qui se sauve dans sa
  meilleure couleur (section « (1x) contre (surcontre) ») : +29 et +106. Sans la fuite, les robots adverses laissaient
  jouer 1x surcontré (+656 et +820, faux) : la fuite est écrite avant de mesurer.
- 5-4 en majeures et la manche : le Stayman d'abord, puis le chassé-croisé 3♥/3♠ sur 2♦ (p. 25) : +64 et +44.
Essayés et retirés :
- Les soutiens de mineure du livre (2m 6–9 H, 3m 10–11 H, p. 12) : −19 et −15 ; variante 3m après les SA : +10 et −16.
- Ouvrir la mineure 6e avant la majeure 5e (p. 17) : +23 et −110.
- Après leur contre d'appel sur 1M : 2SA Truscott (quatre atouts, 11–12) −25 et −13, 3M barrage −46 et −54.
- Le 2SA fitté sur 1M (trois atouts, 11–12 HLD, p. 18) : −18 et −77 (l'ouvreur accepte dès 14 HL), +86 et +7 (dès
  13 HL), puis −36 et −86 face au 3M accepté dès 13 HL : le soutien 3M reste.
- Le 3SA fitté (quatre atouts, 13–15, régulier, p. 18) : −60 et +75 (sans recherche de chelem derrière).
- Le 2SA fitté après leur intervention sur 1M (trois atouts, 11–15 HLD, p. 21) : −14 et −5.
- 4M direct en barrage limité à 8 H (p. 18) : −17 et −36 (la fermeture jusqu'à 10 H avec une courte reste).
- Sur leur intervention à 1SA : une mineure 6e pour jouer (+13 et −12) ; 2SA cue-bid quatre atouts sur 1M (+9 et −4).
À voir :
- Les points de longueur : le livre compte 1 point dès la cinquième carte (p. 9), le moteur dès la sixième
  (encheres/main.py, hl). Passer au compte du livre : −507 et −224 (les seuils HL sont réglés sur l'ancien compte).
- Pas encore écrits : l'exception 5♠-5♣ ouverte de 1♣ ; la réponse à simple saut (unicolore 18+ HL) ; le saut après Passe
  (enchère de rencontre) ; la séquence 1♦ – 2♣ – X ; les réponses au Spoutnik simple ; le cue-bid bivalent ; le 2♣
  bicolore majeur sur leur 1SA ; le Spoutnik généralisé plus fort au palier de 3 (11+ HL) ; les misères dorées, les
  Splinters et la convention 2012 après le Stayman ; le Rubensohl et la défense contre un contre du Stayman ou du texas ;
  le relais 2SA sur un deux faible (le livre : le maximum nomme un as ou un roi, suite p. 30, à scanner).

## Le livre SEF 2024, pp. 30–49 (barrages, ouvertures fortes, redemande de l'ouvreur), scan du 2026-11-20
Même méthode (transcription privée dans ffb/). En tout +659 et +498 IMP.
Gardés :
- Barrages au palier de 3 dès 4 H (p. 30 ; 6 avant) : +159 et +224.
- Ouvertures de barrage au palier de 4 : huit cartes ou 7-4, 5–10 H (8 H vulnérable contre non vulnérable, comme les
  autres barrages) ; le partenaire passe sur 4M, conclut ou soutient sur 4m (p. 30–31) : +443 et +213.
- Après 1M et une réponse au palier de 2 : 2SA = 15–17 H régulier, 3SA = 18–19 (p. 41 ; avant 2SA 12–14 et 3SA 15–17) ;
  le répondant conclut à la manche : +49 et +51.
Essayés et retirés :
- Le bicolore cher dès 18 HL après une réponse au palier de 1 (p. 42 ; 17 avant) : +15 et −104.
- La répétition à saut dès 17 HL (p. 43 ; 16 avant) : +53 et −18.
- Les soutiens de l'ouvreur sur la majeure du répondant (p. 37 : 2 = 12–16 HLD, 3 = 17–19, 4 au-delà) : +224 et −11.
- 2SA essai généralisé à la place de 3M après 1M – 2M (p. 36) : −1 et +12 (même résultat sans intervention).
- L'ouverture de 3SA (mineure 7e affranchie, p. 31) : −22 et +17 (moins de 5 donnes sur 20 000).
Pas encore écrits : le 2♦ forcing de manche du livre (réponses par les as, p. 34 ; le moteur répond 2♥ relais) ; les
redemandes du 2♣ fort indéterminé (2M = six cartes 8–8½ levées, 3x = sept cartes, 3SA/4♣/4♦ bicolores majeurs) ; sur
2SA, 3♠/4♣ texas mineurs de chelem, 4♦ les deux majeures, 4SA 12 HL, 5SA 16, 6SA 13–15 (p. 35) ; le Stayman sur 2SA
décalé d'un palier (3SA = les deux majeures) ; le mini-maxi 1♦ – 2♣ – 2SA (12–14 ou 18–19) et 3SA = 4-4-4-1 (p. 41) ;
1m – 1SA – 2SA = 15–17 irrégulier ; les Splinters et le super-forcing de l'ouvreur ; les contres de l'ouvreur
(p. 47–48) ; la deuxième enchère du répondant après un soutien (p. 49 : essais, contrôles).

## Le livre SEF 2024, pp. 50–65 et 82–85 (scans du 2026-11-20)
- pp. 50–65 (deuxième enchère du répondant, enchères de chelem) : le fichier suit déjà le livre (Roudi, 4e couleur
  forcing, 2SA 11–12 et 3SA 13+ après 1SA, soutien de la majeure de l'ouvreur 6–10 / 11–12 / 13–15, Blackwood 3041).
  Pas encore écrits : le relais dans l'autre mineure après 2SA à saut (p. 51–52), le 2SA modérateur après un bicolore
  cher (p. 57), les réponses à la 3e couleur forcing (p. 61), les enchères de contrôle (p. 64), la Dame d'atout et
  5SA aux rois après le Blackwood (p. 65).
- pp. 82–85 : la carte d'entame suit maintenant le livre (entames.yaml, entames.md) : à SA l'intermédiaire d'un honneur
  troisième, le R de ARV et la D de RD avec quatre cartes ; à l'atout la parité (la plus petite d'un nombre impair,
  la 3e d'un honneur quatrième) ; dans la couleur du partenaire la plus petite de trois cartes. Pas de banc pour
  l'entame (elle vient des règles). La signalisation du livre (parité par défaut, appel-refus sur l'entame de l'as ou
  de la dame, défausses de parité) n'est pas celle des robots (pair-impair d'attitude et défausses préférentielles,
  choix de l'utilisateur du 2026-11-11) : à décider avec lui.

## Les gains restants du livre (2026-11-20, suite)
Essayés, sur deux lots de 20 000 donnes, contre le fichier gardé :
- Le 3SA fitté (p. 18 et 37) avec la suite du livre : l'ouvreur conclut à 4M sans ambition de chelem, sinon le code
  (contrôles, Blackwood). 4M jusqu'à 16 HL : −78 et +39 ; jusqu'à 17 : −79 et +38 ; 18 : −91 et +38 ; en HLD(U),
  jusqu'à 16 : −152 et −39, 17 : −136 et +8, 18 : −92 et +21. La nature « soutien_lent » faisait partir le code des
  contrôles avant les règles (−30 et +100, le chelem à 31 points). Le chemin actuel (une couleur d'attente, puis le
  soutien) trouve mieux les chelems : la suite des contrôles du moteur ne vaut pas encore celle d'un joueur.
- Le 2SA modérateur après le bicolore cher (p. 57), avec 6–8 HL ; l'ouvreur minimum répète sa couleur à 3 : −12 et −18
  (18 séquences sur 20 000 : face à 17+, la manche est le plus souvent juste).
- Le 2♦ forcing de manche à réponses par les as (p. 34) : pas écrit. Les robots ouvrent de 2♦ sur 59 donnes de 20 000 ;
  les réponses par les as ne serviraient que si l'ouvreur s'en servait ensuite pour le chelem (à écrire avec).
Ce qui reste à gagner du livre tient donc surtout à la suite des enchères de chelem (contrôles, p. 64 ; la Dame d'atout
et 5SA, p. 65) : le moteur s'arrête ou monte encore sur les points plus que sur les contrôles.

## Les chelems (2026-11-20)
Diagnostic sur 6 000 donnes du banc : 230 chelems demandés, 165 faits au double mort, 65 chutés ; parmi les chutés, 50
avaient toutes les clés et tous les contrôles (une levée de moins, le plus souvent un fit de huit et 26–30 H), 9 manquaient
deux clés, 1 un contrôle. Les manqués (12 levées au double mort, manche jouée) sont surtout sous 29 H (388 sur 555).
Gardés (2 × 20 000 donnes ; en tout +766 et +673 IMP) :
- Un bug : après le Spoutnik du partenaire, l'ouvreur répondait au contre à chaque tour (donne 839 : 3♠, 4♠, 5♠, 6♠ et
  7♠ contrés, 20 H). Il ne répond plus qu'une fois : +273 et +273.
- Les clés après les contrôles seulement avec 31 points ensemble (encheres.SEUIL_ACCORD ; 29 avant) : à 30, +306 et
  +277 ; à 31 en plus, +187 et +123 ; 32 : +20 et +36 de plus que 30.
Essayés et retirés :
- Le seuil du chelem avec un fit (SEUIL_CHELEM_FIT, 31) : 30 −143 et −179 ; 32 −227 et −151 ; 33 (le livre) −432.
  À l'IMP, les chelems à 31 points rapportent plus qu'ils ne coûtent.
- Le seuil des contrôles (SEUIL_CONTROLES, 28) : 27 −166 et −83 ; 29 −38 et +55 (après le seuil des clés) ; 30 −162
  et −169.
- La dame d'atout (p. 65) : une clé manque, 5♥ (deux clés sans la dame) ou la couleur collée qui la demande après
  5♣ / 5♦ (S.reponse_dame : sans elle l'atout au plus bas, avec elle le roi le plus économique) : +10 et −9
  (encheres.DAME_ATOUT, écrit, éteint).
Pas encore écrits : les réponses au Blackwood avec une chicane (5SA, 6x), le 2♦ forcing de manche à réponses par les as.

## La suite du livre : 2SA, redemandes, intervention sur 1SA (2026-11-20, soir)
Contre le fichier du matin (q0) ; chaque essai sur 2 × 20 000 donnes ; en tout +179 et +137 IMP.
Gardés :
- Sur 2SA (p. 35) : le Stayman décalé (3SA = les deux majeures, puis 4♣ / 4♦ transferts), 4♦ = les deux majeures 5-5,
  3♠ / 4♣ texas trèfle / carreau avec un espoir de chelem (à la place du 4♣ / 4♦ naturel) : +37 et +3 (rare). Le 5SA
  proposition de grand chelem (16 H) et 6SA 13–15 : jamais sur 40 000 donnes, gardés pour suivre le livre.
- Après 1m – 1M – 2SA (18–19), l'autre mineure au palier de 3 : relais, trois cartes dans la majeure (p. 51) : +45 et +59.
- Sur leur intervention à 2 après notre 1SA, le contre d'appel (8+ H, court chez eux, une majeure 4e ; p. 27) et les
  réponses de l'ouvreur : +97 et +75.
Essayés et retirés :
- Le 2SA mini-maxi après 1♦ – 2♣ (12–14 ou 18–19, p. 41) et 3SA = 4-4-4-1 : −19 et −33 (le répondant conclut à 3SA
  sans savoir si l'ouvreur a 18–19 : des chelems perdus).
Pas encore écrits : les texas du Rubensohl et le 3♠ demande d'arrêt (p. 27), la défense après un contre du Stayman ou
du texas (p. 28).

## Points de longueur à partir de la 5e carte (2026-11-21, gardé : l'utilisateur, « Yes, switch »)
Le livre (p. 8–29, « On ajoutera 1 point pour la cinquième carte et chacune des suivantes ») et le SIF comptent les
points L dès la 5e carte ; le moteur (encheres/main.py, Main.hl) les compte dès la 6e. Essai : HL = H + (longueur − 4)
par couleur, HLD inchangé. SEF 2024 : +74 et +318 IMP (2 976 et 3 117 séquences changées, 15 %) ; SEF simplifié :
+255 et +585. Les 161 exemples du SEF restent justes ; deux du SEF simplifié (2♣ – 2♦ – saut ou 4M) changeraient de
palier : réécrits. Gardé. Avec ce compte, le 2♣ du SEF simplifié à 22 HL (le résumé) bat 21 HL : +27 et +27.
Révélé par tests/test_lignes.py : 18 HL sautaient à 6SA sans arrêt dans la couleur de l'intervenant ; avant_3sa demande
maintenant l'arrêt avant 6SA / 7SA comme avant 3SA (0 séquence changée sur 2 × 20 000 : rare, gardé).

## Le livre : réponses à 1SA et à 2SA, avec la Convention 2012 (scan de l'utilisateur, 2026-11-29)
Neuf pages du livre (réponses à l'ouverture de 1SA et de 2SA, privées dans ffb/) confrontées à regles.yaml. L'utilisateur :
« le banc décide » (une convention neutre est gardée, un seuil de points qui perd ne l'est pas), la Convention 2012 et la
rectification fittée jouées par défaut, coupées dans le SEF simplifié avec les autres ajouts. Chaque essai sur deux lots
de 20 000 donnes (graines 11 et 12), contre le fichier qui garde les précédents ; en tout +285 et +409 IMP.
Gardés :
- La misère dorée (8–9 HL, majeure 5e, irrégulier : Stayman puis la majeure au palier de 2, non forcing ; l'ouvreur dit
  la manche avec trois atouts et 17 H) : −25 et −3, neutre, gardée. Avec 16–17 H pour la manche : −37 et +12.
- L'invitation après le Stayman à 9–10 HLD (8–9 avant), la manche dès 11 : −2 et +5.
- Après 1SA – 2♣ – 2SA : 3♥ / 3♠ naturels, invitation (à la place des transferts 3♣ / 3♦) : +12 et −10.
- La Convention 2012 (fit et chelem par l'autre majeure, nature soutien_lent : les contrôles du moteur suivent) et 4SA
  quantitatif sans fit : +45 et +11.
- La mineure au palier de 3 après le Stayman (5+ cartes, majeure 4e, forcing de manche, une courte ou le chelem) : +33
  et +47.
- 1SA – 4♦ : les majeures 5-5 de manche, l'ouvreur choisit : +6 et +24.
- Une mineure 4e au palier de 3 après le texas majeur (irrégulier, forcing de manche) : −8 et +61.
- Le texas mineur fort (singleton nommé, 5-5 mineur ; l'ouvreur 3SA avec l'arrêt, sinon la manche en mineure) : +53 et +72.
- Les sauts à 3♦ / 3♥ / 3♠ et 2♠ puis 4♣ (belle sixième, 14+ HL, espoir de chelem) : +135 et +135.
- 4♥ / 4♠ directs (majeure 6e, 10–15 HL, conclusion) : +40 et +23.
- Sur 2SA : le Stayman dès 4 H, avec 5-4 en majeures puis le chassé-croisé sur 3♦ : −2 et +67 ; l'équivalent de la
  Convention 2012, 4SA quantitatif, 4♣ / 4♦ naturels : −15 et 0 (10 séquences) ; l'ouvreur face au texas mineur (fitté :
  la mineure à 4, sinon 3SA / 4SA) : 0 séquence ; la rectification fittée : +9 et −15 ; 4♥ / 4♠ directs : +4 et −7.
- 5SA = 20–21 H sur 1SA : 0 séquence, gardé pour le livre.
Essayés et retirés :
- Le Stayman avec 5-4 en majeures dès 8 HL (10–15 H avant) : −33 et −36 ; dès 10 HL (16+ compris) : −10 et −18.
- Le texas mineur faible à 0–8 HL (0–7 H avant) : −1 et −21.
- Les réponses à SA comptées en HL (le livre) : −127 et −81.
- Le Stayman avec une majeure 4e dès 8 HL (8 H avant) : −36 et +4.
- Corrigé ensuite : sur 2SA le Stayman dès 4 H, mais 3SA et 4M ne partaient que de 5 H (2SA – 3♣ – 3♦ – passe) ; dès
  4 H : +42 et +19.
Thèmes d'entraînement ajoutés (donnes.py) : Convention 2012, Misère dorée, Texas mineur, Après 2SA ; un thème dont le
système coupe la convention n'est plus proposé (donnes.theme_possible).
Pas encore écrits : après le texas pique, 3♥ (5-5 et chelem, forcing) et 4♥ (5-5, ambition de chelem, non forcing) ;
les suites de l'ouvreur après la Convention 2012 restent celles du moteur (contrôles, Blackwood).

## Drury et les réponses d'une main passée (scan de l'utilisateur, 2026-12-06)
Dix pages du livre « Les 20 conventions essentielles » (FFB, 2022, chapitre 9 « Le 2♣ Drury », privées dans ffb/)
confrontées au SEF 2024 (p. 19–20) et à regles.yaml. L'utilisateur : le livre date de 2022, le SEF 2024 l'emporte sur
les petites différences et les conflits ; le livre complète là où le SEF ne dit rien. Le SEF 2024 décrivait déjà presque
tout (2SA, enchère de rencontre, couleur non forcing, 1SA jusqu'à 11 H) : les robots ne le jouaient pas. Chaque essai
sur deux lots de 20 000 donnes (graines 11 et 12), contre le fichier qui garde les précédents ; en tout +100 et +87 IMP.
Gardés :
- 1SA jusqu'à 11 H pour une main passée, plus de 2 sur 1 forcing (le 2♣ naturel d'une main passée de 11 H était lu comme
  un Drury par l'ouvreur) : +92 et +10.
- La couleur sans saut non forcing (6 cartes ou 5 très belles, 8–10 H ; l'ouvreur passe jusqu'à 15 HL) : +4 et +2 placée
  après le 1SA 6–10 (elle ne servait qu'à 11 H), puis −4 et +75 placée avant.
- 2SA (quatre atouts, une courte, 11+ HLD) et le relais 3♣ (à la place du soutien limite 3M) : −24 et −24 aussi après
  un contre (le SEF y joue le 2SA Truscott) ; réservé au silence adverse : 0 et +3.
- L'enchère de rencontre (5 belles cartes, 4 atouts, 8–11 H ; l'ouvreur 4M dès 14 HLD) : 0 et −9 ; dès 15 HLD : 0 et −3.
- Après Drury, les couleurs naturelles de l'ouvreur (2♠ sur 1♥, 3♣ / 3♦ ; 15+ HL, forcing de manche, le livre) : −3 et 0.
- L'ouvreur après 1M (contre) surcontre (passe avec une vraie ouverture, 2M sans, le livre) : 0 séquence, gardé.
- L'ouvreur après une intervention sur le 2♣ (passe minimum, contre régulier, 2M bonne nouvelle, 4M 15+ HL, le livre) :
  +10 et 0 (2 séquences).
Essayé et retiré :
- 3M barrage d'une main passée (quatre atouts, irrégulier, SEF 2024 p. 19) : 4–9 H, sur le soutien limite : −52 et −19 ;
  avec l'ouvreur qui passe sauf 17+ HL : −60 et −76 ; 4–7 H, sans contre adverse, l'ouvreur la manche à 16+ : −13 et −14
  (aucune donne gagnée). Les robots disent 2M.
Non faits : les Splinters après Passe (cinq atouts, SEF 2024) et le 2SA Truscott après un contre (SEF 2024 p. 21, toutes
les mains, pas seulement passées) ; les sauts d'une main passée après une intervention (le livre : fittés ; le SEF : un
barrage) : le moteur ne joue ni l'un ni l'autre. Le SEF simplifié garde ses réponses (sans: 2SA après Passe, Rencontre
après Passe, Couleur non forcing après Passe) : 0 séquence changée sur 2 × 20 000. Le thème Drury prend aussi le 2SA et
l'enchère de rencontre.

## Le Roudi, compléments du livre (scan de l'utilisateur, 2026-12-07)
Le scan (ffb/roudi-scan-2026-12-07.pdf) reprend les pages déjà transcrites (« Les 20 conventions essentielles », FFB
2022, Convention 03 « Le 2♣ Roudi », p. 33–42). Le SEF 2024 ne décrit que le 2♣ et les trois réponses ; le livre
complète les autres enchères du répondant. Chaque essai sur deux lots de 20 000 donnes (graines 11 et 12), contre le
fichier qui garde les précédents ; en tout +15 et +10 IMP (27 et 21 séquences).
Gardés :
- Les bicolores à saut 5-5 (3♦ après 1♣, 3♣ après 1♦, forcing de manche ; 3♥ 5-5 majeur fort, 4♥ 5-5 majeur la
  manche ; l'ouvreur donne d'abord le fit) au lieu de 3♥ = 5 piques et 4 cœurs (qui passe par le Roudi) : +13 et +6.
- 3M direct sur 1SA : six cartes et le chelem en vue, forcing (3SA avec deux cartes, 4M avec trois), au lieu de
  l'invitation (qui passe par le Roudi) : −2 et 0.
- 2♦ faible : 5-5 majeure-carreaux après 1♣, et le canapé quatre piques – six carreaux après 1♥ – 1♠ – 1SA : +4 et +4.
- Le soutien à saut de la mineure (4 cartes dans la majeure, 5 dans la mineure, une courte, forcing) : avec les deux
  arrêts pour 3SA (le livre), −12 et −2 (5m au lieu de 3SA) ; avec un arrêt, 0 et 0 : gardé, « à confirmer ».
- Après 2♣ – 2♦ : 2M non forcing avec cinq cartes, irrégulier, 9–10 H : 0 séquence, gardé pour le livre.
Essayé et retiré :
- Le Roudi après un contre d'appel (le livre p. 41 : maintenu intégralement), en recopiant les suites sous
  1m (contre) 1M – 1SA : −22 et −38 ; la redemande à 1SA du moteur après le contre n'est pas la même main.
Non fait : le cue-bid à la place du Roudi après une intervention à la couleur (2♣ naturel et faible) : le moteur ne
décrit pas ces séquences. Le SEF simplifié (sans Roudi) : 0 séquence changée sur 2 × 20 000, après avoir remis en
repli, derrière les règles du Roudi, l'invitation 3M six cartes et 3♥ = 5 piques et 4 cœurs forcing (sinon −14 IMP).

## La troisième couleur forcing (scan de l'utilisateur, 2026-12-07)
Le scan (ffb/troisieme-couleur-forcing-scan-2026-12-07.pdf, transcrit dans ffb/) est le chapitre 04 de « Les 20
conventions essentielles » (FFB 2022, p. 43–56). Le SEF 2024 la décrit p. 61 (les réponses de l'ouvreur, dans le même
ordre) : elle était listée « pas encore écrite » (pp. 50–65 ci-dessus). Les robots ne disaient jamais la couleur collée
(2SA, 3SA, répétition ou passe). Écrite d'un bloc (le 2♦ / 2♥ artificiel du répondant, les réponses de l'ouvreur, la
suite du répondant), `nom: 3e couleur forcing` : +70 et +43 IMP (87 et 86 séquences), gardée. Le SEF simplifié la
coupe (`sans:`), comme la 4e couleur forcing : 0 séquence changée sur 2 × 20 000.
Non faits : la nouvelle couleur à saut 5-5 forcing de manche (1♦ – 1♠ – 2♦ – 3♥), le splinter 4♣ de l'ouvreur
(1♦ – 1♠ – 2♦ – 2♥ – 4♣), les déclics de chelem et le 2SA d'essai du répondant (exercices du livre) ; avec six cartes
dans la majeure et la manche, le robot dit 4M au lieu de passer par la 3e couleur (le livre).

## Le coach face aux brochures de la FFB (2026-12-13)
`src/outils/comparer_ffb.py` compare les robots aux enchères recommandées par l'Université du Bridge (séance 1 de la
finale Espérance hiver 2026, 18 donnes ; systems/sef-2024/ffb/donnes-ffb/). Départ : contrats 8/18, enchères 142/168.
Gardés :
- `ZONE_DU_TEXTE` : une règle dont la condition n'a pas de maximum (H 8+) montre le maximum écrit dans son texte
  (« 8–11 H ») ; le saut après le contre d'appel du partenaire était lu 8–40 : +77 et +2.
- `INVITE_MINEURE_3SA` : sur l'invitation en mineure qui répond à mon contre d'appel, 3SA avec l'arrêt dans leur
  couleur et 25 points ensemble (donne 1 : 1♠ X – 3♦ – 3SA) : +20 et +34 ; d'abord pour toute invitation en mineure
  (l'ouvreur après 1m (1x) 3m) : −22 et +15, retiré. Les deux ensemble : +104 et +41 (189 et 194 séquences).
  Après : contrats 9/18, enchères 143/168.
Essayés et retirés :
- 4M avec dix atouts après 2M (contre) (donne 18 : 2♥ X 4♥) : −91 et −21 ; non vulnérable seulement : −48 et −38 ;
  avec `CONTRE_SACRIFICE_POINTS` (ne pas contrer leur 5m au-dessus d'une manche de barrage sans 18 points ensemble) :
  −26 et +17, puis non vulnérable −8 et −17. Le drapeau reste, à 0 (éteint).
- `INVITE_VUL = 0` (donne 4 : passer 2SA de réveil, 20–22, avec 4 H, vulnérable) : −191 et −181. À l'IMP, la manche
  vulnérable à 24–25 points se demande ; la brochure est écrite pour un tournoi par paires.
Séance 2 de la même finale (18 donnes jamais vues, transcrites le 2026-12-13) : contrats 9/18, enchères 144/175,
entames 10/18, avant comme après les deux changements gardés (aucune de ces donnes ne passe par eux). Écarts à
regarder : la manche refusée alors que le tableau du camp dit « manche » (donnes 1 et 16 : 25–26 points avec le fit ;
le réveil à 1♠ 8–13 de la FFB) ; l'ouvreur qui recontre seul à 3♠ en concurrence (donne 2) ; le 1SA de l'ouvreur
plutôt que 1♠ après 1♦ X 1♥ (donne 3) ; pas de soutien 4♣ ni de 5♣ en barrage (donne 5) ; le contre fort puis le
saut à 2♠ (donne 6) ; 4♠ du contreur avec trois cartes au lieu de 2SA 20–22 (donne 7) ; le contre et le surcontre
sur l'intervention (donne 8) ; 3♦ d'essai (donne 11) ; le cue-bid 2♠ après le Landy (donne 12) ; le 2SA fitté
après l'intervention (donne 13) ; le contre en intervention avec cinq carreaux (donne 15) ; après 2♥ – 2SA (Ogust),
la réponse 3♣ et le 4♥ qui dit « pas de manche » (donne 18 : le texte contredit l'enchère).

**Décision de l'utilisateur (2026-12-13) : la FFB décide, le banc garde.** Une enchère que la FFB enseigne (les
brochures de l'Université du Bridge, comparer_ffb) est adoptée même si le banc la juge un peu coûteuse ; le banc sert à
attraper ce qu'elle casse ailleurs (les enchères qui suivent), et la règle le dit dans sa `note:` (le coach la lit au
joueur). Premier cas : le 4M avec dix atouts après 2M (contre) remis, avec `CONTRE_SACRIFICE_POINTS = 18` (ne pas
contrer leur 5m au-dessus de notre manche de barrage sans 18 points ensemble) : −26 et +17 IMP. Le double mort joue
les deux contrats (l'ancien et le nouveau) parfaitement des deux côtés : il ne voit pas la gêne d'un barrage.
Suite du 2026-12-13 (la FFB décide, le banc garde) :
- `INVITE_PRECIS = 3` : sur une invitation, quand le partenaire a dit sa zone à trois points près et la mienne est
  large (5+), on compte ensemble (mes points + son minimum) au lieu de se situer dans sa propre zone (séance 2 donne
  1 : 1♣ 1♥ 1♠ 3♠, 14 + 11 : 4♠). D'abord sans condition sur ma zone : l'ouvreur de 1SA et le répondant 6–10
  changeaient aussi (deux contrats FFB perdus) ; avec : +267 et +307 IMP (235 et 219 séquences), gardé.
- Le 2SA fitté après l'intervention sur une majeure (SEF 2024 p. 21 : trois atouts ; le saut dans la majeure : quatre
  atouts), limité à 11–12 HLD (avec 13+, 4M : l'ouvreur n'a pas de suite écrite) ; le 2SA naturel reste derrière lui,
  alors que le SEF le remplace par le Spoutnik (p. 22) : à faire. +5 et +26 IMP, gardé.
Les deux séances : contrats 19/36, enchères 293/343.
- 3SA sur un deux faible (SEF p. 78 : pour jouer, souvent avec une mineure longue) : l'arrêt, 18+ HL, une mineure
  cinquième, pas trois cartes dans l'autre majeure (séance 1 donne 7) ; et le barrage 4♠ / 4♥ avec huit cartes aussi
  vulnérable contre non vulnérable sous 8 H (séance 1 donne 5 ; la limite était du banc, pas du SEF ; le 7-4 la garde).
  Les deux ensemble : +59 et +23 IMP (25 et 23 séquences), gardés.
- `CONTREUR_SA` : le contreur direct, régulier avec l'arrêt, redemande 1SA (19–20 HL) ou 2SA (21–22 HL) sur la réponse
  sans saut (SEF p. 77 ; séance 2 donne 7). Au réveil, pas (la FFB, séance 1 donne 4 : d'autres zones). +6 et +14, gardé.
  Reste du p. 77 : le soutien à saut du contreur promet cinq cartes (le moteur dit 4M avec trois, 21+ HLD).
- La brochure contre le SEF : séance 1 donne 3, la FFB intervient à 2♠ sur 2♥ avec A8742 et 15 H ; le SEF veut cinq
  belles cartes et donne 2SA (16–18 HL, régulier, l'arrêt), ce que dit le coach : laissé.
Les deux séances : contrats 21/36, enchères 295/343.
Les écarts compétitifs de la séance 2 (2026-12-13), chacun mesuré seul contre la base d'avant :
- Le Spoutnik avec cinq cœurs et 8–10 H sur 1m (1♠) (SEF p. 13 ; donne 8) : +23 et +52, gardé.
- Le surcontre du partenaire de l'intervenant après le contre du n° 3 (SEF p. 73, 7/8+ H, deux cartes dans la couleur
  d'intervention ; donne 8) : −118 et −197, retiré. Sans doute la suite (l'intervenant après le surcontre) : à écrire.
- `DEJA_PASSE` : le partenaire du contreur qui a déjà passé sur leur enchère ne revient pas au palier de 3 avec moins
  de 10 H (donne 2 : 1♠ X 2♠ – 3♠ – – 4♥ avec 7 H et trois cœurs) : +140 et +77, gardé.
- Le contre du n° 4 après 1x – 1y : 12–18 HL, quatre cartes dans les deux couleurs restantes, avant la couleur au palier
  de 2 (SEF p. 68 ; donne 15) : +39 et −52, gardé (la FFB décide, le banc ne le dit pas perdant).
- `PASSE_LIMITE = 3` (placer, en concurrence) : le partenaire qui a passé sur leur enchère alors qu'il pouvait parler a
  au plus son minimum + 3 points (donne 15 : l'ouvreur ne réinvite plus à 3♥ avec 13 H). 3 : +420 et +361 ; 4 et 5 :
  +356 et +269. Gardé à 3.
- Après leur contre, l'ouvreur nomme ses quatre piques sur 1♥ comme sans le contre, et le répondant suit la section
  « 1N - 1C - 1P » (donne 3) : +20 et +18, gardé.
- Laissés : donne 2, l'ouvreur invite à 3♠ avec 15 HL (14 H dont AR sec) sur 1♠ X 2♠ : la zone du SEF (15–17) le dit,
  la FFB passe (jugement). Donne 5 : 6♣ contré en sacrifice après 5♥ : un choix de la FFB qu'on ne copie pas.
Les deux séances : contrats 23/36, enchères 302/343.
- Le surcontre de la p. 73, repris (2026-12-13) : seul il perdait (−118 / −197) parce que (1) sans maximum, l'intervenant
  le lisait comme 7–40 H et montait ; (2) notre camp, après leur surcontre, ne trouvait plus ses sections (« 1x (1x)
  contre » suivi d'un passe) et s'arrêtait bas ; (3) il se faisait avec cinq cartes à nommer. Corrigé : 7–11 H, pas de
  couleur cinquième hors de la leur ; `SURCONTRE_TRANSPARENT` (cle_regles : quand nous avons ouvert, leur surcontre se
  lit comme un passe) ; une section pour l'intervenant après le surcontre (six cartes : on dispute, sinon passe).
  Étapes : −67 / −63, −60 / −6, puis −1 / +3 : gardé (la FFB décide). Séance 2 donne 8 : 10 enchères sur 11.
Défense contre les barrages (2026-12-13), d'après le SEF 2024 p. 78–80 complété par un livre d'enseignement (scan et
transcription dans ffb/, defense-contre-barrages-*) ; ses 36 exemples et exercices vérifiés par un script (les autres
mains au hasard) : 13/36 avant, 31/36 après.
- Réponses au contre de 2♥/2♠ : manche directe (5 cartes, 11+ H), 3SA naturel, cue-bid forcing de manche sans quatre
  cartes dans l'autre majeure (demande d'arrêt), 3♠ sur 2♥ (5 cartes, 7–10 H), 2SA « mini cue-bid » (8–11 H, ou manche
  avec l'autre majeure 4e) ; le contreur (minimum : sa mineure la plus longue ; 16+ HL : la manche) ; le partenaire
  ensuite (cue-bid / 3SA avec l'autre majeure, une couleur 8–10 H, passe) ; le contreur sur 3SA (4M avec quatre cartes).
- Palier de 3 : 3SA souple (16+ H, l'arrêt, sans singleton) et le 3SA des huit levées sans majeure 5e à nommer ; le
  contre « toutes distributions » (20+ HL) avant la couleur ; 4SA mineur selon la vulnérabilité avant la couleur ; le
  contre d'appel d'une main plate demande 13 HL (12 avec un singleton).
- Palier de 4 : sections « (4C) » et « (4P) » (4SA bicolore, 4♠ naturel sur 4♥, contre d'appel) et les suites de 4♠ 4SA.
- Le cue-bid bicolore mineur sur 2M demande cinq perdantes au plus ; face à lui, 3SA avec l'arrêt sans fit.
  Ensemble : +112 et +33 IMP (123 et 127 séquences), gardé.
- 2♠ sur 2♥ avec cinq piques ordinaires et 14–18 HL, avant 2SA (le livre et la FFB, séance 1 donne 3 ; le SEF dit
  « belles ») ; l'intervenant accepte le soutien simple (proposition de manche, SEF p. 79) avec 15+ HL : +76 et +31, gardé.
- Restent du livre : 3SA avec un singleton d'honneur (♠D ♥RV4 ♦ARV987 ♣DV6 sur 3♥) ; le cue-bid fort avec quatre
  cœurs (15 H) ; la couleur la moins chère sans quatre cartes (3♣ plutôt que 3♥ avec 4-3-3-3) ; les texas après 2SA
  sur un deux faible (SEF p. 79 aussi) ; 4♣ bicolore jugé trop faible sans les valets noirs.
Les deux séances : contrats 24/36, enchères 306/343.

## Défense contre 1SA, d'après le livre scanné (2026-12-13)
Le livre (pp. 96–104, ffb/defense-contre-1sa-*) : Landy avec des perdantes comptées (7 en 5-5, 6 en 5-4 : `levees`),
2♥/2♠ avec 5 cartes et une mineure 5e (6 perdantes NV, 5 V), barrages à 3 avec 7 cartes (vulnérable : 3 honneurs),
3♣ seulement sur une main irrégulière, contre = unicolore trop fort, Landy : manche ou invitation au HLD avec quatre
atouts, 1SA 2♣ – 2♦ / – 2♥ – 2♠ = préférence pique forte (4♠ avec cinq piques). Exemples du livre : 9/16 → 16/16
(20/20 avec les 4 cas du contre mineure-majeure, que le livre croit hors SEF mais que le SEF 2024 p. 77 joue).
- Tout, avec le contre mineure-majeure du SEF 2024 à la place du contre punitif 15+ H : −223 / −41.
  Le détail : contre punitif → passe −188 / −80 (main régulière forte : le livre passe), Landy plus strict −59 / −33,
  3♣ irrégulier −13 / −24, les interventions naturelles et les barrages +80 / +130 environ.
- Tout sauf le contre (le contre punitif 15+ H gardé) : +6 / +81.
- Décision de l'utilisateur (2026-12-13) : le contre de 1SA montre une mineure 5+ et une majeure 4 (SEF 2024) : gardé.

## Intervention sur une ouverture de 1 à la couleur, partie 1, d'après le livre (2026-12-13)
Exemples du livre (ffb/defense-contre-ouverture-1-couleur-*) : 13/34 → 34/34. Ensemble :
1SA sur une majeure avec un arrêt et demi (sinon le contre avec une main régulière 16–18 ; 1SA aussi avec cinq cartes
dans l'autre majeure) ; réponses au 1SA : sur une mineure comme sur une ouverture de 1SA (encheres.SA_SUR_MINEURE), sur
une majeure texas dès 2♣ et texas impossible = Stayman ; intervention à 1 : 9–12 HL avec H(couleur) 5+ ou une main
irrégulière, jusqu'à 18 HL ; 2♦/2♣ avec cinq cartes de très belle qualité et 13+ HL ; sauts à 3 avec sept cartes
(non vulnérable contre vulnérables dès 3 H, sinon trois honneurs), les barrages avant les interventions simples.
- Tout ensemble, face à la défense contre 1SA ci-dessus : +560 / +65. Le détail : le saut à 3♦ avec six cartes
  disparu −90 / −150 (le double mort préfère le saut faible à six cartes ; le SEF 2024 p. 66 et le livre en veulent
  sept : l'FFB décide), les sauts à 2♥/2♠ avant 1♥/1♠ +121 +131 / +117 −44.
Pas faits (avis surlignés de l'auteur, au-delà du SEF) : 1SA avec un seul arrêt ; six cartes à 3 vert contre rouge ;
une 4e couleur comptée comme une carte de plus ; la rectification du texas impossible (arrêt fragile).

## Le contre d'appel, d'après le livre (partie 2, pp. 40–73, 2026-12-13)
Exemples du livre (ffb/defense-contre-ouverture-1-couleur-partie2-*) : 32/81 → 81/81. Le contre d'appel (19+ HL, ou
l'ouverture courte dans leur couleur avec les majeures ; 11 H avec une 4-4-4-1 ; avant une intervention à 2 avec cinq
cartes en mineure ; sur 1♠, 2♥ avec cinq beaux cœurs ou deux piques), les réponses (zones 0–7 / 8–10, majeure 4e
d'abord, 4M avec cinq cartes et 12+ HLD, 1SA 8–10 avec l'arrêt, 2SA/3SA avec un arrêt et demi, cue-bid 11+ H, passe
avec trois levées d'atout), la redemande du contreur et la suite du répondant : 14 sections écrites par un
générateur (scratchpad gen_contre.py), avec les lettres de rôle U Z Y.
- Tout ensemble, face à la partie 1 : +295 / +59, gardé.
Pas faits (avis surlignés) : 2♥ à saut avec cinq cartes et 6 H ; le cue-bid sur la redemande à 1SA (fit 5-3).

## Les bicolores, d'après le livre (partie 3, pp. 74–95, 2026-12-13)
Exemples : 22/39 → 35/35 (et 5 avis sur 10). Six perdantes au plus (`levees 7+`, une de moins vulnérable contre non
vulnérable), le bicolore majeur dès sept perdantes non vulnérable, pas de bicolore avec une majeure 6e, pas de 2SA
mineur avec trois cartes dans l'autre majeure ; 2♥ sur 1♠ avec cinq beaux cœurs ou deux piques ; le saut faible sans
autre couleur 5e ; vert contre rouge, six cartes et une 4e = un barrage à 3 ; huit cartes : le palier de 4 ; les
réponses aux bicolores mineurs avec les « couvrantes » (nouvelle condition `couvrantes(XY) N+` : A R D dans ses deux
couleurs, les As ailleurs), 3SA en misfit, 4♣/4♦ de compétition, 5m et 4SA (double fit) quand ils soutiennent ;
l'intervenant relance d'après ses perdantes.
- Tel quel (avec l'« antipathie » : six perdantes seulement avec trois honneurs dans une couleur, ou vert contre
  rouge ; et les couvrantes face au bicolore majeur) : +9 / −29.
- Sans l'antipathie (une approximation à moi du « coefficient » de l'auteur) : +39 / −29.
- Sans l'antipathie et avec les points (0–8, 9–11, 12+) face au bicolore majeur : +68 / +29, gardé. Les pages des
  couvrantes (pp. 80–84) sont surlignées : un avis de l'auteur. Le double mort aime les couvrantes face au 2♦ moins
  que les points (−58 ensemble).
Pas faits : une main comme RV987 D7 AD854 4 sur 1♥ (1♠ pour l'antipathie : texte du livre, non surligné, mais la mesure n'est pas
une règle) ; 3♣ sur 1♣ pique-carreau fort ; 3♥ cue-bid à saut avec une mineure affranchie (demande d'arrêt) ; neuf
atouts : la loi des levées ; le cue-bid fort face au bicolore.
- Le réveil sur un deux faible (« (2x) passe contre ») partageait la section du contre d'appel : le 3SA plus strict
  du livre le cassait (tests/test_jouer, donne 5 du 12/11) ; il retrouve son ancienne section (+13 / +20).
- Parties 2 et 3 ensemble, face à la partie 1 : +369 / +115.

## Le soutien de la mineure d'ouverture, d'après le livre (p. 12, 2026-12-16)
Les robots soutenaient 1♣ / 1♦ au palier de 2 avec 6–10 H et à saut avec 11–12 H (Standard American) ; 12 H allaient
au palier de 2 ou à saut, jamais au changement de couleur. Le livre : 6–8 (9) H au palier de 2, (9) 10–11 H à saut,
12+ H un changement de couleur (l'autre mineure s'il le faut). Écrit ainsi ; le 9 H saute avec un singleton ou une
chicane (l'exemple X8 D7 V73 RDV853, 9 H six trèfles sans courte, reste au palier de 2). Vu par l'utilisateur sur la
donne 1 : 985 653 RDVX53 A disait 2♦ sur 1♦ (10 H, six carreaux, singleton).
- Banc, 2 × 20 000 donnes : −20 (34 séquences changées) / +1 (43). Le livre décide (le double mort est neutre).
- Les pertes viennent surtout de la suite de l'ouvreur après 1m–3m : avec 18–19 H il essaie le chelem (4m, « 29+
  points ensemble ») et finit à 5m, là où 3SA ou la partielle valaient mieux. Pas fait : le livre (p. 37) dit qu'après
  un soutien mineur on cherche d'abord 3SA (les enchères sous 3SA montrent une force, 3m n'est pas une proposition
  après le soutien simple) ; nos « 1N - 2U » (3m = invitation 15–17) et « 1N - 3U » viennent du Standard American.

## Après 1m – 3m : le Blackwood quand l'ouvreur contrôle tout (2026-12-16)
Donne 1 (ARD2 R8 A987 RX9 en face de 985 653 RDVX53 A) : 1♦ – 3♦ – 4♦ – 5♣ – 5♦, douze levées. Le 5♣ de Sud saute
les majeures (pas de contrôle), et au-delà de 4SA l'ouvreur n'a plus de question ; il s'arrête. Le livre (pp. 63–65) :
contrôles vérifiés, puis le Blackwood, comme en majeure. Écrit (encheres.MINEUR_CLES) : avant le 4m forcing, l'ouvreur
qui contrôle lui-même les trois autres couleurs demande les clés (4SA). La donne : 1♦ – 3♦ – 4SA – 5♠ – 6♦.
- Banc, 2 × 20 000 : −2 / −4 (42 et 36 séquences, presque toutes le même chelem atteint plus vite). Gardé.
- Pas fait : l'ouvreur de 18–19 H qui préfère 4m à 3SA (les pertes du soutien à saut ci-dessus).

## SEF simplifié : 1M – 4M ne veut dire que 13–16 (2026-12-17)
Les leçons de première année du site (SEF simplifié) enseignent 1M – 4M = trois atouts et 13–16 points ; les robots
gardaient aussi la fermeture du SEF (5+ atouts, une courte, moins de 11 H), essayée avant. Coupée dans
sef-simplifie/regles.yaml (et le résumé imprimé). Banc en SEF simplifié (BRIDGE_COACH_SYSTEME=sef-simplifie),
2 × 20 000 : +23 (49 séquences) / +20 (35). Gardé : l'ouvreur fort qui sait 13–16 en face dit le chelem plus souvent.

## Le répondant après leur intervention à 1SA, d'après le livre (chap. 3, pp. 87–92, 2026-12-18)
Donne 4 du 17/12 : 1♣ – (1SA) – 2♣ (soutien, 5 H) – 2SA, trois de chute. Le livre et le SEF 2024 (p. 15) : sur 1m,
2♣ montre les majeures (Landik), il n'y a pas de soutien simple de 1♣. La section « 1x (1SA) » mettait 2U = soutien
6–8 partout. Réécrite en « 1N (1SA) », « 1M (1SA) » et les suites : 2♣ Landik (5-4 de préférence, 4-4 faible non
vulnérable seulement), soutiens 5–8 H (2♦ quatre cartes, 3♣/3♦ cinq ; 2M trois, 3M quatre sauf 4-3-3-3), 2SA cue-bid
(mineure : cinq atouts 13+ HLD ; majeure : quatre atouts, irrégulier, proposition de manche), couleur 6e faible
non forcing, l'ouvreur ôte le contre avec une main irrégulière minimum (six cartes). La donne : 1♣ – (1SA) – passe.
- Banc, 2 × 20 000 : +12 (47 séquences) / +31 (50). Gardé. Un premier jet d'après le seul SEF (soutiens 6–10 HLD,
  2♣ 5-4 seulement) faisait +16 / +43 : le livre l'emporte, le banc garde (les deux gagnent).
- À confirmer (pas dans le livre) : la suite de l'ouvreur sur 2SA et sur l'enchère de rencontre, 5m sur le 2SA mineur.

## Le répondant après leur barrage, d'après le livre (chap. 3, II, pp. 93–118, 2026-12-18)
Avant, « 1N (2x) | 1N (3x) » et « 1M (2x) | 1M (3x) » traitaient le deux faible comme une intervention simple, et
rien n'était écrit sur 4♥/4♠. Écrit d'après le livre (résumé dans ffb/apres-barrage-transcription.md) : le deux
faible majeur sur notre mineure (couleur nouvelle forcing 11+, 2♠ sur 2♥ dès 9 H, rencontre, soutien de politesse,
2SA/3SA avec un bon arrêt, Spoutnik dès une dizaine, cue-bid 12+), 1♥ – (2♠) (3♥ forcé, 4♥ quatre atouts limité,
rencontre 4m, cue-bid 3♠, 2SA fitté, Spoutnik sans fit), le barrage à 3 (couleur nouvelle forcing de manche, 3SA
prioritaire, soutien entraîné, contre d'appel, cue-bid à 4, bicolore majeur 4m), le barrage à 4M (contre optionnel,
4♠ sur 4♥, l'ouvreur sur le contre). 4SA bicolore pas écrit (le moteur ne le lit pas).
- Banc, 2 × 20 000 : +8 (429 séquences) / +50 (453). Gardé. Par type : barrage à 3 +121 / −15 ; 1♥ – (2♠) −33 / +23 ;
  deux faible sur mineure −83 / +34. Le double mort préfère dans ce dernier cas le soutien 3♣ avec quatre trèfles et
  le soutien 3♦ avant le Spoutnik ; le livre l'emporte. Ajustés avant de garder : le soutien de politesse sans exiger
  l'irrégulier, la belle mineure d'abord (1♥ – 2♠) seulement avec trois atouts, le Spoutnik sans fit dès 10 H (9 avec
  les mineures), la majeure après le Spoutnik avec six cartes ou cinq très belles.
- À voir : la suite de l'ouvreur après le cue-bid (moteur), le réveil de l'ouvreur après notre passe d'attente.

## Le répondant après leur intervention bicolore, d'après le livre (chap. 3, III, pp. 119–125), 2026-12-18

Écrit pour les dix bicolores de notre système (2♦ et 2SA sur une mineure ; cue-bid, 2SA et 3♣ sur une majeure) :
couleurs naturelles non forcing, deux cue-bids (le plus économique pour la moins chère de nos couleurs, le moins
économique forcing de manche), sur une majeure 3M / 4M / 3SA fitté / splinters / rencontre / 2SA fitté s'il est libre,
le contre 10+ sans fit, passer puis contrer pour punir. 1♥ (3♣) et 1♠ (3♣) quittent les sections de barrage : chez nous,
c'est le bicolore. Suites de l'ouvreur « à confirmer » (pas dans le livre). Le second contre du répondant (après leur
choix et le passe de l'ouvreur) est d'appel : l'ouvreur nomme quatre cartes (exercice 5).
Avant (4d02c68) / après, graines 11 et 12 : **+196 IMP (154 séquences) / +248 IMP (175)**. Par séquence :
1♠ (2SA) +61 / +83, 1♣ (2♦) +42 / +49, 1♥ (2SA) +36 / +33, 1♣ (2SA) +31 / +8, 1♦ (2SA) +15 / +27,
1♠ (2♠) +7 / +29, 1♥ (3♣) +33 / −3, 1♠ (3♣) −5 / +46 ; plus faibles : 1♥ (2♥) −24 / +5, 1♦ (2♦) 0 / −29
(surtout le passe punitif à la place du contre direct, sur peu de donnes). Gardé : le livre décide.

## Le répondant après une intervention simple, d'après le livre (chap. 1, I–III, pp. 13–31), 2026-12-18

Écrit dans « 1M (1x) », « 1M (2x) », « 1N (1x) », « 1N (2x) » : rencontre au palier de 4 (belle mineure 5e) et splinter
(cue-bid à saut, moins de 11 H) avec la manche de l'ouvreur ensuite ; 4M barrage (cinq atouts, 10 H au plus) ; 3M aussi
avec 9–11 HLD court dans leur couleur ; 3m plutôt cinq atouts distribué (l'ancien 3m d'invitation reste pour les autres
mains de 11+ HLD) ; le cue-bid fit mineur dès 11 H ; couleur au palier de 2 avec une belle sixième dès 9 H ; sauts dans une
couleur nouvelle = barrage, rencontre après passe ; 1SA 8–10 H régulier (pas avec une belle cinquième dans leur
couleur), 2SA 11 H et 3SA 12–14 H avec un arrêt et demi (les nombres en H : le livre dit 1SA avec 10 H et une cinquième).
- **Essayé et retiré** : la couleur 4e au palier de 1 (le livre : plus de « collante ») à la place du Spoutnik :
  −315 / −658 IMP avec le reste (sur 1m (1x) seul, environ −300 / −460 : l'ouvreur ne soutient plus avec trois cartes).
- Avant (a4b6306) / après, graines 11 et 12 : **+191 IMP (387 séquences) / +166 IMP (404)** ; 1M (1x) −50 / +1,
  1M (2x) +128 / +47, 1m (1x) +88 / +118. Sans la manche de l'ouvreur sur la rencontre (il passait 4♣ / 4♦) : +69 / +20.
- Gardé : le 2SA fitté (SEF 2024 p. 21, séance FFB du 12/12), que le livre dit abandonné par le SEF : à demander.
- Pas écrit : l'ouvreur après le barrage du répondant et leur manche (1♣ (1♠) 3♦ (4♠) : 5♦ avec du fit et des As).

## Le 2SA fitté, le 2SA naturel et 4M après intervention, alignés sur le SEF 2024 (p. 21), 2026-12-18

Le livre (chap. 1, p. 30) dit le 2SA fitté abandonné après intervention ; le SEF 2024 p. 21 le garde : trois atouts,
11–15 HLD. Le 2SA naturel n'existe donc plus sur une ouverture majeure : 11 H et l'arrêt passent par le contre Spoutnik
généralisé. 4M direct : barrage de moins de 8 H (le livre disait 10 H au plus). Suite de l'ouvreur « à confirmer » :
4M avec 13+ HL, sinon 3M, et le répondant continue avec 13+ HLD.
Avant (d79f055) / après, graines 11 et 12 : ouvreur à la manche dès 15 HL −74 / −24 IMP ; dès 13 HL **−27 / −23 IMP**
(62 séquences chacune). Gardé : le texte du SEF décide, la perte est petite.

## 2026-12-18 — le contre et le cue-bid du répondant après une intervention simple (le livre, chap. 1, IV et V)

Écrit : 1M (1x)/(2x) : une belle mineure 5e d'abord dès 11 H avec le fit (le livre, p. 44), le cue-bid avec 13+ HLD et
10+ H (le livre) ou 12+ H (SEF), le Spoutnik généralisé 10+ H sans fit en dernier ; 1m (1♦/1♥) : contre 8+ H sans majeure
4e ni enchère naturelle (4.1.1, aussi le soutien mineur moyen), une mineure 5e 11+ H distribuée nommée d'abord ;
1m (2x) : le contre de 4.2.1 (8+ HL avec de quoi revenir, ou une majeure 5e 7–10 HL) avant les soutiens ; l'ouvreur
après 1m (1♠) X (2♥/3♥/4♥, splinters, 1SA/2SA/3SA, bicolores, répétitions) ; le cue-bid différé du répondant.
Banc contre f141bfb (2 × 20 000) :
- tout : −232 / −173 ;
- sans le Spoutnik généralisé après une mineure : −165 / −103 (retiré : le SEF 2024 ne le donne qu'après une majeure) ;
- en plus sans le cue-bid 2♠ de l'ouvreur (18+, le répondant ne sait pas le suivre) : −146 / −82, **gardé** (le contre 4.1.1 placé après le Spoutnik pour son alerte : −145 / −74) ;
- en plus sans aucune redemande de l'ouvreur après le Spoutnik : −121 / −64 (le livre les garde : écart de 20 IMP).
Le double mort n'aime pas : le contre avant les soutiens sur 1m (2x) (−28 / −50), le Spoutnik généralisé après une
majeure (−43 / +19), le contre 4.1.1 (≈ −10). Gardés : le livre et le SEF décident, les pertes sont faibles.
Laissé : une main comme R95 A72 VX63 V43 après 1♣ (1♥) (le livre contre ; notre 1SA 8–10 avec l'arrêt reste) ; 4♣ bicolore 5-5 sur
1♦ (2♣) (le livre, ex. 3, hors SEF) ; le cue-bid 2♠ de l'ouvreur et la suite du répondant à écrire ensemble.

## 2026-12-19 — quatre écarts du coach sur la séance du 18/12 (comparaison avec l'expert)

Banc contre 23d8408 (2 × 20 000), chaque essai par rapport au précédent :
- La lecture d'une enchère tapée (encheres.interpreter) respecte maintenant le siège, la séquence et la vulnérabilité
  de la règle (Condition.possible) : 2♣ n'est plus lu « Drury » d'une main non passée (donne 5), ni « 5+ trèfles »
  à la place du soutien de 1♣ (donne 4). Les enchères des robots ne changent pas : 0 / 0.
- Après le contre d'appel, 4-4 en mineures : la moins chère (2♣, systeme.md ; donne 13) : **+0 / +7**, gardé.
- 1m (1x) : une majeure 5e nommée avant le soutien mineur (donne 3 : 1♦ (1♠) 2♥ avec six cœurs, pas 3♦ fitté) :
  **+89 / +31**, gardé. Le même ordre après 1m (2x) : 0 / −5 (une séquence), pas gardé.
- Le contreur après la réponse forcée par leur surcontre ((1x) X (XX) 1y) : passe avec 12–17 HLD, soutien 18–20,
  saut 21–23 (le livre, 1.3.3 A ; donne 17 : 3♠ avec 12 H) : **+141 / +174**, gardé.
Pas encore écrit : le surcontreur qui contre leur fuite pour punir (donne 17, S passe ou dit 2SA) ; le cue-bid et le
saut-barrage du partenaire de l'intervenant après (1x) 1y (2x) et (1x) 1y (1x) (donnes 3 et 16, pages à scanner) ;
la recherche de chelem avec une couleur 7e autonome (donne 1).

## 2026-12-19 — après notre surcontre et leur fuite (le livre, chap. 2, IV, pp. 71–80)

Le chapitre 2 (le répondant après le contre d'appel, pp. 55–85) est scanné et résumé (ffb/apres-contre-d-appel-*).
Écrit : 1x (contre) XX (fuite) : l'ouvreur contre (punitif) avec un honneur 4e, répète une couleur 6e d'une main très
irrégulière, sinon passe ; le surcontreur en réveil contre avec un honneur 3e, sinon le fit au palier de sa force
(11–12 au palier minimal, 13–15 la manche en majeure, 16+ un saut), 3SA / 2SA avec l'arrêt, une couleur 6e forcing,
1SA (10–11, rien d'autre). Banc contre l'état précédent (le contreur passe 12–17) : **+127 / +185 IMP**, gardé.
Vu au banc, pas encore écrit : la paire contrée qui fuit encore (2SA « invitation » de celui qui s'est sauvé, donne 17
du 18/12 ; le surcontre SOS du contreur) et nos contres punitifs suivants. Le reste du chapitre (1SA 8–10, 2SA
Truscott, 3SA cinq atouts, splinters, rencontres sur 1M, soutiens barrages) : à comparer à « 1M | 1M (contre) ».

## 2026-12-19 — notre fuite contrée après leur surcontre (donne 17 du 18/12, Ouest disait 2SA « invitation » avec 2 H)

Écrit :
- la fuite sur leur surcontre montre 0–9 H, donc le contreur ne compte plus rien en face ;
- la fuite contrée : le fuyard passe avec 4 atouts, sinon une autre couleur 4e ; le contreur passe avec 3 atouts, sinon
  sa couleur 4e la moins chère ;
- l'ouvreur ne répète sa couleur sur le surcontre que d'une main faible (6e, 11- H) ou d'une couleur 7e (pas 6331 de
  13 H) ;
- l'ouvreur retire le contre punitif du partenaire au palier 1–2 avec un singleton dans leur couleur (le livre, 4.1 ;
  punir() ne le force plus à passer).
Banc contre le commit précédent : **+87 / +70 IMP** (23/8 et 20/15 donnes), gardé. Donne 17 : 3SA S, le par.
Pas écrit : le surcontre SOS du contreur.

## 2026-12-19 — l'intervention du joueur n°4 (livre « La défense », chap. 2, pp. 123–143)

Résumé privé : ffb/intervention-joueur-4-*. Écrit, contre le commit 9e673d3 (banc 2 × 20 000) :
- (1x) passe (1y) : 2SA = les deux couleurs restantes, 11 cartes, défensif ; le cue-bid de l'ouverture = 5-5 des deux
  restantes (après 1m – 1♥, une mineure faible : 1♠) ; le cue-bid du répondant = naturel, six belles cartes ; 1SA
  15–18 avec les deux arrêts, mais contre avec les deux autres couleurs ; le contre : quatre cartes dans la majeure
  restante, trois dans la mineure (4-3 en majeures sur 1♣ – 1♦), pas régulier-minimum après une réponse à 2 ; une
  mineure au palier de 2 : six cartes.
- (1x) passe (2x soutien) : 2SA = mineures (ou cœurs + la mineure la moins chère sur un soutien mineur) ; contre court
  dans leur couleur avec la majeure restante.
- (1x) passe (1SA) : le cue-bid = majeures (sur mineure), l'autre majeure + une mineure (sur majeure, 2SA relais) ;
  2SA = mineures ; contre avec les majeures 5-4.
- Les réponses du partenaire à ces bicolores (la plus longue, 4M avec 4 atouts et 10+ H).
Mesures : tout le livre −415 / −455 (le partenaire passait les cue-bids : sans réponses écrites) ; avec les réponses
−158 / −72 ; sans le cue-bid à 3 après leur soutien −43 / −7 ; mineures 5e au palier de 2 −33 / +6 ; puis les couleurs
6e à 3 avant le contre +6 et la mineure 5e sur 1SA : **−22 / +84, gardé** (version gardée : six cartes en mineure après
une réponse à la couleur, le livre, −23 IMP ; cinq après 1SA, six y coûtaient −68).
Écarts au livre, mesurés : le cue-bid à 3 sur leur soutien (perd même avec les réponses : pas écrit) ; la mineure
6e sur 1SA (note dans la règle). Le contre plutôt que 1SA avec les deux autres couleurs : gardé (le livre), le double
mort préfère 1SA de 27 IMP.

## 2026-12-19 — le partenaire de l'intervenant quand le joueur n°3 a parlé (livre « La défense », chap. 3, III)

Résumé privé du chapitre 3 entier (pp. 145–209) : ffb/reponses-interventions-1-sur-1-*. Écrit (section « (1x) 1x
(1x) | (1x) 1x (2x) | … », qui n'avait pas le palier de 1) : le cue-bid de l'ouverture au palier de 2 = trois atouts,
main positive (donne 16 du 18/12 : 2♣) ; au palier de 3 (ou à saut) = quatre atouts, proposition de manche (donne 3 :
3♦ au lieu de 3♠ « invitation ») ; les sauts = barrages ; 1SA avec leurs deux arrêts ; nouvelle couleur non forcing ;
l'intervenant après le cue-bid répète sa couleur au minimum. Banc contre b36b9b3 : **+93 / +36**, gardé.
Essayé, pas gardé : le contre d'appel du n°4 (la 4e couleur), −250 / −135 d'abord, encore −86 / −120 avec les réponses
de l'intervenant. Ensuite : la suite après le cue-bid (le partenaire du cue-bid allait à la manche face au minimum,
donne 16 : 4♥ après 3♥) ; le chapitre I (le n°3 a passé : section « (1x) 1x », la plupart déjà conforme) et II.

## 2026-12-19 — le chelem avec une couleur autonome (livre, enchères de chelem, pp. 219–251)

Résumé privé : ffb/encheres-de-chelem-*. Écrit dans chelem() (src/encheres) : une couleur 7e autonome (A R D, ou
A R V X) vaut un fit implicite ; on cherche le chelem comme avec un fit, les contrôles seulement à partir du palier de 4,
sinon Blackwood. Donne 1 du 18/12 : 1♥ 1♠ 2♣ 4SA 5♣ 6♠ (au lieu de 4♠). Banc contre 0cf7d9f : **+20 / +54**, gardé.
Pas encore comparé au livre : le tableau des SA quantitatifs, la question à la Dame d'atout, 5SA Joséphine, la
question de qualité d'atout par 5 de la majeure, 5SA Blackwood aux Rois.

## 2026-12-19 — 4SA et les suites du Blackwood selon le SEF 2024 (p. 63–65), le livre en détail

- 4SA sans fit après une couleur était un Blackwood (BLACKWOOD_SANS_FIT, « à confirmer ») : le SEF le dit
  quantitatif. Éteint. La couleur autonome (donne 1 du 18/12) passe alors par la 4e couleur forcing, puis la couleur
  répétée au palier de 3, forcing, qui la fixe (le partenaire nomme ses contrôles ou demande les clés) : 1♥ 1♠ 2♣ 2♦
  2SA 3♠ 4SA 5♥ 6♠. Banc contre 75fc50a : +49 / −42, neutre, gardé (le texte du SEF).
- Les réponses au Blackwood avec une chicane (5SA = 2/4 clés, 6x = 1/3 clés) : −12 / +47 avec le grand chelem à
  GRAND_CHELEM − 3 points, −9 / +13 au seuil normal, gardé. Réservées à 3 clés (ou 2 avec la dame) : −15 / +7, pas mieux.
- 5SA après le Blackwood : le roi le plus économique (SEF), au lieu du nombre de rois (le livre). Les robots ne disent
  pas 5SA eux-mêmes : seulement la réponse à celui du joueur.
- Déjà conformes : 4SA/5SA quantitatifs sur 1SA (le tableau du livre), la question à la dame (DAME_ATOUT, éteinte
  sur mesure : +10 / −9), les contrôles. Pas écrit : la qualité d'atout (5 en majeure, 5SA Joséphine).

## 2026-12-19 — les essais de manche du répondant après 1m – 1M – 2M (SEF 2024 p. 44 ; livre 1, chap. 5, I)

Résumé privé du chapitre 5 entier (pp. 137–206) : ffb/ouvreur-soutien-repondant-*. Écrit : la nouvelle couleur = essai
naturel (4+ cartes avec au plus deux des A R D V X, 11–12 HLD), 2SA = essai généralisé ; l'ouvreur répond 3M ou 4M
(4M avec 16+ HLD, ou 14+ et de l'aide : courte ou deux honneurs dans la couleur d'essai ; sur 2SA, 15+). Le 3M
« invitation » est retiré (le livre : 3M n'invite pas). Banc contre 0cd1c98 : −36 / +29 en acceptant dès 15 / 13 HLD,
**−23 / +50** à 16 / 14, gardé.
Pas encore écrit : les réponses à 2SA qui montrent une concentration (nouvelle couleur à 3) ou une courte (à 4) ;
3m d'ouverture = double fit forcing ; le reste du chapitre (Roudi « 3 réponses », 4e couleur, bicolore cher et 2SA
modérateur, 2SA à saut) est à comparer section par section.
- 3M du répondant après 1m – 1M – 2M = barrage, l'ouvreur passe (le livre ; l'utilisateur, 2026-12-19 : le SEF
  décide, 3M y est plutôt un barrage). Les essais demandent aussi H 8+. 3M avec 5+ cartes, 5–9 H, irrégulier :
  −19 / −29 ; avec 6+ cartes, 5–9 H : **+9 / −9**, gardé.

## 2026-12-19 — l'ouvreur après la réponse 1 sur 1 et l'intervention du n°4 (SEF 2024 p. 45 ; livre 3, chap. 5)

Résumé privé (pp. 169–207) : ffb/ouvreur-apres-intervention-joueur-4-*. Section « 1x - 1x (1x) | 1x - 1x (2x) »
réécrite : cue-bid = fit 4 cartes, forcing de manche (19+ HLD) ; 4M direct 16–18 HLD ; soutien à saut = quatre
atouts, irrégulier, 13–15 HLD ; **contre de soutien** (trois cartes dans la majeure, 14+ H), ou toute main de 18+ H
sans enchère naturelle (SEF) ; 1SA libre 14–15 HL (12–13 : passe) ; 2SA 18–19 HL avec l'arrêt, sans trois cartes dans
la majeure ; bicolore 5-5 au palier de 2. Les réponses au contre de soutien : la majeure avec cinq cartes (2, 3 ou 4
selon la force), passe pour punir, SA avec l'arrêt, sinon la préférence ou le fit 4-3. Banc contre bb19a09 :
**+171 / +207**, gardé.
Pas encore écrit : le surcontre de soutien (n°4 contre), le contre d'appel après la réponse 1SA, le contre punitif
après un 2 sur 1, le contre « essai » après 1M – 2M – (3x) juste sous 3M (SEF p. 44), les Splinters, les SA après
Stayman / Texas contrés.
- Après 1M – 2M – (intervention du n°4) (SEF p. 44 ; livre, situation 4) : contre punitif ; 2SA et les nouvelles
  couleurs sous 3M = essais (le partenaire accepte avec 9+ HLD, ou 7+ et de l'aide) ; 3M compétitif, le partenaire
  passe ; juste sous 3M (1♥ – 2♥ – 3♦, 1♠ – 2♠ – 3♥), le contre = essai généralisé. Banc contre 29836dc : **−27 / −1**,
  gardé (le texte du SEF) : les pertes sont des 3M compétitifs que le partenaire montait à 4 et qui gagnaient au double
  mort.

## 2026-12-19 — les soutiens de l'ouvreur après une réponse 1M (SEF 2024 p. 41 ; livre 1, chap. 4, 1.1)

Résumé privé (le scan ne couvre que pp. 95–103, beaucoup de pages en double ; pp. 104–135 à rescanner) :
ffb/redemande-ouvreur-*. Écrit : 2M 12–16 HLD ; 3M 17–19 HLD irrégulier (le répondant accepte dès 7 HLD) ; 4M
17–19 H en 5-4-2-2 ; 3SA 18–19 H régulier avec quatre atouts (le répondant passe en 4-3-3-3, sinon 4M) ; 20+ HLD :
4M en attendant le Splinter. Banc contre 900d957 : +196 / +59 (acceptation dès 9 HLD), **+191 / +86** dès 7, gardé.
Pas encore écrit : le Splinter de l'ouvreur (20–21 HLD) et le super-forcing (22+), la répétition à double saut de la
mineure (6 belles cartes + 4 atouts, 20–22 HLD).

## 2026-12-19 — quatre écarts des robots relevés dans l'analyse du 18/12

- Donne 17 : placer compte l'ouvreur du partenaire (ouverture d'un) pour 12 H au moins (OUVREUR_12) : 13 H après le
  surcontre disent 3SA, plus 2SA. Banc contre ef35be8 : **+94 / +69**, gardé.
- Donne 16 : l'ouvreur après leur cue-bid (« 1x (1x) 1x (2U) ») : le soutien avec trois cartes, sa couleur avec six,
  sinon passe (enchère libre) ; plus le 2SA « invitation » par défaut. Donne 19 : après leur intervention, le saut
  dans une couleur nouvelle = barrage naturel, sept cartes, 5–10 H (SEF 2024 p. 14) : 1♣ (2♥) 3♠. Ensemble, contre
  OUVREUR_12 : **−44 / −12**, gardé (le texte du SEF) : les pertes sont des passes de l'ouvreur qui les laissent
  jouer une partielle.
- Donne 2 : l'explication du 4M après 2SA – texas – 3SA dit la vraie longueur (« 4 cartes à ♠ : le fit »).

## 2026-12-19 — les redemandes de l'ouvreur (SEF 2024 p. 41–43 ; livre 1, chap. 4)

Résumé privé : ffb/redemande-ouvreur-*. Écrit :
- 1♦ – 2♣ – 2SA = « mini-maxi » (12–14 ou 18–19 H régulier), forcing de manche ; le répondant dit 3SA, l'ouvreur
  18–19 continue par 4SA quantitatif ; 3SA = 4-4-4-1 singleton trèfle, 15–17 H. 1♠ – 2♥ – 2SA = 15–17 H régulier,
  3SA = 18–19 (SEF). Banc contre dac46c8 : −15 / −44, gardé (le texte du SEF). Essayé, pas gardé : le 4♥ « minimum » et
  2♠ d'abord avec trois cœurs du livre sur 1♠ – 2♥ (avec le reste : −72 / −3).
- Après une réponse au palier de 1 : bicolore cher 18–23 HL (17+ avant) ; répétition à saut 17–19 HL (16–18) ;
  répétition simple jusqu'à 16 ; bicolore à saut 20–23 HL, forcing de manche (nouveau) ; après 1♣ – 1♦, la majeure 4e
  avant 2SA avec 18–19. Banc : **+79 / +290**, gardé.
- L'ouvreur après 1M – 2M (SEF 2024 p. 36 ; livre, chap. 4, 4.1.1) : nouvelle couleur = essai naturel (4+ cartes avec
  au plus deux des A R D V X, 15–17 HL), 2SA = essai généralisé ; le répondant accepte avec 9+ HLD, ou 7+ et de l'aide ;
  3M = barrage, le répondant passe (l'invitation 15–17 par 3M est retirée). Banc contre 4596572 : **+2 / +30**, gardé.
  Le résumé du chapitre 4 est complet (pp. 94–135). Pas encore comparé : 1M – 2x – 3M (six très belles cartes),
  après 1x – 1SA (bicolore cher forcing de manche), 1m – 1SA – 2SA irrégulier, 1m – 2m et 1m – 3m (arrêts pour 3SA).

## 2026-12-19 — les réponses à 1♥ / 1♠ (SEF 2024 p. 17–18 ; livre 1, chap. 2)

Résumé privé : ffb/reponses-ouverture-palier-1-transcription.md (pp. 36–58 ; manquent 35 et 41). Écrit, main non passée :
2SA fitté (trois atouts, 11–12 HLD, forcing ; l'ouvreur 3M minimum, 4M avec 13+ HL), 3M = quatre atouts 11–12 HLD,
3SA fitté (quatre atouts, 13–15 HLD, régulier ; l'ouvreur dit 4M), Splinter à double saut (quatre atouts, 13–15 HLD, une
courte ; l'ouvreur dit 4M, le chelem par le moteur), 4M barrage 5–8 H. Banc contre cb70620 : **−151 / −14** (sans le 3SA
fitté −74 / −31 ; le 3SA fitté change de signe selon la graine). Gardé : c'est le texte du SEF (le 3SA fitté gardé
sur décision de l'utilisateur, 2026-12-19). Pas écrit : le 3SA de
l'ouvreur sur 2SA fitté (régulier, honneurs répartis) : avec huit atouts il perdait (−60 environ).
À voir : la suite après le 3SA fitté et le Splinter (le moteur rate des chelems : donnes 2096 et 2252, graine 11), les
réponses à 1m du livre (majeure 4e avant les carreaux, 1♦ – 2♣ 12+ HL, 1m – 2SA 11–12 régulier non forcing).

## 2026-12-19 — les réveils (SEF 2024 p. 78–82 ; livre 3, chap. 6)

Résumé privé : ffb/reveils-transcription.md (pp. 208–267 ; manquent 253 et 268–270). Le SEF 2024 compte là où le livre
diffère (2SA sur un deux faible : 14–17 HL au SEF, 13–16 au livre ; on garde le SEF). Écrit, chaque pas contre le précédent :
- Réveil à saut après 1x – passe – passe : six belles cartes, 11–14 HL, constructif ; réveil sur 1SA avec les conventions
  de l'intervention, plus légères (contre mineure-majeure, Landy, 2SA mineures ; les réponses sont celles de
  l'intervention) ; le contre punitif 15+ retiré (les mains régulières passent). **+63 / +70**, gardé.
- Après leur fit (1M – 2M – passe – passe) : contre d'appel dès 8 H, 2SA = les mineures, couleur dès 7 H ; le partenaire :
  la couleur la plus longue (à saut 10–12), 2SA relais avec les mineures. **+26 / +43**, gardé.
- L'ouvreur après 1x (intervention) passe passe : contre avec une courte (singleton) dans leur couleur, ou 17+ HL avec
  un doubleton ; 1SA / 2SA sans saut = 18–19 H régulier avec l'arrêt et trois cartes dans leur couleur. **+40 / +27**
  (avec l'arrêt sur doubleton : +29 / +12, et le passe embusqué de la donne 18 du 12/11 perdu).
- Les réponses au contre de réveil (SEF p. 81) : couleur sans saut 0–12 HL, à saut 12–14 H, 1SA 8–12 HL, 2SA 13–14,
  cue-bid 13+, passe avec cinq beaux atouts ; le contreur reparle avec une ouverture (fit : soutien, 16+ à saut ; 14–16
  régulier : SA au plus bas ; une couleur 5e) ; sur 1SA, 2SA 14–15 / 3SA 16+. **+59 / +97**, gardé.
- Essayé, pas gardé : les bicolores de réveil (2♦ sur une mineure = les majeures, 1♣ – 2♣ = cœurs-carreaux, cue-bid d'une
  majeure = l'autre majeure et une mineure, avec les réponses) : −117 / −59 (six perdantes : −122 / −59), sur une
  cinquantaine de donnes ; le partenaire du réveil manque de place pour montrer ses points (donne 2950, graine 11 :
  2♠ au lieu de 4♠).
Pas encore écrit : le contre punitif après 1x – 1y – 1SA passés ; le répondant qui réveille (livre 2.2).

## 2026-12-19 — notre 1SA contré ou interféré (SEF 2024 p. 27 ; livre 3, chap. 4, I)

Résumé privé : ffb/camp-ouvreur-sa-barrage-fort-transcription.md (pp. 126–167 ; manquent 157 et 165). Le SEF 2024
prescrit lui-même le Rubensohl ; le livre le détaille. Écrit (nom: Rubensohl) :
- Sur 2♦/2♥/2♠ naturels : de 2SA à 3♥ des texas (2SA → ♣, 3♣ → ♦, 3♦ → ♥, 3♥ → ♠) ; le texas vers leur couleur =
  Stayman (une majeure 4e, une courte, la manche) ; 3♠ demande l'arrêt ; le 2SA naturel 8–9 retiré (le contre d'appel
  le remplace) ; les réponses de l'ouvreur et les suites du répondant. **+89 / +38**, gardé.
- Sur leur Landy (2♣) : contre 8+ H régulier (punitif ensuite), 3SA la manche régulière, 2SA texas trèfles, 3♣ texas
  carreaux. **+6 / +27**, gardé.
- Le SEF simplifié garde ses enchères naturelles (sa propre section « 1SA (2x) », l'ancienne).
Vérifié : sur le contre de 1SA (mineure-majeure), les robots enchérissent comme sans le contre (SEF p. 27).
Pas encore comparé : le livre sur nos barrages et nos ouvertures fortes interférés (II et III).
- Les réponses à 2♦ forcing de manche par As (SEF 2024 p. 34 ; nouvelle condition as(XY) N) et les redemandes
  naturelles de l'ouvreur (SA par défaut). **+5 / +12**, gardé.
- Le partenaire de notre deux faible après leur intervention (SEF 2024 p. 30 ; livre, chap. 4, II) : contre punitif,
  couleur nouvelle naturelle forcing, 3SA avec l'arrêt (13+ H), la manche avec le fit (15+ HLD ou 14+ H et trois atouts),
  le soutien en barrage ; après leur contre : la manche avec le fit, surcontre = main forte sans fit. **+243 / +106**, gardé.
Pas écrit : le 2♣ / 2♦ fort interféré (le livre, III : contre informatif, cue-bid positif) ; nos barrages de 3 interférés.
- Après notre 4e couleur forcing, le partenaire répond sans dire SA (pas d'arrêt) et nous n'avons pas l'arrêt : pas de
  3SA, le fit 4-3 en majeure ou le fit mineur (placer, QUATRIEME_SANS_ARRET ; l'utilisateur, entraînement 4e couleur du
  19/12, donne 1 : 3SA −2 sur l'entame carreau, 4♠ fait). Banc : −11 / +4 (une quarantaine de séquences), gardé :
  c'est le sens de la 4e couleur.
- Après Passe (Les enchères au bridge, chap. 6, 2026-12-20) : le 1SA du répondant passé va jusqu'à 11–12 H ; essayé
  l'ouvreur régulier 15–17 en 3e/4e qui reparle par sa mineure de trois cartes, le répondant de 11–12 H qui invite par
  2SA, l'ouvreur qui accepte avec 14+ H. Banc : −9 / +5 (24 séquences sur 40 000), pas gardé (avis du livre, pas le
  SEF). Le reste du chapitre (ouverture légère en 3e, règle de 15 en 4e, Drury fitté, rencontre, 2SA avec une courte
  et le relais 3♣) est déjà dans les règles, comme au SEF 2024 p. 19–20.
- Deux faible, la réponse au relais 2SA comme le SEF 2024 p. 29–30 (et Les enchères au bridge, chap. 3) : minimum,
  la couleur répétée ; maximum, un gros honneur (As ou Roi) dans une nouvelle couleur au palier de 3, sinon une courte
  au palier de 4 (4♥ sur 2♥ = courte à pique), sinon 3SA ; le répondant conclut (nouvelle condition gros(XY) N).
  Remplace les paliers minimum/maximum × couleur bonne/non (« à confirmer » depuis le 14/11). Banc : −21 / +17, gardé
  (texte du SEF).
- 2♣ fort indéterminé en levées de jeu (SEF 2024 p. 32, Les enchères au bridge chap. 3) : l'ouverture avec sept très
  belles cartes en majeure et 8 levées de jeu, ou 5-5 majeur à trois perdantes (10 levées) ; après 2♦ : 3♥/3♠, 3SA
  (5-5), 4♣ (6♥-5♠), 4♦ (6♠-5♥) ; le répondant conclut, ou Blackwood avec le fit et deux As. Banc : +223 / +13
  (le Blackwood seul −9 / +61), gardé. Essayé et pas gardé : six cartes en majeure et 8 levées (667 séquences
  changées, notre compte de levées est trop large : de simples ouvertures de 16 H), la mineure septième et 9 levées
  (−19 / −23 : nos suites sur 2♣ – 2♦ – 3♣/3♦ sont sommaires ; à reprendre avec les forces au palier de 3 du SEF p. 33).
- 2026-12-20 : la rectification fittée devient une option des robots (« options: » en tête de regles.yaml, une case
  dans Système › Vue d'ensemble, cochée par défaut comme le 29/11), étendue à 2♣ – 2♦ – 2SA. Pas de banc : la règle
  par défaut ne change pas (sauf après 2♣ – 2♦ – 2SA).
- 2026-12-20 : Rubensohl devient une option des robots (cochée par défaut : SEF 2024 p. 27). Décochée, les réponses
  naturelles d'avant reviennent (règles « nom: Sans Rubensohl » : jouées seulement quand Rubensohl est coupé ; 2SA 8–9
  invitant, la majeure 5e forcing). Banc, Rubensohl contre les réponses naturelles : +45 / −15. Le SEF simplifié coupe
  Rubensohl (il a sa propre section naturelle). Le livre de M. Kerlero (Les 20 conventions essentielles, chap. 17,
  ffb/ de conventions) dit la même chose que le SEF 2024 sur 1SA – (2♦/2♥/2♠) ; ses détails (le contre qui ne promet
  pas l'autre majeure, le texas au-dessus de leur couleur forcing de manche) ne sont pas repris : le SEF décide.
- 2026-12-20 (l'utilisateur : « both groups ») : quinze autres conventions deviennent des options des robots, en deux
  groupes dans Système (hors du SEF 2024 / du SEF 2024). Banc, chacune décochée contre tout coché (2 × 20 000) :
  Développements SA −123 / −231 ; Convention 2012 −64 / −27 ; Texas mineur fort −91 / −122 ; Misère dorée +13 / −1 ;
  Contre mineure-majeure +58 / +40 ; Roudi −38 / −84 ; Drury −111 / −43 ; Spoutnik −28 / −347 ; Bicolores −199 / +76 ;
  Landy −76 / −114 ; 4e couleur forcing −31 / −87 ; 3e couleur forcing −82 / −72 ; 2SA après Passe +11 / −10 ;
  Rencontre après Passe −16 / −7 ; Couleur non forcing après Passe −38 / −88. Toutes cochées par défaut sauf le
  contre mineure-majeure en réveil sur 1SA (il perd face aux enchères naturelles : décoché par défaut).
- 2026-12-20, contre de soutien de l'ouvreur (Les 20 conventions essentielles, chap. 11, résumé privé dans
  conventions/ffb/) : le livre contre aussi avec 12–13 H et une main irrégulière (un singleton à côté), et le
  répondant dit 2M avec quatre cartes seulement (le fit 4-3, sans promettre la cinquième). Banc +35 / +66
  (46 séquences changées) : gardé. Le reste du chapitre (passe avec une régulière minimum, XX = trois cartes sur
  leur contre) était déjà joué ou se rattache aux règles de SEF 2024 p. 45.
- 2026-12-20, cue-bids du répondant (Les 20 conventions essentielles, chap. 12, résumé privé dans conventions/ffb/) :
  déjà joué tel quel, d'après le livre des réponses (chap. 1) et SEF 2024 p. 21 : sur 1M, cue-bid 4+ atouts 12+ H
  forcing de manche, splinter par le cue-bid à saut, la belle 5e d'abord puis le fit, 2SA fitté avec trois atouts,
  4M barrage ; sur 1m, cue-bid sans arrêt ni majeure 4e (ou fit mineur fort), le Spoutnik pour la majeure libre.
  Seul manque : sur 1m, le cue-bid à saut 4-3-3-3 avec As troisième dans leur couleur (3SA ou 5m) — main rare, pas
  écrit. Rien pour les options : c'est le SEF.
- 2026-12-20, cue-bids du camp de l'intervenant (Les 20 conventions essentielles, chap. 13, résumé privé dans
  conventions/ffb/) : les robots jouaient déjà le soutien faible (loi des levées), le cue-bid fitté 11+, le cue-bid à
  saut 4 atouts, le changement de couleur sans fit. Manquait la réponse de l'intervenant au cue-bid quand le n° 3 a
  passé : sa couleur au plus bas au minimum, la manche au maximum (les clés « (1x) 1x - 2U | (1x) 2x - 3U » ajoutées à la
  section du n° 3 qui parle). Banc +29 / +25 : gardé. Non écrits : le splinter par le cue-bid à saut au palier de 4,
  le bicolore économique / cher de l'intervenant, le cue-bid d'anti-description, l'option « fitté à 100 % ».
- 2026-12-20, le Cachalot (« Spoutnik rotatif », Les 20 conventions essentielles chap. 10, résumé privé dans
  conventions/ffb/), choisi par l'utilisateur : écrit comme option des robots, hors SEF, non cochée par défaut (nom:
  Cachalot sur chaque règle). Sur 1♣ – (1♦), 1♣ – (1♥), 1♦ – (1♥) : contre / 1♥ texas (4+ cartes, 6+ H), 2♦ / 2♥ texas
  six cartes 6–10 H, 2♠ le cue-bid (mineure 5e, 12+ H), 1♠ d'appel sans majeure 4e ; l'ouvreur rectifie avec trois
  cartes, saute avec quatre (2M 12–15, 3M 16–18, 4M 19+) ; les suites du répondant. Banc, cochée contre non cochée :
  +68 / −554 ; avec les suites du répondant +119 / −557 (le banc double mort compte peu le bon déclarant, et les
  suites en compétition ne sont pas écrites). Reste une option pour qui la joue ; pas jouée par défaut.
  Les exemples du SEF pour ces séquences ne sont plus vérifiés quand l'option est cochée (regles.charger).
- 2026-12-20, enchères de rencontre (Les 20 conventions essentielles chap. 14, résumé privé dans conventions/ffb/ ;
  SEF 2024 p. 70) : le partenaire de l'intervenant, couleur nouvelle à saut (au plus 4♦) = 5+ belles cartes, 4+ atouts,
  7–10 H. Essayé : −129 / −34 (52 séquences) : l'intervenant lit le saut comme naturel et passe ; non gardé tant que ses
  réponses (retour dans sa couleur, manche au maximum, le double fit) ne sont pas écrites. Le reste du chapitre est
  déjà joué : rencontre après Passe (option « Rencontre après Passe »), 4♣/4♦ rencontre après leur intervention sur 1M,
  sauts non forcing (barrages) du répondant non passé après intervention.
- 2026-12-20, correction : le contre mineure-majeure sur 1SA est du SEF 2024 (p. 77, direct et en réveil), pas « hors
  SEF » ; il revient coché par défaut dans le groupe SEF (perte modeste au banc, +58 / +40 sans lui : le SEF l'emporte).
- 2026-12-20, interventions sur 1SA fort (Les 20 conventions essentielles chap. 15, résumé privé dans conventions/ffb/) :
  le système de l'auteur, pas le SEF (contre mineure-majeure, 2♦ multi majeur 6e, 2♥/2♠ majeure 5e + mineure 4e, pas
  de Landy). Les robots jouent le SEF 2024 p. 77 (contre mineure-majeure, Landy, 2SA mineures, naturel ailleurs) et
  ses réponses (2♣ passe ou corrige, 2♦ la majeure, 2SA cue-bid). Non écrit : une défense complète différente, pour
  une option si l'utilisateur la veut (le banc a déjà montré que les bicolores artificiels sur 1SA gagnent peu).
- 2026-12-20, le 2♣ Landy (Les 20 conventions essentielles chap. 16, résumé privé dans conventions/ffb/) : les robots
  jouent déjà tout l'essentiel (2♦ relais à égalité, 2♥ de l'intervenant à égalité, préférence même à 0 H, passe avec
  de longs trèfles, 3M invitation, 4M, Landy en réveil plus faible). Essayé : 5-4 avec sept perdantes et un singleton
  mineur, 4-4 avec 13+ H et un singleton (hors SEF, qui dit 5-4 au moins), l'invitation 3M de l'intervenant après la
  préférence avec cinq perdantes : −7 / +21 ; sans le 4-4 : −16 / +24. Pas un gain net : non gardé.
- 2026-12-20, l'utilisateur : le Cachalot reste une option des robots, non cochée par défaut.
- 2026-12-20, le 4SA d'appel (Les 20 conventions essentielles chap. 19, résumé privé dans conventions/ffb/), demandé par
  l'utilisateur : option des robots hors SEF, cochée par défaut. Quand l'adversaire saute à 4 dans sa couleur :
  1x (1x/2x) passe (4Y) 4SA = l'ouvreur, six cartes et une deuxième couleur cachée (court dans la leur, six perdantes au
  plus) ; le partenaire nomme la moins chère qu'il accepte (la couleur principale avec trois cartes), l'ouvreur corrige ;
  1x (1x) 2x (4Y) 4SA = choisir entre nos deux couleurs. Banc +11 / +18 (quatre séquences sur 40 000 donnes : rare, jamais
  perdant). Déjà joués avant : Blackwood avec un atout fixé, 4SA bicolore comme première enchère du camp. Non écrits :
  le « faux choix » (invitation au chelem), le 4SA pour enlever un contre optionnel.
- 2026-12-20, le 2SA fitté (Les 20 conventions essentielles chap. 1, résumé privé dans conventions/ffb/) : les robots
  le jouent déjà comme le livre et SEF 2024 p. 17–18 et 21 (trois atouts 11–12 HLD sans intervention, 11–15 après ;
  3M minimum, 4M la manche ; 3M direct = quatre atouts ; le cue-bid avec quatre atouts après intervention). Essayé :
  1M – 2SA – 3 de l'autre majeure (la manche, quatre cartes, un fit 4-4 peut-être meilleur), le partenaire choisit :
  −3 / +7 (66 séquences) : pas un gain, non gardé. Non écrits : 3♣/3♦ de l'ouvreur (bicolore, chelem), le 2SA puis
  3SA avec 4-3-3-3 de 12–14 H (le 3SA régulier avait déjà perdu au banc).
- 2026-12-20, la 4e couleur forcing (Les 20 conventions essentielles chap. 2, résumé privé dans conventions/ffb/) :
  les robots la jouent déjà comme le livre (11+ H forcing, 12+ H et forcing de manche après un bicolore cher ; l'ouvreur
  montre trois cartes, puis l'arrêt à SA selon sa force, puis une sixième, sinon répète ; pas de 3SA sans arrêt).
  Essayé : la cinquième carte de la deuxième couleur (5-5) avant SA, comme le livre : −20 / +6 (cinq séquences) : non
  gardé. Non écrits : le soutien de la 4e couleur (4 cartes, 15+ H, court chez le répondant), le 4CF à saut 5-5,
  l'option « ni-ni ».
- 2026-12-20 (l'utilisateur, une donne d'un match BBO : 1♥ – 1♠ avec ♠D1053 ♥A2 ♦102 ♣RDV86) : sur 1♥, quatre piques
  et une mineure plus longue, 12+ H : la mineure d'abord (SEF 2024 p. 11–12 et 18, la plus longue d'abord ; livre 1,
  chap. 2, 1.2.2 : 12 voire 13 H, parce que 2♣ puis 2♠ est forcing de manche), 1♠ en dessous, comme sur 1♣ / 1♦. Le
  répondant nomme ses piques ensuite. Banc : +13 (4 gagnées, 1 perdue) / +11 (2 / 2), une trentaine de séquences sur
  20 000 : gardé. (La mineure 6e d'abord quelle que soit la force, essayée en novembre, perdait : −79, −28, +130.)
- 2026-12-20 (l'utilisateur, la finale BBO donne 4 : ♠D10 ♥V3 ♦DV865 ♣D852, tous vulnérables, les deux salles passent sur
  1♣, les robots disaient 1♦). L'intervention au palier de 1, sur 1♣ / 1♦ / 1♥ (six règles) : 8–18 HL comme le SEF 2024
  (p. 66 ; le livre FFB disait 9), et dans la zone 8–12 HL, en plus d'une belle couleur ou d'une main irrégulière,
  8+ HL utiles (HLU, Main.hl_utiles : un point de moins par dame ou valet sec ou second sans l'as ni le roi). Cette
  main vaut 8 − 2 = 6 H (7 HL utiles) : passe. L'utilisateur : le 5-4-2-2 est une bonne forme pour intervenir, ce
  sont les honneurs courts qui ne servent à rien. Bancs contre l'ancienne règle (9 HL, 5-4-2-2 irrégulier) :
  le 5-4-2-2 compté régulier −59 / −1 ; HLU 9+ en retirant toute la valeur des D/V courts −24 / −117 ; un point
  chacun −4 / −46 ; puis 8 HL (gardé) −162 / +124, environ 190 séquences sur 20 000 : du bruit, le SEF décide.
- 2026-12-20 (l'utilisateur, la même donne 4 de la finale BBO : ♠RV86 ♥R86 ♦X4 ♣AVX7 / ♠A743 ♥D94 ♦AR732 ♣R, les
  experts jouent 4♠ ou 3SA, les robots 6♠) : 1♣ – 1♦ – 1♠ – 3♠ était le soutien lent du moteur (forcing, chelem
  possible), et l'ouvreur minimum partait aux contrôles. Le SEF 2024 (p. 53) : après une redemande à la couleur au
  palier de 1, 3M = 11–12 HLD (invitation), 4M = 13–15, Splinter, ou la 4e couleur avec plus. LENT_PAS_AU_PALIER_1 :
  pas de soutien lent quand le partenaire a nommé la majeure au palier de 1 hors ouverture ; la donne : 1♣ – 1♦ –
  1♠ – 4♠. Banc : −24 (0 gagnée, 2 perdues) / +15 (2 / 1), quatre ou cinq séquences sur 20 000 : rare, gardé (le SEF).
- 2026-12-20, 3.4 (l'utilisateur : « start with the competitive decisions »), première partie : le contre punitif de
  leur manche. `punir()` ne contrait qu'avec quatre atouts et deux levées d'atout ; il contre aussi leur manche (ou plus)
  à la couleur, une enchère naturelle (pas une réponse au Blackwood, un contrôle ou un cue-bid), quand nous avons parlé et
  que mes levées rapides hors atout (AR 2, AD 1,5, A 1, RD 1, Rx 0,5 ; dans notre couleur, l'as seul), mes levées d'atout
  et 0,15 levée par point montré par le partenaire font au moins les levées de chute (PUNIR_MANCHE_DEF = 0). Banc contre
  6fd94d1 : marge 1 +176 / +114 (30 séquences) ; 0,5 +390 / +269 ; 0 +506 / +574 (≈ 180, 118 gagnées, 48 perdues) ; −0,5
  +631 / +872 mais 165 et 150 perdues. Gardé à 0 : le double mort défend parfaitement, ce qui flatte le contre. Le
  premier essai contrait aussi les réponses au Blackwood (5♦ « une clé ») : corrigé avant ces chiffres. (Le chap. 2
  des « enchères compétitives », scanné le 19/12, traite du répondant après le contre d'appel, pas de ce contre.)
- 2026-12-20, 3.4, deuxième partie : la défense à la couleur (`sacrifier`). Le seuil SACRIFICE_DEF (la défense du camp,
  en levées, sous ce qu'il faut pour les faire chuter) contre 0eb3b32 (1,5) : 2,5 −35 / −88 ; 2 −41 / −73 ; 1 +46 / +37 ;
  0,5 +93 / +81 ; 0 +180 / +114 (≈ 80 séquences, 51 gagnées, 33 perdues). Une levée de prudence de plus dans la loi
  (SACRIFICE_PRUDENCE = 1) : +21 / −51. Gardé : 0. La note de 3.4 attendait moins de sacrifices (la donne 17 du 20/11) ;
  le banc dit le contraire sur les donnes neuves. Les conditions restent : neuf atouts, jamais vulnérable contre non
  vulnérable, à égalité seulement tous non vulnérables.

## 2026-12-21 — le répondant après leur contre d'appel (SEF 2024 p. 13 et 20–21 ; le livre, chap. 2, I–III)

Les réponses après un contre d'appel avaient leur propre sens dans le SEF, mais le moteur les lisait comme sans le
contre (« 1M | 1M (contre) »). Écrit, sections « 1M (contre) » et « 1T (contre) | 1K (contre) » : sur une majeure,
Splinter et 3SA fitté inchangés, saut en mineure = rencontre (4 atouts, 5 belles cartes, 11+ HLD), 2SA Truscott (4
atouts, 11+ HLD), surcontre 10+ H (pas sur 1♥ avec cinq piques ; aussi trois atouts et 11+ HLD), 3M et 4M barrages
(loi des atouts), 2M 7–10 HLD, couleur au palier de 2 non forcing (cinq belles ou six cartes, 8–10 H), 2♠ à saut
barrage, 1SA 8–10 HL sans fit ni singleton ; sur une mineure, 3SA naturel (12–15, fit, les arrêts), 2SA Truscott (5
atouts, 9–11 H), surcontre 10+ H sans couleur 5e au palier de 1, couleurs au palier de 1 dès 7 HL, 3m barrage avec une
courte, couleur au palier de 2 (six cartes, 7–10 H) non forcing, sauts en majeure barrages, 1SA 8–10 HL. Les suites de
l'ouvreur : sur Truscott, 3M minimum / 4M 14+ HL (3SA 15+ régulier sur une mineure) ; sur la rencontre, 4M 14+ HL ;
sur les barrages, passe (la manche à 18+) ; sur la couleur non forcing, passe, 2U six cartes, 3W fitté 16+.
Exemples du livre (ffb/apres-contre-d-appel-exemples.py) : 17/35 → 30/35 (restent : le 1SA plutôt qu'une majeure 4e
médiocre, le 1♠ à 6 HL, et trois mains où notre HLD compte un ou deux points de moins que le livre). Banc contre 2.6.0 :
**−50 / +44** (276 et 298 séquences), neutre : gardé, c'est le texte du SEF (en novembre, Truscott seul −25 / −13 et le
3M barrage seul −46 / −54).

## 2026-12-21 — le chelem après un contrôle et la manche du partenaire

Sur 2.6.0 (graine 11) : 115 séquences 1M – Splinter ou 3SA fitté, 32 avec 12+ levées, 10 chelems gagnés, 6 chutés.
Souvent l'ouvreur nommait un contrôle, le partenaire concluait à la manche, et l'ouvreur passait avec 19–20 H en face de
13–15 (`chelem()` s'arrêtait dès le premier contrôle). Écrit (`cles_apres_arret`) : sur la manche du partenaire après mon
contrôle, 4SA si chaque couleur est contrôlée chez moi ou montrée par lui et si le camp a SEUIL_CHELEM_FIT points (+ la
marge ARRET_PUIS_CLES). Marge 2 sans la condition des contrôles : +27 / −18 ; 0 : −12 / −57 ; 4 : +0 / +2. Avec tous les
contrôles : marge 0 **+14 / +25** (15 séquences), marge 2 +39 / 0 (3). Gardé : 0 avec tous les contrôles.

## 2026-12-23 — les barrages à sept et huit cartes avant le saut faible

La donne 14 du 22/12 : VX865432 3 R8 R2 disait 2♠ sur 1♣. La règle 4♠ (huit cartes) existait, mais le saut faible
(« 6+ ») passait avant depuis qu'il avait été remonté devant les interventions simples (2026-12-13) ; sur 1♠, 3♥ (« 7+ »)
cachait 4♥. L'ordre seul change, sur les quatre ouvertures : huit cartes, sept, puis six. Banc contre 2.7.0 (graines 11 et
12) : huit et sept cartes **−7 / +87** (92 et 81 séquences), gardé ; huit seulement +66 / −19 (33 et 24). Le livre
(palier de 4 avec huit cartes, de 3 avec sept) va dans le même sens.
À voir : 2♠ avec ♠X76542, tous vulnérables, 6 H (donne 13) : la règle du saut faible ne demande pas une belle couleur.

## 2026-12-28 — les fautes montrées par les cent donnes de référence

Les donnes : systems/sef-2024/reference/ ; le jugement : planning/2026-12-28-donnes-de-reference.md. Une donne sur quatre
(a_part) n'a servi à régler aucune règle. Bancs 2 × 20 000 (graines 11 et 12), chaque essai contre le précédent gardé.
Gardés :
- Blackwood, deux clés manquent et la réponse est 5 dans l'atout : passe (6 auparavant) : **+127 / +143**.
- Le n° 4 après une réponse au palier de 1 (1♣ – 1♠) : les barrages du n° 2 avec sept cartes ; le contre de 12–18 HL
  jamais avec une couleur 7e : **+74 / +96**.
- Contre d'appel sur 1♣ / 1♦ dès 13 HL avec 4-4 en majeures et trois cartes chez eux (SEF p. 67) : +25 / −3.
- placer, l'invitation à 2SA d'une main irrégulière qui ne tient pas une couleur : une couleur à 3 (six cartes ou un fit
  de huit) à la place ; en mineure le partenaire dit 3SA avec l'arrêt et les points (INVITE_SA_TENUE,
  ACCEPTE_MINEURE) : **+675 / +813**.
- placer, 3SA avec une courte découverte et une majeure 6e : 4 en majeure (MANCHE_SA_TENUE) : **+217 / +190**.
- placer, pas d'invitation quand le partenaire a passé sur ma dernière enchère (DEJA_REFUSE) : **+280 / +293**.
- Sur 1♣ / 1♦ – (1♦ / 1♥), la majeure 4e au palier de 1, le contre la dénie (SEF p. 14), avec les suites de l'ouvreur :
  −51 / −183 (−315 / −658 en 2026-12-18 sans elles), puis +9 / −6 et +50 / +8. Gardé : c'est le texte du SEF.
- 1SA avec 15–16 H en 5-4-2-2 (p. 24) : −5 / +75 ; la préférence pour la première couleur (p. 54) : +20 / +24 ; après
  1SA – 2♣ – 2SA, 3♣ / 3♦ transferts (p. 25) : +10 / +10 ; 3SA fitté sur 1♥ pas avec cinq piques (1♠ d'abord). Les
  quatre ensemble : +25 / +109.
Tout contre la version d'avant, sur deux graines neuves (13 et 14), avant le dernier réglage : **+1163 / +1550**.
Essayés et retirés :
- Le réveil après un échange : pas de contre avec 12–14 H après 1SA – 2♦ – 2♥ : −190 / −166 ; le contre « 17+ » avec de vrais
  points et rien dans leurs couleurs : −126 / −161 ; leurs couleurs seulement : −64 / −103.
- Le compte officiel des points de soutien (p. 9 : 2 points au 9e atout, 1 par atout ensuite) : −98 / −518 ; sans notre
  point de coupe : −97 / −582 ; avec les points de longueur : −467 / −854.
- 1♣ avec 5♠-5♣ et cinq perdantes au plus (p. 11) : −4 / −116 ; 2♣ avec 21–22 HL seulement avec neuf levées de jeu :
  −128 / −61 ; 2SA dès 11 HL après 1SA de l'ouvreur (p. 50, 59) : −142 / −203.
- Deux erreurs du moteur (103 donnes sur 40 000, anciennes) : après 1SA – 2♣ / 2♦ / 2♥ … 3♣ / 3♦ – 3SA, le répondant cherchait une
  majeure à choisir qui n'existe pas ; un contre fort quand les adversaires ont nommé les quatre couleurs. Il passait par défaut ; il
  passe maintenant par choix, et la séquence est « complète ».

## 2026-12-29 : ce que la réserve de donnes a montré (planning/2026-12-29-reserve-de-donnes.md)

3 869 donnes de thèmes, le contrat du coach face au par ; les 125 plus grands écarts relus. Bancs 2 × 20 000 (graines 11 et 12).
Gardés, ensemble : **+219 / +460** :
- placer ne passe plus sur une enchère forcing du partenaire (FORCING_TENU, tenir_forcing), sauf s'il
  répond à ma propre question, 4e couleur… (sept donnes de la réserve finissaient à 3SA sans arrêt) : +90 / +197.
- Sur leur manche, après le contre d'appel du partenaire, une couleur au palier de 5 demande six cartes (PALIER_5_SIXIEME) : +81 / +113.
- Mon « pour jouer » à deux, passé puis contré : on reste, pas de 2SA, et le partenaire qui a déjà passé n'invite pas
  (SANS_FUITE_2SA) : +20 / +96.
- Après (1♠) 2♠ ou (1♥) 2♥ bicolore, l'ouvreur soutenu : la règle générale prenait leur couleur pour la nôtre (« non leur couleur »)
  et le cue-bid était passé ; à la place, le fit majeur et les couvrantes, comme sans leur soutien.

## 2026-12-29 : l'enchère de rencontre du partenaire de l'intervenant (SEF 2024 p. 70–71)

Essayée le 2026-12-20 sans les réponses de l'intervenant : −129 / −34. Écrite avec elles (nom « Rencontre en intervention »,
coupée dans le SEF simplifié) : après 1♥, 1♠ ou 2♥ sur 1♠, sans saut, une nouvelle couleur à saut = 7–10 H, quatre atouts,
cinq belles cartes ; 4♣ / 4♦ quand le saut est à ce palier avec une main irrégulière, ou un double saut avec dix cartes dans les deux
couleurs ; que le n° 3 passe, contre ou nomme une couleur. L'intervenant : la manche avec 14+ HLD, ou 13 et quatre cartes dans la longue
du partenaire ; sinon retour à 3 dans sa couleur (à 4 sur 4♣ / 4♦). Bancs 2 × 20 000 (graines 11 et 12), contre b2431a2 :
- premier essai (aussi sur les interventions à saut faible, sans réponse après leur cue-bid) : −69 / 0 ;
- interventions sans saut seulement, réponse après le cue-bid, manche à 15+ HLD : −34 / −12 ;
- manche à 14+ HLD : **−18 / −11** (35 et 20 séquences) : gardé, neutre, c'est le texte du SEF.
Non écrit : la rencontre avec un fit mineur (1♣ – 1♦ – 2♠), la rencontre après un barrage du partenaire, le chelem.

## 2027-01-02 : l'ouverture de 2SA en HL (SEF 2024 p. 35), vue sur une donne d'entraînement

♠A4 ♥A8 ♦RV5 ♣ADVX86 (19 H, 21 HL) ouvrait de 2♣, puis 3♣, et finissait à 6SA avec 29 H. Le SEF ouvre de 2SA les mains
régulières ou semi-régulières de 20–21 HL. Banc ciblé (seulement les donnes où une main sans courte, avec une couleur de cinq ou
six cartes, a 20–23 HL), tirées dans 100 000 donnes (graines 21, 22) et 200 000 (23, 24) :
- **gardé** : 6-3-2-2 avec une mineure sixième, 20–21 HL, avant le 2♣ : **+51 / +142 / +554 / +140** (1 180 séquences) ;
- la même avec chaque doubleton gardé par l'As ou le Roi (idée de l'utilisateur) : +21 / +115 / +242 / +132 (516
  séquences) ; les mains qu'elle écarte gagnent aussi à ouvrir de 2SA ;
- la même avec les quatre couleurs arrêtées : −19 / +111 (graines 21, 22) ;
- aussi les 5-4-2-2 avec une mineure cinquième, et 2♣ puis 2SA avec 22–23 HL : −115 / +230 ;
- aussi les 5-3-3-2 comptées en HL : −68 / +300. Ces deux-là sont incertains : pas écrits.
Une seule règle 2SA, pas deux : le partenaire ne doit pas savoir quelle sorte de main l'ouvreur a. Le SEF simplifié garde la sienne.
