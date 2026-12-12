"""Classe de base abstraite commune a toutes les entrees."""

import uuid
from abc import ABC, abstractmethod
from datetime import date, datetime

from bullet_journal.exceptions import EmptyNameError, InvalidDateError

# Valeurs acceptees partout ou une date est attendue.
DateLike = date | datetime | str


def to_date(value: DateLike) -> date:
    """Convertit une valeur en objet ``date``.

    Accepte un ``date``, un ``datetime`` ou une chaine ISO ``AAAA-MM-JJ``.
    Leve ``InvalidDateError`` si la conversion est impossible.
    """
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError as exc:
            raise InvalidDateError(f"Date invalide : {value!r}") from exc
    raise InvalidDateError(
        f"Type de date non supporte : {type(value).__name__}"
    )


class Entry(ABC):
    """Entree generique du Bullet Journal.

    Chaque entree possede un identifiant unique, un nom obligatoire,
    une description facultative, une date de creation automatique et
    la date du log auquel elle appartient.
    """

    def __init__(
        self,
        name: str,
        description: str = "",
        log_date: DateLike | None = None,
    ) -> None:
        """Cree une entree et valide ses donnees."""
        self.id: str = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.created_at: datetime = datetime.now()
        self.log_date = date.today() if log_date is None else log_date

    @property
    def name(self) -> str:
        """Nom de l'entree, jamais vide."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise EmptyNameError("Le nom d'une entree ne peut pas etre vide.")
        self._name = value.strip()

    @property
    def description(self) -> str:
        """Description facultative de l'entree."""
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = "" if value is None else str(value)

    @property
    def log_date(self) -> date:
        """Date du log auquel appartient l'entree."""
        return self._log_date

    @log_date.setter
    def log_date(self, value: DateLike) -> None:
        self._log_date = to_date(value)

    @abstractmethod
    def to_symbol(self) -> str:
        """Retourne le symbole Bullet Journal de l'entree."""

    def validate(self) -> None:
        """Verifie la coherence de l'entree, leve une exception sinon."""
        self.name = self._name
        self.log_date = self._log_date

    def signifiers(self) -> str:
        """Retourne les signifiants affiches avant le symbole.

        Vide par defaut ; ``Task`` le redefinit pour ``*`` et ``!``.
        """
        return ""

    def display_name(self) -> str:
        """Retourne le nom tel qu'il doit etre affiche.

        Le nom brut par defaut ; ``Task`` le barre si elle est abandonnee.
        """
        return self.name

    def __str__(self) -> str:
        """Retourne l'affichage court de l'entree."""
        text = f"{self.to_symbol()} {self.display_name()}"
        if self.signifiers():
            text = f"{self.signifiers()} {text}"
        if self.description:
            text += f" — {self.description}"
        return text

    def __repr__(self) -> str:
        """Retourne une representation de debogage."""
        return (
            f"{type(self).__name__}(id={self.id!r}, name={self.name!r}, "
            f"log_date={self.log_date.isoformat()!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Deux entrees sont egales si elles ont le meme identifiant."""
        if not isinstance(other, Entry):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        """Hache l'entree selon son identifiant."""
        return hash(self.id)
