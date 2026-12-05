"""Tests du log mensuel MonthlyLog (etape 4)."""

# TODO (camarade) : ecrire les tests de MonthlyLog en s'inspirant de
# tests/test_journal.py (tests de DailyLog). Cas a couvrir :
#   - MonthlyLog() -> month == date.today().replace(day=1)
#   - MonthlyLog("2026-12-17").month == date(2026, 12, 1)
#   - MonthlyLog("pas une date") -> InvalidDateError
#   - contains_date : vrai le 1er et le 31 du mois, faux le mois d'avant,
#     faux pour le meme mois d'une autre annee
#   - add : une tache datee de n'importe quel jour du mois est ajoutee
#   - add : la meme entree deux fois -> une seule fois dans entries
#   - add : une entree d'un autre mois -> InvalidDateError
#   - add : autre chose qu'une Entry -> TypeError
#   - remove : retourne l'entree et la retire ; id inconnu ->
#     EntryNotFoundError
#   - active_tasks : garde les taches TODO et SCHEDULED, pas les taches
#     terminees ni les entrees qui ne sont pas des taches
