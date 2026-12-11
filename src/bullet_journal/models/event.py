"""Classe Event : un evenement du Bullet Journal."""

from datetime import date, time

from bullet_journal.exceptions import InvalidDateError
from bullet_journal.models.entry import DateLike, Entry, to_date


class Event(Entry):
    """Evenement avec une date et une heure facultative."""

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date: DateLike | None = None,
        event_date: DateLike | None = None,
        event_time: time | str | None = None,
    ) -> None:
        """Cree un evenement."""
        super().__init__(name, description, log_date)
        self.event_date = event_date
        self.event_time = event_time

    @property
    def event_date(self) -> date:
        """Date de l'evenement (par defaut, la date du log)."""
        return self._event_date

    @event_date.setter
    def event_date(self, value: DateLike | None) -> None:
        if value is None:
            self._event_date = self.log_date
        else:
            self._event_date = to_date(value)

    @property
    def event_time(self) -> time | None:
        """Heure facultative de l'evenement."""
        return self._event_time

    @event_time.setter
    def event_time(self, value: time | str | None) -> None:
        if value is None or isinstance(value, time):
            self._event_time = value
        elif isinstance(value, str):
            try:
                self._event_time = time.fromisoformat(value.strip())
            except ValueError as exc:
                raise InvalidDateError(
                    f"Heure invalide : {value!r}"
                ) from exc
        else:
            raise InvalidDateError(
                f"Type d'heure non supporte : {type(value).__name__}"
            )

    def to_symbol(self) -> str:
        """Retourne le symbole d'un evenement."""
        return "○"
