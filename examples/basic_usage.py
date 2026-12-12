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
from bullet_journal.rendering.console import (  # noqa: E402
    render_journal,
    render_legend,
)

LOG_DIR = Path(__file__).resolve().parents[1] / "logs"
SAVE_FILE = Path(__file__).resolve().parent / "journal_exemple.json"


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
    journal.add_event("Cours de Python", event_time="14:00")
    journal.add_note("Penser a reserver la salle")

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

    print("\n=== Recherche (niveau 3) ===")
    print('Mot-cle "reserver" :')
    for entry in journal.search("reserver"):
        print("  ", entry)
    print("Taches seulement :")
    for entry in journal.search(entry_type=Task):
        print(f"   {entry.log_date} {entry}")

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

    print("\n=== Log mensuel et migration mensuelle ===")
    mois = BulletJournal()
    loyer = mois.add_monthly_task("Payer le loyer", month="2026-12-01",
                                  priority=True)
    mois.add_monthly_task("Reserver le train", month="2026-12-01")
    mois.complete_task(loyer.id)
    mois.migrate_month("2026-12-01", "2027-01-01")
    for log in mois.monthly_logs:
        print(f"Log du mois {log.month:%m/%Y} :")
        for entry in log.entries:
            print("  ", entry)

    print("\n=== Future Log (niveau 3) ===")
    mois.add_future_task("Renouveler le passeport", month="2027-03-01")
    mois.add_future_task("Reserver les vacances", month="2027-06-01",
                         priority=True)
    for month in mois.future_log.months:
        print(f"Prevu pour {month:%m/%Y} :")
        for entry in mois.future_log.entries_for(month):
            print("  ", entry)
    mois.pull_future("2027-03-01")
    print("Apres pull_future(03/2027), log du mois 03/2027 :")
    for entry in mois.monthly_log("2027-03-01").entries:
        print("  ", entry)

    print("\n=== Affichage console ===")
    print(render_legend())
    print()
    print(render_journal(mois))

    print("\n=== Sauvegarde JSON (niveau 3) ===")
    chemin = mois.save(SAVE_FILE)
    recharge = BulletJournal.load(chemin)
    print(f"Journal sauvegarde dans {chemin.name} puis recharge :")
    print(render_journal(recharge))

    print(f"\nLogs ecrits dans {LOG_DIR}")


if __name__ == "__main__":
    main()
