import pytest

from todo import Task, TaskList


def _titles(tasks):
    return [t.title for t in tasks]


def _abcd_with_b_d_prioritized():
    tl = TaskList()
    for title in ["A", "B", "C", "D"]:
        tl.add(title)
    tl.prioritize(2)  # B
    tl.prioritize(4)  # D
    return tl


def test_new_task_not_priority():
    assert Task(id=1, title="x").priority is False
    assert TaskList().add("x").priority is False


def test_prioritize_marks_task():
    tl = TaskList()
    t = tl.add("x")
    assert tl.prioritize(t.id) is t
    assert t.priority is True


def test_prioritize_unknown_raises_keyerror():
    with pytest.raises(KeyError):
        TaskList().prioritize(42)


def test_unprioritize():
    tl = TaskList()
    t = tl.add("x")
    tl.prioritize(t.id)
    assert tl.unprioritize(t.id) is t
    assert t.priority is False
    with pytest.raises(KeyError):
        TaskList().unprioritize(42)


def test_prioritize_idempotent():
    tl = TaskList()
    t = tl.add("x")
    tl.prioritize(t.id)
    tl.prioritize(t.id)
    assert t.priority is True


def test_pending_prioritized_puts_priority_first():
    tl = TaskList()
    tl.add("A")
    b = tl.add("B")
    tl.prioritize(b.id)
    assert _titles(tl.pending_prioritized()) == ["B", "A"]


def test_pending_prioritized_is_stable():
    tl = _abcd_with_b_d_prioritized()
    assert _titles(tl.pending_prioritized()) == ["B", "D", "A", "C"]


def test_done_priority_task_excluded():
    tl = TaskList()
    a = tl.add("A")
    b = tl.add("B")
    tl.complete(a.id)
    tl.prioritize(a.id)  # marquer une tâche terminée ne lève pas d'erreur
    assert a.priority is True
    assert _titles(tl.pending_prioritized()) == ["B"]
    tl.prioritize(b.id)
    tl.complete(b.id)
    assert tl.pending_prioritized() == []


def test_pending_order_unchanged():
    tl = _abcd_with_b_d_prioritized()
    assert _titles(tl.pending()) == ["A", "B", "C", "D"]
