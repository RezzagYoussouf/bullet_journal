"""Enumeration des etats possibles d'une tache."""

from enum import Enum


class TaskState(Enum):
    """Etat d'une tache dans son cycle de vie."""

    TODO = "todo"
    COMPLETED = "completed"
    MIGRATED = "migrated"
    SCHEDULED = "scheduled"
    ABANDONED = "abandoned"

    @property
    def symbol(self) -> str:
        """Retourne le symbole Bullet Journal associe a l'etat."""
        return _SYMBOLS[self]


_SYMBOLS = {
    TaskState.TODO: "•",
    TaskState.COMPLETED: "×",
    TaskState.MIGRATED: ">",
    TaskState.SCHEDULED: "<",
    TaskState.ABANDONED: "~",
}
