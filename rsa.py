# -*- coding: utf-8 -*-
"""
CryptoBox - TP3 Partie A : RSA jouet (code a la main, sans pow(m, e, n))
Convention : A = 0, B = 1 ... Z = 25, chaque lettre est chiffree seule.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def e_valide(e, phi):
    """Aucun nombre de 2 a e ne doit diviser a la fois e et phi."""
    for diviseur in range(2, e + 1):
        if e % diviseur == 0 and phi % diviseur == 0:
            return False
    return True


def trouver_d(e, phi):
    """On essaie d = 1, 2, 3... jusqu'a ce que (e * d) mod phi = 1."""
    d = 1
    while (e * d) % phi != 1:
        d += 1
    return d


def fabriquer_cles(p, q, e):
    """Renvoie (n, phi, d) a partir de p, q et e."""
    n = p * q
    phi = (p - 1) * (q - 1)
    if n <= 25:
        raise ValueError("Il faut n > 25 (ici n = %d)" % n)
    if not e_valide(e, phi):
        raise ValueError("e = %d n'est pas valide : e et phi = %d ont un diviseur commun" % (e, phi))
    d = trouver_d(e, phi)
    return n, phi, d


def puissance_mod(m, e, n):
    """r = 1, puis on repete e fois : r = (r * m) mod n."""
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def chiffrer_nombre(m, e, n):
    return puissance_mod(m, e, n)


def dechiffrer_nombre(c, d, n):
    return puissance_mod(c, d, n)


# ---------------- mots ----------------

def chiffrer_mot(mot, e, n):
    """Chaque lettre devient un nombre (A=0...Z=25), puis est chiffree seule."""
    nombres = []
    for lettre in mot.upper():
        if lettre in ALPHABET:
            nombres.append(chiffrer_nombre(ALPHABET.index(lettre), e, n))
    return nombres


def dechiffrer_mot(nombres, d, n):
    mot = ""
    for c in nombres:
        m = dechiffrer_nombre(c, d, n)
        if m > 25:
            raise ValueError("Le nombre %d donne %d, qui n'est pas une lettre : mauvaise cle ?" % (c, m))
        mot += ALPHABET[m]
    return mot


def lire_nombres(texte):
    """'1 2 27' ou '1, 2, 27' -> [1, 2, 27]"""
    return [int(x) for x in texte.replace(",", " ").split()]


# ---------------- casser RSA ----------------

def factoriser(n):
    """On essaie les diviseurs de n : 2, 3, 4... Le premier trouve donne p, et q = n / p."""
    p = 2
    while p * p <= n:
        if n % p == 0:
            return p, n // p
        p += 1
    raise ValueError("n = %d n'a pas de diviseur : impossible de le casser ainsi" % n)


def casser(n, e):
    """A partir de la cle publique (n, e) : trouve p, q, phi et d."""
    p, q = factoriser(n)
    phi = (p - 1) * (q - 1)
    d = trouver_d(e, phi)
    return p, q, phi, d


# tests du sujet : python rsa.py
if __name__ == "__main__":
    print(fabriquer_cles(5, 11, 3), "(attendu n=55, phi=40, d=27)")
    print(chiffrer_nombre(9, 3, 55), "(attendu 14)")
    print(dechiffrer_nombre(14, 27, 55), "(attendu 9)")
    print(chiffrer_mot("BSD", 3, 55), "(attendu [1, 2, 27])")
    print(fabriquer_cles(61, 53, 17), "(attendu n=3233, d=2753)")
    print(chiffrer_nombre(65, 17, 3233), "(attendu 2790)")
