"""Tests de l'export Markdown (rendering/markdown.py)."""

from bullet_journal import Task
from bullet_journal.rendering.markdown import markdown_entry


def test_markdown_entry():
    """Une entree devient un element de liste avec ses symboles."""
    assert markdown_entry(Task("Pain", priority=True)) == "- * • Pain"


# TODO (camarade) : tests des autres fonctions (~20 min). Cas a couvrir :
#   - markdown_daily_log(DailyLog("2026-12-05")) d'un log vide commence
#     par "## Log du 05/12/2026" et contient "_(vide)_"
#   - un log avec deux entrees : deux lignes qui commencent par "- "
#   - markdown_monthly_log : premiere ligne "## Log du mois 12/2026"
#   - markdown_journal(BulletJournal()) == TITLE + ... + EMPTY
#     (choisir le format exact et le tester)
#   - markdown_journal : le bloc mensuel vient avant le bloc journalier
#   - export_markdown(journal, tmp_path / "j.md") cree le fichier, et son
#     contenu (read_text(encoding="utf-8")) est markdown_journal + "\n"
#   - export_markdown vers un dossier existant (tmp_path) leve
#     PersistenceError
