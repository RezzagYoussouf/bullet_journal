"""Tests de la recherche (niveau 3)."""

from datetime import date

import pytest

from bullet_journal import BulletJournal, Event, Note, Task
from bullet_journal.services.search import matches, normalize, search_entries

DAY = date(2026, 12, 5)


@pytest.fixture
def journal():
    """Journal avec des entrees variees sur plusieurs jours et un mois."""
    journal = BulletJournal()
    journal.add_task("Acheter du pain", "boulangerie", day="2026-12-06")
    journal.add_event("Réunion d'équipe", "salle B", day=DAY)
    journal.add_note("Idée de cadeau", "un livre de PAIN d'épices", day=DAY)
    journal.add_monthly_task("Payer le loyer", month=DAY)
    return journal


# --- Fonctions de base ------------------------------------------------------


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Réunion", "reunion"),
        ("ÉTÉ", "ete"),
        ("Noël", "noel"),
        ("deja", "deja"),
    ],
)
def test_normalize(text, expected):
    """Les accents et les majuscules sont ignores."""
    assert normalize(text) == expected


@pytest.mark.parametrize(
    "keyword, expected",
    [
        ("pain", True),          # dans le nom
        ("BOULANGERIE", True),   # dans la description, en majuscules
        ("  pain  ", True),      # espaces autour ignores
        ("piscine", False),
    ],
)
def test_matches(keyword, expected):
    """Le mot-cle est cherche dans le nom et la description."""
    task = Task("Acheter du pain", "boulangerie")
    assert matches(task, keyword) is expected


# --- search_entries ---------------------------------------------------------


def test_search_by_keyword_keeps_order():
    """Les resultats gardent l'ordre des entrees donnees."""
    a, b, c = Task("pain"), Note("autre"), Event("pain perdu")
    assert search_entries([a, b, c], "pain") == [a, c]


def test_empty_keyword_keeps_everything():
    """Un mot-cle vide ou blanc ne filtre rien."""
    entries = [Task("a"), Note("b")]
    assert search_entries(entries) == entries
    assert search_entries(entries, "   ") == entries


def test_search_by_type():
    """Le filtre par type ne garde que ce type."""
    task, note, event = Task("x"), Note("x"), Event("x")
    assert search_entries([task, note, event], entry_type=Note) == [note]


def test_keyword_and_type_combined():
    """Les criteres se cumulent."""
    pain_task, pain_note = Task("pain"), Note("pain")
    found = search_entries([pain_task, pain_note, Task("lait")], "pain", Task)
    assert found == [pain_task]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"keyword": 42},
        {"keyword": None},
        {"entry_type": str},
        {"entry_type": "Task"},
    ],
)
def test_invalid_criteria_raise(kwargs):
    """Un critere du mauvais type leve TypeError."""
    with pytest.raises(TypeError):
        search_entries([Task("x")], **kwargs)


# --- BulletJournal ----------------------------------------------------------


def test_entries_in_date_order(journal):
    """entries() parcourt tout le journal, mensuel compris, par date."""
    names = [entry.name for entry in journal.entries()]
    assert names == [
        "Payer le loyer",
        "Réunion d'équipe",
        "Idée de cadeau",
        "Acheter du pain",
    ]


def test_journal_search_keyword(journal):
    """Le mot-cle trouve le nom comme la description, sans accents."""
    names = [entry.name for entry in journal.search("pain")]
    assert names == ["Idée de cadeau", "Acheter du pain"]
    assert [e.name for e in journal.search("reunion")] == ["Réunion d'équipe"]


def test_journal_search_type(journal):
    """Le filtre par type fonctionne sur tout le journal."""
    tasks = journal.search(entry_type=Task)
    assert [t.name for t in tasks] == ["Payer le loyer", "Acheter du pain"]


def test_journal_search_no_result(journal):
    """Une recherche sans resultat retourne une liste vide."""
    assert journal.search("piscine") == []
    assert BulletJournal().search("pain") == []


# --- A completer ------------------------------------------------------------
# TODO (camarade) : tests du filtre par etat (~15 min), une fois le
# parametre ``state`` ajoute (voir le TODO dans services/search.py) :
#   - search_entries([todo, done], state=TaskState.COMPLETED) == [done]
#     (done = une tache sur laquelle on a appele complete())
#   - le filtre par etat exclut les notes et les evenements
#   - mot-cle + etat se cumulent : "pain" et TaskState.TODO
#   - state="completed" (une chaine) leve TypeError
#   - journal.search(state=TaskState.MIGRATED) trouve la tache d'origine
#     apres un journal.migrate_task(...)
