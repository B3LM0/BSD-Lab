# CryptoBox

Outil de cryptographie fait en Python pour les TP de BSD. On le complète à chaque séance.

- **TP1** : César (avec force brute), substitution, transposition par colonnes, défi « message à trois couches »
- **TP2** : Vigenère (chiffrer / déchiffrer) et casseur de Vigenère

Tous les algorithmes sont codés à la main, sans bibliothèque de cryptographie.

## Réponses

**TP1 · défi 3 couches (binôme 27)** : **`BSD{GLACIERS}`**, avec la clé César **k = 20**

```
DRSRLWCTAK  -> retirer César (k=20)       -> JXYXRCIZGQ
JXYXRCIZGQ  -> retirer Transposition PRUNE -> RIGYJCZQXX
RIGYJCZQXX  -> retirer Substitution        -> GLACIERSWW
```
(les `WW` à la fin sont les `X` de remplissage de la transposition, passés dans la substitution)

**TP2 · Vigenère (groupe 11)**

| Question | Réponse |
|---|---|
| Étape 1 · flag Vigenère | `PWGNDFQK` avec la clé `AFNDQBUWX` → **`BSD{PRTKNEWO}`** |
| Étape 2 · flag casseur (L = 5) | **`BSD{LRKWN}`** |
| Bonus · longueur inconnue | **`BSD{COGAAI}`**, longueur **6** |

## Les fichiers

| Fichier | Contenu |
|---|---|
| `classiques.py` | TP1 : César, substitution, transposition, défi |
| `vigenere.py` | TP2 partie A : Vigenère |
| `casseur.py` | TP2 partie B : casseur de Vigenère + bonus |
| `gui.py` | interface graphique (un onglet par outil) |
| `cryptobox.py` | même chose en menu console |
| `textes/` | les textes chiffrés du sujet du TP2 |

## Lancer l'outil

Il faut Python 3.

Interface graphique :
```bash
pip install customtkinter
python gui.py
```

Menu console (rien à installer) :
```bash
python cryptobox.py
```

Tests des exemples des sujets :
```bash
python classiques.py
python vigenere.py
```

## Comment ça marche

### César
- Chiffrer : `C = (M + k) mod 26`. Déchiffrer, c'est chiffrer avec `-k`.
- Force brute : on affiche les 25 clés possibles et on cherche la ligne qui veut dire quelque chose.

### Substitution
- La clé est un alphabet de 26 lettres : A devient la 1re lettre de la clé, B la 2e, etc.
- Pour déchiffrer, on cherche la lettre chiffrée dans la clé. Sa position donne la lettre claire.

### Transposition par colonnes
Exemple avec le mot-clé `PORTE` et `RENDEZVOUSAMIDI` :
```
P O R T E
R E N D E      ordre alphabétique du mot-clé : E, O, P, R, T
Z V O U S      on lit les colonnes dans cet ordre :
A M I D I      ESI + EVM + RZA + NOI + DUD = ESIEVMRZANOIDUD
```
- Chiffrer : on complète avec des `X`, puis on lit les colonnes de haut en bas dans l'ordre du mot-clé.
- Déchiffrer : on remplit la grille colonne par colonne dans le même ordre, puis on la relit ligne par ligne.

### Défi 3 couches
Notre message a été chiffré dans cet ordre : Substitution → Transposition → César. Pour le déchiffrer, on retire les couches dans l'ordre inverse : César, puis Transposition, puis Substitution.

On ne connaît pas la clé César. On essaie donc les 25 clés, en retirant à chaque fois les deux autres couches aussi, et on garde la seule ligne lisible : k = 20 donne `GLACIERS...`.

### Vigenère
- On met le texte en majuscules et on enlève les accents (avec un dictionnaire `É → E`, `À → A`…).
- Chaque lettre est décalée de la lettre de clé correspondante : `C = (P + K) mod 26`.
- Les espaces, chiffres et signes de ponctuation sont recopiés tels quels, et **la clé n'avance que sur les lettres** : on utilise un compteur `i` à part, qu'on augmente seulement quand on traite une lettre.

### Casseur de Vigenère (longueur L connue)
1. On garde seulement les lettres du texte.
2. On découpe en L colonnes : `lettres[j::L]` donne une lettre toutes les L lettres, à partir de la position j.
3. Dans chaque colonne, la lettre la plus fréquente correspond à un E (la lettre la plus fréquente en français).
4. Lettre de clé = (lettre − E) mod 26. Par exemple : P − E = 15 − 4 = 11, ce qui donne L.

Sur notre texte, les colonnes donnent P, V, O, A, R, et donc la clé **LRKWN**.

### Bonus : longueur inconnue
On essaie L = 2 à 10. Pour chaque L, on casse le texte, on le déchiffre, et on compte les petits mots très fréquents en français (LE, LA, DE, ET, UN…). Un texte bien déchiffré en contient beaucoup :

```
L = 2  CO        21
L = 3  AOI        0
L = 4  CWCO       8
L = 5  AOOAW      1
L = 6  COGAAI   146   <- lisible
L = 7  AOOAAWE    4
...
```
On garde la plus petite L qui a au moins la moitié des mots du meilleur essai. On prend la plus petite parce que les multiples de la bonne longueur (12, 18…) marchent aussi.

## Limites
- Le casseur a besoin d'un texte assez long. Sur un texte court, la lettre la plus fréquente d'une colonne n'est pas forcément un E.
- La force brute de César ne choisit pas toute seule : il faut lire les 25 lignes.
