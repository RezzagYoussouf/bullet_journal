"""Classe Task : une tache du Bullet Journal."""

from bullet_journal.exceptions import InvalidStateTransitionError
from bullet_journal.models.entry import Entry
from bullet_journal.models.state import ACTIVE_STATES, TaskState


class Task(Entry):
    """Tache avec un etat et des signifiants facultatifs.

    Une tache commence toujours dans l'etat ``TaskState.TODO``.
    L'etat est en lecture seule : il ne change qu'a travers
    ``change_state()``, qui applique la table des transitions.
    """

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date=None,
        priority: bool = False,
        idea: bool = False,
    ):
        """Cree une tache a faire."""
        super().__init__(name, description, log_date)
        self._state = TaskState.TODO
        self.priority = bool(priority)
        self.idea = bool(idea)

    @property
    def state(self) -> TaskState:
        """Etat courant de la tache (lecture seule)."""
        return self._state

    @property
    def is_active(self) -> bool:
        """Indique si la tache reste a traiter (a faire ou planifiee)."""
        return self._state in ACTIVE_STATES

    def to_symbol(self) -> str:
        """Retourne le symbole correspondant a l'etat courant."""
        return self._state.symbol

    def signifiers(self) -> str:
        """Retourne ``*`` si prioritaire et ``!`` si c'est une idee."""
        marks = ""
        if self.priority:
            marks += "*"
        if self.idea:
            marks += "!"
        return marks

    def change_state(self, new_state: TaskState) -> None:
        """Fait passer la tache dans ``new_state`` si la transition existe.

        Seule methode autorisee a modifier l'etat. Rester dans le meme
        etat est permis et ne change rien.

        Raises:
            TypeError: si ``new_state`` n'est pas un ``TaskState``.
            InvalidStateTransitionError: si la transition est interdite.
        """
        if not isinstance(new_state, TaskState):
            raise TypeError(
                f"Etat attendu de type TaskState, recu {new_state!r}"
            )
        if not self._state.can_transition_to(new_state):
            raise InvalidStateTransitionError(
                f"Transition interdite pour {self.name!r} : "
                f"{self._state.name} -> {new_state.name}"
            )
        self._state = new_state

    def reopen(self) -> None:
        """Remet la tache a faire."""
        self.change_state(TaskState.TODO)

    def complete(self) -> None:
        """Marque la tache comme terminee."""
        self.change_state(TaskState.COMPLETED)

    def migrate(self) -> None:
        """Marque la tache comme migree vers un autre log."""
        self.change_state(TaskState.MIGRATED)

    def schedule(self) -> None:
        """Marque la tache comme planifiee dans le futur."""
        self.change_state(TaskState.SCHEDULED)

    def cancel(self) -> None:
        """Abandonne la tache."""
        self.change_state(TaskState.ABANDONED)
