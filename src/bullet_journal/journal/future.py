"""Future Log : les entrees prevues pour les mois a venir (niveau 3).

Dans un Bullet Journal, le Future Log recueille ce qui concerne un mois
futur (« en mars : renouveler le passeport »). Quand ce mois arrive, ses
entrees sont reportees dans le log mensuel (voir
``BulletJournal.pull_future``).
"""

from datetime import date

from bullet_journal.exceptions import EntryNotFoundError, InvalidDateError
from bullet_journal.models.entry import DateLike, Entry, to_date
from bullet_journal.models.task import Task


def month_key(value: DateLike) -> date:
    """Retourne le premier jour du mois de ``value``."""
    return to_date(value).replace(day=1)


class FutureLog:
    """Entrees des mois a venir, rangees par mois.

    Une entree est rangee sous le mois de sa ``log_date``. Les mois deja
    passes sont refuses : le mois courant et les suivants sont acceptes.
    """

    def __init__(self) -> None:
        """Cree un Future Log vide."""
        self._months: dict[date, list[Entry]] = {}

    @property
    def months(self) -> list[date]:
        """Mois ayant au moins une entree, du plus proche au plus lointain."""
        return sorted(month for month, items in self._months.items() if items)

    @property
    def entries(self) -> list[Entry]:
        """Toutes les entrees, dans l'ordre des mois puis d'ajout."""
        return [
            entry for month in self.months for entry in self._months[month]
        ]

    def add(self, entry: Entry, today: DateLike | None = None) -> None:
        """Ajoute une entree sous le mois de sa date (sans doublon).

        ``today`` sert de reference pour refuser les mois passes
        (aujourd'hui par defaut).

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
            InvalidDateError: si l'entree est datee d'un mois passe.
        """
        if not isinstance(entry, Entry):
            raise TypeError(f"Entree attendue, recu {entry!r}")
        current = month_key(date.today() if today is None else today)
        month = month_key(entry.log_date)
        if month < current:
            raise InvalidDateError(
                f"Le Future Log concerne les mois a venir : "
                f"{month:%m/%Y} est deja passe."
            )
        items = self._months.setdefault(month, [])
        if entry not in items:
            items.append(entry)

    def entries_for(self, month: DateLike) -> list[Entry]:
        """Retourne les entrees prevues pour le mois de ``month``."""
        return list(self._months.get(month_key(month), []))

    def remove(self, entry_id: str) -> Entry:
        """Retire et retourne l'entree portant cet identifiant.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        for items in self._months.values():
            for index, entry in enumerate(items):
                if entry.id == entry_id:
                    return items.pop(index)
        raise EntryNotFoundError(
            f"Aucune entree avec l'identifiant {entry_id!r}."
        )

    def pop_month(self, month: DateLike) -> list[Entry]:
        """Retire et retourne toutes les entrees du mois de ``month``."""
        return self._months.pop(month_key(month), [])

    def active_tasks(self) -> list[Task]:
        """Retourne les taches encore a traiter, dans l'ordre des mois."""
        return [
            entry for entry in self.entries
            if isinstance(entry, Task) and entry.is_active
        ]
