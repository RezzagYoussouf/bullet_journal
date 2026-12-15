"""Recherche d'entrees par mot-cle et par type.

La recherche ignore les majuscules et les accents : ``"reunion"`` trouve
``"Réunion d'équipe"``. Elle porte sur le nom et sur la description.
"""

import unicodedata
from collections.abc import Iterable

from bullet_journal.models.entry import Entry
from bullet_journal.models.state import TaskState
from bullet_journal.models.task import Task


def normalize(text: str) -> str:
    """Retourne ``text`` sans accents et en minuscules (pour comparer).

    Exemple : ``normalize("Réunion")`` vaut ``"reunion"``.
    """
    decomposed = unicodedata.normalize("NFD", text)
    without_accents = "".join(
        char for char in decomposed if not unicodedata.combining(char)
    )
    return without_accents.casefold()


def matches(entry: Entry, keyword: str) -> bool:
    """Indique si ``keyword`` apparait dans le nom ou la description."""
    needle = normalize(keyword.strip())
    return (
        needle in normalize(entry.name)
        or needle in normalize(entry.description)
    )


def search_entries(
    entries: Iterable[Entry],
    keyword: str = "",
    entry_type: type[Entry] | None = None,
    state: TaskState | None = None,
) -> list[Entry]:
    """Retourne les entrees qui correspondent a tous les criteres donnes.

    Args:
        entries: entrees a filtrer (leur ordre est conserve).
        keyword: mot-cle cherche dans le nom et la description ; une
            chaine vide ne filtre rien.
        entry_type: ne garder que ce type (``Task``, ``Event``,
            ``Note``...) ; ``None`` garde tous les types.
        state: ne garder que les taches dans cet etat
            (``TaskState.TODO``...) ; les notes et les evenements sont
            alors exclus. ``None`` ne filtre rien.

    Raises:
        TypeError: si ``keyword`` n'est pas une chaine, si
            ``entry_type`` n'est pas une sous-classe d'``Entry`` ou si
            ``state`` n'est pas un ``TaskState``.
    """
    if not isinstance(keyword, str):
        raise TypeError(f"Mot-cle attendu (str), recu {keyword!r}")
    if entry_type is not None and not (
        isinstance(entry_type, type) and issubclass(entry_type, Entry)
    ):
        raise TypeError(f"Type d'entree attendu, recu {entry_type!r}")
    if state is not None and not isinstance(state, TaskState):
        raise TypeError(f"Etat de tache attendu, recu {state!r}")

    results = list(entries)
    if keyword.strip():
        results = [entry for entry in results if matches(entry, keyword)]
    if entry_type is not None:
        results = [entry for entry in results if isinstance(entry, entry_type)]

    if state is not None:
        # Seules les taches ont un etat : notes et evenements sont exclus.
        results = [
            entry
            for entry in results
            if isinstance(entry, Task) and entry.state is state
        ]
    return results
