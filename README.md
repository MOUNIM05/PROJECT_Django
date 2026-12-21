# StatLab — Statistiques, probabilités et algèbre linéaire

**StatLab** est une application web en français développée avec **Python et Django**.
Elle permet d'explorer une série numérique, d'en calculer les indicateurs statistiques
et de comprendre les probabilités à travers des exemples interactifs, des formules,
des étapes de calcul et des graphiques.

Le projet s'inscrit dans l'étude du **chapitre 1 : « Fondements mathématiques de l'IA —
Statistiques et probabilité » du Pr. CHADI**. Il transforme les notions du cours en
outils que l'étudiant peut manipuler : modifier les données, changer les paramètres
et observer les effets sur les résultats.

**Périmètre : 9 modules pédagogiques, dont un chapitre d’algèbre linéaire en 7 parties,
7 types de graphiques statistiques, 8 lois de probabilité et une gestion des comptes
avec permissions.** La dernière vérification documentée compte **100 tests réussis**.

## Sommaire

- [Objectifs du projet](#objectifs-du-projet)
- [Fonctionnalités](#fonctionnalités)
- [Comptes et permissions](#comptes-et-permissions)
- [Technologies utilisées](#technologies-utilisées)
- [Installation et lancement](#installation-et-lancement)
- [Guide de démonstration](#guide-de-démonstration)
- [Exemple de résultats](#exemple-de-résultats)
- [Principes mathématiques](#principes-mathématiques)
- [Architecture du projet](#architecture-du-projet)
- [Vérification et tests](#vérification-et-tests)
- [Configuration et fonctionnement des données](#configuration-et-fonctionnement-des-données)
- [Documentation complémentaire](#documentation-complémentaire)

## Objectifs du projet

StatLab répond à une question pédagogique : **comment passer d'une formule du cours
à un calcul concret dont on peut comprendre et visualiser le résultat ?**

Les objectifs sont de :

- calculer les mesures de position et de dispersion d'une série numérique ;
- expliquer la différence entre une population et un échantillon ;
- comparer les représentations graphiques d'un même jeu de données ;
- appliquer le dénombrement, les probabilités discrètes et le théorème de Bayes ;
- explorer les principales lois de probabilité en faisant varier leurs paramètres ;
- résoudre des systèmes linéaires et manipuler matrices, vecteurs, déterminants,
  inverses et valeurs propres avec des calculs exacts ;
- organiser l'accès aux modules dans un espace étudiant et un espace administrateur.

## Fonctionnalités

### Les neuf modules pédagogiques

| Module | Ce que l'utilisateur peut faire |
| --- | --- |
| **Tableau de bord** | Consulter la série active, saisir des nombres, charger un exemple, ajouter ou supprimer une valeur et voir les indicateurs principaux. |
| **Visualisation des données** | Générer des graphiques, ajuster leurs options et télécharger un PNG lorsque la permission est accordée. |
| **Tendances centrales** | Étudier la moyenne, la médiane et le mode avec formules, étapes de calcul et tableau des effectifs. |
| **Variabilité** | Calculer l'étendue, les variances et écarts-types de population et d'échantillon, les quartiles, l'écart interquartile et le coefficient de variation. |
| **Analyse combinatoire** | Comparer l'énumération avec répétition, les arrangements et les combinaisons selon le rôle de l'ordre et de la répétition. |
| **Probabilité discrète** | Modifier la composition d'une urne et comparer les probabilités de tirage avec et sans remise. |
| **Probabilité conditionnelle** | Manipuler les paramètres d'un exemple de dépistage, appliquer Bayes et lire un arbre pondéré et des diagrammes de Venn. |
| **Lois de probabilité** | Choisir une loi, modifier ses paramètres et consulter ses probabilités, son espérance, sa variance et son graphique. |
| **Algèbre linéaire — Chapitre 3** | Parcourir sept leçons avec calculateurs exacts, étapes, visualisations en dimension 2 et quatorze exercices corrigés. |

Le [guide d’algèbre linéaire](DjangoProjectv2/docs/LINEAR_ALGEBRA.md) détaille Gauss,
les produits matrice-vecteur et matrice-matrice, le produit scalaire, le déterminant,
l’inverse et les valeurs et vecteurs propres. L’accès commence à `/algebre-lineaire/`.

### Données, import et export

La série peut provenir d'une **saisie manuelle**, d'un **exemple prédéfini** ou d'un
**fichier CSV/Excel**. Les exemples intégrés comprennent la série du cours, des notes
d'étudiants, une série avec une valeur extrême et une série bimodale.

L'import accepte les formats `.csv`, `.xlsx` et `.xls`. Une prévisualisation permet
de choisir une colonne numérique avant de l'importer. Les valeurs manquantes,
non numériques ou non finies sont écartées lors de l'extraction de la colonne.

L'export Excel produit un classeur comprenant les **données brutes**, les **écarts
à la moyenne**, les **écarts au carré** et une **synthèse statistique**.

### Les sept types de graphiques

| Graphique | Utilité pédagogique |
| --- | --- |
| Histogramme | Observer la distribution des observations par classes. |
| Boîte à moustaches (boxplot) | Repérer la médiane, les quartiles, la dispersion et les valeurs extrêmes. |
| Nuage de points | Examiner les observations selon leur rang ou leur relation avec la valeur précédente. |
| Courbe | Suivre l'évolution séquentielle des données et une moyenne mobile. |
| Diagramme en barres | Comparer les effectifs ou les fréquences des valeurs. |
| Densité estimée (KDE) | Lire une estimation lissée de la distribution et la comparer à une loi normale. |
| Carte de corrélation (heatmap) | Explorer les corrélations entre les retards successifs de la série active. |

### Les huit lois de probabilité

| Famille | Lois proposées |
| --- | --- |
| **Discrètes** | Bernoulli, binomiale, uniforme discrète, Poisson. |
| **Continues** | Uniforme continue, exponentielle, normale, normale centrée réduite. |

Selon la loi choisie, l'application présente une probabilité ponctuelle, une
probabilité cumulée ou une probabilité sur un intervalle. Elle explique également
les paramètres, l'espérance, la variance et l'écart-type.

## Comptes et permissions

| Rôle | Accès et responsabilités |
| --- | --- |
| **Administrateur** | Gérer les comptes étudiants, activer ou désactiver un compte, régler ses permissions et ouvrir ou fermer les inscriptions. Le superutilisateur créé à l'installation peut accéder à tous les modules. |
| **Étudiant** | Utiliser les modules autorisés, modifier son profil et son mot de passe et travailler sur sa propre série en session. |

Les accès étudiants reposent sur **douze permissions** : neuf pour les modules,
une pour l'import, une pour l'export Excel et une pour le téléchargement PNG.
À sa création, un étudiant reçoit les neuf accès pédagogiques ; les trois actions
d'import/export/téléchargement doivent être autorisées par l'administrateur.

Les contrôles sont appliqués côté serveur, y compris lorsque l'utilisateur saisit
directement l'URL d'une page ou d'une action.

**Aucun compte ni mot de passe par défaut n'est fourni.** Les inscriptions sont
fermées au départ. Le premier administrateur est créé avec `createsuperuser`.
La [documentation des comptes](DjangoProjectv2/docs/AUTHENTICATION.md) détaille ces règles.

## Technologies utilisées

| Technologie | Rôle dans le projet |
| --- | --- |
| **Python** | Langage du serveur et des calculs. |
| **Django 5.2** | Routes, vues, templates, formulaires, authentification et permissions. |
| **SQLite** | Stockage des comptes, des rôles, des paramètres et des sessions serveur. |
| **NumPy et SciPy** | Calculs numériques, indicateurs statistiques et lois de probabilité. |
| **SymPy** | Fractions et racines exactes, calcul matriciel et étapes d’algèbre linéaire. |
| **Pandas** | Lecture des tableaux et extraction des colonnes numériques. |
| **OpenPyXL et xlrd** | Traitement des fichiers Excel ; OpenPyXL sert aussi à créer les exports `.xlsx`. |
| **Matplotlib et Seaborn** | Production des graphiques côté serveur. |
| **HTML, Tailwind CSS et JavaScript** | Interface et interactions dans le navigateur. |
| **KaTeX** | Affichage des formules mathématiques. |

Les dépendances et leurs versions compatibles sont définies dans
[`requirements.txt`](DjangoProjectv2/requirements.txt).

## Installation et lancement

### Prérequis

- **Python 3.10 ou supérieur** ; la configuration vérifiée utilise Python 3.10.11 et Django 5.2.18.
- Une connexion Internet pour télécharger les dépendances Python lors de l’installation.
  Les styles, scripts et polices mathématiques sont fournis avec les sources.

### 1. Récupérer le projet

**Depuis l’archive de remise**, extraire le ZIP, puis ouvrir un terminal dans
`StatLab/DjangoProjectv2` et passer directement à l’étape 2.

**Depuis Git**, pour travailler sur la version publiée sur GitHub, utiliser ces commandes.

```bash
git clone --depth 1 https://github.com/MOUNIM05/PROJECT_Django.git
cd PROJECT_Django/DjangoProjectv2
```

Toutes les commandes suivantes s'exécutent **dans le dossier contenant `manage.py`**.
Le dépôt ne fournit pas d'environnement Python préinstallé ni de base de comptes personnels.

### 2. Installer et démarrer sous Windows — PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

### 2. Installer et démarrer sous Linux ou macOS

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

`migrate` crée les tables et initialise les rôles. `createsuperuser` demande les
informations du premier administrateur. L'utilisation directe du Python de `.venv`
évite d'avoir à activer l'environnement dans le terminal.

### 3. Ouvrir l'application

Accéder à **http://127.0.0.1:8000/login/** et utiliser le compte qui vient d'être créé.
L'administrateur arrive sur son espace de gestion ; le menu latéral permet ensuite
d'ouvrir les modules pédagogiques.

Pour les lancements suivants, seule la commande `manage.py runserver` avec le Python
de `.venv` est nécessaire. Arrêter le serveur avec `Ctrl+C`.

## Guide de démonstration

1. **Se connecter** avec le compte administrateur et ouvrir le tableau de bord pédagogique.
2. **Charger « Exemple du cours »** pour retrouver la série `12, 15, 18, 20, 15, 25, 30`.
3. **Consulter les tendances centrales et la variabilité** ; comparer la moyenne à la médiane et la variance d'échantillon à celle de population.
4. Cliquer sur une valeur individuelle pour la modifier, puis **changer de jeu de données** avec l'exemple contenant une valeur extrême, puis observer son effet sur les indicateurs et les graphiques.
5. **Importer un fichier d'exemple**, choisir une colonne numérique et exporter le rapport Excel ou un graphique PNG.
6. **Explorer les probabilités** : modifier l'urne, les paramètres de Bayes, puis ceux d'une loi binomiale ou normale.
7. **Présenter la gestion des droits** : créer un étudiant dans `/admin-dashboard/students/create/`, modifier ses permissions et vérifier son accès aux modules depuis sa propre connexion.
8. **Ouvrir Algèbre linéaire**, comparer les trois types de systèmes dans Gauss,
   essayer une rotation, inverser une matrice puis vérifier un exercice et ses étapes.

Deux fichiers sont fournis pour la démonstration :

- [`donnees_etudiants.csv`](DjangoProjectv2/samples/donnees_etudiants.csv) ;
- [`notes_controle_continu.xlsx`](DjangoProjectv2/samples/notes_controle_continu.xlsx).

### Formats de saisie manuelle

```text
12, 15, 18, 20       → quatre nombres entiers
12.5 14.2 18.75      → trois nombres décimaux avec un point
12,5; 14,2; 18,75    → trois nombres décimaux au format français
```

Pour lever l'ambiguïté, utiliser **une virgule suivie d'un espace entre les entiers**
et **un point-virgule entre les décimaux français**. `12,5` seul désigne le nombre
décimal `12.5`.

## Exemple de résultats

Pour la série de référence du cours :

```text
12 ; 15 ; 18 ; 20 ; 15 ; 25 ; 30
```

| Indicateur | Résultat |
| --- | --- |
| Effectif | 7 |
| Moyenne | 19,2857 |
| Médiane | 18 |
| Mode | 15 |
| Étendue | 18 |
| Variance de population | 34,2041 |
| Variance d'échantillon | 39,9048 |
| Écart-type d'échantillon | 6,3170 |

La moyenne dépasse la médiane : les valeurs élevées, notamment 25 et 30, la tirent
vers le haut. Ce constat permet d'introduire la sensibilité de la moyenne aux
valeurs extrêmes. Les résultats du tableau sont arrondis à quatre décimales ;
l'interface peut utiliser un affichage plus court.

## Principes mathématiques

Pour une série de taille $n$, l'application distingue notamment :

| Notion | Formule | Lecture |
| --- | --- | --- |
| Moyenne | $\bar{x}=\frac{1}{n}\sum_{i=1}^{n}x_i$ | Somme des valeurs divisée par l'effectif. |
| Étendue | $E=x_{\max}-x_{\min}$ | Écart entre les valeurs extrêmes. |
| Variance de population | $\sigma^2=\frac{1}{n}\sum_{i=1}^{n}(x_i-\bar{x})^2$ | Dispersion de la série considérée comme population entière. |
| Variance d'échantillon | $s^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar{x})^2$ | Estimateur corrigé de la variance d'une population à partir d'un échantillon. |
| Écart-type | $s=\sqrt{s^2}$ ou $\sigma=\sqrt{\sigma^2}$ | Dispersion dans la même unité que les observations. |
| Écart interquartile | $IQR=Q_3-Q_1$ | Étendue des 50 % centraux de la série. |
| Énumération avec répétition | $n^k$ | L'ordre compte et un élément peut être choisi plusieurs fois. |
| Arrangement sans répétition | $A_n^k=\frac{n!}{(n-k)!}$ | L'ordre compte et les éléments ne se répètent pas. |
| Combinaison sans répétition | $C_n^k=\frac{n!}{k!(n-k)!}$ | L'ordre ne compte pas et les éléments ne se répètent pas. |
| Théorème de Bayes | $P(B\mid A)=\frac{P(A\mid B)P(B)}{P(A)}$ | Mise à jour d'une probabilité lorsque $P(A)>0$. |

Les quartiles sont calculés par **interpolation linéaire avec NumPy**. Une autre
convention de quartiles peut donner des résultats différents sur de petites séries.

Les cas non définis sont signalés : une seule observation ne permet pas de calculer
la variance d'échantillon ; le coefficient de variation est indisponible lorsque
la moyenne est nulle ; Bayes n'est pas défini lorsque l'événement conditionnant
est de probabilité nulle.

## Architecture du projet

Le projet suit l'organisation **Modèle–Template–Vue de Django**, complétée par
des services Python pour séparer les calculs de la gestion des pages.

```mermaid
flowchart LR
    N[Utilisateur dans le navigateur] --> R[Routes Django]
    R --> V[Vues et contrôle des permissions]
    V --> S[Services de données et de calcul]
    S --> G[Graphiques et exports]
    V <--> B[(SQLite : comptes et sessions)]
    S --> T[Templates et résultats]
    G --> T
    T --> N
```

```text
PROJECT_Django/
├── README.md                         Présentation et guide principal
├── .gitignore                        Fichiers locaux exclus du dépôt
└── DjangoProjectv2/
    ├── manage.py                     Commandes Django
    ├── requirements.txt              Dépendances Python
    ├── .env.example                  Variables de configuration disponibles
    ├── config/                       Paramètres et routes principales
    ├── accounts/                     Comptes, rôles, formulaires et permissions
    ├── linear_algebra/               Chapitre 3 : leçons, calculs exacts et exercices
    ├── stat_app/
    │   ├── views.py                  Préparation des pages et actions sur les données
    │   ├── urls.py                   Routes des modules pédagogiques
    │   ├── services/                 Calculs, import, graphiques et export
    │   ├── templates/stat_app/       Pages HTML des modules
    │   └── tests.py                  Tests des données, calculs et pages
    ├── samples/                      Fichiers CSV et Excel de démonstration
    └── docs/                         Authentification et rapport de vérification
```

Dans `stat_app/services/`, `data_service.py` gère les séries et les imports,
`stats_service.py` calcule les indicateurs descriptifs, et les services de
combinatoire, de probabilités et de distributions traitent leurs modules respectifs.
Les services de graphiques produisent des images PNG côté serveur ;
`export_service.py` construit les classeurs Excel.

## Vérification et tests

Depuis `DjangoProjectv2`, sous Windows :

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe -m pip check
```

Sous Linux/macOS, remplacer `.\.venv\Scripts\python.exe` par `.venv/bin/python`.

La vérification documentée du **21 décembre 2026** compte **100 tests réussis** :

- **36 tests dans `accounts/tests.py`** : connexion, rôles, permissions, profils,
  mots de passe, sessions, accès aux modules et opérations d'import/export ;
- **28 tests dans `stat_app/tests.py`** : saisie des données, CSV français,
  calculs de référence, cas limites, champs numériques et rendu des huit lois.
- **36 tests dans `linear_algebra/tests.py`** : calculs exacts, dimensions,
  singularités, espaces propres, formulaires, API, exercices, permissions et CSRF.

Les tests utilisent une **base temporaire**, sans remplacer les comptes et données
de l'installation locale. Le [rapport détaillé](DjangoProjectv2/docs/VERIFICATION.md)
précise les contrôles exécutés et leurs limites.

## Configuration et fonctionnement des données

**Sessions.** La série active est stockée dans la session serveur enregistrée dans
SQLite. Les sessions des étudiants sont séparées. Une déconnexion efface la session
et sa série ; un export Excel permet de conserver les résultats en dehors de celle-ci.

**Fichiers locaux.** `db.sqlite3`, `.django-secret-key`, `.env`, les environnements
`.venv/` et les caches sont exclus du dépôt. Ils sont créés ou configurés sur chaque
installation.

**Variables d'environnement.** Le fichier
[`.env.example`](DjangoProjectv2/.env.example) décrit la configuration.
Il n'est **pas chargé automatiquement** : les variables doivent être définies
dans l'environnement du processus Django. En développement, une clé locale est
générée au premier démarrage si aucune clé n'est fournie.

**Emails.** La réinitialisation d'un mot de passe par email nécessite un serveur
SMTP configuré. Sans cette configuration, l'interface indique que la fonction
est indisponible. L'installation et l'utilisation des modules ne nécessitent
pas de configuration email.

**Affichage et exécution.** Django sert localement Tailwind CSS, KaTeX et les polices.
Une fois les dépendances Python installées, les modules fonctionnent sans Internet.
Le navigateur doit autoriser JavaScript pour la mise en forme des formules et les actions interactives.
Le dépôt GitHub fournit les sources ; les commandes d'installation démarrent
l'application en local. Le serveur `runserver` est destiné au développement
et à la démonstration.

## Documentation complémentaire

- [Guide rapide depuis le dossier de l'application](DjangoProjectv2/README.md).
- [Authentification, permissions, sessions et configuration email](DjangoProjectv2/docs/AUTHENTICATION.md).
- [Rapport de vérification avant remise](DjangoProjectv2/docs/VERIFICATION.md).
- [Guide du chapitre d’algèbre linéaire](DjangoProjectv2/docs/LINEAR_ALGEBRA.md).
- [Contenu de référence du cours](DjangoProjectv2/course_content.txt).
- [Code source de l'application](DjangoProjectv2/).
