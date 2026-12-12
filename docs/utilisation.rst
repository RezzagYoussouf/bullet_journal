Installation et utilisation
===========================

Installation
------------

Avec Anaconda (environnement du projet) :

.. code-block:: console

   conda env create -f environment.yml
   conda activate bullet_journal
   pip install -e .

Ou avec ``pip`` seulement (Python 3.10 ou plus) :

.. code-block:: console

   pip install -r requirements.txt
   pip install -e .

Verifier l'installation :

.. code-block:: console

   python -m pytest
   python examples/basic_usage.py

Premiers pas
------------

.. code-block:: python

   from bullet_journal import BulletJournal, setup_logging

   setup_logging("logs")          # logs/debug.log et logs/errors.log
   journal = BulletJournal()

   # Niveau 1 : le journal du jour
   pain = journal.add_task("Acheter du pain", "boulangerie")
   sport = journal.add_task("Seance de sport", priority=True)
   journal.add_event("Cours de Python", event_time="14:00")
   journal.add_note("Penser a reserver la salle")

   journal.complete_task(pain.id)
   for task in journal.active_tasks():
       print(task)                # * • Seance de sport

Les entrees sont toujours designees par leur identifiant unique
(``entry.id``) : deux taches peuvent porter le meme nom.

Migration
---------

.. code-block:: python

   # Revue quotidienne : les taches non faites d'hier passent a aujourd'hui
   journal.migrate_day("2026-12-10", "2026-12-11")

   # Revue mensuelle
   loyer = journal.add_monthly_task("Payer le loyer", month="2026-12-01")
   journal.migrate_month("2026-12-01", "2027-01-01")
   print(loyer)                   # > Payer le loyer

Future Log
----------

.. code-block:: python

   # Prevoir pour un mois a venir
   journal.add_future_task("Renouveler le passeport", month="2027-03-01")

   # Debut mars : ramener les entrees prevues dans le log mensuel
   journal.pull_future("2027-03-01")

Un mois deja passe est refuse (``InvalidDateError``).

Recherche
---------

.. code-block:: python

   from bullet_journal import Task

   journal.search("reunion")            # nom ou description, sans accents
   journal.search(entry_type=Task)      # toutes les taches
   journal.search("pain", Task)         # criteres cumules

Les resultats sont dans l'ordre des dates. ``journal.entries()`` retourne
toutes les entrees du journal.

Sauvegarde JSON
---------------

.. code-block:: python

   journal.save("mon_journal.json")
   journal = BulletJournal.load("mon_journal.json")

Tout est conserve : types d'entrees, identifiants, etats, signifiants,
liens de migration, logs journaliers et mensuels. Le fichier est du JSON
lisible (voir ``examples/journal_exemple.json``). Un fichier absent ou
invalide leve :class:`~bullet_journal.exceptions.PersistenceError`.

Ligne de commande
-----------------

Le journal est garde dans ``journal.json`` (option ``-f`` pour un autre
fichier) :

.. code-block:: console

   python -m bullet_journal add "Acheter du pain" --priority
   python -m bullet_journal event "Cours de Python" --time 14:00
   python -m bullet_journal list --ids
   python -m bullet_journal done 3f2a      # debut de l'identifiant
   python -m bullet_journal todo
   python -m bullet_journal search pain --type task
   python -m bullet_journal migrate 2026-12-11

Apres ``pip install -e .``, la commande ``bullet-journal`` fait la meme
chose. ``python -m bullet_journal --help`` liste toutes les commandes.

Gestion des erreurs
-------------------

Toutes les erreurs de la bibliotheque heritent de
:class:`bullet_journal.exceptions.BulletJournalError` :

.. code-block:: python

   from bullet_journal import BulletJournalError

   try:
       journal.complete_task("identifiant-inconnu")
   except BulletJournalError as error:
       print(error)

Chaque erreur est aussi ecrite dans ``logs/errors.log`` si
:func:`bullet_journal.setup_logging` a ete appele.
