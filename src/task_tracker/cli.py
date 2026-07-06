from __future__ import annotations

import sys
from pathlib import Path
from typing import List, NoReturn, Optional

from .exceptions import TaskNotFoundError
from .service import TaskService
from .storage import Storage


def _build_service() -> TaskService:
    tasks_file = Path(__file__).resolve().parent.parent.parent / "tasks.json"
    return TaskService(Storage(tasks_file))


def _die(message: str, exit_code: int = 1) -> NoReturn:
    print(message, file=sys.stderr)
    sys.exit(exit_code)


def _print_tasks(tasks, *, header: Optional[str] = None) -> None:
    if header:
        print(header)
    if not tasks:
        print("No tasks found.")
        return
    for t in tasks:
        print(f"{t.id}. {t.description} [{t.status}]")


def add(args: List[str]) -> None:
    if len(args) < 1:
        _die("Usage: task-cli add <description>")
    service = _build_service()
    task = service.add(args[0])
    print(f"Task added successfully (ID: {task.id})")


def update(args: List[str]) -> None:
    if len(args) < 2:
        _die("Usage: task-cli update <id> <description>")
    try:
        service = _build_service()
        service.update(int(args[0]), args[1])
        print(f"Task updated successfully (ID: {args[0]})")
    except TaskNotFoundError as exc:
        _die(str(exc))
    except ValueError:
        _die(f"Invalid ID: {args[0]}")


def delete(args: List[str]) -> None:
    if len(args) < 1:
        _die("Usage: task-cli delete <id>")
    try:
        service = _build_service()
        service.delete(int(args[0]))
        print(f"Task deleted successfully (ID: {args[0]})")
    except TaskNotFoundError as exc:
        _die(str(exc))
    except ValueError:
        _die(f"Invalid ID: {args[0]}")


def mark_in_progress(args: List[str]) -> None:
    if len(args) < 1:
        _die("Usage: task-cli mark-in-progress <id>")
    try:
        service = _build_service()
        service.mark(int(args[0]), "in-progress")
        print(f"Task marked as in-progress (ID: {args[0]})")
    except TaskNotFoundError as exc:
        _die(str(exc))
    except ValueError:
        _die(f"Invalid ID: {args[0]}")


def mark_done(args: List[str]) -> None:
    if len(args) < 1:
        _die("Usage: task-cli mark-done <id>")
    try:
        service = _build_service()
        service.mark(int(args[0]), "done")
        print(f"Task marked as done (ID: {args[0]})")
    except TaskNotFoundError as exc:
        _die(str(exc))
    except ValueError:
        _die(f"Invalid ID: {args[0]}")


def list_tasks(args: List[str]) -> None:
    service = _build_service()
    status_filter = args[0] if args else None
    valid_statuses = {"done", "todo", "in-progress"}

    if status_filter and status_filter not in valid_statuses:
        _die(f"Invalid status: '{status_filter}'. Valid values: {', '.join(sorted(valid_statuses))}")

    if status_filter:
        tasks = service.list_by_status(status_filter)
        _print_tasks(tasks, header=f"Tasks [{status_filter}]:")
    else:
        tasks = service.list_all()
        _print_tasks(tasks, header="All tasks:")


COMMANDS = {
    "add": add,
    "update": update,
    "delete": delete,
    "mark-in-progress": mark_in_progress,
    "mark-done": mark_done,
    "list": list_tasks,
}


def main() -> None:
    args = sys.argv[1:]
    if not args:
        _die("Usage: task-cli <command> [arguments]")

    command = args[0]
    handler = COMMANDS.get(command)
    if handler is None:
        _die(f"Unknown command: '{command}'")

    handler(args[1:])
