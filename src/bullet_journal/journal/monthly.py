"""Log mensuel MonthlyLog : les entrees d'un mois donne."""

from datetime import date

from bullet_journal.models.entry import Entry
from bullet_journal.models.task import Task


class MonthlyLog:
    """Ensemble des entrees d'un mois donne.

    Le mois est represente par la date de son premier jour : le log de
    decembre 2026 a ``month == date(2026, 12, 1)``. Une entree appartient
    au mois si sa ``log_date`` tombe n'importe quel jour de ce mois.
    """

    # TODO (camarade) : implementer cette classe en s'inspirant de
    # DailyLog (journal/daily.py), qui fonctionne presque pareil.
    # Ensuite, ecrire les tests dans tests/test_monthly_log.py (le
    # fichier contient deja la liste des cas a tester).

    def __init__(self, month=None) -> None:
        """Cree un log vide pour ``month`` (mois courant par defaut).

        ``month`` peut etre n'importe quel jour du mois (date, datetime ou
        chaine ISO). Exemple : ``MonthlyLog("2026-12-17").month`` vaut
        ``date(2026, 12, 1)``.
        """
        # TODO (camarade) :
        #   - si month est None, prendre date.today() ; sinon to_date(month)
        #     (a importer depuis bullet_journal.models.entry) ;
        #   - ramener au premier jour du mois : d.replace(day=1) ;
        #   - stocker dans self.month ;
        #   - self.entries : liste vide (annotee list[Entry]).
        raise NotImplementedError("TODO : initialiser le log mensuel")

    def contains_date(self, day: date) -> bool:
        """Indique si ``day`` tombe dans le mois de ce log."""
        # TODO (camarade) : comparer l'annee ET le mois de day avec ceux
        # de self.month (attention : decembre 2025 != decembre 2026).
        raise NotImplementedError("TODO : tester l'appartenance au mois")

    def add(self, entry: Entry) -> None:
        """Ajoute une entree au log (sans doublon).

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
            InvalidDateError: si l'entree n'est pas datee de ce mois.
        """
        # TODO (camarade) : comme DailyLog.add, mais utiliser
        # self.contains_date(entry.log_date) pour verifier la date.
        raise NotImplementedError("TODO : ajouter une entree")

    def remove(self, entry_id: str) -> Entry:
        """Retire et retourne l'entree portant cet identifiant.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        # TODO (camarade) : identique a DailyLog.remove.
        raise NotImplementedError("TODO : retirer une entree")

    def active_tasks(self) -> list[Task]:
        """Retourne les taches encore a traiter (a faire ou planifiees)."""
        # TODO (camarade) : identique a DailyLog.active_tasks.
        raise NotImplementedError("TODO : lister les taches actives")
