"""Tests du cycle de vie des taches (etape 5)."""

import pytest

from bullet_journal.exceptions import (
    BulletJournalError,
    InvalidEntryTypeError,
    InvalidStateTransitionError,
)
from bullet_journal.models import Task, TaskState


def make_task(state: TaskState) -> Task:
    """Cree une tache placee directement dans ``state`` (pour les tests)."""
    task = Task("Tache de test")
    task._state = state
    return task


# --- Raccourcis ------------------------------------------------------------


@pytest.mark.parametrize(
    "method, expected",
    [
        ("complete", TaskState.COMPLETED),
        ("migrate", TaskState.MIGRATED),
        ("schedule", TaskState.SCHEDULED),
        ("cancel", TaskState.ABANDONED),
        ("reopen", TaskState.TODO),
    ],
)
def test_shortcuts_from_todo(method, expected):
    """Depuis TODO, chaque raccourci mene a l'etat attendu."""
    task = Task("x")
    getattr(task, method)()
    assert task.state is expected


def test_symbol_changes_with_state():
    """Le symbole suit les changements d'etat."""
    task = Task("x")
    task.schedule()
    assert task.to_symbol() == "<"
    task.complete()
    assert task.to_symbol() == "×"


# --- Transitions interdites ------------------------------------------------


@pytest.mark.parametrize("method", ["reopen", "migrate", "schedule", "cancel"])
def test_completed_task_is_final(method):
    """Une tache terminee ne peut plus changer d'etat."""
    task = Task("x")
    task.complete()
    with pytest.raises(InvalidStateTransitionError):
        getattr(task, method)()
    assert task.state is TaskState.COMPLETED


@pytest.mark.parametrize(
    "method", ["reopen", "complete", "migrate", "schedule"]
)
def test_abandoned_task_is_final(method):
    """Une tache abandonnee ne peut plus changer d'etat."""
    task = Task("x")
    task.cancel()
    with pytest.raises(InvalidStateTransitionError):
        getattr(task, method)()
    assert task.state is TaskState.ABANDONED


@pytest.mark.parametrize(
    "method", ["reopen", "complete", "schedule", "cancel"]
)
def test_migrated_task_is_final(method):
    """Une tache migree est definitive : c'est sa copie qui continue."""
    task = Task("x")
    task.migrate()
    with pytest.raises(InvalidStateTransitionError):
        getattr(task, method)()
    assert task.state is TaskState.MIGRATED


def test_error_is_a_bullet_journal_error():
    """L'erreur de transition fait partie de la famille du projet."""
    task = make_task(TaskState.COMPLETED)
    with pytest.raises(BulletJournalError, match="COMPLETED -> TODO"):
        task.reopen()


# --- Cas particuliers ------------------------------------------------------


@pytest.mark.parametrize("state", list(TaskState))
def test_same_state_is_a_no_op(state):
    """Rester dans le meme etat est permis et ne change rien."""
    task = make_task(state)
    task.change_state(state)
    assert task.state is state


@pytest.mark.parametrize("bad", ["completed", None, 1])
def test_change_state_requires_task_state(bad):
    """change_state refuse tout ce qui n'est pas un TaskState."""
    with pytest.raises(TypeError):
        Task("x").change_state(bad)


@pytest.mark.parametrize(
    "state, active",
    [
        (TaskState.TODO, True),
        (TaskState.SCHEDULED, True),
        (TaskState.COMPLETED, False),
        (TaskState.MIGRATED, False),
        (TaskState.ABANDONED, False),
    ],
)
def test_is_active(state, active):
    """Seules les taches a faire ou planifiees sont actives."""
    assert make_task(state).is_active is active


def test_full_scenario():
    """Planifiee, remise a faire puis terminee."""
    task = Task("Rendre le projet")
    task.schedule()
    task.reopen()
    task.complete()
    assert task.state is TaskState.COMPLETED


def test_abandoned_task_name_is_struck():
    """Une tache abandonnee garde sa puce et son nom est barre."""
    task = Task("Ranger", "le bureau", priority=True)
    task.cancel()
    assert task.to_symbol() == "•"
    assert task.display_name() == "R̶a̶n̶g̶e̶r̶"
    assert str(task) == f"* • {task.display_name()} — le bureau"
    assert task.name == "Ranger"


def test_entry_type_error_is_a_transition_error():
    """Migrer une note est aussi une transition d'etat interdite."""
    assert issubclass(InvalidEntryTypeError, InvalidStateTransitionError)


# --- Table complete des transitions ----------------------------------------
# Les 25 cases de la table du README (section 2), recopiees depuis le README
# et PAS depuis state.py : le but est de verifier que le code respecte la
# specification. Chaque ligne de la liste devient un test separe.

ALLOWED = True
FORBIDDEN = False


@pytest.mark.parametrize(
    "current, target, allowed",
    [
        # Ligne TODO du README
        (TaskState.TODO, TaskState.TODO, ALLOWED),
        (TaskState.TODO, TaskState.COMPLETED, ALLOWED),
        (TaskState.TODO, TaskState.MIGRATED, ALLOWED),
        (TaskState.TODO, TaskState.SCHEDULED, ALLOWED),
        (TaskState.TODO, TaskState.ABANDONED, ALLOWED),
        # Ligne COMPLETED du README
        (TaskState.COMPLETED, TaskState.TODO, FORBIDDEN),
        (TaskState.COMPLETED, TaskState.COMPLETED, ALLOWED),
        (TaskState.COMPLETED, TaskState.MIGRATED, FORBIDDEN),
        (TaskState.COMPLETED, TaskState.SCHEDULED, FORBIDDEN),
        (TaskState.COMPLETED, TaskState.ABANDONED, FORBIDDEN),
        # Ligne MIGRATED du README
        (TaskState.MIGRATED, TaskState.TODO, FORBIDDEN),
        (TaskState.MIGRATED, TaskState.COMPLETED, FORBIDDEN),
        (TaskState.MIGRATED, TaskState.MIGRATED, ALLOWED),
        (TaskState.MIGRATED, TaskState.SCHEDULED, FORBIDDEN),
        (TaskState.MIGRATED, TaskState.ABANDONED, FORBIDDEN),
        # Ligne SCHEDULED du README
        (TaskState.SCHEDULED, TaskState.TODO, ALLOWED),
        (TaskState.SCHEDULED, TaskState.COMPLETED, ALLOWED),
        (TaskState.SCHEDULED, TaskState.MIGRATED, ALLOWED),
        (TaskState.SCHEDULED, TaskState.SCHEDULED, ALLOWED),
        (TaskState.SCHEDULED, TaskState.ABANDONED, ALLOWED),
        # Ligne ABANDONED du README
        (TaskState.ABANDONED, TaskState.TODO, FORBIDDEN),
        (TaskState.ABANDONED, TaskState.COMPLETED, FORBIDDEN),
        (TaskState.ABANDONED, TaskState.MIGRATED, FORBIDDEN),
        (TaskState.ABANDONED, TaskState.SCHEDULED, FORBIDDEN),
        (TaskState.ABANDONED, TaskState.ABANDONED, ALLOWED),
    ],
)
def test_transition_table(current, target, allowed):
    """Chaque case de la table du README est respectee."""
    task = make_task(current)
    if allowed:
        task.change_state(target)
        assert task.state is target
    else:
        with pytest.raises(InvalidStateTransitionError):
            task.change_state(target)
        # Une transition refusee ne doit pas changer l'etat.
        assert task.state is current
