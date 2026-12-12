"""Tests de l'affichage console (rendering/console.py)."""

from bullet_journal import BulletJournal, DailyLog, Note, Task
from bullet_journal.journal.monthly import MonthlyLog
from bullet_journal.rendering.console import (
    EMPTY,
    render_daily_log,
    render_entries,
    render_journal,
    render_legend,
    render_monthly_log,
)


def test_legend_lists_every_symbol():
    """La legende contient tous les symboles du README."""
    legend = render_legend()
    assert legend.startswith("Legende :")
    for symbol in "•×><○–*!":
        assert symbol in legend


def test_render_entries_one_per_line():
    """Chaque entree est sur sa ligne, indentee, avec ses symboles."""
    task = Task("Pain", priority=True)
    note = Note("Idee")
    assert render_entries([task, note]) == "  * • Pain\n  – Idee"


def test_render_entries_empty():
    """Sans entree, on affiche (vide)."""
    assert render_entries([]) == EMPTY


def test_render_daily_log_empty():
    """Un log journalier vide affiche son titre puis (vide)."""
    log = DailyLog("2026-12-05")
    assert render_daily_log(log) == "Log du 05/12/2026\n  (vide)"


def test_render_daily_log_shows_completed_task():
    """Une tache terminee apparait avec le symbole de fin."""
    log = DailyLog("2026-12-05")
    task = Task("Pain", log_date="2026-12-05")
    task.complete()
    log.add(task)
    assert "×" in render_daily_log(log)


def test_render_monthly_log_title():
    """La premiere ligne d'un log mensuel donne le mois et l'annee."""
    log = MonthlyLog("2026-12-17")
    assert render_monthly_log(log).splitlines()[0] == "Log du mois 12/2026"


def test_render_journal_empty():
    """Un journal sans aucun log affiche Journal vide."""
    assert render_journal(BulletJournal()) == "Journal vide"


def test_render_abandoned_task_shows_struck_name():
    """Une tache abandonnee apparait avec son nom barre."""
    log = DailyLog("2026-12-05")
    task = Task("Sport", log_date="2026-12-05")
    task.cancel()
    log.add(task)
    assert task.display_name() in render_daily_log(log)


def test_render_journal_monthly_block_comes_first():
    """Le bloc mensuel precede le bloc journalier."""
    journal = BulletJournal()
    journal.add_task("Pain", day="2026-12-05")
    journal.add_monthly_task("Loyer", month="2026-12-01")
    monthly, daily = render_journal(journal).split("\n\n")
    assert monthly.startswith("Log du mois 12/2026")
    assert daily.startswith("Log du 05/12/2026")
