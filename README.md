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

## Résultats (sortie du programme)

Les captures d'écran sont à ajouter ici (dossier `captures/`). La sortie texte du programme :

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

![Capture du programme](captures/execution.png)
