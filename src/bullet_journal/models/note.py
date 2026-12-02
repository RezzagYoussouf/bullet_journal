"""Classe Note : une note du Bullet Journal."""

from bullet_journal.models.entry import Entry


class Note(Entry):
    """Note simple, sans etat ni cycle de vie."""

    # TODO (camarade) : implementer la classe Note.
    #   - Pas besoin de __init__ : celui de Entry suffit
    #     (name, description, log_date).
    #   - to_symbol() doit retourner le tiret "–" (U+2013, pas un "-").
    #   - Ecrire les tests dans tests/test_models.py (voir le TODO en bas
    #     du fichier).
    #   Exemple attendu : str(Note("Idee", "detail")) == "– Idee — detail"

    def to_symbol(self) -> str:
        """Retourne le symbole d'une note."""
        raise NotImplementedError("TODO : retourner le symbole d'une note")
