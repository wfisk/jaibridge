# -*- coding: utf-8 -*-
"""Le nom du programme et ses adresses, en un seul endroit : ce que les membres voient (fenêtre, aide, PDF, raccourcis).

Bridge Coach s'est appelé Je bridge en 2.0 (2026-11-22 ; jebridge.fr), puis J'ai bridge en 2.1 (l'utilisateur,
2026-11-29 ; jaibridge.fr). Une majuscule, au J seulement : « J'ai bridge », apostrophe droite ; `jaibridge` dans les
noms de fichiers et les adresses. Les noms cachés gardent le premier (bridge-coach.ini, les dossiers de réglages
« Bridge Coach », bridge-coach.sh / .bat, les variables BRIDGE_COACH_…, « format »: « bridge-coach » des séances) :
les mises à jour des versions d'avant, les raccourcis et les fichiers des membres continuent de marcher.

Seulement la bibliothèque standard, rien d'autre : maj.py le lit aussi.
"""
NOM = "J'ai bridge"
ANCIENS_NOMS = ("Je bridge", "Bridge Coach")                # 2.0.x, puis 1.x : raccourcis et application Mac à renommer
DEVISE = "le compagnon du cours de bridge au club"
DEPOT = "wfisk/jaibridge"                                   # GitHub ; wfisk/jebridge et wfisk/bridge-coach y renvoient
SITE = "https://jaibridge.fr"
ARCHIVES = ("jaibridge", "jebridge", "bridge-coach")        # le nom de l'archive publiée, du plus récent au plus ancien
