"""Bibliotheque Python pour gerer un Bullet Journal."""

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
from bullet_journal.models import Entry, Event, Note, Task, TaskState

__version__ = "0.1.0"

__all__ = [
    "BulletJournalError",
    "CollectionNotFoundError",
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
]
