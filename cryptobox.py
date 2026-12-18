#!/usr/bin/env python3
import hashlib
from itertools import product


# César

def cesar_chiffrer(msg, k):
    return ''.join(chr((ord(c) - ord('A') + k) % 26 + ord('A')) for c in msg)


def cesar_dechiffrer(msg, k):
    return cesar_chiffrer(msg, -k)


def cesar_brute_force(msg):
    return [(k, cesar_dechiffrer(msg, k)) for k in range(1, 26)]


# Substitution

def subst_chiffrer(msg, cle):
    return ''.join(cle[ord(c) - ord('A')] for c in msg)


def subst_dechiffrer(msg, cle):
    inv = [''] * 26
    for i, lettre in enumerate(cle):
        inv[ord(lettre) - ord('A')] = chr(ord('A') + i)
    return ''.join(inv[ord(c) - ord('A')] for c in msg)


# Transposition par colonnes

def _ordre_colonnes(mot_cle):
    return sorted(range(len(mot_cle)), key=lambda i: mot_cle[i])


def transpo_chiffrer(msg, mot_cle):
    n = len(mot_cle)
    while len(msg) % n != 0:
        msg += 'X'
    nb_lignes = len(msg) // n
    grille = [list(msg[i * n:(i + 1) * n]) for i in range(nb_lignes)]
    ordre = _ordre_colonnes(mot_cle)
    return ''.join(grille[ligne][col] for col in ordre for ligne in range(nb_lignes))


def transpo_dechiffrer(msg, mot_cle):
    n = len(mot_cle)
    nb_lignes = len(msg) // n
    ordre = _ordre_colonnes(mot_cle)
    grille = [[''] * n for _ in range(nb_lignes)]
    pos = 0
    for col in ordre:
        for ligne in range(nb_lignes):
            grille[ligne][col] = msg[pos]
            pos += 1
    return ''.join(grille[ligne][col] for ligne in range(nb_lignes) for col in range(n))


# Vigenère

def vigenere_chiffrer(msg, cle):
    cle = cle.upper()
    res = []
    ki = 0
    for c in msg:
        if c.isalpha():
            k = ord(cle[ki % len(cle)]) - ord('A')
            res.append(chr((ord(c.upper()) - ord('A') + k) % 26 + ord('A')))
            ki += 1
        else:
            res.append(c)
    return ''.join(res)


def vigenere_dechiffrer(msg, cle):
    cle = cle.upper()
    res = []
    ki = 0
    for c in msg:
        if c.isalpha():
            k = ord(cle[ki % len(cle)]) - ord('A')
            res.append(chr((ord(c.upper()) - ord('A') - k) % 26 + ord('A')))
            ki += 1
        else:
            res.append(c)
    return ''.join(res)


def vigenere_casser(texte_chiffre, longueur_cle):
    # on suppose que la lettre la plus fréquente de chaque colonne correspond à E
    lettres = [c for c in texte_chiffre.upper() if c.isalpha()]
    cle = []
    for col in range(longueur_cle):
        colonne = lettres[col::longueur_cle]
        freq = [0] * 26
        for c in colonne:
            freq[ord(c) - ord('A')] += 1
        lettre_max = freq.index(max(freq))
        decalage = (lettre_max - (ord('E') - ord('A'))) % 26
        cle.append(chr(ord('A') + decalage))
    return ''.join(cle)


# RSA (sans pow(m, e, n))

def puissance_mod(m, e, n):
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def rsa_verifier_e(e, phi):
    return all(not (e % k == 0 and phi % k == 0) for k in range(2, e + 1))


def rsa_cles(p, q, e):
    n = p * q
    phi = (p - 1) * (q - 1)
    if not rsa_verifier_e(e, phi):
        raise ValueError("e n'est pas premier avec phi")
    d = 1
    while (e * d) % phi != 1:
        d += 1
    return n, phi, d


def rsa_chiffrer_mot(mot, e, n):
    return [puissance_mod(ord(c) - 65, e, n) for c in mot]


def rsa_dechiffrer_mot(nombres, d, n):
    return ''.join(chr(puissance_mod(c, d, n) + 65) for c in nombres)


def rsa_casser(n, e):
    p = 2
    while n % p != 0:
        p += 1
    q = n // p
    phi = (p - 1) * (q - 1)
    d = 1
    while (e * d) % phi != 1:
        d += 1
    return p, q, phi, d


# SHA-256

def sha256_texte(texte):
    return hashlib.sha256(texte.encode('utf-8')).hexdigest()


def sha256_fichier(chemin):
    h = hashlib.sha256()
    with open(chemin, 'rb') as f:
        for bloc in iter(lambda: f.read(65536), b''):
            h.update(bloc)
    return h.hexdigest()


def fichiers_identiques(chemin1, chemin2):
    return sha256_fichier(chemin1) == sha256_fichier(chemin2)


def casser_mot_de_passe(empreinte, longueur=4):
    for t in product("ABCDEFGHIJKLMNOPQRSTUVWXYZ", repeat=longueur):
        mot = ''.join(t)
        if sha256_texte(mot) == empreinte:
            return mot
    return None


# Tests

def tests_vigenere():
    print("=== Tests Vigenère ===")
    r = vigenere_chiffrer("ATTAQUE A L'AUBE", "CLE")
    attendu1 = "CEXCBYG A L'CFFG"
    print(f"Vigenère chiffrer : {r}  {'OK' if r == attendu1 else 'ERREUR attendu ' + attendu1}")
    r = vigenere_chiffrer("LA CLE, 14H", "TP")
    print(f"Vigenère chiffrer : {r}  {'OK' if r == 'EP VAX, 14W' else 'ERREUR (attendu EP VAX, 14W)'}")
    r = vigenere_dechiffrer("CEXCBYG A L'CFFG", "CLE")
    attendu3 = "ATTAQUE A L'AUBE"
    print(f"Vigenère déchiffrer : {r}  {'OK' if r == attendu3 else 'ERREUR'}")
    print()


def tests():
    print("=== Tests de validation ===")
    r = cesar_chiffrer("BONJOUR", 3)
    print(f"César chiffrer BONJOUR k=3 : {r}  {'OK' if r == 'ERQMRXU' else 'ERREUR'}")
    r = cesar_dechiffrer("ERQMRXU", 3)
    print(f"César déchiffrer ERQMRXU k=3 : {r}  {'OK' if r == 'BONJOUR' else 'ERREUR'}")
    cle_s = "QWERTYUIOPASDFGHJKLZXCVBNM"
    r = subst_chiffrer("ATTAQUE", cle_s)
    print(f"Subst chiffrer ATTAQUE : {r}  {'OK' if r == 'QZZQJXT' else 'ERREUR'}")
    r = subst_dechiffrer("QZZQJXT", cle_s)
    print(f"Subst déchiffrer QZZQJXT : {r}  {'OK' if r == 'ATTAQUE' else 'ERREUR'}")
    r = transpo_chiffrer("RENDEZVOUSAMIDI", "PORTE")
    print(f"Transpo chiffrer RENDEZVOUSAMIDI : {r}  {'OK' if r == 'ESIEVMRZANOIDUD' else 'ERREUR'}")
    r = transpo_dechiffrer("ESIEVMRZANOIDUD", "PORTE")
    print(f"Transpo déchiffrer ESIEVMRZANOIDUD : {r}  {'OK' if r == 'RENDEZVOUSAMIDI' else 'ERREUR'}")
    print()


def tests_tp3():
    print("=== Tests RSA / SHA-256 ===")
    n, phi, d = rsa_cles(5, 11, 3)
    print(f"p=5 q=11 e=3 : n={n} phi={phi} d={d}  {'OK' if (n, phi, d) == (55, 40, 27) else 'ERREUR'}")
    print(f"Chiffrer 9 : {puissance_mod(9, 3, 55)}  (attendu 14)")
    print(f"Déchiffrer 14 : {puissance_mod(14, 27, 55)}  (attendu 9)")
    print(f"Chiffrer BSD : {rsa_chiffrer_mot('BSD', 3, 55)}  (attendu [1, 2, 27])")
    n, phi, d = rsa_cles(61, 53, 17)
    print(f"p=61 q=53 e=17 : n={n} d={d}  (attendu 3233, 2753)")
    print(f"Chiffrer 65 : {puissance_mod(65, 17, 3233)}  (attendu 2790)")
    print(f"SHA abc : {sha256_texte('abc') == 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'}")
    print(f"SHA vide : {sha256_texte('') == 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}")
    print(f"SHA BSD : {sha256_texte('BSD') == '49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93'}")
    print()


# Challenges

def challenge():
    print("=== Challenge binôme 05 ===")
    msg = "VQUCHCAKFT"
    cle_subst = "WQINTALMVYHJORKBUXPDSGZCFE"
    mot_cle_transpo = "NUAGE"

    print(f"Message chiffré : {msg}")
    print()

    apres_subst = subst_dechiffrer(msg, cle_subst)
    print(f"Après déchiffrement Substitution : {apres_subst}")

    apres_transpo = transpo_dechiffrer(apres_subst, mot_cle_transpo)
    print(f"Après déchiffrement Transposition : {apres_transpo}")

    print("\nForce brute César :")
    for k, texte in cesar_brute_force(apres_transpo):
        print(f"  k={k:2d} : {texte}")

    print()


def challenge_tp2():
    print("=== Challenge TP2 · Groupe 5 ===\n")

    msg1 = "PLJZTQLZ"
    cle1 = "OLYJUZCZY"
    flag1 = vigenere_dechiffrer(msg1, cle1)
    print(f"Challenge 1 — Vigenère déchiffré (clé {cle1}) : {flag1}\n")

    texte2 = """EJQNCCM SJV CKTVAJV, VGH TGRHOU DGI HRXHXX AJXBU DKSWHC C SXH
RHCUPZTWV. VG GBHVXO GITXY WYWYHJWV VG BXBJ : VS NT FTXVKITK
TYDSV RTEYXBG, A'XCSHWK ABHFLD VDNI. QHC ITGTWDEZ DGI IRXE
PIEWLC C RTRMHB NT LTSV NG AXJWV WGHLPLHC. CJ WTGXD, QC LT
HRXVTGIFLD FT WTHDVGG ETX OOVIKTX GO N'PEEMDLGI, VDRPO NT
YPNVKKI CJQHC ETLPW. FOVIX BJWRQSX HZIPKHTXY FYPIKT ZQ
KFKXGXDSTT JJN QO UPOPNW ZCH EXWH, WCXL TQOO FTOTSDSV UKPLLVG
SXH VXO N'TGCJPS EDFEYDSV AXH QHDVGXH. QHC UPOPSWC CGTQJV NW
CXJALOOT LXJFVG POPNHXV SXYF UOOPKFZH AWT VWFTEG ATCLXO WIBANVO
ETKIFLXGH ETYWBGH UXJQ ZNJL HTXFGCM FZH VGH TJYUOU. POTH FOVIX
HNPZNT HQXHBXPMXTQ, SNH IDZYKKTGI HDCUTK AF SVWETGY GOU
RAXKIBGBXCYV NG AXJW HZQFNT. NO K HPEAZ DDVTGSWH VC GXCFLCUPGRJ
SYWG JJJ GOU RAXKIBGBXCYV ZNJL HTOSFTL PUSKTPBHXHXV TG TZUYRT.
NC GRX ODM SJ SKUHX STLD GIKT QRXI, XFEWHFKHBQQH OV SBUKHBGCM
ETXB EWTFZH CGGOXHH. VG EKDGOOOT XHY TEG AT BJPYKGX WZPKKCX
EWHPGGX AJV WQIL HNPZNTL, AJV NCIXH IH XCXLHFQMG TM AJV ZTTGDRV.
VGH TIYDAWPGIX OO UPOTSW DTTL QNHX. NDKHVX'SNH KTHXZGGXCY XXG
QTHJ GO FDGCJHC XDETJ, LVU RHBRHXETGI UDB GHLPDHB NTL BTWC FT
IPXVO NTL EQXC EDNGFQDU, ENXX OOU KTGNDXVTL PAHM FTL RMLPHGXH F
OK HXG. JSH QTPGSJ SKTIBT IHC EDFEYHC VDFQJ HX SJXAVXOU BBCZWOU.
EHJW VO RGHIJJOT, DG EJXD WIBANVOT JG VJVDKDGCFLBG SX BTWC FT
IPXVO, SJB GJWSGCM ETXB PDNH IHC UJBIJV NG RTGFFDGGXH
FOOCIHXWHC. KA LJKISV PEDWV NG GXIJQST JG HJXV ODM SJ SKUHX
EWLXEXIPQ, WBGH EDSJ, OV S'TRYLFGG EP AHBKUBRFWSQC XC IHEZ
TMPUHC RPKITXD QJ XAQH OUI IGTSYUTX. AJV MNTL SJ FRKUYGJPOPI
KTXVOOQETSW KWM VAJV N'WCX BFLCQC. NCJ SYTIX QQLXFTX CJ SBQIXVJ
USGC LX QD MNT KTXWO UDNH QH ZCXEAFVCQC. XC NQPQGFPYLAWT,
E'TWUOWG EP UOEU UKTVXOPIX RTQCKHMT F HMTXKT ZQO EAX SNUOEIXBJQD
FPGH QH MQSX SZ SBQVKPRPO. NT VDIH OUI XCXXSVT IPWWKIT TKJF NGH
VDQOOIJXH, HRZKT LJW XX UTKKJXB QJ IJGOSG ETG JUBGJK HZU
SPIXGSHD. FTL GTEYVH IPWFYWGXCY HX RTKBFQOPRX AJV NGEHIX SEDABRX
D VC GXRMHBEWX SJ FOU RETX REDABTJV OV AXH ZWSNXLTSW OP FNTQTEGH
FXSXDGH. ETX EYPCXH UUKVXJJJV CQCM ETXBVPGI HRXPJXH : LDBFTK AJV
MNTL SFQC FTL UNFRKTKH XHZCGXH TX NCCL JS FYHUKT-KRBV CNBJUSSJX,
ANPSVTK AJV ZGGLDSQOU FNX D RXV PVRJV OV RAPSJOT XFBJGSCIXBJQD
WCX RQH NGH JJJ O'YP HHJUFYPCX FZ'HVNT T EZ HDTT XMURCGT. EP
GLLNXHIMHAWT WT Q'XXKKXGXLDG DNKWH CGH IDWWOU P AJNW RGJKTX. GOU
AXH UUOOXXGJV WKCNIJV, VGH XIZGSCCMH XH ZTTVXULDGCM KJUC NTL
BJLVNTNGJV ZNPVTX, FONAXH VXS UDGI UUYEWXH IHC RGBHJV
ONTVIWLAWTL TY OYKC WT Q'HXVGXT. TQ I GCMTSG CWGMDZW VG QKJNW
NGH IPLHC SJX A'TQ DQJKCJ HD ETEJN GOU REPALOTH. ITSGKPI EP
UHBKDWT IHC GMTBJQC, KA WTALOPI WXKISEXET IH DTDNKJU EPT VWFLCG
ABQWH KRGXH ILH JTNGJV. MGGMPNQC GINSNDXVH IGJIOTTGI YUKXPBAQHB
GC ZGTXZG STCX OOU HTAQHC FJ WTZASGBX TYDQG, DN A'TQ ZGJM EFUVGG
T KTLH DPLHJ. G'KWIKTX UOUIXCY VOWAL, PAHM NTNGX HMQJMTZUC, GI
GT QHFGCM EFV VC IXIJ SOPSTCY GOU WXJWHC. NT LDNU, VG EXGXRXPTE
UFLD NT MDZU NGH MPGOOU EHJW UKREXAJU AWT EP KHBOTMJWH KREKDHKO
GI JJJ OOU ABKWHC FDBKJQD GIKT WHXFJL."""
    cle2 = vigenere_casser(texte2, 7)
    print(f"Challenge 2 — Clé trouvée (L=7) : {cle2}")
    dechiffre2 = vigenere_dechiffrer(texte2, cle2)
    print(f"Début du texte déchiffré : {dechiffre2[:120]}\n")

    texte3 = """HY GVI PECJEY UV PLWHCOI JRIQJ J'BVLEB GP QYCFA IG PCGGJ. YB
OWRCE, VYIG AQN JFHSGJR WRCZB GP NLVJDRG PPUEJCXTALNV GEBU ZS
LZMNDG. HCM GVPEGQPM IVAQTALN RL CLTP YPVT YBWNQ WRZFPGO BY
JREAKJCM VK IBPZCHK CRRT LMCJJBK FEPYTKRJGJR MLI YB SQYC.
C'RCOGO-KCUZ, YB XALN JV YBXA CN CVF SCCSYJ URSKALHVEG MNQQ
ZFIGBU. HCM WRZFNHCM J'ZAPVWJFVEG PWN JU GCNDG, HCM VESXPPQ
WFEFQTQGMVEG AGO ABRKRXWT BY JROIG AR FVJ CIWO AILINDGQV MV
SNFIJCHK DNIINC F'VRH CTWGWYV. YB UKGL, CV FLNAGF UVFZGJB
FVEGBOALN UVEOKAPY CVF OQYFYIJ RQ NA ACVC QBXECHK FEXPCC, JLZF
SKKJYK. CRP EWDYJ UH YQNB XV DRO UA PYDGYFUOCHK, FA ZQIKUEUR RP
PFY R CN JGJRBV VG LP NCARIQB NAQ FLDVBTAQ XVJ OXVAYOO HHF
RWPNVEG MQQP FR EHFV. HC ZFFGYCHJ ITTHMG QLY GCNZG EKGVEFB FWLM
CR IFG ZS KLREQKAP. WYRDRG OMCI, URP SQC FR TUXNASL UZZFPQC, FVJ
WBWJCM JV EBVNMOMVAQ UQP FV KROTWGH MRTRG ZCLIZROG H'CWFCR. LP
PPUTV YBU XSNJ RIBE ZCOO GVBTNCM, FE SLTIC FVJ RNWENYJ VA
NWAJKLVF PGYMHUVF BV HY JRIGFG YMGDVAZG. HCM GCHP CCCM AFHBPP
JYJ REYKPPYJ VG ZQIKYEKRKV YFUHLR XEPGIE RIBE LYMJZBK. NAQ DFLEP
FA ELREQ JCPAB, CVF OWAQ MV MVAGJR. NFLG IG IMHUV FB TASHZK
QBXWLN CVF BENYHJ URP EWDYJ FH ZJAX OE MBFUEL KLZ CLUOCXV LAB
INYHUV GBNATCJZBK. CLPYJ LAB XEANFZEB, NAQ ECRKLPO PYJFAKGJR
DLJDRG PYLU UNKU HY HLZG. XRNCM LER AGBYCKV, BK TADUZK YB OWRWY
GRKFWLN UVF EGQPYJ, VA ZJAPWYRAQ NA HILVHO TAQJFEFXDHC YK VA
FOWECERAQ EA OOZ RHOCER JL JR MCOQYI. CR QTWGH UV ARKP OOZKGB NW
EUIV HK RAS UMRAQ XELAK-URRZ DCOIVF. IGO TIPRTBWNQ M'ZEFQCHJYEK
QXPO JYJ TBJRWPNZDRKVO, PUEXRKV HCOIJ IXNEQYJ VG PQNRYEK HK
NETLV FH AG MSIZ DNKIAP. JVEQXPP JYJ GEBOECLVJ UBWNCM, FE
QFUYSNV RIBE OCM MFVPKJQ, IE IRDCNBY CVF IWIGYIVF AGO TCCCRP SQG
XVWVIGJR XVIEFGNC FR WRKGPPY. GLVP NA AUCDR P'KJQNRCYB. QJ
L'YEKRKF LJOJ HHB NA ZLLZG OGCSFZVE AGO PILVF PWN JYJ INFNO. YO
GVGFV IYNZE, YB RWWMRXR X EDYHXV : YBU LJUZERP QJR FRZFPG HY
JCRPB CQV WFCYFPAQ, YK C'NFT OCGSCR MNQQ ZIRVP. NAQ JRJFXIAPM JV
EBXAGFCVAQ NALNVDRKV, AABRETBPP SH JFHOKNC ZRKVDWA CN JV
COGLYLVEG MQQP F'RIEFXAC. VVRHZQQN JIVSBTALN TV ILAWEY CVAQ C
H'YPZFA, MCNAY HL'VI FKLHV MEXKICHK CR PGJRCDVAQ FA NUIKVO NKGH.
CV QBUAPN E'VFQ RWQ PZUR, ZQJRLRZEBOALN R TR NWA NYEJRKV YCOO
HHF PA J'IEK WXOWGM KINSGNQY. CR ARKP, JU KVZMGNYNLIR ZJQRY
SIHQCHCGVEG BV HC WZVY PG YMOMIR A'GPMCCVF NWA J'IE ER SQER
DRDNFU AL PZCYB. NAQ XLERP EDYHXVAQ FA DIIDR XXAA FV MRKV, OG
VZVA NWA JY GRLPCCC H'VJG GCIYCJ KBRV W DUZK YB OAKY U'LAB
UAKUZER X N'WSNIV. YBU WLWZVAP UWTUZVAQ UA EOZURO INYWV RHU
GPMCCVF BV W JU UZEBEPGIE UH PCXJY. ZCF ZQJLUZJFXKALN TYNNWA
NOZKF, ZJWOOV FNPKO CN TYNNWA NUJJNDG ALNIV YBU IMHKRTKGO BY
GZROTA. YOAFHOF'DSC VEPLTA, JYJ MBVCCCOIJ COWZCHKJ CXTPCHK RIBE
XCULTBRR Z'CUL, GEBXECHEVAQ SQCFHL'HK FA JYLI VQKJCLRZEB GP
CPZKRKV ZC LFLYBT LCHURAQ NAQ BVLEBU HCM GCHP EDYOUVF AG HY
DFLEKGA."""

    print("Bonus — Recherche longueur de clé (L=2 à 10) :")
    for L in range(2, 11):
        cle_b = vigenere_casser(texte3, L)
        debut = vigenere_dechiffrer(texte3, cle_b)[:80]
        print(f"  L={L} clé={cle_b} → {debut}")


def challenge_tp3():
    print("=== Challenge TP3 · Groupe 5 ===")
    msg1 = [3965, 2048, 1915, 15261, 11336, 735, 11336, 16941]
    print("Flag RSA :", rsa_dechiffrer_mot(msg1, 3131, 17513))

    msg2 = [5350, 19660, 1092, 25083, 2304, 27803, 27803, 9221]
    p, q, phi, d = rsa_casser(28757, 19)
    print(f"Casse RSA : p={p} q={q} phi={phi} d={d}")
    print("Flag casse RSA :", rsa_dechiffrer_mot(msg2, d, 28757))

    h = "12d12629354fafa81eb603e60f05d4660a6f113b9dafbd2dd219d39877ed9b17"
    print("Bonus mot de passe :", casser_mot_de_passe(h))


if __name__ == "__main__":
    tests_vigenere()
    tests()
    challenge()
    challenge_tp2()
    tests_tp3()
    challenge_tp3()
