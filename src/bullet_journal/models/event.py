"""Classe Event : un evenement du Bullet Journal."""

from bullet_journal.models.entry import Entry


class Event(Entry):
    """Evenement avec une date et une heure facultative."""

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date=None,
        event_date=None,
        event_time=None,
    ):
        """Cree un evenement."""
        super().__init__(name, description, log_date)
        # TODO (camarade) : initialiser self.event_date et self.event_time.
        #   - event_date : si None, prendre self.log_date. Sinon convertir
        #     avec to_date() (from bullet_journal.models.entry import
        #     to_date), qui leve deja InvalidDateError si besoin.
        #   - event_time : facultatif (None autorise). Accepter un objet
        #     datetime.time ou une chaine "HH:MM" (time.fromisoformat).
        #     Tout autre valeur -> lever InvalidDateError.
        #   Conseil : utiliser des proprietes (@property + setter) comme
        #   pour log_date dans entry.py, pour valider aussi les
        #   modifications apres creation.

    def to_symbol(self) -> str:
        """Retourne le symbole d'un evenement."""
        # TODO (camarade) : retourner le cercle "○" (U+25CB).
        raise NotImplementedError("TODO : retourner le symbole d'un evenement")
