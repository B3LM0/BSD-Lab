# -*- coding: utf-8 -*-
"""
CryptoBox - composants visuels de l'interface web (Streamlit)
Petites fonctions qui generent du HTML/CSS pour les blocs qu'on reutilise partout.
"""

import html
import streamlit as st

ACCENT = "#2DD4BF"

CSS = """
<style>
/* largeur et marges de la page */
[data-testid="stMainBlockContainer"] { padding-top: 3.5rem !important; padding-bottom: 3rem; max-width: 1200px; }

/* barre laterale */
.cb-marque { padding-top:.2rem; }
.cb-marque b { display:block; font-size:1.05rem; color:#F3F5FA; }
.cb-marque span { color:#8B93A7; font-size:.8rem; }

/* en-tete de page */
.cb-entete { margin-bottom: 1.4rem; }
.cb-badge { display:inline-block; font-size:.72rem; font-weight:700; letter-spacing:.08em;
            text-transform:uppercase; color:#2DD4BF; background:rgba(45,212,191,.1);
            border:1px solid rgba(45,212,191,.25); padding:.25rem .6rem; border-radius:999px; }
.cb-titre { font-size:2.1rem; font-weight:800; letter-spacing:-.02em; margin:.6rem 0 .3rem 0;
            color:#F3F5FA; line-height:1.15; }
.cb-sous-titre { color:#8B93A7; font-size:1rem; max-width:760px; line-height:1.55; }

/* accueil */
.cb-hero { padding: 2.6rem 2.4rem; border-radius: 1.25rem; margin-bottom: 1.8rem;
           border:1px solid #1F2737;
           background: radial-gradient(1200px 400px at 0% 0%, rgba(45,212,191,.16), transparent 60%),
                       radial-gradient(800px 300px at 100% 100%, rgba(99,102,241,.14), transparent 60%),
                       #0F1522; }
.cb-hero h1 { font-size:3rem; font-weight:800; letter-spacing:-.03em; margin:.8rem 0 .6rem 0;
              line-height:1.05; color:#F3F5FA; }
.cb-hero h1 span { background: linear-gradient(90deg,#2DD4BF,#818CF8);
                   -webkit-background-clip:text; background-clip:text; color:transparent; }
.cb-hero p { color:#A3ABBD; font-size:1.1rem; max-width:640px; line-height:1.6; margin:0; }
.cb-stats { display:flex; gap:2.4rem; margin-top:1.8rem; flex-wrap:wrap; }
.cb-stat b { display:block; font-size:1.6rem; font-weight:800; color:#F3F5FA; }
.cb-stat span { color:#8B93A7; font-size:.85rem; }

/* grande carte de resultat (cle trouvee) */
.cb-cle { border-radius:1rem; padding:1.1rem 1.4rem; border:1px solid rgba(45,212,191,.35);
          background: linear-gradient(135deg, rgba(45,212,191,.14), rgba(129,140,248,.08)); }
.cb-cle small { color:#2DD4BF; font-weight:700; letter-spacing:.08em; text-transform:uppercase; font-size:.72rem; }
.cb-cle div { font-family:'JetBrains Mono',monospace; font-size:1.9rem; font-weight:700;
              color:#F3F5FA; margin-top:.2rem; word-break:break-all; }
.cb-cle span { color:#8B93A7; font-size:.85rem; }

/* bande alphabet (Cesar / Substitution) */
.cb-alpha { display:grid; grid-template-columns: repeat(26, minmax(0,1fr)); gap:3px;
            font-family:'JetBrains Mono',monospace; font-size:.8rem; text-align:center; }
.cb-alpha div { padding:.35rem 0; border-radius:.35rem; }
.cb-alpha .h { background:#151C2B; color:#8B93A7; }
.cb-alpha .b { background:rgba(45,212,191,.12); color:#2DD4BF; font-weight:700; }
.cb-fleches { display:grid; grid-template-columns: repeat(26, minmax(0,1fr)); text-align:center;
              color:#3B4559; font-size:.7rem; line-height:1; }

/* grille de transposition */
.cb-grille { border-collapse:separate; border-spacing:4px; font-family:'JetBrains Mono',monospace; }
.cb-grille td, .cb-grille th { width:2.4rem; height:2.4rem; text-align:center; border-radius:.45rem; }
.cb-grille th { background:rgba(45,212,191,.14); color:#2DD4BF; font-size:1rem; }
.cb-grille td.n { background:transparent; color:#818CF8; font-size:.75rem; font-weight:700; height:1.2rem; }
.cb-grille td.l { background:#151C2B; color:#E6E9F2; }
.cb-grille td.x { background:#151C2B; color:#4B5568; }

/* etapes du defi */
.cb-etapes { position:relative; }
.cb-etape { display:flex; gap:1rem; align-items:flex-start; padding:.55rem 0; }
.cb-etape .num { flex:none; width:2rem; height:2rem; border-radius:999px; display:flex;
                 align-items:center; justify-content:center; font-weight:700; font-size:.85rem;
                 background:#151C2B; color:#A3ABBD; border:1px solid #1F2737; }
.cb-etape.fin .num { background:#2DD4BF; color:#0A0E17; border-color:#2DD4BF; }
.cb-etape small { color:#8B93A7; font-size:.8rem; }
.cb-etape div.t { font-family:'JetBrains Mono',monospace; font-size:1.25rem; letter-spacing:.3em;
                  color:#E6E9F2; font-weight:600; }
.cb-etape.fin div.t { color:#2DD4BF; }

/* titre de colonne (casseur) */
.cb-col { font-size:.85rem; color:#8B93A7; }
.cb-col b { color:#F3F5FA; }
.cb-col code { color:#2DD4BF; }

.cb-pied { color:#4B5568; font-size:.8rem; text-align:center; margin-top:3rem; }
</style>
"""


def injecter_css():
    st.html(CSS)


def entete(badge, titre, sous_titre):
    st.html('<div class="cb-entete"><span class="cb-badge">%s</span>'
            '<div class="cb-titre">%s</div><div class="cb-sous-titre">%s</div></div>'
            % (badge, titre, sous_titre))


def carte_cle(label, valeur, detail=""):
    st.html('<div class="cb-cle"><small>%s</small><div>%s</div><span>%s</span></div>'
            % (label, html.escape(valeur), detail))


def bande_alphabet(bas):
    """Affiche ABC...Z au-dessus de la lettre qui la remplace."""
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    haut = "".join('<div class="h">%s</div>' % c for c in alphabet)
    fleches = "".join("<div>↓</div>" for _ in alphabet)
    ligne_bas = "".join('<div class="b">%s</div>' % c for c in bas)
    st.html('<div class="cb-alpha">%s</div><div class="cb-fleches">%s</div><div class="cb-alpha">%s</div>'
            % (haut, fleches, ligne_bas))


def grille_transposition(mot_cle, texte, ordre):
    """Tableau : le mot-cle, le numero de lecture de chaque colonne, puis le texte en lignes."""
    n = len(mot_cle)
    while len(texte) % n != 0:
        texte += "X"
    rang = [0] * n
    for position, col in enumerate(ordre):
        rang[col] = position + 1

    h = '<table class="cb-grille"><tr>'
    h += "".join("<th>%s</th>" % c for c in mot_cle) + "</tr><tr>"
    h += "".join('<td class="n">%d</td>' % r for r in rang) + "</tr>"
    for i in range(0, len(texte), n):
        h += "<tr>"
        for j, c in enumerate(texte[i:i + n]):
            remplissage = i + j >= len(texte.rstrip("X")) and c == "X"
            h += '<td class="%s">%s</td>' % ("x" if remplissage else "l", c)
        h += "</tr>"
    st.html(h + "</table>")


def etapes(liste):
    """liste = [(titre, texte), ...] ; la derniere etape est mise en valeur."""
    h = '<div class="cb-etapes">'
    for i, (titre, texte) in enumerate(liste):
        fin = " fin" if i == len(liste) - 1 else ""
        h += ('<div class="cb-etape%s"><div class="num">%s</div><div><small>%s</small>'
              '<div class="t">%s</div></div></div>'
              % (fin, i if i else "✉", titre, html.escape(texte)))
    st.html(h + "</div>")


def pied():
    st.html('<div class="cb-pied">CryptoBox · algorithmes codés à la main en Python, sans bibliothèque de cryptographie</div>')
