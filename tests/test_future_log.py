"""Tests du Future Log (niveau 3).

Les dates sont choisies loin dans le futur (2099) ou dans le passe (2000)
pour que les tests ne dependent pas du jour ou ils sont lances.
"""

from datetime import date

import pytest

from bullet_journal import (
    BulletJournal,
    Note,
    PersistenceError,
    Task,
    TaskState,
    load_journal,
    save_journal,
)
from bullet_journal.exceptions import EntryNotFoundError, InvalidDateError
from bullet_journal.journal.future import FutureLog, month_key
from bullet_journal.persistence.json_storage import (
    entry_to_dict,
    journal_from_dict,
    journal_to_dict,
)

MARCH = date(2099, 3, 1)
JUNE = date(2099, 6, 1)


# --- FutureLog --------------------------------------------------------------


def test_month_key():
    """N'importe quel jour donne le premier jour du mois."""
    assert month_key("2099-03-17") == MARCH


def test_new_future_log_is_empty():
    """Un Future Log neuf ne contient rien."""
    log = FutureLog()
    assert log.months == [] and log.entries == []


def test_add_groups_by_month_in_order():
    """Les entrees sont rangees par mois, mois tries."""
    log = FutureLog()
    june = Task("Vacances", log_date="2099-06-20")
    march = Note("Passeport", log_date="2099-03-02")
    march_bis = Task("Impots", log_date=MARCH)
    for entry in (june, march, march_bis):
        log.add(entry)
    assert log.months == [MARCH, JUNE]
    assert log.entries == [march, march_bis, june]
    assert log.entries_for("2099-03-31") == [march, march_bis]
    assert log.entries_for("2099-04-01") == []


def test_add_twice_is_ignored():
    """La meme entree n'est rangee qu'une fois."""
    log = FutureLog()
    task = Task("x", log_date=MARCH)
    log.add(task)
    log.add(task)
    assert log.entries == [task]


def test_current_month_is_accepted():
    """Le mois courant fait partie des mois acceptes."""
    log = FutureLog()
    log.add(Task("x", log_date="2026-12-31"), today="2026-12-12")
    assert log.months == [date(2026, 12, 1)]


def test_past_month_is_refused():
    """Un mois passe est refuse."""
    with pytest.raises(InvalidDateError):
        FutureLog().add(Task("x", log_date="2000-01-01"))


def test_add_rejects_non_entries():
    """Seules les entrees sont acceptees."""
    with pytest.raises(TypeError):
        FutureLog().add("pas une entree")


def test_remove_and_pop_month():
    """La methode remove retire une entree ; pop_month vide un mois."""
    log = FutureLog()
    a = Task("a", log_date=MARCH)
    b = Task("b", log_date=MARCH)
    log.add(a)
    log.add(b)
    assert log.remove(a.id) is a
    with pytest.raises(EntryNotFoundError):
        log.remove(a.id)
    assert log.pop_month("2099-03-15") == [b]
    assert log.months == [] and log.pop_month(MARCH) == []


def test_future_active_tasks():
    """Seules les taches actives sont listees."""
    log = FutureLog()
    todo = Task("a", log_date=MARCH)
    done = Task("b", log_date=MARCH)
    done.complete()
    for entry in (todo, done, Note("c", log_date=MARCH)):
        log.add(entry)
    assert log.active_tasks() == [todo]


# --- BulletJournal ----------------------------------------------------------


@pytest.fixture
def journal():
    """Journal vide."""
    return BulletJournal()


def test_add_future_task(journal):
    """La tache est datee du 1er du mois et rangee dans le Future Log."""
    task = journal.add_future_task("Passeport", "2099-03-17", priority=True)
    assert task.log_date == MARCH and task.priority is True
    assert journal.future_log.entries_for(MARCH) == [task]
    assert journal.monthly_logs == [] and journal.daily_logs == []


def test_add_future_task_in_past_raises(journal):
    """Un mois passe est refuse (et journalise)."""
    with pytest.raises(InvalidDateError):
        journal.add_future_task("Trop tard", "2000-01-01")


def test_add_future_entry_keeps_entry_date(journal):
    """Un evenement futur garde son jour precis."""
    note = Note("Anniversaire", log_date="2099-06-20")
    journal.add_future_entry(note)
    assert journal.future_log.entries_for(JUNE) == [note]


def test_future_entries_found_by_id_and_search(journal):
    """Get, complete, remove et search trouvent les entrees futures."""
    task = journal.add_future_task("Passeport", MARCH)
    assert journal.get_entry(task.id) is task
    assert journal.search("passeport") == [task]
    assert task in journal.active_tasks()
    journal.complete_task(task.id)
    assert task.state is TaskState.COMPLETED
    assert journal.remove_entry(task.id) is task
    assert journal.future_log.entries == []


def test_pull_future_moves_to_monthly_log(journal):
    """Le mois venu, ses entrees passent dans le log mensuel."""
    march = journal.add_future_task("Passeport", MARCH)
    june = journal.add_future_task("Vacances", JUNE)
    moved = journal.pull_future("2099-03-05")
    assert moved == [march]
    assert journal.monthly_log(MARCH).entries == [march]
    assert journal.future_log.entries == [june]
    assert journal.get_entry(march.id) is march


def test_pull_future_empty_month(journal):
    """Un mois sans entree prevue ne cree pas de log mensuel."""
    assert journal.pull_future(MARCH) == []
    assert journal.monthly_logs == []


def test_pull_future_defaults_to_current_month(journal):
    """Sans argument, c'est le mois courant qui est reporte."""
    this_month = date.today().replace(day=1)
    task = journal.add_future_task("Ce mois-ci", this_month)
    assert journal.pull_future() == [task]
    assert journal.monthly_log().entries == [task]


# --- Sauvegarde JSON --------------------------------------------------------


def test_future_log_round_trip(journal, tmp_path):
    """Le Future Log est sauvegarde et recharge."""
    task = journal.add_future_task("Passeport", MARCH)
    journal.add_future_entry(Note("Fete", log_date="2099-06-20"))
    loaded = load_journal(save_journal(journal, tmp_path / "j.json"))
    assert loaded.future_log.months == [MARCH, JUNE]
    assert loaded.future_log.entries_for(MARCH)[0].id == task.id


def test_old_future_month_still_loads():
    """Un mois devenu passe depuis la sauvegarde se recharge quand meme."""
    data = journal_to_dict(BulletJournal())
    old = Task("Ancien", log_date="2000-01-01")
    data["future_log"] = {"2000-01-01": [entry_to_dict(old)]}
    loaded = journal_from_dict(data)
    assert loaded.future_log.entries[0].id == old.id


def test_future_entry_under_wrong_month_raises():
    """Une entree rangee sous un autre mois est refusee."""
    data = journal_to_dict(BulletJournal())
    data["future_log"] = {
        "2099-06-01": [entry_to_dict(Task("x", log_date=MARCH))]
    }
    with pytest.raises(PersistenceError):
        journal_from_dict(data)
