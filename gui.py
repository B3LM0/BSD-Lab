# -*- coding: utf-8 -*-
"""
CryptoBox - interface graphique (TP1 + TP2)
On utilise customtkinter (pip install customtkinter), une version plus jolie de tkinter.
Lancement : python gui.py
"""

import customtkinter as ctk
from tkinter import filedialog

from classiques import (cesar_chiffrer, cesar_dechiffrer, cesar_force_brute,
                        substitution_chiffrer, substitution_dechiffrer,
                        transposition_chiffrer, transposition_dechiffrer, defi_force_brute)
from vigenere import chiffrer, dechiffrer
from casseur import garder_lettres, decouper_colonnes, lettre_plus_frequente, trouver_cle, casser_sans_longueur

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

POLICE_TEXTE = ("Consolas", 14)


# ---------------- petites fonctions utiles ----------------

def lire(zone):
    return zone.get("1.0", "end").strip()


def ecrire(zone, texte):
    zone.delete("1.0", "end")
    zone.insert("1.0", texte)


def ouvrir_fichier(zone):
    chemin = filedialog.askopenfilename(filetypes=[("Fichiers texte", "*.txt")])
    if chemin:
        with open(chemin, encoding="utf-8") as f:
            ecrire(zone, f.read())


def creer_onglet(onglet, nom_cle):
    """Cree la structure commune : zone d'entree, champ cle, ligne de boutons, zone de sortie."""
    onglet.grid_columnconfigure(0, weight=1)
    onglet.grid_rowconfigure(1, weight=1)
    onglet.grid_rowconfigure(4, weight=1)

    ctk.CTkLabel(onglet, text="Texte :").grid(row=0, column=0, sticky="w", padx=10)
    entree = ctk.CTkTextbox(onglet, font=POLICE_TEXTE)
    entree.grid(row=1, column=0, sticky="nsew", padx=10)

    ligne = ctk.CTkFrame(onglet, fg_color="transparent")
    ligne.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
    ctk.CTkLabel(ligne, text=nom_cle).pack(side="left", padx=(0, 5))
    cle = ctk.CTkEntry(ligne, width=300, font=POLICE_TEXTE)
    cle.pack(side="left", padx=(0, 15))

    ctk.CTkLabel(onglet, text="Résultat :").grid(row=3, column=0, sticky="w", padx=10)
    sortie = ctk.CTkTextbox(onglet, font=POLICE_TEXTE)
    sortie.grid(row=4, column=0, sticky="nsew", padx=10, pady=(0, 10))

    return entree, cle, ligne, sortie


def executer(fonction, entree, cle, sortie, type_cle=str):
    """Lance fonction(texte, cle) et affiche le resultat (ou l'erreur)."""
    try:
        ecrire(sortie, fonction(lire(entree), type_cle(cle.get())))
    except ValueError as erreur:
        ecrire(sortie, "Erreur : " + str(erreur))


# ---------------- les onglets ----------------

def onglet_cesar(onglet):
    entree, cle, ligne, sortie = creer_onglet(onglet, "Clé k :")
    cle.configure(width=60)

    def force_brute():
        lignes = []
        for k, texte in cesar_force_brute(lire(entree)):
            lignes.append("k = %2d   %s" % (k, texte))
        ecrire(sortie, "\n".join(lignes))

    ctk.CTkButton(ligne, text="Chiffrer", width=100,
                  command=lambda: executer(cesar_chiffrer, entree, cle, sortie, int)).pack(side="left", padx=5)
    ctk.CTkButton(ligne, text="Déchiffrer", width=100,
                  command=lambda: executer(cesar_dechiffrer, entree, cle, sortie, int)).pack(side="left", padx=5)
    ctk.CTkButton(ligne, text="Force brute (25 clés)", command=force_brute).pack(side="left", padx=5)


def onglet_simple(onglet, nom_cle, f_chiffrer, f_dechiffrer):
    """Onglet avec juste Chiffrer / Dechiffrer (substitution, transposition, vigenere)."""
    entree, cle, ligne, sortie = creer_onglet(onglet, nom_cle)
    ctk.CTkButton(ligne, text="Chiffrer", width=100,
                  command=lambda: executer(f_chiffrer, entree, cle, sortie)).pack(side="left", padx=5)
    ctk.CTkButton(ligne, text="Déchiffrer", width=100,
                  command=lambda: executer(f_dechiffrer, entree, cle, sortie)).pack(side="left", padx=5)
    ctk.CTkButton(ligne, text="Ouvrir un fichier", width=130, fg_color="gray30",
                  command=lambda: ouvrir_fichier(entree)).pack(side="right", padx=5)


def onglet_defi(onglet):
    onglet.grid_columnconfigure(1, weight=1)
    onglet.grid_rowconfigure(5, weight=1)

    champs = [("Message intercepté :", "DRSRLWCTAK"),
              ("Clé de substitution :", "GKYTCUREJBOIDPSWVZQLFAXHNM"),
              ("Mot-clé transposition :", "PRUNE")]
    entrees = []
    for i, (texte, valeur) in enumerate(champs):
        ctk.CTkLabel(onglet, text=texte).grid(row=i, column=0, sticky="w", padx=10, pady=5)
        e = ctk.CTkEntry(onglet, width=350, font=POLICE_TEXTE)
        e.insert(0, valeur)
        e.grid(row=i, column=1, sticky="w", padx=10, pady=5)
        entrees.append(e)

    ctk.CTkLabel(onglet, text="Ordre de chiffrement (binôme 27) : Substitution → Transposition → César.\n"
                              "On retire donc César, puis Transposition, puis Substitution.",
                 justify="left").grid(row=3, column=0, columnspan=2, sticky="w", padx=10, pady=5)

    sortie = ctk.CTkTextbox(onglet, font=POLICE_TEXTE)
    sortie.grid(row=5, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)

    def lancer():
        message, cle_sub, mot_cle = [e.get() for e in entrees]
        try:
            resultats = defi_force_brute(message, cle_sub, mot_cle)
        except ValueError as erreur:
            ecrire(sortie, "Erreur : " + str(erreur))
            return
        lignes = ["Cherchez la ligne qui contient des mots (les 8 premières lettres = le flag) :", ""]
        for k, texte in resultats:
            lignes.append("k = %2d   %s" % (k, texte))
        ecrire(sortie, "\n".join(lignes))

    ctk.CTkButton(onglet, text="Force brute sur les 25 clés César",
                  command=lancer).grid(row=4, column=0, columnspan=2, sticky="w", padx=10)


def onglet_casseur(onglet):
    onglet.grid_columnconfigure(0, weight=1)
    onglet.grid_rowconfigure(1, weight=1)
    onglet.grid_rowconfigure(4, weight=1)

    ctk.CTkLabel(onglet, text="Texte chiffré :").grid(row=0, column=0, sticky="w", padx=10)
    entree = ctk.CTkTextbox(onglet, font=POLICE_TEXTE)
    entree.grid(row=1, column=0, sticky="nsew", padx=10)

    ligne = ctk.CTkFrame(onglet, fg_color="transparent")
    ligne.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
    ctk.CTkLabel(ligne, text="Longueur L :").pack(side="left", padx=(0, 5))
    champ_L = ctk.CTkEntry(ligne, width=50, font=POLICE_TEXTE)
    champ_L.pack(side="left", padx=(0, 15))

    ctk.CTkLabel(onglet, text="Résultat :").grid(row=3, column=0, sticky="w", padx=10)
    sortie = ctk.CTkTextbox(onglet, font=POLICE_TEXTE)
    sortie.grid(row=4, column=0, sticky="nsew", padx=10, pady=(0, 10))

    def casser_L_connue():
        texte = lire(entree)
        try:
            L = int(champ_L.get())
        except ValueError:
            ecrire(sortie, "Erreur : entrez la longueur L (un nombre)")
            return
        lignes = []
        colonnes = decouper_colonnes(garder_lettres(texte), L)
        for j in range(L):
            lettre = lettre_plus_frequente(colonnes[j])
            lettre_cle = chr((ord(lettre) - ord("E")) % 26 + ord("A"))
            lignes.append("Colonne %d : plus fréquente = %s  ->  %s - E = %s"
                          % (j + 1, lettre, lettre, lettre_cle))
        cle = trouver_cle(texte, L)
        lignes += ["", "Clé trouvée : " + cle + "   ->   BSD{" + cle + "}", "", dechiffrer(texte, cle)]
        ecrire(sortie, "\n".join(lignes))

    def casser_L_inconnue():
        texte = lire(entree)
        essais, L, cle = casser_sans_longueur(texte)
        lignes = ["L    clé           mots courants (LE, LA, DE, ET...)"]
        for l, c, nb in essais:
            lignes.append("%-4d %-13s %d" % (l, c, nb))
        lignes += ["", "Plus petite L lisible : %d   Clé : %s   ->   BSD{%s}" % (L, cle, cle), "",
                   dechiffrer(texte, cle)]
        ecrire(sortie, "\n".join(lignes))

    ctk.CTkButton(ligne, text="Casser (L connue)", command=casser_L_connue).pack(side="left", padx=5)
    ctk.CTkButton(ligne, text="Trouver L (2 à 10)", command=casser_L_inconnue).pack(side="left", padx=5)
    ctk.CTkButton(ligne, text="Ouvrir un fichier", width=130, fg_color="gray30",
                  command=lambda: ouvrir_fichier(entree)).pack(side="right", padx=5)


# ---------------- fenetre principale ----------------

fenetre = ctk.CTk()
fenetre.title("CryptoBox")
fenetre.geometry("950x600")

ctk.CTkLabel(fenetre, text="CryptoBox", font=("Segoe UI", 26, "bold")).pack(pady=(15, 0))
ctk.CTkLabel(fenetre, text="TP1 : César, Substitution, Transposition   |   TP2 : Vigenère",
             text_color="gray").pack()

onglets = ctk.CTkTabview(fenetre)
onglets.pack(fill="both", expand=True, padx=15, pady=15)

onglet_cesar(onglets.add("César"))
onglet_simple(onglets.add("Substitution"), "Clé (26 lettres) :", substitution_chiffrer, substitution_dechiffrer)
onglet_simple(onglets.add("Transposition"), "Mot-clé :", transposition_chiffrer, transposition_dechiffrer)
onglet_defi(onglets.add("Défi 3 couches"))
onglet_simple(onglets.add("Vigenère"), "Clé :", chiffrer, dechiffrer)
onglet_casseur(onglets.add("Casseur Vigenère"))

fenetre.mainloop()
