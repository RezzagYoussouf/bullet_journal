"""Tests de la sauvegarde JSON (niveau 3)."""

import json
from datetime import date, time

import pytest

from bullet_journal import (
    BulletJournal,
    Event,
    Note,
    PersistenceError,
    Task,
    TaskState,
    load_journal,
    save_journal,
)
from bullet_journal.models.entry import Entry
from bullet_journal.persistence.json_storage import (
    entry_from_dict,
    entry_to_dict,
    journal_from_dict,
    journal_to_dict,
)

DAY = date(2026, 12, 5)


@pytest.fixture
def journal():
    """Journal avec des entrees de chaque type, journalieres et mensuelles."""
    journal = BulletJournal()
    pain = journal.add_task("Pain", "boulangerie", day=DAY, priority=True)
    journal.add_task("Idee", day=DAY, idea=True).cancel()
    journal.add_event("Cours", day=DAY, event_date="2026-12-08",
                      event_time="14:30")
    journal.add_note("Note", "detail", day=DAY)
    journal.migrate_task(pain.id, "2026-12-06")
    journal.add_monthly_task("Loyer", month=DAY).complete()
    return journal


def snapshot(journal: BulletJournal) -> list[tuple]:
    """Resume comparable de tout le contenu d'un journal."""
    rows = []
    for log in journal.monthly_logs + journal.daily_logs:
        for entry in log.entries:
            rows.append((type(log).__name__, entry_to_dict(entry)))
    return rows


# --- Aller-retour -----------------------------------------------------------


def test_round_trip_keeps_everything(journal, tmp_path):
    """Sauvegarder puis recharger donne exactement le meme journal."""
    path = save_journal(journal, tmp_path / "journal.json")
    loaded = load_journal(path)
    assert snapshot(loaded) == snapshot(journal)


def test_round_trip_keeps_types_states_and_ids(journal, tmp_path):
    """Types, etats, signifiants, liens de migration et ids sont gardes."""
    journal.save(tmp_path / "j.json")
    loaded = BulletJournal.load(tmp_path / "j.json")
    day_entries = loaded.daily_log(DAY).entries
    pain, idee, cours, note = day_entries
    assert isinstance(pain, Task) and pain.state is TaskState.MIGRATED
    assert pain.priority is True
    assert idee.state is TaskState.ABANDONED and idee.idea is True
    assert isinstance(cours, Event)
    assert cours.event_date == date(2026, 12, 8)
    assert cours.event_time == time(14, 30)
    assert isinstance(note, Note) and note.description == "detail"
    copy = loaded.daily_log("2026-12-06").entries[0]
    assert copy.migrated_from == pain.id
    assert loaded.get_entry(pain.id) is pain
    loyer = loaded.monthly_log(DAY).entries[0]
    assert loyer.state is TaskState.COMPLETED


def test_loaded_journal_still_applies_rules(journal, tmp_path):
    """Les regles s'appliquent toujours apres rechargement."""
    journal.save(tmp_path / "j.json")
    loaded = BulletJournal.load(tmp_path / "j.json")
    copy = loaded.daily_log("2026-12-06").entries[0]
    loaded.complete_task(copy.id)
    assert loaded.active_tasks() == []


def test_empty_journal_round_trip(tmp_path):
    """Un journal vide se sauvegarde et se recharge."""
    loaded = load_journal(save_journal(BulletJournal(), tmp_path / "v.json"))
    assert loaded.daily_logs == [] and loaded.monthly_logs == []


# --- Fichier ----------------------------------------------------------------


def test_file_is_readable_json(journal, tmp_path):
    """Le fichier est du JSON lisible, accents et symboles non echappes."""
    journal.add_note("Reunion a l'ecole — salle B", day=DAY)
    path = journal.save(tmp_path / "j.json")
    text = path.read_text(encoding="utf-8")
    assert "— salle B" in text
    data = json.loads(text)
    assert data["format"] == "bullet_journal" and data["version"] == 1
    assert list(data["daily_logs"]) == ["2026-12-05", "2026-12-06"]


def test_save_creates_parent_folder(tmp_path):
    """Le dossier de la sauvegarde est cree si besoin."""
    path = save_journal(BulletJournal(), tmp_path / "a" / "b" / "j.json")
    assert path.exists()
    assert not path.with_name("j.json.tmp").exists()


def test_save_overwrites_previous_file(journal, tmp_path):
    """Une nouvelle sauvegarde remplace l'ancienne."""
    path = tmp_path / "j.json"
    save_journal(BulletJournal(), path)
    save_journal(journal, path)
    assert len(snapshot(load_journal(path))) == len(snapshot(journal))


def test_save_to_unwritable_path_raises(tmp_path):
    """Ecrire a la place d'un dossier leve PersistenceError."""
    folder = tmp_path / "dossier"
    folder.mkdir()
    with pytest.raises(PersistenceError):
        save_journal(BulletJournal(), folder)


# --- Erreurs de chargement --------------------------------------------------


def test_load_missing_file_raises(tmp_path):
    """Un fichier absent leve PersistenceError."""
    with pytest.raises(PersistenceError, match="absent.json"):
        load_journal(tmp_path / "absent.json")


def test_load_invalid_json_raises(tmp_path):
    """Un fichier qui n'est pas du JSON leve PersistenceError."""
    path = tmp_path / "casse.json"
    path.write_text("{pas du json", encoding="utf-8")
    with pytest.raises(PersistenceError, match="JSON"):
        load_journal(path)


@pytest.mark.parametrize(
    "data",
    [
        [],
        {"format": "autre", "version": 1},
        {"format": "bullet_journal", "version": 99},
        {"format": "bullet_journal", "version": 1, "daily_logs": []},
        {"format": "bullet_journal", "version": 1,
         "daily_logs": {"pas-une-date": []}},
        {"format": "bullet_journal", "version": 1,
         "daily_logs": {"2026-12-05": [{"type": "task"}]}},
    ],
)
def test_invalid_structure_raises(data):
    """Un contenu qui ne decrit pas un journal leve PersistenceError."""
    with pytest.raises(PersistenceError):
        journal_from_dict(data)


def test_load_file_with_invalid_content_raises(tmp_path):
    """Un JSON valide qui n'est pas un journal leve PersistenceError."""
    path = tmp_path / "autre.json"
    path.write_text('{"format": "autre"}', encoding="utf-8")
    with pytest.raises(PersistenceError, match="pas un Bullet Journal"):
        load_journal(path)


def test_entry_in_wrong_log_raises():
    """Une entree rangee sous une autre date est refusee."""
    task = entry_to_dict(Task("x", log_date="2026-12-06"))
    data = journal_to_dict(BulletJournal())
    data["daily_logs"] = {"2026-12-05": [task]}
    with pytest.raises(PersistenceError):
        journal_from_dict(data)


@pytest.mark.parametrize(
    "changes",
    [
        {"type": "souvenir"},
        {"name": "   "},
        {"log_date": "2026-13-45"},
        {"state": "en-cours"},
    ],
)
def test_invalid_entry_raises(changes):
    """Une entree invalide leve PersistenceError (validations gardees)."""
    data = entry_to_dict(Task("x", log_date=DAY))
    data.update(changes)
    with pytest.raises(PersistenceError):
        entry_from_dict(data)


def test_unknown_entry_class_cannot_be_saved():
    """Une sous-classe d'Entry inconnue n'est pas sauvegardable."""

    class Souvenir(Entry):
        """Type d'entree inconnu du format."""

        def to_symbol(self) -> str:
            """Retourne un symbole de test."""
            return "?"

    with pytest.raises(PersistenceError):
        entry_to_dict(Souvenir("x"))


def test_event_without_time_round_trip():
    """Un evenement sans heure garde event_time a None."""
    event = Event("Fete", log_date=DAY)
    data = entry_to_dict(event)
    assert data["event_time"] is None
    assert entry_from_dict(data).event_time is None
