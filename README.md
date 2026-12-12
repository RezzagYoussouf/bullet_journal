# Bullet Journal Python

Bibliotheque Python, sans interface graphique, pour gerer un Bullet Journal :
taches, evenements et notes, ranges dans des logs journaliers, mensuels et
futurs, avec le cycle de vie des taches, la migration, les symboles de la
methode, la recherche et la sauvegarde JSON. Une interface en ligne de
commande est fournie en bonus.

Projet de groupe CY Tech (3 personnes), decembre 2026.

| | |
|---|---|
| Niveau 1 | Complet |
| Niveau 2 | Complet |
| Niveau 3 | Future Log, recherche, JSON faits ; voir [Avancement](#7-avancement) |
| Tests | pytest, couverture superieure a 90 % (100 % hors squelettes) |
| Qualite | PEP 8 et docstrings (flake8), annotations de type, CI GitHub Actions |
| Documentation | Sphinx (`docs/`) |

## Sommaire

1. [Installation](#1-installation)
2. [Utilisation](#2-utilisation)
3. [Documentation](#3-documentation)
4. [Concepts : symboles et cycle de vie](#4-concepts--symboles-et-cycle-de-vie)
5. [Modele objet](#5-modele-objet)
6. [Fonctionnalites](#6-fonctionnalites)
7. [Avancement](#7-avancement)
8. [Qualite et exigences techniques](#8-qualite-et-exigences-techniques)
9. [Arborescence](#9-arborescence)
10. [Organisation du travail](#10-organisation-du-travail)

## 1. Installation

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

Verifier l'installation :

```powershell
python -m pytest
python examples/basic_usage.py
```

Si un plugin pytest installe globalement provoque une erreur (par exemple
`pytest-flask`), le desactiver : `python -m pytest -p no:flask`.

## 2. Utilisation

### Bibliotheque

```python
from bullet_journal import BulletJournal, BulletJournalError, Task, setup_logging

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

# Niveau 3 : Future Log, recherche et sauvegarde JSON
journal.add_future_task("Renouveler le passeport", month="2027-03-01")
journal.search("pain", Task)   # nom ou description, sans accents
journal.save("mon_journal.json")
journal = BulletJournal.load("mon_journal.json")

# Toutes les erreurs heritent de BulletJournalError
try:
    journal.complete_task("identifiant-inconnu")
except BulletJournalError as error:
    print(error)
```

Les entrees sont designees par leur identifiant unique (`entry.id`) : deux
taches peuvent porter le meme nom. L'exemple complet
[`examples/basic_usage.py`](examples/basic_usage.py) montre toutes les
fonctionnalites.

### Ligne de commande (bonus)

Le journal est garde dans `journal.json` (option `-f` pour un autre
fichier). Apres `pip install -e .`, la commande `bullet-journal` equivaut a
`python -m bullet_journal`.

```powershell
python -m bullet_journal add "Acheter du pain" --priority
python -m bullet_journal event "Cours de Python" --time 14:00
python -m bullet_journal list --ids
python -m bullet_journal done 3f2a        # debut de l'identifiant
python -m bullet_journal todo
python -m bullet_journal search pain --type task
python -m bullet_journal migrate 2026-12-11
python -m bullet_journal --help           # toutes les commandes
```

## 3. Documentation

La documentation Sphinx (installation, concepts, reference de l'API tiree
des docstrings) se genere avec :

```powershell
python -m sphinx -b html docs docs/_build/html
```

puis ouvrir `docs/_build/html/index.html`. La CI la reconstruit a chaque
push : un avertissement (docstring mal formee...) fait echouer la CI.

## 4. Concepts : symboles et cycle de vie

### Symboles

| Element | Symbole |
|---|---|
| Tache a faire | `•` |
| Tache terminee | `×` |
| Tache migree | `>` |
| Tache planifiee | `<` |
| Tache abandonnee | `•` et nom barre, par exemple `• A̶p̶p̶r̶e̶n̶d̶r̶e̶` |
| Evenement | `○` |
| Note | `–` |
| Priorite (signifiant) | `*` |
| Idee (signifiant) | `!` |

Affichage : `* • Acheter des fournitures — preparer la rentree`.

### Transitions autorisees pour une tache

Une tache commence a l'etat `TODO`. Son etat ne change qu'a travers
`Task.change_state()` (ou ses raccourcis `complete`, `migrate`, `schedule`,
`cancel`, `reopen`), qui applique cette table. Rester dans le meme etat est
toujours permis (sans effet).

| Etat actuel | Vers TODO | Vers COMPLETED | Vers MIGRATED | Vers SCHEDULED | Vers ABANDONED |
|---|---|---|---|---|---|
| TODO | autorise | autorise | autorise | autorise | autorise |
| COMPLETED | interdit | autorise | interdit | interdit | interdit |
| MIGRATED | interdit | interdit | autorise | interdit | interdit |
| SCHEDULED | autorise | autorise | autorise | autorise | autorise |
| ABANDONED | interdit | interdit | interdit | interdit | autorise |

Pourquoi :

- Une tache terminee ne peut pas etre remise en attente ou migree :
  terminer est une finalisation historique.
- Une tache abandonnee ne peut ni etre terminee, ni migree, ni planifiee.
- Une tache migree est definitive : migrer cree une **copie** active dans
  le log cible (c'est elle qui sera terminee ou abandonnee) et l'originale
  garde le symbole `>` comme trace.
- Une tache planifiee peut revenir a faire, etre terminee, migree ou
  abandonnee.

Une transition interdite leve `InvalidStateTransitionError`. Les 25 cases
de la table sont verifiees par un test parametre, ecrit a partir de ce
README et non du code.

### Evenements et notes

Les evenements et les notes n'ont pas de `TaskState` : on peut les ajouter,
modifier et supprimer, mais pas les terminer, migrer, planifier ou
abandonner. Une telle operation leve `InvalidEntryTypeError` (sous-classe de
`InvalidStateTransitionError`, car le sujet classe « migrer une note » parmi
les transitions interdites).

## 5. Modele objet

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
        +to_symbol()* str
        +signifiers() str
        +display_name() str
    }

    class Task {
        +TaskState state
        +bool priority
        +bool idea
        +str migrated_from
        +bool is_active
        +change_state(new_state)
        +complete() / migrate() / schedule() / cancel() / reopen()
    }

    class Event {
        +date event_date
        +time event_time
    }

    class Note

    class TaskState {
        <<enumeration>>
        TODO
        COMPLETED
        MIGRATED
        SCHEDULED
        ABANDONED
        +symbol str
        +can_transition_to(state) bool
    }

    class BulletJournal {
        +future_log FutureLog
        +add_task() / add_note() / add_event()
        +complete_task(id) / remove_entry(id) / get_entry(id)
        +active_tasks(day)
        +daily_log(day) / monthly_log(month)
        +migrate_task(id, day) / migrate_day() / migrate_month()
        +add_future_task() / pull_future(month)
        +search(keyword, entry_type)
        +save(path) / load(path)
    }

    class DailyLog {
        +date date
        +list~Entry~ entries
        +add(entry) / remove(id) / active_tasks()
    }

    class MonthlyLog {
        +date month
        +list~Entry~ entries
        +add(entry) / remove(id) / active_tasks()
    }

    class FutureLog {
        +list~date~ months
        +add(entry) / entries_for(month) / pop_month(month)
    }

    class Index {
        +create(name) / get(name) / delete(name)
        +names() list~str~
    }

    class Collection {
        +str name
        +list~Entry~ entries
        +add(entry) / remove(id)
    }

    Entry <|-- Task
    Entry <|-- Event
    Entry <|-- Note
    Task --> TaskState
    BulletJournal *-- DailyLog
    BulletJournal *-- MonthlyLog
    BulletJournal *-- FutureLog
    BulletJournal ..> Index : a brancher
    Index o-- Collection
    Collection o-- Entry
    DailyLog o-- Entry
    MonthlyLog o-- Entry
    FutureLog o-- Entry
```

### Role des classes

- `Entry` : classe de base abstraite des trois types d'entrees.
  Identifiant, nom obligatoire, description, date de creation automatique,
  date du log. `to_symbol()` est abstraite : chaque type impose son symbole.
- `Task`, `Event`, `Note` : les trois types d'entrees. `Task` porte un
  `TaskState` (une enumeration plutot que des chaines libres) et les
  signifiants `priority` (`*`) et `idea` (`!`).
- `BulletJournal` : point d'entree de la bibliotheque. Il range chaque
  entree dans un log et delegue aux classes specialisees.
- `DailyLog`, `MonthlyLog`, `FutureLog` : organisation dans le temps (un
  jour, un mois repere par son premier jour, les mois a venir).
- `Collection` et `Index` : listes thematiques retrouvees par leur nom.
- Services sans etat : `services/migration.py` (migration),
  `services/search.py` (recherche), `persistence/json_storage.py` (JSON),
  `rendering/console.py` et `rendering/markdown.py` (affichage).

### Choix importants

- Identifiant unique `uuid4` : l'egalite et le hachage d'une entree
  reposent sur lui, pas sur le nom.
- Les dates sont des objets `date` ; une chaine ISO `AAAA-MM-JJ` est
  convertie a l'entree (`to_date`), sinon `InvalidDateError`. L'alias
  `DateLike = date | datetime | str` designe toute valeur acceptee.
- Un nom vide ou compose d'espaces est refuse, aussi lors d'un renommage.
- L'etat d'une tache est en lecture seule : seul `change_state()` le
  modifie, et tous les raccourcis passent par lui.
- Les logs sont ranges dans des dictionnaires indexes par date : acces
  immediat, crees au premier besoin.
- Pas de `pickle` (interdit par le sujet) : sauvegarde en JSON lisible et
  versionne.

## 6. Fonctionnalites

### Journal et logs (niveaux 1 et 2)

| Methode de `BulletJournal` | Role | Exigence du sujet |
|---|---|---|
| `add_task(name, description, day, priority, idea)` | Tache dans le log du jour | Ajouter une tache au journal du jour |
| `add_note(...)`, `add_event(..., event_date, event_time)`, `add_entry(entry)` | Notes, evenements, toute entree | Trois types d'entrees |
| `complete_task(id)` | Terminer une tache | Marquer une tache comme terminee |
| `remove_entry(id)` | Supprimer une entree | Supprimer une tache |
| `active_tasks(day=None)` | Taches a faire ou planifiees | Afficher les taches en cours |
| `get_entry(id)`, `get_task(id)` | Retrouver par identifiant | Identifiant unique |
| `daily_log(day)`, `daily_logs` | Logs journaliers | Daily Log |
| `monthly_log(month)`, `monthly_logs`, `add_monthly_task`, `add_monthly_entry` | Logs mensuels | Monthly Log |

### Migration (niveau 2)

Migrer une tache active, c'est la reporter dans un log plus recent : une
**copie** (nouvel identifiant, etat `TODO`, memes nom, description et
signifiants, `migrated_from` = identifiant de l'originale) est creee dans
le log cible, et l'**originale** passe a `>`.

| Methode | Role |
|---|---|
| `migrate_task(id, to_day=None)` | Migrer une tache (vers aujourd'hui par defaut) |
| `migrate_day(from_day, to_day=None)` | Revue quotidienne : toutes les taches actives d'un jour |
| `migrate_month(from_month, to_month=None)` | Revue mensuelle |

Une date cible qui n'est pas posterieure leve `InvalidDateError`. Une
migration groupee est « tout ou rien ».

### Future Log (niveau 3)

`add_future_task(name, month)` et `add_future_entry(entry)` rangent une
entree sous un mois a venir (un mois passe est refuse). `pull_future(month)`
la reporte dans le log mensuel quand le mois arrive.

### Recherche (niveau 3)

`journal.search(keyword="", entry_type=None)` cherche dans le nom et la
description, sans tenir compte des majuscules ni des accents (`"reunion"`
trouve `"Réunion"`), sur tout le journal, dans l'ordre des dates. Les
criteres se cumulent : `journal.search("pain", Task)`.

### Sauvegarde JSON (niveau 3)

`journal.save(path)` et `BulletJournal.load(path)` conservent tout : types,
identifiants, dates de creation, etats, signifiants, liens de migration,
logs journaliers, mensuels et futurs. L'ecriture passe par un fichier
temporaire (une erreur n'abime pas l'ancienne sauvegarde) ; au chargement,
les validations des classes s'appliquent. Toute erreur leve
`PersistenceError`. Exemple de fichier :
[`examples/journal_exemple.json`](examples/journal_exemple.json).

### Affichage

`rendering/console.py` : `render_legend()`, `render_daily_log()`,
`render_monthly_log()`, `render_journal()` retournent le texte a afficher
avec les symboles. `rendering/markdown.py` : export Markdown (voir
[Avancement](#7-avancement)).

## 7. Avancement

### Par niveau du sujet

| Niveau | Fonctionnalite | Etat |
|---|---|---|
| 1 | Ajouter une tache au journal du jour, terminer, supprimer, taches en cours | Fait |
| 1 | Cycle de vie des taches et table des transitions | Fait |
| 1 | Trois types d'entrees : tache, evenement, note | Fait |
| 2 | Daily Log et Monthly Log | Fait |
| 2 | Migration jour -> jour et mois -> mois | Fait |
| 2 | Signifiants et affichage avec les symboles | Fait |
| 3 | Future Log | Fait |
| 3 | Recherche | Fait (filtre par etat en cours) |
| 3 | Sauvegarde JSON | Fait |
| 3 | Export Markdown | En cours |
| 3 | Index et Collections | En cours |
| 3 | Couverture de tests superieure a 90 % | Fait |
| Bonus | Interface en ligne de commande | Fait |
| Bonus | Publication sur PyPI | Non retenu par le groupe |

### Taches restantes (avant le gel du code, le 14 decembre)

Les fichiers concernes contiennent des commentaires `TODO (camarade)`.

- [ ] Filtre de recherche par etat (`state=TaskState.COMPLETED`) dans
  `services/search.py` et `BulletJournal.search`, avec ses tests.
- [ ] Export Markdown : `rendering/markdown.py` et `tests/test_markdown.py`.
- [ ] `Collection` et `Index` : `journal/collection.py`, `journal/index.py`
  et `tests/test_collections.py`.
- [ ] Collections dans `BulletJournal` et dans la sauvegarde JSON.
- [ ] Verification finale sur un clone propre du depot.

## 8. Qualite et exigences techniques

| Exigence | Mise en oeuvre |
|---|---|
| Logging (fichier de debug et fichier d'erreurs) | `setup_logging(log_dir)` cree `debug.log` (tout) et `errors.log` (erreurs). La bibliotheque est silencieuse tant que l'application ne l'appelle pas (`NullHandler`). Seuls les noms de fichiers sont journalises, jamais les chemins complets. Les logs livres dans `logs/` sont produits par `examples/basic_usage.py`. |
| Exceptions personnalisees | Voir le tableau ci-dessous |
| Annotations de type | Toutes les fonctions publiques |
| PEP 8 et docstrings | `python -m flake8` (flake8-docstrings, 79 colonnes ; D401 ignore car les docstrings sont en francais) |
| Tests | `python -m pytest --cov=bullet_journal` |
| Documentation | Sphinx (autodoc, napoleon, viewcode) |
| Environnement | `environment.yml` (Anaconda) et `requirements.txt` |
| Integration continue | `.github/workflows/ci.yml` a chaque push et Pull Request, Python 3.10 et 3.12 : flake8, pytest avec couverture, Sphinx avec avertissements bloquants |

### Exceptions

Toutes heritent de `BulletJournalError`, ce qui permet de les intercepter
ensemble.

| Exception | Quand elle est levee |
|---|---|
| `BulletJournalError` | Classe de base |
| `EntryNotFoundError` | Aucune entree ne porte cet identifiant |
| `EmptyNameError` | Nom absent, vide ou compose uniquement d'espaces |
| `InvalidDateError` | Date invalide, ou migration vers une date non posterieure |
| `InvalidStateTransitionError` | Transition interdite pour une tache |
| `InvalidEntryTypeError` | Operation de tache sur une note ou un evenement |
| `DuplicateCollectionError` | Une collection porte deja ce nom |
| `CollectionNotFoundError` | La collection demandee n'existe pas |
| `PersistenceError` | Fichier de sauvegarde illisible, invalide ou impossible a ecrire |

## 9. Arborescence

```text
projet_python_cy/
|-- README.md, LICENSE
|-- pyproject.toml              Paquet, pytest, commande bullet-journal
|-- requirements.txt            Dependances (pip)
|-- environment.yml             Environnement Anaconda
|-- .flake8                     Regles de style
|-- .github/workflows/ci.yml    Integration continue
|-- src/bullet_journal/
|   |-- __init__.py             API publique du paquet
|   |-- __main__.py             python -m bullet_journal
|   |-- cli.py                  Ligne de commande
|   |-- exceptions.py           Exceptions personnalisees
|   |-- logging_config.py       setup_logging
|   |-- models/                 entry.py, task.py, event.py, note.py, state.py
|   |-- journal/                journal.py (BulletJournal), daily.py,
|   |                           monthly.py, future.py, collection.py, index.py
|   |-- services/               migration.py, search.py
|   |-- persistence/            json_storage.py
|   `-- rendering/              console.py, markdown.py
|-- tests/                      Un fichier de tests par module
|-- docs/                       Sphinx : conf.py, index, utilisation,
|                               concepts, api
|-- examples/                   basic_usage.py, journal_exemple.json
`-- logs/                       debug.log et errors.log (livrables)
```

Le layout `src/` separe le code importable des tests et de la
documentation.

## 10. Organisation du travail

### Methode

- Une branche par fonctionnalite et une Pull Request par branche, relue
  par un autre membre.
- `etape5` sert de branche d'integration ; elle est fusionnee dans `main`
  a la fin de chaque niveau.
- Une PR n'est fusionnee que si la CI est verte.
- Les taches les plus simples ont ete preparees sous forme de squelettes
  (signatures, docstrings, commentaires `TODO (camarade)`, liste des cas de
  test) pour repartir le travail.

### Plan de travail

Le plan initial en 10 etapes (une par grande partie du sujet) a ete
reordonne le 5 decembre selon les niveaux du sujet : **un niveau 1 propre
et complet vaut mieux qu'un niveau 3 inacheve**. Le logging est passe en
priorite 1 (exigence technique generale) et Future Log, Index et
Collections en dernier.

| Priorite | Contenu | Echeance | Etat |
|---|---|---|---|
| P1 | Entrees, cycle de vie, logging, `BulletJournal` (niveau 1) | 7 dec. | Fait |
| P2 | Daily et Monthly Logs, migration, affichage console (niveau 2), environnement, annotations de type | 10 dec. | Fait |
| P3 | Documentation Sphinx, README d'installation et d'utilisation | 12 dec. | Fait |
| P4 | Sauvegarde JSON, recherche, export Markdown (niveau 3) | 13 dec. | JSON et recherche faits |
| P5 | Future Log, Index, Collections (niveau 3), ligne de commande (bonus) | 13 dec. | Future Log et CLI faits |
| - | Gel du code, verification finale, depot public | 14 dec. | - |

### Repartition

| Membre | Contributions principales |
|---|---|
| Youssouf | Modele (`Entry`, `Task`, cycle de vie), logging, `BulletJournal`, migration, logs mensuels, Future Log, JSON, recherche, ligne de commande, Sphinx, CI |
| deusyg | `DailyLog`, `Note`, `Event`, ajout des notes et evenements au journal, affichage console, tests de migration |
| Souad | `MonthlyLog`, `environment.yml`, test de la table des transitions |
