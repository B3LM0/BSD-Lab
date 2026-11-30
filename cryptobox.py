# -*- coding: utf-8 -*-
"""
CryptoBox - menu en mode console (TP1 + TP2)
Lancement : python cryptobox.py      (interface graphique : python gui.py)
"""

from classiques import (cesar_chiffrer, cesar_dechiffrer, cesar_force_brute,
                        substitution_chiffrer, substitution_dechiffrer,
                        transposition_chiffrer, transposition_dechiffrer, defi_force_brute)
from vigenere import chiffrer, dechiffrer
from casseur import trouver_cle, casser_sans_longueur


def lire_texte():
    """Lit le texte dans un fichier ou au clavier."""
    chemin = input("Fichier (laisser vide pour taper le texte) : ").strip()
    if chemin:
        with open(chemin, encoding="utf-8") as f:
            return f.read()
    return input("Texte : ")


while True:
    print()
    print("===== CryptoBox =====")
    print("1. Cesar")
    print("2. Substitution")
    print("3. Transposition")
    print("4. Defi 3 couches (binome 27)")
    print("5. Vigenere")
    print("6. Casser Vigenere (L connue)")
    print("7. Casser Vigenere (L inconnue)")
    print("0. Quitter")
    choix = input("Choix : ")

    try:
        if choix == "0":
            break

        elif choix == "1":
            texte = lire_texte()
            action = input("(c)hiffrer, (d)echiffrer ou (f)orce brute ? ")
            if action == "f":
                for k, clair in cesar_force_brute(texte):
                    print("k =", k, clair)
            else:
                k = int(input("Cle k : "))
                print(cesar_chiffrer(texte, k) if action == "c" else cesar_dechiffrer(texte, k))

        elif choix in ("2", "3", "5"):
            fonctions = {"2": (substitution_chiffrer, substitution_dechiffrer),
                         "3": (transposition_chiffrer, transposition_dechiffrer),
                         "5": (chiffrer, dechiffrer)}
            f_chiffrer, f_dechiffrer = fonctions[choix]
            texte = lire_texte()
            cle = input("Cle : ")
            action = input("(c)hiffrer ou (d)echiffrer ? ")
            print(f_chiffrer(texte, cle) if action == "c" else f_dechiffrer(texte, cle))

        elif choix == "4":
            for k, clair in defi_force_brute("DRSRLWCTAK", "GKYTCUREJBOIDPSWVZQLFAXHNM", "PRUNE"):
                print("k =", k, clair)
            print("-> la ligne lisible donne le flag (8 premieres lettres)")

        elif choix == "6":
            texte = lire_texte()
            L = int(input("Longueur L : "))
            cle = trouver_cle(texte, L)
            print("Cle :", cle, "-> BSD{" + cle + "}")
            print(dechiffrer(texte, cle))

        elif choix == "7":
            texte = lire_texte()
            essais, L, cle = casser_sans_longueur(texte)
            for l, c, nb in essais:
                print("L =", l, "cle =", c, "mots courants =", nb)
            print("Bonne longueur :", L, "Cle :", cle, "-> BSD{" + cle + "}")
            print(dechiffrer(texte, cle))

    except ValueError as erreur:
        print("Erreur :", erreur)
