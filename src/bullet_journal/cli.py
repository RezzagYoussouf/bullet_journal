"""Interface en ligne de commande du Bullet Journal (bonus).

Le journal est lu dans un fichier JSON, modifie, puis sauvegarde. Exemples
(depuis la racine du projet, paquet installe avec ``pip install -e .``) ::

    python -m bullet_journal add "Acheter du pain" --priority
    python -m bullet_journal list
    python -m bullet_journal done 3f2a
    python -m bullet_journal search pain

Les entrees sont designees par le debut de leur identifiant (les 8
premiers caracteres affiches par ``list`` suffisent).
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from bullet_journal.exceptions import BulletJournalError, EntryNotFoundError
from bullet_journal.journal.journal import BulletJournal
from bullet_journal.logging_config import setup_logging
from bullet_journal.models.entry import Entry
from bullet_journal.models.event import Event
from bullet_journal.models.note import Note
from bullet_journal.models.task import Task
from bullet_journal.rendering.console import render_journal, render_legend

DEFAULT_FILE = "journal.json"
SHORT_ID = 8

_TYPES = {"task": Task, "note": Note, "event": Event}


# --- Outils -----------------------------------------------------------------


def open_journal(path: Path) -> BulletJournal:
    """Charge le journal de ``path``, ou un journal vide s'il n'existe pas.

    Raises:
        PersistenceError: si le fichier existe mais est invalide.
    """
    return BulletJournal.load(path) if path.exists() else BulletJournal()


def find_entry(journal: BulletJournal, prefix: str) -> Entry:
    """Retrouve une entree par le debut de son identifiant.

    Raises:
        EntryNotFoundError: si aucune entree, ou plusieurs, commencent
            par ``prefix``.
    """
    prefix = prefix.strip()
    found = [
        e for e in journal.entries() if prefix and e.id.startswith(prefix)
    ]
    if len(found) == 1:
        return found[0]
    if not found:
        raise EntryNotFoundError(f"Aucune entree ne commence par {prefix!r}.")
    raise EntryNotFoundError(
        f"{len(found)} entrees commencent par {prefix!r} : "
        "donner plus de caracteres."
    )


def format_line(entry: Entry) -> str:
    """Retourne une ligne ``id-court  date  entree`` pour l'affichage."""
    return f"{entry.id[:SHORT_ID]}  {entry.log_date}  {entry}"


# --- Commandes --------------------------------------------------------------
# Chaque commande recoit le journal et les arguments, affiche son resultat
# et retourne True si le journal a ete modifie (il faut le sauvegarder).


def cmd_add(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Ajoute une tache au log du jour (ou de ``--day``)."""
    task = journal.add_task(args.name, args.description, args.day,
                            args.priority, args.idea)
    print(f"Ajoute : {format_line(task)}")
    return True


def cmd_note(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Ajoute une note."""
    note = journal.add_note(args.name, args.description, args.day)
    print(f"Ajoute : {format_line(note)}")
    return True


def cmd_event(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Ajoute un evenement."""
    event = journal.add_event(args.name, args.description, args.day,
                              args.date, args.time)
    print(f"Ajoute : {format_line(event)}")
    return True


def cmd_list(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Affiche tout le journal, avec les identifiants courts."""
    if args.legend:
        print(render_legend())
        print()
    if args.ids:
        entries = journal.entries()
        print("\n".join(map(format_line, entries)) or "Journal vide")
    else:
        print(render_journal(journal))
    return False


def cmd_todo(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Affiche les taches en cours."""
    tasks = journal.active_tasks(args.day)
    print("\n".join(map(format_line, tasks)) or "Aucune tache en cours")
    return False


def cmd_done(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Marque une tache comme terminee."""
    task = journal.complete_task(find_entry(journal, args.id).id)
    print(f"Terminee : {format_line(task)}")
    return True


def cmd_cancel(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Abandonne une tache."""
    task = journal.get_task(find_entry(journal, args.id).id)
    task.cancel()
    print(f"Abandonnee : {format_line(task)}")
    return True


def cmd_remove(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Supprime une entree."""
    entry = journal.remove_entry(find_entry(journal, args.id).id)
    print(f"Supprimee : {entry}")
    return True


def cmd_migrate(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Migre les taches actives d'un jour vers un autre."""
    copies = journal.migrate_day(args.from_day, args.to_day)
    print(f"{len(copies)} tache(s) migree(s).")
    for copy in copies:
        print(f"  {format_line(copy)}")
    return bool(copies)


def cmd_search(journal: BulletJournal, args: argparse.Namespace) -> bool:
    """Cherche des entrees par mot-cle et/ou par type."""
    entry_type = _TYPES[args.type] if args.type else None
    results = journal.search(args.keyword, entry_type)
    print("\n".join(map(format_line, results)) or "Aucun resultat")
    return False


# --- Analyse des arguments --------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    """Construit l'analyseur des arguments de la ligne de commande."""
    parser = argparse.ArgumentParser(
        prog="bullet_journal",
        description="Bullet Journal en ligne de commande.",
    )
    parser.add_argument(
        "-f", "--file", type=Path, default=Path(DEFAULT_FILE),
        help=f"fichier JSON du journal (defaut : {DEFAULT_FILE})",
    )
    parser.add_argument(
        "--log-dir", default="logs",
        help="dossier des fichiers de log (defaut : logs)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def entry_parser(name: str, help_text: str) -> argparse.ArgumentParser:
        """Ajoute une sous-commande qui cree une entree."""
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("name", help="nom de l'entree")
        cmd.add_argument("-d", "--description", default="")
        cmd.add_argument("--day", help="date du log (AAAA-MM-JJ)")
        return cmd

    add = entry_parser("add", "ajouter une tache")
    add.add_argument("--priority", action="store_true", help="signifiant *")
    add.add_argument("--idea", action="store_true", help="signifiant !")
    add.set_defaults(func=cmd_add)

    entry_parser("note", "ajouter une note").set_defaults(func=cmd_note)

    event = entry_parser("event", "ajouter un evenement")
    event.add_argument("--date", help="date de l'evenement (AAAA-MM-JJ)")
    event.add_argument("--time", help="heure de l'evenement (HH:MM)")
    event.set_defaults(func=cmd_event)

    show = sub.add_parser("list", help="afficher le journal")
    show.add_argument("--ids", action="store_true",
                      help="une ligne par entree, avec l'identifiant court")
    show.add_argument("--legend", action="store_true",
                      help="afficher la legende des symboles")
    show.set_defaults(func=cmd_list)

    todo = sub.add_parser("todo", help="afficher les taches en cours")
    todo.add_argument("--day", help="seulement ce jour (AAAA-MM-JJ)")
    todo.set_defaults(func=cmd_todo)

    for name, func, help_text in (
        ("done", cmd_done, "terminer une tache"),
        ("cancel", cmd_cancel, "abandonner une tache"),
        ("remove", cmd_remove, "supprimer une entree"),
    ):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("id", help="debut de l'identifiant (voir list --ids)")
        cmd.set_defaults(func=func)

    migrate = sub.add_parser("migrate", help="migrer les taches d'un jour")
    migrate.add_argument("from_day", help="jour d'origine (AAAA-MM-JJ)")
    migrate.add_argument("to_day", nargs="?",
                         help="jour cible (aujourd'hui par defaut)")
    migrate.set_defaults(func=cmd_migrate)

    search = sub.add_parser("search", help="chercher des entrees")
    search.add_argument("keyword", nargs="?", default="",
                        help="mot-cle (nom ou description, sans accents)")
    search.add_argument("--type", choices=sorted(_TYPES),
                        help="ne garder que ce type d'entree")
    search.set_defaults(func=cmd_search)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Point d'entree : execute la commande et retourne le code de sortie.

    Retourne 0 en cas de succes, 1 si la bibliotheque leve une erreur
    (message sur la sortie d'erreur). ``argparse`` quitte avec le code 2
    si les arguments sont invalides.
    """
    args = build_parser().parse_args(argv)
    setup_logging(args.log_dir)
    try:
        journal = open_journal(args.file)
        if args.func(journal, args):
            journal.save(args.file)
    except BulletJournalError as error:
        print(f"Erreur : {error}", file=sys.stderr)
        return 1
    return 0
