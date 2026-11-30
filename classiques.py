# -*- coding: utf-8 -*-
"""
CryptoBox - TP1 : Cesar, Substitution, Transposition par colonnes
Convention : lettres majuscules A..Z uniquement (sans espaces ni accents).
"""

from vigenere import normaliser, est_lettre

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def nettoyer(texte):
    """Majuscules, sans accents, et on ne garde que les lettres A..Z."""
    resultat = ""
    for c in normaliser(texte):
        if est_lettre(c):
            resultat += c
    return resultat


# ---------------- Cesar ----------------

def cesar_chiffrer(texte, k):
    """C = (M + k) mod 26"""
    resultat = ""
    for c in nettoyer(texte):
        m = ord(c) - ord("A")
        resultat += chr((m + k) % 26 + ord("A"))
    return resultat


def cesar_dechiffrer(texte, k):
    """M = (C - k) mod 26 : c'est chiffrer avec -k"""
    return cesar_chiffrer(texte, -k)


def cesar_force_brute(texte):
    """On essaie les 25 cles. C'est a nous de lire la ligne qui a du sens."""
    resultats = []
    for k in range(1, 26):
        resultats.append((k, cesar_dechiffrer(texte, k)))
    return resultats


# ---------------- Substitution ----------------

def substitution_chiffrer(texte, cle):
    """A devient la 1re lettre de la cle, B la 2e, etc."""
    cle = nettoyer(cle)
    if len(cle) != 26:
        raise ValueError("La cle doit avoir 26 lettres")
    resultat = ""
    for c in nettoyer(texte):
        resultat += cle[ALPHABET.index(c)]
    return resultat


def substitution_dechiffrer(texte, cle):
    """On cherche la lettre dans la cle : sa position donne la lettre claire."""
    cle = nettoyer(cle)
    if len(cle) != 26:
        raise ValueError("La cle doit avoir 26 lettres")
    resultat = ""
    for c in nettoyer(texte):
        resultat += ALPHABET[cle.index(c)]
    return resultat


# ---------------- Transposition par colonnes ----------------

def ordre_colonnes(mot_cle):
    """
    Renvoie les numeros de colonnes dans l'ordre alphabetique du mot-cle.
    ex : PORTE -> E(4) O(1) P(0) R(2) T(3) -> [4, 1, 0, 2, 3]
    (si une lettre est en double, la colonne de gauche passe en premier)
    """
    paires = []
    for i in range(len(mot_cle)):
        paires.append((mot_cle[i], i))
    paires.sort()
    return [i for lettre, i in paires]


def transposition_chiffrer(texte, mot_cle):
    texte = nettoyer(texte)
    mot_cle = nettoyer(mot_cle)
    n = len(mot_cle)
    while len(texte) % n != 0:      # on complete la derniere ligne avec des X
        texte += "X"
    nb_lignes = len(texte) // n

    resultat = ""
    for col in ordre_colonnes(mot_cle):
        for ligne in range(nb_lignes):          # on lit la colonne de haut en bas
            resultat += texte[ligne * n + col]
    return resultat


def transposition_dechiffrer(texte, mot_cle):
    texte = nettoyer(texte)
    mot_cle = nettoyer(mot_cle)
    n = len(mot_cle)
    nb_lignes = len(texte) // n

    # on remet les lettres dans la grille, colonne par colonne
    grille = [[""] * n for _ in range(nb_lignes)]
    pos = 0
    for col in ordre_colonnes(mot_cle):
        for ligne in range(nb_lignes):
            grille[ligne][col] = texte[pos]
            pos += 1

    # puis on relit la grille ligne par ligne
    resultat = ""
    for ligne in grille:
        resultat += "".join(ligne)
    return resultat


# ---------------- Defi : message a trois couches ----------------
# Notre binome (27) : chiffre avec 1) Substitution 2) Transposition 3) Cesar
# Donc on retire : d'abord Cesar, puis Transposition, puis Substitution.

def defi_dechiffrer(texte, k, cle_sub, mot_cle):
    etape1 = cesar_dechiffrer(texte, k)
    etape2 = transposition_dechiffrer(etape1, mot_cle)
    etape3 = substitution_dechiffrer(etape2, cle_sub)
    return etape3


def defi_force_brute(texte, cle_sub, mot_cle):
    """On teste les 25 cles Cesar en retirant aussi les 2 autres couches."""
    resultats = []
    for k in range(1, 26):
        resultats.append((k, defi_dechiffrer(texte, k, cle_sub, mot_cle)))
    return resultats


# tests du sujet : python classiques.py
if __name__ == "__main__":
    print(cesar_chiffrer("BONJOUR", 3), "(attendu ERQMRXU)")
    print(substitution_chiffrer("ATTAQUE", "QWERTYUIOPASDFGHJKLZXCVBNM"), "(attendu QZZQJXT)")
    print(transposition_chiffrer("RENDEZVOUSAMIDI", "PORTE"), "(attendu ESIEVMRZANOIDUD)")
    print(transposition_dechiffrer("ESIEVMRZANOIDUD", "PORTE"), "(attendu RENDEZVOUSAMIDI)")
    print()
    print("Defi (binome 27) :")
    for k, texte in defi_force_brute("DRSRLWCTAK", "GKYTCUREJBOIDPSWVZQLFAXHNM", "PRUNE"):
        print("k =", k, texte)
