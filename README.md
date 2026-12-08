# CryptoBox

Outil de cryptographie fait en Python pour les TP de BSD. On le complète à chaque séance.

- **TP1** : César (avec force brute), substitution, transposition par colonnes, défi « message à trois couches »
- **TP2** : Vigenère (chiffrer / déchiffrer) et casseur de Vigenère
- **TP3** : RSA jouet (clés, chiffrer, déchiffrer, casser) et empreintes SHA-256

Tous les algorithmes sont codés à la main, sans bibliothèque de cryptographie. Seule exception, demandée par le sujet du TP3 : SHA-256 utilise `hashlib`, la bibliothèque standard de Python.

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

**TP3 · RSA et SHA-256**

| Question | Réponse |
|---|---|
| Flag RSA | *à compléter* |
| Flag casse RSA | *à compléter* |
| Bonus · mot de passe | *à compléter* |

## Les fichiers

| Fichier | Contenu |
|---|---|
| `classiques.py` | TP1 : César, substitution, transposition, défi |
| `vigenere.py` | TP2 partie A : Vigenère |
| `casseur.py` | TP2 partie B : casseur de Vigenère + bonus |
| `rsa.py` | TP3 partie A : RSA jouet (clés, chiffrer, déchiffrer, casser) |
| `empreintes.py` | TP3 partie B : SHA-256 (texte, fichier, comparaison, mot de passe) |
| `app.py` | interface web (Streamlit) : une page par outil |
| `style.py` | thème et composants visuels de l'interface |
| `.streamlit/config.toml` | couleurs et polices de l'interface |
| `cryptobox.py` | menu console (sans interface) |
| `textes/` | les textes chiffrés du sujet du TP2 |

## Lancer l'outil

Il faut Python 3.

Interface web :
```bash
pip install -r requirements.txt
streamlit run app.py
```
L'outil s'ouvre dans le navigateur (http://localhost:8501). Chaque page a un bouton « Exemple » qui charge des données de test :
- **César** : chiffrement avec un curseur pour k, et une force brute qui affiche les 25 clés.
- **Substitution** : la correspondance A→?, B→?… est affichée, avec un bouton « Clé aléatoire ».
- **Transposition** : la grille sous le mot-clé est dessinée, avec l'ordre de lecture des colonnes.
- **Message à 3 couches** : on choisit l'ordre des couches, puis on clique sur la ligne lisible pour voir chaque étape.
- **Vigenère** : chiffrer et déchiffrer.
- **Casseur** : un histogramme des lettres de chaque colonne, ou la recherche de la longueur L de 2 à 10.
- **RSA** : fabriquer les clés à partir de p, q, e, puis chiffrer un mot ou déchiffrer une suite de nombres.
- **Casser RSA** : à partir de (n, e), affiche p, q, φ, d et le message déchiffré.
- **SHA-256** : empreinte d'un texte ou d'un fichier, comparaison de deux fichiers, et recherche d'un mot de passe de 4 lettres.

Menu console (rien à installer) :
```bash
python cryptobox.py
```

Tests des exemples des sujets :
```bash
python classiques.py
python vigenere.py
python rsa.py
python empreintes.py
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

### RSA jouet
- **Clés** : `n = p × q`, `φ = (p − 1) × (q − 1)`.
- **Vérifier e** : on teste tous les nombres de 2 à e. Si l'un d'eux divise à la fois e et φ, e n'est pas valide.
- **Trouver d** : on essaie d = 1, 2, 3… jusqu'à ce que `(e × d) mod φ = 1`.
- **Puissance modulaire** (sans `pow`) : `r = 1`, puis on répète e fois `r = (r × m) mod n`. On fait le modulo à chaque tour pour que les nombres restent petits.
- **Chiffrer** : `c = m^e mod n`. **Déchiffrer** : `m = c^d mod n`. Chaque lettre est un nombre (A = 0 … Z = 25) chiffré seul, donc il faut n > 25.

Exemple : p = 5, q = 11, e = 3 donne n = 55, φ = 40, d = 27 (3 × 27 = 81 = 2 × 40 + 1). `BSD` = 1, 18, 3, qui donne 1, 2, 27.

### Casser RSA
On ne connaît que la clé publique (n, e). On essaie les diviseurs de n (2, 3, 4…) jusqu'à en trouver un : c'est p, et q = n / p. On calcule ensuite φ et d comme pour fabriquer les clés, et on peut déchiffrer. Ça marche parce que n est petit. Avec un vrai RSA, n a des centaines de chiffres et cette recherche prendrait des milliards d'années.

### SHA-256
- On utilise `hashlib.sha256` (bibliothèque standard, comme demandé par le sujet).
- Pour un fichier, on le lit par morceaux de 64 Ko pour ne pas tout charger en mémoire.
- Deux fichiers sont identiques s'ils ont la même empreinte.
- **Mot de passe** : on essaie les 26⁴ = 456 976 mots de AAAA à ZZZZ (`itertools.product`) et on garde celui qui a la même empreinte. Ça prend moins d'une seconde, ce qui montre qu'un mot de passe court n'est pas sûr, même haché.

## Limites
- Le casseur a besoin d'un texte assez long. Sur un texte court, la lettre la plus fréquente d'une colonne n'est pas forcément un E.
- La force brute de César ne choisit pas toute seule : il faut lire les 25 lignes.
