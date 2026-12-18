"""Enquête : compare la trace avec chaque empreinte, puis déchiffre le message.

Dossier attendu :
    trace.png                       la trace relevée sur la clé USB
    empreintes/team21_AMANDE.png    une empreinte par fichier : team<numero>_<CLE>.png

Lancer : python3 comparer.py
"""

import os
import sys

import cv2

from cryptobox import vigenere_dechiffrer

SEUIL = 0.60
DOSSIER = "empreintes"
FICHIER_TRACE = "trace.png"

MESSAGE = """WR VFSUIE UI IMMAWZV EMMU CR SQR JKGZI UG
VVDAAMFP, TRA SDIT WRV NMQXV. NI TWVM IJV
FRVSVI."""


def score(trace, empreinte):
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        meilleur = max(meilleur, res.max())
    return meilleur


def lire_nom(fichier):
    """team21_AMANDE.png -> ('team21', 'AMANDE')"""
    nom = os.path.splitext(fichier)[0]
    team, _, cle = nom.partition("_")
    return team, cle.upper()


def main():
    trace = cv2.imread(FICHIER_TRACE, 0)
    if trace is None:
        sys.exit(f"Image introuvable : {FICHIER_TRACE}")

    resultats = []
    for fichier in sorted(os.listdir(DOSSIER)):
        image = cv2.imread(os.path.join(DOSSIER, fichier), 0)
        if image is None:
            continue
        team, cle = lire_nom(fichier)
        resultats.append((score(trace, image), team, cle))

    resultats.sort(reverse=True)

    print(f"{'Team':12} {'Clé':12} Score")
    for s, team, cle in resultats:
        marque = "  <-- au-dessus du seuil" if s > SEUIL else ""
        print(f"{team:12} {cle:12} {s:.3f}{marque}")

    if not resultats or resultats[0][0] <= SEUIL:
        print("\nAucun score au-dessus de", SEUIL, ": réponse INCONNU")
        return

    s, team, cle = resultats[0]
    print(f"\nCoupable : {team}, clé {cle}, score {s:.3f}")
    print(vigenere_dechiffrer(MESSAGE.replace("\n", " "), cle))


if __name__ == "__main__":
    main()