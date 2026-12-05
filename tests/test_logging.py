"""Tests de la configuration des logs et des messages produits."""

import logging

import pytest

from bullet_journal import Task, setup_logging
from bullet_journal.exceptions import InvalidStateTransitionError
from bullet_journal.logging_config import DEBUG_FILE, ERROR_FILE, LOGGER_NAME


@pytest.fixture
def log_dir(tmp_path):
    """Configure les logs dans un dossier temporaire puis les retire."""
    directory = setup_logging(tmp_path / "logs")
    yield directory
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def read(directory, filename):
    """Vide les tampons puis lit un fichier de log."""
    for handler in logging.getLogger(LOGGER_NAME).handlers:
        handler.flush()
    return (directory / filename).read_text(encoding="utf-8")


def test_creates_both_files(log_dir):
    """Les fichiers debug et erreurs sont crees."""
    assert (log_dir / DEBUG_FILE).exists()
    assert (log_dir / ERROR_FILE).exists()


def test_debug_file_receives_everything(log_dir):
    """Creation et changement d'etat sont traces dans debug.log."""
    task = Task("Reviser")
    task.complete()
    content = read(log_dir, DEBUG_FILE)
    assert "Tache creee" in content
    assert "TODO -> COMPLETED" in content
    assert "INFO" in content


def test_error_file_only_receives_errors(log_dir):
    """errors.log ne contient que les erreurs."""
    task = Task("Reviser")
    task.complete()
    with pytest.raises(InvalidStateTransitionError):
        task.reopen()
    errors = read(log_dir, ERROR_FILE)
    assert "COMPLETED -> TODO" in errors
    assert "INFO" not in errors
    assert "DEBUG" not in errors


def test_setup_twice_does_not_duplicate(log_dir):
    """Reconfigurer ne double pas les messages."""
    setup_logging(log_dir)
    logging.getLogger(LOGGER_NAME).info("message unique")
    assert read(log_dir, DEBUG_FILE).count("message unique") == 1
