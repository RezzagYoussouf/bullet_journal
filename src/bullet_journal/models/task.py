"""Classe Task : une tache du Bullet Journal."""

from bullet_journal.models.entry import Entry
from bullet_journal.models.state import TaskState


class Task(Entry):
    """Tache avec un etat et des signifiants facultatifs.

    Une tache commence toujours dans l'etat ``TaskState.TODO``.
    L'etat est en lecture seule : il ne pourra changer qu'a travers
    ``change_state()`` (etape 5) pour garantir le respect des transitions.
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

    # TODO etape 5 : ajouter ici le cycle de vie de la tache.
    #   - change_state(new_state) : seule methode qui modifie self._state,
    #     verifie la table des transitions du README (section 2) et leve
    #     InvalidStateTransitionError si la transition est interdite.
    #   - complete(), migrate(), schedule(), cancel() : raccourcis qui
    #     appellent change_state() avec l'etat correspondant.
