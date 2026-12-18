# CryptoBox

Outil de cryptographie codé à la main en Python 3 (aucune bibliothèque de cryptographie, sauf `hashlib` pour SHA-256 comme demandé au TP3).

Contenu :

| Brique | Fonctions |
|---|---|
| TP1 | César, substitution, transposition par colonnes |
| TP2 | Vigenère, casseur de Vigenère |
| TP3 | RSA jouet, empreintes SHA-256 |

## Lancer l'outil

Prérequis : Python 3.8 ou plus. Rien à installer.

```bash
python3 cryptobox.py
```

Le script exécute dans l'ordre :
1. les tests de validation des exemples donnés dans les sujets (affichent `OK` ou `ERREUR`) ;
2. la résolution des challenges des TP1, TP2 et TP3.

Chaque fonction peut aussi être utilisée depuis un autre programme :

```python
from cryptobox import cesar_chiffrer, vigenere_casser, rsa_casser
print(cesar_chiffrer("BONJOUR", 3))      # ERQMRXU
```

## Comment c'est codé et comment ça marche

### César
- `cesar_chiffrer(msg, k)` : chaque lettre devient `(M + k) mod 26`.
- `cesar_dechiffrer(msg, k)` : même chose avec `-k`.
- `cesar_brute_force(msg)` : teste les 25 clés et renvoie la liste des textes possibles. On garde celui qui est lisible.

### Substitution
- La clé est un alphabet de 26 lettres : A est remplacé par `cle[0]`, B par `cle[1]`, etc.
- Pour déchiffrer, on construit la table inverse : si `cle[i] = X`, alors `X` redevient la lettre numéro `i`.

### Transposition par colonnes
- Chiffrer : on complète le message avec des `X` jusqu'à un multiple de la longueur du mot-clé, on l'écrit en lignes sous le mot-clé, on numérote les colonnes dans l'ordre alphabétique des lettres du mot-clé (`sorted(range(n), key=...)`), puis on lit chaque colonne de haut en bas dans cet ordre.
- Déchiffrer : on remplit la grille colonne par colonne dans l'ordre alphabétique, puis on la relit ligne par ligne.

### Vigenère
- Chaque lettre est décalée par la lettre de clé correspondante (A = 0 … Z = 25).
- Convention du sujet : espaces, chiffres et ponctuation sont recopiés tels quels, et la clé n'avance que sur les lettres.
- `vigenere_chiffrer` / `vigenere_dechiffrer` : une boucle avec un compteur `ki` qui n'augmente que sur une lettre.

### Casseur de Vigenère (`vigenere_casser(texte, L)`)
1. On garde uniquement les lettres du texte chiffré.
2. On découpe en `L` colonnes (`lettres[col::L]`) : chaque colonne est un simple César.
3. Dans chaque colonne, on compte les fréquences et on prend la lettre la plus fréquente : c'est un E chiffré.
4. Décalage = (lettre la plus fréquente − E) mod 26, la lettre de clé est la lettre de ce rang.
5. On assemble les `L` lettres pour obtenir la clé.

Si la longueur est inconnue (bonus), on essaie `L = 2` à `10` et on garde la plus petite qui donne un texte lisible.

### RSA jouet
Aucun `pow(m, e, n)` n'est utilisé.
- `puissance_mod(m, e, n)` : `r = 1`, puis `e` fois `r = (r * m) % n`.
- `rsa_verifier_e(e, phi)` : aucun nombre de 2 à `e` ne divise à la fois `e` et `φ`.
- `rsa_cles(p, q, e)` : `n = p × q`, `φ = (p − 1)(q − 1)`, puis `d` est le premier entier tel que `(e × d) mod φ = 1`.
- `rsa_chiffrer_mot` / `rsa_dechiffrer_mot` : chaque lettre (A = 0 … Z = 25) est chiffrée seule, donc un mot de 8 lettres donne 8 nombres.
- `rsa_casser(n, e)` : on cherche le plus petit diviseur `p` de `n`, on en déduit `q = n / p`, `φ`, puis `d`. Cela marche seulement parce que `n` est minuscule : sur un vrai RSA, factoriser `n` est infaisable.

### SHA-256 (via `hashlib`)
- `sha256_texte(texte)` : empreinte d'un texte.
- `sha256_fichier(chemin)` : empreinte d'un fichier, lu par blocs de 64 Ko.
- `fichiers_identiques(c1, c2)` : compare les deux empreintes (identiques ou modifiés).
- `casser_mot_de_passe(empreinte)` : essaie AAAA, AAAB… jusqu'à ZZZZ (26⁴ = 456 976 essais) et renvoie le mot dont l'empreinte correspond. C'est une attaque par force brute : un mot de passe court est donc très faible.

## Enquête : qui a volé l'interro ?

### Démarche

1. Récupération de la trace (`trace.png`) et constitution d'un carnet de suspects dans `empreintes/` : les 5 empreintes de l'énoncé, complétées par les empreintes obtenues sur Discord auprès des autres teams, puis par le fichier de police publié par l'enseignant.
2. Comparaison de la trace avec chaque empreinte du carnet via `comparer.py`, qui fait tourner le centre de la trace de -60° à +60° (par pas de 3°) et garde le meilleur score de corrélation (`cv2.matchTemplate`, `TM_CCOEFF_NORMED`) pour chaque suspect.
3. Seuil retenu : **0,60**, celui donné dans l'énoncé.

### Sortie de `python comparer.py`

![Résultat du terminal](result.png)

### Tableau des scores (seuil = 0,60)

| Team | Clé | Score |
|---|---|---|
| **team23** | **CERISIER** | **0.738** ⬅️ au-dessus du seuil |
| team5 | MENTHE | 0.419 |
| team35 | ORCHIDEE | 0.408 |
| team3 | TAMARIN | 0.398 |
| team14 | VANILLE | 0.394 |
| team49 | PIMENT | 0.384 |
| team26 | MYRTILLE | 0.372 |
| team38 | ERABLE | 0.367 |
| team40 | PEUPLIER | 0.359 |
| team15 | MUSCADE | 0.354 |
| team2 | ORANGER | 0.352 |
| team19 | ORANGER | 0.352 |
| team15 | MIMOSA | 0.347 |
| team9 | CANNELLE | 0.343 |
| team2 | MELEZE | 0.341 |
| team15 | MELEZE | 0.341 |
| team13 | GINGEMBRE | 0.336 |
| team2 | NOISETTE | 0.329 |
| team17 | ROMARIN | 0.325 |
| team15 | POIVRIER | 0.321 |
| team2 | JASMIN | 0.313 |
| team21 | AMANDE | 0.301 |
| team50 | CORIANDRE | 0.291 |
| team10 | LAVANDE | 0.275 |
| team2 | SAFRAN | 0.275 |
| team2 | SAFRAN | 0.275 |
| team24 | NOYER | 0.268 |
| team11 | FIGUIER | 0.263 |

**Coupable : team23, clé `CERISIER`, score 0.738.**

### Déchiffrement

Le texte volé, déchiffré avec la clé `CERISIER` :

> UN EXAMEN SE REUSSIT AVEC UN BON SCORE DE REVISION, PAS AVEC UNE FUITE. LE CODE EST BANANE.

**Code soumis : `BANANE`**

### Le piège rencontré

Avec notre carnet de départ (les 5 empreintes de l'énoncé : AMANDE, LAVANDE, NOYER, PEUPLIER, MENTHE), le meilleur score obtenu était seulement **0.419** (team5, notre propre empreinte), largement sous le seuil de 0,60. Cela ressemblait au scénario du **faux doigt** : on aurait pu conclure trop vite que la trace n'appartenait à personne de la promo et répondre `INCONNU`.

En réalité, le coupable (team23) n'était simplement pas encore dans notre carnet : il a fallu l'échange d'empreintes sur Discord et le fichier de police pour l'obtenir. Une fois ajouté, son score (0.738) se détache nettement du reste du classement (le deuxième meilleur reste à 0.419) : il n'y a donc pas eu de **faux jumeau** ambigu une fois le carnet complet — le vrai piège ici était de conclure trop tôt sur un carnet incomplet.

### Empreinte du coupable annotée (bonus)

<table>
<tr>
<td align="center"><b>Trace relevée sur la clé USB</b><br><img src="trace.png" width="300"></td>
<td align="center"><b>Empreinte team23 (annotée)</b><br><img src="team23-cléCERISIER-annote.png" width="300"></td>
</tr>
</table>

La zone encadrée en rouge correspond à la portion de la trace retrouvée sur la clé USB, repositionnée (rotation ≈ 42°) pour correspondre au centre de l'empreinte de team23 (score 0.738).

## Résultats (sortie du programme)



```
=== Tests de validation ===
César chiffrer BONJOUR k=3 : ERQMRXU  OK
Subst chiffrer ATTAQUE : QZZQJXT  OK
Transpo chiffrer RENDEZVOUSAMIDI : ESIEVMRZANOIDUD  OK
...
=== Tests RSA / SHA-256 ===
p=5 q=11 e=3 : n=55 phi=40 d=27  OK
Chiffrer BSD : [1, 2, 27]  (attendu [1, 2, 27])
SHA abc : True
...
```