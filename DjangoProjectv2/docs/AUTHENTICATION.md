# Authentification et permissions StatLab

## Installation

Python 3.10 ou supérieur, Django 5.2, SQLite. Depuis le dossier contenant `manage.py` :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Ouvrir http://127.0.0.1:8000/login/. Le superutilisateur accède à `/admin-dashboard/`. Aucun compte ni mot de passe par défaut n'est créé. Les tables sont ajoutées par migration, sans suppression de données. Sauvegarder la base d'une installation existante avant migration.

`db.sqlite3`, `.django-secret-key` et `.venv/` restent locaux et sont exclus de Git. La clé secrète de développement est générée aléatoirement une seule fois et conservée dans `.django-secret-key` ; la conserver entre les démarrages.

## Rôles

- **ADMINISTRATEUR** : groupe Django initialisé par migration. Il reçoit les douze permissions pédagogiques et `view_admin_dashboard`, `manage_students`, `manage_permissions`, `manage_platform`.
- **ÉTUDIANT** : groupe identifiant le rôle, sans permissions de groupe. Les neuf accès aux modules sont attribués directement lors de la création ou inscription. Import, export et téléchargement PNG sont désactivés initialement, puis activables par étudiant.
- Un superutilisateur est toujours administrateur. Pour déléguer l'administration, il peut ajouter un utilisateur au groupe ADMINISTRATEUR depuis `/admin/`. Le drapeau `is_staff` seul ne donne pas accès à l'administration personnalisée.
- Les formulaires étudiants ne permettent pas d'attribuer un rôle administrateur, une permission de gestion des comptes ou un drapeau privilégié.

Les permissions Django sont additives. Les droits étudiants sont individuels pour permettre leur retrait sans modifier les autres comptes. Si un superutilisateur ajoute des permissions à un autre groupe partagé, l'interface signale les droits hérités qui ne peuvent pas être retirés individuellement. La correction du groupe relève alors du superutilisateur dans `/admin/`.

## Les douze permissions

Les cases de `/admin-dashboard/students/<id>/permissions/` contrôlent les permissions suivantes :

| Permission Django | Fonctionnalité |
| --- | --- |
| `accounts.access_dashboard` | Dashboard, saisie manuelle et opérations sur la série |
| `accounts.access_visualizations` | Visualisations |
| `accounts.access_central` | Tendances centrales |
| `accounts.access_variability` | Variabilité |
| `accounts.access_combinatorics` | Combinatoire |
| `accounts.access_discrete` | Probabilité discrète |
| `accounts.access_conditional` | Probabilité conditionnelle |
| `accounts.access_distributions` | Lois de probabilité |
| `accounts.access_linear_algebra` | Chapitre 3 : leçons, calculs et exercices d’algèbre linéaire |
| `accounts.import_data` | Prévisualisation et import Excel/CSV |
| `accounts.export_data` | Export Excel |
| `accounts.download_charts` | Téléchargement PNG, exige aussi Visualisations |

Les contrôles sont exécutés à chaque requête, avant les calculs et opérations sur les données. Les pages privées anonymes redirigent vers la connexion ; les API renvoient du JSON avec HTTP 401 pour une session anonyme ou 403 pour un accès refusé. Les retraits de permissions et désactivations s'appliquent dès la prochaine requête, même dans une session déjà ouverte.

La migration `0003_linear_algebra_access` attribue le nouveau droit au groupe
ADMINISTRATEUR. Les droits des étudiants déjà présents restent individuels :
l’administrateur peut cocher « Algèbre linéaire · Chapitre 3 » dans leurs permissions.

La désactivation révoque les sessions du compte. Une réactivation nécessite donc une nouvelle connexion et ne restaure pas un ancien cookie de connexion.

## Pages et parcours

- `/login/`, `/register/` (fermée initialement), `/logout/` (**POST avec CSRF**).
- `/home/` : redirection selon le rôle et les accès ; sans module autorisé, vers le profil.
- `/profile/` : prénom, nom et email ; identifiant et permissions non modifiables.
- `/password/change/` : ancien mot de passe requis, validation native et maintien de la session courante. Les autres sessions deviennent invalides.
- `/password/reset/` et confirmation par lien temporaire, si l'email est configuré.
- `/admin-dashboard/`, `/admin-dashboard/students/`, `/admin-dashboard/students/create/`.
- `/admin-dashboard/students/<id>/edit/`, `permissions/`, `toggle/` et `reset-password/` (les deux derniers en POST).
- `/admin-dashboard/settings/` : ouverture/fermeture des inscriptions ; `/admin-dashboard/roles/` : consultation des rôles.
- `/admin/` : administration Django complémentaire, réservée aux comptes autorisés.

## Sessions et données existantes

La série statistique conserve les mêmes clés `dataset`, `dataset_source` et `multi_column_data` dans `request.session`. Les sessions sont désormais enregistrées dans SQLite : les données ne sont plus limitées à la taille d'un cookie et une déconnexion invalide réellement la session serveur. Deux étudiants ne partagent pas leurs séries.

Lors de la première requête d'un ancien navigateur, le middleware reprend uniquement les champs statistiques valides du cookie signé historique dans une nouvelle session serveur. Aucune identité, aucun rôle et aucune permission ne sont importés. L'ancienne clé publique ne doit jamais être ajoutée à `SECRET_KEY_FALLBACKS`.

La connexion conserve les données de la session anonyme et change son identifiant. La déconnexion efface cette session et sa série pour éviter le partage involontaire sur un même appareil. Les pages privées envoient des en-têtes empêchant leur mise en cache.

## Configuration email et production

`.env.example` décrit les variables ; ce fichier n'est pas chargé automatiquement. Définir les valeurs dans l'environnement du processus, par exemple :

```powershell
$env:EMAIL_HOST = "smtp.example.com"
$env:EMAIL_PORT = "587"
$env:EMAIL_HOST_USER = "noreply@example.com"
$env:EMAIL_HOST_PASSWORD = "votre-secret-smtp"
$env:EMAIL_USE_TLS = "true"
$env:EMAIL_USE_SSL = "false"
$env:DEFAULT_FROM_EMAIL = "StatLab <noreply@example.com>"
```

Redémarrer le serveur après modification de l'environnement. Sans `EMAIL_HOST`, les interfaces signalent que la réinitialisation est indisponible. Les liens utilisent les jetons Django, expirent après une heure et deviennent invalides après changement du mot de passe. La réinitialisation publique fournit le même message pour les adresses connues et inconnues.

Un administrateur peut déclencher l'envoi uniquement à l'adresse enregistrée d'un étudiant actif ; aucun lien secret ni mot de passe n'est exposé dans son interface. Une adresse partagée par plusieurs comptes doit être corrigée avant une réinitialisation administrative.

Pour un déploiement HTTPS, définir `DJANGO_DEBUG=false`, une clé `DJANGO_SECRET_KEY` forte et privée, et `DJANGO_ALLOWED_HOSTS` avec les domaines autorisés séparés par des virgules. Les cookies deviennent alors `Secure` et HTTP redirige vers HTTPS. Configurer le serveur frontal pour les fichiers statiques et la limitation des tentatives de connexion ; le serveur Django de développement n'est pas un serveur de production.

## Vérifications

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test accounts
.\.venv\Scripts\python.exe manage.py test stat_app
.\.venv\Scripts\python.exe test_app.py
.\.venv\Scripts\python.exe test_upload.py
```

Les tests utilisent une base de test temporaire, sans créer de comptes dans la base de développement. La suite couvre les rôles, les URL et API interdites, l'escalade de privilèges, CSRF, les sessions, les mots de passe et les jetons email, ainsi que les modules, graphiques et imports/exports existants.

Exemples d'import : `samples/donnees_etudiants.csv` et `samples/notes_controle_continu.xlsx`.
