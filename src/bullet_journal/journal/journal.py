"""Point d'entree BulletJournal : le journal et ses logs."""

import logging
from collections.abc import Iterator
from datetime import date, time
from pathlib import Path

from bullet_journal.exceptions import (
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
)
from bullet_journal.journal.daily import DailyLog
from bullet_journal.journal.future import FutureLog
from bullet_journal.journal.monthly import MonthlyLog
from bullet_journal.models.entry import DateLike, Entry, to_date
from bullet_journal.models.event import Event
from bullet_journal.models.note import Note
from bullet_journal.models.state import TaskState
from bullet_journal.models.task import Task
from bullet_journal.services import migration, search

logger = logging.getLogger(__name__)


class BulletJournal:
    """Journal complet, organise en logs journaliers et mensuels.

    Choix de conception : les ``DailyLog`` sont ranges dans un
    dictionnaire indexe par date, les ``MonthlyLog`` dans un dictionnaire
    indexe par le premier jour du mois. Retrouver un log est donc
    immediat, et un log n'est cree qu'au premier acces. Une entree est
    soit dans un log journalier, soit dans un log mensuel. Les entrees
    sont toujours designees par leur identifiant unique : deux taches
    peuvent porter le meme nom.
    """

    def __init__(self) -> None:
        """Cree un journal vide."""
        self._daily_logs: dict[date, DailyLog] = {}
        self._monthly_logs: dict[date, MonthlyLog] = {}
        #: Entrees prevues pour les mois a venir (niveau 3).
        self.future_log = FutureLog()

    # --- Logs -------------------------------------------------------------

    @property
    def daily_logs(self) -> list[DailyLog]:
        """Logs journaliers existants, du plus ancien au plus recent."""
        return [self._daily_logs[day] for day in sorted(self._daily_logs)]

    def daily_log(self, day: DateLike | None = None) -> DailyLog:
        """Retourne le log du jour ``day`` (aujourd'hui par defaut).

        Le log est cree s'il n'existe pas encore.
        """
        day = date.today() if day is None else to_date(day)
        if day not in self._daily_logs:
            self._daily_logs[day] = DailyLog(day)
            logger.debug("Log journalier cree pour le %s", day)
        return self._daily_logs[day]

    @property
    def monthly_logs(self) -> list[MonthlyLog]:
        """Logs mensuels existants, du plus ancien au plus recent."""
        return [self._monthly_logs[m] for m in sorted(self._monthly_logs)]

    def monthly_log(self, month: DateLike | None = None) -> MonthlyLog:
        """Retourne le log du mois de ``month`` (mois courant par defaut).

        ``month`` peut etre n'importe quel jour du mois. Le log est cree
        s'il n'existe pas encore.
        """
        key = month_start(month)
        if key not in self._monthly_logs:
            self._monthly_logs[key] = MonthlyLog(key)
            logger.debug("Log mensuel cree pour %s", key.strftime("%m/%Y"))
        return self._monthly_logs[key]

    def _logs(self) -> Iterator[DailyLog | MonthlyLog | FutureLog]:
        """Parcourt tous les logs : mensuels, journaliers puis futur."""
        yield from self._monthly_logs.values()
        yield from self._daily_logs.values()
        yield self.future_log

    # --- Sauvegarde -------------------------------------------------------

    def save(self, path: str | Path) -> Path:
        """Sauvegarde le journal en JSON dans ``path`` et retourne le chemin.

        Raises:
            PersistenceError: si le fichier ne peut pas etre ecrit.
        """
        from bullet_journal.persistence.json_storage import save_journal

        return save_journal(self, path)

    @classmethod
    def load(cls, path: str | Path) -> "BulletJournal":
        """Charge un journal sauvegarde en JSON dans ``path``.

        Raises:
            PersistenceError: si le fichier est absent ou invalide.
        """
        # Import local : json_storage importe deja ce module.
        from bullet_journal.persistence.json_storage import load_journal

        return load_journal(path)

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

    def add_monthly_entry(self, entry: Entry) -> Entry:
        """Ajoute une entree dans le log mensuel de sa date et la retourne.

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
        """
        if not isinstance(entry, Entry):
            raise TypeError(f"Entree attendue, recu {entry!r}")
        self.monthly_log(entry.log_date).add(entry)
        logger.info(
            "Entree mensuelle ajoutee pour %s : %r (id=%s)",
            entry.log_date.strftime("%m/%Y"), entry.name, entry.id,
        )
        return entry

    def add_monthly_task(
        self,
        name: str,
        description: str = "",
        month: DateLike | None = None,
        priority: bool = False,
        idea: bool = False,
    ) -> Task:
        """Cree une tache dans le log du mois ``month`` et la retourne.

        La tache est datee du premier jour du mois.
        """
        task = Task(
            name,
            description,
            log_date=month_start(month),
            priority=priority,
            idea=idea,
        )
        self.add_monthly_entry(task)
        return task

    # --- Future Log -------------------------------------------------------

    def add_future_entry(self, entry: Entry) -> Entry:
        """Ajoute une entree au Future Log (mois de sa date) et la retourne.

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
            InvalidDateError: si l'entree est datee d'un mois passe.
        """
        try:
            self.future_log.add(entry)
        except InvalidDateError as error:
            logger.error("Ajout au Future Log refuse : %s", error)
            raise
        logger.info(
            "Entree ajoutee au Future Log pour %s : %r (id=%s)",
            entry.log_date.strftime("%m/%Y"), entry.name, entry.id,
        )
        return entry

    def add_future_task(
        self,
        name: str,
        month: DateLike,
        description: str = "",
        priority: bool = False,
        idea: bool = False,
    ) -> Task:
        """Cree une tache prevue pour le mois de ``month`` et la retourne.

        La tache est datee du premier jour du mois.

        Raises:
            InvalidDateError: si le mois est deja passe.
        """
        task = Task(
            name,
            description,
            log_date=month_start(month),
            priority=priority,
            idea=idea,
        )
        return self.add_future_entry(task)

    def pull_future(self, month: DateLike | None = None) -> list[Entry]:
        """Reporte dans le log mensuel les entrees prevues pour ``month``.

        A faire au debut de chaque mois (mois courant par defaut) : les
        entrees du Future Log pour ce mois passent dans
        ``monthly_log(month)``. Retourne les entrees deplacees.
        """
        key = month_start(month)
        moved = self.future_log.pop_month(key)
        log = self.monthly_log(key) if moved else None
        for entry in moved:
            log.add(entry)
        logger.info(
            "Future Log -> log mensuel %s : %d entree(s)",
            key.strftime("%m/%Y"), len(moved),
        )
        return moved

    def add_task(
        self,
        name: str,
        description: str = "",
        day: DateLike | None = None,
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
        day: DateLike | None = None,
    ) -> Note:
        """Cree une note dans le log du jour ``day`` et la retourne."""
        note = Note(name, description, log_date=day)
        self.add_entry(note)
        return note

    def add_event(
        self,
        name: str,
        description: str = "",
        day: DateLike | None = None,
        event_date: DateLike | None = None,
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
        return self._find(entry_id)[1]

    def _find(
        self, entry_id: str
    ) -> tuple[DailyLog | MonthlyLog | FutureLog, Entry]:
        """Retourne le log qui contient l'entree, et l'entree.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        for log in self._logs():
            for entry in log.entries:
                if entry.id == entry_id:
                    return log, entry
        logger.error("Entree introuvable : id=%s", entry_id)
        raise EntryNotFoundError(
            f"Aucune entree avec l'identifiant {entry_id!r}."
        )

    def remove_entry(self, entry_id: str) -> Entry:
        """Supprime l'entree portant cet identifiant et la retourne.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        log, entry = self._find(entry_id)
        log.remove(entry_id)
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
        self, entry_id: str, to_day: DateLike | None = None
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
        self, from_day: DateLike, to_day: DateLike | None = None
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
        _check_forward(from_day, to_day)
        log = self._daily_logs.get(from_day)
        tasks = log.active_tasks() if log else []
        if not tasks:
            return []
        return migration.migrate_tasks(tasks, self.daily_log(to_day), to_day)

    def migrate_month(
        self, from_month: DateLike, to_month: DateLike | None = None
    ) -> list[Task]:
        """Migre les taches actives du log mensuel ``from_month``.

        C'est la revue mensuelle : les taches non traitees du mois sont
        reportees dans le log mensuel de ``to_month`` (mois courant par
        defaut), datees de son premier jour. Retourne les copies.

        Raises:
            InvalidDateError: si ``to_month`` n'est pas apres
                ``from_month``.
        """
        from_month = month_start(from_month)
        to_month = month_start(to_month)
        _check_forward(from_month, to_month)
        log = self._monthly_logs.get(from_month)
        tasks = log.active_tasks() if log else []
        if not tasks:
            return []
        return migration.migrate_tasks(
            tasks, self.monthly_log(to_month), to_month
        )

    # --- Recherche --------------------------------------------------------

    def entries(self) -> list[Entry]:
        """Retourne toutes les entrees du journal, dans l'ordre des dates.

        A date egale, les entrees mensuelles viennent en premier.
        """
        all_entries = [entry for log in self._logs() for entry in log.entries]
        return sorted(all_entries, key=lambda entry: entry.log_date)

    def search(
        self,
        keyword: str = "",
        entry_type: type[Entry] | None = None,
        state: TaskState | None = None,
    ) -> list[Entry]:
        """Cherche des entrees par mot-cle, par type et/ou par etat.

        Le mot-cle est cherche dans le nom et la description, sans tenir
        compte des majuscules ni des accents. Les resultats sont dans
        l'ordre des dates. ``state`` ne garde que les taches dans cet
        etat. Voir ``services.search.search_entries``.

        Raises:
            TypeError: si un critere n'a pas le bon type.
        """
        results = search.search_entries(
            self.entries(), keyword, entry_type, state
        )
        logger.debug(
            "Recherche %r (type=%s) : %d resultat(s)",
            keyword,
            entry_type.__name__ if entry_type else "tous",
            len(results),
        )
        return results

    def active_tasks(self, day: DateLike | None = None) -> list[Task]:
        """Retourne les taches en cours (a faire ou planifiees).

        Sans ``day``, parcourt tout le journal (logs mensuels compris)
        dans l'ordre des dates ; sinon, seulement le log journalier de ce
        jour.
        """
        if day is not None:
            day = to_date(day)
            log = self._daily_logs.get(day)
            return log.active_tasks() if log else []
        tasks = [task for log in self._logs() for task in log.active_tasks()]
        # Tri stable : a date egale, les taches mensuelles restent devant.
        return sorted(tasks, key=lambda task: task.log_date)


def month_start(value: DateLike | None = None) -> date:
    """Retourne le premier jour du mois de ``value`` (mois courant si None).

    Raises:
        InvalidDateError: si ``value`` n'est pas une date valide.
    """
    day = date.today() if value is None else to_date(value)
    return day.replace(day=1)


def _check_forward(start: date, end: date) -> None:
    """Verifie qu'une migration va de ``start`` vers une date posterieure.

    Raises:
        InvalidDateError: si ``end`` n'est pas apres ``start``.
    """
    if end <= start:
        logger.error(
            "Migration refusee : %s n'est pas apres le %s", end, start
        )
        raise InvalidDateError(
            f"Une migration va vers un log plus recent : {end} "
            f"n'est pas apres le {start}."
        )
