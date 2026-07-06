import json
import sys
from datetime import datetime
from pathlib import Path

TASKS_FILE = Path(__file__).parent / "tasks.json"


def load_tasks():
    if not TASKS_FILE.exists():
        return []
    with open(TASKS_FILE, "r") as f:
        return json.load(f)


def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def next_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1


def now():
    return datetime.now().isoformat()


def add(description):
    tasks = load_tasks()
    task = {
        "id": next_id(tasks),
        "description": description,
        "status": "todo",
        "createdAt": now(),
        "updatedAt": now(),
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Task added successfully (ID: {task['id']})")


def update(task_id, description):
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["description"] = description
            t["updatedAt"] = now()
            save_tasks(tasks)
            print(f"Task updated successfully (ID: {task_id})")
            return
    print(f"Task with ID {task_id} not found", file=sys.stderr)
    sys.exit(1)


def delete(task_id):
    tasks = load_tasks()
    for i, t in enumerate(tasks):
        if t["id"] == task_id:
            tasks.pop(i)
            save_tasks(tasks)
            print(f"Task deleted successfully (ID: {task_id})")
            return
    print(f"Task with ID {task_id} not found", file=sys.stderr)
    sys.exit(1)


def mark(task_id, status):
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["status"] = status
            t["updatedAt"] = now()
            save_tasks(tasks)
            print(f"Task marked as {status} (ID: {task_id})")
            return
    print(f"Task with ID {task_id} not found", file=sys.stderr)
    sys.exit(1)


def list_tasks(status_filter=None):
    tasks = load_tasks()
    if status_filter:
        tasks = [t for t in tasks if t["status"] == status_filter]
    if not tasks:
        print("No tasks found.")
        return
    for t in tasks:
        print(f"{t['id']}. {t['description']} [{t['status']}]")


def main():
    args = sys.argv[1:]
    if not args:
        print("Usage: task-cli <command> [arguments]", file=sys.stderr)
        sys.exit(1)

    command = args[0]

    if command == "add":
        if len(args) < 2:
            print("Usage: task-cli add <description>", file=sys.stderr)
            sys.exit(1)
        add(args[1])

    elif command == "update":
        if len(args) < 3:
            print("Usage: task-cli update <id> <description>", file=sys.stderr)
            sys.exit(1)
        update(int(args[1]), args[2])

    elif command == "delete":
        if len(args) < 2:
            print("Usage: task-cli delete <id>", file=sys.stderr)
            sys.exit(1)
        delete(int(args[1]))

    elif command == "mark-in-progress":
        if len(args) < 2:
            print("Usage: task-cli mark-in-progress <id>", file=sys.stderr)
            sys.exit(1)
        mark(int(args[1]), "in-progress")

    elif command == "mark-done":
        if len(args) < 2:
            print("Usage: task-cli mark-done <id>", file=sys.stderr)
            sys.exit(1)
        mark(int(args[1]), "done")

    elif command == "list":
        status_map = {
            "done": "done",
            "todo": "todo",
            "in-progress": "in-progress",
        }
        filter_val = status_map.get(args[1]) if len(args) > 1 else None
        list_tasks(filter_val)

    else:
        print(f"Unknown command: {command}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
