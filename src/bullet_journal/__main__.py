"""Permet de lancer ``python -m bullet_journal`` (voir ``cli.py``)."""

import sys

from bullet_journal.cli import main

if __name__ == "__main__":
    sys.exit(main())
