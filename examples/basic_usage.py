"""Exemple d'utilisation de la bibliotheque Bullet Journal.

Lancer depuis la racine du projet :

    python examples/basic_usage.py

Ce script sera enrichi a chaque etape (journal, migration, sauvegarde...).
"""

import sys
from pathlib import Path

# Permet de lancer le script sans installer le paquet.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bullet_journal import (  # noqa: E402
    BulletJournalError,
    Task,
    setup_logging,
)

LOG_DIR = Path(__file__).resolve().parents[1] / "logs"


def main() -> None:
    """Montre les fonctionnalites disponibles a ce stade du projet."""
    setup_logging(LOG_DIR)
    print("=== Creation de taches ===")
    courses = Task("Faire les courses", "lait, pain, oeufs")
    projet = Task(
        "Rendre le projet Python",
        "etape 3",
        log_date="2026-12-15",
        priority=True,
    )
    idee = Task("Apprendre Rust", idea=True)

    for task in (courses, projet, idee):
        print(task)

    print("\n=== Details d'une tache ===")
    print("id         :", projet.id)
    print("etat       :", projet.state.name)
    print("log du     :", projet.log_date)
    print("creee le   :", projet.created_at.strftime("%d/%m/%Y %H:%M"))
    print("repr       :", repr(projet))

    print("\n=== Validations (erreurs attendues) ===")
    for kwargs in (
        {"name": "   "},
        {"name": "Date fausse", "log_date": "2026-13-45"},
    ):
        try:
            Task(**kwargs)
        except BulletJournalError as error:
            print(f"{type(error).__name__} : {error}")

    print("\n=== Cycle de vie d'une tache ===")
    print(projet, "| active :", projet.is_active)
    projet.schedule()
    print(projet, "| planifiee")
    projet.complete()
    print(projet, "| terminee, active :", projet.is_active)
    try:
        projet.reopen()
    except BulletJournalError as error:
        print(f"{type(error).__name__} : {error}")

    print("\n=== Tache abandonnee (nom barre) ===")
    idee.cancel()
    print(idee)

    print(f"\nLogs ecrits dans {LOG_DIR}")

    # TODO etape 3 : ajouter des exemples de Note et Event quand ils
    # seront implementes.
    # TODO etape 4 : ajouter des exemples de DailyLog et BulletJournal.


if __name__ == "__main__":
    main()
