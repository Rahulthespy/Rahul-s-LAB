from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import json


@dataclass
class Task:
    id: int
    title: str
    done: bool = False


class TaskTracker:
    def __init__(self, storage_path: Path) -> None:
        self.storage_path = storage_path
        self.tasks: list[Task] = []
        self._load()

    def _load(self) -> None:
        if not self.storage_path.exists():
            self.tasks = []
            return

        with self.storage_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)

        self.tasks = [Task(**item) for item in payload]

    def _save(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with self.storage_path.open("w", encoding="utf-8") as f:
            json.dump([asdict(task) for task in self.tasks], f, indent=2)

    def add_task(self, title: str) -> Task:
        next_id = 1 if not self.tasks else max(task.id for task in self.tasks) + 1
        task = Task(id=next_id, title=title.strip(), done=False)
        if not task.title:
            raise ValueError("Task title cannot be empty.")
        self.tasks.append(task)
        self._save()
        return task

    def list_tasks(self) -> list[Task]:
        return self.tasks

    def complete_task(self, task_id: int) -> Task:
        task = self._find(task_id)
        task.done = True
        self._save()
        return task

    def delete_task(self, task_id: int) -> None:
        task = self._find(task_id)
        self.tasks.remove(task)
        self._save()

    def _find(self, task_id: int) -> Task:
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise ValueError(f"Task with id={task_id} was not found.")
