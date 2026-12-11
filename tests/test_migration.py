"""Tests de la migration des taches (etape 6)."""

from datetime import date

import pytest

from bullet_journal import BulletJournal, DailyLog, Task, TaskState
from bullet_journal.exceptions import (
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidStateTransitionError,
)
from bullet_journal.models.entry import Entry
from bullet_journal.services.migration import migrate_task, migrate_tasks

DAY = date(2026, 12, 5)
NEXT_DAY = date(2026, 12, 6)


class FakeNote(Entry):
    """Entree qui n'est pas une tache."""

    def to_symbol(self) -> str:
        """Retourne un symbole de test."""
        return "–"


# --- Service : migrate_task -----------------------------------------------


def test_migrate_task_creates_active_copy():
    """La copie est une nouvelle tache a faire, datee du jour cible."""
    task = Task("Pain", "boulangerie", log_date=DAY)
    copy = migrate_task(task, NEXT_DAY)
    assert copy.id != task.id
    assert copy.state is TaskState.TODO
    assert copy.log_date == NEXT_DAY
    assert (copy.name, copy.description) == ("Pain", "boulangerie")
    assert copy.migrated_from == task.id


def test_migrate_task_marks_original():
    """L'originale passe a MIGRATED et s'affiche avec >."""
    task = Task("Pain", log_date=DAY)
    migrate_task(task, "2026-12-06")
    assert task.state is TaskState.MIGRATED
    assert str(task) == "> Pain"
    assert task.migrated_from is None


@pytest.mark.parametrize("finish", ["complete", "cancel", "migrate"])
def test_cannot_migrate_inactive_task(finish):
    """Une tache terminee, abandonnee ou deja migree ne migre pas."""
    task = Task("x", log_date=DAY)
    getattr(task, finish)()
    state = task.state
    with pytest.raises(InvalidStateTransitionError):
        migrate_task(task, NEXT_DAY)
    assert task.state is state


@pytest.mark.parametrize("target", [DAY, date(2026, 12, 1)])
def test_migration_goes_forward(target):
    """La date cible doit etre posterieure ; l'originale est intacte."""
    task = Task("x", log_date=DAY)
    with pytest.raises(InvalidDateError):
        migrate_task(task, target)
    assert task.state is TaskState.TODO


def test_cannot_migrate_non_task():
    """Migrer une note leve InvalidEntryTypeError (README, section 2)."""
    with pytest.raises(InvalidEntryTypeError):
        migrate_task(FakeNote("idee", log_date=DAY), NEXT_DAY)


# --- Service : migrate_tasks ----------------------------------------------


def test_migrate_tasks_into_log():
    """Les copies sont ajoutees au log cible, dans l'ordre."""
    tasks = [Task("a", log_date=DAY), Task("b", log_date=DAY)]
    target = DailyLog(NEXT_DAY)
    copies = migrate_tasks(tasks, target, NEXT_DAY)
    assert target.entries == copies
    assert [c.name for c in copies] == ["a", "b"]


def test_migrate_tasks_is_all_or_nothing():
    """Si une tache est invalide, aucune n'est migree."""
    ok = Task("ok", log_date=DAY)
    done = Task("fini", log_date=DAY)
    done.complete()
    target = DailyLog(NEXT_DAY)
    with pytest.raises(InvalidStateTransitionError):
        migrate_tasks([ok, done], target, NEXT_DAY)
    assert ok.state is TaskState.TODO
    assert target.entries == []


# --- BulletJournal --------------------------------------------------------


@pytest.fixture
def journal():
    """Journal vide."""
    return BulletJournal()


def test_journal_migrate_task(journal):
    """La copie arrive dans le log cible, l'originale reste en place."""
    task = journal.add_task("Pain", day=DAY)
    copy = journal.migrate_task(task.id, NEXT_DAY)
    assert journal.daily_log(DAY).entries == [task]
    assert journal.daily_log(NEXT_DAY).entries == [copy]
    assert journal.get_entry(copy.id) is copy
    assert journal.active_tasks() == [copy]


def test_journal_migrate_task_defaults_to_today(journal):
    """Sans date cible, la tache est migree vers aujourd'hui."""
    task = journal.add_task("Vieux", day="2020-01-01")
    copy = journal.migrate_task(task.id)
    assert copy.log_date == date.today()


def test_journal_migrate_day(journal):
    """Seules les taches actives du jour sont migrees."""
    todo = journal.add_task("a faire", day=DAY)
    planned = journal.add_task("planifiee", day=DAY)
    planned.schedule()
    done = journal.add_task("fini", day=DAY)
    done.complete()
    copies = journal.migrate_day(DAY, NEXT_DAY)
    assert [c.migrated_from for c in copies] == [todo.id, planned.id]
    assert journal.active_tasks(DAY) == []
    assert journal.active_tasks(NEXT_DAY) == copies
    assert done.state is TaskState.COMPLETED


def test_journal_migrate_empty_day(journal):
    """Un jour sans tache active ne cree pas de log cible."""
    assert journal.migrate_day(DAY, NEXT_DAY) == []
    assert journal.daily_logs == []


def test_journal_migrate_day_backwards_raises(journal):
    """Migrer vers un jour anterieur ou identique est refuse."""
    journal.add_task("x", day=NEXT_DAY)
    with pytest.raises(InvalidDateError):
        journal.migrate_day(NEXT_DAY, DAY)


# --- Cas complementaires ---------------------------------------------


def test_migration_keeps_signifiers():
    """La copie garde les signifiants de l'originale."""
    task = Task("Projet", log_date=DAY, priority=True, idea=True)
    copy = migrate_task(task, NEXT_DAY)
    assert copy.priority is True
    assert copy.idea is True
    assert str(copy).startswith("*! •")


def test_migrate_scheduled_task():
    """Une tache planifiee peut etre migree ; la copie est a faire."""
    task = Task("Plus tard", log_date=DAY)
    task.schedule()
    copy = migrate_task(task, NEXT_DAY)
    assert task.state is TaskState.MIGRATED
    assert copy.state is TaskState.TODO


def test_journal_migrate_unknown_task_raises(journal):
    """Migrer un identifiant inconnu leve EntryNotFoundError."""
    with pytest.raises(EntryNotFoundError):
        journal.migrate_task("inconnu", NEXT_DAY)
