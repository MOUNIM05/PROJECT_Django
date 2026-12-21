# Vérification avant remise — 21 décembre 2026

Les vérifications ont été exécutées sous Windows, avec Python 3.10.11 et
Django 5.2.18, depuis l'environnement `.venv` de `DjangoProjectv2`.

## Résultats

- `manage.py check` : aucune erreur.
- `manage.py makemigrations --check --dry-run` : aucune migration manquante.
- `manage.py test` : **100 tests réussis** (36 comptes, 28 statistiques et
  probabilités, 36 algèbre linéaire).
- `pip check` : aucune dépendance incohérente.
- Compilation Python : réussie.
- Démarrage réel du serveur : `/login/` répond HTTP 200 ; un visiteur anonyme
  est redirigé vers la connexion depuis le tableau de bord.
- Les huit lois de probabilité produisent une page et un graphique PNG.
- Les sept téléchargements PNG et l'export Excel sont couverts par les tests.
- Les deux fichiers `samples/` sont lisibles et leurs colonnes numériques
  peuvent être extraites.
- Les scripts d’import et des leçons passent `node --check`.
- Les ressources statiques locales sont disponibles avec `collectstatic`.

Les tests utilisent une base temporaire. Aucun compte de démonstration
ni mot de passe par défaut n'a été ajouté à la base de travail.

## Contrôles dans le navigateur

Chrome a chargé l’application sur un serveur local avec une base temporaire,
un profil isolé et les requêtes externes bloquées. Les contrôles ont utilisé
des fenêtres de 1 366 × 820 et 390 × 820 pixels.

- Connexion, menu mobile, tableau de bord et modules pédagogiques.
- Prévisualisation Excel, remplacement par un CSV sans colonne numérique,
  puis import de décimaux français depuis un CSV à une seule colonne.
- Huit lois, vue des sept graphiques et formules de l’arbre des probabilités.
- Sept calculateurs et quatorze exercices testés avec leurs réponses attendues.

## Corrections effectuées

- Les raccourcis du tableau de bord respectent les permissions de chaque compte.
- Une nouvelle sélection de fichier masque immédiatement l’ancien aperçu.
- Une corrélation indéfinie reste distincte de zéro. Le module de densité explique
  pourquoi il ne peut pas estimer de courbe pour une série constante.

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

## Chapitre 3 — Algèbre linéaire

- Sept leçons avec définitions, méthodes, applications en IA, exemples corrigés,
  calculateurs et quatorze exercices ; les pages et les API sont testées.
- Calculs exacts pour Gauss, produits matriciels, produit scalaire, déterminant,
  inverse et espaces propres ; les vérifications AX = B, AA⁻¹ = I, Av = λv et
  l’orthogonalité du résidu de projection sont couvertes par les tests.
- Cas couverts : échanges de lignes, systèmes incompatibles ou paramétrés,
  matrices singulières, vecteurs nuls, valeurs propres complexes, répétées ou
  nulles, matrice non diagonalisable et approximation numérique des cubiques.
- Les résultats exacts dépassant l’échelle numérique du graphique restent
  disponibles ; l’interface explique l’absence de représentation dans ce cas.
- Dimensions et expressions bornées ; les saisies invalides sont rejetées.
- Formulaires sans JavaScript, préréglages, corrections, accès refusés,
  révocation en session et CSRF vérifiés. Les calculs préservent la série statistique.
- Migration `accounts.0003_linear_algebra_access` appliquée à la base locale.

## Installation chez le destinataire

Suivre le [README](../README.md) : installer les dépendances, lancer
`migrate`, puis `createsuperuser` avant `runserver`.
Utiliser l'environnement Python situé **dans `DjangoProjectv2`**.

Une connexion Internet sert au téléchargement initial des dépendances Python.
Les ressources de l’interface sont incluses. L’envoi réel d’emails exige une
configuration SMTP. Les tests email utilisent une boîte en mémoire.

La taille mobile a été simulée sous Chrome sur ordinateur. Ces vérifications
ne couvrent pas tous les appareils, les autres navigateurs ou un éventuel
barème pédagogique qui n’a pas été fourni.
