"""Tests des exceptions, de TaskState et de la classe de base Entry."""

from datetime import date, datetime

import pytest

from bullet_journal import exceptions as exc
from bullet_journal.models import Entry, TaskState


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
