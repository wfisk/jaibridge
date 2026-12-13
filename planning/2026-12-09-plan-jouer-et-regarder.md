# Jouer and Regarder: two modes instead of three (plan written 2026-12-09)

The user, 2026-12-08: « We want one mode where we can play through the hand. And we would like one mode where we can
watch how the experts would play through the hand. »

## Today: three modes (the toggle at the top of Jouer's right sidebar)

- **Jouer** (onglet_jouer, jouer_encheres, jouer_carte): you take one seat, bid against the robots with the coach
  stopping you, then play. ⏮ ‹ ▶ › go back and forward through what you played (jeu["futur"]).
- **Revoir** (onglet_jouer.vue_revoir), only after a deal is played to the end: your game again, four hands open,
  card by card. It shows each player's thinking, the coach's advice on your cards, « Cartes vues : ici, ♠3 a coûté
  une levée », the « Moments clés » list, and the deal's summary at the last card. The « Voir pourquoi » / « Revoir
  la donne » button at the end of Jouer opens it.
- **Démo** (demo.py, demo_quiz.py), for the teacher: four hands open. The auction is the expert's, otherwise the
  coach's, otherwise the robots'. Since 2026-12-08 the lead and play are the expert's when the analysis has them,
  otherwise the robots play live. It also shows each player's reasoning, the double-dummy tricks under each card,
  « et si… » (try another card) and the quiz questions.

Now that Jouer steps back and forward, Revoir mostly repeats Jouer with the hands open.

## What we want

1. **Jouer: play through the hand.** You play your seat, as now, with the four VCR buttons.
   - **During the deal:** nothing changes.
   - **Once the deal is finished:** « Cartes vues » (a switch in the sidebar) opens all four hands. Stepping back
     with ‹ then shows, for the card on the table, what Revoir shows today: the player's thinking, the coach's
     advice on your card, the card that cost a trick, « Moments clés » and, at the end, the summary.
   - « Voir pourquoi » at the end goes to the card that cost the trick, in Jouer, with the hands open.
2. **Regarder: watch the experts play the hand** (today's Démo, renamed if the user agrees).
   - **What it shows:** four hands open, the expert's auction, lead and card play, one step at a time with the
     same VCR (▶ plays on by itself). The sidebar gives the reason for each call and card: the expert's
     `jeu_notes`, otherwise the robot's thinking. With no expert play, the robots play and the sidebar says so
     (« Le jeu des robots »).
   - **What stays here:** the teacher's tools: « et si… », the quiz, the double-dummy tricks under each card.

Revoir goes. Its code (moments clés, faute_de, resume_de, the coach's advice on your cards) moves into Jouer's
finished-deal view rather than being rewritten.

## The expert's play (begun 2026-12-08, uncommitted)

The analysis gains two optional fields per deal: session files only gain fields.

- `jeu`: the recommended play, trick by trick: `[["♥6", "♥2", "♥3", "♥8"], …]`. Each player chooses from what they
  can see (their hand, dummy, the auction, the cards played): never double dummy. It may stop early, for example
  at a claim; then the robots carry on.
- `jeu_notes`: `{"3": "Sud présente la ♠D : …"}`, a short reason for the tricks that matter.

Done:
- **demo.py:** `cartes_du_jeu`, `jeu_recommande` (replays and checks the play), `analyse_recommandee`. Démo leads
  the analysis's card and follows `jeu`.
- **carte.py:** a recommended card shows its trick note.
- **expert.py construire:** checks `jeu` (a card that can't be played is a fault; the first card must be the
  lead). It counts the declarer's tricks and lists each card that loses a trick at double dummy, « à relire :
  était-ce visible à la table ? ». It writes `jeu` / `jeu_notes` to the file.

To do:
1. **The consigne** (commun.py, « Préparer pour l'expert »): ask for `jeu` and `jeu_notes` in the format, with
   rule 3/4's « only what each player sees » applied card by card.
2. **The import** (commun.importer_expert): check `jeu` with `jeu_recommande`; a bad play is refused with the
   deal and the card named.
3. **CLAUDE.md « Writing an expert analysis »** and docs/notes-detaillees.md (demo, expert.py, the format).
4. **Tests:** test_demo (Démo follows `jeu`, then the robots), a test for `jeu_recommande` (wrong card, wrong
   seat, not following suit).

## The order of work

1. Finish the expert's play (the four steps above): it stands on its own, and Démo already uses it.
2. Rename Démo to Regarder in the toggle, the help and the members' changelog, if the user agrees.
   Internal names (demo.py, mode "demo") stay, like the other hidden names.
3. Fold Revoir into Jouer:
   - « Cartes vues » after the end.
   - Revoir's sidebar pieces (moments clés, faute, résumé, the coach's advice), drawn by Jouer for the card shown.
   - The toggle loses Revoir, and a saved `mode_jouer = "revoir"` in etat.json opens Jouer.
4. Help (help/index.html: the Jouer, Revoir and Démo sections), help/nouveautes.html when published, and the
   notes.
5. Check in the app (a test instance on another port) and run every test.

## Questions for the user

1. The name: « Regarder », or keep « Démo »?
2. « Cartes vues » after the deal: open the four hands automatically at the end, or only when you switch it on?
3. Regarder without an expert analysis: let the robots play, as now, or say « pas encore de jeu de l'expert » and
   play nothing?
4. The web app has its own modes (En classe · Jouer · Modifier): should the desktop names follow it, or stay as
   they are?
