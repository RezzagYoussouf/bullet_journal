"""Tests des collections et de l'index (niveau 3)."""

# TODO (camarade) : ecrire les tests de Collection et Index (~30 min).
# S'inspirer de tests/test_monthly_log.py.
#
# Collection :
#   - Collection("Livres a lire").name == "Livres a lire" ; entries == []
#   - Collection("  Livres  ").name == "Livres" (espaces retires)
#   - Collection("   ") et Collection("") -> EmptyNameError
#   - add : une Task et une Note sont ajoutees (n'importe quelle date)
#   - add : la meme entree deux fois -> une seule fois ; len(c) == 1
#   - add("pas une entree") -> TypeError
#   - remove : retourne l'entree et la retire ; id inconnu ->
#     EntryNotFoundError
#
# Index :
#   - create("Livres") retourne une Collection ; get("Livres") est la meme
#   - get("livres  ") retrouve aussi "Livres" (majuscules et espaces)
#   - create("Livres") puis create("LIVRES") -> DuplicateCollectionError
#   - get("Inconnue") et delete("Inconnue") -> CollectionNotFoundError
#   - delete retourne la collection ; ensuite get leve
#     CollectionNotFoundError
#   - names() == ["Cadeaux", "Livres"] apres create("Livres") et
#     create("Cadeaux") (ordre alphabetique)
#   - collections() est triee de la meme facon
#   - create("   ") -> EmptyNameError
