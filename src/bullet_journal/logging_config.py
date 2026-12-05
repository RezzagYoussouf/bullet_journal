"""Configuration des fichiers de logs de la bibliotheque.

Choix de conception : une bibliotheque ne doit pas imposer sa
configuration de logs a l'application qui l'utilise. Les modules
ecrivent donc seulement dans des loggers nommes ``bullet_journal.*`` ;
c'est l'application (ou l'exemple) qui appelle ``setup_logging()``
pour produire les deux fichiers demandes :

- ``debug.log`` : tous les messages, a partir du niveau DEBUG ;
- ``errors.log`` : uniquement les messages ERROR et CRITICAL.
"""

import logging
from pathlib import Path

LOGGER_NAME = "bullet_journal"
DEBUG_FILE = "debug.log"
ERROR_FILE = "errors.log"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

# Marqueur pose sur nos handlers pour pouvoir les retrouver et les
# remplacer si setup_logging() est appele plusieurs fois.
_HANDLER_FLAG = "_bullet_journal_handler"


def setup_logging(log_dir: str | Path = "logs") -> Path:
    """Configure l'ecriture des logs dans ``log_dir``.

    Cree le dossier si besoin. Peut etre appelee plusieurs fois sans
    dupliquer les messages : les anciens handlers sont remplaces.

    Returns:
        Le chemin du dossier de logs.
    """
    directory = Path(log_dir)
    directory.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)
    for handler in list(logger.handlers):
        if getattr(handler, _HANDLER_FLAG, False):
            logger.removeHandler(handler)
            handler.close()

    formatter = logging.Formatter(LOG_FORMAT)
    for filename, level in (
        (DEBUG_FILE, logging.DEBUG),
        (ERROR_FILE, logging.ERROR),
    ):
        handler = logging.FileHandler(directory / filename, encoding="utf-8")
        handler.setLevel(level)
        handler.setFormatter(formatter)
        setattr(handler, _HANDLER_FLAG, True)
        logger.addHandler(handler)

    # Seul le nom du dossier est trace : un chemin absolu exposerait
    # l'arborescence de la machine dans des fichiers publies.
    logger.debug("Logs configures dans le dossier %r", directory.name)
    return directory
