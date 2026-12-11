"""Tests des logs mensuels dans BulletJournal et de la migration mensuelle."""

from datetime import date

import pytest

from bullet_journal import BulletJournal, Note, Task, TaskState
from bullet_journal.exceptions import EntryNotFoundError, InvalidDateError
from bullet_journal.journal.journal import month_start

DEC = date(2026, 12, 1)
JAN = date(2027, 1, 1)


@pytest.fixture
def journal():
    """Journal vide."""
    return BulletJournal()


# --- month_start ----------------------------------------------------------


def test_month_start():
    """N'importe quel jour du mois donne le premier jour."""
    assert month_start("2026-12-17") == DEC
    assert month_start(date(2027, 1, 31)) == JAN
    assert month_start() == date.today().replace(day=1)


def test_month_start_invalid():
    """Une date invalide leve InvalidDateError."""
    with pytest.raises(InvalidDateError):
        month_start("decembre")


# --- Logs mensuels --------------------------------------------------------


def test_monthly_log_created_once(journal):
    """Un seul log par mois, quel que soit le jour donne."""
    log = journal.monthly_log("2026-12-17")
    assert log.month == DEC
    assert journal.monthly_log(DEC) is log
    assert journal.monthly_log("2026-12-31") is log


def test_monthly_log_defaults_to_current_month(journal):
    """Sans argument, le log est celui du mois courant."""
    assert journal.monthly_log().month == date.today().replace(day=1)


def test_monthly_logs_are_sorted(journal):
    """Les logs mensuels sont tries du plus ancien au plus recent."""
    journal.monthly_log(JAN)
    journal.monthly_log(DEC)
    assert [log.month for log in journal.monthly_logs] == [DEC, JAN]


def test_add_monthly_task(journal):
    """La tache mensuelle est datee du 1er et rangee dans le log mensuel."""
    task = journal.add_monthly_task("Payer le loyer", month="2026-12-17",
                                    priority=True)
    assert task.log_date == DEC
    assert task.priority is True
    assert journal.monthly_log(DEC).entries == [task]
    assert journal.daily_logs == []


def test_add_monthly_entry(journal):
    """N'importe quelle entree peut aller dans un log mensuel."""
    note = Note("Objectif : courir 50 km", log_date="2026-12-10")
    assert journal.add_monthly_entry(note) is note
    assert journal.monthly_log(DEC).entries == [note]


def test_add_monthly_entry_rejects_non_entries(journal):
    """Seules les entrees sont acceptees."""
    with pytest.raises(TypeError):
        journal.add_monthly_entry("pas une entree")


def test_monthly_and_daily_logs_are_separate(journal):
    """Une tache du 1er et une tache mensuelle ne se melangent pas."""
    daily = journal.add_task("Jour", day=DEC)
    monthly = journal.add_monthly_task("Mois", month=DEC)
    assert journal.daily_log(DEC).entries == [daily]
    assert journal.monthly_log(DEC).entries == [monthly]


# --- Operations par identifiant sur les entrees mensuelles ---------------


def test_get_complete_remove_monthly_task(journal):
    """Les operations par identifiant trouvent aussi les taches mensuelles."""
    task = journal.add_monthly_task("Loyer", month=DEC)
    assert journal.get_entry(task.id) is task
    journal.complete_task(task.id)
    assert task.state is TaskState.COMPLETED
    assert journal.remove_entry(task.id) is task
    assert journal.monthly_log(DEC).entries == []
    with pytest.raises(EntryNotFoundError):
        journal.get_entry(task.id)


def test_active_tasks_include_monthly_logs(journal):
    """Sans jour, les taches mensuelles sont listees, dans l'ordre."""
    later = journal.add_task("Jour", day="2026-12-05")
    monthly = journal.add_monthly_task("Mois", month=DEC)
    january = journal.add_monthly_task("Janvier", month=JAN)
    assert journal.active_tasks() == [monthly, later, january]
    assert journal.active_tasks("2026-12-05") == [later]


# --- Migration mensuelle ----------------------------------------------------


def test_migrate_month(journal):
    """Les taches actives passent au mois suivant, l'originale a >."""
    loyer = journal.add_monthly_task("Loyer", month=DEC, priority=True)
    fini = journal.add_monthly_task("Fini", month=DEC)
    fini.complete()
    copies = journal.migrate_month(DEC, "2027-01-15")
    assert len(copies) == 1
    copy = copies[0]
    assert copy.log_date == JAN
    assert copy.migrated_from == loyer.id
    assert copy.priority is True
    assert loyer.state is TaskState.MIGRATED
    assert journal.monthly_log(JAN).entries == [copy]
    assert journal.monthly_log(DEC).entries == [loyer, fini]


def test_migrate_month_defaults_to_current_month(journal):
    """Sans mois cible, les taches vont dans le mois courant."""
    journal.add_monthly_task("Vieux", month="2020-01-01")
    copies = journal.migrate_month("2020-01-01")
    assert copies[0].log_date == date.today().replace(day=1)


def test_migrate_empty_month(journal):
    """Un mois sans tache active ne cree pas de log cible."""
    assert journal.migrate_month(DEC, JAN) == []
    assert journal.monthly_logs == []


@pytest.mark.parametrize("target", [DEC, "2026-12-31", "2026-11-01"])
def test_migrate_month_must_go_forward(journal, target):
    """Le mois cible doit etre posterieur (le meme mois est refuse)."""
    task = journal.add_monthly_task("Loyer", month=DEC)
    with pytest.raises(InvalidDateError):
        journal.migrate_month(DEC, target)
    assert task.state is TaskState.TODO


def test_migrate_monthly_task_to_a_day(journal):
    """Une tache mensuelle peut etre migree vers un jour precis."""
    task = journal.add_monthly_task("Loyer", month=DEC)
    copy = journal.migrate_task(task.id, "2026-12-05")
    assert journal.daily_log("2026-12-05").entries == [copy]
    assert isinstance(copy, Task)
    assert task.state is TaskState.MIGRATED
