"""Classe Note : une note du Bullet Journal."""

from bullet_journal.models.entry import Entry


class Note(Entry):
    """Note simple, sans etat ni cycle de vie."""

    def to_symbol(self) -> str:
        """Retourne le symbole d'une note."""
        return "–"
