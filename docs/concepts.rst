Concepts
========

Entrees et symboles
-------------------

========================  =======
Element                   Symbole
========================  =======
Tache a faire             ``•``
Tache terminee            ``×``
Tache migree              ``>``
Tache planifiee           ``<``
Tache abandonnee          ``•`` et nom barre
Evenement                 ``○``
Note                      ``–``
Priorite (signifiant)     ``*``
Idee (signifiant)         ``!``
========================  =======

Exemple d'affichage : ``* • Acheter des fournitures — preparer la rentree``.

Cycle de vie d'une tache
------------------------

Une tache commence a l'etat ``TODO``. Son etat ne change qu'a travers
:meth:`bullet_journal.models.task.Task.change_state` (ou ses raccourcis
``complete``, ``migrate``, ``schedule``, ``cancel``, ``reopen``), qui
applique la table suivante. Rester dans le meme etat est toujours permis.

==========  ====  =========  ========  =========  =========
Depuis      TODO  COMPLETED  MIGRATED  SCHEDULED  ABANDONED
==========  ====  =========  ========  =========  =========
TODO        oui   oui        oui       oui        oui
COMPLETED   non   oui        non       non        non
MIGRATED    non   non        oui       non        non
SCHEDULED   oui   oui        oui       oui        oui
ABANDONED   non   non        non       non        oui
==========  ====  =========  ========  =========  =========

Une transition interdite leve
:class:`~bullet_journal.exceptions.InvalidStateTransitionError`. Une
operation de tache sur une note ou un evenement leve
:class:`~bullet_journal.exceptions.InvalidEntryTypeError`.

Migration
---------

Migrer une tache active, c'est la reporter dans un log plus recent :

1. une **copie** est creee dans le log cible (nouvel identifiant, etat
   ``TODO``, memes nom, description et signifiants) ; son attribut
   ``migrated_from`` contient l'identifiant de l'originale ;
2. l'**originale** reste dans son log avec le symbole ``>`` : l'etat
   ``MIGRATED`` est definitif.

Logs
----

Le :class:`~bullet_journal.journal.journal.BulletJournal` range chaque
entree soit dans un :class:`~bullet_journal.journal.daily.DailyLog` (un
jour), soit dans un :class:`~bullet_journal.journal.monthly.MonthlyLog`
(un mois, repere par son premier jour), soit dans le
:class:`~bullet_journal.journal.future.FutureLog` (les mois a venir).
Les logs sont crees a la demande.
