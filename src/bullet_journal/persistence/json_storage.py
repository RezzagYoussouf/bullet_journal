"""Sauvegarde et chargement du journal au format JSON.

Le format est lisible et stable (pas de ``pickle``, interdit par le
sujet) ::

    {
      "format": "bullet_journal",
      "version": 1,
      "monthly_logs": {"2026-12-01": [ ...entrees... ]},
      "daily_logs": {"2026-12-05": [ ...entrees... ]},
      "future_log": {"2027-03-01": [ ...entrees... ]}
    }

Chaque entree est un dictionnaire avec son ``type`` (``task``, ``note``
ou ``event``), ses champs communs (``id``, ``name``, ``description``,
``created_at``, ``log_date``) et ses champs propres (etat et signifiants
d'une tache, date et heure d'un evenement). Les identifiants sont
conserves : une entree rechargee garde le meme ``id``.
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from bullet_journal.exceptions import BulletJournalError, PersistenceError
from bullet_journal.journal.journal import BulletJournal
from bullet_journal.models.entry import Entry, to_date
from bullet_journal.models.event import Event
from bullet_journal.models.note import Note
from bullet_journal.models.state import TaskState
from bullet_journal.models.task import Task

logger = logging.getLogger(__name__)

FORMAT_NAME = "bullet_journal"
FORMAT_VERSION = 1

_TYPES: dict[str, type[Entry]] = {"task": Task, "note": Note, "event": Event}


# --- Entrees ----------------------------------------------------------------


def entry_to_dict(entry: Entry) -> dict[str, Any]:
    """Convertit une entree en dictionnaire serialisable en JSON.

    Raises:
        PersistenceError: si le type d'entree n'est pas connu.
    """
    kind = next(
        (name for name, cls in _TYPES.items() if type(entry) is cls), None
    )
    if kind is None:
        raise PersistenceError(
            f"Type d'entree non sauvegardable : {type(entry).__name__}"
        )
    data: dict[str, Any] = {
        "type": kind,
        "id": entry.id,
        "name": entry.name,
        "description": entry.description,
        "created_at": entry.created_at.isoformat(),
        "log_date": entry.log_date.isoformat(),
    }
    if isinstance(entry, Task):
        data.update(
            state=entry.state.value,
            priority=entry.priority,
            idea=entry.idea,
            migrated_from=entry.migrated_from,
        )
    elif isinstance(entry, Event):
        data.update(
            event_date=entry.event_date.isoformat(),
            event_time=(
                entry.event_time.isoformat(timespec="minutes")
                if entry.event_time else None
            ),
        )
    return data


def entry_from_dict(data: dict[str, Any]) -> Entry:
    """Recree une entree a partir de son dictionnaire.

    Les validations des classes (nom vide, date invalide...) s'appliquent.

    Raises:
        PersistenceError: si le dictionnaire est incomplet ou invalide.
    """
    try:
        kind = data["type"]
        if kind not in _TYPES:
            raise PersistenceError(f"Type d'entree inconnu : {kind!r}")
        common = (data["name"], data.get("description", ""), data["log_date"])
        if kind == "task":
            entry: Entry = Task(
                *common,
                priority=data.get("priority", False),
                idea=data.get("idea", False),
            )
            # Restauration directe de l'etat sauvegarde : ce n'est pas une
            # transition, la tache etait deja dans cet etat.
            entry._state = TaskState(data.get("state", "todo"))
            entry.migrated_from = data.get("migrated_from")
        elif kind == "event":
            entry = Event(
                *common,
                event_date=data.get("event_date"),
                event_time=data.get("event_time"),
            )
        else:
            entry = Note(*common)
        entry.id = str(data["id"])
        if data.get("created_at"):
            entry.created_at = datetime.fromisoformat(data["created_at"])
    except PersistenceError:
        raise
    except (KeyError, TypeError, ValueError, BulletJournalError) as error:
        raise PersistenceError(
            f"Entree invalide dans la sauvegarde ({error!r}) : {data!r}"
        ) from error
    return entry


# --- Journal ----------------------------------------------------------------


def journal_to_dict(journal: BulletJournal) -> dict[str, Any]:
    """Convertit tout le journal en dictionnaire serialisable en JSON."""
    return {
        "format": FORMAT_NAME,
        "version": FORMAT_VERSION,
        "monthly_logs": {
            log.month.isoformat(): [entry_to_dict(e) for e in log.entries]
            for log in journal.monthly_logs
        },
        "daily_logs": {
            log.date.isoformat(): [entry_to_dict(e) for e in log.entries]
            for log in journal.daily_logs
        },
        "future_log": {
            month.isoformat(): [
                entry_to_dict(e) for e in journal.future_log.entries_for(month)
            ]
            for month in journal.future_log.months
        },
    }


def journal_from_dict(data: dict[str, Any]) -> BulletJournal:
    """Recree un journal a partir de son dictionnaire.

    Raises:
        PersistenceError: si le format, la version ou une entree est
            invalide.
    """
    if not isinstance(data, dict) or data.get("format") != FORMAT_NAME:
        raise PersistenceError("Ce fichier n'est pas un Bullet Journal.")
    if data.get("version") != FORMAT_VERSION:
        raise PersistenceError(
            f"Version de sauvegarde non supportee : {data.get('version')!r}"
        )
    journal = BulletJournal()
    sections = (
        ("monthly_logs", journal.monthly_log),
        ("daily_logs", journal.daily_log),
    )
    try:
        for key, get_log in sections:
            for day, entries in data.get(key, {}).items():
                log = get_log(to_date(day))
                for entry_data in entries:
                    log.add(entry_from_dict(entry_data))
        # Le mois sauvegarde peut etre passe depuis : on prend la date de
        # l'entree comme reference pour ne pas la refuser au chargement.
        for month, entries in data.get("future_log", {}).items():
            for entry_data in entries:
                entry = entry_from_dict(entry_data)
                if entry.log_date.replace(day=1) != to_date(month):
                    raise PersistenceError(
                        f"Entree du Future Log rangee sous le mauvais mois : "
                        f"{entry.name!r} ({entry.log_date}) sous {month}."
                    )
                journal.future_log.add(entry, today=entry.log_date)
    except PersistenceError:
        raise
    except (AttributeError, TypeError, BulletJournalError) as error:
        raise PersistenceError(
            f"Structure de sauvegarde invalide : {error}"
        ) from error
    return journal


def save_journal(journal: BulletJournal, path: str | Path) -> Path:
    """Sauvegarde le journal dans le fichier JSON ``path``.

    L'ecriture passe par un fichier temporaire renomme a la fin : en cas
    d'erreur, l'ancienne sauvegarde n'est pas abimee. Retourne le chemin.

    Raises:
        PersistenceError: si le fichier ne peut pas etre ecrit.
    """
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tmp.open("w", encoding="utf-8") as file:
            json.dump(journal_to_dict(journal), file, ensure_ascii=False,
                      indent=2)
        os.replace(tmp, path)
    except OSError as error:
        tmp.unlink(missing_ok=True)
        logger.error("Sauvegarde impossible dans %r : %s", path.name, error)
        raise PersistenceError(
            f"Impossible d'ecrire la sauvegarde {path.name!r} : {error}"
        ) from error
    logger.info("Journal sauvegarde dans %r", path.name)
    return path


def load_journal(path: str | Path) -> BulletJournal:
    """Charge un journal depuis le fichier JSON ``path``.

    Raises:
        PersistenceError: si le fichier est absent, illisible, n'est pas
            du JSON valide ou ne decrit pas un journal.
    """
    path = Path(path)
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
        journal = journal_from_dict(data)
    except OSError as error:
        logger.error("Lecture impossible de %r : %s", path.name, error)
        raise PersistenceError(
            f"Impossible de lire la sauvegarde {path.name!r} : {error}"
        ) from error
    except json.JSONDecodeError as error:
        logger.error("JSON invalide dans %r : %s", path.name, error)
        raise PersistenceError(
            f"La sauvegarde {path.name!r} n'est pas du JSON valide : {error}"
        ) from error
    except PersistenceError as error:
        logger.error("Sauvegarde %r refusee : %s", path.name, error)
        raise
    logger.info("Journal charge depuis %r", path.name)
    return journal


__all__ = [
    "entry_from_dict",
    "entry_to_dict",
    "journal_from_dict",
    "journal_to_dict",
    "load_journal",
    "save_journal",
]
