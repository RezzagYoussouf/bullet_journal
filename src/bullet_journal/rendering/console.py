"""Affichage console du journal avec les symboles du Bullet Journal.

Chaque fonction retourne une chaine (elle n'affiche rien elle-meme) :
c'est plus simple a tester, et l'appelant choisit d'utiliser ``print``.
"""

from collections.abc import Iterable

from bullet_journal.journal.daily import DailyLog
from bullet_journal.journal.journal import BulletJournal
from bullet_journal.journal.monthly import MonthlyLog
from bullet_journal.models.entry import Entry

INDENT = "  "
EMPTY = INDENT + "(vide)"

LEGEND = (
    ("•", "tache a faire"),
    ("×", "tache terminee"),
    (">", "tache migree"),
    ("<", "tache planifiee"),
    ("•̶", "tache abandonnee (nom barre)"),
    ("○", "evenement"),
    ("–", "note"),
    ("*", "priorite"),
    ("!", "idee"),
)


def render_legend() -> str:
    """Retourne la legende des symboles, un symbole par ligne."""
    lines = ["Legende :"]
    lines += [f"{INDENT}{symbol}  {meaning}" for symbol, meaning in LEGEND]
    return "\n".join(lines)


def render_entries(entries: Iterable[Entry]) -> str:
    """Retourne les entrees, une par ligne et indentees.

    Retourne ``EMPTY`` s'il n'y a aucune entree.
    """
    lines = [f"{INDENT}{entry}" for entry in entries]
    return "\n".join(lines) if lines else EMPTY


# TODO (camarade) : implementer les trois fonctions ci-dessous en
# s'inspirant de render_legend et render_entries juste au-dessus.
# Tests a ecrire dans tests/test_console.py (liste des cas dedans).


def render_daily_log(log: DailyLog) -> str:
    """Retourne un log journalier : un titre puis ses entrees.

    Exemple ::

        Log du 05/12/2026
          * • Acheter du pain
          ○ Anniversaire de Lea
    """
    # TODO (camarade) :
    #   - titre : f"Log du {log.date:%d/%m/%Y}"
    #   - puis render_entries(log.entries) sur la ligne suivante
    #   - relier les deux avec "\n"
    raise NotImplementedError("TODO : afficher un log journalier")


def render_monthly_log(log: MonthlyLog) -> str:
    """Retourne un log mensuel : un titre puis ses entrees.

    Exemple ::

        Log du mois 12/2026
          • Payer le loyer
    """
    # TODO (camarade) : comme render_daily_log, avec le titre
    # f"Log du mois {log.month:%m/%Y}".
    raise NotImplementedError("TODO : afficher un log mensuel")


def render_journal(journal: BulletJournal) -> str:
    """Retourne tout le journal : logs mensuels puis logs journaliers.

    Les blocs sont separes par une ligne vide. Un journal sans aucun log
    donne ``"Journal vide"``.
    """
    # TODO (camarade) :
    #   - construire une liste de blocs : render_monthly_log(log) pour
    #     chaque log de journal.monthly_logs, puis render_daily_log(log)
    #     pour chaque log de journal.daily_logs ;
    #   - si la liste est vide, retourner "Journal vide" ;
    #   - sinon retourner "\n\n".join(blocs).
    raise NotImplementedError("TODO : afficher tout le journal")
