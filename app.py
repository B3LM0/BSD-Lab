# -*- coding: utf-8 -*-
"""
CryptoBox - interface web (Streamlit)
Lancement : streamlit run app.py
"""

import os
import random

import altair as alt
import pandas as pd
import streamlit as st

from classiques import (ALPHABET, nettoyer, ordre_colonnes, cesar_chiffrer, cesar_dechiffrer,
                        cesar_force_brute, substitution_chiffrer, substitution_dechiffrer,
                        transposition_chiffrer, transposition_dechiffrer)
from vigenere import chiffrer, dechiffrer
from casseur import garder_lettres, decouper_colonnes, lettre_plus_frequente, trouver_cle, casser_sans_longueur
from rsa import fabriquer_cles, puissance_mod, chiffrer_mot, dechiffrer_mot, lire_nombres, casser
from empreintes import sha256_texte, sha256_octets, trouver_mot_de_passe
import style

st.set_page_config(page_title="CryptoBox", page_icon="🔐", layout="wide")
style.injecter_css()

DOSSIER_TEXTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textes")


# ---------------- petites fonctions utiles ----------------

def remplir(**valeurs):
    """Callback des boutons 'Exemple' : met des valeurs dans les champs."""
    for cle, valeur in valeurs.items():
        st.session_state[cle] = valeur


def lire_exemple(nom):
    with open(os.path.join(DOSSIER_TEXTES, nom), encoding="utf-8") as f:
        return f.read()


def resultat(texte, nom_fichier="resultat.txt"):
    """Affiche le resultat (avec bouton copier integre) + un bouton de telechargement."""
    st.markdown("**Résultat**")
    st.code(texte if texte else " ", language=None, wrap_lines=True)
    if texte:
        st.download_button("Télécharger", texte, file_name=nom_fichier, icon=":material/download:")


def choix_mode(cle):
    return st.segmented_control("Mode", ["Chiffrer", "Déchiffrer"], default="Chiffrer",
                                required=True, key=cle)


# ---------------- pages ----------------

def page_accueil():
    st.html("""
<div class="cb-hero">
  <span class="cb-badge">Boîte à outils de cryptographie</span>
  <h1>Chiffrer, déchiffrer,<br><span>casser.</span></h1>
  <p>De César à RSA : chiffrements classiques, cryptanalyse par analyse de fréquences,
     RSA et empreintes SHA-256. Chaque étape est expliquée et visualisée.</p>
  <div class="cb-stats">
    <div class="cb-stat"><b>5</b><span>chiffrements</span></div>
    <div class="cb-stat"><b>3</b><span>attaques automatiques</span></div>
    <div class="cb-stat"><b>0</b><span>bibliothèque de crypto</span></div>
  </div>
</div>""")

    outils = [
        (p_cesar, ":material/rotate_right:", "César", "Décalage de l'alphabet, et force brute sur les 25 clés."),
        (p_substitution, ":material/swap_horiz:", "Substitution", "Chaque lettre remplacée selon un alphabet de 26 lettres."),
        (p_transposition, ":material/grid_on:", "Transposition", "Les lettres réordonnées colonne par colonne avec un mot-clé."),
        (p_defi, ":material/layers:", "Message à 3 couches", "Retirer César, substitution et transposition dans le bon ordre."),
        (p_vigenere, ":material/key:", "Vigenère", "César avec une clé de plusieurs lettres."),
        (p_casseur, ":material/lock_open:", "Casseur de Vigenère", "Retrouver la clé d'un texte français, même sans sa longueur."),
        (p_rsa, ":material/vpn_key:", "RSA", "Fabriquer une paire de clés, chiffrer et déchiffrer lettre par lettre."),
        (p_casse_rsa, ":material/heart_broken:", "Casser RSA", "Factoriser n pour retrouver la clé privée à partir de la clé publique."),
        (p_sha, ":material/fingerprint:", "SHA-256", "Empreintes de textes et de fichiers, et recherche d'un mot de passe."),
    ]
    for ligne in range(0, len(outils), 3):
        colonnes = st.columns(3)
        for col, (page, icone, titre, texte) in zip(colonnes, outils[ligne:ligne + 3]):
            with col.container(border=True):
                st.markdown("#### %s %s" % (icone, titre))
                st.caption(texte)
                st.page_link(page, label="Ouvrir", icon=":material/arrow_forward:")
    style.pied()


def page_cesar():
    style.entete("Chiffrement classique", "Chiffre de César",
                 "Chaque lettre est décalée de k positions dans l'alphabet : C = (M + k) mod 26. "
                 "Seules les lettres A à Z sont gardées.")
    onglet1, onglet2 = st.tabs(["Chiffrer / Déchiffrer", "Force brute"])

    with onglet1:
        st.session_state.setdefault("cesar_texte", "")
        st.session_state.setdefault("cesar_k", 3)
        gauche, droite = st.columns([3, 2], gap="large")
        with gauche:
            st.text_area("Texte", key="cesar_texte", height=150, placeholder="Tapez votre message…")
        with droite:
            k = st.slider("Clé k", 0, 25, key="cesar_k")
            mode = choix_mode("cesar_mode")
            st.button("Charger un exemple", icon=":material/lightbulb:", on_click=remplir,
                      kwargs={"cesar_texte": "BONJOUR", "cesar_k": 3})
        st.caption("Correspondance pour k = %d" % k)
        style.bande_alphabet(cesar_chiffrer(ALPHABET, k))
        texte = st.session_state["cesar_texte"]
        resultat(cesar_chiffrer(texte, k) if mode == "Chiffrer" else cesar_dechiffrer(texte, k), "cesar.txt")

    with onglet2:
        texte = st.text_area("Texte chiffré", key="cesar_bf", height=120, placeholder="ex : ERQMRXU")
        if nettoyer(texte):
            df = pd.DataFrame(cesar_force_brute(texte), columns=["k", "Texte déchiffré"])
            st.caption("Les 25 clés possibles : cherchez la ligne qui a du sens.")
            st.dataframe(df, hide_index=True, height=920,
                         column_config={"k": st.column_config.NumberColumn(width="small")})


def page_substitution():
    style.entete("Chiffrement classique", "Substitution",
                 "La clé est un alphabet de 26 lettres : A devient la 1re lettre de la clé, B la 2e, etc.")
    st.session_state.setdefault("sub_texte", "")
    st.session_state.setdefault("sub_cle", "QWERTYUIOPASDFGHJKLZXCVBNM")

    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        st.text_area("Texte", key="sub_texte", height=150, placeholder="Tapez votre message…")
    with droite:
        st.text_input("Clé (26 lettres)", key="sub_cle")
        mode = choix_mode("sub_mode")
        c1, c2 = st.columns(2)
        c1.button("Clé aléatoire", icon=":material/casino:", width="stretch", on_click=remplir,
                  kwargs={"sub_cle": "".join(random.sample(ALPHABET, 26))})
        c2.button("Exemple", icon=":material/lightbulb:", width="stretch", on_click=remplir,
                  kwargs={"sub_texte": "ATTAQUE", "sub_cle": "QWERTYUIOPASDFGHJKLZXCVBNM"})

    cle = nettoyer(st.session_state["sub_cle"])
    if len(cle) != 26 or len(set(cle)) != 26:
        st.warning("La clé doit contenir les 26 lettres, chacune une seule fois (ici %d lettres, %d différentes)."
                   % (len(cle), len(set(cle))), icon=":material/warning:")
        return
    st.caption("Correspondance")
    style.bande_alphabet(cle)
    texte = st.session_state["sub_texte"]
    resultat(substitution_chiffrer(texte, cle) if mode == "Chiffrer" else substitution_dechiffrer(texte, cle),
             "substitution.txt")


def page_transposition():
    style.entete("Chiffrement classique", "Transposition par colonnes",
                 "Le texte est écrit en lignes sous le mot-clé (complété par des X), puis on lit les colonnes "
                 "dans l'ordre alphabétique du mot-clé.")
    st.session_state.setdefault("tra_texte", "")
    st.session_state.setdefault("tra_mot", "PORTE")

    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        st.text_area("Texte", key="tra_texte", height=150, placeholder="Tapez votre message…")
    with droite:
        st.text_input("Mot-clé", key="tra_mot")
        mode = choix_mode("tra_mode")
        st.button("Charger un exemple", icon=":material/lightbulb:", on_click=remplir,
                  kwargs={"tra_texte": "RENDEZVOUSAMIDI", "tra_mot": "PORTE"})

    mot = nettoyer(st.session_state["tra_mot"])
    texte = nettoyer(st.session_state["tra_texte"])
    if not mot:
        st.warning("Entrez un mot-clé.", icon=":material/warning:")
        return
    if mode == "Chiffrer":
        sortie, clair = transposition_chiffrer(texte, mot), texte
    else:
        if len(texte) % len(mot) != 0:
            st.warning("Pour déchiffrer, la longueur du texte doit être un multiple de la longueur du mot-clé.",
                       icon=":material/warning:")
            return
        sortie = transposition_dechiffrer(texte, mot)
        clair = sortie

    if clair and len(clair) <= 120:
        st.caption("Grille (le chiffre sous chaque lettre = ordre de lecture des colonnes)")
        style.grille_transposition(mot, clair, ordre_colonnes(mot))
    resultat(sortie, "transposition.txt")


def page_defi():
    style.entete("Défi", "Message à trois couches",
                 "Un message chiffré avec César (clé inconnue), une substitution et une transposition. "
                 "On retire les couches dans l'ordre inverse et on teste les 25 clés César.")
    couches = ["Substitution", "Transposition", "César"]
    for cle, valeur in [("defi_msg", ""), ("defi_sub", ""), ("defi_mot", ""),
                        ("defi_c1", "Substitution"), ("defi_c2", "Transposition"), ("defi_c3", "César")]:
        st.session_state.setdefault(cle, valeur)

    with st.container(border=True):
        c1, c2, c3 = st.columns([2, 3, 1.5])
        c1.text_input("Message intercepté", key="defi_msg")
        c2.text_input("Clé de substitution", key="defi_sub")
        c3.text_input("Mot-clé", key="defi_mot")
        st.caption("Ordre dans lequel le message a été chiffré")
        o1, o2, o3, o4 = st.columns([1, 1, 1, 1.2], vertical_alignment="bottom")
        ordre = [o1.selectbox("Couche 1", couches, key="defi_c1"),
                 o2.selectbox("Couche 2", couches, key="defi_c2"),
                 o3.selectbox("Couche 3", couches, key="defi_c3")]
        o4.button("Charger un exemple", icon=":material/lightbulb:", width="stretch", on_click=remplir,
                  kwargs={"defi_msg": "DRSRLWCTAK", "defi_sub": "GKYTCUREJBOIDPSWVZQLFAXHNM", "defi_mot": "PRUNE",
                          "defi_c1": "Substitution", "defi_c2": "Transposition", "defi_c3": "César"})

    msg = nettoyer(st.session_state["defi_msg"])
    sub = nettoyer(st.session_state["defi_sub"])
    mot = nettoyer(st.session_state["defi_mot"])
    if not (msg and sub and mot):
        st.info("Remplissez les trois champs, ou chargez l'exemple.", icon=":material/info:")
        return
    if len(set(ordre)) != 3:
        st.warning("Les trois couches doivent être différentes.", icon=":material/warning:")
        return
    if len(sub) != 26 or len(set(sub)) != 26 or len(msg) % len(mot) != 0:
        st.warning("Vérifiez la clé (26 lettres différentes) et que la longueur du message est un multiple "
                   "de celle du mot-clé.", icon=":material/warning:")
        return

    def retirer(couche, texte, k):
        if couche == "César":
            return cesar_dechiffrer(texte, k)
        if couche == "Transposition":
            return transposition_dechiffrer(texte, mot)
        return substitution_dechiffrer(texte, sub)

    def etapes_pour(k):
        liste, texte = [], msg
        for couche in reversed(ordre):  # la derniere couche appliquee est la premiere retiree
            texte = retirer(couche, texte, k)
            detail = "k = %d" % k if couche == "César" else ("mot-clé " + mot if couche == "Transposition" else "")
            liste.append(("Retirer " + couche + (" · " + detail if detail else ""), texte))
        return liste

    lignes = [(k, etapes_pour(k)[-1][1]) for k in range(1, 26)]
    gauche, droite = st.columns([1, 1.3], gap="large")
    with gauche:
        st.markdown("**Les 25 clés César**")
        st.caption("Cliquez sur la ligne lisible")
        evenement = st.dataframe(pd.DataFrame(lignes, columns=["k", "Message"]), hide_index=True, height=915,
                                 on_select="rerun", selection_mode="single-row", key="defi_table",
                                 column_config={"k": st.column_config.NumberColumn(width="small")})
    with droite:
        if evenement.selection.rows:
            k = lignes[evenement.selection.rows[0]][0]
            liste = etapes_pour(k)
            style.carte_cle("Message déchiffré", liste[-1][1], "Clé César k = %d" % k)
            st.write("")
            with st.container(border=True):
                style.etapes([("Message intercepté", msg)] + liste)
        else:
            st.info("Sélectionnez une ligne du tableau pour voir le déchiffrement étape par étape.",
                    icon=":material/touch_app:")


def page_vigenere():
    style.entete("Chiffrement polyalphabétique", "Vigenère",
                 "Chaque lettre est décalée par la lettre de clé correspondante. La ponctuation est gardée "
                 "et la clé n'avance que sur les lettres.")
    st.session_state.setdefault("vig_texte", "")
    st.session_state.setdefault("vig_cle", "")

    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        st.text_area("Texte", key="vig_texte", height=200, placeholder="Tapez votre message…")
    with droite:
        st.text_input("Clé", key="vig_cle", placeholder="ex : CLE")
        mode = choix_mode("vig_mode")
        st.button("Charger un exemple", icon=":material/lightbulb:", on_click=remplir,
                  kwargs={"vig_texte": "Attaque à l'aube", "vig_cle": "CLE"})

    texte, cle = st.session_state["vig_texte"], st.session_state["vig_cle"]
    if not garder_lettres(cle):
        st.info("Entrez une clé pour voir le résultat.", icon=":material/key:")
        return
    resultat(chiffrer(texte, cle) if mode == "Chiffrer" else dechiffrer(texte, cle), "vigenere.txt")


def graphique_colonne(colonne, top):
    df = pd.DataFrame({"lettre": list(ALPHABET), "n": [colonne.count(c) for c in ALPHABET]})
    return (alt.Chart(df)
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(x=alt.X("lettre:N", axis=alt.Axis(labelAngle=0, title=None, labelFontSize=9, ticks=False)),
                    y=alt.Y("n:Q", axis=None),
                    color=alt.condition(alt.datum.lettre == top, alt.value(style.ACCENT), alt.value("#2A3345")),
                    tooltip=[alt.Tooltip("lettre", title="Lettre"), alt.Tooltip("n", title="Nombre")])
            .properties(height=110))


def page_casseur():
    style.entete("Cryptanalyse", "Casseur de Vigenère",
                 "En français, la lettre la plus fréquente est le E. On découpe le texte en L colonnes, chacune "
                 "chiffrée avec la même lettre de clé : sa lettre la plus fréquente est un E chiffré.")
    st.session_state.setdefault("cas_texte", "")

    st.text_area("Texte chiffré (un texte français assez long)", key="cas_texte", height=180)
    c1, c2, c3 = st.columns([1, 1, 2], vertical_alignment="bottom")
    c1.button("Exemple · L = 5", icon=":material/lightbulb:", width="stretch", on_click=remplir,
              kwargs={"cas_texte": lire_exemple("flag_casseur.txt"), "cas_mode": "Longueur connue", "cas_L": 5})
    c2.button("Exemple · L inconnue", icon=":material/lightbulb:", width="stretch", on_click=remplir,
              kwargs={"cas_texte": lire_exemple("bonus.txt"), "cas_mode": "Longueur inconnue"})
    fichier = c3.file_uploader("ou importer un fichier .txt", type="txt", label_visibility="collapsed")

    texte = fichier.read().decode("utf-8") if fichier else st.session_state["cas_texte"]
    lettres = garder_lettres(texte)
    if len(lettres) < 50:
        st.info("Collez un texte chiffré d'au moins quelques centaines de lettres, ou chargez un exemple.",
                icon=":material/info:")
        return

    st.session_state.setdefault("cas_L", 5)
    r1, r2, _ = st.columns([1.3, 0.7, 2], vertical_alignment="bottom")
    mode = r1.segmented_control("Longueur de la clé", ["Longueur connue", "Longueur inconnue"],
                                default="Longueur connue", required=True, key="cas_mode")
    if mode == "Longueur connue":
        L = r2.number_input("L", 1, 20, key="cas_L")
    st.divider()

    if mode == "Longueur connue":
        cle = trouver_cle(texte, L)
        style.carte_cle("Clé trouvée", cle, "L = %d · %d lettres analysées" % (L, len(lettres)))

        st.subheader("Analyse des colonnes")
        colonnes = decouper_colonnes(lettres, L)
        for debut in range(0, L, 3):
            grille = st.columns(3)
            for j in range(debut, min(debut + 3, L)):
                top = lettre_plus_frequente(colonnes[j])
                with grille[j - debut].container(border=True):
                    st.html('<div class="cb-col"><b>Colonne %d</b> · %d lettres · '
                            '<code>%s − E = %s</code></div>' % (j + 1, len(colonnes[j]), top, cle[j]))
                    st.altair_chart(graphique_colonne(colonnes[j], top), width="stretch")
    else:
        essais, L, cle = casser_sans_longueur(texte)
        style.carte_cle("Clé trouvée", cle, "Longueur retenue : L = %d" % L)
        st.subheader("Essais de L = 2 à 10")
        st.caption("Pour chaque L, on casse le texte et on compte les mots français courants (LE, LA, DE, ET…). "
                   "On garde la plus petite L lisible.")
        df = pd.DataFrame(essais, columns=["L", "Clé", "Mots courants"])
        st.dataframe(df, hide_index=True, column_config={
            "L": st.column_config.NumberColumn(width="small"),
            "Mots courants": st.column_config.ProgressColumn(min_value=0, max_value=max(int(df["Mots courants"].max()), 1),
                                                             format="%d")})

    st.subheader("Texte déchiffré")
    clair = dechiffrer(texte, cle)
    st.code(clair, language=None, wrap_lines=True, height=320)
    st.download_button("Télécharger", clair, file_name="dechiffre.txt", icon=":material/download:")


VUES_RSA = ["Fabriquer les clés", "Chiffrer", "Déchiffrer"]


def rsa_changer_vue():
    """Quand on change de vue : on garde n, on vide l'entree, et e/d est rempli
    seulement si des cles generees sont utilisees (sinon le champ est vide)."""
    cles = st.session_state.get("rsa_cles")
    st.session_state["rsa_entree"] = ""
    st.session_state["rsa_e"] = cles["e"] if cles else None
    st.session_state["rsa_d"] = cles["d"] if cles else None


def rsa_utiliser_cles(vue, n, e, d):
    """Boutons 'Chiffrer / Dechiffrer avec ces cles' : ouvre le formulaire deja rempli."""
    st.session_state["rsa_cles"] = {"n": n, "e": e, "d": d}
    st.session_state["rsa_vue"] = vue
    st.session_state["rsa_n"] = n
    st.session_state["rsa_e"] = e
    st.session_state["rsa_d"] = d
    st.session_state["rsa_entree"] = ""


def rsa_oublier_cles():
    st.session_state["rsa_cles"] = None
    st.session_state["rsa_e"] = None
    st.session_state["rsa_d"] = None


def rsa_saisie_manuelle():
    """Si on modifie n, e ou d a la main, on n'utilise plus les cles generees."""
    st.session_state["rsa_cles"] = None


def rsa_exemple(**valeurs):
    st.session_state["rsa_cles"] = None
    remplir(**valeurs)


def rsa_dechiffrer_resultat(nombres):
    """Bouton 'Dechiffrer ce resultat' : passe en dechiffrement avec le resultat en entree."""
    cles = st.session_state.get("rsa_cles")
    st.session_state["rsa_vue"] = "Déchiffrer"
    st.session_state["rsa_entree"] = nombres
    st.session_state["rsa_d"] = cles["d"] if cles else None


def page_rsa():
    style.entete("Chiffrement asymétrique", "RSA jouet",
                 "Clé publique (n, e) pour chiffrer, clé privée (n, d) pour déchiffrer. "
                 "Chaque lettre (A = 0 … Z = 25) est chiffrée seule. La puissance modulaire est codée à la main.")
    for cle, valeur in [("rsa_vue", VUES_RSA[0]), ("rsa_cles", None), ("rsa_n", None), ("rsa_e", None),
                        ("rsa_d", None), ("rsa_entree", ""), ("rsa_type", "Mot"),
                        ("rsa_gen_p", 61), ("rsa_gen_q", 53), ("rsa_gen_e", 17)]:
        st.session_state.setdefault(cle, valeur)

    vue = st.segmented_control("Étape", VUES_RSA, required=True, key="rsa_vue", on_change=rsa_changer_vue,
                               label_visibility="collapsed")
    st.write("")

    # ---------- fabriquer les cles ----------
    if vue == "Fabriquer les clés":
        c1, c2, c3, c4 = st.columns([1, 1, 1, 1.2], vertical_alignment="bottom")
        p = c1.number_input("p", 2, 100000, key="rsa_gen_p")
        q = c2.number_input("q", 2, 100000, key="rsa_gen_q")
        e = c3.number_input("e", 2, 100000, key="rsa_gen_e")
        c4.button("Exemple · 5, 11, 3", icon=":material/lightbulb:", width="stretch", on_click=remplir,
                  kwargs={"rsa_gen_p": 5, "rsa_gen_q": 11, "rsa_gen_e": 3})
        try:
            n, phi, d = fabriquer_cles(p, q, e)
        except ValueError as erreur:
            st.warning(str(erreur), icon=":material/warning:")
            return
        m1, m2, m3 = st.columns(3)
        m1.metric("n = p × q", n, border=True)
        m2.metric("φ = (p − 1)(q − 1)", phi, border=True)
        m3.metric("d (e × d mod φ = 1)", d, border=True)
        style.carte_cle("Vos clés", "publique (%d, %d) · privée (%d, %d)" % (n, e, n, d),
                        "Vérification : %d × %d mod %d = %d" % (e, d, phi, (e * d) % phi))
        st.write("")
        b1, b2, _ = st.columns([1, 1, 1])
        b1.button("Chiffrer avec ces clés", icon=":material/lock:", type="primary", width="stretch",
                  on_click=rsa_utiliser_cles, args=("Chiffrer", n, e, d))
        b2.button("Déchiffrer avec ces clés", icon=":material/lock_open:", width="stretch",
                  on_click=rsa_utiliser_cles, args=("Déchiffrer", n, e, d))
        return

    # ---------- chiffrer / dechiffrer ----------
    chiffrer_vue = vue == "Chiffrer"
    cles = st.session_state["rsa_cles"]
    if cles:
        i1, i2 = st.columns([5, 1], vertical_alignment="center")
        i1.caption(":material/key: Clés générées : publique (%d, %d) · privée (%d, %d)"
                   % (cles["n"], cles["e"], cles["n"], cles["d"]))
        i2.button("Ne plus les utiliser", icon=":material/close:", type="tertiary", on_click=rsa_oublier_cles)

    if chiffrer_vue:
        type_entree = st.segmented_control("Entrée", ["Mot", "Nombres"], required=True, key="rsa_type")
    else:
        type_entree = "Nombres"  # on dechiffre toujours une suite de nombres

    c1, c2, c3 = st.columns([1, 1, 1.2], vertical_alignment="bottom")
    n = c1.number_input("n", 26, 10**9, key="rsa_n", placeholder="ex : 55", on_change=rsa_saisie_manuelle)
    if chiffrer_vue:
        exp = c2.number_input("e (clé publique)", 1, 10**7, key="rsa_e", placeholder="ex : 3",
                              on_change=rsa_saisie_manuelle)
    else:
        exp = c2.number_input("d (clé privée)", 1, 10**7, key="rsa_d", placeholder="ex : 27",
                              on_change=rsa_saisie_manuelle)
    with c3:
        e1, e2 = st.columns(2)
        if chiffrer_vue:
            e1.button("BSD", icon=":material/lightbulb:", width="stretch", on_click=rsa_exemple,
                      kwargs={"rsa_n": 55, "rsa_e": 3, "rsa_entree": "BSD", "rsa_type": "Mot"})
            e2.button("65", icon=":material/lightbulb:", width="stretch", on_click=rsa_exemple,
                      kwargs={"rsa_n": 3233, "rsa_e": 17, "rsa_entree": "65", "rsa_type": "Nombres"})
        else:
            e1.button("1 2 27", icon=":material/lightbulb:", width="stretch", on_click=rsa_exemple,
                      kwargs={"rsa_n": 55, "rsa_d": 27, "rsa_entree": "1 2 27"})
            e2.button("2790", icon=":material/lightbulb:", width="stretch", on_click=rsa_exemple,
                      kwargs={"rsa_n": 3233, "rsa_d": 2753, "rsa_entree": "2790"})

    if type_entree == "Mot":
        etiquette = "Mot à chiffrer"
    elif chiffrer_vue:
        etiquette = "Nombres à chiffrer (séparés par des espaces)"
    else:
        etiquette = "Nombres chiffrés (séparés par des espaces)"
    texte = st.text_input(etiquette, key="rsa_entree")

    if n is None or exp is None:
        st.info("Entrez n et %s pour %s." % ("e" if chiffrer_vue else "d", "chiffrer" if chiffrer_vue else "déchiffrer"),
                icon=":material/key:")
        return
    if not texte.strip():
        return

    # 1) la liste des nombres de depart
    lettres = []
    if type_entree == "Mot":
        lettres = list(nettoyer(texte))
        depart = [ALPHABET.index(c) for c in lettres]
    else:
        try:
            depart = lire_nombres(texte)
        except ValueError:
            st.warning("Entrez des nombres entiers séparés par des espaces.", icon=":material/warning:")
            return
    trop_grands = [x for x in depart if x >= n]
    if trop_grands:
        st.warning("Chaque nombre doit être plus petit que n = %d (ici : %s)."
                   % (n, ", ".join(str(x) for x in trop_grands)), icon=":material/warning:")
        return

    # 2) chiffrer ou dechiffrer chaque nombre : puissance_mod(x, exposant, n)
    arrivee = [puissance_mod(x, exp, n) for x in depart]
    if chiffrer_vue:
        colonnes = {"Lettre": lettres} if lettres else {}
        colonnes.update({"m": depart, "c = m^%d mod %d" % (exp, n): arrivee})
    else:
        colonnes = {"c": depart, "m = c^%d mod %d" % (exp, n): arrivee}
        if all(m <= 25 for m in arrivee):
            colonnes["Lettre"] = [ALPHABET[m] for m in arrivee]
    st.dataframe(pd.DataFrame(colonnes).T, width="stretch")

    sortie = " ".join(str(x) for x in arrivee)
    resultat(sortie, "rsa.txt")
    if chiffrer_vue:
        st.button("Déchiffrer ce résultat", icon=":material/sync_alt:", on_click=rsa_dechiffrer_resultat,
                  args=(sortie,))
    elif all(m <= 25 for m in arrivee):
        style.carte_cle("Message déchiffré", "".join(ALPHABET[m] for m in arrivee), "A = 0 … Z = 25")


def page_casse_rsa():
    style.entete("Cryptanalyse", "Casser RSA",
                 "Avec seulement la clé publique (n, e) : on cherche un diviseur de n (2, 3, 4…) pour trouver "
                 "p et q, puis on calcule φ et d, et on déchiffre.")
    for cle, valeur in [("cas_rsa_n", 3233), ("cas_rsa_e", 17), ("cas_rsa_c", "")]:
        st.session_state.setdefault(cle, valeur)

    with st.container(border=True):
        c1, c2, c3 = st.columns([1, 1, 1.2], vertical_alignment="bottom")
        n = c1.number_input("n (clé publique)", 26, 10**12, key="cas_rsa_n")
        e = c2.number_input("e (clé publique)", 1, 10**7, key="cas_rsa_e")
        c3.button("Charger un exemple", icon=":material/lightbulb:", width="stretch", on_click=remplir,
                  kwargs={"cas_rsa_n": 3233, "cas_rsa_e": 17,
                          "cas_rsa_c": " ".join(str(x) for x in chiffrer_mot("GLACIERS", 17, 3233))})
        texte = st.text_input("Message chiffré (nombres séparés par des espaces)", key="cas_rsa_c")

    try:
        p, q, phi, d = casser(n, e)
    except ValueError as erreur:
        st.warning(str(erreur), icon=":material/warning:")
        return
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("p", p, border=True)
    m2.metric("q", q, border=True)
    m3.metric("φ", phi, border=True)
    m4.metric("d", d, border=True)
    with st.container(border=True):
        style.etapes([("Clé publique", "n=%d e=%d" % (n, e)),
                      ("Diviseur trouvé : n = p × q", "%d × %d" % (p, q)),
                      ("φ = (p − 1)(q − 1)", str(phi)),
                      ("d tel que e × d mod φ = 1", str(d))])
    if texte.strip():
        try:
            style.carte_cle("Message déchiffré", dechiffrer_mot(lire_nombres(texte), d, n),
                            "avec la clé privée trouvée (%d, %d)" % (n, d))
        except ValueError as erreur:
            st.warning(str(erreur), icon=":material/warning:")


def page_sha256():
    style.entete("Empreintes", "SHA-256",
                 "Une empreinte résume n'importe quel texte ou fichier en 64 caractères. Le moindre changement "
                 "donne une empreinte complètement différente.")
    t1, t2, t3, t4 = st.tabs(["Texte", "Fichier", "Comparer deux fichiers", "Retrouver un mot de passe"])

    with t1:
        st.session_state.setdefault("sha_texte", "")
        st.text_area("Texte", key="sha_texte", height=120, placeholder="ex : abc")
        st.button("Exemple · abc", icon=":material/lightbulb:", on_click=remplir, kwargs={"sha_texte": "abc"})
        st.markdown("**Empreinte SHA-256**")
        st.code(sha256_texte(st.session_state["sha_texte"]), language=None)

    with t2:
        fichier = st.file_uploader("Choisir un fichier", key="sha_fichier")
        if fichier:
            st.markdown("**Empreinte SHA-256 de** `%s` (%d octets)" % (fichier.name, fichier.size))
            st.code(sha256_octets(fichier.getvalue()), language=None)

    with t3:
        c1, c2 = st.columns(2)
        f1 = c1.file_uploader("Fichier 1", key="sha_f1")
        f2 = c2.file_uploader("Fichier 2", key="sha_f2")
        if f1 and f2:
            h1, h2 = sha256_octets(f1.getvalue()), sha256_octets(f2.getvalue())
            c1.code(h1, language=None)
            c2.code(h2, language=None)
            if h1 == h2:
                st.success("Les deux fichiers sont identiques : même empreinte.", icon=":material/check_circle:")
            else:
                st.error("Les fichiers sont différents : les empreintes ne correspondent pas.",
                         icon=":material/cancel:")

    with t4:
        st.caption("On essaie tous les mots de 4 lettres majuscules, de AAAA à ZZZZ (456 976 essais), "
                   "et on garde celui qui a la même empreinte.")
        st.session_state.setdefault("sha_cible", "")
        st.text_input("Empreinte SHA-256 du mot de passe", key="sha_cible")
        st.button("Exemple · empreinte de CODE", icon=":material/lightbulb:", on_click=remplir,
                  kwargs={"sha_cible": sha256_texte("CODE")})
        cible = st.session_state["sha_cible"].strip().lower()
        if cible:
            if len(cible) != 64:
                st.warning("Une empreinte SHA-256 fait 64 caractères hexadécimaux.", icon=":material/warning:")
            elif st.button("Lancer la recherche", type="primary", icon=":material/search:"):
                with st.spinner("Recherche de AAAA à ZZZZ…"):
                    mot = trouver_mot_de_passe(cible)
                if mot:
                    style.carte_cle("Mot de passe trouvé", mot, "sha256(%s) = %s…" % (mot, cible[:16]))
                else:
                    st.error("Aucun mot de 4 lettres majuscules n'a cette empreinte.", icon=":material/cancel:")


# ---------------- navigation ----------------

p_accueil = st.Page(page_accueil, title="Accueil", icon=":material/home:", default=True)
p_cesar = st.Page(page_cesar, title="César", icon=":material/rotate_right:", url_path="cesar")
p_substitution = st.Page(page_substitution, title="Substitution", icon=":material/swap_horiz:", url_path="substitution")
p_transposition = st.Page(page_transposition, title="Transposition", icon=":material/grid_on:", url_path="transposition")
p_defi = st.Page(page_defi, title="Message à 3 couches", icon=":material/layers:", url_path="defi")
p_vigenere = st.Page(page_vigenere, title="Vigenère", icon=":material/key:", url_path="vigenere")
p_casseur = st.Page(page_casseur, title="Casseur", icon=":material/lock_open:", url_path="casseur")
p_rsa = st.Page(page_rsa, title="RSA", icon=":material/vpn_key:", url_path="rsa")
p_casse_rsa = st.Page(page_casse_rsa, title="Casser RSA", icon=":material/heart_broken:", url_path="casser-rsa")
p_sha = st.Page(page_sha256, title="SHA-256", icon=":material/fingerprint:", url_path="sha256")

navigation = st.navigation({
    "": [p_accueil],
    "Classiques": [p_cesar, p_substitution, p_transposition, p_defi],
    "Vigenère": [p_vigenere, p_casseur],
    "RSA & SHA-256": [p_rsa, p_casse_rsa, p_sha],
}, position="sidebar", expanded=True)

with st.sidebar:
    st.html('<div class="cb-marque"><b>🔐 CryptoBox</b><span>Chiffrer, déchiffrer, casser.</span></div>')

navigation.run()
