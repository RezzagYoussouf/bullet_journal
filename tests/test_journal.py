"""Tests des logs et collections (etapes 4 et 7)."""

from datetime import date

import pytest

from bullet_journal.exceptions import EntryNotFoundError, InvalidDateError
from bullet_journal.journal.daily import DailyLog
from bullet_journal.models.task import Task

DAY = date(2026, 12, 5)


def test_default_date_is_today():
    """Sans date, le log est celui d'aujourd'hui."""
    assert DailyLog().date == date.today()


def test_add_entry():
    """Une entree du bon jour est ajoutee."""
    log = DailyLog(DAY)
    task = Task("Pain", log_date=DAY)
    log.add(task)
    assert log.entries == [task]


def test_add_same_entry_twice():
    """La meme entree n'est pas ajoutee deux fois."""
    log = DailyLog(DAY)
    task = Task("Pain", log_date=DAY)
    log.add(task)
    log.add(task)
    assert len(log.entries) == 1


def test_add_wrong_date_raises():
    """Une entree d'un autre jour est refusee."""
    log = DailyLog(DAY)
    other_day = date(2026, 12, 6)
    with pytest.raises(InvalidDateError):
        log.add(Task("Demain", log_date=other_day))


def test_add_wrong_type_raises():
    """Ce qui n'est pas une entree est refuse."""
    with pytest.raises(TypeError):
        DailyLog(DAY).add("texte")


def test_remove_returns_entry():
    """remove retire et retourne l'entree."""
    log = DailyLog(DAY)
    task = Task("Suppression", log_date=DAY)
    log.add(task)
    assert log.remove(task.id) is task
    assert log.entries == []


def test_remove_unknown_raises():
    """Un identifiant inconnu leve EntryNotFoundError."""
    with pytest.raises(EntryNotFoundError):
        DailyLog(DAY).remove("inconnu")


def test_active_tasks_excludes_finished():
    """Seules les taches a traiter sont retournees."""
    log = DailyLog(DAY)
    todo = Task("Faire", log_date=DAY)
    planned = Task("Planifiee", log_date=DAY)
    planned.schedule()
    done = Task("Terminee", log_date=DAY)
    done.complete()
    for task in (todo, planned, done):
        log.add(task)
    assert log.active_tasks() == [todo, planned]