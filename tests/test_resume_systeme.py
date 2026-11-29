# -*- coding: utf-8 -*-
"""Le résumé imprimable d'un système (resume_systeme.py, systems/<système>/resume.yaml) : chaque fichier se lit, chaque
ligne est complète, le PDF s'écrit en peu de pages avec le titre, les enchères et leurs inférences (« Nie : »)."""
import glob, os, re, sys, tempfile
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
import resume_systeme as r

systemes = [os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(RACINE, "systems", "*", "resume.yaml"))]
assert "sef-simplifie" in systemes
assert r.a_un_resume("sef-simplifie") and not r.a_un_resume("pas-un-systeme")
assert r._est_mot("Soutien") and r._est_mot("Régulière") and not r._est_mot("passe") and not r._est_mot("1SA 2SA 3SA")
assert not r._est_mot("2♥ / 2♠") and not r._est_mot("3♣ à 3♠") and not r._est_mot("HLD")

for nom in systemes:
    d = r.lire(nom)
    toutes = list(d.get("debut") or d.get("sections") or []) + [s for c in d.get("chapitres") or [] for s in c["sections"]]
    assert d["titre"] and toutes, nom
    for sec in toutes:
        assert sec["titre"] and sec.get("lignes"), (nom, sec.get("titre"))
        for l in sec["lignes"]:
            assert ("groupe" in l) != ("e" in l), (nom, l)             # un intertitre ou une enchère
            if "e" in l:
                assert l["e"] and l.get("sens"), (nom, l)
                assert not re.search(r"[ARDVX]+[♠♥♦♣]", l["sens"] + l.get("texte", "") + l.get("nie", "")), (nom, l)   # ♣AR, jamais AR♣
    with tempfile.TemporaryDirectory() as t:
        f = r.pdf(nom, os.path.join(t, "resume.pdf"))
        import pypdfium2 as p
        doc = p.PdfDocument(f)
        assert 3 <= len(doc) <= 16, (nom, len(doc))                    # « if you need to take more pages, take them »
        pages = [doc[i].get_textpage().get_text_range() for i in range(len(doc))]
        texte = " ".join(pages)
        debuts = [pg.split("\n")[1].strip() for pg in pages]          # sous le pied de page, la première ligne
        for c in d.get("chapitres") or []:                              # chaque chapitre ouvre une page
            assert re.sub(r"\s+", " ", c["titre"]) in debuts, (nom, c["titre"], debuts)
        assert d["titre"] in texte and "Nie :" in texte and f"page 1 / {len(doc)}" in texte
        assert "**" not in texte                                         # le gras est traduit
        if any(l.get("alerte") for sec in toutes for l in sec["lignes"]):
            assert "ALERTE" in texte, nom                                # l'étiquette des enchères à alerter
        doc.close()

# l'essentiel (court=True) : plus court, sans « Nie », chaque section a son but
for nom in systemes:
    d = r.lire(nom)
    for c in d.get("chapitres") or []:
        for sec in c["sections"]:
            assert sec.get("texte"), (nom, sec["titre"])                # le but de la section, seul texte de l'essentiel
    with tempfile.TemporaryDirectory() as t:
        import pypdfium2 as p
        long_ = len(p.PdfDocument(r.pdf(nom, os.path.join(t, "long.pdf"))))
        doc = p.PdfDocument(r.pdf(nom, os.path.join(t, "court.pdf"), court=True))
        texte = " ".join(doc[i].get_textpage().get_text_range() for i in range(len(doc)))
        assert len(doc) < long_ and "Nie :" not in texte and "l'essentiel" in texte, (nom, len(doc), long_)
        debuts = [doc[i].get_textpage().get_text_range().split("\n")[1].strip() for i in range(len(doc))]
        for c in d.get("chapitres") or []:                              # chaque chapitre en haut d'une page
            assert any(re.sub(r"\s+", " ", c["titre"]).startswith(x) for x in debuts if x), (nom, c["titre"], debuts)
        doc.close()
assert r.sortie_par_defaut("x", court=True).endswith("resume-court-x.pdf")
import palette
assert r.BLEU_ALERTE == palette.echelles()["pique"][700]                 # le bleu des cartons ALERT de l'application

# le SEF simplifié : les points qui le distinguent du SEF 2024 sont dans le résumé
d = r.lire("sef-simplifie")
tout = " ".join(str(l) for c in d["chapitres"] for s in c["sections"] for l in s["lignes"])
assert [c["titre"] for c in d["chapitres"]][:4] == ["L'ouverture", "La réponse", "La redemande de l'ouvreur",
                                                     "La redemande du répondant"]
for attendu in ("Main forte : 22 points ou plus", "Punitif : 10+ H", "Soutien : 5+ cartes", "13–16 points",
                "Stayman", "Texas cœur", "Blackwood 3041"):
    assert attendu in tout, attendu
print("ok")
