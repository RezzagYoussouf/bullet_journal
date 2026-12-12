"""Export Markdown du journal (niveau 3).

Comme ``rendering/console.py``, chaque fonction ``markdown_*`` retourne
une chaine ; seule ``export_markdown`` ecrit un fichier. Le resultat est
lisible directement sur GitHub.
"""

from pathlib import Path

from bullet_journal.journal.daily import DailyLog
from bullet_journal.journal.journal import BulletJournal
from bullet_journal.journal.monthly import MonthlyLog
from bullet_journal.models.entry import Entry

TITLE = "# Bullet Journal"
EMPTY = "_Journal vide_"


def markdown_entry(entry: Entry) -> str:
    """Retourne une entree sous forme d'element de liste Markdown.

    Exemple : ``"- * • Acheter du pain — boulangerie"``.
    """
    return f"- {entry}"


# TODO (camarade) : implementer les quatre fonctions ci-dessous en
# s'inspirant de markdown_entry juste au-dessus et de
# rendering/console.py. Tests dans tests/test_markdown.py (liste dedans).


def markdown_daily_log(log: DailyLog) -> str:
    """Retourne un log journalier en Markdown.

    Exemple ::

        ## Log du 05/12/2026

        - * • Acheter du pain
        - ○ Cours de Python
    """
    # TODO (camarade) :
    #   - titre f"## Log du {log.date:%d/%m/%Y}", puis une ligne vide ;
    #   - une ligne markdown_entry(entry) par entree ;
    #   - un log sans entree : la ligne "_(vide)_" a la place des entrees.
    raise NotImplementedError("TODO : log journalier en Markdown")


def markdown_monthly_log(log: MonthlyLog) -> str:
    """Retourne un log mensuel en Markdown (titre ``## Log du mois``)."""
    # TODO (camarade) : comme markdown_daily_log avec le titre
    # f"## Log du mois {log.month:%m/%Y}".
    raise NotImplementedError("TODO : log mensuel en Markdown")


def markdown_journal(journal: BulletJournal) -> str:
    """Retourne tout le journal en Markdown.

    ``TITLE``, puis les logs mensuels et les logs journaliers, separes
    par une ligne vide. Un journal sans log donne ``TITLE`` puis
    ``EMPTY``.
    """
    # TODO (camarade) : meme logique que render_journal dans
    # rendering/console.py, en commencant par TITLE.
    raise NotImplementedError("TODO : journal en Markdown")


def export_markdown(journal: BulletJournal, path: str | Path) -> Path:
    """Ecrit le journal en Markdown dans ``path`` et retourne le chemin.

    Raises:
        PersistenceError: si le fichier ne peut pas etre ecrit.
    """
    # TODO (camarade) :
    #   - path = Path(path) ;
    #   - path.write_text(markdown_journal(journal) + "\n",
    #     encoding="utf-8") dans un try ;
    #   - except OSError as error : journaliser avec logger.error (seulement
    #     path.name, jamais le chemin complet) puis
    #     raise PersistenceError(...) from error
    #     (voir save_journal dans persistence/json_storage.py) ;
    #   - retourner path.
    raise NotImplementedError("TODO : ecrire le fichier Markdown")
