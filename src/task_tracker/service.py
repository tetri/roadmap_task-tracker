from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from .exceptions import TaskNotFoundError
from .models import Task
from .storage import Storage


class TaskService:
    """Business logic for managing tasks."""

    def __init__(self, storage: Storage) -> None:
        self._storage = storage

    def add(self, description: str) -> Task:
        """Create a new task with the given description."""
        raw = self._storage.load()
        next_id = max((t["id"] for t in raw), default=0) + 1
        task = Task(id=next_id, description=description)
        raw.append(task.to_dict())
        self._storage.save(raw)
        return task

    def update(self, task_id: int, description: str) -> Task:
        """Replace the description of an existing task."""
        raw = self._storage.load()
        for entry in raw:
            if entry["id"] == task_id:
                entry["description"] = description
                entry["updatedAt"] = datetime.now().isoformat()
                self._storage.save(raw)
                return Task.from_dict(entry)
        raise TaskNotFoundError(task_id)

    def delete(self, task_id: int) -> None:
        """Remove a task by its ID."""
        raw = self._storage.load()
        for i, entry in enumerate(raw):
            if entry["id"] == task_id:
                raw.pop(i)
                self._storage.save(raw)
                return
        raise TaskNotFoundError(task_id)

    def mark(self, task_id: int, status: str) -> Task:
        """Change the status of a task (e.g. 'in-progress', 'done')."""
        raw = self._storage.load()
        for entry in raw:
            if entry["id"] == task_id:
                entry["status"] = status
                entry["updatedAt"] = datetime.now().isoformat()
                self._storage.save(raw)
                return Task.from_dict(entry)
        raise TaskNotFoundError(task_id)

    def list_all(self) -> List[Task]:
        """Return every task."""
        raw = self._storage.load()
        return [Task.from_dict(e) for e in raw]

    def list_by_status(self, status: str) -> List[Task]:
        """Return tasks filtered by status."""
        return [t for t in self.list_all() if t.status == status]
