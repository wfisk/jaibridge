# The reserve of deals, theme by theme (2026-12-29)

The user's idea (28 December, evening): keep ready-made deals for each theme, 100 then perhaps 1,000, so that slow themes are
possible everywhere; then analyse them all ahead, score them, and find where Claude and the coach disagree.

## How it works
1. `src/banque.py` reads `banque/<theme>.jsonl`, one deal per line, with a fixed `id`. New deals are still searched first; the
   reserve serves when nothing is found (40 s), and first for the four slow themes (Hold-up, Mise en main, Squeeze, Jeu de la
   carte avancé). A deal already given to the teacher does not come back while others are left.
2. `src/outils/remplir_banque.py` fills it (it continues where it stopped). 16 numbers = every dealer and vulnerability; the
   theme's situations in turn; one in six « presque ».
3. `src/outils/analyser_banque.py` runs the coach on each deal. `--scores`: his contract against par, under a second a deal.
   Without it: the full written analysis, 20 to 60 s a deal, kept in `banque/analyses/` with a fingerprint of the rules, and
   redone when the rules change.

## Stages
- [x] 100 deals per theme: 3,886 in under three hours; Squeeze 86 (three minutes a deal, one search in three fails); 36 of them
  readable by the player, 50 only double dummy (`souple`, used last).
- [x] Every deal scored (3,869, no error). See below.
- [ ] The full written analyses (20 to 60 s a deal, one or two nights): after the bidding corrections, or they would have to be redone.
- [ ] Use them: a deal from the reserve opens with its analysis ready.

## What the scores say (night of 28–29 December)
- Par exactly on 2,081 deals of 3,869 (54 %). Themes are chosen for a contract that fits them, so these figures do not measure the
  coach's general level; they show where to look.
- Farthest from par: Entame décisive (−4.6 IMP a deal, normal: the theme wants a contract the right lead beats), Convention 2012
  (−2.8), Hold-up (−2.2), 3e couleur forcing (−1.9).
- Claude read the 125 largest gaps and 45 of the 55 contracts down three or more outside them. Most are no fault: slams that need
  a finesse or a break seen only double dummy, preempts, thin games. Convention 2012 slams make 85 % of the time (55 of 65).

### Faults found
Corrected the same night, each kept because it gains on 2 × 20,000 fresh deals (together **+219 / +460** IMP; a-faire.md):
1. Partner's forcing call passed when no rule fitted (1SA – (2SA) – 3♠): +90 / +197. Deal 979c9ba5.
2. After partner's take-out double and their jump to 4♠, five of a poor four-card suit: +81 / +113. Deals 9fc80657 (−1700), db03b7cf.
3. A weak hand that signs off at 2♠ and is doubled ran to 2SA: +20 / +96. Deals 3a459a03, 8caffa8f, 71490c83.
4. After (1♠) 2♠ showing hearts and a minor, then 3♦, the coach took spades for our suit and played there. Deal c35fa7c8.

The reserve also caught a fault in correction 1 that the bench hid: after a 4e couleur forcing, a minimum answer was no longer passed.

### Left for later (judgement, not bugs)
- 3SA with a suit nobody holds: 53 deals (−2.4 IMP each); after a jump rebid in a minor (9f38eca7), or with a void (bc93ac18).
- A barrage raise to 3 of a major facing an overcall of 17 H, who passes (8f901a88).
- A take-out doubler with a six-card major raises the minor answer (400b7557).

## For the user to decide
- The analyses in the application? About 11 MB for 3,900 deals (3 MB compressed); ten times that for 1,000 per theme. Easier on the
  site's server alone than in every member's download.
- 1,000 per theme: about 35 hours of the Mac for the search, two weeks of nights for the full analyses. Suggested: first see how
  quickly teachers use up 100, and grow only the themes they use.
- Double dummy sees every card: a gap with par points to a deal to read, never to a fault by itself.
