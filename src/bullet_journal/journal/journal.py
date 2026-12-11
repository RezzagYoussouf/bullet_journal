"""Point d'entree BulletJournal : le journal et ses logs journaliers."""

import logging
from datetime import date, time

from bullet_journal.exceptions import (
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)
from bullet_journal.journal.daily import DailyLog
from bullet_journal.models.entry import Entry, to_date
from bullet_journal.models.event import Event
from bullet_journal.models.note import Note
from bullet_journal.models.task import Task
from bullet_journal.services import migration

logger = logging.getLogger(__name__)


class BulletJournal:
    """Journal complet, organise en logs journaliers.

    Choix de conception : les ``DailyLog`` sont ranges dans un
    dictionnaire indexe par date. Retrouver le log d'un jour est donc
    immediat, et un log n'est cree qu'au premier ajout d'une entree a
    cette date. Les entrees sont toujours designees par leur identifiant
    unique : deux taches peuvent porter le meme nom.
    """

    def __init__(self) -> None:
        """Cree un journal vide."""
        self._daily_logs: dict[date, DailyLog] = {}

    # --- Logs -------------------------------------------------------------

    @property
    def daily_logs(self) -> list[DailyLog]:
        """Logs journaliers existants, du plus ancien au plus recent."""
        return [self._daily_logs[day] for day in sorted(self._daily_logs)]

    def daily_log(self, day: date | str | None = None) -> DailyLog:
        """Retourne le log du jour ``day`` (aujourd'hui par defaut).

        Le log est cree s'il n'existe pas encore.
        """
        day = date.today() if day is None else to_date(day)
        if day not in self._daily_logs:
            self._daily_logs[day] = DailyLog(day)
            logger.debug("Log journalier cree pour le %s", day)
        return self._daily_logs[day]

    # --- Entrees ----------------------------------------------------------

    def add_entry(self, entry: Entry) -> Entry:
        """Ajoute une entree dans le log de sa date et la retourne.

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
        """
        if not isinstance(entry, Entry):
            raise TypeError(f"Entree attendue, recu {entry!r}")
        self.daily_log(entry.log_date).add(entry)
        logger.info(
            "Entree ajoutee le %s : %r (id=%s)",
            entry.log_date, entry.name, entry.id,
        )
        return entry

    def add_task(
        self,
        name: str,
        description: str = "",
        day: date | str | None = None,
        priority: bool = False,
        idea: bool = False,
    ) -> Task:
        """Cree une tache dans le log du jour ``day`` et la retourne.

        Raccourci pour le cas le plus courant : ajouter une tache au
        journal du jour.
        """
        task = Task(
            name,
            description,
            log_date=day,
            priority=priority,
            idea=idea,
        )
        self.add_entry(task)
        return task

    def add_note(
        self,
        name: str,
        description: str = "",
        day: date | str | None = None,
    ) -> Note:
        """Cree une note dans le log du jour ``day`` et la retourne."""
        note = Note(name, description, log_date=day)
        self.add_entry(note)
        return note

    def add_event(
        self,
        name: str,
        description: str = "",
        day: date | str | None = None,
        event_date: date | str | None = None,
        event_time: time | str | None = None,
    ) -> Event:
        """Cree un evenement dans le log du jour ``day`` et le retourne.

        ``event_date`` vaut par defaut la date du log ; ``event_time``
        est facultative (objet ``time`` ou chaine ``HH:MM``).
        """
        event = Event(
            name,
            description,
            log_date=day,
            event_date=event_date,
            event_time=event_time,
        )
        self.add_entry(event)
        return event

    def get_entry(self, entry_id: str) -> Entry:
        """Retourne l'entree portant cet identifiant.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        for log in self._daily_logs.values():
            for entry in log.entries:
                if entry.id == entry_id:
                    return entry
        logger.error("Entree introuvable : id=%s", entry_id)
        raise EntryNotFoundError(
            f"Aucune entree avec l'identifiant {entry_id!r}."
        )

    def remove_entry(self, entry_id: str) -> Entry:
        """Supprime l'entree portant cet identifiant et la retourne.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        entry = self.get_entry(entry_id)
        self._daily_logs[entry.log_date].remove(entry_id)
        logger.info("Entree supprimee : %r (id=%s)", entry.name, entry_id)
        return entry

    # --- Taches -----------------------------------------------------------

    def get_task(self, entry_id: str) -> Task:
        """Retourne la tache portant cet identifiant.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
            InvalidEntryTypeError: si l'entree n'est pas une tache.
        """
        entry = self.get_entry(entry_id)
        if not isinstance(entry, Task):
            logger.error(
                "Operation de tache sur un(e) %s : id=%s",
                type(entry).__name__, entry_id,
            )
            raise InvalidEntryTypeError(
                f"{entry.name!r} est un(e) {type(entry).__name__}, "
                "pas une tache."
            )
        return entry

    def complete_task(self, entry_id: str) -> Task:
        """Marque la tache comme terminee et la retourne.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
            InvalidEntryTypeError: si l'entree n'est pas une tache.
            InvalidStateTransitionError: si la tache ne peut pas etre
                terminee (par exemple si elle est abandonnee).
        """
        task = self.get_task(entry_id)
        task.complete()
        return task

    # --- Migration --------------------------------------------------------

    def migrate_task(
        self, entry_id: str, to_day: date | str | None = None
    ) -> Task:
        """Migre une tache vers le log de ``to_day`` (aujourd'hui par defaut).

        L'originale reste dans son log avec le symbole ``>`` ; la copie
        retournee est ajoutee au log cible.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
            InvalidEntryTypeError: si l'entree n'est pas une tache.
            InvalidStateTransitionError: si la tache n'est plus active.
            InvalidDateError: si ``to_day`` n'est pas apres la date de la
                tache.
        """
        task = self.get_task(entry_id)
        to_day = date.today() if to_day is None else to_day
        copy = migration.migrate_task(task, to_day)
        return self.add_entry(copy)

    def migrate_day(
        self, from_day: date | str, to_day: date | str | None = None
    ) -> list[Task]:
        """Migre toutes les taches actives de ``from_day`` vers ``to_day``.

        C'est la revue quotidienne du Bullet Journal : les taches non
        traitees de la veille sont reportees dans le log du jour
        (``to_day`` vaut aujourd'hui par defaut). Retourne les copies.

        Raises:
            InvalidDateError: si ``to_day`` n'est pas apres ``from_day``.
        """
        from_day = to_date(from_day)
        to_day = date.today() if to_day is None else to_date(to_day)
        if to_day <= from_day:
            logger.error(
                "Migration refusee : %s n'est pas apres le %s",
                to_day, from_day,
            )
            raise InvalidDateError(
                f"Une migration va vers un log plus recent : {to_day} "
                f"n'est pas apres le {from_day}."
            )
        tasks = self.active_tasks(from_day)
        if not tasks:
            return []
        return migration.migrate_tasks(tasks, self.daily_log(to_day), to_day)

    def active_tasks(self, day: date | str | None = None) -> list[Task]:
        """Retourne les taches en cours (a faire ou planifiees).

        Sans ``day``, parcourt tout le journal dans l'ordre des dates ;
        sinon, seulement le log de ce jour.
        """
        if day is not None:
            day = to_date(day)
            log = self._daily_logs.get(day)
            return log.active_tasks() if log else []
        return [task for log in self.daily_logs for task in log.active_tasks()]
