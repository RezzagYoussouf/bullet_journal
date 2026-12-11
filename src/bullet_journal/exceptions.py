"""Exceptions personnalisees de la bibliotheque Bullet Journal."""


class BulletJournalError(Exception):
    """Classe de base de toutes les erreurs de la bibliotheque."""


class EntryNotFoundError(BulletJournalError):
    """Aucune entree ne correspond a l'identifiant demande."""


class EmptyNameError(BulletJournalError):
    """Le nom est absent, vide ou compose uniquement d'espaces."""


class InvalidDateError(BulletJournalError):
    """Une date est incoherente ou ne peut pas etre convertie."""


class InvalidStateTransitionError(BulletJournalError):
    """Une tache tente une transition d'etat interdite."""


class InvalidEntryTypeError(InvalidStateTransitionError):
    """Une operation propre aux taches est appelee sur un autre type.

    Herite de ``InvalidStateTransitionError`` : le cahier des charges
    classe "migrer une note" parmi les transitions d'etat interdites.
    """


class DuplicateCollectionError(BulletJournalError):
    """Une collection portant deja ce nom existe."""


class CollectionNotFoundError(BulletJournalError):
    """La collection demandee n'existe pas."""


class PersistenceError(BulletJournalError):
    """Le fichier de sauvegarde ne peut pas etre lu ou ecrit."""
