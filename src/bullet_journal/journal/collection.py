"""Collections personnalisees : listes thematiques d'entrees (niveau 3).

Une collection regroupe des entrees autour d'un theme (« Livres a
lire », « Idees de cadeaux »), independamment de leur date.
"""

from bullet_journal.models.entry import Entry


class Collection:
    """Liste nommee d'entrees, sans doublon, dans l'ordre d'ajout."""

    # TODO (camarade) : implementer cette classe. Modele : DailyLog
    # (journal/daily.py) pour add / remove. Tests dans
    # tests/test_collections.py (liste des cas dedans).

    def __init__(self, name: str) -> None:
        """Cree une collection vide nommee ``name``.

        Raises:
            EmptyNameError: si ``name`` est vide ou ne contient que des
                espaces.
        """
        # TODO (camarade) :
        #   - si name n'est pas une str ou si name.strip() est vide :
        #     lever EmptyNameError (bullet_journal.exceptions) ;
        #   - self.name = name.strip() ;
        #   - self.entries : liste vide (annotee list[Entry]).
        raise NotImplementedError("TODO : creer la collection")

    def add(self, entry: Entry) -> None:
        """Ajoute une entree (ignoree si elle y est deja).

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
        """
        # TODO (camarade) : comme DailyLog.add, sans verification de date.
        raise NotImplementedError("TODO : ajouter une entree")

    def remove(self, entry_id: str) -> Entry:
        """Retire et retourne l'entree portant cet identifiant.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        # TODO (camarade) : identique a DailyLog.remove.
        raise NotImplementedError("TODO : retirer une entree")

    def __len__(self) -> int:
        """Retourne le nombre d'entrees de la collection."""
        # TODO (camarade) : return len(self.entries)
        raise NotImplementedError("TODO : taille de la collection")
