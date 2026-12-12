# Bullet Journal Python

Bibliotheque Python sans interface graphique pour gerer les entrees d'un Bullet
Journal, leur organisation et leur cycle de vie. Le projet vise d'abord le
niveau 1 complet et propre, puis les niveaux 2 et 3.

## Installation

Avec Anaconda (environnement du projet) :

```powershell
conda env create -f environment.yml
conda activate bullet_journal
pip install -e .
```

Ou avec `pip` seulement (Python 3.10 ou plus) :

```powershell
pip install -r requirements.txt
pip install -e .
```

Verifier l'installation : `python -m pytest`, puis lancer l'exemple
complet `python examples/basic_usage.py`.

## Utilisation

```python
from bullet_journal import BulletJournal, BulletJournalError, setup_logging

setup_logging("logs")          # logs/debug.log et logs/errors.log
journal = BulletJournal()

# Niveau 1 : le journal du jour
pain = journal.add_task("Acheter du pain", "boulangerie")
journal.add_task("Seance de sport", priority=True)
journal.add_event("Cours de Python", event_time="14:00")
journal.add_note("Penser a reserver la salle")
journal.complete_task(pain.id)
for task in journal.active_tasks():
    print(task)                # * • Seance de sport

# Niveau 2 : logs mensuels et migration
journal.migrate_day("2026-12-10", "2026-12-11")
loyer = journal.add_monthly_task("Payer le loyer", month="2026-12-01")
journal.migrate_month("2026-12-01", "2027-01-01")
print(loyer)                   # > Payer le loyer

# Niveau 3 : recherche et sauvegarde JSON
journal.search("pain")         # nom ou description, sans accents
journal.save("mon_journal.json")
journal = BulletJournal.load("mon_journal.json")

# Toutes les erreurs heritent de BulletJournalError
try:
    journal.complete_task("identifiant-inconnu")
except BulletJournalError as error:
    print(error)
```

Les entrees sont designees par leur identifiant unique (`entry.id`) : deux
taches peuvent porter le meme nom.

En ligne de commande (le journal est garde dans `journal.json`) :

```powershell
python -m bullet_journal add "Acheter du pain" --priority
python -m bullet_journal list --ids
python -m bullet_journal done 3f2a        # debut de l'identifiant
python -m bullet_journal --help           # toutes les commandes
```

## Documentation

La documentation Sphinx (installation, concepts, reference de l'API tiree
des docstrings) se genere avec :

```powershell
python -m sphinx -b html docs docs/_build/html
```

puis ouvrir `docs/_build/html/index.html`.

---

La suite de ce README presente le **modele objet**, les transitions,
l'arborescence, les exceptions, le plan de travail et l'avancement du projet.

## 1. Modele objet

### Diagramme de classes

```mermaid
classDiagram
    class Entry {
        <<abstract>>
        +str id
        +str name
        +str description
        +datetime created_at
        +date log_date
        +to_symbol() str
        +validate() void
    }

    class Task {
        +TaskState state
        +bool priority
        +bool idea
        +change_state(new_state) void
        +complete() void
        +migrate() void
        +schedule() void
        +cancel() void
    }

    class Event {
        +date event_date
        +time optional event_time
        +to_symbol() str
    }

    class Note {
        +to_symbol() str
    }

    class TaskState {
        <<enumeration>>
        TODO
        COMPLETED
        MIGRATED
        SCHEDULED
        ABANDONED
    }

    class BulletJournal {
        +add_entry(entry) Entry
        +remove_entry(entry_id) Entry
        +get_entry(entry_id) Entry
        +search(query) list~Entry~
    }

    class DailyLog {
        +date date
        +list~Entry~ entries
        +add(entry) void
        +remove(entry_id) Entry
        +active_tasks() list~Task~
    }

    class MonthlyLog {
        +int year
        +int month
        +list~DailyLog~ daily_logs
    }

    class FutureLog {
        +int year
        +list~MonthlyLog~ monthly_logs
    }

    class Index {
        +dict entries_by_collection
        +add(collection_name, entry_id) void
        +find(collection_name) list~Entry~
    }

    class Collection {
        +str name
        +list~Entry~ entries
    }

    Entry <|-- Task
    Entry <|-- Event
    Entry <|-- Note
    Task --> TaskState
    BulletJournal *-- DailyLog
    BulletJournal *-- MonthlyLog
    BulletJournal *-- FutureLog
    BulletJournal *-- Index
    Collection o-- Entry
    Index o-- Collection
```

### Role des classes

- `Entry` est la classe de base abstraite commune aux trois types. Elle contient
  les informations exigees : identifiant, nom, description, date de creation et
  date du log. `to_symbol()` est abstraite pour imposer le symbole propre a
  chaque type.
- `Task` represente une tache. Elle utilise une enumeration `TaskState` pour
  eviter les chaines libres comme `"en cours"` ou `"terminee"`. Elle contient
  aussi les signifiants `priority` pour `*` et `idea` pour `!`.
- `Event` represente un evenement. Il peut avoir une date et une heure
  facultative.
- `Note` represente une note et ne suit pas le cycle de vie d'une tache.
- `BulletJournal` est le point d'entree principal. Il regroupe les logs et
  delegue les operations specialises aux classes adaptees.
- `DailyLog`, `MonthlyLog` et `FutureLog` organisent les entrees dans le temps.
- `Index` et `Collection` permettent de retrouver les entrees par collection.

### Choix importants

- Chaque entree recoit un identifiant unique avec `uuid.uuid4()`. Deux entrees
  peuvent donc avoir le meme nom sans etre confondues.
- Les dates sont conservees sous forme d'objet `date` ou `datetime`. Une date
  brute sous forme de texte est convertie a l'entree dans le journal.
- Le nom est obligatoire. Un nom compose uniquement d'espaces est refuse.
- La date de creation est automatique. La date du log est celle du log auquel
  l'entree appartient.
- Les transitions sont centralisees dans `Task.change_state()`. Cela garantit
  qu'aucune autre methode ne puisse changer l'etat directement sans controle.
- Chaque methode peut exposer une methode pratique comme `complete()`, mais
  celle-ci appelle toujours `change_state()` pour appliquer les memes regles.

## 2. Symboles et transitions

### Symboles

| Element | Symbole |
|---|---|
| Tache | `•` |
| Evenement | `○` |
| Note | `–` |
| Terminee | `×` |
| Migree | `>` |
| Planifiee | `<` |
| Abandonnee | `•` et nom barre, par exemple `• A̶p̶p̶r̶e̶n̶d̶r̶e̶` (cahier des charges) |
| Priorite | `*` |
| Idee | `!` |

Affichage exemple : `* • Acheter des fournitures — preparer les fournitures`

### Etas autorises pour une tache

| Etat actuel | Vers TODO | Vers COMPLETED | Vers MIGRATED | Vers SCHEDULED | Vers ABANDONED |
|---|---|---|---|---|---|
| TODO | autorise | autorise | autorise | autorise | autorise |
| COMPLETED | interdit | autorise | interdit | interdit | interdit |
| MIGRATED | interdit | interdit | autorise | interdit | interdit |
| SCHEDULED | autorise | autorise | autorise | autorise | autorise |
| ABANDONED | interdit | interdit | interdit | interdit | autorise |

### Pourquoi certaines transitions sont interdites

- Une tache terminee ne peut pas etre remise en attente ou migree : terminer
  est une finalisation historique.
- Une tache abandonnee ne peut ni etre terminee, ni migree, ni planifiee.
- Une tache migree est definitive : migrer cree une **copie** active dans
  le log cible (c'est elle qui sera terminee ou abandonnee), et l'originale
  garde le symbole `>` comme trace. Voir la section « Etape 6 ».
- Une tache planifiee peut revenir a faire, etre terminee, migree ou abandonnee.

### Evenements et notes

Les evenements et les notes n'ont pas de `TaskState` :

| Operation | Evenement | Note |
|---|---|---|
| Ajouter | autorise | autorise |
| Supprimer | autorise | autorise |
| Modifier | autorise | autorise |
| Migrer | interdit : appeler une migration est une operation de tache | interdit |
| Planifier | interdit : un evenement a sa propre date | interdit |
| Abandonner | interdit : le contexte n'a pas de sens | interdit |
| Terminer | interdit : un evenement n'est pas execute | interdit |

Une tentative de migration (ou toute autre operation propre aux taches) sur
une note ou un evenement doit lever `InvalidEntryTypeError`.
`InvalidStateTransitionError` est reserve aux transitions interdites entre
deux etats d'une tache.

## 3. Arborescence complete prevue

```text
projet_python_cy/
|-- README.md                 Documentation principale et guide d'utilisation
|-- requirements.txt          Dependances de l'environnement Python
|-- environment.yml           Environnement reproductible pour Anaconda
|-- pyproject.toml            Configuration des tests, du formatage et du package
|-- .gitignore                Fichiers locaux ou generes a ne pas publier
|-- LICENSE                   Conditions de reutilisation du projet
|-- src/
|   `-- bullet_journal/
|       |-- __init__.py       Expose l'API publique du paquet
|       |-- exceptions.py     Exceptions personnalisees
|       |-- models/
|       |   |-- __init__.py
|       |   |-- entry.py      Classe abstraite Entry
|       |   |-- task.py       Classe Task
|       |   |-- event.py      Classe Event
|       |   |-- note.py       Classe Note
|       |   `-- state.py      Enumeration TaskState
|       |-- journal/
|       |   |-- __init__.py
|       |   |-- journal.py    Point d'entree BulletJournal
|       |   |-- daily.py      DailyLog
|       |   |-- monthly.py    MonthlyLog
|       |   |-- future.py     FutureLog
|       |   |-- index.py      Index des collections
|       |   `-- collection.py Collection personnalisee
|       |-- services/
|       |   |-- __init__.py
|       |   `-- migration.py  Migration des taches entre deux logs
|       |-- persistence/
|       |   |-- __init__.py
|       |   `-- json_storage.py Sauvegarde et chargement JSON
|       |-- rendering/
|       |   |-- __init__.py
|       |   |-- console.py    Affichage avec les symboles
|       |   `-- markdown.py   Export Markdown
|       `-- logging_config.py Configuration des fichiers de logs
|-- tests/
|   |-- conftest.py            Fixtures pytest communes
|   |-- test_models.py         Tests des entrees
|   |-- test_task_lifecycle.py Tests des transitions
|   |-- test_migration.py      Tests des migrations
|   |-- test_journal.py        Tests des logs et collections
|   |-- test_persistence.py    Tests JSON
|   `-- test_rendering.py      Tests d'affichage et Markdown
|-- docs/
|   |-- conf.py                Configuration Sphinx
|   |-- index.rst              Page principale de la documentation
|   `-- api.rst                Documentation de l'API
|-- examples/
|   `-- basic_usage.py         Exemple utilisable hors interface
`-- .github/
    `-- workflows/
        `-- ci.yml             Verification PEP 8, docstrings et tests
```

Les dossiers `src/` utilisent un layout de paquet classique. Le code d'une
application importable est separe des tests et de la documentation.

## 4. Exceptions personnalisees

Toutes les exceptions doivent heriter de `BulletJournalError`, elles forment
ainsi une famille facile a intercepter.

| Exception | Quand elle est levee |
|---|---|
| `BulletJournalError` | Erreur generale de la bibliotheque, classe de base |
| `EntryNotFoundError` | Aucun identifiant ne correspond dans le journal |
| `EmptyNameError` | Le nom est absent, vide ou compose uniquement d'espaces |
| `InvalidDateError` | Une date est incoherente ou ne peut pas etre convertie |
| `InvalidStateTransitionError` | Une tache tente une transition interdite |
| `InvalidEntryTypeError` | Une operation propre aux taches est appelee sur une note ou un evenement |
| `DuplicateCollectionError` | Une collection portant deja ce nom est creee |
| `CollectionNotFoundError` | Une collection demandee n'existe pas |
| `PersistenceError` | Le fichier JSON ne peut pas etre lu ou ecrit |

## 5. Plan de travail

### Plan revise (5 decembre 2026)

Apres relecture du cahier des charges, le plan initial ci-dessous est
reordonne selon les niveaux du sujet : **un niveau 1 propre et complet vaut
mieux qu'un niveau 3 inacheve**. Rendu : **15 decembre 2026 a minuit**
(date la plus prudente du sujet), sous forme de depot GitHub **public**.

| Priorite | Contenu | Niveau du sujet | Echeance | Statut |
|---|---|---|---|---|
| P1 | `Note`, `Event`, test de la table des transitions | 1 | 7 dec. | Fait |
| P1 | Logging (fichiers debug et erreurs), nom barre pour une tache abandonnee | Exigence technique | 6 dec. | Fait |
| P1 | `BulletJournal` minimal : ajouter au jour, terminer, supprimer, lister les taches en cours | 1 | 7 dec. | Fait |
| P2 | `DailyLog`, `MonthlyLog`, migration jour/jour et mois/mois, affichage console avec symboles | 2 | 10 dec. | Fait |
| P2 | `environment.yml`, type hints complets, README installation et utilisation | Exigence technique | 10 dec. | Fait |
| P3 | Documentation Sphinx | Livrable | 12 dec. | Fait |
| P4 | Sauvegarde JSON, export Markdown, recherche | 3 | 14 dec. | JSON et recherche faits ; Markdown abandonne |
| P5 | Future Log, Index, Collections, CLI (PyPI non retenu) | 3 et bonus | 13 dec. | Future Log et CLI faits ; Collections en cours |
| - | Gel du code le 14 au soir, verification finale, depot public, envoi du lien | Livraison | 15 dec. | - |

Changements par rapport au plan initial : le logging passe de l'etape 8 a
la priorite 1 (exigence technique generale) ; `BulletJournal` devient
prioritaire car il conditionne le niveau 1 ; Future Log, Index et
Collections passent en dernier.

### Plan initial en 10 etapes

L'equipe comporte trois personnes. Chaque personne travaille sur une branche
separee. Les parties communes sont de petites tailles et fusionnees via une
Pull Request avant la suite.

| Etape | Travail | Branche proposee | Personne A | Personne B | Personne C |
|---|---|---|---|---|---|
| 1 | Initialiser le depot, README, configuration et conventions | `setup/project` | Responsable | Revue | Verification Git |
| 2 | Creer les exceptions et les classes de base | `feature/models-base` | Responsable | Revue | Tests des erreurs |
| 3 | Implementer Task, Event, Note et TaskState | `feature/entry-types` | Modeles | Tests du modele | Revue |
| 4 | Implementer DailyLog, MonthlyLog et BulletJournal | `feature/journal` | Journal | DailyLog | MonthlyLog |
| 5 | Implementer les transitions et les tests du cycle de vie | `feature/task-lifecycle` | Responsable | Tests du cycle de vie | Revue |
| 6 | Implementer la migration jour/mois | `feature/migration` | Migration journaliere | Migration mensuelle | Tests de migration |
| 7 | Ajouter FutureLog, Index, collections et recherche | `feature/organization` | Organization | Recherche | Tests organisation |
| 8 | Ajouter JSON, Markdown, logs et exceptions de persistance | `feature/persistence-display` | Persistance | Affichage | Tests techniques |
| 9 | Ajouter pytest, atteindre plus de 90 % de couverture et corriger les bugs | `test/coverage` | Tests metiers | Tests techniques | Suivi de couverture |
| 10 | Configurer CI, Sphinx, README final et verification complete | `docs/finalization` | CI | Sphinx et README | Revue globale |

### Organisation Git

- Une branche par fonctionnalite.
- Une Pull Request par branche, meme pour une petite equipe.
- Au moins une revue d'un autre membre avant la fusion.
- Ne jamais publier directement sur `main`.
- Fusionner les branches frequemment pour limiter les conflits.
- Ajouter un message clair, par exemple `feat: add task lifecycle`.

## 6. Initialisation de l'environnement

### Anaconda

```powershell
# Depuis le dossier du projet
conda create --name bullet-journal python=3.12 -y
conda activate bullet-journal
python -m pip install --upgrade pip
```

Pour installer les dependances apres leur creation :

```powershell
python -m pip install -r requirements.txt
```

### requirements.txt

La premiere version peut contenir les outils suivants :

```text
pytest
pytest-cov
flake8
flake8-docstrings
sphinx
```

`flake8-docstrings` impose les docstrings. Les bibliotheques necessaires au
fonctionnement du modele devront rester nulles ou tres limitees afin de garder
la bibliotheque simple.

### Initialiser Git

Le depot est deja initialise dans ce projet. Pour reproduire l'initialisation
sur une autre machine :

```powershell
git init
git add README.md
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/RezzagYoussouf/bullet_journal.git
git push -u origin main
```

### Configurer .gitignore

Ajouter un fichier `.gitignore` avec au minimum :

```text
.venv/
venv/
env/
__pycache__/
*.py[cod]
.pytest_cache/
.coverage
htmlcov/
build/
dist/
*.egg-info/
.ipynb_checkpoints/
.sphinx/
docs/_build/
*.log
.vscode/
.idea/
```

## 7. Avancement

| Etape | Statut | Contenu |
|---|---|---|
| 1 | Fait | README, modele objet, arborescence, plan de travail |
| 2 | Fait | Configuration (`pyproject.toml`, `requirements.txt`, `.gitignore`), exceptions, `Entry`, `TaskState`, tests |
| 3 | Fait | `Task`, `Note`, `Event` et leurs tests |
| 4 | Fait | `DailyLog`, `MonthlyLog`, `BulletJournal` (logs journaliers et mensuels) |
| 5 | Fait | Transitions et test des 25 cases de la table |
| 6 | Fait | Migration jour -> jour et mois -> mois |
| 7 | A faire | Voir le plan revise (section 5) |
| 8 | En cours | Logging, affichage console et JSON faits ; Markdown a faire |
| 9 | En continu | 241 tests, couverture actuelle : 100 % |
| 10 | En cours | CI, Sphinx, installation et utilisation faits ; verification finale a faire |

### Etape 2 : exceptions et classes de base (branche `etape2`)

- `exceptions.py` : les 9 exceptions du tableau de la section 4, toutes
  heritees de `BulletJournalError`.
- `models/state.py` : enumeration `TaskState`. Chaque etat expose son symbole
  via `TaskState.X.symbol` (`•`, `×`, `>`, `<` ; une tache abandonnee garde
  `•` et son nom est barre).
- `models/entry.py` : classe abstraite `Entry`.
  - identifiant `uuid4` ; l'egalite et le hachage reposent sur cet identifiant ;
  - nom obligatoire, nettoye des espaces, `EmptyNameError` sinon (aussi lors
    d'un renommage) ;
  - `created_at` automatique ;
  - `log_date` accepte une `date`, un `datetime` ou une chaine ISO
    `AAAA-MM-JJ`, `InvalidDateError` sinon (fonction `to_date`) ;
  - `to_symbol()` abstraite, `validate()`, `__str__` au format
    `symbole nom — description`.
- `tests/test_models.py` : 25 tests sur les exceptions, `TaskState` et `Entry`
  (couverture 100 %).
- `.flake8` : configuration du controle de style ; les modules encore vides
  ont une docstring indiquant l'etape ou ils seront implementes.

### Etape 3 : types d'entrees (branche `etape3`, poursuivie sur `etape5`)

Fait :

- `models/task.py` : classe `Task`. Etat initial `TODO`, etat en lecture
  seule (il ne changera que via `change_state()` a l'etape 5), signifiants
  `priority` (`*`) et `idea` (`!`), symbole selon l'etat.
  Affichage : `* • Acheter des fournitures — preparer la rentree`.
- `models/entry.py` : ajout de `signifiers()`, utilise par `__str__`.
- Tests de `Task` dans `tests/test_models.py`.

A faire par les autres membres, **sur la branche `etape5`** (elle contient
tout `etape3` et la CI ; les fichiers contiennent des commentaires
`TODO (camarade)` qui expliquent quoi faire) :

- [x] `models/note.py` : `to_symbol()` retourne `–`.
- [x] `models/event.py` : attributs `event_date` (par defaut la date du log)
  et `event_time` (facultatif, `time` ou `"HH:MM"`), `to_symbol()` retourne
  `○`.
- [x] Tests de `Note` et `Event` en bas de `tests/test_models.py`.

### Etape 5 : cycle de vie des taches (branche `etape5`)

L'etape 5 est traitee avant l'etape 4 : elle ne concerne que `Task` et peut
avancer pendant que `Note` et `Event` sont completes.

Fait :

- `models/state.py` : table `ALLOWED_TRANSITIONS` (section 2 du README),
  methode `TaskState.can_transition_to()`, ensemble `ACTIVE_STATES`.
- `models/task.py` :
  - `change_state(new_state)` : seule methode qui modifie l'etat ; leve
    `InvalidStateTransitionError` si la transition est interdite et
    `TypeError` si l'argument n'est pas un `TaskState` ;
  - raccourcis `complete()`, `migrate()`, `schedule()`, `cancel()` et
    `reopen()` (retour a `TODO`), qui passent tous par `change_state()` ;
  - propriete `is_active` : vraie pour une tache a faire ou planifiee.
- Rester dans le meme etat (par exemple appeler `complete()` deux fois) est
  permis et sans effet, conformement a la table.
- `tests/test_task_lifecycle.py` : raccourcis, etats finaux, cas d'erreur,
  scenario complet.

Exemple :

```python
from bullet_journal import Task

task = Task("Rendre le projet", priority=True)
task.schedule()      # * < Rendre le projet
task.complete()      # * × Rendre le projet
task.reopen()        # InvalidStateTransitionError : COMPLETED -> TODO
```

A faire par les autres membres :

- [x] Test parametre des 25 cases de la table des transitions en bas de
  `tests/test_task_lifecycle.py` (modele fourni en commentaire).

### Logging et symbole des taches abandonnees (branche `logging-symboles`)

Mise en conformite avec le cahier des charges :

- `logging_config.py` : `setup_logging(log_dir="logs")` cree deux fichiers,
  `debug.log` (tous les messages) et `errors.log` (ERROR et CRITICAL
  uniquement). La bibliotheque ne configure rien d'elle-meme (un
  `NullHandler` la rend silencieuse) : c'est l'application qui appelle
  `setup_logging()`.
- `Task` trace sa creation (DEBUG), chaque changement d'etat (INFO) et
  chaque transition interdite (ERROR).
- Les fichiers de logs font partie du rendu : `*.log` n'est plus ignore et
  `logs/` contient ceux produits par `examples/basic_usage.py`.
- Une tache abandonnee garde la puce `•` et son nom est barre
  (`Task.display_name()`, caractere Unicode U+0336).
- `InvalidEntryTypeError` herite de `InvalidStateTransitionError` : le sujet
  classe "migrer une note" parmi les transitions d'etat interdites.
- Tests : `tests/test_logging.py` et nouveaux cas dans
  `tests/test_task_lifecycle.py`.

```python
from bullet_journal import Task, setup_logging

setup_logging("logs")          # cree logs/debug.log et logs/errors.log
task = Task("Ranger")
task.cancel()
print(task)                    # • R̶a̶n̶g̶e̶r̶
```

### Etape 4 : DailyLog et BulletJournal (branches `feature/daily-log` et `feature/journal`)

- `journal/daily.py` : `DailyLog` (realise par un autre membre) : `add()`
  refuse une entree d'un autre jour et ignore les doublons, `remove()`,
  `active_tasks()`.
- `journal/journal.py` : `BulletJournal`, point d'entree de la
  bibliotheque. Les logs journaliers sont ranges dans un dictionnaire
  `date -> DailyLog`, crees au premier ajout.

| Methode | Role | Exigence du sujet |
|---|---|---|
| `add_task(name, description, day=None, priority, idea)` | Cree une tache dans le log du jour | Ajouter une tache au journal du jour |
| `add_entry(entry)` | Range n'importe quelle entree dans le log de sa date | Trois types d'entrees |
| `complete_task(entry_id)` | Termine une tache | Marquer une tache comme terminee |
| `remove_entry(entry_id)` | Supprime une entree et la retourne | Supprimer une tache |
| `active_tasks(day=None)` | Taches a faire ou planifiees, tout le journal ou un jour | Afficher les taches en cours |
| `get_entry(entry_id)`, `get_task(entry_id)` | Retrouve une entree par identifiant unique | Identifiant unique |
| `daily_log(day=None)`, `daily_logs` | Acces aux logs journaliers | Daily Logs (niveau 2) |

Erreurs : `EntryNotFoundError` (identifiant inconnu), `InvalidEntryTypeError`
(operation de tache sur une note ou un evenement),
`InvalidStateTransitionError` (par exemple terminer une tache abandonnee).
Chaque action est tracee dans les logs.

```python
from bullet_journal import BulletJournal

journal = BulletJournal()
pain = journal.add_task("Acheter du pain", "boulangerie")
journal.add_task("Seance de sport", priority=True)
journal.complete_task(pain.id)
for task in journal.active_tasks():
    print(task)                # * • Seance de sport
```

### Niveau 2 : repartition du travail

Des squelettes avec des commentaires `TODO (camarade)` ont ete ajoutes.
Chaque lot se fait sur sa propre branche, avec une PR vers `etape5`.

Lot A (Note, Event) :

- [x] `Note` et `Event` (voir etape 3 ci-dessus) et leurs tests.
- [x] `BulletJournal.add_note()` et `add_event()`, sur le modele de
  `add_task()`, avec leurs tests.

Lot B (MonthlyLog) :

- [x] `journal/monthly.py` : `MonthlyLog` (mois represente par son premier
  jour, `contains_date()`, `add()`, `remove()`, `active_tasks()`).
- [x] Tests dans `tests/test_monthly_log.py`.
- [x] `environment.yml` (environnement Anaconda).
- [x] Test des 25 cases de la table des transitions (voir etape 5).

Migration et logs mensuels dans `BulletJournal` :

- [x] Migration jour -> jour (la tache d'origine passe a `>`, une copie
  active est creee dans le log cible).
- [x] Migration mois -> mois : `BulletJournal.migrate_month()`.
- [x] Trois tests simples en bas de `tests/test_migration.py`.
- [x] `BulletJournal.monthly_log()` et rangement des entrees mensuelles.

Affichage console (`rendering/console.py`) :

- [x] `render_legend()` et `render_entries()` (modeles).
- [x] `render_daily_log()`, `render_monthly_log()`, `render_journal()`.
- [x] Tests en bas de `tests/test_console.py`.
- [x] Section « Affichage console » dans `examples/basic_usage.py`.

### Etape 6 : migration (branche `feature/migration`)

Migrer une tache non terminee, c'est la reporter dans un log plus recent :

1. une **copie** est creee dans le log cible : nouvel identifiant, etat
   `TODO`, memes nom, description et signifiants, et
   `copy.migrated_from == original.id` ;
2. l'**originale** reste dans son log avec le symbole `>` ; l'etat
   `MIGRATED` est definitif (voir la table des transitions).

| Fonction | Role |
|---|---|
| `services.migration.migrate_task(task, to_day)` | Migre une tache, retourne la copie |
| `services.migration.migrate_tasks(tasks, target_log, to_day)` | Migre un lot dans un log (tout ou rien) |
| `BulletJournal.migrate_task(entry_id, to_day=None)` | Migre une tache du journal (vers aujourd'hui par defaut) |
| `BulletJournal.migrate_day(from_day, to_day=None)` | Revue quotidienne : migre toutes les taches actives d'un jour |

Erreurs : `InvalidEntryTypeError` (note ou evenement),
`InvalidStateTransitionError` (tache terminee, abandonnee ou deja migree),
`InvalidDateError` (date cible qui n'est pas posterieure).

`migrate_tasks` accepte n'importe quel log ayant une methode `add()` : il
servira tel quel a la migration de mois en mois avec `MonthlyLog`.

```python
journal = BulletJournal()
pain = journal.add_task("Acheter du pain", day="2026-12-04")
journal.migrate_day("2026-12-04", "2026-12-05")
print(pain)                                   # > Acheter du pain
print(journal.active_tasks("2026-12-05")[0])  # • Acheter du pain
```

### Logs mensuels dans BulletJournal (branche `feature/monthly-journal`)

Une entree est rangee soit dans un log journalier, soit dans un log
mensuel. Les logs mensuels sont indexes par le premier jour du mois.

| Methode | Role |
|---|---|
| `monthly_log(month=None)`, `monthly_logs` | Acces aux logs mensuels (mois courant par defaut) |
| `add_monthly_task(name, ..., month=None)` | Cree une tache du mois, datee du 1er |
| `add_monthly_entry(entry)` | Range n'importe quelle entree dans le log de son mois |
| `migrate_month(from_month, to_month=None)` | Revue mensuelle : migre les taches actives vers le mois suivant |

`get_entry`, `remove_entry`, `complete_task`, `migrate_task` et
`active_tasks()` fonctionnent aussi sur les entrees mensuelles. Une tache
mensuelle peut etre migree vers un jour precis avec `migrate_task`.

```python
journal = BulletJournal()
loyer = journal.add_monthly_task("Payer le loyer", month="2026-12-01")
journal.migrate_month("2026-12-01", "2027-01-01")
print(loyer)                                          # > Payer le loyer
print(journal.monthly_log("2027-01-01").entries[0])   # • Payer le loyer
```

### Sauvegarde JSON (branche `feature/json`, niveau 3)

`persistence/json_storage.py` sauvegarde tout le journal dans un fichier
JSON lisible (`pickle` est interdit par le sujet) :

| Fonction | Role |
|---|---|
| `save_journal(journal, path)` ou `journal.save(path)` | Ecrit le journal (fichier temporaire puis renommage : une erreur n'abime pas l'ancienne sauvegarde) |
| `load_journal(path)` ou `BulletJournal.load(path)` | Recree le journal |
| `entry_to_dict` / `entry_from_dict` | Conversion d'une entree |
| `journal_to_dict` / `journal_from_dict` | Conversion du journal |

- Tout est conserve : type, identifiant, date de creation, etat,
  signifiants, `migrated_from`, date et heure des evenements, logs
  journaliers et mensuels.
- Au chargement, les validations des classes s'appliquent (nom vide,
  date invalide, etat inconnu...). Toute erreur (fichier absent, JSON
  invalide, mauvais format ou version) leve `PersistenceError` et est
  journalisee.
- Le format porte un nom et une version (`"format": "bullet_journal"`,
  `"version": 1`) pour pouvoir evoluer.
- Exemple de fichier : `examples/journal_exemple.json` (genere par
  `examples/basic_usage.py`).

### Recherche (branche `feature/search`, niveau 3)

`services/search.py` filtre les entrees ; `BulletJournal.search()` l'applique
a tout le journal (logs mensuels compris), dans l'ordre des dates.

| Fonction | Role |
|---|---|
| `journal.search(keyword="", entry_type=None)` | Entrees du journal qui correspondent |
| `journal.entries()` | Toutes les entrees du journal, par date |
| `search_entries(entries, keyword, entry_type)` | Filtre une liste d'entrees |
| `normalize(text)` | Texte sans accents ni majuscules (`"Réunion"` -> `"reunion"`) |

- Le mot-cle est cherche dans le nom **et** la description, sans tenir
  compte des majuscules ni des accents ; un mot-cle vide ne filtre rien.
- Les criteres se cumulent : `journal.search("pain", Task)`.
- Un critere du mauvais type leve `TypeError`.

A faire par les autres membres :

- [ ] Filtre par etat (`state=TaskState.COMPLETED`...) dans
  `search_entries` et `BulletJournal.search`.
- [ ] Ses tests en bas de `tests/test_search.py`.

### Fin du niveau 3 : repartition (12 decembre)

Des squelettes avec des commentaires `TODO (camarade)` ont ete ajoutes.

- [ ] Export Markdown : `rendering/markdown.py` et `tests/test_markdown.py`.
- [ ] `Collection` et `Index` : `journal/collection.py`, `journal/index.py`
  et `tests/test_collections.py`.
- [x] Future Log : `journal/future.py` et integration dans `BulletJournal`.
- [ ] Collections dans `BulletJournal` et dans la sauvegarde JSON.
- [x] Interface en ligne de commande.

La publication sur PyPI (bonus) n'est pas retenue par le groupe.

### Future Log (branche `feature/future-log`, niveau 3)

`journal/future.py` : `FutureLog` range les entrees des mois a venir par
mois (premier jour du mois). Un mois passe est refuse.

| Methode de `BulletJournal` | Role |
|---|---|
| `future_log` | Le `FutureLog` du journal (`months`, `entries`, `entries_for(month)`) |
| `add_future_task(name, month, ...)` | Tache prevue pour un mois, datee du 1er |
| `add_future_entry(entry)` | N'importe quelle entree, gardee sous le mois de sa date |
| `pull_future(month=None)` | Debut de mois : reporte les entrees prevues dans le log mensuel |

Les entrees du Future Log sont trouvees par `get_entry`, `remove_entry`,
`complete_task`, `search` et `active_tasks`, et sont sauvegardees en JSON
(cle `"future_log"`). Un mois devenu passe depuis la sauvegarde se
recharge sans erreur.

### Ligne de commande (branche `feature/cli`, bonus)

`cli.py` (lance par `python -m bullet_journal` ou, apres
`pip install -e .`, par `bullet-journal`) charge le journal depuis un
fichier JSON (`-f`, defaut `journal.json`), execute la commande et
sauvegarde si le journal a change.

| Commande | Role |
|---|---|
| `add NOM [-d DESC] [--day J] [--priority] [--idea]` | Ajouter une tache |
| `note NOM`, `event NOM [--date J] [--time HH:MM]` | Ajouter une note, un evenement |
| `list [--ids] [--legend]` | Afficher le journal |
| `todo [--day J]` | Taches en cours |
| `done ID`, `cancel ID`, `remove ID` | Terminer, abandonner, supprimer (debut de l'identifiant) |
| `migrate DE [VERS]` | Migrer les taches actives d'un jour |
| `search [MOT] [--type task/note/event]` | Chercher |

Une erreur de la bibliotheque affiche `Erreur : ...` et retourne le code 1 ;
des arguments invalides retournent le code 2 (`argparse`).

### Integration continue (avancee depuis l'etape 10)

`.github/workflows/ci.yml` s'execute a chaque push et a chaque Pull Request,
avec Python 3.10 et 3.12 : installation de `requirements.txt`, `flake8`,
`pytest` avec la couverture, puis construction de la documentation Sphinx
(un avertissement fait echouer la CI, par exemple une docstring mal
formee). Une PR ne doit etre fusionnee que si la CI est verte.

### Documentation Sphinx et annotations de type

- `docs/` : `conf.py` (autodoc, napoleon pour les sections `Raises:`,
  viewcode), `utilisation.rst`, `concepts.rst` (symboles, table des
  transitions, migration) et `api.rst` (reference generee depuis les
  docstrings).
- Toutes les fonctions publiques sont annotees. L'alias
  `DateLike = date | datetime | str` (dans `models/entry.py`) designe
  toute valeur acceptee comme date.

### Lancer les tests

```powershell
python -m pytest
```

Verifier le style (PEP 8 et docstrings) :

```powershell
python -m flake8
```

Si un plugin pytest installe globalement provoque une erreur (par exemple
`pytest-flask`), le desactiver : `python -m pytest -p no:flask`.

## Prochaine etape

Filtre de recherche par etat (camarades), puis verification finale du
rendu avant le gel du 14 : clone propre, README, logs, depot public.
