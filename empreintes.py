# -*- coding: utf-8 -*-
"""
CryptoBox - TP3 Partie B : empreintes SHA-256 (bibliotheque standard hashlib)
"""

import hashlib
import itertools

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def sha256_texte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_octets(donnees):
    return hashlib.sha256(donnees).hexdigest()


def sha256_fichier(chemin):
    """On lit le fichier par morceaux pour ne pas tout charger en memoire."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        morceau = f.read(65536)
        while morceau:
            h.update(morceau)
            morceau = f.read(65536)
    return h.hexdigest()


def comparer_fichiers(chemin1, chemin2):
    """Meme empreinte = fichiers identiques."""
    return sha256_fichier(chemin1) == sha256_fichier(chemin2)


def trouver_mot_de_passe(empreinte, longueur=4):
    """Essaie AAAA, AAAB, ... ZZZZ et renvoie le mot qui a la meme empreinte (ou None)."""
    empreinte = empreinte.strip().lower()
    for lettres in itertools.product(ALPHABET, repeat=longueur):
        mot = "".join(lettres)
        if sha256_texte(mot) == empreinte:
            return mot
    return None


# tests du sujet : python empreintes.py
