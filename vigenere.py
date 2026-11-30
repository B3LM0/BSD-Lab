# -*- coding: utf-8 -*-
"""
CryptoBox - TP2 Partie A : Vigenere
Conventions : majuscules sans accents, la ponctuation est recopiee,
et la cle n'avance que sur les lettres.
"""

ACCENTS = {"À": "A", "Â": "A", "Ä": "A", "Ç": "C", "É": "E", "È": "E", "Ê": "E", "Ë": "E",
           "Î": "I", "Ï": "I", "Ô": "O", "Ö": "O", "Ù": "U", "Û": "U", "Ü": "U", "Ÿ": "Y",
           "Œ": "OE", "Æ": "AE"}


def normaliser(texte):
    """Met en majuscules et enleve les accents."""
    resultat = ""
    for c in texte.upper():
        if c in ACCENTS:
            resultat += ACCENTS[c]
        else:
            resultat += c
    return resultat


def est_lettre(c):
    return "A" <= c <= "Z"


def vigenere(texte, cle, sens):
    """sens = +1 pour chiffrer, -1 pour dechiffrer"""
    texte = normaliser(texte)
    cle = normaliser(cle)
    if cle == "":
        raise ValueError("La cle est vide")

    resultat = ""
    i = 0  # position dans la cle
    for c in texte:
        if est_lettre(c):
            x = ord(c) - ord("A")
            k = ord(cle[i % len(cle)]) - ord("A")
            resultat += chr((x + sens * k) % 26 + ord("A"))
            i += 1  # la cle n'avance que sur les lettres
        else:
            resultat += c  # espace, chiffre, ponctuation : recopie
    return resultat


def chiffrer(texte, cle):
    return vigenere(texte, cle, 1)


def dechiffrer(texte, cle):
    return vigenere(texte, cle, -1)


# tests du sujet : python vigenere.py
if __name__ == "__main__":
    print(chiffrer("ATTAQUE A L'AUBE", "CLE"), "(attendu CEXCBYG L P'CFFG)")
    print(chiffrer("LA CLE, 14H", "TP"), "(attendu EP VAX, 14W)")
    print(dechiffrer("PWGNDFQK", "AFNDQBUWX"), "(flag etape 1)")
