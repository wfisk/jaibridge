# The reference deals: the first 100 (2026-12-28)

100 fresh random deals (seed 20261228), bid by Claude in SEF 2024, blind: one hand at a time, in a shuffled order, the
coach's bids unseen. Then the coach was asked for each call of these auctions, and each difference was settled from the
SEF text. File: `systems/sef-2024/reference/2026-12-28-100-donnes.yaml` (each difference has its `avis`).
Again: `.venv/bin/python -I -X utf8 src/outils/comparer_ffb.py -v systems/sef-2024/reference/2026-12-28-100-donnes.yaml`

## Result
- Same call: 934 of 1,117 (84 %); with the calls where both can be defended: 1,016 (90 %; 89 % on the FFB's own 36 deals).
- The 183 differences: 78 where the SEF text is against the coach, 82 where both are fine, 23 that follow from an earlier one.
- Before that, on 7 deals the text gave the coach right against Claude: deals 30, 46, 62, 68, 78, 91, 97, corrected in the file.
- Limits: Claude was both player and judge. Deals with `a_part: true` (one in four) are never used to choose a rule.

## Done on 2026-12-28 (figures in systems/sef-2024/a-faire.md)
Corrected: points 1, 2 (its general causes), 3, 6, and in 7 the preference and 1SA with 5-4-2-2; in 4, seven-card suits and 4-4 majors.
Tried, lost on the bench, left out, for the user to decide: the official support points (5), 2SA from 11 HL, 2♣ only with
nine tricks at 21–22 HL, 1♣ with 5♠-5♣, fewer balancing doubles (4).

## What to correct, in this order (each one: the bench, 2 × 20 000, and this file)
1. **Two keys missing over 5♠.** After 4SA – 5♠ with spades as trumps, `apres_blackwood` says 6♠ (« 5♠ n'est plus
   possible ») when it only has to pass. Deal 59.
2. **The fallback `placer`** bids 2SA / 3SA (« invitation », « manche ») with no stopper, a singleton in their suit, or
   without the points: 23 calls, the largest group. Deals 5, 24, 32, 60, 83, 87, 90…
3. **The double after 1♣ / 1♦ – (1♦ / 1♥)** with four spades: the SEF says 1♠, the double denies them (p. 14). Deals 11, 32.
4. **Doubles and balancing without the hand**: seven hearts and three diamonds on 1♣ – 1♠, or both their suits on the
   auction 1♦ – 1♥ – 1♠ – 2♥. Deals 7, 21, 46, 92.
5. **Support points** (`regles.hld`): the engine leaves out length points and the 9th trump's two points (p. 9). Deals 47, 64, 94.
   This formula is used everywhere: to try alone.
6. **After 1SA – 2♣ – 2SA**, 3♣ / 3♦ as transfers (p. 25): dropped after the 2026-11-29 scan for +12 / −10, so a neutral bench; the FFB decides.
7. Preference for opener's first suit (p. 54, deals 31, 79); 2SA from 11 HL (p. 50, deals 38, 51); 2♣ with 19 H (p. 11,
   deals 5, 11); 1SA with 5-4-2-2 (p. 24, deal 81; bench −38 / +66).
