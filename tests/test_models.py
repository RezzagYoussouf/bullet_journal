"""Tests des exceptions, de TaskState et de la classe de base Entry."""

from datetime import date, datetime, time

import pytest

from bullet_journal import exceptions as exc
from bullet_journal.models import Entry, Task, TaskState
from bullet_journal.models.event import Event
from bullet_journal.models.note import Note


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
    task.complete()
    assert task.to_symbol() == "×"


# --- Note et Event --------------------------------------------------------


def test_note_symbol():
    """Une note a pour symbole le tiret demi-cadratin."""
    assert Note("x").to_symbol() == "–"


def test_note_str():
    """L'affichage d'une note contient le symbole, le nom et le detail."""
    assert str(Note("a", "b")) == "– a — b"


def test_note_empty_name_raises():
    """Une note herite de la validation du nom."""
    with pytest.raises(exc.EmptyNameError):
        Note("   ")


def test_event_symbol():
    """Un evenement a pour symbole le cercle."""
    assert Event("x").to_symbol() == "○"


def test_event_default_date_is_log_date():
    """Sans event_date, la date de l'evenement est celle du log."""
    event = Event("x", log_date="2026-12-05")
    assert event.event_date == date(2026, 12, 5)


def test_event_given_date():
    """Une event_date donnee en chaine est convertie en date."""
    event = Event("x", event_date="2026-12-24")
    assert event.event_date == date(2026, 12, 24)


def test_event_invalid_date_raises():
    """Une date impossible a convertir leve InvalidDateError."""
    with pytest.raises(exc.InvalidDateError):
        Event("x", event_date="pas une date")


def test_event_time_none_is_allowed():
    """L'heure est facultative."""
    assert Event("x").event_time is None


def test_event_time_from_string():
    """Une heure au format HH:MM est convertie en objet time."""
    assert Event("x", event_time="14:30").event_time == time(14, 30)


def test_event_time_from_time_object():
    """Un objet time est accepte tel quel."""
    assert Event("x", event_time=time(9, 5)).event_time == time(9, 5)


def test_event_time_invalid_string_raises():
    """Une heure impossible leve InvalidDateError."""
    with pytest.raises(exc.InvalidDateError):
        Event("x", event_time="25:00")


def test_event_time_invalid_type_raises():
    """Un type d'heure non supporte leve InvalidDateError."""
    with pytest.raises(exc.InvalidDateError):
        Event("x", event_time=42)


def test_event_time_setter_validates():
    """Une modification apres creation est aussi validee."""
    event = Event("x")
    event.event_time = "09:05"
    assert event.event_time == time(9, 5)
    with pytest.raises(exc.InvalidDateError):
        event.event_time = "25:99"
