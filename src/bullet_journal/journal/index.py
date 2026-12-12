"""Index des collections : retrouver une collection par son nom (niveau 3)."""

from bullet_journal.journal.collection import Collection


class Index:
    """Ensemble des collections du journal, indexees par nom.

    Deux collections ne peuvent pas porter le meme nom. La comparaison
    des noms ignore les majuscules et les espaces autour : « Livres » et
    « livres  » designent la meme collection.
    """

    # TODO (camarade) : implementer cette classe. Les exceptions
    # DuplicateCollectionError et CollectionNotFoundError existent deja
    # dans bullet_journal/exceptions.py. Tests dans
    # tests/test_collections.py.

    def __init__(self) -> None:
        """Cree un index vide."""
        # TODO (camarade) : self._collections : dictionnaire vide,
        # annote dict[str, Collection] (cle = _key(nom)).
        raise NotImplementedError("TODO : creer l'index")

    @staticmethod
    def _key(name: str) -> str:
        """Retourne la cle de rangement d'un nom (minuscules, sans espaces)."""
        return name.strip().casefold()

    def create(self, name: str) -> Collection:
        """Cree une collection vide, l'ajoute a l'index et la retourne.

        Raises:
            DuplicateCollectionError: si une collection porte deja ce nom.
            EmptyNameError: si le nom est vide (leve par ``Collection``).
        """
        # TODO (camarade) :
        #   - collection = Collection(name) (valide le nom) ;
        #   - si self._key(name) est deja dans self._collections :
        #     lever DuplicateCollectionError ;
        #   - sinon la ranger et la retourner.
        raise NotImplementedError("TODO : creer une collection")

    def get(self, name: str) -> Collection:
        """Retourne la collection nommee ``name``.

        Raises:
            CollectionNotFoundError: si elle n'existe pas.
        """
        raise NotImplementedError("TODO : retrouver une collection")

    def delete(self, name: str) -> Collection:
        """Supprime la collection nommee ``name`` et la retourne.

        Raises:
            CollectionNotFoundError: si elle n'existe pas.
        """
        raise NotImplementedError("TODO : supprimer une collection")

    def names(self) -> list[str]:
        """Retourne les noms des collections, tries par ordre alphabetique.

        Les noms sont retournes tels qu'ils ont ete saisis
        (``collection.name``).
        """
        raise NotImplementedError("TODO : lister les noms")

    def collections(self) -> list[Collection]:
        """Retourne les collections, triees par nom."""
        raise NotImplementedError("TODO : lister les collections")
