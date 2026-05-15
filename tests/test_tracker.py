from pathlib import Path

import pytest

from src.tracker import TaskTracker


def test_add_and_list_tasks(tmp_path: Path) -> None:
    tracker = TaskTracker(tmp_path / "tasks.json")
    tracker.add_task("Write code")
    tracker.add_task("Build solution")

    tasks = tracker.list_tasks()
    assert [t.title for t in tasks] == ["Write code", "Build solution"]
    assert [t.id for t in tasks] == [1, 2]


def test_complete_and_delete_task(tmp_path: Path) -> None:
    tracker = TaskTracker(tmp_path / "tasks.json")
    tracker.add_task("Task A")
    tracker.complete_task(1)
    assert tracker.list_tasks()[0].done is True

    tracker.delete_task(1)
    assert tracker.list_tasks() == []


def test_raises_for_invalid_task(tmp_path: Path) -> None:
    tracker = TaskTracker(tmp_path / "tasks.json")
    with pytest.raises(ValueError):
        tracker.complete_task(9)


def test_rejects_blank_title(tmp_path: Path) -> None:
    tracker = TaskTracker(tmp_path / "tasks.json")
    with pytest.raises(ValueError):
        tracker.add_task("   ")
