"""Configuration Sphinx de la documentation Bullet Journal.

Generer la documentation HTML depuis la racine du projet ::

    python -m sphinx -b html docs docs/_build/html

puis ouvrir ``docs/_build/html/index.html``.
"""

import sys
from pathlib import Path

# Permet a autodoc d'importer le paquet sans l'installer.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import bullet_journal  # noqa: E402

project = "Bullet Journal"
author = "Groupe Bullet Journal (CY Tech)"
copyright = "2026, " + author
version = release = bullet_journal.__version__
language = "fr"

extensions = [
    "sphinx.ext.autodoc",  # documentation tiree des docstrings
    "sphinx.ext.napoleon",  # sections "Raises:" / "Args:" (style Google)
    "sphinx.ext.viewcode",  # lien vers le code source
]

autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
    "member-order": "bysource",
}
autodoc_typehints = "description"

exclude_patterns = ["_build"]
html_theme = "alabaster"
