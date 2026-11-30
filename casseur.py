# -*- coding: utf-8 -*-
"""
CryptoBox - TP2 Partie B : casseur de Vigenere
Idee : en francais, la lettre la plus frequente est E.
"""

from vigenere import normaliser, est_lettre, dechiffrer


def garder_lettres(texte):
    """Etape 1 : on ne garde que les lettres."""
    texte = normaliser(texte)
    lettres = ""
    for c in texte:
        if est_lettre(c):
            lettres += c
    return lettres


def decouper_colonnes(lettres, L):
    """Etape 2 : colonne j = lettres j, j+L, j+2L, ..."""
    colonnes = []
    for j in range(L):
        colonnes.append(lettres[j::L])  # on prend une lettre toutes les L lettres
    return colonnes


def lettre_plus_frequente(colonne):
    """Etape 3 : on compte chaque lettre et on garde la plus frequente."""
    compte = [0] * 26
    for c in colonne:
        compte[ord(c) - ord("A")] += 1
    meilleur = 0
    for i in range(26):
        if compte[i] > compte[meilleur]:
            meilleur = i
    return chr(meilleur + ord("A"))


def trouver_cle(texte_chiffre, L):
    """Etapes 1 a 4 : retrouve la cle de longueur L."""
    lettres = garder_lettres(texte_chiffre)
    cle = ""
    for colonne in decouper_colonnes(lettres, L):
        lettre = lettre_plus_frequente(colonne)
        decalage = (ord(lettre) - ord("E")) % 26   # % 26 = "si negatif, on ajoute 26"
        cle += chr(decalage + ord("A"))
    return cle


# ---------------- Bonus : longueur inconnue ----------------

MOTS_COURANTS = ["LE", "LA", "LES", "DE", "DES", "DU", "ET", "UN", "UNE", "EN", "IL", "ON", "QUI", "QUE"]


def compter_mots_courants(texte):
    """Compte les petits mots francais tres frequents : beaucoup = texte lisible."""
    total = 0
    for mot in normaliser(texte).split():
        mot = mot.strip(".,;:!?'\"()-")
        if mot in MOTS_COURANTS:
            total += 1
    return total


def casser_sans_longueur(texte_chiffre, L_min=2, L_max=10):
    """
    On essaie L = 2 a 10. Pour chaque L on casse, on dechiffre, et on compte les mots courants.
    La bonne longueur est la plus petite qui donne un texte lisible :
    on prend la plus petite L qui a au moins la moitie des mots courants du meilleur essai
    (les multiples de la bonne longueur marchent aussi, d'ou "la plus petite").
    Renvoie (liste des essais, bonne longueur, bonne cle).
    """
    essais = []
    for L in range(L_min, L_max + 1):
        cle = trouver_cle(texte_chiffre, L)
        nb_mots = compter_mots_courants(dechiffrer(texte_chiffre, cle))
        essais.append((L, cle, nb_mots))

    maximum = 0
    for L, cle, nb_mots in essais:
        if nb_mots > maximum:
            maximum = nb_mots

    for L, cle, nb_mots in essais:
        if nb_mots >= maximum / 2:
            return essais, L, cle
