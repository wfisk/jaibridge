# The coach's bidding against the FFB's (Université du Bridge), 2026-12-13

Source: the FFB booklet for « Espérance – Hiver 2026 – Séance 1 » (18 deals, the user's scan,
~/Pictures/seance-1.pdf). Only the auctions and our own summary of their principles are written here, never their text.

## 1. The 18 deals side by side

| Deal | FFB | Coach (robots) | Expert (2026-12-13) |
|---|---|---|---|
| 1 | 1♠ X – 3♦ – 3SA E | 1♠ X – 3♦ passe: 3♦ O | = FFB |
| 2 | 2♥ X – 3SA N | = FFB | = FFB |
| 3 | 2♥ 2♠ – 3♠ – 4♠ O | 2♥ 2SA – 3SA O | = FFB |
| 4 | 1♦ – – X – 1♥ – 2SA (pass) S | … 2SA – 3SA S (N accepts with 4 H) | = FFB |
| 5 | 4♠ N (opening) | passe … 1♠ … 2♠ N | = FFB |
| 6 | 1♣ – 2♣ – 3SA E | 1♣ – 1SA – 2SA – 3SA O | 1♣ – 1SA – 3SA O |
| 7 | 2♥ 3SA O | 2♥ X – 2♠ – 3♣ – 4♠ E | 2♥ X – 2♠ – 3SA O |
| 8 | 1♦ – 1♥ – 2♥ X 3♥ 3♠ S | 1♦ – 1♥ – 3♥ E | = coach |
| 9 | 1♦ X 1♥ – 1SA N | 1♦ X XX 2♣ – – 2SA E | 1♦ X XX 2♣ – – 2♦ N |
| 10 | 1♣ 1SA O | = FFB (lead ♣8; FFB ♠5) | = coach |
| 11 | 1♣ 1♥ 1♠ 2♦ 2SA 3SA S (lead ♦X) | = FFB (lead ♦6) | = coach |
| 12 | 2SA 3SA O | = FFB | = FFB |
| 13 | 1♥ 2♦ 2♥ 3♥ **4♥** 4SA 5♦ 6♥ E | … 3♥ **3♠** 4SA 5♦ 6♥ | = coach |
| 14 | 1SA 2♣ **3SA** S | 1SA 2♣ 2SA 3SA S | = coach |
| 15 | 1♣ X – **1SA** – **3♥** – 4♥ O (lead ♠D) | 1♣ X – 1SA – 2♥ – 4♥ O (lead ♣4) | 1♦ and 2♥ |
| 16 | 1♠ 2♣ 3♠ **4♦ 4♥** 6♠ N (cue-bids) | 1♠ 2♣ 3♠ 4SA 5♦ 6♠ N | = coach |
| 17 | 1♦ 1♥ 1SA **2♠** O | 1♦ 1♥ 1SA – 2♦ N | = coach |
| 18 | 2♥ X 4♥ – – X – **4♠** N | 2♥ X 3♥ (all pass) | 2♥ X 4♥ – – X (all pass) |

Same final contract as the FFB: coach 8 of 18 (6 counted: 3SA by the wrong hand), expert 14 of 18.

## 2. Why the coach differs: mostly the descriptive part, not the evaluation

Checked with `expert.py encheres` (the robots' reason for each call):

- **A call with no range, or the wrong one.** Deal 4: the reopener's 2SA after his double is read as « invitation
  à la manche » with no zone; the FFB zones: reopening 1SA 10–13, reopening 2SA 17–19, double then 1SA 14–16, double
  then 2SA 20–21. With the right range, North's evaluation (4 H) would pass. Deal 1: the doubler (19 H) facing a jump
  answer (8–11) « refuse l'invitation ». Deal 3: 2SA over a weak two counted as 16–18 HL with 15 H.
- **A hole.** Deal 18: the second double at game level is « non décrite par le système » (FFB: pass with a flat hand,
  bid a long suit with some values). Deal 5: no 4♠ opening with eight spades (systeme.md has it; the robots don't).
- **A rule the FFB orders differently.** Deal 9: 1♥ (8+, forcing) before the redouble with a 4-card major. Deal 15:
  double then a jump = 20–22. Deal 17: the advancer's 2♠ with six spades.
- **Later rounds (evaluation).** Deal 13: a minimum hand signs off (4♥) rather than cue-bid. Deal 16: cue-bids rather
  than Blackwood when a suit may have two quick losers. Deal 14: with 9 H flat after Landy, 3SA directly.
- **Leads (entames.yaml).** Deal 10: own good five-card suit (♠5) before partner's possibly short 1♣. Deal 11: ♦X from
  ♦X98 (interior sequence). Deal 15: ♠D from ♠DV1053 before partner's 1♣.

## 3. Proposed approach

The engine is already a hybrid: `encherir` looks up regles.yaml by the exact sequence; when no rule matches, the code
(`cote_ouvreur`, `cote_defense`) decides from `Info` (each player's shown range and lengths), then `avant_3sa`,
`chelem`, `punir` and `sacrifier` look again at every call. The switch is not after two rounds but **when the auction
stops being a described sequence**: once a fit is known, or both hands have described themselves, the question
becomes « where and how high », which is evaluation.

1. **A reference set.** Transcribe the FFB booklets' auctions (each séance: 18 deals) into a file in an ignored
   `ffb/` folder, and a tool that runs `encherir` on each deal and lists the differences call by call, with the
   robots' reason. Score: same final contract, same calls. Today: 8 of 18.
2. **An explicit « tableau du camp ».** One function that every later decision reads, and the coach's explanation
   says aloud: partner's range and lengths, my value (H, HL, HLD), fit found or not, the pair's total (min–max), the
   zone (partielle, invitation, manche, chelem), and who decides (the captain). Every call must set a range: a call
   with no zone (deal 4) is a bug the tool reports.
3. **When to switch, and a veto.** Rules while the sequence is described (openings, responses, rebids, conventions,
   first competitive actions); evaluation after that, and the evaluation may overrule a rule that contradicts the
   picture (deal 1: 19 H facing 8–11 can't pass below game). A change is kept only if the reference set improves and
   the 2 × 20 000 bench (banc_encheres) does not lose.

## 4. Decided (2026-12-13)

The FFB decides, the bench guards: an FFB treatment is adopted when the bench finds it only slightly costly, and the
rule's note tells the player that double dummy disagrees. The bench (double dummy, IMP) still catches what a change
breaks elsewhere. Done so far: the reference sets for séances 1 and 2 (36 deals), the tool, the tableau du camp
(diagnostic), three changes (ZONE_DU_TEXTE, INVITE_MINEURE_3SA, the FFB's 4M with ten trumps). Both séances now:
contracts 18/36, calls 290/343. Next: the evaluation veto (deals 1 and 16 of séance 2: the tableau says « manche »,
the rules refuse), then the competitive gaps listed in systems/sef-2024/a-faire.md.
