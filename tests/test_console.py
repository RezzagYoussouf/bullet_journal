"""Tests de l'affichage console (rendering/console.py)."""

from bullet_journal import Note, Task
from bullet_journal.rendering.console import (
    EMPTY,
    render_entries,
    render_legend,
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


# TODO (camarade) : tests de render_daily_log, render_monthly_log et
# render_journal (~20 min). S'inspirer des tests ci-dessus. Cas a couvrir :
#   - render_daily_log(DailyLog("2026-12-05")) d'un log vide ==
#     "Log du 05/12/2026\n  (vide)"
#   - un log journalier avec une tache terminee : la ligne contient "×"
#   - render_monthly_log : la premiere ligne est "Log du mois 12/2026"
#   - render_journal(BulletJournal()) == "Journal vide"
#   - render_journal d'un journal avec une tache mensuelle (add_monthly_task)
#     et une tache du jour (add_task) : le bloc mensuel vient avant le bloc
#     journalier, et les deux sont separes par une ligne vide ("\n\n")
#   - une tache abandonnee apparait avec son nom barre
#     (utiliser task.display_name() dans l'assert)
