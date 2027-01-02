# Notes détaillées (l'ancien CLAUDE.md, jusqu'au 2026-11-19)

Every feature's history and the reasons behind each choice, file by file, as CLAUDE.md held them before it was
shortened to a map on 2026-11-19. Read the part about a file before changing it; add new details here, not in CLAUDE.md.
Since 2026-11-19 the app.py functions named below live in src/interface/ (see CLAUDE.md, Layout), and the developer
tools in src/outils/.

Bridge Coach became **Je bridge** in version 2.0 (2026-11-22, the user; jebridge.fr; « Entrain de bridge » dropped), then
**J'ai bridge** in 2.1 (2026-11-29, the user; jaibridge.fr; repo wfisk/jaibridge). The notes below keep the old names
where they tell the history.

## dessin.py: the table's drawing, shared with the website (2026-11-29)
The user: the website must look like the desktop app. The drawing that was plain HTML and CSS moved, unchanged, from
interface/commun.py and interface/table.py into src/dessin.py (no NiceGUI, no page state): CSS_CARTES, JS_SENS,
JS_GLISSE (now a raw string: Python 3.12 warned about `\s`; same text), rouge, nom_html, grille_html, etui (the
thinking player is a parameter, `pense`), tapis_encheres (the page state, the glide of the last card, Stop and Alert,
computed by table.tapis_encheres and passed in), dos_html, serrer, largeur_main, the card measures, and contenu_boite
(which call cards the box shows; jouer_encheres.boite_encheres draws them). Checked by recording the HTML of 25 drawings
before and after: identical. For the website only (HTML without NiceGUI clicks): CSS_NICEGUI (the few NiceGUI/Tailwind
layout classes the CSS assumes), mains_cartes, carte_html, main_html (table.eventail without clicks), boite_html,
places_depuis, table_html (table.table without a dummy laid out). A change to table.eventail, table.table or
boite_encheres's markup must be made in dessin.py's copies too. The user's next wish: the mini cards' rank and suit in
26 px (20 before), still top left within the 33 px left visible: done in CSS_CARTES, so the desktop changes too.
Stop and Alert on the website (same day): dessin.boite_html draws the box's second row (STOP, ALERT, `pose` when put
down) when given stop / alerte; jouer.saut (does a call skip a level) moved out of jouer_encheres.saut, which now calls
it. The website follows jeu_annonce's rules: the Alert first on partner's conventional call (nothing is bid until then),
« Prendre » the coach's call puts down his Stop and Alert, and a note for a jump without Stop, a Stop without a jump, or
a needless Alert.
The website's table (same day, comparing with BBO): dessin.tapis_encheres(avec_etui=False) leaves the board off the table;
the website draws it (dessin.etui) at the top of its right bar with the deal number, and shrinks its table (web CSS only).
Side hands overlapping (same day, the user): when the four hands are shown (.zone-table.ouverte), the side hands' suit
rows overlap from top to bottom, each showing --vu-rangee (66 px) of the card, in CSS_CARTES, so the desktop's Revoir,
Cartes vues and card play do it too; the height saved goes to bigger cards.
Then (same day) each shown hand sits on a light panel (.zone-table.ouverte .emplacement), and in Jouer, once the auction
is over with nothing to play (montrer), the bidding cards leave the table (the grid keeps them) and table(sans_cartons)
shrinks it to five cards a side. Démo and Revoir keep their bidding cards: the auction is what they teach.
A light shadow under every playing card (.carte, both apps). For the website: nom_html(bande=(vulnérable, donneur)) and
table_html(bandes=True) write the seats like the board's bands (white on red or green, the dealer « NORD · DONNEUR » in
colour on white), since the website's board leaves the table at the student's first call (the user, 2026-11-29).
Then the desktop too: table.table writes every seat as a band (Jouer, Démo, Revoir, card play), and in Jouer the board
leaves the table at your first call (table.tapis_encheres, avec_etui); Démo and Revoir keep it.
The table's proportions (2026-11-30, the user chose « C » on a comparison page): the table is five card heights a side
(--table-cote: 5 × --carte-h, 412 px), square during the auction, the same size from the start to the finished deal
(the « sans-cartons » shrinking is gone), and each row of bidding cards is centred in front of its player
(tapis_encheres centrer=True), on both apps. The dealer's seat label says just « Donneur ».
Height decides the cards' size (2026-12-28, the user, desktop only): the top player's name sits astride the
table's edge (table.nom_bord, CSS `.nom-bord` in commun.CSS_BARRE_JOUER) and yours goes under your hand, in the same place for the
auction and the play (tried on the edge first; the user prefers the hand higher up); the table is 74 px taller than square during
the play (100 before and on the website; room for a seven-card suit in dummy); the
table runs down to 32 px from the bottom of the window (twice the right bar's margin): cards 79 px wide instead of 66 on a
1834 × 1003 window. The dummy's suits are laid one at a time, as on the website (table.mort_pose, 1.7 s; the next card waits, reste_pose). Dummy's suits
(dessin.ordre_mort, both apps): trumps on the left, clubs at no trump, then black and red alternating, majors first: ♠♥♣♦, ♥♠♦♣, ♦♠♥♣, ♣♥♠♦. A hand in a row stays centred
as its cards go (.eventail, on trial; to the left since 2026-11-13). The dealer there keeps
their name, « EST (D) » (nom_html `lettre`); the website keeps « Donneur » and its names outside (table_html). The right
bar is `--panneau`: 300 px on a small window, up to 352 (256 + 96). Revoir's bar, from the top: buttons with the stop flag at
their end (discreet: for preparing, not in the way in class), the question on a stop, the bidding table, « Les quatre mains ».
Then (same day, the user: what reads best on screen rather than the real table) the bidding cards of the top and bottom
rows are upright for the viewer and run left to right (tapis_encheres droites=True, frames .cadre.droit: the index on
the left, PASS/X/XX written across); the side players' cards stay turned a quarter turn, as the user asked. Tried and
not kept: the side cards upright, stacked down the side.
The table is billiard-green felt (2026-11-30, the user: « so that it looks more like a card table »): palette base
« feutre » #13694a (feutre-700, role --bc-table), bluer and darker than the clubs' green so PASS and the non-vulnerable
bands stand out; PASS, X and XX cards get a white edge and a shadow; the faded board during card play is drawn in felt
shades (ETUI_PALE). The off-white background stays.
A bidding card on the table can carry its meaning (tapis_encheres sens={rang: texte}, data-sens): JS_CARTONS shows it in an
upright bubble on hover, or on a tap (2026-11-30, the website, whose bar no longer shows the auction grid during the
auction). The desktop does not pass it yet: its grid stays in the bar.
For the website's card play (2026-11-30): carte_html(attrs) and main_html(jouables, attrs) draw clickable cards (the
playable ones « jouable », the others « terne »); the desktop's drawing is unchanged (None by default).
The suit under a card's rank is a little smaller than the rank: .enseigne at 87.5 %, Bootstrap's « small » (2026-11-30,
the user chose it over 75 %, a real card's ratio, for older eyes); every card drawing wraps its suit in span.enseigne.
The light panels behind the four shown hands (2026-11-29) were removed the next day (the user asked why they were
there): the space between the hands, their overlap and the cards' shadows group them well enough, and the look stays plain.
Spacing by meaning (the user, 2026-11-30, as with Bootstrap 1/2/3): --sp-1 the same thing, --sp-2 two linked things,
--sp-3 two distinct things. A seat label and its hand are linked: --sp-2 (gap-2 on the desktop and in CSS_NICEGUI).
The dummy laid out on the table for the website (2026-11-30): dessin.mort_html (table.mort_etale in HTML: columns per suit,
trumps on dummy's right, highest card nearest the dummy; rows on a side) and table_html(sur_table, mort): the table 2:3 tall
with the dummy at the top, 3:2 wide with it on a side. grandir / poser: when the dummy goes down, the table grows to its
play shape and the dummy's suits are laid one at a time (CSS animations tapis-grandit-*, pose-mort).

The table's scale when the CSS gets it wrong (2026-12-06): the user's son, Safari 26.6 on a Mac (window 1376 × 714),
saw the table and cards at half size, the window half empty; Safari 27.2 and Chrome compute --echelle right (a test page:
0.857 expected, 0.857 found). The likely cause is WebKit's container-unit regression in Safari 26 (bugs.webkit.org 300089,
« Container queries length unit wrong values », fixed later), not confirmed on 26.6 itself. dessin.JS_ECHELLE (loaded by
fenetre.py and the website's moteur.css_table) measures .zone-table and .ajuste and sets --echelle inline only when the
CSS value is more than 2 % off (floor 0.45, 0.3 for a sideways phone on .page-jeu; ceiling 2.4); a MutationObserver,
a ResizeObserver and resize keep it current. Checked by forcing --echelle: .45 in Chrome (corrected to 0.8808, CSS 0.8814).
The user's feeling: the tan(atan2(100cqw, …)) trick is too clever; a later, cleaner fix would size the table in a unit
that follows the space (font-size from min(cqw, cqh) lengths, card sizes in em), no length-to-number cast.

## 1SA and 2SA responses from the book (2026-11-29)
The user scanned nine book pages (responses to 1SA and 2SA, including the « Convention 2012 »); the scan is in
systems/sef-2024/ffb/ (ignored). Everything written is in systems/sef-2024/regles.yaml, each change benched alone
(a-faire.md, last section, +285 and +409 IMP in all). The user's choices: the bench decides (a neutral convention is
kept, a losing point threshold is not); Convention 2012 and the 2SA « rectification fittée » are played by default and
can be cut by `sans:`; SEF simplifié cuts them, the strong minor texas, the misère dorée and the other additions
(`nom: Développements SA`), so its printable summary stays true. Since 2026-12-17 SEF simplifié also cuts the SEF's weak 1M – 4M
(5+ trumps, a short suit, under 11 H): 4M is only 13–16, as the site's year-1 lessons teach (bench +23 / +20). New convention page: systems/conventions/convention-2012.md
(systeme_vue.CONVENTIONS). Pitfall met twice: in a sequence like 1SA – 2♣ – 2♦ – 2♥, W (the responder's suit) is the
Stayman's clubs, and after a minor texas it may be the relay suit: write the suit itself (4C, 5T), not 4W / 5W.

## The 2.1 rename (J'ai bridge)

- **Same pattern as 2.0**, one more former name. `identite.NOM = "J'ai bridge"` (one capital, straight apostrophe, like
  the rest of the help), `ANCIENS_NOMS = ("Je bridge", "Bridge Coach")` (replaces ANCIEN_NOM; newest first),
  `ARCHIVES = ("jaibridge", "jebridge", "bridge-coach")`, DEPOT `wfisk/jaibridge`, SITE `https://jaibridge.fr`. Every
  file name and address is lowercase `jaibridge`. Hidden names unchanged (bridge-coach.ini, the « Bridge Coach »
  settings folders, bridge-coach.sh / .bat, BRIDGE_COACH_*, the pkg identifier, the Inno AppId).
- **Release files three times.** The 2.0.x maj.py installed on members' computers runs the update to 2.1: it looks
  only for `jebridge-X.Y.zip` at wfisk/jebridge (GitHub redirects every former name of a renamed repo, as long as no new
  repo takes it: never create a repo named jebridge or bridge-coach). So the workflow publishes jaibridge-X.Y.zip,
  jaibridge-setup.exe, jaibridge.pkg, copies under jebridge-* (2.0.1), Je-bridge-* (2.0.0) and Bridge-Coach-* /
  bridge-coach-X.Y.zip (1.x): eleven files and SHA256SUMS. From 2026-12-14, nine: no more Je-bridge-Setup.exe /
  Je-bridge.pkg (the user: the 2.0.0 names, no longer downloaded: 0 for 2.3.0), and the release notes start with « Pour
  installer : jaibridge-setup.exe ou jaibridge.pkg », the other files being for older versions. maj.archive_verifiee and both installers take the first of
  jaibridge-, jebridge-, bridge-coach-. The windows and mac jobs now also update 2.0.1 (from its Release) with the
  jebridge- zip through 2.0.1's own maj.poser, as they did for 1.19.
  **From 2026-12-29 (the user), only the jaibridge names**: jaibridge-X.Y.zip, jaibridge-setup.exe, jaibridge.pkg and
  SHA256SUMS. The 1.x (from 1.4) and 2.0.x updaters, not finding their name, take the tag's archive, without a checksum
  (tried with 1.19's and 2.0.1's own maj.py). What stops working: `releases/latest/download/` links to the old installer
  names, and installers downloaded before 2.1, which refuse a release without their zip. The update tries from 1.19 and
  2.0.1 stay, with the jaibridge- zip.
- **Shortcuts.** raccourcis.windows renames « Je bridge.lnk » and « Bridge Coach.lnk » (when both exist, the one renamed
  first wins and the other is removed), and the « Applications » entry when its name is a former one. raccourcis.mac
  runs `raccourci-mac.sh --remplacer` when either old app exists; the script loops over both former names (Dock tile,
  Desktop link, the app once it isn't running). The apostrophe: in the shell the name is always in double quotes, and
  the Dock's Python gets the names from the environment, not inside its single-quoted program; the Dock URL is
  `J'ai%20bridge.app` (an apostrophe needs no percent-encoding). Inno Pascal strings double it (`J''ai`), as does
  installer.bat's PowerShell `Description`. New Windows installs go to `Programs\J'ai bridge`; the CI install test
  uses that path, so a quoting problem shows there. The pkg's postinstall removes both old apps and Desktop links.
- **Data folder.** New installs `~/Documents/jaibridge-fichiers`; rapport.DEFAUT_DONNEES keeps `bridge-coach-files` or
  `jebridge-fichiers` when one exists.
- tests/test_identite.py now also flags « Je bridge » and « jebridge » in what members see, except where a line names
  the former names.

## The 2.0 rename (Je bridge)

- **What changed, what didn't.** Only what members see changed: the window, the help, « Quoi de neuf », the PDFs, dialogs,
  the installers' file names, shortcuts, the Mac app, the Windows « Applications » entry, README and LICENSE (« Je bridge
  (anciennement Bridge Coach) »). The name sits in `src/identite.py` (NOM, ANCIEN_NOM, DEPOT `wfisk/jebridge`, SITE); it
  isn't called `marque` because « marque » already means MP / IMP in this code. Where « de Je bridge » read badly,
  sentences were rephrased: the convention card's « Revenir à Bridge Coach » is « Revenir au système des robots ».
- **Hidden names kept**, so updates, settings and files keep working: bridge-coach.ini, `~/Library/Application
  Support/Bridge Coach` (on the Mac the program itself lives inside it, `programme/`, so moving it would move the running
  program), `%APPDATA%\Bridge Coach`, an existing `%LOCALAPPDATA%\Programs\Bridge Coach` (the same Inno AppId keeps it;
  new installs go to `Programs\Je bridge`), bridge-coach.sh / .bat (the 1.x updater reopens bridge-coach.bat),
  `BRIDGE_COACH_*` variables, `"format": "bridge-coach"`, the pkg identifier fr.bridgecoach.installateur.
- **Why every release file comes twice.** The 1.x maj.py installed on members' computers runs the update to 2.0, not the
  new code: it looks for `bridge-coach-X.Y.zip` at wfisk/bridge-coach (GitHub redirects the renamed repo). Installers
  already downloaded look for `bridge-coach-*.zip` too, and links already sent point at Bridge-Coach-Setup.exe /
  Bridge-Coach.pkg. So the workflow publishes jebridge-X.Y.zip, jebridge-setup.exe, jebridge.pkg and the same three under
  the old names, plus Je-bridge-Setup.exe / Je-bridge.pkg (the installers' names in 2.0.0 only; from 2.0.1 every file
  name is lowercase `jebridge`, like the domain, the repo and the zip, the user's choice on 2026-11-22): nine files with
  SHA256SUMS. The new maj.py and installers prefer jebridge-*, else bridge-coach-*.
  The workflow's windows and mac jobs install 1.19 and update it with the new zip through 1.19's own maj.poser
  (installer/essai-mise-a-jour.py): exactly what members' computers do, minus the download.
- **Shortcuts** (`src/raccourcis.py`, at each launch in a thread, nothing when it's a Git folder or a test instance):
  Windows renames « Bridge Coach.lnk » in the Start menu and on the Desktop (OneDrive Desktop too), copies the new
  icone.ico into `.installeur\` (updates never touch it), and renames the « Applications » entry (HKCU Uninstall key of
  the AppId). Mac runs `raccourci-mac.sh --remplacer`: creates « Je bridge.app » unless it exists (it may be the one
  running), swaps the Dock tile in place (defaults export / import through the program's Python, `book` dropped so the
  Dock resolves the new URL), removes the old Desktop link, and removes « Bridge Coach.app » once it isn't running (it
  launched the first 2.0 session, so it goes at the next launch). Idempotent: no flag in etat.json. maj.rouvrir opens
  whichever app exists (maj.application_mac). A reinstall with the new installers removes the old shortcuts too
  (Inno [InstallDelete], the pkg's postinstall).
- **`.jb.json`** (the user, 2026-11-21). rapport.BC is `.jb.json`, ANCIEN_BC `.bc.json`. rapport.migrer renames every
  `.bc.json` in seances/ (versions/, brouillon) and the corbeille at each launch unless the new name is taken
  (renommer_extension), like the old `-donnes.json` → `.bc.json` step. « Annuler la mise à jour » back to a 1.x renames
  them back first (onglet_fichier.annuler_maj), so 1.19 finds its sessions; if the undo fails, 2.0 renames them forward
  again at launch. A `.bc.json` opened from elsewhere (another member) is read as before; nom_seance strips both. This
  replaced the plan's « read both everywhere, never rename »: one extension in the ~40 places that build names was safer.
  `.gitignore` now lists both extensions (the files live outside the repo; this guards a copy dropped into it).
- **Data folder.** New installs use `~/Documents/jebridge-fichiers` (bridge-coach.exemple.ini). rapport.DEFAUT_DONNEES
  gives the same folder when the ini doesn't exist yet (the very first launch reads the setting before copying the ini),
  or `bridge-coach-files` if that folder already exists, so the first and later launches agree.
- **The icon** (chosen with the user over many drafts on 2026-11-21): two cards held in the hand, J♥ behind and B♠ in
  front, turned ±12° around the point where they're held (near their bottom-left corners, so they overlap with no V
  gap: the J card shows only its left edge and its index), 2:3 cards as on the table (palette.py), indices with equal
  left and top margins, only the top of the cards showing (they run off the bottom and the B off the right), on
  billiard green #0a6b3d, a shadow under the J card only (the B's was dropped: too much white). Capitals J and B: they
  are card indices, while the name is written « Je bridge ». At 16, 24 and 32 px the letters-only drawing
  (icone-petite.svg). `src/outils/icones.py` renders both SVGs with Quick Look (qlmanage fills the background white, so
  the rounded corners are cut back with a Pillow mask) into icone.ico (16–256), icone.icns (in Apple's 824/1024 margin,
  via iconutil), icone.png (the window's favicon) and help/images/icone.png (the help title).

## Background

- `.bws` files come from Bridgemate Control Software, used to score duplicate
  bridge sessions. They are Microsoft Access (Jet) databases holding tables such
  as sections, tables, rounds, player numbers and received scores.
- The code comes from an earlier session. Build on it rather than rewriting it
  from scratch.

## Layout

    rapport.sh          the one command: ./rapport.sh [file.bws] [--sans-analyse] [--avec-noms]
                        without a file it lists the .bws in the Bridgemate folder set in bridge-coach.ini
                        (template bridge-coach.exemple.ini), newest first, ten at
                        a time; Enter picks the latest. It builds -analyse (the record of play, -archive, was dropped on
                        2026-11-09: the analysis holds the tables and results). -analyse is the program's analysis with the coach's
                        advice or, with a written analysis (and without --sans-analyse, the Rapports tab's « Inclure l'avis
                        de l'expert », etat avec_expert), Claude's analysis with the coach before the expert's advice; with a
                        written analysis also -comparaison (program and expert compared; -diff before 2026-11-09). One report since 1.4: building it removes
                        that session's old -standard, -expert and -archive PDFs, and the app lists an old -expert/-standard as the
                        session's analysis until then (rapports_de). Sorted alphabetically: analyse, comparaison
    bridge-coach.sh      opens the application (src/app.py): one window, one tab per job
    raccourci-mac.sh    creates /Applications/Bridge Coach.app and its Desktop link (a stay-open
                        AppleScript applet: a shell script in an .app is refused access to Documents, without
                        a prompt). The window's Python process leaves the Dock (src/app.py); clicking the icon
                        calls /devant to bring the window forward; the applet quits when the program ends
    installer.bat, bridge-coach.bat   the same two steps on Windows (not tried on a real PC yet). installer.bat looks for
                        Python 3.12 (then 3.13…3.9) through the py launcher, offers winget, and rebuilds a .venv made
                        with another version: endplay has no wheel for 3.14. It then makes the Desktop shortcut (cmd /c bridge-coach.bat,
                        minimised, src/icone.ico: a shortcut to a .bat cannot be pinned) and, if asked, a Start menu one to pin to the
                        taskbar by hand (Windows allows no scripted pinning). installer.sh offers raccourci-mac.sh, which offers the Dock
                        (--dock: no question; never twice). Python runs with
                        -X utf8 everywhere: Windows does not default to UTF-8, and -I ignores PYTHONUTF8
    bridge-coach.exemple.ini template of the user's bridge-coach.ini, copied on the first run
    VERSION, publier.sh  the published version; ./publier.sh 1.4 "note" runs the tests, writes VERSION, tags v1.4 and pushes.
                        Members are offered only vX.Y tags, never work in progress on main. The tag starts
                        .github/workflows/installateurs.yml (GitHub Actions): git archive -> bridge-coach-X.Y.zip, then
                        Bridge-Coach-Setup.exe (Inno Setup, windows-latest) and Bridge-Coach.pkg (pkgbuild/productbuild,
                        macos-latest), each tried by a full install into a throwaway folder, then the GitHub Release with
                        SHA256SUMS and a build-provenance attestation, notes from installer/notes-de-version.md and the tag
                        message. On main, when installer/ or requirements.txt change: the same tries, nothing published.
                        Installers are never in git (.gitignore: dist/, *.exe, *.pkg, *.dmg)
    installer/          the installers' sources. They hold no program code: each fetches the latest Release, checks
                        bridge-coach-X.Y.zip against its SHA256SUMS, then the standalone Python named in the zip's
                        installer/python.txt (python-build-standalone 3.12, sha256 per platform: changing Python needs no new
                        installer), then pip --require-hashes. windows/: bridge-coach.iss (no admin, %LOCALAPPDATA%\Programs\
                        Bridge Coach, uninstaller in .installeur/, Start menu + Desktop shortcuts) runs installer.ps1 from
                        PrepareToInstall (a failure stops before any shortcut; log %TEMP%\bridge-coach-installation.txt);
                        installer.ps1 is UTF-8 with BOM and CRLF (Windows PowerShell 5.1). mac/: a payload-free .pkg whose
                        postinstall (root) runs scripts/installer-mac.sh as the console user into ~/Library/Application
                        Support/Bridge Coach/programme (log ~/Library/Logs/Bridge Coach), then raccourci-mac.sh as root
                        (app chowned to the user). Both scripts take a local zip + SHA256SUMS for tests. Windows Setup.exe works on a
                        real PC (the user's work laptop, 2026-11-09); a club member is trying it; the Mac .pkg only on this Mac
    src/                Python code
      app.py            the NiceGUI application: one bar across the top (ui.header: the tabs, Aide; not the native bar: the window process leaves
                        the Dock, so macOS would show none). The first tab, Fichier, has a sidebar of pages like Rapports and Réglages
                        (PAGES["Fichier"], panneau_fichier; it opens on Ouvrir une séance; no more drop-down menu or dialogs, 2026-11-10):
                        Nouveau (the creation page; looking at it no longer closes the open session; three ways chosen by cards at its top,
                        saved in etat.json "page"."nouveau": Importer un tournoi Bridgemate (.bws of the Bridgemate folder, listed by readable title, app.titre_bws, 2026-11-17, or any .bws / FFB
                        feuille de route .pdf), Importer un fichier PBN, Créer des donnes d'entraînement (themes or empty); the page says the .bws/.pbn is only read and the session is one .bc.json; the first two are the old
                        Importer page, merged in on 2026-11-11: rapport.py --importer, the .bc.json only, then it opens; .bws already
                        imported are marked; the Donnes tab offers a new .bws not yet imported; picking a file first shows a form (preparer_import,
                        formulaire_import: fichiers.proposer's title and date-first file name, editable, the name following the title until typed;
                        a file already imported is recognised by source.fichier and re-imported under its own name; then lancer_import --nom= --titre=;
                        2026-11-12)), Ouvrir une séance (the .bc.json by session date, shown by title with date, source and file name),
                        Ouvrir lists every session grouped by session month, a list like Windows Explorer's Details view (2026-11-17, the user): one column header on top, a click sorts (tri_o; a second click reverses, ▲▼), sorted by date the rows are grouped by month under Explorer-style group titles « Novembre 2026 (8) » with a rule, a click folds (fermes_o); columns icon (ICONE_SOURCE) | Nom (titre_court: the title without the date or table count; an old Bridgemate-named file shows fichiers.titre_propose) | Date | Type | Donnes | Partenaire | Résultat (% and rank, resume_seance, « Vous êtes » else « Votre nom ») | bin on hover; 14 px rows, 13 px header, pale blue under the mouse, the open one blue as selected; no hover preview, no Expert badge: the user found them noise), the Brouillon pinned as the first row, a search box above (title, date, file name) (ui.expansion; the open session's month unfolded, a year
                        heading when several years) and, folded at the bottom, the Corbeille with « Remettre » (fichiers.dans_la_corbeille,
                        remettre); each session row ends with a grey bin (« Mettre à la corbeille… », the same confirm as Infos, any
                        session: a_jeter, mettre_a_la_corbeille); the Corbeille shows its size and « Vider la corbeille… », which sends
                        each trashed session folder to the computer's own Trash (fichiers.vider_corbeille, vers_corbeille_systeme:
                        NSFileManager.trashItemAtURL through pyobjc on Mac, SHFileOperationW with FOF_ALLOWUNDO on Windows; nothing is
                        ever deleted for good, and a refusal leaves the rest in place; the user, 2026-11-16: no automatic emptying); Infos (page_infos: title editable, file / source / session / work done / history from the "fichier" block; Renommer,
                        Dupliquer…, Montrer dans le dossier, Mettre à la corbeille… with a confirm dialog; an older file without title or
                        date-first name gets « Utiliser ces propositions », fichiers.proposer_pour / adopter), Exporter… (exporter.py: PBN, CSV
                        or Excel, written beside the .bc.json, the session unchanged; « Avec les noms complets » off by default) and Ouvrir le dossier de travail; the open session is remembered in etat.json beside
                        bridge-coach.ini (retenir, seance_active) and named in the window title (titre_fenetre). The page open is saved too (etat.json "page": tab, sidebar entry, Standard | Expert, help section, Rapports and Réglages pages; retenir_page on every change) and reopened at start (PAGE). Fichier, Nouveau, Créer des donnes d'entraînement: "Créer une séance vide" (edited in the Donnes tab with the deal editor, editeur_donne),
                        then the theme drawing (a − / + count per kind of hand, 36 at most); either new file opens in the Donnes tab. Donnes › Séance is the séance seen as bridge, not as a file (page_seance, 2026-11-17): title, date, tables, deals; « Vous avec … : 45,8 %, 3e sur 4 paires Nord-Sud »; Votre parcours; the pairs' ranking per direction, yours in yellow (classement_paires: by % in match-points; in IMP since 2026-11-22, « Classement en IMP », total and per deal, ranked per deal as classement.resultats_paires, so a relay pair is not penalised; before, it showed the % whatever the scoring); the scoring toggle, which redraws the page. Fichier › Infos shows the séance and the work done first, then the file actions; file name, folder, origin, versions and history are folded in « Détails du fichier ». Tabs: Donnes (opens on it) views the open
                        .bc.json with a sidebar (ui.left_drawer, light warm grey GRIS_BARRE like Claude's sidebar, the chosen entry a rounded darker pill, full height, Donnes tab only: Séance (alerts at its foot), Joueurs, a divider, one entry per deal (every tab has two entries then a divider, so Donne 1 stays in place): hands, each table's auction (encheres_html),
                        table results; vue_seance, page_donne…), view only so far. A deal page in Donnes, Analyse and Jouer opens with the same heading at the same place (titre_donne, 2026-11-17: « Donne 1 » bold, « Donneur : Nord · Vulnérabilité : personne », the theme; centred, at the top: the Donnes and Analyse panels have no top padding like Jouer's, the Bridgemate « Nouveau tournoi » banner shows on the Séance page only, and the empty import lines are hidden) and has the same right sidebar (panneau_droit: fixed, LARGEUR_PANNEAU, a small board case and par, no longer the deal's name or theme; Analyse adds the Standard | Expert toggle, the recommended contract, the lead and the double-dummy table (dm_html); Donnes the « Modifier la donne » button); Analyse: sidebar Analyse standard (status, date, "Lancer
                        l'analyse": rapport.py --analyse-seule, the analysis only, no PDF; the run block stays visible while it runs), Analyse expert
                        (status, date, and the steps to get it from Claude on the web: preparer_pour_claude writes ONE file,
                        <working folder>/pour-claude/<name>/seance-du-AAAA-MM-JJ.ai.json: "consigne" (CONSIGNE, the rules for
                        the expert analysis, in French), "seance" (seance_pour_claude: no analyses, no source, no title, players
                        by initials only: full names, club and original file name never leave the computer), "analyse_standard",
                        "exemple_analyse", "documents" (the system files; since 2026-11-21 also regles.yaml, so the web expert
                        reads each call's meaning in our system, and docs/bridge-analysis/lecons-expert.md, the pitfalls the
                        user caught, which the consigne says to read first: the user saw expert analyses vary, and the web
                        expert had neither; 2026-11-22, after a member's comment: rule 1 adds « Décision compétitive : » in
                        notes wherever both sides bid, rule 3 lets the defence use each defender's hand, dummy and the cards
                        played, beyond the leader's hand at the lead; build_pdf.paragraphes opens a paragraph for it too);
                        Claude returns seance-du-…-expert.json; importer_expert
                        checks it (four-column grids; each lead from the declarer's left, a card of that hand: rapport.entame_valide)
                        and merges it deal by deal into the .bc.json (the file before goes to versions/); "Aller aux rapports"
                        switches to the Rapports tab), then each deal's analysis laid out like its PDF page (page_analyse, 2026-11-17, the user: « should look more like the report »: titre_donne, diagramme_html with the lead legend beside South and the lead marks of build_pdf.marques_entame, Résultats à la table open with your rank line and the recommended row (tableau_resultats, shared with Donnes), Enchères aux tables open, identical auctions as one grid « Tables 1, 2, 3, 4 » (encheres_groupe_html), the recommended auction beside its notes, Plan de jeu and Entame et défense on the PDF's pale band (BANDE_HTML), side by side when only the coach speaks, one under the other with coach left and expert right when the expert comments (avec_avis_html, colonne_avis_html: title line with the cap or ✦, short paragraphs from build_pdf.paragraphes, first line indented), comment, cartes vues), the Expert's when it exists (toggle
                        Standard | Expert, Expert by default; page_analyse, lire_analyses); Rapports: « Vous êtes », then light options, one checkbox per thing
                        added, no help lines (the user, 2026-11-13: radios for two choices were too heavy; options_rapports, case):
                        Les donnes (« Seulement les donnes à revoir » / « Choisir les donnes », one unticks the other, choix_r per open
                        session, deal-number buttons; « Dans l'ordre où vous les avez jouées », etat ordre_joue), L'analyse (one box,
                        « Sans l'analyse du coach ni de l'expert » = facts only; unticked, the fullest analysis there is: the expert's,
                        else the coach's; etat rapport_niveau faits, anything else read as expert, niveau_rapport; the user, 2026-11-13),
                        Pages en plus (PAGES_EN_PLUS in the report's order: joueurs, champ, parcours, synthèse, then the separate
                        comparaison; etat rapport_pages); a box
                        that does not apply is greyed, unticked, the reason beside it; without « Vous êtes »: à revoir, ordre joué,
                        Vous face au champ, Votre parcours;
                        "Créer les rapports" (rapport.py --rapports + args_rapports: --niveau= --pages= --a-revoir / --donnes=; the PDFs
                        from the saved analyses; T.genre says which tab shows the progress), then the session's PDFs as an Explorer-style list (Rapport, Contenu, Créé le; a click opens it; 2026-11-17); Réglages.
                        Rapports and Réglages have a left sidebar of pages too (PAGES, vue_page, voir_page, pages_ui shown or hidden):
                        Créer les rapports | Rapports de la séance; Taille du texte | Votre nom | Dossiers | Sauvegarder mes séances
                        (fichiers.sauvegarder: one .zip of seances/ without versions/ or .bws, plus documents/; the window asks where,
                        ~/Documents by default; browser mode writes <working folder>/sauvegardes/; etat.json sauvegarde_le) | Mise à jour
                        du programme | Un problème, une idée ? (GITHUB: Issues to report a problem, Discussions for ideas and questions,
                        both enabled on wfisk/bridge-coach; shows derniere-erreur.txt with its date and « Montrer le fichier » to attach it;
                        warns never to post a .bc.json: full names, and GitHub is public). The help's same topic gives the addresses as
                        plain text (a link would open GitHub inside the app window).
                        Finished reports open the Rapports de la séance page. The left sidebar is LARGEUR_BARRE wide. Headings (2026-11-17): page titles and the deal title 22 px (.titre-page, --fs-grand), section titles 18 (titre_section), text 16. Jouer (between Donnes and Analyse; Contrôle was removed): the player
                        bids one seat, the engine the three others (vue_jouer, boite_encheres; logic in jouer.py), then the
                        contract against Expert and Standard. Layout: the table on the left, a warm-neutral rounded square of fixed design size (COTE_TABLE 440px); the table, the four hands and the cards form one block of FIXED design size that CSS alone scales to fill the space left by the window, down to 0.45 or up to 2.4 (2026-11-16, the user: layout by CSS, no script measuring; the old JS_AJUSTE measured the cards, so the table shook and slid at the end of a deal). .zone-table is a size container filling the column (div:has(> .zone-table): 100dvh / --zoom − 109 px of page chrome); .cadre-table's --W × --H come from tokens, never from the cards: --W = the wide mat + two sides (--cotes: 2 card widths in Jouer, 4 with side hands open: table(ouvert=), .zone-table.ouverte, Démo, Revoir, Jouer's shown hands) + gaps, --H = the tall mat + 2 card heights + gaps; --echelle (@property <number>) = clamp(.45, min(tan(atan2(100cqw, --W)), tan(atan2(100cqh, --H))), 2.4); .ajuste is --W × --H with transform: scale(--echelle). Inside, .grille-table: columns minmax(0,1fr) auto minmax(0,1fr), rows minmax(0,1fr) auto auto (rang-haut, the mat .tapis, rang-bas); each hand's place is kept even empty (.emplacement: one card high, 60 px wide on a side, four rows when open), and at the end of a played deal the mat keeps its shape with dummy's empty place, so nothing moves at the last card. Design tokens on :root (the user, 2026-11-16: one proportion, the card's, and one spacing ladder like Bootstrap): --sp-1…--sp-5 = .25 / .5 / 1 / 1.5 / 3 rem; --carte-l 55px, --carte-h = 3/2 × width (82.5px: exactly 2:3, the user's choice; was 79), --carte-r 6px (a real bridge card is 57×89 mm, 0.64); bid cards 16:9 (89×50, like the board case's 9:16), PASS / X / XX / STOP / ALERT square 50×50 with their notch (LARGEUR_CARTON, 2026-11-16); a 3:2 mat for the auction was considered and dropped (East-West piles and the upright board case need the square's height); --table-cote = 8 card widths, --table-large = + 84px, --haut-mort 100px, --table-r = 4 card corners. New table sizes use these, never one-off px; the cards' inner details (suit gaps, bid cards, board case) are not converted yet (2026-11-11: on a TV the cards grow, not just the table; every face-up card is one size, 55×82.5 (2:3), in hands, dummy and trick) Every hand keeps a fixed place so nothing moves as cards are played (2026-11-13): a side hand's rows are LARGEUR_LIGNE wide (six cards), left-aligned, a longer suit overlapping more (serrer: --marge, .serre smaller figures), also dummy's side rows; a top or bottom hand keeps the width it had at the start of the deal (largeur_main, eventail depart=), centred, played cards closing up from the left; a side's kept-trick row appears with its first trick (no « 0 »). (no name plates: the board case in the centre, bidding
                        cards, trick cards and dummy on it, the players' hands outside; the thinking player's name blinks on the case; hands as overlapping
                        cards drawn in CSS, CSS_CARTES, suits ♠ ♥ ♣ ♦ with a gap; dummy laid out as at the table: one column per suit, highest card on top, trumps on the left (mort_etale); the
                        trick as cards on the table just in front of each player, BORD_PLI px from that edge beyond the kept tricks (pli_cartes, ICI_PLI), dummy's beside dummy's own cards on the centre side (mort_etale posee), the same in the replay; since 2026-11-13 the four trick cards, dummy's too, form one tight cross (pli_cartes, CROIX_DX/DY ±60/±50 px), centred half-way between the bottom of dummy's longest column at the start of the deal and your kept tricks when dummy is spread at the top (mirrored at the bottom; the table is then HAUT_MORT 100 px taller than wide, 140 before 2026-11-13) and moved away from a side dummy by half the added width; dummy spread at the top or bottom has its name on one line, first name first, outside the mat above (below) the table (under its cards on the mat was tried and refused, 2026-11-13); the top and bottom players (not dummy) have their seat and name on one line under their cards; the line above the table (Donne N, dealer, vulnerability, round) is centred over the table (2026-11-14), and its cards are centred (nom_mort, nom_html une_ligne); dummy spread on a side has its name outside the mat in that side's margin; the top player's seat and name sit on one line under their cards (2026-11-13); a ten shows as 10 on card faces (X in texts); your tricks and the defenders' turned face down on the table near each one's edge as in duplicate, each card overlapping the last, pointing to partner when won (green back), across when lost (plain light grey, not the hidden hands' back) (plis_gardes; not dummy's), with a badge at the end of every row giving that side's tricks (compte-plis: green for yours, red .autre for theirs, under a side column; their won tricks red too (.adverse); only your row and one opponent's row are drawn (rangees_plis); 2026-11-11); a card seen face up (your hand, dummy) glides from where it was to where it is after each redraw, the played card to the table and the rest closing up, all in one duration at the defenders' cards' pace (0.5–0.8 s, ease-out) (JS_GLISSE, FLIP on data-c, positions in the table's own units so a rescale moves nothing; the edge slide is dropped before measuring; positions forgotten on a new deal, data-donne; nothing flies on resize); a card from a hidden hand slides in from its player's edge like the bidding cards (pli_html, jeu["carte_arrive"]); hidden hands as a closed fan (dos); during play the board case stays on the table, small and faint, in shades of the table colour only (etui pale=True, ETUI_PALE), under the trick cards, and the sidebar shows it instead of the auction (Revoir les enchères); bids as real bidding cards (2026-11-11, from the user's photos), laid as on a real table, a quarter turn from
                        their box position: seen by the reader, bids white and wider than tall (84×50) with the big level and suit side by side (« 1♦ ») on
                        the right strip, PASS / X / XX / STOP / ALERT (printed in English, as on real cards) nearly square (56×50, the bids' height) with
                        a near-white edge, the name along the right edge (letters turned), a blank tab on the left edge (green, red,
                        blue, red, blue); no small repeated index (that is only for picking from a real box); each card shows
                        VU_CARTON px of its right strip under the next (LARGEUR_CARTON), each drawn upright
                        for the reader (.face) and laid upside down by the bidder, left to right from the bidder's own seat, each a
                        little over the last so the strip of the earlier ones shows (others read them right to left); one frame per seat
                        (.cadre, origin the row's bottom-left corner, turned 0/90/180/−90°), so a new card slides in from its own edge
                        (arrive-bas inside the frame); Stop and Alerte are not calls: on their own row in the box, and on the table to the left of
                        your row while set (a_part), never in it), the player always at the bottom, except during card play when they hold declarer and dummy
                        and bid from dummy's seat: declarer then takes the bottom and the whole table turns a half turn as
                        play starts (jeu["bas"], @keyframes tourne, TOURNE 1.4 s, continued across redraws; data-donne
                        carries the bottom seat so cards don't fly)
                        (the table and the board case turn with the seat; a hand on a side is one row per suit), the board case (etui: upright,
                        taller than wide, neutral grey; each seat's name on red if vulnerable, green if not, written to be read from
                        its own seat (sides turned, the top one upside down), names in capitals, white on red or green; the dealer's band white, « Donneur » written in red or green; the case 9:16 and light grey, North and South always on its short sides: upright when N-S sit top and bottom, lying when E-O do; the N-S bands run the full width, E-O between them) in the centre; hidden hands as small muted card backs in a closed fan; your hand a little below the table, each player's last bid clear and earlier ones lightly faded (a filter, no outline on the last one: the user's choice, 2026-11-11), every card with a small even shadow and each player's last with a deeper one, glowing when it is your turn to bid; when it is your turn to bid or play, the cards you play from glow yellow (your hand, or dummy when you play from it: .a-vous on .main-grande / .mort-table; the user rejected an underline and a pulsing outline); in card play every card of the hand you play from is clickable and none is dulled, as at the table (the user, 2026-11-11): an illegal card shakes (.carte.secoue, jeu["secoue"]) with a message and stays, and you play another (carte_jouer; no penalty card, deliberately: at the club no one imposes it, the user, 2026-11-11); .carte.terne is still drawn where a jouables set leaves cards out (Démo double mort); the sidebar during play shows the auction grid open on its white card (no small board case: it is on the table; no contract line), Indice and Réclamer only (no tricks line, no « Plis joués », no « Reprendre »: ⏮ goes to the start of the play, then of the deal, jeu_au_debut); a small green triangle on the table edge points to whoever must bid or play next, robots included (table tour=, .fleche-tour); disabled X/XX grey, the cards and the case sized so the layout fills the space, at the top of the screen; each bid pile sits mid-edge of the table, the same distance from its edge for all four players; the auction grid in the sidebar underlines each seat red or green (grille_html vul), each call's meaning opens in a bubble from the grid itself (hover, or a click keeps it: grille_html sens=, JS_SENS, .enc-sens; an alerted call carries a blue « A »; in Jouer and Démo; « Le sens des enchères » list and the alert lines under the box dropped, 2026-11-11), « Plis joués » sits in the sidebar, Indice under the bidding box, left-aligned, a right
                        sidebar (fixed, full height, LARGEUR_PANNEAU, the same grey with a thin left border) with the deal number and, beside it, an FFB-style board square (carre_donne: the number, N E S O red if
                        vulnerable or green, the dealer's side white with a border of its colour and a D, as on the board case), then the dealer and vulnerability in words (VUL_TXT),
                        the seat played (chosen in « Options », the first entry of the deal list: jouer.PLACES, jouer.siege_choisi: declarer (default), declaring side, defence, dealer, « Toujours la même place » with a Nord / Est / Sud / Ouest toggle (one choice instead of four, 2026-11-17; etat siege_fixe), or random; the declarer is the recommended auction's, else the engine's; saved in etat.json as place_jouer, ecrire_etat), the auction, then the bidding box drawn as a red box (bid cards standing behind in the
                        order ♣ ♦ ♥ ♠ SA, your own last bid and every card below it gone (on the table), bids the others have overtaken in pale grey (tirette depassee, 2026-11-11), four levels, « … les autres enchères »; Passe, X, XX tabs in
                        front) or the play buttons. Jouer's sidebar starts with Options and Classement (classement.py). The sidebar entry (vue["entree"]) is shared by Donnes, Jouer and
                        Analyse: a deal chosen in one stays chosen in the others;
                        window 1200×850,
                        with Aide at the top. Rapports picks the .bws created last, runs rapport.py as a separate process
                        (never inside the server) and reads its lines ("Donne 3 sur 24", "Rapport prêt : …")
                        for the progress bar; Cancel stops the whole process group; French messages only,
                        the Python trace goes to rapports/derniere-erreur.txt. The bidding system (regles.yaml, 2–3 s to read and compile) is loaded in a background thread at startup (precharger, encheres.systeme with a lock), so the first click on Jouer does not wait. Window through pywebview,
                        browser if it is missing (--navigateur); always host 127.0.0.1 (NiceGUI would open 0.0.0.0 in browser
                        mode); port 8123, BRIDGE_COACH_PORT for a second test instance (with BRIDGE_COACH_DONNEES; the browser
                        pane cannot start it: macOS refuses it Documents, so start it from the shell). requirements.in pins the direct libraries by hand; requirements.txt is generated from it with uv
                        (universal: Windows and Mac, Python 3.9–3.13; this .venv's versions as constraints) with every
                        dependency and its SHA-256 hashes, so pip installs in hash-checking mode (needs a recent pip:
                        pip 21 rejects the socketio extra). The command is in its header.
                        Mac only so far; Windows not tested
      rapport.py        --rapports takes --niveau=faits|coach|expert (--sans-analyse = coach), --donnes=1,4,7 (chosen deals, in the
                        report's order: -donnes-1-4-7.pdf, one deal -donne-N.pdf) and --pages=champ,parcours,synthese,noms,comparaison
                        (default all but noms; --avec-noms adds it). Short version (« Version courte (sans commentaires) », 2026-11-14; -releve before): -resume[-a-revoir|-donnes-…].pdf, the old -releve file of the same kind removed and still listed (app.rapports_de), build_pdf an["faits"]
                        shows no coach or expert text, only the recommended auction (the expert's, else the coach's; rapport passes reco_enc) beside the double-dummy grid and par, at the end of each deal (2026-11-14) (no recommended row, lead or « Recommandé » column, no « Où vous pouviez faire
                        mieux »); the coach's analysis is only used to pick the deals à revoir. build_pdf an["choix"], an["pages"].
                        It also imports a source (.bws, FFB PDF, .pbn, simulated .json) into the Bridge Coach file
                        seances/AAAA-MM/<name>.bc.json (format, version, source, session, joueurs, donnes…;
                        entete, ecrire_bc; named --nom=, titled --titre=, else fichiers.proposer's; the original is NOT copied: once
                        imported, the session never needs it again, the user's choice 2026-11-12), builds the PDFs into
                        rapports/AAAA-MM/ (writes each PDF under a temporary name then swaps it in:
                        Documents is synced by a full iCloud, which kept old versions otherwise)
                        A .bc.json (or the old -donnes.json) is read as is (donnes_pretes), skipping the import. One already inside seances/ stays
                        where it is, under its own name (even with a date in it): no undated copy is made.
                        migrer(), on every start: reports/ → rapports/, <name>-donnes.json → <name>.bc.json with
                        its source and players (<name>-paires.json merged in, then removed)
      brouillon.py      the Brouillon (2026-11-16, the user: one permanent séance to gather a lesson's deals, « like a shopping
                        basket »): seances/brouillon/brouillon.bc.json, source "brouillon", always there (assurer at start-up),
                        never trashed or renamed. « Ajouter au Brouillon » on every deal page (app.bouton_brouillon: Donnes and
                        Analyse right panel, Jouer's tete_donne; a discreet flat button, « Dans le Brouillon » with a check on pale green removes it, 2026-11-17; in the Brouillon itself
                        « Retirer du Brouillon »); a deal brings its hands, dealer, vulnerability, theme, dm, par, both analyses
                        and "origine" {fichier, n, titre, date} (shown on its Donnes page), not the tables (ajouter, one write).
                        Top bar: a Brouillon badge with its count (badge_brouillon) opens it in Donnes; Ouvrir pins it at the top.
                        Fichier › Infos for it: « Enregistrer sous… » (enregistrer_sous: a normal "saisie" séance dated today,
                        proposer: « Cours du lundi 16 novembre 2026 », 2026-11-16-cours) then « Vider le Brouillon ? », and
                        « Vider le Brouillon… » (vider: version kept first). Reordering, for any séance edition.modifiable allows
                        (training, typed-in, Brouillon, and since 2026-11-16 any duplicate: fichier.copie_de, edition.est_copie;
                        an imported séance says « dupliquez-la d'abord »): Donnes sidebar « Réorganiser les donnes », ↑ ↓ per deal
                        (app.deplacer_, edition.deplacer: analyses and -jeu.json follow, renumeroter_analyses / renumeroter_jeu;
                        supprimer_donne now renumbers -jeu.json too). Fichier › Infos « Donneur et vulnérabilité selon le numéro »
                        (session.donneur_par_numero, edition.regler_par_numero / appliquer_numero, after a confirm naming the deals
                        with an expert analysis): a deal that changes loses its coach analysis (redone by « Lancer l'analyse ») and
                        keeps the expert's marked a_revoir (a banner in Analyse); also applied after a move, a removal or an
                        addition. Help « Le Brouillon » under Faire cours. tests/test_brouillon.py
      systeme_vue.py    the « Système » tab (2026-11-16, the user: review the robots' system; read-only, editing later; the .md pages are shown through pour_membres, without file names, code paths, work dates or bench results, 2026-11-17; their headings 18/16 under the 22 px page title):
                        reads systems/sef-2024/regles.yaml with ruamel (lire: sections by the file's « # ---- » headings, each
                        sequence's rules si / montre / nature / nom / alerte / source / note / apres and its examples), groups the
                        headings into sidebar families (FAMILLES by keyword, else « Autres »), and renders each family as HTML
                        (page_famille): the sequence as bidding cards (opponents grey), each call in the robot's order with its
                        meaning, its condition in plain French (condition / atome: every condition of the file translates, a
                        test checks none is left raw), badges (convention, Alerte, À confirmer, Standard américain, nature), « La
                        suite : 1SA – 2♣ → » when the next sequence is described (index / suite; JS_SYSTEME → event
                        systeme_vers → app.aller_sequence scrolls to it, framed), and the example hands. Search by auction or
                        name (chercher). app: tab o_systeme between Rapports and Réglages (it does not depend on the open séance, like Réglages), a pages tab like Réglages
                        (SYSTEME_PAGES: Vue d'ensemble with systeme.md, the families, Entames et signaux, the four conventions'
                        .md, then « Votre partenariat »: the convention card, moved here from Réglages (pages_ui["systeme"].move),
                        and « Écarts fiche / robots » (ecarts_fiche: every card line that differs from Bridge Coach, i.e. from
                        what the robots play). « Légende » (sy-legende, 2026-12-29, the user: « are the letters explained anywhere ? »): systeme_vue.legende,
                        the letters M N x U W Y Z, * +1 +2, the grey cards, H / HL / HLD, the definitions in plain words (MOTS: a new
                        definition in regles.yaml needs its line there) and the badges; every family page links to it (LIEN_LEGENDE →
                        event systeme_page). The test checks every letter used in the rules is explained and has a tooltip (sens_enchere).
                        Family pages are drawn on demand (page_systeme). ♥ and ♦ are red in every text of the tab (systeme_vue.rouge, the global .rouge class: meanings, notes, headings, links, examples, the .md pages, page titles, search buttons, and the Fichier / Système / Rapports / Réglages sidebar entries; the user, 2026-11-16: « it makes a big difference »). tests/test_systeme_vue.py
      resume_systeme.py the printable summary of a bidding system (2026-11-22, the user: « print out a summary of the bidding
                        system … give it to someone and they can clearly understand it », « the same standard » as the analysis
                        report, « including inferences, for example I don't have three spades »). The content is
                        systems/<système>/resume.yaml, in our own words (title, sous_titre, mode_emploi, debut: the sections of
                        page 1, chapitres: {titre, sections}; a section: titre, texte, lignes {e, sens, texte, nie} or {groupe},
                        notes; **gras**); only sef-simplifie has one so far. Each chapter starts a new page, its title as a
                        full-width band, later pages headed « <chapitre> (suite) » (the user, 2026-11-22: « Opening needs to start
                        on a new page, Responses … second bid by opener … second bid by responder … entame », 2♣ and the
                        preempts under the opening; « if you need to take more pages then take them »): L'ouverture, La
                        réponse, La redemande de l'ouvreur, La redemande du répondant (written then from the robots' « 1N – 1M –
                        … » sequences, with Vers le chelem), Quand l'adversaire parle, L'entame et la signalisation: 14 pages. Each line
                        was checked against the robots' rules (that regles.yaml and the SEF 2024 one under it): when a rule
                        changes, change its line there. pdf(systeme) writes <documents>/resume-<système>.pdf, A4 portrait,
                        build_pdf's fonts and colours: on page 1 the title and the mode d'emploi (green box) across the page,
                        then two columns (tried first as one column with three table columns: 9–11 pages; two columns: 8),
                        each section a green 14 pt title, its text, a table: the call on the left (12 pt; a word such as
                        « Soutien » in 10.5 pt, shrunk only when a word would split: keep left labels short), on the right
                        the meaning in bold then the explanation followed by « Nie : … » in italics; group rows on the
                        report's pale band. A short section (7 lines or fewer) never splits; a long one keeps its title with
                        its first three lines. « page n / N » (two passes). Système › Vue d'ensemble: « Imprimer le résumé du
                        système » under « Les robots jouent », shown only when the system shown has a resume.yaml
                        (onglet_systeme.bouton_resume / imprimer_resume, opens the PDF). tests/test_resume_systeme.py
                        Two versions (2026-11-23, the user: « one like this one that has all these details and a shorter
                        one … just a comment at the beginning of the section stating the overall goal »): pdf(…, court=True)
                        writes resume-court-<système>.pdf, « l'essentiel »: sous_titre_court and mode_emploi_court, each
                        section's texte (its goal; every section has one now), then each call with its meaning only (a
                        line's « court » replaces « sens » where the meaning alone says nothing: H, HL, HLD), no
                        explanation, « Nie » or notes; each chapter at the top of a new page (the user, 2026-11-23: « some page
                        breaks so that new sections start at the top of the page »), its title in the column (18 pt, kept
                        with its first section), and no section split between columns: one that does not fit moves whole to
                        the next column (the user: « doesn't matter if you have blank space », « can still be 10ish pages »;
                        tightening the rows instead was tried and dropped), no « (suite) » header (page 1: the title and
                        « Compter ses points »). Then (the user, 2026-11-23): « La manche et le chelem » on page 1 (25 / 29
                        / 33 / 37 and the one question of every auction: do we have game?); two calls of one level written
                        1♣/1♦ (not « 1♣ ou 1♦ », nor « 1♣ / 1♦ »; a sequence such as « 1♥ – 2♥ ou 1♠ – 2♠ » keeps its « ou »);
                        the two rebid chapters open each section with that question (« 25 ensemble : la manche ; peut-être :
                        on invite ; sinon on passe ») and their passes say « pas de manche, on passe »; the signals are a
                        table by situation (what partner led, what dummy shows: at SA, count when partner leads a small card;
                        preference when dummy has a singleton). A bid label too wide for its column shrinks like a word. A line with « alerte: oui »
                        carries an ALERTE label under the call, white on the blue of the ALERT cards (BLEU_ALERTE = palette
                        pique 700, --bc-pique-700; the user, 2026-11-23, for a tournament): what the robots' rules mark
                        « alerte: oui »: the minor texas 2♠/3♣ on 1SA, the 3♣/3♦ relay after 1m – 1M – 2SA, and the 2♣ and 2♦
                        openings (the user: « he has to at least alert 2T and 2K »; also marked « alerte: oui » in
                        sef-simplifie/regles.yaml, so the robots ask for the alert in Jouer). The user has no FFB page on
                        alerts: the 2♦ relay over 2♣, the penalty double after an overcall, Stayman and the major texas stay
                        unmarked. A section with « colonne: nouvelle » starts at the top of the next column (page 1: La manche
                        et le chelem, the second column). Never nest a KeepTogether in
                        another: reportlab wraps the inner one as 0xffffff high, so the outer always jumps to the next
                        frame (the half-empty columns of the first try). Two buttons: « Imprimer le résumé détaillé »,
                        « Imprimer l'essentiel ».
      palette.py        the colour palette (2026-11-16, the user: Bootstrap's approach, colours from bridge): six bases, each the
                        exact colour at its nearest step: trefle #1d7a35 (♣ of the bidding box, PASS, not vulnerable), coeur
                        #c0141c (♥♦, X, vulnerable), pique #1f3fa0 (♠ of the box, XX, ALERT), carreau #c86a00 (♦ of the box),
                        jaune #f2b705 (« à vous »), tapis #f3efe7 (the one warm grey); ten steps 50–900 in OKLCH, the same
                        lightness at a step for every hue (CLARTE), never pure white or black (--bc-blanc, --bc-noir apart);
                        Bootstrap roles primary, success, danger, info, warning, highlight, each with -bg-subtle (100),
                        -border-subtle (200), -text-emphasis (800); all as CSS variables --bc-… (palette.css(), in the page
                        head). Since 2026-11-17 every colour in app.py's styles is a --bc- variable (only the cap SVG's attributes and ui.colors keep hex). The table uses them since 2026-11-16 (cards, card backs pique-200/300, kept tricks, trick count, bid cards on the table, the board case in warm tapis grey instead of cool blue-grey, the mat tapis-100, « à vous » jaune-200, card ink tapis-900); the bidding box, auction grid, sidebars and help still use hex. inventaire() maps the 87 hex colours written in app.py to their nearest
                        token (OKLab distance; 5+ = a visible change to decide). The type scale 16 / 14 / 13 (2026-11-17, the user: « I like the size used throughout; 14 px for a file list », « be consistent, e.g. buttons »): TEXTE, CSS --fs-petit 13 (column headings, labels everyone knows), --fs-liste 14 (a list scanned by eye: séances, reports, files), --fs-texte 16 (the default: anything read, buttons, auctions, results, help), --fs-titre 18, --fs-grand 22, --fs-ecran 26 (read from afar in class); tailles_ecrites() lists the sizes written in app.py and the token each should become (converted the same day: 15 px → 16, 17 → 18; buttons' labels, fields and notifications 16, tabs, sidebar entries and tooltips 14, q-table headers 13 and cells 16, text-xs raised to 13; nothing below 13 px except the card, bid card and board-case drawings, which scale with the table). Réglages › « Outils de développement » ›
                        « Conception de l'interface » (app.DEV = maj.est_depot_git(): only in a Git clone, never for members)
                        shows the principles (PRINCIPES) and the foundations: colours with WCAG contrast, roles, spacing,
                        proportions, then that map (html_page). tests/test_palette.py
      moi.py            who the user is: « Vous êtes » in the Rapports tab saves the full name in etat.json (moi.nom; until it is chosen, « Votre nom » from Réglages, and « Aucun » chosen there is stored as moi.AUCUN, 2026-11-17); moi.paires(data)
                        finds that player's pairs in a .bc.json's "joueurs"; their tables get a yellow row (SURLIGNE #fff2a8, stronger than before so it stays apart from the pale green « Recommandé » row for red-green colour blindness) in the
                        PDF results tables and summary (build_pdf.MES) and in the Donnes tab. Results tables are sorted best first from the user's side
                        (N-S when they did not play the deal; moi.ordre), with a rank line above (moi.votre_rang). The movement, when known, is
                        session.mouvement in the .bc.json (type, tables, relais, paire, tours: tour, table, donnes, adversaires,
                        relais) and paires[].position ("NS4", "EO4"); moi.parcours shows it on the Séance page and in the PDFs. A .bws import also keeps the whole movement, session.rondes (tour, table, ns, eo, donnes, from RoundData, 2026-11-10); moi.mouvement(data, mes) builds the rounds of whichever pair « Vous êtes » names from it (a hand-written session.mouvement wins when it is that pair's), and parcours, tour_de, tour_infos and ordre_des_donnes all go through it; « Vous face au champ » puts the deals you did not play last, under « Donnes non jouées »; the players page (--avec-noms) shows your pair in yellow; when both auctions show, the coach's grid comes first, then the expert's. The scoring is session.marque, "MP" or "IMP" (moi.marque, moi.MARQUES; 2026-11-10): read at import (.bws Section.ScoringType, 1 = match points, any other IMP; a PBN's [Scoring]; FFB results MP; training IMP), else guessed (MP above two tables); the Séance page's toggle corrects it (session.marque_choisie, kept on re-import, app.changer_marque). The footer and deal subtitles say it (MARQUE_TXT); « Vous face au champ » in IMP goes from 0 (datum) to your imp_ns, ±12 scale, rounds and session as totals (page_champ marque=, lignes_ensemble imp=, ligne_seance imp=); the .ai.json session carries it and CONSIGNE rule 7 asks the expert to judge for it Also holds dossier_des_reglages
                        (light: build_pdf imports it without the rest of the program)
      maj.py            updates from GitHub, standard library only: derniere_version (tags API, only on the Réglages
                        button), then a separate process (--appliquer V --attendre <app pid>) waits for the app to close,
                        downloads the tag's zip, moves the old program to .ancien-programme/, puts the new one, pip only if
                        requirements.txt changed, checks the new code imports, restores the old one on any failure, writes
                        rapports/derniere-mise-a-jour.txt and reopens the app. The zip is checked against the Release's SHA256SUMS
                        (archive_verifiee, empreinte_de); a tag with no Release assets falls back to the tag archive, unchecked.
                        Timings (2026-11-18, the user: club members' Windows PCs are slower): app.noter_temps writes
                        rapports/temps-de-calcul.txt (a header with version, system and cores, then the last 300 lines: the
                        coach's card, a robot's card, Démo's whole deal ahead, creating training deals per deal; durations only,
                        never a hand or a name), offered in Réglages › « Un problème, une idée ? » with Montrer / Ouvrir.
                        Cancel (2026-11-18, the user): after a successful update the old program stays in .ancien-programme/
                        (one version, with .annulable.json; not when requirements.txt changed); Réglages › Mise à jour shows
                        « Annuler la mise à jour » (app.annuler_maj, a confirm dialog) which runs maj.py --appliquer annuler:
                        maj.annuler puts it back as it was, no download, once (etat maj_annulee: the refused version is still
                        offered, with a reminder). No automatic backup (the user, 2026-11-18: Réglages › Sauvegarder mes séances
                        exists; cancelling never touches the sessions). Session files are JSON that only gain fields, so the
                        version before reads them.
                        Never touches .venv/.python/.installeur/.git; a Git clone is told
                        to use git pull. tests/test_maj.py applies a good and a broken version to throwaway copies
                        and runs maj.py the way the app does (python -I from another folder: exit 2 and a usage line).
                        2026-12-18, found on a prof's machine: -I leaves src/ out of sys.path, so from 2.0.0 to 2.4.0
                        « import identite » failed, the update never started and the closed app did not reopen. maj.py
                        now puts its own folder first; installer/essai-mise-a-jour.py also launches the newly posed
                        maj.py like the app. Installs on 2.0.0–2.4.0 can only move on with the installer (it replaces
                        the program folder only; sessions, reports and bridge-coach.ini are kept).
      donnes.py         creates training deals: a count per theme ("Squeeze=4" "Aléatoire=8", lire_quotas; the app's − / + list), each theme a test on a random
                        deal (THEMES: engine auction, double-dummy, coups.py or the plan's count), DELAI seconds per deal, then
                        random and says so. Writes AAAA-MM-JJ-entrainement-<themes>.bc.json (source "entrainement" or "saisie") and a .pbn for Bridgemate
                        (Control Software 3.1.2+: File, Import). Deals have no tables: their report has no results tables
                        Contract themes are judged at the table, not on the real layout (2026-11-18, the user: « they have to be
                        biddable and have a good chance of making »): Petit chelem / Grand chelem / Chelem / Blackwood / the three
                        Manche themes keep a deal only when the engine bids the contract itself (statut complète, undoubled; a slam
                        missing at most one key card, a grand none nor the trump queen: enchere_saine, cles) and it makes double
                        dummy in TAUX of MONDES (60) imagined layouts true to the auction (taux_contrat: jeu.donnes_du_declarant
                        with entame=None, best defence): small slam 60 %, grand 70 %, game 55 %; the level above in the same
                        denomination must not also pass (a game that is a slam, a small slam that is a grand), nor 3SA for a
                        5♣/5♦ game; Blackwood also accepts a stop at 5 after 3041. The deal keeps "chances" (contract, rate,
                        auction, real tricks), and commentaires.chances writes it into the comment (« il chute … c'était le bon
                        pari »). 20 deals each: 0.3–3 s a slam, 3–7 s a game. tests/test_donnes.py
                        The same at-the-table idea for the other themes (2026-11-18; mondes_vus: the deciding side's or player's
                        hands kept, the rest imagined from the auction; levees_dm): Sacrifice = the robots' doubled sacrifice over
                        their game, or the robots let them play it while our side named a 9+ card suit; their contract makes in
                        60 %+ and our sacrifice (cheapest level, doubled) costs less on average by GAIN_SACRIFICE 100 points or more, our side
                        not vulnerable as the robots' rule (2026-11-19: a « Tous » board is skipped at once, and placer moves Sacrifice deals
                        off « Tous » boards when another theme can take them; 20 deals in 13 s) (the old par test: none of 20
                        deals had a sacrifice in the auction; quick filter ≤ 17 H and a 9-card fit); Partielle disputée = both
                        sides' last decision right on average in IMP (play c rather than defend their last contract; they defend
                        rather than bid one more; old: 8 of 20 kept); Entame décisive = the rules' lead (entame_et_defense) is the
                        one that beats it on the deal, and at the table (leader's hand known) beats it 30 %+ and within 10 points
                        of the best lead (old: 7 of 20 lucky leads); L'impasse = one trick short with normal splits, « Il faut
                        réussir une impasse », that finesse works here and the honour is onside in 50 %+ of declarer's imagined
                        deals (impasse_juste; the old test kept plans that said « ne dépend pas d'une impasse »: 0 of 20 kept);
                        Hold-up = at SA, an ace the only stopper of the lead suit, ducking makes and winning fails on the deal
                        (laisser_passer_reel) and coups.premier_pli says « Ne pas prendre » (old: 1 of 8); Squeeze = on a defender
                        who spoke in the auction (squeeze_lisible), the plain test after half the delay (SOUPLE). Mise en main
                        unchanged (no cheap readable test). Each keeps "chances" with a genre for commentaires.chances.
                        About 3 s a deal (Entame, Partielle), 10–25 s (L'impasse, Hold-up, Sacrifice), squeeze rare
                        Convention themes check the engine really used the convention: encherir returns "conventions",
                        (nature, nom) per call from regles.yaml « nom: » (Drury, Roudi, Landy…), donnes.nommee / conventions;
                        Michaels et bicolores = a « bicolore » call by the side that did not open; new themes (2026-11-19)
                        Défense contre 1SA (Landy or 2SA), Défense contre les barrages, Enchères disputées (each side 2+ calls).
                        Each theme has a family and a level (META: encheres / carte, 1 = 1re année, 2 = intermédiaire,
                        3 = avancé; new first-year themes Évaluer sa main, Soutien de la majeure, Compter ses levées, L'impasse);
                        a bidding theme and a card-play theme chosen together are combined in the same deals ("A + B",
                        combiner, test_theme; halfway through the delay the bidding theme alone is accepted, and said).
                        The app's New page: level buttons (etat "niveaux"), the two families side by side, Donnes au hasard,
                        a summary line and one button, « Créer N donnes » or « Créer une séance vide » with no theme.
                        Deals typed by hand (lire_texte / texte_de: "PRDX76C32K…T…" × 4 from North, then vulnerability
                        N-S, E-O as V/N and the dealer, "VVN"; West may be left out): donnes.py --texte only (the app types deals in the Donnes tab)
      fichiers.py       the session file itself (2026-11-12): titles and date-first names proposed at import (proposer, titre_propose:
                        « Tournoi du jeudi 5 novembre 2026 (après-midi, 7 tables) » from the .bws Session Date and Time, a PBN's
                        [Event]; nom_propose, nom_libre adds -2), the "fichier" block (nouvel_entete: cree_le, cree_avec = VERSION,
                        journal; rapport.ecrire_bc sets modifie_le and writes it first; ecrire_analyse adds a journal line), session.titre,
                        session.heure, source {type, fichier, importe, chemin, date_fichier}; lies(c): what goes with a session
                        (-jeu.json and other same-name files, versions/, its PDFs: <session date>-<nom_court>-<quoi>…, pour-claude/<file
                        name>, dossier_claude); renommer, dupliquer, corbeille (<working folder>/corbeille/<date-time>-<name>/, nothing
                        deleted). app.rapports_de lists only PDFs with this session's date. The "fichier" block never goes to Claude
                        (seance_pour_claude). tests/test_fichiers.py
      exporter.py       Fichier, Exporter…: PBN (donnes.pbn), CSV (résultats, donnes or paires; « ; », decimal comma, UTF-8 BOM for
                        French Excel), Excel .xlsx written with zipfile and XML only (no openpyxl: requirements are hash-locked and
                        members would need it; sheets Séance, Donnes, Résultats, Paires, header frozen, filters). Initials unless noms=True
      bws_extract.py    .bws -> donnes-AAAA-MM-JJ.json (prints ALERTES for broken auctions)
      verifier.py       entry errors in a session's results (2026-11-22: deal 4 of 20/11, 5♠ by West recorded by South; the
                        Bridgemate auction lacked a pass, so it led to South and bws_extract.valider found nothing). controler
                        grades each table: "declarant" (the lead is not on the declarer's left, and the seat whose left-hand
                        opponent holds it is on the other side, with double dummy within 2 tricks of the result: the score is wrong),
                        "partenaire" (same, but the declarer's partner: score unchanged, only declarer stats; common, ~5 per session),
                        "entame" (no declarer fits: the lead card was mis-entered), "double_mort" (5+ tricks over double dummy; 3 flagged
                        too many). rapport.py adds the messages to "alertes" at import. rectifier_declarant changes the seat and
                        re-scores the deal (score, IMP two tables face to face or datum, %, écart au par, dm) and moves the pairs' totals
                        by difference (an official FFB % stays right); the auction is marked encheres_ok False; logged in
                        data["corrections"] (a field that only grows), which a reimport replays (rejouer). The Séance page
                        (commun.page_alertes) recomputes controler at each display, « Incohérences de saisie », worst first, with
                        « Corriger : Ouest » buttons (corriger_declarant: a version kept, the journal, the analysis and PDFs not redone);
                        the end of an import warns when a "declarant" one exists. replacer_paires (2026-11-22): pairs whose names
                        were entered at the wrong places in the Bridgemate; {Bridgemate number: real pair} moves paire_ns/eo and
                        their names, session.rondes and the pairs' totals (names stay with the real pair, as joueurs);
                        stored in session.places_corrigees. The 20/11 session's renumbering was first made by hand (21/11), so
                        the user's reimport on 22/11 lost it (restored from versions/); a reimport now runs rejouer: places
                        first, then the declarers in their order. Checked by reimporting the .bws into a copy: identical
                        deals, pairs and rounds. tests/test_verifier.py
      pbn.py            .pbn import (rapport.py, the app's Importer): deals as in a training session (donnes.donne_complete:
                        double-dummy, points, par), source "pbn", title from [Event], date from [Date]; a deal with
                        [Contract] [Declarer] [Result] keeps one table played ([Auction] from the dealer, AP, notes skipped;
                        lead = first card of [Play]); a single missing hand (« - ») is filled in. tests/test_pbn.py
      jet4.py           pure-Python Access reader, nothing to install
      ffb_html.py       the FFB website's results pages saved from the browser (2026-11-13): « Donne n°N » pages (dealer, vulnerability,
                        hands by data-ui-id player-N-spade…, the « Fiche ambulante » rows teams-board-scores-table-row-K with
                        ffb-contract / ffb-suit-icon suit="S|H|D|C|NT", « Score optimum » grid) plus the N-S / E-O rankings and each
                        pair's page (« Position : A NS1 », rank, %). Parsed with html.parser into a small tree, never executed;
                        the *_files folders are not opened. Picking one page (or a folder) reads every .html of the same tournament
                        in that folder (the FFB session id in « …/sessions/404407 »; reference() → source.fichier
                        « ffbridge-seance-404407 », fichiers.nom_d_origine, so a later donne-01.html is not taken as already imported).
                        Builds Bridgemate tables like feuille_route.convertir, then bws_extract.construire: pairs numbered by their FFB
                        position (1NS, 3EO), names matched as a set (the fiche and the ranking order players differently; the
                        ranking's order is kept: who sat North is not known), a round 0 seats every pair for the names (relay pairs
                        included), the movement checked as a classic Mitchell (NS k stays at table k; EO up, boards down; else no
                        rondes), the official % and rang override the computed ones, double dummy computed (feuille_route.double_mort)
                        and compared to the page's grid, scores and notes compared to the page (alertes). No licences, no club name;
                        title from fichiers.titre_propose (session.moment « après-midi » from the page title). The app's Nouveau page
                        accepts .html (in the window; in browser mode only the uploaded page is seen). tests/test_ffb_html.py
                        2026-11-19 (Tournoi du Beaujolais): the FFB dropped the nsTeam / ewTeam columns from a deal's table (a
                        « details » button instead), so the import read 0 results. Each row keeps its id (id="189319065"), and a
                        pair page's roadmap-table-body lists the ids of its rows: lire_pages now fills a row's N-S and E-O names
                        from those, and says which pages are missing when a row has no pair. So the member must save the pair
                        pages (NS1…, EO1…) too, not only the deals and the rankings.
                        2026-12-13 (Finale nationale, séance 2): the pages carry no date at all (title « Finale nationale - 60 -
                        … - Séance 2 »), so the import stopped (« La date du tournoi n'est pas sur les pages »). convertir / seance
                        take date= (AAAA-MM-JJ) used when the title has none; rapport.py --date=AAAA-MM-JJ. Without one they raise
                        SansDate (an ErreurFFB); fichiers.proposer then reads the pages at a waiting date (today, or a re-import's
                        own date) and says sans_date / demander_date; the import form (onglet_fichier.formulaire_import) asks
                        « Date du tournoi » first, fichiers.a_la_date redoes title, name and month folder, Importer
                        stays off until it is given, and lancer_import passes --date=. The field is text, JJ/MM/AAAA, with a
                        calendar (ui.date in a menu, French locale, opening at the file's month), not <input type=date>: in the
                        window (pywebview, Safari's engine) the date chosen never reached the program and Importer stayed grey
                        (the user, 2026-12-13). ffb_pdf.seance takes date= too.
      ffb_pdf.py        an FFB website « Donne n°N » page printed to PDF (2026-11-16: a member took one for a feuille de route
                        and the import failed). Text read with pdfium character by character, words by baseline (FPDFText_
                        GetCharOrigin, so descenders stay in their word); the suit symbols are 10.5 pt form XObjects whose
                        content pdfium doesn't expose, so each one's suit comes from the rendered page (ECHELLE 4): black ♠,
                        red ♥, orange ♦ (also less filled, 0.37), green ♣ (_couleur). Their place says what they mark: four
                        stacked under a hand (_mains: N top, S bottom, O / E by x; ranks to the right, a void when none), the
                        « Score optimum » header (_optimum, compared with our double dummy), a contract or a lead in the « Fiche
                        ambulante » (_tables: columns from the header row, a row per contract cell, names cut by a page break
                        joined in page order). Several deals per PDF, a deal over several pages. lire() returns what
                        ffb_html.lire_pages returns; seance() = ffb_html.seance(chemin, pages=…). rapport.py and fichiers.
                        lire_source send a .pdf here when est_page_ffb (« Donne n° » and « Fiche ambulante »), else to
                        feuille_route; source "ffb-pdf". tests/test_ffb_pdf.py (the full read runs only on a local PDF,
                        BRIDGE_COACH_PDF_FFB: real names never go in the repository)
      feuille_route.py  FFBClubNet "feuille de route" PDF -> session JSON (hands by position on the
                        page, contracts, leads, results; no auctions, double-dummy computed with
                        endplay; the club name is not kept); rapport.sh accepts the PDF directly.
                        FFBClubNet backups named .bws are password-protected 7z archives: not
                        readable, rapport.py says so
      build_pdf.py      donnes + analyse JSON -> PDF; when « Vous êtes » is set, a first page « Vous face au champ » (below; « La séance en un coup d'œil », page_ensemble, tried and left out)
                        Long texts split across pages (2026-12-19, a LayoutError on the 18/12 developer report: the
                        recommended-auction row, two grids beside the coach's notes and the expert's, was 886 pt in a
                        745 pt frame, and a Table row never splits): the right column of that row is one table row per
                        block, and colonne_avis puts one paragraph per row (title kept with the first), like bande.
                        A single block taller than a page would still fail.
                        Above 24 tables (RESUME_AU_DELA; a national final has ~200), « Résultats à la table » is a summary
                        (resume_resultats, the user, 2026-12-13): one row per contract, side and result (4♠ Sud and 4♠ Nord
                        with the same result merge as « 4♠ N-S »), best first from your side, with the number of tables, their
                        share of the field, the leads (each with its count in brackets, most played first), score, IMP and %;
                        your row highlighted, the recommended contract in its place; no pairs. Up to 24, one row per table.
                        (page_ensemble, lignes_ensemble): one row per deal in the report's order, a 0–100 % scale seen from
                        your side, the field as a light box plot (quartiles, median, min–max), your % as a hollow orange circle
                        (#e67700, 2.5 pt outline) and the recommended contract's % as a solid green circle (the expert's green),
                        each joined deal to deal by a solid line (broken at unplayed deals; OKLab distances orange–green 17.8+ in
                        every colour-vision type; red keeps its single meaning, a higher contract; the user's design, 2026-11-10),
                        the space between the two lines filled pale orange where you are above the recommended contract, pale green
                        where it is above you. (A dumbbell variant, style "haltere", was tried and left out.) « Vous face au champ » (page_champ, first): a bar from 50 %
                        (the field's average on each deal) to your %, red for a loss, blue for a gain (PERTE_C, GAIN_C), the gap in points
                        on the right replaced by your %, your contract and the best table's (« Meilleur », from your side: moi.ordre), the three costliest deals named under the title; grouped by round when the movement is known (moi.tour_infos, page_champ tours=): a title line per round, « Tour 1 · contre AP/EK » with your round average « moy. 48 % » in the % column, every other round on a pale band lighter than the field boxes, a relay round as one grey line « Tour 3 · relais (donnes 7–9) »; the last column is « Recommandé » (the recommended contract at its double-dummy result and what it would score at your table; « Meilleur », the best table, was dropped on 2026-11-11: it mostly shows another table's mistake); then « Où vous pouviez faire mieux » (paragraphe_couts, from src/couts.py, kept whole: on the next page when the chart fills this one): two sentences, the « Donnes à revoir » table (one row per costly part, Où / Ce qui s'est passé / Vous / Possible, deal numbers linked), your best moves, the rest; those deals get an orange dot before their number in the chart. Analyse, « Imprimer cette donne »: rapport.py --rapports --donne=N, an["seule"] in build_pdf, one deal without the
                        chart, summary or names page, <date>-<name>-donne-N.pdf, opened when ready (T.genre "imprimer"); « Rejouer
                        cette donne » opens it in Jouer. Rapports, « Seulement les donnes à revoir » (rapport.py --rapports --a-revoir, an["a_revoir"] in build_pdf.main): <date>-<name>-a-revoir-SS-AR.pdf, the chart for the whole session then only those deals, costliest first, no summary page; the full analysis is untouched (app.RAPPORTS, rapports_de); a two-line subtitle, the costliest deals on their own line; texts inside drawings go through build_pdf.chaine, which draws ♥ and ♦ in red like suits() does in paragraphs
                        (split where the lines cross: ecart_couleur); on the right your contract (pale red
                        when higher than the recommended one on the same side, pale blue when lower: sens_contrat, SENS), your %,
                        and the recommended contract (no %: the diamond shows it); a last « Séance » row: your session % (the
                        pair's official %, else the mean of your deals), the recommended contract's mean over the deals you
                        played, and the pairs' session % as the box (ligne_seance); then the deals (in the order played when the Rapports tab asks: moi.ordre_joue,
                        moi.ordre_des_donnes), each with its round line (moi.tour_de); each results table holds the
                        recommended contract as a pale green row ranked among the tables (comparer.table_recommandee: its
                        double-dummy result and score, and the % it would get against the tables, comparer.pct_face_aux_tables; no IMP; the app's Donnes tab shows it too, the expert's else the
                        standard's). Then at the end the pair's rounds (page_parcours) and, in -analyse, the summary
                        page, one line per deal: recommended contract, how many tables played it (same side, partner included),
                        higher (red), lower (blue), or let the other side play; your contract coloured the same way. Bidding
                        only, no leads, no IMP. Internal PDF links: the recommended contract goes to the deal's « Enchères
                        recommandées » (anchor reco<n>), the counts and the deal number to its « Résultats à la table » (res<n>)
      couts.py          what each deal costs you against the field (2026-11-11; the user rejected the best table and par as the
                        benchmark): bidding = the recommended contract minus yours, both double dummy (yours only when your side
                        plays the higher of the two contracts or doubled theirs: else the opponents decided); card play = your
                        contract double dummy minus your real result, as declarer or in defence, kept only when another table in
                        the same denomination and side did better or none played it (« à revoir »); the rest = other tables.
                        IMP against the datum, or % against the other tables. cout_donne, bilan (parts over SEUIL 3 IMP / 15 %,
                        your best moves; a_revoir, numeros_a_revoir). build_pdf.paragraphe_couts writes it under « Vous face au champ ». tests/test_couts.py
      commentaires.py   automatic factual comment per deal (best contracts from double-dummy, a grand slam
                        noted as rarely bid, a small slam played not called a miss, missed games/slams, tricks vs double-dummy, IMP between tables);
                        rapport.py uses it for any deal without a written `comm`, so the
                        report needs no Claude
      encheres/         offline bidding engine (stage 2: both sides bid — overcalls, take-out
                        and negative doubles, balancing, advances, law of total tricks)
        main.py         hand evaluation (H, HL, DH, shape, key cards)
        sef2024.py      SEF 2024 rules; each mirrors a line of systems/sef-2024/
        __init__.py     encherir(donne): simulates the auction for all four players (legality
                        checked), generic contract placement, Blackwood 3041
                        (chelem(): slam check before any game bid, 31+ with a fit, counted by valeur_fit: short suits count for the
                        short trump hand and when partner has shown as many trumps (5+), the long hand counts void 3, singleton 1; invitations: shape counts with an unshown fit, vulnerable
                        accept one point lighter and judge a wide range on the total with partner; from 28 with a fit shown by both, control
                        bids first: suite_controles, keys at 29+ with every suit controlled; soutien_lent, a forcing 3M, shows
                        the fit below game; avant_3sa, a cue-bid asks for their stopper before 3SA; instead of 3SA, a fit of 8+
                        in partner's minor and 29+ together bids 4 of the minor, forcing, then controls: FIT_MINEUR); contracts may be
                        doubled ("3♦X"); raises NonCouverte rather than guessing. A 4SA the player makes in Jouer, once a suit
                        has been named by both partners, is read as Blackwood 3041 for it (couleur_fixee; the robot used to pass it,
                        2026-11-12); without one, after a natural suit (relays, Stayman and texas answers, the 4th suit and cue-bids skipped) and a partner who has not limited their hand (no limite / invite / conclusion bid, no natural SA), it is Blackwood 3041 on that last suit, robots and player alike (couleur_sans_fit, BLACKWOOD_SANS_FIT, à confirmer, 2026-11-18: the robots then make no quantitative 4SA there but bid 6SA from 31 points together, SA_BLOQUE_6SA: +44 / +47 IMP on 2 × 20 000 deals, −151 / −116 when they stayed in 3SA); after a natural SA, a texas included, it stays quantitative. The player's 5SA after their own Blackwood asks for kings outside
                        trumps (nature "rois"): partner answers by steps, 6♣ 0, 6♦ 1, 6♥ 2, 6♠ 3 (sef2024.reponse_rois), and the
                        asker bids 7 with every king, else 6 (apres_rois; the Indice says so). LENT_PUIS_CLES: after its own slow raise the engine may
                        still ask for key cards (kept, +13 IMP on 40 000 deals); DIFFERE_PAS_ETABLI (fix the trump suit with 3M
                        before control bids after a fit différé, as a club partner would read it) is ON since 2026-11-17: +8 / +37 IMP
                        re-measured with banc_encheres.py (systems/sef-2024/a-faire.md); the human's side in Jouer always follows it (_HUMAIN). The expert's CONSIGNE rule 1 now asks for auctions a
                        club partner reads the same way (agree trumps before controls; a suit bid twice shows length)
                        Benchmark: 6-table random session (seed 2026) vs Claude's analysis —
                        stage 2: 18/24 make, 10/24 par, 4.4 IMP avg (Claude 22, 19, 0.6)
      simuler.py        fake Mitchell session (N tables, invented names) from a real .bws's hands,
                        saved as JSON tables; rapport.sh accepts it like a .bws:
                        python3 -I src/outils/simuler.py source.bws 12 sortie.json
                        New random deals (double-dummy by endplay/DDS, in .venv only;
                        auctions by the engine with ±1 point of judgement per player,
                        leads by simple French rules, tricks near double-dummy):
                        .venv/bin/python -I src/outils/simuler.py --aleatoire 12 sortie.json [24] [seed]
      jeu.py            lead, defence and play plan without Claude, played at the table: French lead
                        rules (reading the auction: partner's suit, opponents' suits); the lead comes from
                        the rules alone, never a double-dummy simulation: an exception is a rule placed
                        higher in entames.yaml. plan_de_jeu sees only declarer, dummy, the lead and the auction: sure
                        tricks, losers on normal splits, finesses and what must be true for them (never
                        the defenders' hands). The real deal's double-dummy is only in apres_coup, added
                        to the comment. rapport.py adds them to the
                        automatic analysis for the engine's contract; its rules are written
                        in systems/sef-2024/entames.md and systems/technique/jeu-de-la-carte.md.
                        couleurs_nommees (2026-12-08): the Drury 2♣ (a passed hand over a 3rd/4th-seat 1M), the Roudi 2♣
                        and the 3e couleur forcing (1♣–1M–2♣–2♦, 1♦–1♠–2♦–2♥), opponents silent, name no suit, nor
                        do opener's replies to them (Drury 2♦; Roudi 2♦/2♥/2♠; the 4e couleur 2♥/2♠/3♣ after the 3e
                        couleur), each only while the session's system plays that convention (encheres.convention_active).
                        Before, the lead rule counted them as natural: it led ♠4 from A64 on 06/12 deal 1 to avoid the
                        Drury « clubs », and ♥5 instead of ♦RDV92 on 07/12 (3e couleur) deal 4; the expert corrected
                        both by hand. Still open: the rule leads fourth best into a suit dummy or declarer bid naturally
                        (07/12 Roudi deal 5, 3e couleur deals 2 and 8); the expert overrode those too
      comparer.py       the -comparaison PDF, « Le Coach face à l'Expert »: the program (called « Coach » throughout, never
                        « Standard », 2026-11-10) vs Claude per deal, judged double-dummy, Expert always first.
                        Summary: same contract n/N and the Standard's IMP against the Expert first, par only as a
                        secondary table (par includes doubled sacrifices; a grand-slam par counts as the small slam,
                        par_pratique, shown "7♥ Sud (6♥)"). Then two tables like the summary page of
                        the reports: contracts (only where they differ; Standard red when higher than the Expert's on the
                        same side, blue when lower; each with its double-dummy result =, +1, −1; IMP the Standard
                        gains or loses against the Expert, bold when it gains), then leads (same declarer and
                        denomination, yellow when different); then auctions side by side where they differ (label and
                        Standard's contract in the same red/blue), the first differing call boxed, that player's hand,
                        the engine's reason (recomputed by encherir) and the Expert's notes
      bilan.py          a developer's tool, run by hand only (off the app and no longer built after each comparison, the
                        user's choice 2026-11-10): rapports/bilan-encheres.pdf: every session with both analyses, IMP the Coach loses by
                        session, by kind (missed slam, game too many…) and by the stage where the auctions part
                        (opening, response, rebid…), then every differing deal, costliest first:
                        .venv/bin/python -I src/outils/bilan.py
      expert.py         (src/outils/, 2026-12-05) a developer's tool for writing the expert analysis in Claude Code from the
                        « Préparer pour l'expert » file (<séance>.ai.json), so the expert writes only its own text. Before it,
                        each session rebuilt throwaway scripts in the scratchpad (the user asked why). Three commands:
                        voir (each deal readable, tables, double mort, par, the coach's analysis, and for the coach's contract
                        the declarer's tricks after every lead; the title shows the session's system and the conventions it
                        switches off), dd (a double-dummy position after given cards: the side to move's best cards and
                        tricks), encheres seance.ai.json n [calls…] (the robots' auction in the session's system after the given calls,
                        each call with its reason: how the system reads a sequence the expert wants to recommend; added on the
                        27-deal SEF simplifié session of 04/12/2026), construire seance.ai.json texte.py [sortie.json] (texte.py defines D = {n: dict(enc, notes,
                        entame=("E", "♣4"), defense, plan, comm)} with the expert's words only; the tool copies the hands,
                        puts the coach's defense / plan before « <br/><b>Avis de l'expert :</b> », takes title and
                        "systeme" from the coach's analysis (sef-simplifie → « Système SEF simplifié »), and checks each deal:
                        the grid (dashes before the dealer, rising bids, doubles, final passes), the lead from declarer's left
                        with a card of that hand (as importer_expert does), the lead against entames.yaml's rule, cards
                        written without their suit symbol, program file names in member text, conventions the system's
                        « sans: » list switches off (a note to reread), and the double-dummy tricks after the lead. Any
                        fault writes nothing; a passed-out deal with no defense / plan text gets no empty « Avis de l'expert »; otherwise <séance>-expert.json beside the .ai.json. Why the system check: the
                        03/12/2026 session was SEF simplifié, the pasted prompt said SEF, and the first analysis named Landy
                        and the strong minor transfer (both off there). tests/test_expert.py.
      edition.py        sessions made in Bridge Coach (source "saisie"/"entrainement") are edited in the Donnes tab, deal by
                        deal: a deal shows as a page with "Modifier la donne" (editor; "Terminer" goes back), new or unfinished
                        deals open in the editor; a deal with an expert analysis asks first (a_analyse_expert), and changing it
                        sets that deal's expert entry aside (oublier_analyse: the file is first copied to versions/, the other deals keep theirs).
                        nouvelle_seance (« Entraînement du mardi 3 novembre 2026 », file 2026-11-03-entrainement.bc.json, -2 if
                        taken: donnes.nom_entrainement → fichiers.entrainement, themes added to title and name), ajouter_donne, poser_couleur (one suit, typed A R D V X
                        or K Q J T, saved at once), completer_au_hasard, regler (dealer, vulnerability), supprimer_donne
                        (renumbers; the standard analysis follows). Since 2026-12-13 an imported tournament (edition.importee:
                        not a MODIFIABLES source, not a copy) shows a lock in the Donnes sidebar (navigation.verrou_tournoi:
                        « Tournoi importé », « Déverrouiller » with a confirmation dialog, « Verrouiller »); edition.deverrouiller
                        sets fichier.deverrouillee (kept on re-import, which brings back the played deals), saves a version
                        first and writes the journal; modifiable() then allows it. Unlocked, supprimer_donne keeps the board
                        numbers (no renumbering of played boards) and « Réorganiser les donnes » is hidden; the delete
                        confirmation says so (editeur.demander_suppression). Unfinished deals are saved with "a_completer"; dm, par
                        and points come once 52 cards are placed. Every save first copies the file to versions/ (at most one
                        copy per 10 minutes, 20 kept; restaurer). rapport.py leaves unfinished deals out of analysis and PDFs
      jouer.py          the Jouer tab's logic: default seat (declarer of the Expert's, else Standard's auction), legal calls,
                        avancer (encherir with imposees = the calls made, arret = the player's seat: stops there with the
                        system's call as the Indice; a call the engine would not make is read by encheres.interpreter from the
                        rule file (the first rule for that call whose seat, sequence and vulnerability allow it, never the
                        player's hand: regles.Condition.possible, 2026-12-19, after 2♣ read as Drury from an unpassed hand), else as natural), comparer (contract, double-dummy result, IMP for the player against the
                        Expert / Standard, first differing call), attempts saved in <name>-jeu.json beside the session; the deal as left (seat, calls, cards played, claim) in its "en_cours" (garder_en_cours / en_cours; app: jeu_garder after every call and card, jeu_reprendre replays them; Recommencer les enchères / Reprendre le jeu de la carte reset; a seat change in Options clears them). A new bidding card slides in from its player's edge (arrive-bas/haut/gauche/droite, timed by jeu["arrive"] so redraws continue it); piles start at a fixed point so earlier cards never move. The bidding box's front row: Passe, X, XX, Stop (practice: a jump without Stop, or Stop without a jump, gets a note; saut), and Alerte placed by the player before their own artificial call (2026-11-11): jeu_annonce re-bids with the call, and when encherir marks it « alerte: oui » (regles.yaml, "alertes") without the Alerte card placed, the call is taken back with a message; the robots' alertable calls since yours are listed under the box (alertes_vues); Indice sits under the box on the left, its text just under it, and a second click hides it; Stop and Alerte sit in the box's front compartment on a second row under PASS X XX, Stop outlined in white to show on the red box (2026-11-11)
      demo.py           the Jouer tab's « Démonstration » (for a class on a big screen; app.vue_demo, mode saved in etat.json
                        mode_jouer): Demo(d, analyses) holds the recommended auction (Expert, else Coach, else the engine) with the
                        meaning of each call (encherir explications), then the robots' play at all four seats, one card at a time
                        when the teacher steps forward (calculer, carte.Partie.carte_robot, thoughts kept); position(j), dm(j)
                        (each playable card's tricks for declarer, double dummy, at any point; since 2026-11-18 app.demo_fond plays the whole deal ahead in the background as soon as Démo opens, one card at a time under Demo._verrou, so ▶ no longer waits: real computing, done earlier, no pause added), essayer(j, carte) (« et si… »: the
                        teacher plays another card, the robots carry on from there). Data only, no screen: a later web version
                        (students answering a quiz on their phones, the user's long-term plan) can serve the same steps.
                        All four hands open, your seat at the bottom as in Jouer and Revoir (siege_pour: the saved game, else the Options choice; declarer when unknown); dummy is never at the bottom: from the lead declarer takes it and the table turns half a turn as in Jouer (demo_bas_vu, jeu["tourne"]), kept tricks before each player as in Jouer (plis_gardes; also in vue_revoir), a void suit's symbol in pale grey everywhere, where a card's suit would sit, under an invisible rank, so it lines up with the other suits (.carte.vide, 2026-11-13); the controls (Jouer | Démo, then ⏮ ◀◀ ▶ looking exactly like Jouer's magneto: start, one step back, one step forward; during the auction only the grid on its white card
                        with the meaning bubbles (no contract, counter, Double mort or step text: the user, 2026-11-11; the Expert's notes and the
                        Double mort switch come at the end of the auction); during the play the same grid stays open (it gives the contract; no separate contract line), « Pli n · carte n », Double mort,
                        the current step's explanation) in the right sidebar; ← → and PageUp/PageDown on the keyboard
                        (demo_touche); in the play ▶ (filled) plays the next card and, when it is your side's (bottom player or partner, jeu["demo_bas"]) and the trick goes on, the opponent's card after it (an opponent's lead alone: W | N E | S; the user, 2026-11-13: fewer clicks but not the whole trick; Revoir's ▶ still plays the whole trick), and a light › one card
                        demo_arrivee (2026-12-28): in Revoir the card just shown slides from its player's edge, as pli_en_cours does in Jouer, only
                        after one step forward; without it the opponents' cards (hidden hands: no known place for JS_GLISSE) just appeared.
                        (demo_pli; in Revoir too, revoir_pli; no added pause in Démo or Revoir, pauses are for Jouer only; a finished trick in Démo stays on the table while the teacher talks about it; the next ▶ or › first ends it as in Jouer (the winning card glows 0.35 s, the four cards fly to the winner: demo_ramasser), then plays on; → the trick, Maj + → one card; the user, 2026-11-13: less clicking); during the
                        auction ▶ is one call; double-mort counts as badges on the cards' top corner (marques_dm, .carte .dm). tests/test_demo.py
                        Changing deals (navigation.pour_jouer, 2026-12-28): in a training session, from a deal already played (« · jouée ») in Revoir
                        or Analyse, a deal not played opens in Jouer, not to give away its auction; from a deal not played the mode stays: the
                        teacher goes through the deals in Revoir in class. Tournaments keep the mode. Site: views._entrees_donnes (not in a lesson).
      quiz.py           the quiz in Démo (2026-11-16, the user: inside Démo, not a new menu; a full-width « Faire un quiz » /
                        « Quiz : activé » button under Jouer | Revoir | Démo, app.bouton_quiz, 2026-11-17: a switch above the table went unseen; etat demo_quiz): question_entame(m) for a demo.Demo is plain data (pas = the end of the auction,
                        siege = the leader, voit = only their hand and the auction, question, choix = one card per suit, the
                        rule's card in its suit, reponse = the card Démo then leads, explication, lecture), so phones can be
                        served the same later; apres_coup adds each choice's defence tricks double dummy, only after the answer.
                        app: quiz_de, quiz_en_attente (the leader at the bottom, other hands face down, no Double mort until the
                        answer), quiz_panneau in the right sidebar (a click marks the class's answer), ▶ / → at the question
                        shows the answer first (quiz_reveler), ⏮ asks it again. Since 2026-11-18 several questions per deal
                        (quiz.questions: questions_encheres, at most two close bidding decisions, a call of the recommended auction for
                        which the engine says another « convenait aussi », the recommended call and the other as choices; then the lead):
                        app quiz_liste / quiz_de(m, k) (the first question not yet passed) / quiz_reveles (ids) / quiz_choix (id → choice),
                        quiz_bas (the leader stays at the bottom), the table open when the deciding player sits on a side. Help « Un quiz
                        pour la classe ». Next: hard cards, the teacher's choice of questions in Donnes. tests/test_quiz.py
      classement.py     the tournament replay scoreboard (Jouer tab, sidebar entry « Classement » under Options, 2026-11-11;
                        app.page_classement): for each deal the latest finished attempt in <name>-jeu.json (card play to the
                        last trick, "levees", or a passed-out deal; bidding alone does not count: fini, dernier_fini), the score
                        from the tricks really made (not double-dummy) seen from the seat played, then its MP % against the
                        club tables (pct_face, as comparer.pct_face_aux_tables) or IMP against their datum (session.marque);
                        the session line (mean %, or IMP total and per deal) ranked among the pairs' official results
                        (paires[].pct / .imp, else from the tables; IMP ranked per deal played), « Vous : 54,2 % — 3e sur 11
                        paires »; deals not replayed are listed, not counted (provisional ranking). The page: that line in
                        large type on yellow, a row per deal (click opens it), then the pairs with you in place. The deal list
                        marks « · jouée » (finished) or « · enchérie ». Until every deal is replayed (cl["complet"]), « Vous » is left out of « Les paires du club » and ligne_seance gives no rank (2026-11-22, the user: « 1er » after 2 deals of 20, one of them +12, against the pairs' averages over 20 misled). tests/test_classement.py
      carte.py          card play in the Jouer tab: Partie (coups.Position, lead from the rules, legal cards, tricks, claim
                        checked double-dummy; 2026-12-17: when the player is the leader, the hint and the coach's card
                        (carte_defense, no card played) are the rule lead self.entame too, with its rule's reason in
                        pensee["entame"], never the imagined worlds: the site's lesson 9 showed ♥K from ♥ARVX3);
                        Partie(humain=seat): the player holds declarer and dummy, or one defender (en_defense; the
                        player then leads himself when on lead, the program plays declarer and dummy through indice() = lignes._carte and
                        partner through carte_defense; carte_robot, au_joueur). Thoughts: each robot card records Partie.pensee (seat, card, the scores of every legal card in its imagined
                        worlds from carte_defense / lignes._carte details, and its beliefs: croyance = modele.Modele.pensees from its
                        seat, kept and updated); your cards are recorded too; texte_pensee turns one into French (why this card,
                        the alternatives, what it believes); avis_programme: what the program would have played in your place.
                        The app does not show robot thoughts while you play (as at the table: the user, 2026-11-11), saves them with the deal (en_cours "pensees"), and
                        Revoir (the third mode, in the mode badge at the top of the sidebar, tete_donne/mode_de; greyed out until the deal has been played to the end, donne_jouee) replays your own deal card by card (vue_revoir) with the same ⏮ ◀◀ ▶ buttons, the robots' thoughts as commentary; « Rejouer la carte » dropped (2026-11-11). Signals (carte.SIGNAUX; the user's system, 2026-11-11, written in entames.md and coded once in src/signaux.py, used to give and to read): among cards equally good in its
                        worlds, a defender signals (Partie.signal): pair-impair as its first card on partner's lead (odd: continue; even: switch, high even = the higher of the two other suits, low = the lower; 7+ high, 6- low), suit preference on discards (discard a suit you don't want, high/low for the other two), count when declarer leads, never in trumps. What it wants comes from its imagined worlds, not an honour rule (Partie.voeu: partner on lead at the start of the trick, best lead per suit double dummy). « Continue » (an odd card) only when replaying the suit is really best (MARGE_CONTINUER 0.05; 0.25 said « continue » on near ties, deal 5 of 13/11; essai_defense 600 deals: identical results, signals being only among equal cards); general rules first (regle_signal, REGLES_SIGNAL): dummy keeps the suit's master card or will ruff the next round → switch (even card); partner's A/K with our next honour, or a doubleton we will ruff → the reason for « continue »; the Indice and Revoir explain a signal as a teacher would: the kind of signal the situation calls for, what it asks and why (explication_signal; the table « Quel sens a cette carte ? » in entames.md; 2026-11-14). On lead, among equally good cards, it follows partner's last request (Partie.demande; pensee « suit »). The model reads the same meanings (modele.signaux_vus with the suit led, signal_plausible: the spirit on the imagined hand, EPS_SIGNAL) and its beliefs list them (« Est a fourni le ♥7, impair : il demande de continuer à ♥ ») ; carte.sens_signal words them in thoughts and the end-of-deal summary. essai_modele.banc_signaux, 240 deals against a double-dummy declarer: old
                        defence 9.59 tricks / 54 sets, model + signals 9.52 / 53: kept for the commentary and for you (signals cost
                        nothing: only among equal cards), and carte.MODELE was left off then; it is on since 2026-11-11, measured against our own declarer (essai_defense.py). analyse_jeu reviews the play double-dummy (cost of each
                        card, squeeze / mise en main / laisser-passer found or missed); resume_donne writes the end-of-deal summary
                        shown under the result. The robot declarer announces its plan with its first card (jeu.plan_de_jeu,
                        declarer's view, no simulation; pensee "plan", in the thoughts, replay and summary); at each trick it leads,
                        it plays 8 of its imagined worlds on double-dummy from the real position (coups.coups_a_venir) and says when
                        the rest passes through a squeeze or an endplay in a third of them or more (COUPS_A_VENIR). Its play already
                        follows such lines when its worlds agree; 24 worlds a card instead of 12 (MONDES_DECLARANT) gave +0.02 trick
                        and one contract in 120 deals, not kept. In defence the app draws dummy on the table at the side,
                        one row per suit overlapping like a hand, highest card toward dummy, trumps on dummy's right (mort_etale cote, table sur_table); the table is then a rectangle of the same height, wider by dummy's empty outside column (LARGEUR_TABLE_LARGE = COTE_TABLE + 84px); COTE_TABLE leaves room for a hidden hand above and yours below, so nothing shrinks at 1200×850. Defence like lignes.py from the defender's
                        seat: 16 worlds of the two hidden hands true to the auction (lire_encheres), cards played and shown voids,
                        solved double-dummy, the card that sets the contract most often (then most tricks, then the lowest). Classic habits (Partie.habitude, HABITUDES: second hand low, third hand high with the cheapest card that does, cover an honour with an honour but not the first of two touching honours led from dummy) only choose among cards the worlds rate nearly equal (same sets, at most TOLERANCE_LEVEES = 1/16 trick less a world): habits are not always right, the worlds overrule; mid-play leads take the top of a sequence (SEQUENCE). Both neutral on the bench (2 × 600 deals), kept for natural play and thoughts that name the habit. Written but off, no gain on 600 deals: more worlds on hard cards (MONDES_DIFFICILE), suit preference when giving a ruff (PREF_COUPE), the model reading touching honours (modele.LIRE_HONNEURS, phrase_honneur).
                        Bench vs a double-dummy declarer, 40 fresh deals: lead +0.23, defence +0.20 trick per deal (without the
                        auction +0.30). Indice: lignes._carte. The app adds a thinking pause to every engine call and card (reflexion: 0.9 s, 1.5 s at the 3-level or for a double, 1.9 s at game level, 2.6 s for a slam, +1.3 s when the rule's text says another call fitted too; cards 0.4 s when forced, 1.3 s to lead a trick, 0.8 s otherwise, +1.4 s when Partie.difficile: the best card beats another real choice in only a few of the imagined worlds)
      lignes.py         simulated declarer: at each card imagines 12 worlds true to the auction, lead and play,
                        solves them, keeps the card that wins most often (ties: the safe card — draw trumps, don't ruff —
                        only while the defenders may hold trumps; after that the most tricks, so dummy ruffs losers:
                        +0.14 trick a deal on 120 fresh deals, 2026-11-09); never sees the defenders' hands
                        of the deal played, defence double-dummy. analyser() runs it on 40 imagined deals: make
                        rate, order of the suits, what decides the contract (a split or a missing honour),
                        finesses taken, ruffs before trumps; plan_de_jeu follows these for its steps.
                        PARALLELE is switched on only by rapport.py (spawn re-reads the running script:
                        keep a __main__ guard); one Pool per run, falls back to plain play if it fails. Each worker
                        takes about 0.7 GB (the solver): nb_processus() leaves one core and 4 GB free, and since 1.17.1 counts only the memory available now, less MARGE_LIBRE 2 GB (a Windows PC with VS Code open was at 97 % and swapping with 6)
      banque.py         the reserve of theme deals (2026-12-29, planning/2026-12-29-reserve-de-donnes.md): banque/<theme>.jsonl, id = md5 of
                        donnes.texte_de. donner() wraps donnes.chercher_cas: LENTS from the reserve first, others when the search fails (40 s).
                        choisir() turns the table so dealer and relative vulnerability fit the number, and checks the theme's test again (rules
                        change). « souple »: fits only donnes.SOUPLE
                        (a squeeze nothing announces), served last. Ids already given: banque-prises.json beside etat.json (desktop), Donne.exemple["banque"] (site).
      modele.py         the model of the hidden hands, from one seat (declarer or a defender): Modele(d, seat, calls, cards played,
                        dummy). Imagined deals (known cards in place, shown voids respected, loose prefilter jeu.lire_encheres),
                        each weighted: the engine re-bids it with the real calls imposed (encherir returns "ecarts")
                        and every hidden player's call our system would not have made, passes included, multiplies the weight by
                        EPS_ENCHERE; the lead rule must give the card led (EPS_ENTAME). Draws until EFFICACE deals count. Tried
                        and dropped: a milder penalty for calls the system named as possible too, softening the weights. prediction(): H range, length distribution per suit, place of each A R D V X 9; pensees(): the same in
                        French; suite(cards): updated card by card from the same pool (0.07 s a card). carte.MODELE switches the
                        defence's imagined worlds to it: ON since 2026-11-11 (against our own simulated declarer, src/outils/essai_defense.py, 598 fresh deals: +0.135 trick a deal ± 0.037 and 216 sets instead of 201; signals alone, without it, 0.00; against a double-dummy declarer it had shown only +0.03, since nothing can mislead or help there), about 0.2 s more a defender's card; carte.MODELE_DECLARANT feeds the simulated declarer's worlds from it (True: once after the lead; "suivi": refreshed
                        every card); off too: 240 deals against a double-dummy defence, +0.05 trick a deal, the same contracts made
                        (essai_modele.banc_declarant)
                        Since 2026-12-28 (Donne 5 of a slam session: 1♠ – 2SA – 3♣, a control with a void, read « clubs » by jeu.lire_encheres):
                        when 3000 draws give fewer than 5 deals, the simple reading loosens (points only, then nothing) and the auction
                        rebid by the engine does the sorting; before, the defender imagined no deal and played their lowest card without thinking.
                        _tirer puts a suit shown void at once in the other hidden hand. Switch: modele.DESSERRER. Same accuracy on random deals
                        (24 deals); on slams, 2 defenders in 32 were blind, now none. essai_defense variants « serre » / « actuel ».
      essai_modele.py   bench of modele.py: random deals (engine auctions, random play) and the real 23/10 auctions (banc_reel),
                        Brier score of honour places, error on lengths and H, against no information and the old filter;
                        banc_defense: the same deals defended with and without the model against a double-dummy declarer
      competition.py    « Décision compétitive » in the coach's notes (2026-11-22, a member: the analysis looked for the best
                        contract more than for the right defensive contract; « quand défendre, contrer ou laisser jouer »).
                        Wherever both sides name a suit: the defending side's player right after the final contract, and the
                        playing side's player who bid it when it is the cheapest level over theirs (a jump is a raise, not
                        competition). Options: passe, contre (penalty only from the 3 level, PALIER_PUNITIF), and the cheapest
                        level in the side's last suit where the decider holds 3+ cards; over their game our bid counts
                        doubled. Weighed on 40 hands imagined around the decider's hand, drawn from what each player showed as
                        the robots read it (encheres.montre, a field added to encherir's result: the rules' ranges, never the
                        real hands; donnes.mondes_vus's jeu.lire_encheres missed a 4♠ raise at 18+ and made 4♠ fail), points
                        -2/+1, minimum lengths; double dummy in those hands, the auction assumed to stop there; IMP
                        against the coach's call (« mieux » for match-points). rapport.encheres_auto(d, marque) appends the
                        sentences; ~0.5–1.5 s per competitive deal. On 20/11 it disagreed with the robots on deal 9 (pass over
                        West's 4♥, double +2.9 IMP) and deal 17 (the 5♥ sacrifice costs 7.5 IMP against passing): logged in
                        a-faire.md 3.4 for the bench, robot rules not changed here. tests/test_competition.py
      coach.py          « Le conseil du coach », the program's own advice at the table, never the real hidden hands nor
                        double-dummy: conseil_plan (declarer's view through modele.Modele with the lead and dummy: the
                        defenders' points from the auction, each finesse of jeu.impasses with its chance from the auction
                        — take it at 65 %+, look elsewhere at 35 %-, else keep it for last —, where missing honours
                        lie, the danger hand at SA up to 3SA), conseil_troisieme (2026-11-22, a member: defence beyond the lead, hidden cards: third hand at trick 1, played by carte.Partie as in Jouer: the rules' lead, dummy's card chosen by declarer, then carte_defense on what third hand imagines, its habits and signals, worded by carte.justification; nothing when forced or when the cards are equal without a signal; then _deuxieme_pli: declarer's card, and whoever won trick 1: a defender reads partner's signal (carte.Partie.demande, signaux.phrase) and plays the robots' card with its reason; when declarer wins, what the leader keeps from the signal for later; trick 1 is always described when trick 2 says something (2026-11-22: a first version never laid down third hand's card, so trick 2 never showed); _compte, the defender on lead at trick 2 (2026-11-22): on the hands he has just imagined (Partie._vus_mondes) minus trick 1, endplay.dds.solve_board on the 12-card position (calc_all_tables needs full deals: it gave 14 tricks) compares the defence's tricks now with its tricks once declarer or dummy has the lead: « prendre ses levées tout de suite » when losing the lead makes the contract in 25 %+ of the hands (URGENT), « défense passive » when it costs nothing in 85 %+ (PASSIF), nothing when the contract makes in 85 %+ (ESPOIR) — a first measure, declarer's tricks once in, said « encaisser » everywhere; on 20/11, 5 deals urgent, none passive; _changer (2026-11-22): continue the lead suit or switch, from the scores carte_defense already keeps (defeats per card over its 16 imagined hands), best card per suit; a sentence when the best suit beats the others by ECART_COULEUR (3) hands or more, followed by the habit for the card within the suit; on 20/11 deal 7 « Changer pour ♦ » (5 against 1), deal 19 « Continuer à ♣ » (6 against 2). None of this changes the robots' play: it words what carte_defense already computes; ~2 s a deal; placed after the lead's reason, before conseil_defense; the same day, carte.explication_signal said « nombre pair » for « parité impaire » because « impaire » ends with « paire », fixed), conseil_defense (prose from the leader's seat after dummy: the count; don't give
                        dummy a ruff in the lead suit after the top cards; at SA keep running the long lead suit and
                        keep the entries; a race when dummy has a 4+ suit whose tops declarer's side probably holds
                        (model, 1.7+ of A K Q): switch at once to the best sequence; else trumps against ruffs, or wait),
                        conseil_encheres (the engine's close decisions; not used in the standard analysis, whose notes
                        already say « … convenait aussi »). Finesses the auction does not place are one sentence, left out
                        when the plan says the contract does not depend on a finesse (a deal stays within two pages). tests/test_coach.py
                        2026-11-19, from the expert on the Beaujolais session: « Il faut trouver les X n-m » is said only
                        when the split changes the suit's tricks (jeu.sans_partage compares the even split and all cards on
                        one side: ♥RX6 face à ♥DV needs no 4-4, deal 3); at SA no finesse advice in the suit the defence
                        led (deal 13); at SA the declarer who plays last on the lead with the second card of the suit
                        (♥RV, the ♥A outside, at least two cards) counts a sure trick there (jeu.compter_plan; deal 22:
                        8 → 9 tricks with normal splits, the two finesses no longer « il faut »). Not changed: the
                        trick-one card (coups.premier_pli, chosen by double-dummy simulation; deal 5's ♦D from ♦D65 ties
                        with the small card there), and setting up a suit whose entry is with the danger hand (deal 4).
      essai_defense.py  bench of the defence against our own simulated declarer (who cannot see the hidden cards): the same fresh
                        random deals played by each variant (sans: no signals; signaux; modele = base: signals read by the hand model; then base plus habitudes, sequence, menee, lecture, difficile, coupe, tout; flags on carte or « modele.X »),
                        declarer's tricks, sets, and the gain per deal with its margin: .venv/bin/python -I -X utf8 src/outils/essai_defense.py 600
      essai_jeu.py      bench: the simulated declarer on the real deal against double-dummy
                        (rerun after changing lignes.py; two sessions: 45 of the 52 makeable contracts; --aleatoire N for
                        fresh deals: 89 of 107, and the announced rate against the real result)
      coups.py          elimination at the table: jouer_ligne plays the strip and the plain line on
                        imagined deals (rules for declarer, double-dummy defence); the plan speaks
                        only if the strip clearly wins (jeu.cadre_elimination, phrase_elimination)
                        squeeze, end-play (mise en main), hold-up and duck found after the fact: plays
                        double-dummy lines and tests each position with the solver. Goes only in the
                        "Cartes vues" section, the last one of each deal (double-dummy of the
                        recommended contract, real finesses, coups; `vues` in the analysis)
      regles.py         reads systems/<system>/regles.yaml (bidding rules in French, T K C P,
                        ruamel.yaml): first matching rule per auction, French errors with line
                        numbers, examples checked as tests. Grammar: systems/grammaire.md.
                        `phrase:` (2026-12-13, the user: the coach's text as readable as the FFB booklets): a sentence
                        written by hand, or a list of variants, « Avec … (the hand) : … (what the call shows) ». Blanks
                        {H} {HL} {nP} {nC} {nK} {nT}, only before the first « : » (jouer.sens_public shows the rest to the
                        other players, without the hand; the loader refuses a blank after it). encheres.phrase picks one
                        variant per hand (crc32, so a report reads the same each time) and replaces the stitched text
                        (decrire_main, montre, the HLD count, the note). Our own words, never the SEF book's. Done: the
                        27 opening rules of sef-2024; next the responses, then the calls after a double.
                        The engine (encheres.encherir) asks the rule file first (openings, then
                        uncontested sequences of our side) and falls back to sef2024.py when a
                        sequence is not described. Covered so far: openings, responses to 1x,
                        1SA, 2SA, Stayman / transfer answers, opener's rebids (after 1x - 1y,
                        raises, 2-level responses, 1SA, 2SA, 3SA), responder's rebids after
                        opener's 1SA, raise, suit rebid, jump rebid or 2SA; direct overcalls
                        of 1x and 1SA; responder's bid after an overcall (raises, Spoutnik,
                        new suits, SA with a stopper), written once with relative bids (*U);
                        the overcaller's partner after a suit overcall or a take-out double;
                        balancing; after their 1x – passe – 2x, a strong hand (17+ H) doubles first, then bids its suit (+31 IMP on 20 000 random deals, 20 changed: 07/11 deal 24, 2026-11-10; leading the fit suit before partner's other suit was tried and dropped: neutral on the 348 real auctions); opener after an overcall (responder passed, or Spoutnik);
                        partner after our 1SA overcall; overcalls of weak twos and pre-empts; Drury (a passed hand's 2♣ over 1M in
                        3rd/4th seat: every rule now gets the seat, S 1-2 in a response = passed hand; SEF 2024 p. 20 since 2026-11-19: 3 trumps
                        or 4 without shortness, 11+ HLD; opener 2M weak, 2♦ ambiguous game hope, 3M slam try, 4M to play; after 2♦ responder
                        2M / 3M by trump count; +177 / +76 IMP; conventions/drury.md; 2026-12-06, the user's scan of « Les 20
                        conventions essentielles » ch. 9 (2022) against SEF 2024 pp. 19–20, the user: SEF wins, the book fills
                        gaps: a passed hand's 1SA to 11 H and no forcing 2-over-1, non-forcing new suit, 2SA four trumps + short
                        with the 3♣ relay, fit jumps, opener's natural GF suits after Drury, opener after XX and after an
                        overcall of 2♣; SEF's 3M pre-empt lost and was dropped; +100 / +87 IMP, a-faire.md; new noms « 2SA après
                        Passe », « Rencontre après Passe », « Couleur non forcing après Passe », cut in SEF simplifié; the
                        Drury theme (donnes.drury) also takes the 2SA and the fit jumps, and since the same day cycles through
                        donnes.CAS_DRURY by deal number: 2♣ then 2M, 2♦, 2SA, 2♣ then 4M, a fit jump, 2♣ then a forcing 3M or
                        new suit; at half the search time any of them will do (SOUPLE, drury_tout). 36 deals: every case found,
                        1.5 s a deal on average, 7.9 s at most (0.5 s before));
                        a « Troisième couleur forcing » theme (2026-12-07, donnes.troisieme, intermediate level) keeps deals
                        where the robots use the convention (« nom: 3e couleur forcing »); hidden when SEF simplifié is chosen;
                        16 deals: 0.2 s on average, 1.8 s at most;
                        2♣ – 2♦ – 2♥ – 2♠ (four spades) and opener's 3♥; responder after opener's 2SA answer to the 4th suit;
                        cue-bids showing support and strength (nature cue, atout = the fit; follow-ups in
                        encheres/__init__.py: reponse_cue, reponse_cue_intervenant, apres_mon_cue).
                        Two-suited overcalls (5-5, 8–18 H, alerted; the user's scheme, 2026-11-08): over 1♣/1♦ 2♦ = majors,
                        2SA = the two lowest unbid; over 1♥/1♠ the cue-bid = clubs + other major (Michaels), 2SA = minors,
                        3♣ = diamonds + other major; advancer picks a suit by strength; +0.61 IMP a deal on 20 000 random
                        deals (331 uses) against the old natural overcalls.
                        SEF 2024 chapter 10 (pp. 66–82, the user's photos, 2026-11-19; transcription in systems/sef-2024/ffb/,
                        ignored by git): each difference benched alone on 2 × 20 000 deals, kept when it gained (a-faire.md lists
                        all): 1SA overcall 16–18 HL without a five-card major; 2-level overcall six cards 11–18 HL; balancing 1SA
                        10–13 HL, 2SA 17–19; over 1SA Landy 2♣, 2SA minors, 3♣ natural (the 15+ penalty double kept: SEF's
                        « mineure-majeure » double lost); over a weak two 2SA 16–18, cue = minors, 4♣/4♦ minor + other major, suits
                        11–18 HL; over 3-level pre-empts suit 5+ 10–18, double 12–18 HL, 4SA minors; answers to a take-out double
                        jump 8–11; SEF's looser 1-level overcall, 7-card 3-level jumps, loser-limited Michaels, SEF take-out double
                        and SEF raises of an overcall all lost and were dropped.
                        Roudi (2026-11-19, « Roudi 3 réponses », SEF 2024 unchanged, details from « Les 20 conventions
                        essentielles », transcription in ffb/): after 1m – 1M – 1SA, 2♣ with 5+ in the major and 11+ H (or six
                        and 10); opener 2♦ no three cards, 2♥ three minimum, 2♠ three maximum (14 HL; after 1♥ à confirmer);
                        2♥ without a jump after 1♠ = 5♠ 4♥ weak; +12 / +32 IMP. conventions/roudi.md, landy.md, bicolores.md
                        (also pages of the Système tab). Drury stays as SEF p. 20 (the user, 2026-11-19: the book's version not used)
                        SEF 2024 pp. 8–29 (the user's scan, 2026-11-20; chapters 1–4 and the start of 5; transcription in ffb/,
                        ignored by git): each difference benched alone (a-faire.md lists all, +723 / +705 IMP in all). Kept: 1SA with
                        15–16 H and a 5-3-3-2 five-card major or a 6-3-2-2 six-card minor; Stayman 2SA = both majors, then 3♣/3♦ and
                        4♣/4♦ transfers; weak minor texas 2♠/3♣; 5-4 majors with game values bid Stayman, then chassé-croisé on 2♦;
                        1M – 3M accepted from 13 HL; Spoutnik from 8 HL; weak twos from 5 H; redouble 10+ H after their take-out
                        double, with the doubler's partner running (« (1x) contre (surcontre) »: without it the bench showed the
                        robots leaving 1x XX, a false +700). Dropped: the book's minor raises, 6m-5M minor first, Truscott, 3M
                        pre-empt after X, 2SA fitté, 3SA fitté, 4M pre-empt ≤ 8 H. The book counts a length point from the fifth
                        card; main.hl from the sixth; switching lost −507 / −224 IMP (every HL threshold is tuned to the old count).
                        The user's rule (2026-11-20): scans and transcriptions stay in ffb/; public files say the system in our words.
                        SEF 2024 pp. 30–49 (second scan, 2026-11-20): kept 3-level pre-empts from 4 H, 4-level pre-empts (eight
                        cards or 7-4, 5–10 H; test_sacrifice now imposes its 3♠), 2SA = 15–17 regular after 1M and a 2-level
                        response (+659 / +498 IMP). Pp. 50–65 (third scan: responder's rebids, slam bidding) mostly matched the file.
                        Pp. 82–85 (fourth scan, chapter 11): the lead card follows the book (entames.yaml gained « milieu » and « 3e »
                        in entames.CARTES; at SA middle of an honour third, R from ARV and D from RD with 4+ cards; at a suit parity:
                        lowest of an odd number, 3rd best of an honour fourth; partner's suit lowest of three). jeu.carte_dans and
                        carte_partenaire now read entames.yaml, so the lead quiz's other cards agree with the rules. The book's
                        signalling (count, attitude on A/Q leads, count discards) differs from the robots' (user's choice, 11/11).
                        Signals switched to the book's on 2026-11-20 (the user: « use the book … the book is just a brief summary –
                        we need to develop our method »; « signals comes down to conventions »): signaux.mode_entame decides the
                        meaning of partner's first card from his lead (SA: A/Q appel-refus, else count; suit: A/K appel-refus when
                        dummy has three small or is unseen, preference on dummy's singleton, else count); carte_appel (7+ =
                        continue, the lowest 6- = switch, None when no card says it), carte_preference, discards carte_defausse
                        (count from the least wanted suit with cards 6-, appel direct with a 7+ of the wanted suit when it is worth
                        a trick more, carte.URGENCE_APPEL). Read the same way (lire, modele.signaux_vus/signal_plausible,
                        carte.demande with dummy's holding at the trick). entames.md « Notre signalisation » is the method: the
                        book's rules, then our additions marked « (notre ajout) » with a reason. The convention card's default
                        signals are now « SEF 2024 » (fiche_conventions SEF_SIG, SEF_DEF; Pair-impair and Lavinthal stay options);
                        an old card that had saved « Préférence » keeps Lavinthal. The paragraph above describes the old method.
                        Slams (2026-11-20, a-faire.md « Les chelems »): opener answers partner's Spoutnik double only once (the
                        Spoutnik dispatch in encheres/__init__.py checks the opener has not spoken since; deal 839 had run to 7♠X;
                        test_jouer); SEUIL_ACCORD 31 (keys after controls). The trump-queen ask (DAME_ATOUT, apres_dame,
                        S.reponse_dame: the « couleur collée » after 5♣/5♦, sign-off at 5 after 5♥ when a key is missing) is
                        written and off (neutral on the bench). The book's 33 HLD slam threshold lost: at IMP 31 pays.
                        Evening (2026-11-20, a-faire.md): 2SA responses from the book (Stayman shifted, 4♦ majors, 3♠/4♣ minor
                        texas), the relay in the other minor after 1m–1M–2SA, the take-out double after their overcall of our 1SA
                        (+179 / +137 IMP in all). systeme_vue.regles_convention adds, under each convention page of the Système
                        tab, the sequences whose rules carry that « nom: » with their checked example hands (NOM_REGLES);
                        stayman.md, texas.md and systeme.md rewritten from the book. Fichier › Nouveau: the card is « Importer un
                        tournoi » (Bridgemate, feuille de route, FFB pages) and says to save the deal and pair pages and pick
                        donne01.html. The 19/11 expert analysis imported (importer_expert). Quoi de neuf 1.18.0 drafted, not published.
                        Expert analysis carries each deal's hands (« mains », copied from the session; CONSIGNE says so) and
                        importer_expert compares them card by card with the session (_cartes, the 10 as X or 10): a different hand
                        refuses the whole file, naming the deal and the seat; without « mains » it imports and says the cards could
                        not be checked. The hands are dropped before saving. Purpose (the user, 2026-11-20): write the expert
                        analysis on a session made from the .pbn before play, then import it into the session made from the .bws.
                        Over a weak two (2026-11-13, deals 5, 20, 29 of 12/11, each kept on 2 × 20 000 deals, a-faire.md): balancing
                        (2x – passe – passe) has its own rules, double from 10 H; the take-out double comes before a 3-level suit with
                        four cards in the free major; a strong doubler (18+, no 5-card major) after partner's minor looks for 3SA
                        (CONTRE_FORT_3SA, avant_3sa turns it into the stopper-asking cue); the player's own cue-bid after their double
                        asks for a stopper (nature demande_arret) and the robot answers 3SA with one. Answering a take-out double with no better call, the longer minor (the « meilleure couleur » fallback had diamonds before clubs whatever their length: deal 11 of 12/11; +55 / +15 IMP, 2026-11-13). After 1x (2y) passe passe contre by opener, responder may pass for penalties (PASSE_PUNITIVE, encheres.transformer: five cards in their suit, or four with two honours, behind the overcaller; deal 18 of 12/11, +106 / +157 IMP), and an answer to a take-out double never jumps in a three-card suit (sef2024.SAUT_4_CARTES, +30 / +27 IMP). Over a 3-level pre-empt, 3SA with a stopper in their suit, 8 playing tricks (`levees 8+`, five losers), 13+ H and no void or singleton (deal 24 of 12/11: the spade void keeps 4♦; +68 / +63 IMP). Balancing after the opponents stop in SA after an exchange (1♣ – 1♠ – 1SA – passe – passe): no 3 points borrowed from partner, who has shown nothing they could hold (RESERVE_SA, encheres.cote_defense; deal 2 of 13/11, a 9 H double ended in 3♥X −800; +357 / +511 IMP, 2026-11-13). After a 3-level jump overcall of our minor opening, 13+ H with a four-card unbid major doubles (Spoutnik) before the minor-fit 3SA or raise (deal 7 of 13/11: 4♠ instead of 3SA −1; +47 / +12 IMP; the same at every level with 10+ H lost −10 / −20, 2026-11-14). Opener whose partner passed, after their call (1♦ – passe – passe – (1SA)): 16+ HL, 5+ in the opening suit and a four-card unbid suit biddable at the 2-level names it (sef2024.BICOLORE_CONCURRENCE, nature bicolore); the passed partner raises it on DH plus one per trump beyond four, 9+ game, 6–8 the 3-level (soutien_bicolore; deal 22 of 13/11: 2♥ then 4♥; +66 / +73 IMP). Over our weak two (2026-11-14, section « 2M »): 2SA relay 15+ H with step answers (3♣ min poor suit, 3♦ min good, 3♥ max poor, 3♠ max good, 3SA AKQ), a forcing new suit (14+ H, 5+ spades over 2♥, a 6-card minor at the 3-level, no fit; opener raises with three cards or Hx, else rebids), and 3M as a pre-emptive raise with three trumps; +139 / +108 IMP (the 3M raise alone +106 / +90). After our cue-bid raise (1♥ (2♦) 3♦), opener counts shortness and a fifth trump (DH + 1 per trump beyond four, 14+: 3M, extras) and the cue-bidder with 16+ H asks for key cards (deal 32 of 12/11: 6♥; +6 / +46 IMP); three other fixes from the 12/11 expert review lost and were dropped (a-faire.md). After a transfer over 1SA, opener super-accepts (rectification fittée: 3♥ over 2♦, 3♠ over 2♥) with four trumps and 16–17 H, responder bids game from 5 H; +24 / +75 IMP. Tried and dropped: no vulnerable allowance when answering a quantitative 4SA (deal 26 of 13/11), −195 / −143 IMP at IMP; the engine does not know the scoring (a-faire.md). The sacrifice, « défense à la couleur » (encheres.sacrifier, SACRIFICE, 2026-11-18, à confirmer in systeme.md): when they bid a suit game or slam and our side named a suit with a known 9+ fit (mine + partner's shown length), not yet at the 4-level, favourable or both non-vulnerable (both vulnerable lost −86 IMP), the law of total tricks (our trumps + theirs shown, 8 at least) gives our tricks if they just make; one trick more down at the 5-level (SACRIFICE_PRUDENCE_5); the doubled set must cost less than their contract (valeur_contrat, chute_contree), and our defence (defense_main: AK 2, AQ 1.5, A 1, KQ 1, Kx 0.5, only the ace in our suit, + 0.15 per point partner showed) must fall 1.5 tricks short of setting them. The other side doubles any bid over its game (CONTRE_SACRIFICE, sur_manche) and, so doubled, never bids the same denomination higher; the sacrificer's partner leaves it. 4 × 20 000 deals: +494 / +356 / +521 / +383 IMP (sacrifices 83 deals, +203 IMP, 13 phantoms; the double +1 551 IMP: it punishes the engine's old runs over our game). tests/test_sacrifice.py. Two sections for one auction: the more specific
                        key (fewer M/N/x) wins over the generic one (regles.charger), else an error.
                        Responder after a take-out double is still the old code: a first rule
                        version (redouble, pre-emptive raise) cost 0.08 IMP on fresh deals
                        because the later rounds don't follow up those bids Keys put the opponents' calls in brackets ("1K (1P)");
                        the engine builds the same key at every turn (cle_regles). completer() adds the length a rule implies
                        without stating it (Spoutnik's free major, a repeated suit, a take-out double's majors). Check a change against the old
                        code on fresh random deals (simuler.py --aleatoire), not only the sessions
      entames.py        reads systems/<system>/entames.yaml: lead suit and card rules in the same
                        condition syntax (partenaire, adverse, sequence, honneur, tete AR,
                        longueur 4+, atouts 2+); jeu.entame_regle uses it, its old Python code
                        (entame_code) only if the file cannot be read; examples checked as tests
      banc_encheres.py  bidding bench (2026-11-17): the same random deals bid before / after a change (a flag NOM=valeur, or a
                        rules-file edit between two runs), each changed auction scored double dummy in IMP for the side that changed:
                        .venv/bin/python -I -X utf8 src/outils/banc_encheres.py avant.json 20000 11 ; … apres.json 20000 11 FLAG=True ;
                        … --comparer avant.json apres.json (about 15 s per 20 000 deals)
      reference_encheres.py (2026-12-28) reference deals: random deals bid by Claude in SEF, blind (« mains » shows one hand
                        per deal, shuffled, under a new code each round), written as systems/<système>/reference/*.yaml in
                        comparer_ffb's format. Each call where the coach differs has an « avis »: sef (the text is against the
                        coach), deux (both are fine: comparer_ffb counts it as the same), suite (follows an earlier one).
                        a_part: true (one deal in four) = never used to choose a rule. First results and what to correct:
                        planning/2026-12-28-donnes-de-reference.md
      comparer_ffb.py   (2026-12-13) the coach against the FFB's recommended auctions and leads (the Université du Bridge
                        booklets): systems/<système>/ffb/donnes-ffb/*.yaml (ignored by git: hands, the FFB auction from the
                        dealer, its lead; auctions only, never the booklet's text). Three scores: same final contract, the
                        coach's call at each turn of the FFB auction (the earlier ones imposed, encherir(arret=…)), the
                        entames.yaml lead against the FFB contract. -v lists each differing call with the coach's reason and
                        the player's « tableau du camp »; deal numbers, a .yaml path or FLAG=value as for banc_encheres. A
                        change is kept when it gains here and does not lose on the bench. First measure (séance 1 of the
                        Espérance hiver 2026 final, 18 deals): contracts 8/18, calls 142/168 (84 %), leads 9/17. Plan:
                        planning/2026-12-13-encheres-du-coach-face-a-la-ffb.md.
                        encheres.tableau_du_camp(m, part, eux) / tableau_texte: what a player knows after the auction (own
                        value, partner's shown range and lengths, fit, the pair's total, zone partielle / manche possible /
                        manche / chelem, stoppers in their suits, whether he is captain); from his hand and the auction only.
                        A diagnostic so far: no call reads it. Its first lesson: several mistakes are ranges never recorded
                        (deal 1: a jump answer to a double left at 8–40), not the evaluation. Same day, kept (bench +104
                        and +41 IMP): ZONE_DU_TEXTE (encheres.depuis_regles: a condition with no maximum takes the « A–B H »
                        written in montre, which is what partner reads) and INVITE_MINEURE_3SA (placer: a minor invitation
                        answering my takeout double, stopper in their suit, 25+ together: 3SA rather than 5m); séance 1 now
                        9/18 contracts, 143/168 calls. Tried and dropped: 4M with ten trumps after 2M (contre), INVITE_VUL=0
                        (systems/sef-2024/a-faire.md). The booklets are written for pairs (match points), the bench and the
                        expert for IMP: some differences (deal 4, stretching for a vulnerable game) are the scoring.
                        Decision (the user, 2026-12-13): the FFB decides, the bench guards. An FFB treatment the bench
                        finds slightly costly is kept, its regles.yaml `note:` says so to the player (first case: 4M with ten
                        trumps after 2M (contre), with CONTRE_SACRIFICE_POINTS = 18). Séance 2 (18 new deals): 9/18
                        contracts, 144/175 calls, unchanged by the fixes; its gaps are listed in a-faire.md.
                        Then INVITE_PRECIS = 3 (placer: partner's range three points wide or less, mine 5+: count the
                        pair's total; +267 and +307 IMP) and the « 2SA fitté » after an overcall on a major (SEF p. 21,
                        11–12 HLD only; +5 and +26). Then 3SA over a weak two with a long minor (SEF p. 78), the 4M barrage with
                        eight cards also vulnerable against not, and CONTREUR_SA (soutien_apres_contre: the direct doubler,
                        regular with the stopper, rebids 1SA 19–20 / 2SA 21–22 HL, SEF p. 77; not in reopening): all small
                        gains. Then séance 2's competitive gaps: the Spoutnik with five hearts (8–10 H), DEJA_PASSE (cote_defense:
                        the doubler's partner who passed over their bid does not come back at the 3 level under 10 H),
                        the 4th-hand double after 1x – 1y (SEF p. 68), PASSE_LIMITE = 3 (placer, in competition: partner who
                        passed when he could bid has at most his minimum + 3; +420 / +361), opener's 1♠ after 1m (X) 1♥ and
                        the section « 1N - 1C - 1P » after the double. The redouble of p. 73 first lost −118 / −197; kept
                        after three fixes (7–11 H and no five-card suit outside theirs; SURCONTRE_TRANSPARENT: cle_regles
                        reads their redouble as a pass when we opened; a section for the overcaller after it): −1 / +3.
                        Defence against barrages (SEF pp. 78–80 and a teaching book whose scan and private transcription
                        are in systems/sef-2024/ffb/defense-contre-barrages-*): the answers to the double of 2♥/2♠ with the
                        mini cue-bid 2SA and their follow-ups, the 3- and 4-level sections, the 2♠ overcall with five
                        ordinary spades, acceptance of the simple raise: +112 / +33 and +76 / +31. The book's 36 examples
                        are checked by ffb/defense-contre-barrages-exemples.py (private, 31/36). Both séances: 24/36 contracts, 306/343 calls.
                        The same day, four more scans of that book (ffb/defense-contre-1sa-*, ffb/defense-contre-ouverture-1-couleur-
                        partie1..3-*; each with a private summary and an examples checker, 25 random deals per hand, the most frequent
                        call; the book's yellow-highlighted pages are the author's advice beyond the SEF and stay out, listed apart as
                        AVIS_DU_LIVRE). Defence against 1SA: Landy and the rest counted in losers (`levees`), the SEF 2024 « mineure-
                        majeure » double kept by the user's decision although it bench −223 / −41 against the old penalty double.
                        Part 1 (overcalls): encheres.SA_SUR_MINEURE (after (1♣)/(1♦) 1SA, the rules of our own 1SA opening are tried
                        first: Stayman, transfers), texas from 2♣ after 1SA over a major, 1-level overcalls 9–12 HL only with a good
                        suit or an irregular hand, jumps six cards at 2 and seven at 3: +560 / +65. Part 2 (the takeout double, its
                        answers, the doubler's rebid, the answerer's next call): 14 sections written by a generator with the role
                        letters U Z Y (keys such as « (1♣) contre 1♥ 2♣ »); « (2x) passe contre » keeps its old section: +295 / +59.
                        Part 3 (two-suiters): at most six losers (seven for 2♦ over a minor, not vulnerable), the new condition
                        `couvrantes(XY) N+` (regles.py and systeme_vue: A K Q in partner's two suits, aces elsewhere) for the answers
                        to the minor two-suiters; the book's « couvrantes » answers to 2♦ and its « antipathie » for six-loser hands
                        lost on the bench and are not played: +68 / +29. Parts 2 and 3 together: +369 / +115. systeme_vue also renders honneurs(X)/H(X) with a role letter.
                        2026-12-19: the condition `as(XY) N` (regles.py and systeme_vue: the aces in those suits) for SEF 2024's
                        ace-showing answers to 2♦ (p. 34).
                        2026-12-20: `gros(XY) N` (the aces and kings in those suits) for the opener's answer to the 2SA relay
                        over a weak two (SEF 2024 p. 29: a big honour in a new suit).
                        Checkers: 1SA 20/20, part 1 34/34, part 2 81/81, part 3 35/35 (a-faire.md lists what is not done).
                        Both séances: 23/36 contracts, 302/343 calls. The engine keeps the auction in the global _SEQ.
      essai_encheres.py test bench: python3 -I src/outils/essai_encheres.py <name>.bc.json [deal…]
                        (contract reached, double-dummy, gap to par); rerun after any rule change
      fonts/            DejaVu fonts (macOS has none); build_pdf.py looks here first
    help/index.html     the application's help, in French, shown as a page of the window by the Aide button (top right, a blue
                        help icon; a hidden tab). Five categories, <h1 class="categorie"> (Démarrer, Revoir un tournoi, S'entraîner, Faire
                        cours, Réglages et aide: the program's three uses, the user, 2026-11-12), eleven topics, one page per <h2>,
                        written from what the user wants to do (fewer topics, longer pages, task-first, screenshots); the left
                        sidebar lists the pages under their category headings (categories_aide), a right column « Sur cette page » (sections_aide gives
                        (titre, html, [(ancre, h3)]); fixed on screen, page background, the section read is marked by JS_SUR_PAGE)
                        lists its <h3>. Numbered steps use <ol class="etapes">, tips <div class="astuce">. Screenshots in
                        help/images, served as /aide-images/ (img src="images/…"), click to enlarge. They come from
                        src/outils/captures_aide.py: headless Chrome through CDP (websockets, already in .venv), 1200×850 at 2×, on a demo
                        folder with invented players (simuler.py --aleatoire; never real sessions: the images are public on GitHub),
                        the page chosen through etat.json « page », demo paths replaced on screen; rerun it after a screen changes
                        Contextual help (2026-11-12): every <h3> has a fixed id; app.AIDE_POUR maps (tab, page or entry, detail)
                        to a section id, like a route → help-topic table; the Aide button opens the section of the page shown
                        (cle_aide, section_aide: the most precise key first), and titre_page puts a blue « ? » beside page titles
                        (event « aide »). tests/test_app.py checks every mapped id exists.
    src/question_expert.py « Demander à l'expert » (2026-11-12): in Jouer's right sidebar (during and after a deal: during it the green ✦ alone, beside Indice, its text in the tooltip; app.bouton_expert, 2026-11-13) and in Analyse,
                        one small .ai.json per deal in pour-claude/<file name>/donne-N[-apres].ai.json: a French instruction (be
                        « l'expert », a patient teacher; greet the player by first name and ask what they want to know), the deal,
                        auction and play, the system documents. During the deal only what the player sees (their hand, dummy after
                        the lead), never the hidden hands nor double dummy; after it everything (hands, dm, par, coach/expert
                        analyses, the tables). The app copies a one-line message (« Lis le fichier joint et suis sa consigne »),
                        shows a three-step window (Ouvrir l'expert, Montrer le fichier, coller) and opens the AI tool, adding the
                        message as ?q= for claude.ai and chatgpt.com. Réglages › L'expert: the tool's address (etat expert_url,
                        default https://claude.ai/new; also used by Analyse expert's steps) and the first name the expert may use
                        (etat expert_prenom, default the first name of « Votre nom »; the only name that leaves the computer, the
                        user's choice 2026-11-12). tests/test_question_expert.py
    src/fiche_conventions.py Système › « Votre fiche de conventions » (2026-11-12, in Réglages › Vous until 2026-11-16; reworked 2026-11-14): the partnership's convention card.
                        Its items and organisation follow the FFB « Feuille de prévisions » (the user's image, 2026-11-14; not its
                        layout on screen): FEUILLE = Ouvertures, Interventions, Flanc, each with sub-headings and keys, TITRE_FEUILLE
                        their labels there. The page is one long page with nothing folded (the user, 2026-11-14: no accordions): the
                        players (nom, prénom, IV each: nom1/prenom1/classement1…, prefilled when empty from « Votre nom » and that
                        player's partner in the open session, proposer_joueurs / partenaire_de / separer_nom; IV typed), the
                        competition level (NIVEAUX, printed only: the choices are the same at every level), « Préremplir avec les
                        choix standard (SEF 2024) » (tout_remettre, after a confirm dialog), the « Méthode de base » (item systeme,
                        default « SEF 2024 »), the Feuille, then « Le détail de la carte FFB SEF »: what the official SEF 2024 card
                        (feuille_sef.pdf) prints in addition (reste()), so the FFB PDF stays complete. SECTIONS (id, title, card column
                        resume | competitives | entames | conventions, items) + OUVERTURES (the verso table, keys ouv_<row>_<col>; mini
                        only where the card asks, cn on 1-level openings) hold every item once; AJOUTS / SUPPRIMES / DEPLACES (_ranger)
                        put the Feuille's own lines in the card section where the FFB card prints them. Item types: O(...) Oui / Non;
                        T(...) text; CHOIX turns most into choices (default label, [(short label, text on the card)]) shown as radios
                        with the meaning under them and « Autre… » for one's own text (app AUTRE_FICHE; autre()); C(...) « cases »,
                        several boxes at once (texas on 1SA / 2SA, forcing new suits, partner's answers to our 1SA overcall, and the six
                        FLANC lines, PLUSIEURS: entame, appel, défausse at SA and suit, which also take « Autre… », autre=True, the text
                        kept as an extra list element, libre_de; Bridge Coach's choice is the only one ticked at first; an old single
                        string loads as one ticked option; coches_texte prints them bold on grey with ☒ on the card and the partner
                        sheet: the user, 2026-11-14). The two-suited
                        overcalls are one line per bid (the user, 2026-11-14), as regles.yaml plays them: over 1♣ / 1♦ bic_min_2k (2♦
                        the majors), bic_min_2sa (the two lowest unbid); over 1♥ / 1♠ bic_maj_cue (♣ + the other major), bic_maj_2sa
                        (the minors), bic_maj_3t (♦ + the other major); the official sheet prints its one « Michael's Cue-bid
                        précisés / non précisés / Autre » line from them (michaels_feuille, the detail in Autre). Following the engine
                        (2026-11-14): rectif_1sa « Rectification fittée » under 1SA, Oui (4 trumps, 16–17 H; rectif_fittee under 2SA
                        stays Non); under « 2 majeure » the 2SA relay's step answers (ouv_2m_suite, Par paliers), new suit forcing
                        (chgt_2m_forcing) and soutien_3m (Barrage), all à vérifier as systeme.md says « à confirmer »; under Conventions,
                        after Blackwood, bw_sans_fit « 4SA sans fit » (2026-11-18: Blackwood 3041 after a natural suit, trumps the last
                        suit named; quantitative after natural SA; « à confirmer » in blackwood-3041.md, so à vérifier). A blank
                        cell is the choice « Rien de particulier ». Nothing on the Feuille needs typing and nothing opens empty or
                        « À convenir » (the user, 2026-11-14: « easy to fill in on the screen with all standard defaults already
                        selected »). Defaults are what Bridge Coach plays (systeme.md, entames.md, conventions/, signaux.py: signal on
                        partner's lead Pair-impair at both SA and suit, discards Lavinthal = its suit-preference discard); « à
                        vérifier » (a_verifier, POURQUOI) when incertain is True (the system says « à confirmer »), "ffb" (Bridge Coach
                        does not describe it: the FFB card's text) or "sef" (the SEF card plays it otherwise), until changed.
                        texte() is what the PDFs print. Players: joueur1/classement1 (the IV, indice de valeur)/joueur2/classement2.
                        Only what differs from Bridge Coach is kept ("valeurs": text, bool or list), with the names and « Nos accords
                        particuliers », in <working folder>/documents/fiche-conventions.json (in the backup); older files are read
                        as is (lire, _migrer: « joueurs » on one line, « conventions » apart, MIGRE for Oui / Non now choices or
                        replaced lines such as landy → def_sa_2t, RENOMME for renamed labels) and rewritten on the first change.
                        « Revenir à Bridge Coach » per line, « Préremplir » for all. Three PDFs, one button each with a line saying what it prints (the user, 2026-11-14: one
                        button for two documents confused them), written to documents/ and opened: pdf_feuille()
                        (feuille-de-previsions.pdf, 1 page, A4 landscape: the Feuille de prévisions laid out as the FFB's: _feuille,
                        cases_de: INTERVENTIONS then FLANC on grey on the left; on the right the title in text, no logo, NOM /
                        PRÉNOM / IV ×2, Méthode de base, Compétition, the openings box, NOS ACCORDS PARTICULIERS; every option with
                        ☒ / ☐, « Autre : » with the text written; printed in black and white, so each chosen option, OUI / NON
                        included, is bold with ☒ on a light 8 % grey (coche, SURLIGNE #ebebeb); text written in « Autre » is plain bold
                        (ecrit), and both FFB sheets end with « Établie le <date> » only, no Bridge Coach and no PDF author (opponents
                        see them);
                        FLANC is on white like the rest, so the grey marks only the choices: the user, 2026-11-14), pdf_ffb() (carte-de-conventions-ffb.pdf, « Carte de conventions
                        complète », 2 pages recto verso: three columns as the SEF card, unplayed conventions struck through, Landy
                        and Michaels précisé from their choices; verso the openings table; no sample card is shipped: « Préremplir »
                        then print gives a standard one) and pdf_partenaire()
                        (fiche-pour-mon-partenaire.pdf: A4 portrait, larger type, « Pour discuter avec votre partenaire — en compétition,
                        utilisez la feuille FFB » in small print, ordered as the Feuille, ≠ = a choice outside
                        standard SEF, ? = à vérifier, then « Nos choix hors SEF standard » (each beside « SEF standard : … ») and
                        « À vérifier ensemble » grouped by heading; it never names Bridge Coach, not even in the PDF metadata: a
                        document between two partners, the user, 2026-11-14). Full names never leave the computer. It
                        never changes what the robots play. Linked from Jouer › Options. tests/test_fiche_conventions.py
    help/nouveautes.html the members' changelog, one <section data-version="X.Y.Z" data-date="AAAA-MM-JJ"> per version since
                        1.0, newest first, in plain French: shown once after an update (« Quoi de neuf », etat.json version_vue;
                        app.nouveautes), and all of them under the update button in Réglages › Mise à jour et nouveautés
                        (app.toutes_nouveautes; the two were combined, the user's choice 2026-11-12). Fill it in before each
                        ./publier.sh: tests/test_app.py fails when a published tag has no section
    docs/bridge-analysis/  earlier session's instructions (kept in step with the rules below) and
                        original scripts (reference)
    systems/            bidding systems: one folder per system + shared conventions/,
                        <system>/entames.md (leads, signals), technique/ (declarer play)
                        (format in systems/README.md; */ffb/ official docs are ignored by git).
                        The program doesn't read them: they are the reference Claude reads
                        to update sef2024.py and jeu.py; keep files and code in step
                        Several systems (2026-11-19, the user: SEF 2024 the main one, also the beginners' « BRIDGEZ » of
                        the Université du Bridge): a regles.yaml may say `base: sef-2024` and write only its differences (a
                        section replaces the base's for that sequence; regles.charger merges; INFOS_SYSTEME base / titre / pret);
                        `pret: non` hides it from members. regles.systemes() lists them. The robots' system: donne["systeme"],
                        else encheres.SYSTEME_DEFAUT (choisir_systeme, env BRIDGE_COACH_SYSTEME for rapport.py and benches;
                        app.precharger applies etat « systeme_robots » when that system is ready), per thread through a
                        ContextVar during encherir; jeu.regles_entame follows it, a system without entames.yaml uses its base's.
                        systems/bridgez/ is a skeleton (base sef-2024, pret: non, README lists what to take from the book); no
                        settings page yet: it appears when a second system is ready. tests/test_systemes.py
                        Switched-off conventions (2026-11-19, the user: the beginners' system is SEF with some conventions
                        switched off): `sans: [...]` drops the rules whose `nom:` is listed (examples of a touched sequence
                        dropped too); encheres.convention_active(nom) for conventions the code plays: Spoutnik
                        (sef2024.reponse_concurrence), Blackwood (a robot's 4SA ask becomes 6 of the trump suit directly).
                        Names given that day (70 calls; SEF bench unchanged, 0 sequences on 2 × 20 000 deals). The leftover
                        « (1SA) contre » sections (answers to the dropped « mineure-majeure » double) were removed then.
                        bridgez's first list (2026-11-21, proposed by Claude, the user agreed; the user's beginners' summary
                        keeps Stayman, Texas, Blackwood): sans Roudi, Drury, Spoutnik, Bicolores, Landy, 4e couleur forcing.
                        The bench (bridgez against SEF, the aim is no absurd auctions, not to beat SEF) showed that without
                        Spoutnik nothing replaced the double: responder passed 19 H over 1♦ (2♠). The user chose natural bids
                        over keeping Spoutnik: bridgez rewrites « 1M (1x) », « 1M (2x) | 1M (3x) », « 1N (1x) », « 1N (2x) |
                        1N (3x) » (penalty double 10+ H with 5 of their suit, 4 at the 2-level; a 4-card major at the 1-level
                        6+ HL, at the 2-level 12+ HL; a new suit at the 2-level 12+ HL as in the summary, at the 3-level 13+ H;
                        the cue-bid 13+ H with nothing natural) and « 1x (1x) contre » (opener leaves the double), all marked
                        « à confirmer ». −517 / −638 IMP against SEF on 2 × 20 000 deals (Spoutnik kept: −761 / −812; nothing in
                        its place: −1055 / −1138). Log in the system's README.md. A derived system with no « definitions: »
                        reads its base's (regles.charger), so its sections can say « majeure libre ».
                        Renamed systems/sef-simplifie/, title « SEF simplifié » (2026-11-21, the user: not « débutants », and
                        players don't know « BRIDGEZ »). The user's summary written in (1M – 4M 13–16 HLD, 1M – 2SA / 3SA
                        balanced, 5-card minor raises, 1m – 4m); after an overcall, the SIF (Système d'Initiation Français,
                        usf.bridge.free.fr, the online BRIDGEZ system; copy in its ffb/, ignored) where the summary is silent:
                        balanced NT with a stopper, 5-card major at the 2-level, all doubles penalty; its one Spoutnik
                        (1m (1♠)) left out at the user's wish. Open points between summary and SIF: systems/sef-simplifie/README.md.
                        Switched on (pret: oui, 2026-11-21, the user: « we need a way to switch it on »): the Système tab's
                        Vue d'ensemble opens with « Les robots jouent : SEF 2024 / SEF simplifié » (onglet_systeme.
                        choix_systeme_robots, shown when two systems are ready; changer_systeme_robots: choisir_systeme,
                        etat systeme_robots, rules read ahead in a thread); a line names the switched-off conventions; the
                        family pages still show the full SEF 2024. Help: « Le système des robots ». The 2003 SIF is old: SEF
                        Options (2026-12-20, the user: « the rectification fittée should be an option that we can select
                        under système »): a regles.yaml may list `options: {Name: {defaut: oui, texte: "…"}}`, conventions
                        outside SEF 2024 named by their `nom:`; an option not chosen is cut like `sans:`. regles.charger(chemin,
                        avec) (None = the defaults), encheres.choisir_options / options_du_systeme / options_jouees (env
                        BRIDGE_COACH_OPTIONS for rapport.py and the bench; the rules cache is cleared), a checkbox per option
                        under « Les robots jouent » (onglet_systeme.options_robots, etat options_robots, read back in
                        app.precharger). « Écarts fiche / robots » compares a card line tied to an option
                        (fiche_conventions.OPTION_ROBOTS) with what the robots play now. First option: Rectification fittée,
                        on by default (the user's choice of 2026-11-29), also after 2♣ – 2♦ – 2SA.
                        Second option: Rubensohl (on by default, SEF 2024 p. 27). A rule named « Sans X » is played only
                        when X is cut (regles.charger, gardee): the natural answers come back when Rubensohl is unticked.
                        Then 15 more (the user: « both groups »), each with `groupe: SEF` or `hors SEF`, shown in two lists;
                        all ticked by default (Contre mineure-majeure, SEF 2024 p. 77, too: its small bench loss does not outweigh SEF; the Cachalot is the one unticked). The card's
                        lines tied to an option (OPTION_ROBOTS) now show as écarts when the card says Non and the robots play it.
                        2027-01-02: options_du_systeme keeps each parsed regles.yaml until its mtime changes
                        (encheres._regles_yaml): ruamel 0.19 comes without its C module, a parse takes 2 s, and the page
                        asked three times (Système, options_robots, Écarts fiche), 8 s before the window showed; now 0.9 s.
                        2024 and the user's summary win over it. Then the user dropped SEF's game-forcing 2♦: 2♣ = every
                        strong hand (22+ H balanced, 21+ HL unbalanced as in SEF), after 2♣ – 2♦ the level shows strength
                        (2SA 22–23, 3SA 24–25; a suit 22–23 passable, a jump 24–25 game-forcing, 4M 26–27), and 2♦ is a weak
                        two in diamonds. +447 / +439 IMP on 2 × 20 000 deals. Sequences after 2♣ – 2♦ – 2M use UM (U is the
                        artificial club there).
                        The Système tab shows the chosen system (2026-11-21): systeme_vue.lire reads a derived system as the
                        engine plays it (the base's sections minus the « sans » conventions' rules, each replaced in place by
                        the derived file's section with the same sequence, its new sections after under their « # ---- »
                        titles, which pick the family); systeme_vue.conventions drops switched-off convention pages;
                        lire_doc(nom, systeme, base) takes the system's own systeme.md (sef-simplifie has one for members),
                        else its base's. commun.vue_systeme(nom) refills SYSTEME_DATA / PAGES / ANCRES / GROUPES in place
                        (the modules imported them), at import from etat (systeme_choisi) and on a change, then reloads.
                        The coach's analysis records the robots' system (rapport.py: env BRIDGE_COACH_SYSTEME, was always
                        « sef-2024 »; the Analyse panel shows its title). preparer_pour_claude sends, for a session analysed in
                        another system, its systeme-<nom>.md and regles-<nom>.yaml beside SEF's files, sets the format's
                        « systeme » and titre_pied, and adds « LE SYSTÈME DE CETTE SÉANCE » to the consigne (judge in this
                        system, never recommend a switched-off convention). Two real sessions (40 deals) bid in both systems
                        differed on 3 auctions, all natural (1♥ – 4♥ 13 points, 1♠ – 2SA – 3SA, 1♣ (1♦) 1♥).
                        Length points from the 5th card (2026-11-21, the user agreed): Main.hl = H + (length − 4) per suit, as the
                        SEF book (p. 8) and the SIF count them; it was from the 6th. SEF 2024 +74 / +318 IMP, SEF simplifié
                        +255 / +585 (15 % of auctions change); SEF simplifié's 2♣ back to the summary's 22 HL (+27 / +27).
                        avant_3sa now asks for their suit's stopper before 6SA / 7SA too (test_lignes: 18 HL jumped to 6SA with
                        four small cards in the overcaller's suit). Log in systems/sef-2024/a-faire.md.

Three places outside this folder, none in git. `bridge-coach.ini` sits at a fixed place because it says
where the rest is: `~/Library/Application Support/Bridge Coach` on Mac, `%APPDATA%\Bridge Coach` on Windows
(`rapport.dossier_des_reglages`; `BRIDGE_COACH_DONNEES` puts everything in one folder, as in tests).
Its `[dossiers]` section gives `bridgemate`, where the .bws are read, never written (dummy here:
`~/Documents/bridgemate-files`; sub-folders are searched, the app starts on the file created last), and
`fichiers`, the user's files, `~/Documents/bridge-coach-files` by default, created on the first run:

    documents/          loose reference files, such as the style example of the analyses
    seances/AAAA-MM/    session data by month of the session (no folder per session), ignored
                        by git; the name chosen at import, the date first (2026-11-05-tournoi-jeudi-apres-midi; older
                        files keep their Bridgemate name, 1234567MULTI23102026S, until renamed in Fichier, Infos): <name>.bc.json (the session: everything the
                        reports need, and its analyses at the end, "analyses": {"standard": the program's analysis (engine
                        auctions + automatic comments; rewritten each run), "expert": written by Claude, the only part that
                        can't be recreated; wins deal by deal}, each with "fait_le"; rapport.analyse_de / ecrire_analyse;
                        written atomically, the file before copied to versions/, always before an expert change),
                        older imports have the original beside it (<name>.bws…; no longer copied), versions/ (dated copies; also the old separate
                        -standard.json / -expert.json / -expert-avant-*.json, folded in once by rapport.fondre_analyses),
                        <name>-jeu.json (the Jouer tab's attempts)
    rapports/AAAA-MM/   only the PDFs, ignored by git, with the date first: <date>-<name>-analyse.pdf (-analyse-SS-AR.pdf, the initials of the pair « Vous êtes » plays in, moi.initiales: each pair keeps its own copy, and the Rapports page lists them all as « Analyse pour SS/AR », app.rapports_de),
                        -comparaison.pdf (no spaces in names: dashes; a date already in the
                        name is not repeated and its time comes first, rapport.nom_court: 2026-11-01-224232-entrainement-comparaison.pdf)

Read `docs/bridge-analysis/PROJECT-INSTRUCTIONS.md` and
`docs/bridge-analysis/INSTRUCTIONS.md` before writing an analysis or changing the
report: the PDF is in French, uses SEF / IMP, and has fixed layout rules.
`~/Documents/bridge-coach-files/documents/exemple_analyse_2026-10-23.json` is the style reference.

For the recommended auctions, use the session's system in `systems/`
(`"systeme"` in the expert analysis, default `sef-2024`) rather than the short
system notes in the earlier instructions. Read its `systeme.md`, the conventions
it lists, its `entames.md` for leads and defence, and the official documents in its `ffb/` folder when present. Never
rely on a line marked **(à confirmer)** without saying the treatment is uncertain.

**The recommended auction is bid at the table, without hindsight.** When writing `enc`
and `notes` in an expert analysis, choose each call from that player's own hand and the
auction so far only, as a player at the table would. Do not look at the other hands, the
double-dummy table (`dm`), the par or the table results while choosing it, and do not pick
between two sound bids because one of them works double-dummy. When two calls were both
reasonable at the table, `notes` says so in a sentence starting "Décision serrée :" naming
the other call and why the chosen one was preferred.

**Card play is also played at the table.** The lead and defence (`entame`, `defense`) use only
the leader's hand and the auction, chosen by the rules in `entames.yaml`: never a double-dummy simulation.
The play plan (`plan`) uses only declarer's and dummy's cards, the lead and the auction. Never
the opponents' cards or the double-dummy, in those fields. Double-dummy appears only in `comm` and in the generated
"Cartes vues" section, after the fact, to say what the contract gives and what would have worked.
In `plan` and `defense`, the expert keeps the program's text with « Le conseil du coach » unchanged, then `<br/><b>Avis de l'expert :</b>` as a comment on the coach's advice, not another plan: one sentence saying whether the coach is right (« Le coach a raison : … », « Le coach oublie que … », « Le coach se trompe sur … »), then only what it corrects or adds (a count error, a better line, the order of play, the danger hand, the defence that beats the line, checked against its own defence advice, a hold-up, elimination, squeeze or coup); « Le coach a raison. » when nothing differs (CONSIGNE 5, since 2026-11-09). When its contract is not the program's (even one played by the other side), the expert still keeps the coach's advice (about the coach's own contract) and comments on it: what stays true, then only what changes for its own contract, in a few sentences (CONSIGNE 5; one call to Claude, the user's choice, 2026-11-10). At display time rapport.coach_pour_expert inserts the coach's text on every deal and names its contract in front (« Pour 4♥ par Nord : »). rapport.conseil_pour writes the coach's advice for any contract (about 13 s a deal); the 05/11 and 07/11 expert analyses were finished with it by hand, so their coach blocks speak about the expert's contract. When the expert's text still holds its own plan (no coach), the PDF shows it on the left under « ✦ L'expert », its avis on the right. The program's whole plan is the coach's block: coach.redaction_plan writes jeu.plan_de_jeu(parties=True) in a few sentences (« version A », the user's choice): the verdict (with the stake, or the tricks missing and the losers, ruffs and discards; a percentage only when in doubt), the plan in bridge words in playing order (coach._action), the chance left when tricks are missing (« Il faut réussir l'impasse au ♠R et trouver les ♠ 3-3 »), then what the auction says; jeu.compter_plan hands it the numbers (infos); in the expert report the program's structured copy of the plan is replaced by it (coach_pour_expert). The recommended auction's grid has a pale green header; when the expert bids differently, the coach's grid shows under it with a grey header, « ✦ L'expert » then « Le coach » under the cap (build_pdf.GRILLE reco/autre, app.grille_html qui; enc_coach, added by coach_pour_expert). `notes` is the expert's opinion on the auction. Expert texts are shown with the suit before the cards (build_pdf.couleur_devant: « AR♣ » -> « ♣AR ») and a capital first letter (majuscule). Only the expert's advice is highlighted: ✦, a pale green background and a green bar (build_pdf.AVIS, app.bloc_avis_html; purple was tried on 2026-11-09 and dropped with the coach's box: too much emphasis). « Le conseil du coach : » (MARQUE_COACH) is the program's own advice, plain text under a small cap and its bold title (src/icones/casquette.png in the PDF, app.CASQUETTE_SVG), before the expert's (decouper_avis). In the PDF (2026-11-10) plan and defence show the coach on the left and the expert on the right (avec_avis, colonne_avis), each title on its own line, the text cut at display time into short left-aligned paragraphs with an indented first line (paragraphes: NOUVEAU_PARAGRAPHE, FORCE, about two sentences each); the expert's auction notes too; « Plan de jeu » sits on a full-width light grey band (bande, BANDE); the comment and « Cartes vues » use the same short paragraphs; when no table recorded its auction, « Enchères aux tables » is one line; the section title is « Enchères recommandées » (the system is in the footer); the double-dummy results table's last column is « IMP / par », with a true minus sign; after « Entame et défense » (page, annexe pieces=True): « Commentaire sur les contrats joués » on the grey band, full width, then « Cartes vues (après coup) » on white, the double-dummy grid and par on the left beside its text (the double-dummy table of the tables was dropped: it repeated « Résultats à la table ») (the first deal, with the explanations, keeps the old layout, without that table too since 2026-11-14); src/coach.py writes it into the standard analysis (rapport.encheres_auto: plan and defense), and the expert keeps it unchanged in plan and defense (CONSIGNE 5). An expert analysis written without it gets it at display time, in the expert PDF and the app's Expert view, when the expert plays the program's contract, declarer and lead (rapport.coach_pour_expert; the stored analysis is untouched). Two pages per deal is a guide, not a rule (the user, 2026-11-09): the coach is never shortened or removed to fit; build_pdf only warns. For each
contract, look for a hold-up, an elimination, a squeeze or a coup; if one fits, say so there. `tests/test_coups.py`
holds textbook positions for `coups.py`.
All three sessions now follow these rules: the 23/10 and 6-table auctions were rebid on
2026-10-30 and their card play redone on 2026-10-31 (earlier versions kept as
`-expert-avant-<date>.json`, now in `versions/`).

## Running on this Mac

System Python is 3.9, so `.venv/` pins `reportlab<4.3` (4.3+ needs 3.10).
To recreate it: `python3 -m venv .venv && .venv/bin/pip install "reportlab<4.3" pypdfium2 endplay ruamel.yaml`
(pypdfium2 reads FFB feuilles de route and renders pages to PNG for checking; endplay is the double-dummy solver, and it
imports numpy and matplotlib on load, so the install cannot drop them; checked 2026-11-09).

## Sessions with many tables

`bws_extract.construire` handles several sections (tables labelled A1, B1…) and
Mitchell movements (pair ids "3NS" / "3EO" when a number is used on both sides).
Results are linked to pairs through the round of each score. With more than two
tables: IMP against the datum plus a match-point % per result, results sorted by
score, identical table auctions grouped, and the automatic comment summarises the
field instead of one line per table. Unrecorded auctions are not alerts.
Results and auctions are keyed by section, table **and round** (2026-11-21): the 20/11 training (3 tables, 6 pairs,
Howell-like) sent boards back to the same table in another round; keyed by table only, the second result overwrote
the first (16 of 60 lost) and the two auctions were merged (false alerts « enchère insuffisante », « aboutit à 4SA »).
Each table result now carries `tour`; when a board was played twice at one table its label is « 2 (tour 3) »
(build_pdf._ordre_table sorts section, number, round). tests/test_bws.py. Sessions imported before need a re-import of
their .bws (the analyses stay; rerun the coach analysis).

## Players

Players are identified by **initials** in reports and analyses, pair as "AB/CD" (North then South, or
East then West, at the starting table). This replaces the "no player names, pairs
by number" rule in docs/bridge-analysis. The `.bc.json` holds the players (user's decision, 2026-11-02):
`"joueurs": {pair: [{"initiales": "AM", "nom": "Anne Martin", "licence": "90000001"}, …]}`, the full name optional; the FFB
licence number since 1.9 (2026-11-12: PlayerNumbers.Number of the .bws, without leading zeros, bws_extract.licence_ffb; older
Bridgemate sessions get it once at start-up from their original .bws, fichiers.ajouter_licences). moi.est / paires /
place_du_joueur recognise a player by licence first (compared without leading zeros), else by full name; etat.json
« licences » {name: licence} is filled when a name is picked (app.retenir_licence); moi.tous_les_joueurs lists each licensee
once. Réglages › Votre nom shows the licence; after the first import, « Qui utilise Bridge Coach ? » asks once (etat
qui_demande). Licences, like full names, never leave the computer (tests/test_licence.py checks the Claude files) (the .bws gives it
through `bws_extract.JOUEURS`; a feuille de route only through a `<name>-paires.json`, merged in on import; a
re-import keeps full names already there). Tables and `paires[].nom` keep the initials. The .bc.json lives in the
user's folder, never in git. Only `--avec-noms` shows full names in a report: an opening page of players
(`rapport.noms_complets`). Still no club name.

## Working notes

- Empty pages (2026-11-17): page_vide (an icon, a title, one sentence, a filled button to the next step): no séance open (sans_seance: « Créer une séance » / « Ouvrir une séance »), a deal not yet analysed (« Lancer l'analyse »), no report yet (« Créer les rapports »). Changing page scrolls back to the top (retenir_page, vue_haut). The séance list hides its Type column below 820 px (container query, larger text), the Analyse lead legend and the recommended auction's notes drop below when there is no room.
- Readability (the user, 2026-11-11): players are mostly seniors, and the app may be shown on a classroom TV. Content that
  changes (auctions, results tables, robots' thoughts, messages, explanations) is 15–16 px or more in dark grey (text-gray-700,
  no text-sm for it); fixed labels everyone knows (tabs, sidebars at Claude's sidebar size, buttons, a PASS card) keep
  their normal size. Results tables use short headings (N-S, E-O, Décl., Rés.) so they fit whole at 15 px.
- Réglages, « Taille du texte » (2026-11-11; three sizes since 2026-11-17, the user: « Normale » is already big): Compacte / Normale / Grande = CSS zoom 0.875, 1, 1.25 on the whole page; an old 1.5 (« Très grande », it did not fit a laptop) reads as Grande (etat.json
  "zoom", app.TAILLES, taille_texte; set in the head at load and by JS on change). Anything sized from the window must divide by
  the zoom: the table column's height divides 100dvh by --zoom; container units then work in the page's own pixels. Checked in
  the browser pane (Chromium), 1200×850 and 1920×1080; not yet in the pywebview window (WebKit).
- Réglages, « Votre nom » (etat.json mon_nom): the player pickers list « Aucun (tous les joueurs) », then that name
  « (vous) », a disabled line (SEPARATEUR), then everyone else A–Z (app.options_joueurs); choosing it fills an empty
  « Vous êtes ». Controls go in the right sidebar near the top or above the table, never below content (the user, 2026-11-11).
- Jouer, above the table on its own line (outils_table(d)): « Donne N », dealer and vulnerability (moved out of the right sidebar,
  the small FFB square and « Vous jouez X » dropped as repeats, 2026-11-11), then « table
  seule » (plein, basculer_plein) hides the header tabs (entete) and the left deal list (montrer_barre) but keeps the right
  sidebar (the bidding box and controls: the user's choice, for the classroom); the freed space makes the CSS scale the table up.
- Jouer, Options, « Comme un joueur de la séance » (place_jouer "joueur", 2026-11-11): the player chosen (etat joueur_jouer, else
  « Vous êtes », else « Votre nom ») plays each deal from the seat they had (moi.place_du_joueur: their table, first of the pair
  North/East, second South/West; None when they did not play it: then the declarer's seat); « Dans l'ordre où ce joueur a joué
  les donnes » (etat ordre_joueur) sets the order of « Donne suivante » and of the Options page's « Aller à la première donne » (ordre_jouer, moi.ordre_des_donnes); the deal list stays by number (the user's choice). The four names of that table show discreetly
  by their hands, dark grey, the seat in bold capitals first (NORD…, shown for every hand even without names: nom_html siege=), then the first name and the FAMILY NAME under it (nom_html deux_lignes; beside the top and bottom hands, above the side ones, left-aligned on their cards), in Jouer, Revoir and
  Démo (jeu["noms"]); the round above the table. FFB-style coloured bands and player photos were tried and dropped (the user,
  2026-11-11: too much room, distracting). tests/test_place_joueur.py
- On screen the program's analysis is « Analyse du coach » and the Analyse toggle reads Coach | Expert (app.NOM_VERSION; the
  internal key stays "Standard" / "standard", the user, 2026-11-11).
- Jouer, the board case (etui) is drawn on the table during the bidding only, not during the card play (nor in Démo's or Revoir's play; the user, 2026-11-11):
  the line above the table gives dealer and vulnerability in words (the small FFB square, carre_donne, was tried there and at its
  right end, then dropped on 2026-11-14: it only repeated the words); the Donnes/Analyse right panel keeps its small case. Clicking the last kept card opens the last trick in a
  window laid out as at the table, the winner gold (dernier_pli, emitEvent, fen_pli/contenu_pli); the table is not touched. Nothing is drawn under the table at the end of a deal
  (no result line, hands grid or comparison with the analyses: comparaison() is no longer called from Jouer).
- In Jouer's texts the software calls itself « le coach » (hints, « Qu'aurait joué le coach ? », « Le coach vérifie… »), and the
  other players are « les robots »; « le programme » stays only for the software itself (installation, updates). (the user, 2026-11-11)
- Jouer, 2026-11-11 UX round: the end of a deal shows a verdict in the sidebar (verdict: your contract against the Expert's, else the
  Coach's, double dummy and IMP; your card play against double dummy) and « Voir pourquoi » opening Revoir at your side's first card that
  cost a trick (faute_de, carte.analyse_jeu in the background; « Revoir la donne » when none). The deal list folds away while a deal is
  shown (montrer_barre, jeu["liste"], « Donnes » button on the top line). The player to move: see « Whose turn » below. At the end of a trick the winning card glows gold (.carte.gagnante), then the
  four cards move towards the player who won it, dummy included (jeu["ramasse"], .carte.vers-*); the kept trick and its side's count appear only once the cards have reached the winner, then the number in the circle rolls up (n-1 out, n in; compte_html, roule_depuis, jeu["compte_monte"] timed so a redraw continues it); the card that led is not marked (a black border, then a small arrow, were tried and dropped); dummy laid out on a side has its name under its rows. Bubbles inside the scaled table keep their
  real size (--echelle, computed by CSS on .cadre-table). The Indice (bidding and card play) is a dotted-underlined line like a bid in the grid: hover or click opens its bubble (the meaning; in play carte.justification and the plan). Classement uses white cards,
  green / red for results above / below average.
- Jouer, second UX round (2026-11-11): the top line shows « Donne N », dealer and vulnerability in words, the round; no « Donnes » or full-screen button any
  more (plein stays in the code, unused). The left sidebar, on every page, is shown or hidden by a button at the far left of the top menu bar, before
  Fichier (bouton_barre, basculer_liste, etat.json liste_cachee, remembered; 2026-11-13: it no longer moves or takes a line in the sidebar); its icon is a sidebar panel like Claude's, the left column filled while the sidebar shows (icone_panneau), not the ☰ of a main menu. The bidding box stays while the robots bid, greyed
  (boite_encheres actif=False, .en-attente, only the bids already shown count). Whose turn: the label of the player to bid or play, robots included, seat and name together, sits on a plain yellow background, no glow, so the text stays sharp (.nom-joueur.a-jouer, its 8 px padding offset by a negative margin so nothing moves; seat and name 6 px apart; table tour=; 2026-11-14); the top player's label is above their cards, 14 px below the page heading. Also, only your own cards glow yellow when it is your turn (your hand, or dummy when you play
  from it: .a-vous); no glow on names or on the robots' hands, no green triangle, no underline or bold (the user, 2026-11-11). Names grow back by up to a third when the table shrinks (font-size / max(--echelle, .75)). After the auction the card play
  starts by itself after 1.8 s (« Voir les mains sans jouer » stays during the pause; depart_auto, not after ◀◀ back to the auction).
  Revoir: the short reason (carte.justification) with the full thought behind « Plus », and at the costly card « Ici, ♥5 a coûté une
  levée : ♥9 la gardait » (carte.meilleure_carte, jeu["faute"]). Classement with nothing replayed offers « Commencer par la donne N ».
- Jouer, the coach's stop (2026-11-18, the user; replaces the Indice buttons, removed): when your call or card is not the coach's,
  it is not played yet. In the right sidebar (the bidding box's place while bidding: avis_ici, bloc_avis_coach) the coach
  says his own and why: a call with its rule's text and what yours would show (avis_enchere; « Décision serrée » when his
  rule names your call); a card with how often each succeeds in his imagined worlds and carte.justification (avis_carte;
  serrée within max(1, n/12) worlds), the technique named first when carte.technique recognises it from the position at
  the table (squeeze / mise en main from his coming coups, la coupe, la défausse d'une perdante, le laisser-passer (hold-up at
  SA), couvrir un honneur, troisième en main fort, le déblocage, second en main petit, tirer les atouts, l'impasse toward a
  fork, encaisser ses levées, else his signal or habit; never the hidden hands; tests/test_technique.py). Buttons: Prendre <his> (his Alert and Stop placed for you), Garder <yours>, Choisir
  une autre … (jeu_annonce / carte_jouer force=True). His card is computed in the background as soon as it is your turn
  (coach_prevoir, jeu["coach_carte"]). No stop when the two cards score alike in his worlds (same successes, < 0.1 trick
  apart) or make the same tricks on the real deal double dummy (meme_resultat: used only to stay quiet, never to advise:
  the advice comes from what he sees at the table). Options › « Le coach m'arrête quand il aurait fait autrement »
  (etat coach_arrete, on by default; coach_arrete()).
- « Montrer les signaux des robots » (2026-11-22, the user: see whether a robot gives count, attitude in the suit played
  or a suit preference, in Jouer and in the Démo): Options, under « Le coach pendant le jeu » (etat voir_signaux, off by
  default; voir_signaux()). Under each robot card of the trick that signals, a label from carte.etiquette_signal
  (« Compte : pair / impair », « Appel : continuez », « Refus : changez », « Préférence ♥ », « Appel direct ♦ », « Pas de ♠
  (pair) », « Retour ♣ »), with sens_signal in the bubble on hover; carte.signaux_vus matches the robots' thoughts
  (Partie.pensees, never a player's card: humain) to the cards on the table. table.pli_html (Jouer) and the Démo pass
  etiquettes to pli_cartes → carte_posee; the label sits outside the trick's cross: above the top card, under the others,
  anchored on the side towards the table's middle (beside a side card it covered that player's hand). .carte-sens now has
  pointer-events: auto: the trick layer has none, so the Démo's bubbles in the middle of the table never opened before.
  The same day, sens_signal's discard parity said « pair » for « impaire » (« impaire » contains « paire »), fixed.
- Step buttons (2026-11-18, the user: ▶ means « play on by itself », and nothing does): Jouer, Revoir and Démo share
  boutons_pas, ⏮ start, ‹ one step back, › one step forward (one card or one call); Jouer has no › but « Commencer les
  enchères » while a deal waits. → one step, Maj + → the whole trick (revoir_pli, demo_pli). A click on the felt itself
  (table clic=, click.self): Revoir and Démo one step, Jouer gathers a finished trick at once (attendre_ou_clic,
  ramasser_vite); cards you can't play and hands face down show no pointer. Revoir (2026-11-18): revue_de computes once in
  the background carte.analyse_jeu (each card's cost, cartes vues), the card that kept each lost trick (meilleure_carte) and
  the coach's avis on your cards not yet reviewed (avis_programme, now with technique and pourquoi; in play the coach's
  result is kept with your card, pensee « avis »); bande_plis (13 squares, green won, grey lost, red dot = a costly card of
  your side, click = that trick), moments_cles (lead, costly cards, gifts, the coach's named techniques, squeeze / mise en
  main; « Suivant »), the costly card outlined red on the table and the card that kept the trick green (a <style> on data-c).
  The « Qu'aurait joué le coach ? » button is gone. src/dds_verrou.py wraps every endplay.dds function in one lock
  (imported by app.py): two solver calls from two threads crashed the server (« Sum 8 is not four », segfault).
  Since 2026-12-23 the engine's modules take the solver from it (`from dds_verrou import solve_board`, inside the
  function), never from endplay.dds, so the lock holds whoever uses the engine: without it two threads also got each
  other's cards, and the error came out later as « Trying to play card not in hand » in coups.py (the website's worker,
  2026-12-20). tests/test_dds_verrou.py.
- Jouer, keyboard bidding (2026-11-12, encheres_clavier): a digit 1–7 then T K C P S (♣ ♦ ♥ ♠ SA), Enter = passe, X = contre,
  R = surcontre, Escape clears; the digit typed shows under the box. Start-up: a tournament in the Bridgemate folder not yet
  imported opens its import form once per file (etat bws_propose); « Ouvrir une séance » reminds to back up after 30 days
  (rappel_sauvegarde).
- Jouer, end of a deal: « Donne suivante » always opens the next deal in Jouer (jeu_suivante; picking a deal in the list keeps the mode); the deal summary
  (resume_de) shows in Revoir at the last card, not under the table; one trick count per side (rangees_plis). The result and « Donne suivante » (filled) sit in the right
  sidebar, never below the table (they were off screen); the summary, hands and comparison stay below. Robots' thoughts are not shown while
  you play.
- Jouer, top of the right sidebar (magneto): video-player controls. A deal opens waiting (jeu["attend"], kept in en_cours):
  ▶ (filled while waiting, tooltip « Commencer les enchères ») starts the robots' calls; ⏮ the start of the deal (jeu_au_debut); ◀◀ takes back your last call or card with
  what the program played after it (jeu_reculer: the auction re-asked from before your call; in the play, replayed up to your
  last card, au_joueur).
  2026-12-08, four buttons only (the user: « rewind, step back, play and step forward ; clicking play … step forward
  changes to fast forward »): ⏮ ‹ ▶ ›. ▶ replays on its own and becomes ⏸; while it plays, › becomes ⏩ (jeu_a_la_fin),
  which goes straight to where you were and stops the replay (a jump, not a faster replay). ⏭ is gone, and so is the
  .boutons-pas-cinq CSS in dessin.py. You can never go forward past where you had played (the user, same day): ›, ▶ and
  ⏩ are enabled only while futur_reste(), and the replay stops there; at the end of what you played they are grey.
  Revoir and Démo keep their three buttons (boutons_pas without lire).
  Same day: on a deal that waits (jeu["attend"], nothing played), › is active and starts the bidding, like a click on
  the table (jeu_un_pas tests attend before futur_reste; the → key too, demo_quiz.encheres_clavier's caller).

- Language: Python 3. Run Python with `-I`.
- File names use dashes and yyyy-mm-dd dates.
- Never commit `.bws` files, session JSON or generated reports: they hold
  session data. `.gitignore` covers `rapports/`, `reports/`, `seances/`, `bridge-coach.ini`, `docs/**/*.json`, `*.bws`,
  `*.pdf` and `*.zip`.

- 2026-12-08, the expert's recommended play (« jeu », « jeu_notes ») — the user: « one mode where we can watch how
  the experts would play through the hand ». An analysis may give the play trick by trick (lists of four French cards;
  texte.py may write a string « ♥6 ♥2 ♥3 ♥8 / … »), each card from what its player sees; it may stop early (the robots
  finish). demo.cartes_du_jeu / jeu_recommande replay it with carte.Partie (humain = the leader, so the rule's lead is
  not posed first) and name the first bad card (« il doit fournir », « pas dans sa main »). Démo (demo.Demo) leads the
  analysis's card (expert, else coach) and plays « jeu », pensées marked recommande with the trick's note
  (carte._texte_pensee); then the robots. expert.py verifier_jeu: faults, the declarer's tricks, and the cards that lose
  a trick double dummy, as a note to re-read. The consigne (commun.CONSIGNE, rule 9 and the format) asks for it;
  importer_expert refuses a play that does not replay. Plan for the modes: planning/2026-12-09-plan-jouer-et-regarder.md.


### Rapport des membres et rapport du développeur (2026-12-13)

The user: no « expert » in members' reports; the AI's feedback becomes an extra paragraph of the coach; today's two-column
layout stays as a developer option. So:
1. **Member report** (default, `--niveau=coach`, file `-analyse`): rapport.coach_pour_membres takes the standard analysis
   and the expert's `membres` block per deal: `{"encheres"|"plan"|"defense": {"texte", "mode": "ajout"|"remplace"}}`.
   « ajout » adds « Pour aller plus loin : » (MARQUE_PLUS) after the coach's advice; « remplace » puts the text in its
   place. When the expert's auction differs, its auction is shown with its `encheres` text instead of the coach's
   explanations; another denomination or declarer, or another lead, takes the expert's plan / defence text (the
   palier alone does not). A deal missing a text that its contract needs, or an expert file without `membres` (all
   analyses before this date), falls back to the coach alone. The page footer says « Pour aller plus loin » is written
   with an AI (the user asked to be clear about what the advice is). The expert's `comm` is used unless it names l'expert.
2. **Developer report** (Rapports, case « Avec les notes du développeur », etat.json rapport_niveau "developpeur",
   `--niveau=expert`, file `-developpeur`, chosen deals `-developpeur-donnes-…`): the old layout, coach left and expert
   right, both auctions when they differ, plus « Pour les membres (après / à la place du conseil du coach) » at the end
   of each avis (rapport.avec_texte_membres) so the member texts can be proofread.
3. **The AI**: CONSIGNE rule 10 and the JSON format (interface/commun.py), importer_expert checks the block's shape;
   outils/expert.py passes `membres` through and verifier_membres refuses texts that name l'expert or judge the coach.
Tested on a copy of the 12/12 finale séance 2 (deals 1, 10, 13 with hand-written `membres`): both PDFs correct.
4. **Look** (the user, the same evening, on the 12/12 séance 1 reports): no « Le conseil du coach » heading in the PDFs
   (the coach's text stands alone, no cap either; colonne_avis and bloc_avis); the AI's text highlighted: build_pdf.separer_ia
   cuts « Pour aller plus loin » / « Pour les membres (…) » off the text and blocs_ia draws each in a pale yellow block
   with a dark yellow line (IA, palette « jaune » 100 / 700), in both reports, inside the expert's green block in the
   developer one; the app the same (interface/commun.py blocs_ia_html, bloc_avis_html, colonne_avis_html), and its
   Expert view shows the members' texts too (rapport.avec_texte_membres in vues_donnes).
5. **The coach first, the expert after** (the user: « the expert is Claude; only advice from the AI is labelled expert,
   and it comes after the advice from the Python code »): avec_avis and avec_avis_html stack the coach's text, then the
   expert's green block below, full width (side by side from 2026-11-10 to today). In the auction section the coach's
   explanations (rapport.coach_pour_expert adds `notes_coach`) come first, the expert's avis below them. The developer
   report's footer reads « Notes du développeur – séance du … » (the file name keeps -developpeur, which the app lists).
6. The developer report labels the members' texts « Dans le rapport des joueurs (après | à la place du conseil du coach) »
   (was « Pour les membres » until 2026-12-13: the user finds « joueurs » clearer). build_pdf.MARQUE_IA matches it.

7. **Fewer options, both auctions** (the user, 2026-12-19). « Choisir les donnes » removed (the deals à revoir are
   enough; « Imprimer cette donne » still prints one deal), and « Dans l'ordre où vous les avez jouées » (nobody wanted
   it: build_pdf no longer reads etat.json ordre_joue; moi.ordre_joue stays). « Avec les notes du développeur » became
   « Rapport du développeur » (case, RAPPORTS, NIVEAUX, PDF footer), and Le Coach face à l'Expert is no longer a « Page
   en plus »: args_rapports adds it (PAGES_DEVELOPPEUR) only with the developer report. The Synthèse des contrats went
   there too, then came back the same day as a page for players, on by default (the user: it was an option only because
   its use was unclear). The developer report now always shows the coach's auction (« Le coach »), then the expert's
   (« ✦ L'expert ») or « ✦ L'expert : les mêmes enchères »: before, only when they differed, so an agreed auction looked
   like the expert's alone, and the user could not see how well the coach does. Tried and dropped the same day: « Le
   coach seul (sans l'expert) », then « Le coach et les enchères de l'expert » (a -coach.pdf), which the developer report
   made redundant. fichiers.QUOI_PDF now matches -developpeur… too: before, developer reports were not renamed or binned
   with their séance.

### Votre score parmi les tables du club (2026-12-18)

The user, after replaying deal 1 of the 17/12 tournament in Jouer: « my score using the application needs to be included
in the analysis », « include the current user », and « when I get to playing it … see my result right there just as we
would in the bridgemate ». So:
1. classement.table_rejouee(d, essai): the last finished try (<séance>-jeu.json) as a results row ("rejouee": True, « Vous »
   in your side's pair column, « Robots » in the other, N-S score, N-S % against the club's tables or N-S IMP against
   their datum, the lead = the first card played). commun.ma_table(c, d) reads it; tableau_resultats(d, mes, reco, vous)
   ranks it among the tables, bold on pale blue (FOND_VOUS, pique-100), in Donnes and in Analyse.
2. classement.feuille(d, ma, reco): the Bridgemate traveller, tables grouped by contract, declarer's side, result and score,
   with « ×n ». onglet_jouer.feuille_html draws it in Jouer's right bar when the deal ends, under « N levées »: « Votre
   score, Est-Ouest », the score and % (22 px), « face aux N tables du club », then the traveller from your side.
   Since 2026-12-28 your % (or IMP) is that of a club table with the same score (classement.votre_pct, votre_imp); only a score
   nobody made is compared with all the tables. The club's own figures never change. The site: tournois.comme_une_table, for the coach's row too.
   Same day: when the hand on lead holds only certain winners (carte.Partie.maitresses: judged from the cards not yet played, all
   supposed in one hand, partner and dummy included, no ruff possible; 0 wrong in 23 054 random endings, double dummy), a window says
   so and « D'accord » claims for that side (jouer_carte.maitresses_annoncer, maitresses_fenetre), whoever holds it.
   Same day: the calls to choose from in Jouer are plain buttons on white, with the 2 px green border of the playback buttons, the full width of the right bar, as on the site's phone page, no longer
   a red bidding box (the user: more abstract, neutral; real boxes come in several colours). CSS only (CSS_BARRE_JOUER); a level with nothing
   possible and X / XX when not allowed are hidden; « Plus… » opens the higher levels; Passe, X, Stop, Alerte on one line. The bidding table stays hidden in Jouer until the deal ends;
   Revoir keeps it under the playback buttons, with the same green border (.grille-barre), like the contract in Jouer.
   Revoir ends like Jouer: one step after the last card (demo_quiz.dernier_pas) gathers the trick and opens the four original hands (▶ and ⏩ go there
   too; a passed-out deal as well), so the last trick can still be talked about before.
   ⏮ in Jouer and Revoir: first the start of the card play, then the start of the bidding; the button rests one second in between
   (PAUSE_BOUTON, F.jeu["debut_a"], ["fin_a"]). Jouer counts only your own cards (a_joue): robots playing after the lead no longer block the second ⏮.
   ⏩ the same way: the end of the bidding, then the end of the deal (Revoir) or where you were (Jouer); it stays in place of › after the first press
   (F.jeu["rapide"]), → and a click on the table still go one step. A stop point that comes first wins.
   The site does the same (views.reculer / avancer, _preparer_magneto.html, data-repos in _clic_table.html).
   Badges (dessin.marques_html, the same day; the grid's « A » had been removed on 2026-11-18): a white A on blue at the corner of an alerted
   bid, a white S on red for a jump (dessin.sauts), in the bidding table and on the card. In Jouer your partner's conventional bid gets its A only
   once you have alerted it or bid (table.tapis_encheres; the site: moteur._alertes_vues); the bubble no longer says « Alerte » before either.
3. jaibridge-web has the same for a member replaying a club tournament (entrainement/tournois.ligne_rejouee and feuille,
   _feuille.html, and the row in analyse_donne's results), written there until the site's MOTEUR_VERSION carries these helpers.
   Essai.declarant on the site is « Nord »…, not « N »: the first letter is used.

**Jouer's right sidebar, like the site's (2026-12-27).** The user: « update the sidebar of the Jouer as we have done for the web
application ». tete_donne: « Donne N », the mode badge at its right (a menu: Jouer, Revoir, Démo, each with what it does; while
playing, « Demander à l'expert » too, instead of the lone ✦), the dealer and the vulnerability under it; nothing above the table any
more but the player's round and Démo's double dummy (outils_table; a 26 px space keeps dummy's name whole in Revoir). A new deal has
one button, « Commencer » (a click on the table and → still work). boutons_pas is one joined strip (.magneto), the same in Jouer,
Revoir and Démo. In Jouer the bidding grid shows only once the deal is over: during the bidding the calls are on the table, with what
they mean on hover (dessin.JS_CARTONS); during the play, the contract and the tricks (.contrat-jeu). The keyboard hint is only in the
help. CSS: commun.CSS_BARRE_JOUER. « Ajouter au Brouillon » left this sidebar: « Brouillon », in the top bar, opens a menu
(vues_donnes.menu_brouillon: add or remove the deal shown, open the Brouillon; the user's idea); Donnes and Analyse keep their button.

**One tab, Donnes, for the séance, the play and the analysis (2026-12-27).** The user: « Donnes, Jouer and Analyse could all be
grouped together if (1) we make analyse automatic with the option to redo it and (2) you can modify a donne as one of the options on
the Jouer page ». The top bar: Fichier, Donnes, Rapports, Système, Réglages, then on the right two icons alone, the basket
(Brouillon, a menu, with the number of deals) and the blue « ? » (the help on this page); a menu « Aide et réglages » hiding Système and
Réglages went too far (the user, the same day). The left bar is the same in every mode: Séance, Joueurs, Classement, Options, the deals.
- The mode badge has four modes (onglet_jouer.MODES): Jouer, Revoir, Analyse, Modifier; a closed one says why. mode_de(c, d) is
  the mode shown: Modifier while F.vue["edition"] == n or the deal is incomplete; the others come from F.jeu["mode"] (etat
  mode_jouer). editeur.vue_montree says which of the three refreshables draws (vue_seance, vue_jouer, vue_analyse: the other two
  return at once); sur_donnes / sur_jouer / sur_analyse come from it. After any change of séance, entry or mode: F.redessiner().
- Analyse without an analysis yet shows the hands and the tables (page_donne) and says the coach is on it; rafraichir redraws it when
  that deal is ready (F.vue["attend_analyse"]). The entry « expert » (the steps with Claude) opens from the Séance page, and is not in the left bar.
- The coach's analysis starts by itself (onglet_fichier.analyser_seul, from the 0.4 s timer) as soon as the open séance has a complete
  deal without one (commun.a_analyser): imported, created, added, changed. rapport.py --analyse-seule --donnes=… does only those and
  merges them every 4 deals (fondre_standard), leaving out a deal changed meanwhile. It runs at low priority and gives way: a job
  the user asks for calls commun.libre(), which stops it (T.auto); it takes up again afterwards. Not during Modifier, nor after « Annuler »
  (F.vue["sans_auto"]); the same deals are not retried after a failure (F.vue["auto_essai"]).
- Changing a deal in Modifier forgets its game in progress (editeur_donne.change); F.jeu["cle"] = None whenever the numbers move.
- Revoir is the coach's bidding and play, step by step, with stop points and the double dummy: what « Démo » was
  (the user, the same day: « Revoir on the website is really just the hand bid and played by the robots (coach). So can that be the
  same here and then we dont need Demo »). It is open before the deal is played, as on the site. The code keeps demo.py, vue_demo and
  the demo_* names; an etat mode_jouer « demo » opens Revoir. The replay of your own game, with the robots' thoughts and the card that cost
  a trick (vue_partie, Revoir until then), is no longer a mode: « Voir pourquoi » / « Rejouer votre partie » at the end of the deal
  opens it (rejouer_partie, F.jeu["partie_de"], mode_de « partie »), « Retour au résultat » leaves it.
  Since 2026-12-28 the end of the deal shows the four original hands round the table, dummy laid out, the tricks kept
  (vue_carte `finie`; an empty table since 2026-11-16).
- Revoir has the site's four buttons ⏮ ‹ ▶ › (the user, the same day; three, with nothing playing by itself, since 2026-11-18): ▶
  (demo_quiz.demo_lire) plays the bidding then the cards, a step every 1.2 s, to the end; meanwhile it is ⏸ and › is ⏩ (demo_fin, the
  end at once). F.jeu["demo_lit"] = {"m": the Demo} while it plays. It stops at a stop point (⏩ goes to the next one, not past
  it), on any other button, arrow or card tried, on another deal, mode or tab; a click on the table pauses it, as on the site. The
  replay of your own game keeps three buttons. The pictures are the site's (commun.PICTOS, copied from _icone.html), in Jouer, Revoir and the help.
- The left list hides itself while a deal is under way (2026-12-27, the user: « keeping the cards big enough… on the large TV screen »),
  in Jouer, Revoir and the replay, from the first step to the end, as on the site: navigation.noter_en_cours (called as each view draws),
  donne_en_cours, liste_cachee. The button then speaks for that deal only (F.vue["liste_voulue"]); otherwise it is kept (etat liste_cachee).
- Revoir starts each deal as at the table (2026-12-28, the user: « just start with Votre main et le mort… more realistic »): your hand alone
  during the bidding, dummy from the lead, the others face down; no double dummy, no expert's note and no thoughts of the hidden
  players, which would tell their hands. The switch « Les quatre mains » opens them for that deal only (F.jeu["demo_quatre"], reset by demo_de);
  then, the bidding over, « Double mort » (the tricks each card gives, all hands seen) appears under it.
- What each mode is for (the user, 2026-12-28; merging Jouer and Revoir was considered and dropped): Jouer = members and students
  play or replay the hand, from any seat: keep it simple, add nothing for the prof there; Revoir = the prof talks the class through
  the coach's bidding and play, « a bit like Analyse but dynamic » (the stops are prepared and used there); Analyse = the same content
  to read; Modifier = change the deal.
- Stop points in Revoir (the same day, instead of « Faire un quiz »: « we are able to step through at any point define a stop point »):
  the flag at the end of the buttons (yellow on a stop; its tooltip counts them) sets one at the step shown; ▶ stops there, ⏩ goes to the next one, › passes through; on a stop, whose turn it is (a_qui)
  and « Que feriez-vous à sa place ? ». demo_quiz.arrets, arret_basculer, drapeau, question_arret; kept in <nom>-jeu.json, "arrets": {n: {seq, pas}}
  (jouer.garder_arrets: a locked tournament can have them), ignored when the coach's auction has changed since, forgotten when the deal
  changes in Modifier, renumbered with the deals, copied to the Brouillon. quiz.py (questions as data) and its test stay, unused on screen:
  the poll on the students' phones exists only on the site, in « La leçon en direct ».
- « Donneur » and « Vulnérabilité » are no longer written under « Donne N » (2026-12-28, the user: « if we follow the same conventions of
  the web app on the bidding table »): dessin.grille_html(donneur=…) puts « (D) » after the dealer's name and the vulnerable names in bold red,
  as on the site's phone pages. The table's place names say both too; Analyse shows them round the hands, Modifier in its fields.
- The page is the site's cream (--bc-tapis-50, the user, the same day); white: what is read or filled in (cards, frames, fields,
  outlined buttons) and the help (.page-blanche). The top bar stays white.
- Analyse is a white page too (.page-blanche, 2027-01-02, the user: « on a white background, maybe with some parts highlighted, just like the
  pdf report »): the plan and the lead on a pale band (BANDE_HTML, tapis-100), as the PDF's grey one; the bars stay cream.
- **Fichier › Créer un entraînement** (2026-12-28, the user: a page only for this, one level at a time, the themes in some order):
  onglet_fichier.page_entrainement, page « entrainement » of the Fichier tab. One level (`F.niveau_t`, etat « niveau »; the older
  list « niveaux » is only read once); the themes under donnes.GROUPES (Ouvrir et répondre, Autour de Sans-Atout, Manches et chelems,
  Enchères à deux camps, Jeu du déclarant, Jeu de la défense), a heading without a theme at that level is not shown. GROUPES is for the
  screen only: META's two families still decide which themes combiner puts in the same deal. A new theme must be added to both
  (tests/test_edition.py checks it). « Votre séance », on the right, keeps the themes chosen in every level, with the same − / +, and the
  « Créer N donnes » button. « Nouveau » has four cards: « Créer un entraînement » opens the page, « Taper vos donnes » creates the empty
  session (once hidden behind the create button with no theme chosen). The Fichier pages keep their width (max-w-3xl) one by one; only this one is wider.

- **Better theme deals** (2026-12-28, the user: score how well a deal matches, 1 in 6 « nearly », variety): src/cas_themes.py holds
  CAS (the situations of each theme, one per deal in turn, order drawn at random), PRESQUE (the situation looks like the theme but it
  does not apply, with the reason) and note() (0 to 100: 40 the auction stays the same with one point more or less in each hand,
  35 the contract is close to par, 25 a simple auction). donnes.chercher_cas uses them, for donnes.creer only: the best-scored deal
  among those found within 3 s or six deals (85 and more is taken at once); a rare situation is asked for 20 s, then any situation
  will do. donnes.chercher is unchanged: the website calls it. distribuer_cas: one « nearly » deal from 4 deals of a theme, two from 10.
  The deal keeps « cas », « presque », « accord »; commentaires.cas says it in Analyse and the PDFs, never during play (the theme's
  name alone does not say that the deal is a « nearly » one). Changing the deal forgets them, and « chances » too (edition.finir).
  The score uses the four hands: it chooses deals, it never advises a player. No « nearly » deals for Squeeze, Hold-up, Entame décisive,
  Sacrifice, Partielle and Enchères disputées, Évaluer sa main. « Contre Spoutnik » keeps only doubles the rules call spoutnik (nearly
  one in three was another double); « Contre d'appel » and « Intervention » only over a suit opening at the one level.
  donnes.melanger puts the themes in random order, never more than two deals of the same one in a row when possible (the user: « random
  them up »). The mouse over a theme's name shows cas_themes.DESCRIPTIONS (one or two plain sentences; every theme must have one).
