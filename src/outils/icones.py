# -*- coding: utf-8 -*-
"""Tire les icônes de J'ai bridge de leurs dessins, src/icone.svg (et src/icone-petite.svg pour 16, 24 et 32 px) :

    .venv/bin/python -I -X utf8 src/outils/icones.py

    src/icone.ico    Windows (raccourcis, Applications) : 16 à 256 px
    src/icone.icns   Mac (l'application dans Applications, le Dock) : le dessin dans la marge d'Apple (824 px sur 1024)
    src/icone.png    256 px : la fenêtre (favicon de app.py) ; help/images/icone.png, 128 px : le titre de l'aide

Sur Mac seulement : le dessin est rendu par Quick Look (qlmanage, le moteur de Safari, avec ses polices), qui remplit
le fond de blanc ; les coins arrondis sont recoupés ici. Pillow vient avec reportlab ; iconutil est dans macOS.
"""
import os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRAND, PETIT = os.path.join(SRC, "icone.svg"), os.path.join(SRC, "icone-petite.svg")
RAYON = .18                                              # le coin du tapis : rx="18" sur 100
PETITES = (16, 24, 32)                                   # les tailles tirées d'icone-petite.svg (lettres seules)


def rendre(svg, tmp):
    """Le dessin en 1024 px, fond transparent hors du carré arrondi."""
    subprocess.run(["qlmanage", "-t", "-s", "1024", "-o", tmp, svg], check=True, capture_output=True)
    im = Image.open(os.path.join(tmp, os.path.basename(svg) + ".png")).convert("RGBA").resize((1024, 1024), Image.LANCZOS)
    masque = Image.new("L", (4096, 4096), 0)             # dessiné en grand puis réduit : un bord adouci
    ImageDraw.Draw(masque).rounded_rectangle((0, 0, 4095, 4095), radius=int(RAYON * 4096), fill=255)
    im.putalpha(masque.resize((1024, 1024), Image.LANCZOS))
    return im


def taille(grand, petit, n):
    return (petit if n in PETITES else grand).resize((n, n), Image.LANCZOS)


def main():
    if sys.platform != "darwin": sys.exit("icones.py se lance sur un Mac (qlmanage, iconutil).")
    tmp = tempfile.mkdtemp(prefix="icones-")
    try:
        grand, petit = rendre(GRAND, tmp), rendre(PETIT, tmp)
        # Windows : une image par taille, les petites tirées du dessin simplifié
        tailles = (256, 128, 64, 48, 32, 24, 16)
        images = [taille(grand, petit, n) for n in tailles]
        images[0].save(os.path.join(SRC, "icone.ico"), sizes=[(n, n) for n in tailles], append_images=images[1:])
        taille(grand, petit, 256).save(os.path.join(SRC, "icone.png"))
        taille(grand, petit, 128).save(os.path.join(os.path.dirname(SRC), "help", "images", "icone.png"))   # le titre de l'aide
        # Mac : le dessin dans la marge d'Apple (824 px centrés sur 1024), puis chaque taille de l'iconset
        marge = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
        marge.alpha_composite(grand.resize((824, 824), Image.LANCZOS), (100, 100))
        marge_petit = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
        marge_petit.alpha_composite(petit.resize((824, 824), Image.LANCZOS), (100, 100))
        jeu = os.path.join(tmp, "icone.iconset"); os.makedirs(jeu)
        for n in (16, 32, 128, 256, 512):
            for k, suffixe in ((1, ""), (2, "@2x")):
                taille(marge, marge_petit, n * k).save(
                    os.path.join(jeu, f"icon_{n}x{n}{suffixe}.png"))
        subprocess.run(["iconutil", "-c", "icns", jeu, "-o", os.path.join(SRC, "icone.icns")], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Écrites : src/icone.ico, src/icone.icns, src/icone.png")


if __name__ == "__main__":
    main()
