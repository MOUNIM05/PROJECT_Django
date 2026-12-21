# Chapitre 3 — Algèbre linéaire

Le module `/algebre-lineaire/` regroupe sept leçons en français. Chaque page contient
une définition, des formules, une méthode, un lien avec l’IA, un exemple corrigé,
un calculateur et deux exercices avec correction immédiate.

| Page | Calculs et interprétations |
| --- | --- |
| `gauss/` | Élimination avec échanges de lignes, remontée, rangs, solution unique, contradiction ou variables libres. |
| `matrice-vecteur/` | Produits ligne par colonne, rotation, agrandissement et réduction. |
| `matrice-matrice/` | Composition des transformations et comparaison de AB avec BA lorsqu’il est défini. |
| `produit-scalaire/` | Produit scalaire, normes, angle, similarité cosinus et projection orthogonale. Produit hermitien pour les complexes. |
| `determinant/` | Formule ad − bc, Sarrus en ordre 3, élimination en ordre supérieur, aire orientée et inversibilité. |
| `inverse/` | Formule explicite en ordre 2, Gauss-Jordan au-delà, vérification de AA⁻¹ = I et détection des matrices singulières. |
| `valeurs-propres/` | Polynôme caractéristique, espaces propres, multiplicités, vérification de Av = λv et introduction à l’ACP. |

## Utilisation

1. Se connecter et choisir **Algèbre linéaire · Chapitre 3** dans le menu.
2. Ouvrir une leçon et un exemple corrigé.
3. Choisir un préréglage ou les dimensions, puis modifier les coefficients.
4. Cliquer sur **Calculer et expliquer**, lire les étapes et le graphique.
5. Répondre aux exercices et ouvrir leur correction complète.

Les coefficients acceptent les entiers, décimaux à point ou virgule, fractions,
racines et complexes : `-2`, `0,5`, `1/3`, `sqrt(2)`, `1+2*i`. Aucune expression
avec des variables libres ni aucun code Python n’est évalué. Les matrices sont
limitées à 5 × 5, ou 3 × 3 pour les valeurs propres ; chaque coefficient contient
au plus 64 caractères et son module ne peut dépasser 1 000 000.

Les calculs utilisent SymPy pour conserver les fractions et racines exactes.
Pour les cubiques sans factorisation simple, le polynôme reste exact tandis que
NumPy calcule des valeurs et vecteurs propres approchés. Les résidus indiquent
leur précision ; l’application ne conclut pas à la diagonalisabilité dans ce cas.

Les graphiques illustrent les données réelles en dimension 2. Les calculs restent
disponibles pour les autres dimensions autorisées et les coefficients complexes.
Un vecteur nul rend l’angle et la similarité cosinus indéfinis ; une matrice
singulière ne possède pas d’inverse. Ces situations sont expliquées dans les résultats.

Avec JavaScript, les dimensions et préréglages actualisent les grilles, les calculs
et corrections s’affichent sans rechargement. Sans JavaScript, les boutons
**Appliquer les dimensions**, les préréglages, les calculs et les exercices
fonctionnent par soumission du formulaire. Le rendu des formules KaTeX utilise
JavaScript et les polices locales fournies avec le projet.

## Installation et accès

Depuis `DjangoProjectv2`, mettre à jour les dépendances et les migrations :

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

La permission `accounts.access_linear_algebra` protège les pages, les calculs
et les exercices. La migration l’attribue aux administrateurs. Les nouveaux
étudiants la reçoivent à leur création ; pour un étudiant déjà présent,
l’administrateur l’active depuis l’interface des permissions. Les matrices ne
modifient pas la série statistique de la session et ne sont pas enregistrées.

## API et vérification

Les deux API sont réservées aux utilisateurs autorisés et exigent POST avec CSRF :

- `/algebre-lineaire/api/<partie>/calculer/` accepte les champs du formulaire ou
  un objet JSON de matrices, par exemple `{"a": [[1, 2], [3, 4]]}` pour le déterminant.
- `/algebre-lineaire/api/<partie>/exercices/` accepte `exercise_id` et `answer`.

Les réponses contiennent le succès et le fragment HTML des résultats ou de la
correction ; les saisies invalides renvoient HTTP 400, les visiteurs anonymes
HTTP 401 et les accès refusés HTTP 403.

```powershell
.\.venv\Scripts\python.exe manage.py test linear_algebra
```

Les 36 tests couvrent les calculs et leurs vérifications algébriques, les cas
singuliers, les systèmes incompatibles ou paramétrés, les coefficients complexes,
les limites de saisie, les API, les exercices, les formulaires sans JavaScript,
les permissions et la protection CSRF.
