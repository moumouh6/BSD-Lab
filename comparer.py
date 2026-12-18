"""Enquête : compare la trace avec chaque empreinte, puis déchiffre le message.

Dossier attendu :
    trace.png                       la trace relevée sur la clé USB
    empreintes/team21_AMANDE.png    une empreinte par fichier : team<numero>_<CLE>.png

Lancer : python3 comparer.py
"""

import os
import re
import sys

import cv2
import numpy as np

from cryptobox import vigenere_dechiffrer

SEUIL = 0.60
DOSSIER = "empreintes"
FICHIER_TRACE = "trace.png"


def imread_unicode(chemin, flags=cv2.IMREAD_GRAYSCALE):
    """cv2.imread échoue sur Windows si le chemin contient des accents ou ·.
    On lit le fichier nous-mêmes puis on laisse OpenCV décoder les octets."""
    try:
        donnees = np.fromfile(chemin, dtype=np.uint8)
    except OSError:
        return None
    if donnees.size == 0:
        return None
    return cv2.imdecode(donnees, flags)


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


def meilleur_angle(trace, empreinte):
    """Comme score(), mais renvoie aussi l'angle qui donne le meilleur résultat."""
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur_score, meilleur_ang = -1, 0
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        if res.max() > meilleur_score:
            meilleur_score, meilleur_ang = res.max(), angle
    return meilleur_ang, meilleur_score


def lire_nom(fichier):
    """'Team 21 · clé AMANDE.png' -> ('team21', 'AMANDE')
    'Team 5 (vous) · clé MENTHE.png' -> ('team5', 'MENTHE')
    Accepte aussi l'ancien format team21_AMANDE.png."""
    nom = os.path.splitext(fichier)[0]

    m = re.search(r"(\d+).*?(?:cl[ée]|key)\s+([A-ZÀ-Ü]+)", nom, re.IGNORECASE)
    if m:
        return f"team{m.group(1)}", m.group(2).upper()

    if "_" in nom:
        team, _, cle = nom.partition("_")
        return team, cle.upper()

    # dernier recours : numéro = premier nombre trouvé, clé = dernier mot
    nums = re.search(r"\d+", nom)
    team = f"team{nums.group(0)}" if nums else nom
    mots = re.findall(r"[A-ZÀ-Ü]+", nom, re.IGNORECASE)
    cle = mots[-1].upper() if mots else ""
    return team, cle


def main():
    trace = imread_unicode(FICHIER_TRACE)
    if trace is None:
        sys.exit(f"Image introuvable : {FICHIER_TRACE}")

    resultats = []
    for fichier in sorted(os.listdir(DOSSIER)):
        image = imread_unicode(os.path.join(DOSSIER, fichier))
        if image is None:
            continue
        team, cle = lire_nom(fichier)
        # on garde le nom de fichier avec le score : pas besoin de le retrouver après
        resultats.append((score(trace, image), team, cle, fichier))

    resultats.sort(reverse=True, key=lambda r: r[0])

    print(f"{'Team':12} {'Clé':12} Score")
    for s, team, cle, _ in resultats:
        marque = "  <-- au-dessus du seuil" if s > SEUIL else ""
        print(f"{team:12} {cle:12} {s:.3f}{marque}")

    if not resultats or resultats[0][0] <= SEUIL:
        print("\nAucun score au-dessus de", SEUIL, ": réponse INCONNU")
        return

    s, team, cle, fichier_coupable = resultats[0]

    img_coupable = imread_unicode(os.path.join(DOSSIER, fichier_coupable))
    ang, sc = meilleur_angle(trace, img_coupable)
    print(f"\nMeilleur angle pour {team} : {ang}° (score {sc:.3f})")

    print(f"Coupable : {team}, clé {cle}, score {s:.3f}")
    print(vigenere_dechiffrer(MESSAGE.replace("\n", " "), cle))


if __name__ == "__main__":
    main()