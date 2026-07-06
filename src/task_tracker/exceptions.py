from __future__ import annotations


class TaskTrackerError(Exception):
    """Base exception for all task-tracker errors."""


class TaskNotFoundError(TaskTrackerError):
    """Raised when an operation references a task ID that does not exist."""

    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Task with ID {task_id} not found")
