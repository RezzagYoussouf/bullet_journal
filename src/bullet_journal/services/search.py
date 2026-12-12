"""Recherche d'entrees par mot-cle et par type.

La recherche ignore les majuscules et les accents : ``"reunion"`` trouve
``"Réunion d'équipe"``. Elle porte sur le nom et sur la description.
"""

import unicodedata
from collections.abc import Iterable

from bullet_journal.models.entry import Entry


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
) -> list[Entry]:
    """Retourne les entrees qui correspondent a tous les criteres donnes.

    Args:
        entries: entrees a filtrer (leur ordre est conserve).
        keyword: mot-cle cherche dans le nom et la description ; une
            chaine vide ne filtre rien.
        entry_type: ne garder que ce type (``Task``, ``Event``,
            ``Note``...) ; ``None`` garde tous les types.

    Raises:
        TypeError: si ``keyword`` n'est pas une chaine ou si
            ``entry_type`` n'est pas une sous-classe d'``Entry``.
    """
    if not isinstance(keyword, str):
        raise TypeError(f"Mot-cle attendu (str), recu {keyword!r}")
    if entry_type is not None and not (
        isinstance(entry_type, type) and issubclass(entry_type, Entry)
    ):
        raise TypeError(f"Type d'entree attendu, recu {entry_type!r}")

    results = list(entries)
    if keyword.strip():
        results = [entry for entry in results if matches(entry, keyword)]
    if entry_type is not None:
        results = [entry for entry in results if isinstance(entry, entry_type)]

    # TODO (camarade) : ajouter un filtre par etat de tache.
    #   1. Ajouter le parametre ``state: TaskState | None = None`` a la
    #      signature (et dans la docstring, section Args).
    #   2. Si ``state`` n'est pas None, ne garder que les entrees qui sont
    #      des ``Task`` ET dont ``entry.state is state`` (les notes et les
    #      evenements sont donc exclus).
    #   3. Si ``state`` n'est ni None ni un TaskState -> TypeError.
    #   4. Transmettre ce parametre dans ``BulletJournal.search``
    #      (journal/journal.py).
    #   Tests a ecrire en bas de tests/test_search.py (liste dedans).
    return results
