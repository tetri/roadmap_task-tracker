# Task Tracker CLI

A simple command-line task manager that stores tasks in a JSON file. Built with Python 3 using only the standard library.

Project page: https://roadmap.sh/projects/task-tracker

## Requirements

- Python 3.9+

## Quick start

```bash
git clone https://github.com/tetri/roadmap_task-tracker.git
cd roadmap_task-tracker
python task_cli.py add "Buy groceries"
```

## Usage

Run commands with `python task_cli.py <command> [arguments]`.

### Adding a task

```bash
python task_cli.py add "Buy groceries"
# Task added successfully (ID: 1)
```

### Updating a task

```bash
python task_cli.py update 1 "Buy groceries and cook dinner"
# Task updated successfully (ID: 1)
```

### Deleting a task

```bash
python task_cli.py delete 1
# Task deleted successfully (ID: 1)
```

### Marking a task

```bash
python task_cli.py mark-in-progress 1
# Task marked as in-progress (ID: 1)

python task_cli.py mark-done 1
# Task marked as done (ID: 1)
```

### Listing tasks

```bash
# All tasks
python task_cli.py list

# By status
python task_cli.py list done     # completed tasks
python task_cli.py list todo     # not started
python task_cli.py list in-progress  # currently being worked on
```

## Project structure

```
src/
  task_tracker/
    __init__.py      # Public API exports
    models.py        # Task dataclass
    storage.py       # JSON file I/O
    service.py       # Business logic
    exceptions.py    # Domain exceptions
    cli.py           # CLI argument parsing
task_cli.py          # Entry point
tests.py             # Unit tests
docs/adr/            # Architecture Decision Records
```

## Storage

Tasks are saved to `tasks.json` in the project directory. The file is created automatically on first use.

```json
{
  "id": 1,
  "description": "Buy groceries",
  "status": "todo",
  "createdAt": "2026-07-06T16:13:28.718139",
  "updatedAt": "2026-07-06T16:13:28.718139"
}
```

## Testing

```bash
python -m unittest tests -v
```

54 unit tests covering all layers: models, storage, service, and CLI integration.

## Architecture decisions

See [docs/adr/](docs/adr/) for the full Architecture Decision Records:

- **ADR-001** — Language and dependency strategy (Python 3 stdlib)
- **ADR-002** — Package structure and layering
- **ADR-003** — Data persistence strategy (JSON file)
- **ADR-004** — Error handling strategy
