"""Enumeration des etats possibles d'une tache et transitions autorisees."""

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

    def can_transition_to(self, new_state: "TaskState") -> bool:
        """Indique si le passage de cet etat vers ``new_state`` est permis."""
        return new_state in ALLOWED_TRANSITIONS[self]


_SYMBOLS = {
    TaskState.TODO: "•",
    TaskState.COMPLETED: "×",
    TaskState.MIGRATED: ">",
    TaskState.SCHEDULED: "<",
    # Dans le Bullet Journal, une tache abandonnee garde sa puce et son nom
    # est barre (voir Task.display_name) : il n'y a pas de symbole dedie.
    TaskState.ABANDONED: "•",
}

# Table des transitions (README, section 2) : etat actuel -> etats permis.
# Rester dans le meme etat est toujours permis (operation sans effet).
ALLOWED_TRANSITIONS = {
    TaskState.TODO: frozenset(TaskState),
    TaskState.COMPLETED: frozenset({TaskState.COMPLETED}),
    # Migrer = l'original garde ">" et une copie active part dans le log
    # cible (services/migration.py) : l'original est donc definitif.
    TaskState.MIGRATED: frozenset({TaskState.MIGRATED}),
    TaskState.SCHEDULED: frozenset(TaskState),
    TaskState.ABANDONED: frozenset({TaskState.ABANDONED}),
}

# Etats dans lesquels une tache reste "a traiter" (utile pour la migration).
ACTIVE_STATES = frozenset({TaskState.TODO, TaskState.SCHEDULED})
