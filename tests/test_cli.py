"""Tests de l'interface en ligne de commande (bonus)."""

import runpy

import pytest

from bullet_journal import BulletJournal, TaskState
from bullet_journal.cli import find_entry, main
from bullet_journal.exceptions import EntryNotFoundError


@pytest.fixture
def run(tmp_path, capsys):
    """Lance la CLI sur un journal temporaire et retourne (code, sortie)."""
    journal_file = tmp_path / "journal.json"
    log_dir = tmp_path / "logs"

    def _run(*args: str) -> tuple[int, str, str]:
        code = main(["-f", str(journal_file), "--log-dir", str(log_dir),
                     *args])
        out, err = capsys.readouterr()
        return code, out, err

    _run.file = journal_file
    return _run


def short_id(output: str) -> str:
    """Retourne l'identifiant court d'une ligne ``Ajoute : <id> ...``."""
    return output.split()[2]


def test_add_saves_the_journal(run):
    """Ajouter une tache cree le fichier JSON."""
    code, out, _ = run("add", "Pain", "-d", "boulangerie", "--priority")
    assert code == 0
    assert "* • Pain — boulangerie" in out
    task = BulletJournal.load(run.file).entries()[0]
    assert task.name == "Pain" and task.priority is True


def test_add_note_and_event(run):
    """Notes et evenements s'ajoutent aussi."""
    run("note", "Idee")
    code, out, _ = run("event", "Cours", "--day", "2026-12-05",
                       "--time", "14:00")
    assert code == 0 and "○ Cours" in out
    names = [e.name for e in BulletJournal.load(run.file).entries()]
    assert sorted(names) == ["Cours", "Idee"]


def test_list(run):
    """La liste affiche le journal, avec legende et identifiants."""
    assert run("list")[1].strip() == "Journal vide"
    _, out, _ = run("add", "Pain", "--day", "2026-12-05")
    assert "Log du 05/12/2026" in run("list")[1]
    assert "Legende" in run("list", "--legend")[1]
    assert run("list", "--ids")[1].startswith(short_id(out))


def test_done_cancel_remove_with_short_id(run):
    """Les commandes acceptent le debut de l'identifiant."""
    pain = short_id(run("add", "Pain")[1])
    lait = short_id(run("add", "Lait")[1])
    note = short_id(run("note", "Idee")[1])
    assert run("done", pain[:5])[0] == 0
    assert run("cancel", lait)[0] == 0
    assert run("remove", note)[0] == 0
    entries = BulletJournal.load(run.file).entries()
    states = [e.state for e in entries]
    assert states == [TaskState.COMPLETED, TaskState.ABANDONED]
    assert run("todo")[1].strip() == "Aucune tache en cours"


def test_todo(run):
    """Les taches en cours sont listees, eventuellement pour un jour."""
    run("add", "Pain", "--day", "2026-12-05")
    assert "Pain" in run("todo")[1]
    assert "Pain" in run("todo", "--day", "2026-12-05")[1]


def test_migrate(run):
    """La migration reporte les taches actives et sauvegarde."""
    run("add", "Pain", "--day", "2026-12-05")
    code, out, _ = run("migrate", "2026-12-05", "2026-12-06")
    assert code == 0 and "1 tache(s) migree(s)" in out
    journal = BulletJournal.load(run.file)
    assert [t.name for t in journal.active_tasks("2026-12-06")] == ["Pain"]
    assert "0 tache(s)" in run("migrate", "2026-12-01", "2026-12-02")[1]


def test_search(run):
    """La recherche filtre par mot-cle et par type."""
    run("add", "Acheter du pain")
    run("note", "Pain d'epices")
    assert run("search", "PAIN")[1].count("\n") == 2
    _, out, _ = run("search", "pain", "--type", "note")
    assert "Pain d'epices" in out and "Acheter" not in out
    assert run("search", "piscine")[1].strip() == "Aucun resultat"


def test_library_errors_return_1(run):
    """Une erreur de la bibliotheque donne un message et le code 1."""
    note = short_id(run("note", "Idee")[1])
    code, _, err = run("done", note)
    assert code == 1 and err.startswith("Erreur :")
    assert run("done", "inconnu")[0] == 1
    assert run("add", "Pain", "--day", "2026-13-45")[0] == 1


def test_invalid_journal_file_returns_1(run):
    """Un fichier de journal invalide donne le code 1."""
    run.file.write_text("pas du json", encoding="utf-8")
    code, _, err = run("list")
    assert code == 1 and "JSON" in err


def test_invalid_arguments_exit_2(run):
    """Des arguments invalides sont refuses par argparse (code 2)."""
    with pytest.raises(SystemExit) as exit_info:
        run("commande-inconnue")
    assert exit_info.value.code == 2


def test_find_entry_ambiguous_or_empty_prefix():
    """Un prefixe vide ou ambigu ne choisit pas au hasard."""
    journal = BulletJournal()
    a = journal.add_task("a")
    b = journal.add_task("b")
    a.id, b.id = "abc1", "abc2"
    assert find_entry(journal, "abc1") is a
    with pytest.raises(EntryNotFoundError, match="2 entrees"):
        find_entry(journal, "abc")
    with pytest.raises(EntryNotFoundError):
        find_entry(journal, "  ")


def test_module_entry_point(tmp_path, monkeypatch):
    """``python -m bullet_journal`` appelle main et quitte avec son code."""
    monkeypatch.setattr(
        "sys.argv",
        ["bullet_journal", "-f", str(tmp_path / "j.json"),
         "--log-dir", str(tmp_path / "logs"), "list"],
    )
    with pytest.raises(SystemExit) as exit_info:
        runpy.run_module("bullet_journal", run_name="__main__")
    assert exit_info.value.code == 0
