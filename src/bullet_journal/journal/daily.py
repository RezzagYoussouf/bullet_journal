"""Log journalier DailyLog : les entrees d'un jour donne."""

from datetime import date

from bullet_journal.exceptions import EntryNotFoundError, InvalidDateError
from bullet_journal.models.entry import DateLike, Entry, to_date
from bullet_journal.models.task import Task


class DailyLog:
    """Ensemble des entrees d'un jour donne."""

    def __init__(self, log_date: DateLike | None = None) -> None:
        """Cree un log vide pour ``log_date`` (aujourd'hui par defaut)."""
        self.date = date.today() if log_date is None else to_date(log_date)
        self.entries: list[Entry] = []

    def add(self, entry: Entry) -> None:
        """Ajoute une entree au log.

        Une entree deja presente (meme identifiant) n'est pas ajoutee
        une seconde fois.

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
            InvalidDateError: si la date de l'entree n'est pas celle du log.
        """
        if not isinstance(entry, Entry):
            raise TypeError(f"Entree attendue, recu {entry!r}")
        if entry.log_date != self.date:
            raise InvalidDateError(
                f"L'entree est datee du {entry.log_date}, "
                f"le log est celui du {self.date}."
            )
        if entry not in self.entries:
            self.entries.append(entry)

    def remove(self, entry_id: str) -> Entry:
        """Retire et retourne l'entree portant cet identifiant.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        for index, entry in enumerate(self.entries):
            if entry.id == entry_id:
                return self.entries.pop(index)
        raise EntryNotFoundError(
            f"Aucune entree avec l'identifiant {entry_id!r}."
        )

    def active_tasks(self) -> list[Task]:
        """Retourne les taches encore a traiter (a faire ou planifiees)."""
        return [
            entry
            for entry in self.entries
            if isinstance(entry, Task) and entry.is_active
        ]
