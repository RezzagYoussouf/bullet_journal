"""Migration des taches d'un log vers un autre.

Dans un Bullet Journal, migrer une tache non terminee consiste a :

1. la recopier dans un log plus recent (le jour ou le mois suivant) ;
2. marquer l'originale avec ``>`` pour garder la trace de la migration.

La copie est une nouvelle tache (nouvel identifiant, etat TODO) qui garde
le nom, la description et les signifiants de l'originale ; son attribut
``migrated_from`` contient l'identifiant de l'originale. L'originale
passe a l'etat MIGRATED, qui est definitif.

Les fonctions de ce module fonctionnent avec n'importe quel log qui
possede une methode ``add(entry)`` : ``DailyLog`` aujourd'hui, et
``MonthlyLog`` pour la migration de mois en mois.
"""

import logging
from collections.abc import Iterable
from datetime import date
from typing import Protocol

from bullet_journal.exceptions import (
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidStateTransitionError,
)
from bullet_journal.models.entry import DateLike, Entry, to_date
from bullet_journal.models.task import Task

logger = logging.getLogger(__name__)


class SupportsAdd(Protocol):
    """Tout log dans lequel on peut ajouter une entree."""

    def add(self, entry: Entry) -> None:
        """Ajoute une entree au log."""


def check_migration(entry: Entry, to_day: DateLike) -> date:
    """Verifie qu'une entree peut etre migree vers ``to_day``.

    Retourne la date cible convertie en ``date``.

    Raises:
        InvalidEntryTypeError: si l'entree n'est pas une tache.
        InvalidStateTransitionError: si la tache n'est plus active
            (terminee, abandonnee ou deja migree).
        InvalidDateError: si ``to_day`` n'est pas posterieure a la date
            du log de la tache.
    """
    if not isinstance(entry, Task):
        raise InvalidEntryTypeError(
            f"Seules les taches peuvent etre migrees, pas un(e) "
            f"{type(entry).__name__} ({entry.name!r})."
        )
    if not entry.is_active:
        raise InvalidStateTransitionError(
            f"Impossible de migrer {entry.name!r} : la tache est a l'etat "
            f"{entry.state.name}."
        )
    target = to_date(to_day)
    if target <= entry.log_date:
        raise InvalidDateError(
            f"Une migration va vers un log plus recent : {target} n'est pas "
            f"apres le {entry.log_date}."
        )
    return target


def migrate_task(task: Task, to_day: DateLike) -> Task:
    """Migre ``task`` vers le jour ``to_day`` et retourne la copie.

    L'originale passe a l'etat MIGRATED (``>``). La copie, datee de
    ``to_day``, est a ranger dans le log cible par l'appelant.

    Raises:
        InvalidEntryTypeError, InvalidStateTransitionError,
        InvalidDateError: voir ``check_migration``.
    """
    try:
        target = check_migration(task, to_day)
    except (InvalidEntryTypeError, InvalidStateTransitionError,
            InvalidDateError) as error:
        logger.error("Migration refusee : %s", error)
        raise
    copy = Task(
        task.name,
        task.description,
        log_date=target,
        priority=task.priority,
        idea=task.idea,
    )
    copy.migrated_from = task.id
    task.migrate()
    logger.info(
        "Tache migree : %r du %s vers le %s (nouvel id=%s)",
        task.name, task.log_date, target, copy.id,
    )
    return copy


def migrate_tasks(
    tasks: Iterable[Task],
    target_log: SupportsAdd,
    to_day: DateLike,
) -> list[Task]:
    """Migre plusieurs taches dans ``target_log`` et retourne les copies.

    Toutes les taches sont verifiees avant la premiere migration : si une
    seule est invalide, aucune n'est migree.

    Raises:
        InvalidEntryTypeError, InvalidStateTransitionError,
        InvalidDateError: voir ``check_migration``.
    """
    tasks = list(tasks)
    try:
        for task in tasks:
            check_migration(task, to_day)
    except (InvalidEntryTypeError, InvalidStateTransitionError,
            InvalidDateError) as error:
        logger.error("Migration groupee refusee : %s", error)
        raise
    copies = []
    for task in tasks:
        copy = migrate_task(task, to_day)
        target_log.add(copy)
        copies.append(copy)
    return copies
