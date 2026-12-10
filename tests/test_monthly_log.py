"""Tests du log mensuel MonthlyLog (etape 4)."""

from datetime import date

import pytest

from bullet_journal.exceptions import EntryNotFoundError, InvalidDateError
from bullet_journal.journal.monthly import MonthlyLog
from bullet_journal.models.note import Note
from bullet_journal.models.task import Task

# Un jour quelconque de decembre 2026, reutilise dans plusieurs tests.
DAY = date(2026, 12, 17)


# --- Creation du log -------------------------------------------------------


def test_default_month_is_current_month():
    """Sans argument, le log est celui du mois courant (au 1er)."""
    assert MonthlyLog().month == date.today().replace(day=1)


def test_month_is_first_day():
    """N'importe quel jour du mois est ramene au 1er du mois."""
    assert MonthlyLog("2026-12-17").month == date(2026, 12, 1)


def test_invalid_month_raises():
    """Une valeur qui n'est pas une date est refusee."""
    with pytest.raises(InvalidDateError):
        MonthlyLog("pas une date")


def test_new_log_is_empty():
    """Un log tout neuf ne contient aucune entree."""
    assert MonthlyLog(DAY).entries == []


# --- contains_date ---------------------------------------------------------


@pytest.mark.parametrize(
    "day, expected",
    [
        (date(2026, 12, 1), True),  # premier jour du mois
        (date(2026, 12, 31), True),  # dernier jour du mois
        (date(2026, 11, 30), False),  # mois d'avant
        (date(2025, 12, 17), False),  # meme mois, autre annee
    ],
)
def test_contains_date(day, expected):
    """contains_date compare l'annee ET le mois."""
    assert MonthlyLog(DAY).contains_date(day) is expected


# --- add -------------------------------------------------------------------


def test_add_entry_any_day_of_month():
    """Une tache datee de n'importe quel jour du mois est ajoutee."""
    log = MonthlyLog(DAY)
    task = Task("Pain", log_date=date(2026, 12, 3))
    log.add(task)
    assert log.entries == [task]


def test_add_same_entry_twice():
    """La meme entree n'est ajoutee qu'une seule fois."""
    log = MonthlyLog(DAY)
    task = Task("Pain", log_date=DAY)
    log.add(task)
    log.add(task)
    assert len(log.entries) == 1


def test_add_wrong_month_raises():
    """Une entree d'un autre mois est refusee."""
    log = MonthlyLog(DAY)
    task = Task("Pain", log_date=date(2027, 1, 1))
    with pytest.raises(InvalidDateError):
        log.add(task)
    assert log.entries == []


def test_add_not_an_entry_raises():
    """Autre chose qu'une Entry est refuse."""
    with pytest.raises(TypeError):
        MonthlyLog(DAY).add("pas une entree")


# --- remove ----------------------------------------------------------------


def test_remove_returns_entry():
    """La methode remove retourne l'entree et la retire du log."""
    log = MonthlyLog(DAY)
    task = Task("Pain", log_date=DAY)
    log.add(task)
    assert log.remove(task.id) is task
    assert log.entries == []


def test_remove_unknown_id_raises():
    """Un identifiant inconnu leve EntryNotFoundError."""
    with pytest.raises(EntryNotFoundError):
        MonthlyLog(DAY).remove("id-inconnu")


# --- active_tasks ----------------------------------------------------------


def test_active_tasks():
    """Seules les taches TODO et SCHEDULED sont gardees."""
    log = MonthlyLog(DAY)
    todo = Task("A faire", log_date=DAY)
    scheduled = Task("Planifiee", log_date=DAY)
    scheduled.schedule()
    done = Task("Terminee", log_date=DAY)
    done.complete()
    note = Note("Une note", log_date=DAY)
    for entry in (todo, scheduled, done, note):
        log.add(entry)
    assert log.active_tasks() == [todo, scheduled]
