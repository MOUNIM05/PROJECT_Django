# StatLab — Statistiques, probabilités et algèbre linéaire

La **[présentation principale du projet](../README.md)** explique les objectifs,
les modules, l'architecture, un exemple de résultats et l'installation sous
Windows, Linux et macOS. Ce document complète cette présentation avec le détail
des fonctionnalités et les commandes depuis le dossier de l'application.

Application web moderne, interactive et complète développée en **Python** & **Django**, spécialement conçue pour les étudiants afin de maîtriser les concepts, les formules et les calculs fondamentaux de la statistique descriptive et des probabilités.

L'application couvre le **Chapitre 1 — Fondements mathématiques de l'IA : Statistiques et probabilité (Pr. CHADI)** et propose un **Chapitre 3 — Algèbre linéaire**.

Le chapitre d’algèbre linéaire est accessible depuis le menu ou `/algebre-lineaire/` :
sept leçons, calculateurs exacts, graphiques en dimension 2 et quatorze exercices
avec correction immédiate. Voir le [guide détaillé](docs/LINEAR_ALGEBRA.md).

---

## 🚀 Fonctionnalités Principales

### 1. Gestion des Données en Temps Réel
- **Saisie manuelle dynamique** : Accepte les nombres séparés par des virgules, espaces ou retours à la ligne, avec prise en charge automatique des formats de virgules ou points décimaux (`12,5` ou `12.5`).
  Pour éviter toute ambiguïté, écrire les décimaux français avec des points-virgules (`12,5; 14,2`), ou les listes avec une virgule suivie d'un espace (`12, 15`). `12,5` seul désigne le décimal 12.5.
- **Gestion granulaire** : Cliquer sur une valeur individuelle pour la modifier, puis sur **Enregistrer**. Le bouton **+** ajoute une observation et la croix la supprime.
- **Jeux de données prédéfinis** :
  - *Exemple officiel du cours* : `12, 15, 18, 20, 15, 25, 30` (7 valeurs).
  - *Notes d'examen* : Distribution classique d'une classe (15 valeurs).
  - *Distribution avec Outlier* : Idéal pour comparer l'impact sur la moyenne vs la robustesse de la médiane.
  - *Distribution bimodale* : Pour observer deux modes distincts.
- **Importation Excel & CSV** :
  - Compatible `.xlsx`, `.xls` et `.csv`.
  - Détection automatique de toutes les colonnes numériques.
  - Sélecteur de colonne avec prévisualisation des données brutes avant validation.
  - Nettoyage automatique des valeurs manquantes et non-numériques.
- **Exportation Excel (.xlsx)** :
  - Téléchargement d'un classeur complet avec données brutes, écarts à la moyenne $(x_i - \bar{x})^2$ et rapport de synthèse statistique formaté.

---

## Navigation dans les neuf modules

Sur ordinateur, ouvrir un module dans la barre latérale. Sur mobile, utiliser le bouton **Menu**.

1. **Dashboard** : Vue d'ensemble des données actives, saisie manuelle, importation Excel, métriques clés instantanées ($n$, $\bar{x}$, $Me$, $s$, $E$) et graphiques récapitulatifs.
2. **Visualisation des données** (Nouvelle section avancée) :
   - **Histogramme** : Distribution des valeurs réelles avec nombre d'intervalles (bins) personnalisable, annotations des effectifs et repères $\bar{x}$ et $Me$.
   - **Diagramme en barres** : Fréquences et pourcentages exacts des modalités, avec mise en valeur du mode.
   - **Boxplot** : Dispersion, quartiles ($Q_1$, Médiane, $Q_3$), intervalle interquartile ($IQR$) et détection des valeurs extrêmes (outliers).
   - **Nuage de points** : Observations selon leur rang ou en mode lag, avec tendance et repères de dispersion.
   - **Courbe** : Évolution séquentielle et moyenne mobile.
   - **Densité (KDE)** : Estimation de densité, observations et comparaison avec une loi normale.
   - **Heatmap** : Corrélations entre les retards successifs de la série active.
   - **Téléchargement PNG** direct pour chaque graphique.
3. **Tendances centrales** :
   - **Moyenne arithmétique** ($\bar{x} = \frac{\sum x_i}{n}$) avec étapes détaillées de calcul et diagnostic de sensibilité aux valeurs extrêmes.
   - **Médiane** ($Me$) avec tri, détermination de parité ($n$ impair vs $n$ pair), repérage des rangs médians et justification de robustesse.
   - **Mode** ($Mo$) avec détection unimodale, bimodale, multimodale ou uniforme, et tableau complet des fréquences d'apparition.
   - **Diagnostic d'asymétrie** comparant Moyenne et Médiane.
   - Visualisation : Histogramme + KDE avec droites verticales de repère.
4. **Tendances de variabilité** :
   - **Étendue** ($E = x_{\max} - x_{\min}$).
   - **Variance** : Distinction essentielle entre la **Variance de l'Échantillon** ($s^2$ avec correction de Bessel en $n-1$) et la **Variance de la Population** ($\sigma^2$ en $N$). Tableau complet de décomposition des écarts et de la Somme des Carrés des Écarts (SCE).
   - **Écart-type** ($s$ et $\sigma$) dans la même unité que les observations.
   - **Quartiles, Écart Interquartile (IQR)** et **Coefficient de Variation (CV)**.
   - Visualisations : Boîte à moustaches (Boxplot) annotée & graphique des écarts individuels avec bandes $\pm 1\sigma$ et $\pm 2\sigma$.
5. **Analyse combinatoire** :
   - Guide de choix interactif basé sur les 2 questions du cours (*L'ordre compte-t-il ?* / *Répétition permise ?*).
   - **Énumération** ($n^k$).
   - **Arrangement** ($A_n^k = \frac{n!}{(n-k)!}$).
   - **Combinaison** ($C_n^k = \binom{n}{k} = \frac{n!}{k!(n-k)!}$).
   - Champs de saisie interactifs pour $n$ et $k$ avec limitation sécurisée, décompositions factorielles et exemples concrets (codes PIN, podium, mains de cartes).
   - Visualisation : Graphique comparatif de la croissance combinatoire en échelle logarithmique.
6. **Probabilité discrète** :
   - Univers $\Omega$, Cardinal $\text{Card}(\Omega)$, axiomes de probabilité et formule du cas équiprobable $P(A) = \frac{\text{Card}(A)}{\text{Card}(\Omega)}$.
   - **Simulateur interactif d'urne** : Personnalisation en direct du nombre de boules (Rouges, Bleues, Vertes, Jaunes).
   - Calcul des probabilités, fractions simplifiées, pourcentages et événements complémentaires $P(A')$.
   - Deux tirages successifs : **Avec remise** (indépendance) vs **Sans remise** (probabilité conditionnelle).
   - Visualisations : Illustration graphique de l'urne physique avec boules colorées + diagramme en bâtons des probabilités.
7. **Probabilité conditionnelle** :
   - Définition $P(A|B) = \frac{P(A \cap B)}{P(B)}$, Intersection $A \cap B$, Union $A \cup B$, Complémentaire $A'$.
   - **Théorème de Bayes** et **Théorème des probabilités totales** appliqués au modèle de test de dépistage / contrôle qualité.
   - Explication détaillée du paradoxe des faux positifs pour les étudiants.
   - **Diagrammes de Venn interactifs** : 6 modes commutables correspondant aux illustrations du cours ($A$, $A \cup B$, $A \cap B$, $A'$, $(A \cup B)'$, $(A \cap B)'$).
   - **Arbre pondéré de probabilités** : Arbre complet à 2 niveaux avec probabilités le long des branches et calcul des intersections sur les feuilles.
8. **Lois de probabilité** :
   - **Lois discrètes** (probabilité = hauteur d'un bâton en un point précis) :
     - *Loi de Bernoulli* $\mathcal{B}(p)$
     - *Loi Binomiale* $\mathcal{B}(n, p)$
     - *Loi Uniforme discrète* $\mathcal{U}\{a, b\}$
     - *Loi de Poisson* $\mathcal{P}(\lambda)$
   - **Lois continues** (probabilité = aire sous la courbe de densité) :
     - *Loi Uniforme continue* $\mathcal{U}[a, b]$
     - *Loi Exponentielle* $\mathcal{E}(\lambda)$
     - *Loi Normale (Gaussienne)* $\mathcal{N}(\mu, \sigma^2)$
     - *Loi Normale centrée réduite & Z-Score* $\mathcal{N}(0, 1)$ avec la **règle des 68-95-99.7%**.
   - Pour chaque loi : Définition, Formule mathématique, Cas d'usage, Paramètres interactifs, Calcul de probabilités (ponctuelle, cumulée, intervalle), Espérance $E(X)$, Variance $V(X)$, Écart-type $\sigma(X)$, Visualisation graphique Matplotlib avec aires ombrées et interprétation pédagogique.

9. **Algèbre linéaire** — Les [sept leçons](docs/LINEAR_ALGEBRA.md) abordent la méthode de Gauss, les produits de matrices et de vecteurs, le déterminant, l’inverse et les valeurs propres.

---

## 🛠️ Stack Technique

- **Backend** : Python 3.10 ou supérieur, Django 5.2.
- **Stockage** : SQLite pour les utilisateurs, rôles, permissions et sessions serveur. Les données statistiques restent dans les sessions individuelles.
- **Calculs & Traitement** : NumPy, SciPy, SymPy, Pandas, OpenPyXL
- **Visualisations** : Matplotlib, Seaborn (génération côté serveur sans interface graphique `Agg`, encodage Base64 direct)
- **Frontend** : HTML5, Tailwind CSS, Vanilla JavaScript, KaTeX pour les formules mathématiques $\LaTeX$.

---

## 💻 Démarrage Rapide

1. Ouvrez un terminal dans le répertoire de l'application :
```bash
cd DjangoProjectv2
```

2. Préparez l'environnement et créez le premier administrateur :
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
```

3. Lancez le serveur de développement Django :
```bash
.\.venv\Scripts\python.exe manage.py runserver
```

4. Ouvrez votre navigateur web à l'adresse :
```
http://127.0.0.1:8000/login/
```

5. Fichiers de test disponibles dans le dossier `samples/` :
   - `samples/donnees_etudiants.csv`
   - `samples/notes_controle_continu.xlsx`

Le premier administrateur est créé avec `createsuperuser`, sans mot de passe prédéfini. Les inscriptions sont fermées initialement ; elles peuvent être ouvertes depuis `/admin-dashboard/settings/`.

La [documentation d'authentification](docs/AUTHENTICATION.md) décrit les douze permissions, les interfaces, les sessions historiques, la configuration email et les vérifications.

## Vérification et remise

Depuis le dossier contenant `manage.py`, sous Windows :

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

Sous Linux/macOS, remplacer `.\.venv\Scripts\python.exe` par `.venv/bin/python`.

La suite utilise une base temporaire. Elle vérifie les comptes, permissions,
sessions, imports CSV/Excel, exports Excel/PNG, calculs et cas limites.
Une seule observation ne permet pas de calculer la variance d'échantillon :
l'interface affiche `N/A` et l'export indique « Non défini ».
Le coefficient de variation est également indisponible si la moyenne est nulle.

Après installation, les styles et les formules fonctionnent hors ligne.
Le rendu des formules nécessite JavaScript. Les fichiers Tailwind CSS et KaTeX
ainsi que leurs licences se trouvent dans `stat_app/static/stat_app/`.
Les emails de réinitialisation nécessitent une configuration SMTP.

Pour remettre les sources, exclure `.git/`, `.venv/`, les caches,
`db.sqlite3`, `.django-secret-key` et `.env`. Le destinataire installe les
dépendances, exécute les migrations et crée son propre administrateur.
Les fichiers d'exemple du dossier `samples/` sont inclus.

## Mise à jour des ressources de l’interface

Cette étape concerne uniquement les développeurs qui modifient les classes
Tailwind ou la version de KaTeX. Node.js et npm sont facultatifs pour les utilisateurs.
Depuis le dossier contenant `manage.py`, exécuter les commandes suivantes.

```powershell
npm install --prefix .cache/ui --ignore-scripts tailwindcss@3.4.17 katex@0.16.22
.\.venv\Scripts\python.exe tools/build_assets.py .cache/ui
```

En développement, `runserver` sert les fichiers statiques automatiquement.
Pour un déploiement, lancer `manage.py collectstatic --noinput` et configurer
le serveur HTTP pour servir `.cache/static/` sous `/static/`.
