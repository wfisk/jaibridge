# La troisième couleur forcing (SEF 2024, p. 61)

Trois séquences seulement : 1♣ – 1♥ – 2♣ – **2♦**, 1♣ – 1♠ – 2♣ – **2♦** et 1♦ – 1♠ – 2♦ – **2♥**. L'ouvreur a répété sa
mineure ; le répondant nomme la couleur juste au-dessus. Cette enchère est artificielle : elle ne dit rien de la
couleur nommée. Elle est forcing pour un tour, sans engager la manche : le répondant peut passer une réponse minimum.
Ce n'est pas la 4e couleur forcing (troisième enchère du répondant après deux couleurs de l'ouvreur). Le SEF 2024 donne
les réponses de l'ouvreur ; « Les 20 conventions essentielles » (FFB 2022, convention 04) détaille l'emploi du répondant.

Les autres troisièmes couleurs restent naturelles : 1♣ – 1♥ – 2♣ – 2♠ et 1♦ – 1♠ – 2♦ – 3♣ (quatre cartes, de la force
pour 3SA), 1♣ – 1♠ – 2♣ – 2♥ (cinq piques et quatre cœurs), 1♦ – 1♥ – 2♦ – 2♠ (semi-naturel).

## Le répondant
- Avec la manche (13+ H) : une majeure cinquième (il cherche trois cartes chez l'ouvreur), ou une couleur non nommée
  sans arrêt. Avec six cartes dans la majeure et la manche, le robot dit 4M directement.
- Avec 11–12 H, seulement faute d'enchère naturelle : ni six cartes à répéter, ni trois cartes dans la mineure de
  l'ouvreur, ni les arrêts pour 2SA.
- La majeure répétée n'est jamais forcing (3M à saut : six belles cartes, invitation) ; une nouvelle couleur à saut au
  palier de 3 est un 5-5 forcing de manche (pas encore joué par les robots).

## L'ouvreur, dans cet ordre
1. Trois cartes dans la majeure : 2M avec 11–13 H, 3M avec 14–16 H (forcing de manche).
2. Les arrêts dans les deux couleurs non nommées naturellement (la 3e couleur compte comme non nommée) : 2SA 11–13,
   3SA 14–16.
3. Quatre cartes dans la 3e couleur : 3♦ avec 14–16 H ; 3♥ (sur 1♦ – 1♠ – 2♦ – 2♥) avec 11–16 H.
4. La mineure répétée à 3 : six cartes, minimum.
5. Sinon la 4e couleur : 2♥ après 1♣ – 1♠ – 2♣ – 2♦ (pas forcing de manche) ; 2♠ ou 3♣ forcing de manche.

## La suite (les robots)
Sur 2M, 2SA ou 3m (minimum) : la manche avec 13+ H (4M avec cinq cartes, sinon 3SA), sinon passe. Sur 3M : 4M. Sur 3SA :
passe. Sur le soutien de la 3e couleur ou la 4e couleur forcing de manche : 3SA (4♥ avec quatre cœurs sur 3♥).

Le moteur : regles.yaml, « 1N - 1M - 2U » et ses suites. Mesuré le 2026-12-07 sur deux lots de 20 000 donnes : +70 et
+43 IMP (87 et 86 séquences). Le SEF simplifié la coupe (`sans:`), comme la 4e couleur forcing.
