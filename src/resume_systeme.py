# -*- coding: utf-8 -*-
"""Le résumé imprimable d'un système d'enchères : un PDF A4 portrait, à donner à un joueur (2026-11-22, l'utilisateur :
« print out a summary of the bidding system … give it to someone and they can clearly understand it », du même niveau
que le rapport d'analyse).

Le contenu est dans systems/<système>/resume.yaml (nos mots, une ligne par enchère : ce qu'elle montre, une explication,
ce qu'elle nie) ; ce module le met en page avec les polices et les couleurs du rapport (build_pdf) : en haut de la
première page le titre et un mode d'emploi, puis deux colonnes (l'utilisateur, 2026-11-22 : « splitting the page into two
vertical columns ») : une section par famille, chacune un titre vert, un court texte et un tableau (l'enchère à gauche,
en gros ; à droite le sens en gras, puis l'explication suivie de « Nie : … » en italique). Les intertitres du tableau
sont sur la bande gris pâle du rapport. Pied de page : le titre et « page n / N ». Une section courte ne se coupe pas ;
une longue garde son titre avec ses premières lignes. Le fichier a un « debut » (sous le titre, page 1) et des
« chapitres » : chacun commence une nouvelle page, son titre en bandeau sur toute la largeur, et les pages suivantes du
chapitre portent en haut « <chapitre> (suite) » (l'utilisateur, 2026-11-22 : l'ouverture, la réponse, la redemande de
l'ouvreur, celle du répondant et l'entame, chacune sur une nouvelle page).

    pdf("sef-simplifie")              ->  <dossier de travail>/documents/resume-sef-simplifie.pdf
    pdf("sef-simplifie", court=True)  ->  <dossier de travail>/documents/resume-court-sef-simplifie.pdf (l'essentiel :
                                          le but de chaque section, puis chaque enchère et ce qu'elle montre)
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # lancé seul (python -I) : les modules voisins
import rapport  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# le bleu des cartons ALERT de la boîte à enchères, celui de l'application (palette, pique 700 : --bc-pique-700)
BLEU_ALERTE = "#3254ac"


def chemin_resume(systeme):
    return os.path.join(RACINE, "systems", systeme, "resume.yaml")


def a_un_resume(systeme):
    return os.path.exists(chemin_resume(systeme))


def lire(systeme):
    from ruamel.yaml import YAML
    with open(chemin_resume(systeme), encoding="utf-8") as f:
        return YAML(typ="safe").load(f)


def sortie_par_defaut(systeme, court=False):
    return os.path.join(rapport.DONNEES, "documents", f"resume-{'court-' if court else ''}{systeme}.pdf")


def _texte(t):
    """Le texte du YAML en Paragraph : échappé, **gras**, ♥ et ♦ en rouge."""
    from xml.sax.saxutils import escape
    import build_pdf as B
    t = escape(" ".join(str(t or "").split()))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return B.suits(t)


def _est_mot(e):
    """« Soutien », « Couleur », « Régulière » : un mot, écrit un peu plus petit pour tenir dans la colonne des enchères
    (« passe », « contre » et « surcontre » restent des enchères)."""
    return e not in ("passe", "contre", "surcontre") and bool(re.search(r"[a-zà-ÿ]{2,}", e))


def pdf(systeme, sortie=None, court=False):
    """Écrit le résumé du système en PDF ; renvoie son chemin. court : la version courte (l'utilisateur, 2026-11-23 :
    « a shorter one … just having a comment at the beginning of the section stating the overall goal and not commenting
    each bid ») : le texte de chaque section (son but) et, pour chaque enchère, ce qu'elle montre ; ni l'explication,
    ni « Nie », ni les notes."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Table, TableStyle, Spacer,
                                    KeepTogether, FrameBreak, NextPageTemplate, PageBreak)
    import build_pdf as B
    r = lire(systeme)
    sortie = sortie or sortie_par_defaut(systeme, court)
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    G, D, H, BAS = 1.7 * cm, 1.7 * cm, 1.5 * cm, 1.6 * cm
    larg = A4[0] - G - D
    ecart = 0.6 * cm
    lc = (larg - ecart) / 2                       # deux colonnes de page
    c_enc = 2.3 * cm
    vert, encre, gris = colors.HexColor(B.GREEN), colors.HexColor(B.INK), colors.HexColor(B.GREY)
    trait = colors.HexColor("#d5dae0")

    s_chap = B.st("rs_c", fontName="DVB", fontSize=22, leading=26, textColor=encre)
    s_chap_col = B.st("rs_cc", fontName="DVB", fontSize=18, leading=22, textColor=encre)   # court : dans la colonne
    s_titre = B.st("rs_t", fontName="DVB", fontSize=24, leading=29, textColor=encre)
    s_sous = B.st("rs_s", fontSize=12, leading=16, textColor=gris, spaceAfter=4)
    s_mode = B.st("rs_m", fontSize=10.5, leading=14.5, alignment=4)
    s_sec = B.st("rs_h", fontName="DVB", fontSize=14, leading=17.5, textColor=vert, spaceBefore=10, spaceAfter=3)
    s_intro = B.st("rs_i", fontSize=10.2, leading=13.8, alignment=4, spaceAfter=4)
    s_enc = B.st("rs_e", fontName="DVB", fontSize=11.5, leading=14)
    s_mot = B.st("rs_em", fontName="DVB", fontSize=10.5, leading=13)   # un mot (Soutien, Couleur…) plutôt qu'une enchère
    s_sens = B.st("rs_se", fontName="DVB", fontSize=10, leading=13)
    s_expl = B.st("rs_x", fontSize=10, leading=13)
    s_sens_court = B.st("rs_sc", fontSize=10.5, leading=13.5)        # la version courte : le sens seul, sans gras
    s_alerte = B.st("rs_al", fontSize=8, leading=11, spaceBefore=2)   # l'étiquette ALERTE sous l'enchère
    s_grp = B.st("rs_g", fontName="DVB", fontSize=10.5, leading=13.5, textColor=vert)
    s_note = B.st("rs_no", fontSize=10.2, leading=13.8, leftIndent=10, bulletIndent=0, spaceBefore=2)

    def style_mot(e, base=None):
        """Le style d'une étiquette de la colonne des enchères (un mot, ou une enchère avec base=s_enc) : plus petit si
        son plus long morceau ne tient pas sur une ligne (« Préférence » ne se coupe pas en « Préféren-ce », « 4SA/6SA »
        ne déborde pas)."""
        from reportlab.pdfbase.pdfmetrics import stringWidth
        base = base or s_mot
        place = c_enc - 10 - 1
        long_ = max((stringWidth(m, "DVB", 1) for m in e.split()), default=1)
        taille = min(base.fontSize, place / long_)
        return base if taille >= base.fontSize else B.st(f"rs_em{taille:.1f}", fontName="DVB", fontSize=taille,
                                                        leading=base.leading)

    def tableau(lignes, haut=True, bas=True):
        """L'enchère à gauche ; à droite ce qu'elle montre (gras), puis l'explication et ce qu'elle nie (italique)."""
        rows, styles = [], [("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                            ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5)]
        for i, l in enumerate(lignes):
            if "groupe" in l:
                rows.append([Paragraph(_texte(l["groupe"]), s_grp), ""])
                styles += [("SPAN", (0, i), (1, i)), ("BACKGROUND", (0, i), (-1, i), colors.HexColor(B.BANDE)),
                           ("TOPPADDING", (0, i), (-1, i), 4), ("BOTTOMPADDING", (0, i), (-1, i), 4)]
                continue
            expl = "" if court else _texte(l.get("texte", ""))   # l'explication, puis « Nie : … » à la suite, en italique
            if l.get("nie") and not court:
                expl += (" " if expl else "") + f'<font name="DVI" color="#3d434d">Nie : {_texte(l["nie"])}</font>'
            sens_ = (l.get("court") or l.get("sens", "")) if court else l.get("sens", "")   # « court » : le sens abrégé
            droite = [Paragraph(_texte(sens_), s_sens_court if court else s_sens)] + \
                ([Paragraph(expl, s_expl)] if expl else [])
            gauche = [Paragraph(_texte(l["e"]), style_mot(l["e"]) if _est_mot(l["e"]) else style_mot(l["e"], s_enc))]
            if l.get("alerte"):                       # l'étiquette ALERTE, blanc sur bleu (le carton ALERT), sous l'enchère
                gauche.append(Paragraph(f'<font name="DVB" size="8" color="white" backColor="{BLEU_ALERTE}">&nbsp;ALERTE&nbsp;</font>',
                                        s_alerte))
            rows.append([gauche, droite])
            suivante = lignes[i + 1] if i + 1 < len(lignes) else None     # un trait fin entre deux enchères
            if (suivante is not None and "groupe" not in suivante) or (suivante is None and not bas):
                styles.append(("LINEBELOW", (0, i), (-1, i), 0.5, trait))
        t = Table(rows, colWidths=[c_enc, lc - c_enc])
        if haut: styles.append(("LINEABOVE", (0, 0), (-1, 0), 1.2, vert))
        if bas: styles.append(("LINEBELOW", (0, -1), (-1, -1), 1.2, vert))
        t.setStyle(TableStyle(styles))
        return t

    def entete():
        """Le titre, le sous-titre et le mode d'emploi : en haut de la première page, sur toute la largeur."""
        sous = r.get("sous_titre_court") if court else r.get("sous_titre")
        mode_ = r.get("mode_emploi_court") if court else r.get("mode_emploi")
        h = [Paragraph(_texte(r["titre"]), s_titre), Paragraph(_texte(sous or ""), s_sous)]
        if mode_:
            mode = Table([[Paragraph(_texte(mode_), s_mode)]], colWidths=[larg])
            mode.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#e6efe9")),
                                      ("LINEBEFORE", (0, 0), (0, -1), 3, vert),
                                      ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                                      ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
            h += [Spacer(1, 4), mode]
        return h

    h_entete = sum(f.wrap(larg, A4[1])[1] + f.getSpaceBefore() + f.getSpaceAfter() for f in entete()) + 6

    h_chap = 1.55 * cm                           # le bandeau du titre d'un chapitre, en haut de sa première page

    def titre_chapitre(t):
        """Le titre d'un chapitre sur toute la largeur, souligné de vert ; il note le chapitre pour le haut des pages
        suivantes (« … (suite) »)."""
        tab = Table([[Paragraph(_texte(t), s_chap)]], colWidths=[larg])
        tab.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 1.6, vert), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                 ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        tab._chapitre = t
        return tab

    def sections(secs):
        histoire = []
        for sec in secs:
            if sec.get("colonne") == "nouvelle": histoire.append(FrameBreak())   # en haut de la colonne suivante
            tete = [Paragraph(_texte(sec["titre"]), s_sec)]
            if sec.get("texte"): tete.append(Paragraph(_texte(sec["texte"]), s_intro))
            lignes = sec.get("lignes") or []
            notes = [] if court else [Paragraph(_texte(n), s_note, bulletText="•") for n in sec.get("notes") or []]
            if notes: notes.insert(0, Spacer(1, 3))
            if len(lignes) <= 7 or court:                 # une petite section ne se coupe pas ; dans l'essentiel, aucune :
                                                          # elle passe entière à la colonne suivante (l'utilisateur,
                                                          # 2026-11-23 : « doesn't matter if you have blank space »)
                histoire.append(KeepTogether(tete + ([tableau(lignes)] if lignes else []) + notes)); continue
            # une grande : le titre, le texte et les trois premières lignes restent ensemble, le reste suit et se coupe
            k = 3 + sum(1 for l in lignes[:3] if "groupe" in l)
            histoire.append(KeepTogether(tete + [tableau(lignes[:k], bas=False)]))
            histoire += [tableau(lignes[k:], haut=False)] + notes
        return histoire

    def faire_histoire():                         # neuve à chaque passage : reportlab découpe les tableaux en place
        histoire = [NextPageTemplate("suite")] + entete() + [FrameBreak()] + sections(r.get("debut") or r.get("sections") or [])
        for ch in r.get("chapitres") or []:
            if court:                                 # la version courte : le titre du chapitre en haut de la colonne,
                                                      # chaque chapitre en haut d'une nouvelle page (l'utilisateur, 2026-11-23)
                tab = Table([[Paragraph(_texte(ch["titre"]), s_chap_col)]], colWidths=[lc])
                tab.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 1.6, vert), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                         ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
                tab._chapitre = ch["titre"]
                secs = sections(ch["sections"])       # le titre reste avec le début de la première section ; sans
                debut_ = secs[0]._content if isinstance(secs[0], KeepTogether) else [secs[0]]   # KeepTogether imbriqué :
                histoire += [PageBreak(), KeepTogether([tab] + list(debut_))] + secs[1:]   # reportlab le croit infiniment haut
                continue
            # la version détaillée : chaque chapitre sur une nouvelle page (l'utilisateur, 2026-11-22)
            histoire += [NextPageTemplate("chapitre"), PageBreak(), titre_chapitre(ch["titre"]), FrameBreak(),
                         NextPageTemplate("suite")] + sections(ch["sections"])
        return histoire

    pied = re.sub(r"\s+", " ", r["titre"]) + (" – l'essentiel" if court else " – le système en bref")

    class Doc(BaseDocTemplate):
        def afterFlowable(self, f):
            if getattr(f, "_chapitre", None): self._chapitre = f._chapitre

    haut_page = A4[1] - H - BAS

    def page(c, doc):
        modele = doc.pageTemplate.id
        c.saveState(); c.setFont("DV", 8); c.setFillColor(colors.HexColor("#777"))
        c.drawString(G, 1.0 * cm, pied)
        c.drawRightString(A4[0] - D, 1.0 * cm, f"page {doc.page} / {doc._total}" if getattr(doc, "_total", 0) else f"page {doc.page}")
        if modele == "suite" and getattr(doc, "_chapitre", None) and not court:     # en haut des pages suivantes d'un chapitre
            c.setFont("DVB", 9); c.setFillColor(gris)
            c.drawString(G, A4[1] - 1.0 * cm, re.sub(r"\s+", " ", doc._chapitre) + " (suite)")
        haut_col = haut_page - {"premiere": h_entete, "chapitre": h_chap}.get(modele, 0)
        c.setStrokeColor(trait); c.setLineWidth(0.6)                   # un trait fin entre les deux colonnes
        c.line(G + lc + ecart / 2, BAS, G + lc + ecart / 2, BAS + haut_col)
        c.restoreState()

    def colonnes(haut_col):
        return [Frame(G + k * (lc + ecart), BAS, lc, haut_col, id=f"c{k}", leftPadding=0, rightPadding=0,
                      topPadding=0, bottomPadding=0) for k in range(2)]

    def construire(chemin_, total):
        doc = Doc(chemin_, pagesize=A4, leftMargin=G, rightMargin=D, topMargin=H, bottomMargin=BAS,
                  title=pied, author="")
        doc._total = total
        tete = Frame(G, A4[1] - H - h_entete, larg, h_entete, id="tete", leftPadding=0, rightPadding=0,
                     topPadding=0, bottomPadding=0)
        bandeau = Frame(G, A4[1] - H - h_chap, larg, h_chap, id="chap", leftPadding=0, rightPadding=0,
                        topPadding=0, bottomPadding=0)
        doc.addPageTemplates([PageTemplate(id="premiere", frames=[tete] + colonnes(haut_page - h_entete), onPage=page),
                              PageTemplate(id="suite", frames=colonnes(haut_page), onPage=page),
                              PageTemplate(id="chapitre", frames=[bandeau] + colonnes(haut_page - h_chap), onPage=page)])
        doc.build(faire_histoire())
        return doc.page

    provisoire = sortie[:-4] + ".provisoire.pdf"
    n = construire(provisoire, 0)                 # un premier passage pour compter les pages, puis « page n / N »
    construire(provisoire, n)
    os.replace(provisoire, sortie)
    return sortie


if __name__ == "__main__":
    import sys
    court_ = "--court" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--court"]
    print(pdf(args[0] if args else "sef-simplifie", args[1] if len(args) > 1 else None, court=court_))
