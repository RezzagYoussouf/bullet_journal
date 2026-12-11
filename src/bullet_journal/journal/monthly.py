"""Log mensuel MonthlyLog : les entrees d'un mois donne."""

from datetime import date

from bullet_journal.exceptions import EntryNotFoundError, InvalidDateError
from bullet_journal.models.entry import DateLike, Entry, to_date
from bullet_journal.models.task import Task


class MonthlyLog:
    """Ensemble des entrees d'un mois donne.

    Le mois est represente par la date de son premier jour : le log de
    decembre 2026 a ``month == date(2026, 12, 1)``. Une entree appartient
    au mois si sa ``log_date`` tombe n'importe quel jour de ce mois.
    """

    def __init__(self, month: DateLike | None = None) -> None:
        """Cree un log vide pour ``month`` (mois courant par defaut).

        ``month`` peut etre n'importe quel jour du mois (date, datetime ou
        chaine ISO). Exemple : ``MonthlyLog("2026-12-17").month`` vaut
        ``date(2026, 12, 1)``.

        Raises:
            InvalidDateError: si ``month`` n'est pas une date valide.
        """
        # 1) On obtient un objet date. Sans argument : aujourd'hui.
        #    Sinon to_date() convertit (date, datetime ou "AAAA-MM-JJ")
        #    et leve InvalidDateError si la valeur n'est pas une date.
        if month is None:
            day = date.today()
        else:
            day = to_date(month)

        # 2) On ramene ce jour au 1er du mois : 17/12/2026 -> 01/12/2026.
        #    replace() ne modifie pas `day`, il renvoie une NOUVELLE date.
        self.month: date = day.replace(day=1)

        # 3) Le log commence vide (equivalent d'un tableau dynamique en C).
        self.entries: list[Entry] = []

    def contains_date(self, day: date) -> bool:
        """Indique si ``day`` tombe dans le mois de ce log."""
        return day.month == self.month.month and day.year == self.month.year

    def add(self, entry: Entry) -> None:
        """Ajoute une entree au log (sans doublon).

        Raises:
            TypeError: si ``entry`` n'est pas une ``Entry``.
            InvalidDateError: si l'entree n'est pas datee de ce mois.
        """
        # Verification du type : on n'accepte que des entrees
        # (Task, Note, Event heritent toutes de Entry).
        if not isinstance(entry, Entry):
            raise TypeError(f"Entree attendue, recu {entry!r}")

        # Verification de la date : seule difference avec DailyLog.
        if not self.contains_date(entry.log_date):
            raise InvalidDateError("Entrée hors du mois du log")

        # Pas de doublon : `in` compare avec __eq__ d'Entry, donc
        # deux entrees sont "egales" si elles ont le meme identifiant.
        if entry not in self.entries:
            self.entries.append(entry)

    def remove(self, entry_id: str) -> Entry:
        """Retire et retourne l'entree portant cet identifiant.

        Raises:
            EntryNotFoundError: si aucune entree ne correspond.
        """
        # enumerate() donne a la fois l'indice et l'element, comme
        # une boucle for (i = 0; i < n; i++) qui lirait entries[i].
        for index, entry in enumerate(self.entries):
            if entry.id == entry_id:
                # pop(index) retire l'element de la liste et le renvoie.
                return self.entries.pop(index)

        # Si on arrive ici, la boucle n'a rien trouve.
        raise EntryNotFoundError(
            f"Aucune entree avec l'identifiant {entry_id!r}."
        )

    def active_tasks(self) -> list[Task]:
        """Retourne les taches encore a traiter (a faire ou planifiees)."""
        # On construit une nouvelle liste avec seulement les entrees qui
        # sont des taches (pas les notes ni les evenements) et qui sont
        # encore actives (etat TODO ou SCHEDULED).
        tasks: list[Task] = []
        for entry in self.entries:
            if isinstance(entry, Task) and entry.is_active:
                tasks.append(entry)
        return tasks
