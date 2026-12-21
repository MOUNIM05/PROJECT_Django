# Vérification avant remise — 21 décembre 2026

Les vérifications ont été exécutées sous Windows, avec Python 3.10.11 et
Django 5.2.18, depuis l'environnement `.venv` de `DjangoProjectv2`.

## Résultats

- `manage.py check` : aucune erreur.
- `manage.py makemigrations --check --dry-run` : aucune migration manquante.
- `manage.py test` : **56 tests réussis** (36 existants et 20 ajoutés).
- `pip check` : aucune dépendance incohérente.
- Compilation Python : réussie.
- Démarrage réel du serveur : `/login/` répond HTTP 200 ; un visiteur anonyme
  est redirigé vers la connexion depuis le tableau de bord.
- Les huit lois de probabilité produisent une page et un graphique PNG.
- Les sept téléchargements PNG et l'export Excel sont couverts par les tests.
- Les deux fichiers `samples/` sont lisibles et leurs colonnes numériques
  peuvent être extraites.
- Syntaxe JavaScript : 12 scripts distincts vérifiés avec Node sur 10 pages
  rendues par Django.

Les tests utilisent une base temporaire. Aucun compte de démonstration
ni mot de passe par défaut n'a été ajouté à la base de travail.

## Corrections effectuées

- Lecture des décimaux français et des séparateurs mixtes.
- Import CSV français et CSV à une seule colonne, avec le même décodage
  pour la prévisualisation et l'import définitif.
- Conservation de la précision des valeurs dans l'éditeur de série.
- Format décimal valide pour les champs HTML numériques.
- Rejet des ajouts/modifications non finis et des indices inexistants.
- Variance et écart-type d'échantillon non définis pour une seule observation ;
  coefficient de variation indisponible si la moyenne est nulle.
- Diagnostic de symétrie corrigé pour une série constante.
- Paramètres invalides ou vides gérés dans les modules de probabilité ;
  paramètres identiques pour les calculs et leurs graphiques.
- Probabilités nulles hors du support binomial/Poisson ; grandes valeurs de
  `k` dans Poisson sans débordement lors de l'explication.
- Probabilité de Bayes signalée comme non définie lorsque `P(A) = 0`.
- Formule du tirage sans remise et zone ombrée de la loi uniforme corrigées.
- Instructions d'installation et catalogue des graphiques actualisés.

## Installation chez le destinataire

Suivre le [README](../README.md) : installer les dépendances, lancer
`migrate`, puis `createsuperuser` avant `runserver`.
Utiliser l'environnement Python situé **dans `DjangoProjectv2`**.

Une connexion Internet est nécessaire aux styles Tailwind et aux formules
KaTeX chargés depuis des CDN. L'envoi réel d'emails exige une configuration
SMTP ; les tests email utilisent une boîte en mémoire.

Ce contrôle vérifie le fonctionnement technique et les cas mathématiques
couverts par les tests. Il ne comprend pas une revue visuelle complète dans
un navigateur ni une validation contre un barème de professeur non fourni.
