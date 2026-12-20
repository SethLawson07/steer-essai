import pytest

from todo import TaskList


def test_add_and_list_pending():
    tl = TaskList()
    tl.add("Écrire la spec")
    tl.add("Relire")
    tl.complete(1)
    assert [t.title for t in tl.pending()] == ["Relire"]


def test_empty_title_refused():
    with pytest.raises(ValueError):
        TaskList().add("   ")


def test_complete_unknown():
    with pytest.raises(KeyError):
        TaskList().complete(42)
