"""Tests du point d'entree BulletJournal (niveau 1 du sujet)."""

from datetime import date

import pytest

from bullet_journal import BulletJournal, Task, TaskState
from bullet_journal.exceptions import (
    EntryNotFoundError,
    InvalidEntryTypeError,
    InvalidStateTransitionError,
)
from bullet_journal.models.entry import Entry

DAY = date(2026, 12, 5)
NEXT_DAY = date(2026, 12, 6)


class FakeNote(Entry):
    """Entree qui n'est pas une tache (en attendant Note et Event)."""

    def to_symbol(self) -> str:
        """Retourne un symbole de test."""
        return "–"


@pytest.fixture
def journal():
    """Journal vide."""
    return BulletJournal()


# --- Ajout ----------------------------------------------------------------


def test_add_task_goes_to_today_by_default(journal):
    """Sans date, la tache va dans le log du jour."""
    task = journal.add_task("Pain", "boulangerie")
    assert task.log_date == date.today()
    assert journal.daily_log().entries == [task]


def test_add_task_with_options(journal):
    """add_task transmet date et signifiants."""
    task = journal.add_task("Projet", day="2026-12-05", priority=True)
    assert task.log_date == DAY
    assert task.priority is True
    assert journal.daily_log(DAY).entries == [task]


def test_add_entry_uses_entry_date(journal):
    """Une entree est rangee dans le log de sa propre date."""
    task = Task("Demain", log_date=NEXT_DAY)
    assert journal.add_entry(task) is task
    assert journal.daily_log(NEXT_DAY).entries == [task]


def test_add_entry_rejects_non_entries(journal):
    """Seules les entrees sont acceptees."""
    with pytest.raises(TypeError):
        journal.add_entry("pas une entree")


def test_daily_logs_are_sorted_and_reused(journal):
    """Un log par jour, trie par date, reutilise s'il existe."""
    journal.add_task("b", day=NEXT_DAY)
    journal.add_task("a", day=DAY)
    journal.add_task("a2", day=DAY)
    assert [log.date for log in journal.daily_logs] == [DAY, NEXT_DAY]
    assert len(journal.daily_log(DAY).entries) == 2


def test_same_name_tasks_are_distinct(journal):
    """Deux taches de meme nom restent deux entrees."""
    first = journal.add_task("Sport", day=DAY)
    second = journal.add_task("Sport", day=DAY)
    assert first.id != second.id
    assert len(journal.daily_log(DAY).entries) == 2


# --- Recherche par identifiant et suppression ---------------------------


def test_get_entry(journal):
    """Une entree se retrouve par son identifiant."""
    task = journal.add_task("x", day=DAY)
    assert journal.get_entry(task.id) is task


def test_get_unknown_entry_raises(journal):
    """Un identifiant inconnu leve EntryNotFoundError."""
    with pytest.raises(EntryNotFoundError):
        journal.get_entry("inconnu")


def test_remove_entry(journal):
    """La suppression retire l'entree et la retourne."""
    task = journal.add_task("x", day=DAY)
    assert journal.remove_entry(task.id) is task
    assert journal.daily_log(DAY).entries == []
    with pytest.raises(EntryNotFoundError):
        journal.get_entry(task.id)


def test_remove_unknown_entry_raises(journal):
    """Supprimer un identifiant inconnu leve EntryNotFoundError."""
    with pytest.raises(EntryNotFoundError):
        journal.remove_entry("inconnu")


# --- Taches -----------------------------------------------------------------


def test_complete_task(journal):
    """complete_task termine la tache."""
    task = journal.add_task("x", day=DAY)
    assert journal.complete_task(task.id) is task
    assert task.state is TaskState.COMPLETED


def test_complete_abandoned_task_raises(journal):
    """Terminer une tache abandonnee est interdit (exemple du sujet)."""
    task = journal.add_task("x", day=DAY)
    task.cancel()
    with pytest.raises(InvalidStateTransitionError):
        journal.complete_task(task.id)


def test_task_operation_on_non_task_raises(journal):
    """Une operation de tache sur une note leve InvalidEntryTypeError."""
    note = journal.add_entry(FakeNote("Idee", log_date=DAY))
    with pytest.raises(InvalidEntryTypeError):
        journal.complete_task(note.id)


def test_active_tasks_whole_journal(journal):
    """Les taches en cours de tout le journal, dans l'ordre des dates."""
    later = journal.add_task("plus tard", day=NEXT_DAY)
    todo = journal.add_task("a faire", day=DAY)
    done = journal.add_task("fini", day=DAY)
    done.complete()
    journal.add_entry(FakeNote("note", log_date=DAY))
    assert journal.active_tasks() == [todo, later]


def test_active_tasks_for_one_day(journal):
    """Filtre sur un jour ; un jour sans log donne une liste vide."""
    todo = journal.add_task("a faire", day=DAY)
    journal.add_task("plus tard", day=NEXT_DAY)
    assert journal.active_tasks(DAY) == [todo]
    assert journal.active_tasks("2026-01-01") == []
