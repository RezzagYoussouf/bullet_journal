"""Fixtures pytest communes."""

import pytest

from bullet_journal.models import Entry


class DummyEntry(Entry):
    """Entree concrete minimale pour tester la classe abstraite."""

    def to_symbol(self) -> str:
        """Retourne un symbole de test."""
        return "?"


@pytest.fixture
def dummy_entry_cls():
    """Fournit une sous-classe concrete d'Entry."""
    return DummyEntry
