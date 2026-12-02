"""Tests des exceptions, de TaskState et de la classe de base Entry."""

from datetime import date, datetime

import pytest

from bullet_journal import exceptions as exc
from bullet_journal.models import Entry, Task, TaskState


@pytest.mark.parametrize(
    "error",
    [
        exc.EntryNotFoundError,
        exc.EmptyNameError,
        exc.InvalidDateError,
        exc.InvalidStateTransitionError,
        exc.InvalidEntryTypeError,
        exc.DuplicateCollectionError,
        exc.CollectionNotFoundError,
        exc.PersistenceError,
    ],
)
def test_exceptions_inherit_from_base(error):
    """Chaque exception herite de BulletJournalError."""
    assert issubclass(error, exc.BulletJournalError)
    with pytest.raises(exc.BulletJournalError):
        raise error("boom")


def test_task_state_symbols():
    """Chaque etat expose son symbole."""
    assert TaskState.TODO.symbol == "•"
    assert TaskState.COMPLETED.symbol == "×"
    assert TaskState.MIGRATED.symbol == ">"
    assert TaskState.SCHEDULED.symbol == "<"
    assert len(TaskState) == 5


def test_entry_is_abstract():
    """Entry ne peut pas etre instanciee directement."""
    with pytest.raises(TypeError):
        Entry("x")


def test_entry_defaults(dummy_entry_cls):
    """Les valeurs par defaut sont correctes et le nom est nettoye."""
    entry = dummy_entry_cls("  Acheter du pain  ")
    assert entry.name == "Acheter du pain"
    assert entry.description == ""
    assert entry.log_date == date.today()
    assert isinstance(entry.created_at, datetime)


def test_entries_have_unique_ids(dummy_entry_cls):
    """Deux entrees de meme nom restent distinctes."""
    a = dummy_entry_cls("Meme nom")
    b = dummy_entry_cls("Meme nom")
    assert a.id != b.id
    assert a != b
    assert a == a
    assert len({a, b}) == 2
    assert a != "Meme nom"
    assert a.__eq__("Meme nom") is NotImplemented


@pytest.mark.parametrize("bad_name", ["", "   ", None, 42])
def test_empty_name_rejected(dummy_entry_cls, bad_name):
    """Un nom vide ou non textuel est refuse."""
    with pytest.raises(exc.EmptyNameError):
        dummy_entry_cls(bad_name)


def test_rename_to_empty_rejected(dummy_entry_cls):
    """Renommer avec un nom vide echoue sans modifier l'entree."""
    entry = dummy_entry_cls("ok")
    with pytest.raises(exc.EmptyNameError):
        entry.name = "  "
    assert entry.name == "ok"


@pytest.mark.parametrize(
    "value, expected",
    [
        ("2026-12-02", date(2026, 12, 2)),
        (date(2026, 1, 5), date(2026, 1, 5)),
        (datetime(2026, 3, 4, 10, 30), date(2026, 3, 4)),
    ],
)
def test_log_date_conversion(dummy_entry_cls, value, expected):
    """Les dates texte et datetime sont converties en date."""
    assert dummy_entry_cls("x", log_date=value).log_date == expected


@pytest.mark.parametrize("bad_date", ["2026-13-01", "demain", 20261202])
def test_invalid_log_date(dummy_entry_cls, bad_date):
    """Une date invalide leve InvalidDateError."""
    with pytest.raises(exc.InvalidDateError):
        dummy_entry_cls("x", log_date=bad_date)


def test_str_and_repr(dummy_entry_cls):
    """L'affichage utilise le symbole, le nom et la description."""
    entry = dummy_entry_cls("Nom", "detail", log_date="2026-12-02")
    assert str(entry) == "? Nom — detail"
    assert str(dummy_entry_cls("Nom")) == "? Nom"
    assert "DummyEntry" in repr(entry)
    assert "2026-12-02" in repr(entry)


def test_validate(dummy_entry_cls):
    """La methode validate detecte un etat interne incoherent."""
    entry = dummy_entry_cls("ok")
    entry.validate()
    entry._name = " "
    with pytest.raises(exc.EmptyNameError):
        entry.validate()


# --- Task -----------------------------------------------------------------


def test_task_defaults():
    """Une tache commence a faire, sans signifiant."""
    task = Task("Reviser")
    assert task.state is TaskState.TODO
    assert task.priority is False
    assert task.idea is False
    assert task.to_symbol() == "•"
    assert str(task) == "• Reviser"


def test_task_inherits_entry_validation():
    """Task applique les memes regles que Entry."""
    with pytest.raises(exc.EmptyNameError):
        Task("  ")
    with pytest.raises(exc.InvalidDateError):
        Task("x", log_date="pas une date")


def test_task_state_is_read_only():
    """L'etat ne peut pas etre modifie directement."""
    task = Task("x")
    with pytest.raises(AttributeError):
        task.state = TaskState.COMPLETED


@pytest.mark.parametrize(
    "priority, idea, expected",
    [
        (True, False, "* • Acheter des fournitures — preparer la rentree"),
        (False, True, "! • Acheter des fournitures — preparer la rentree"),
        (True, True, "*! • Acheter des fournitures — preparer la rentree"),
    ],
)
def test_task_display_with_signifiers(priority, idea, expected):
    """Les signifiants * et ! precedent le symbole."""
    task = Task(
        "Acheter des fournitures",
        "preparer la rentree",
        priority=priority,
        idea=idea,
    )
    assert str(task) == expected


def test_task_symbol_follows_state():
    """Le symbole affiche correspond a l'etat courant."""
    task = Task("x")
    task._state = TaskState.COMPLETED
    assert task.to_symbol() == "×"


# --- Note et Event --------------------------------------------------------
# TODO (camarade) : ecrire les tests de Note et Event une fois les classes
# implementees, par exemple :
#   - Note("x").to_symbol() == "–" et str(Note("a", "b")) == "– a — b"
#   - Note herite des validations (nom vide -> EmptyNameError)
#   - Event("x").to_symbol() == "○"
#   - Event sans event_date -> event_date == log_date
#   - Event(event_date="2026-12-24") -> date(2026, 12, 24)
#   - Event(event_time="14:30") -> time(14, 30) ; event_time None accepte
#   - Event(event_time="25:00") ou event_time=42 -> InvalidDateError
