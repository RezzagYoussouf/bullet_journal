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
    BulletJournal,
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

    print("\n=== Journal (niveau 1 du sujet) ===")
    journal = BulletJournal()
    pain = journal.add_task("Acheter du pain", "boulangerie")
    sport = journal.add_task("Seance de sport", priority=True)
    rappel = journal.add_task("Appeler le dentiste")
    journal.add_task("Preparer la soutenance", day="2026-12-14")

    journal.complete_task(pain.id)
    journal.remove_entry(rappel.id)

    print("Log du jour :")
    for entry in journal.daily_log().entries:
        print("  ", entry)
    print("Taches en cours dans tout le journal :")
    for task in journal.active_tasks():
        print(f"   {task.log_date} {task}")

    try:
        journal.get_entry("identifiant-inconnu")
    except BulletJournalError as error:
        print(f"{type(error).__name__} : {error}")
    assert sport.is_active

    print("\n=== Migration (revue quotidienne) ===")
    hier = BulletJournal()
    lettre = hier.add_task("Poster la lettre", day="2026-12-04")
    fini = hier.add_task("Rendre le TP", day="2026-12-04")
    fini.complete()
    hier.migrate_day("2026-12-04", "2026-12-05")
    for log in hier.daily_logs:
        print(f"Log du {log.date} :")
        for entry in log.entries:
            print("  ", entry)
    try:
        hier.migrate_task(lettre.id, "2026-12-06")
    except BulletJournalError as error:
        print(f"{type(error).__name__} : {error}")

    print(f"\nLogs ecrits dans {LOG_DIR}")

    # TODO : ajouter des exemples de Note et Event quand ils seront
    # implementes, puis de MonthlyLog et de la migration mensuelle.


if __name__ == "__main__":
    main()
