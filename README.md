# Task Tracker CLI

A simple command-line task manager that stores tasks in a JSON file. Built with Python 3 using only the standard library.

## Requirements

- Python 3.6+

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
python task_cli.py list done
python task_cli.py list todo
python task_cli.py list in-progress
```

## Storage

Tasks are saved to `tasks.json` in the project directory. The file is created automatically on first use.

Each task has the following structure:

```json
{
  "id": 1,
  "description": "Buy groceries",
  "status": "todo",
  "createdAt": "2026-07-06T16:13:28.718139",
  "updatedAt": "2026-07-06T16:13:28.718139"
}
```

- **id** — unique identifier
- **description** — short description of the task
- **status** — `todo`, `in-progress`, or `done`
- **createdAt** — ISO timestamp of creation
- **updatedAt** — ISO timestamp of last update

## Testing

```bash
python -m unittest tests -v
```

Run 61 unit tests covering all operations, edge cases, and CLI integration.
