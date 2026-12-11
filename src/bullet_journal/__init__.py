"""Bibliotheque Python pour gerer un Bullet Journal."""

import logging

from bullet_journal.exceptions import (
    BulletJournalError,
    CollectionNotFoundError,
    DuplicateCollectionError,
    EmptyNameError,
    EntryNotFoundError,
    InvalidDateError,
    InvalidEntryTypeError,
    InvalidStateTransitionError,
    PersistenceError,
)
from bullet_journal.journal import BulletJournal, DailyLog
from bullet_journal.logging_config import setup_logging
from bullet_journal.models import Entry, Event, Note, Task, TaskState
from bullet_journal.persistence import load_journal, save_journal

__version__ = "0.1.0"

# Sans configuration, la bibliotheque reste silencieuse (bonne pratique).
logging.getLogger(__name__).addHandler(logging.NullHandler())

__all__ = [
    "BulletJournal",
    "BulletJournalError",
    "CollectionNotFoundError",
    "DailyLog",
    "DuplicateCollectionError",
    "EmptyNameError",
    "Entry",
    "EntryNotFoundError",
    "Event",
    "InvalidDateError",
    "InvalidEntryTypeError",
    "InvalidStateTransitionError",
    "Note",
    "PersistenceError",
    "Task",
    "TaskState",
    "load_journal",
    "save_journal",
    "setup_logging",
]
