# ADR 002: Package Structure and Layering

**Status:** Accepted  
**Date:** 2026-07-06  

## Context

As the application grows from a single script into a maintainable codebase, a clear separation of concerns is needed. The code must remain testable at each layer independently.

## Decision Drivers

- Testability — each layer should be testable in isolation
- Single Responsibility Principle
- Future extensibility (e.g. adding a REST API or different storage backend)
- Avoid circular imports

## Considered Options

1. **Single file** — all logic in one module (initial implementation)
2. **Flat module package** — multiple `.py` files in one directory
3. **Layered package with src/ layout** — `src/task_tracker/` with submodules

## Decision

**Use a layered package with `src/` layout.**

```
src/
  task_tracker/
    __init__.py       # Public API exports
    models.py         # Task dataclass
    storage.py        # JSON file I/O (Storage)
    service.py        # Business logic (TaskService)
    exceptions.py     # Domain exceptions
    cli.py            # CLI argument parsing and output
task_cli.py           # Thin entry point
```

### Layer responsibilities

| Layer | Role | Depends on |
|---|---|---|
| `models.Task` | Data representation | — |
| `storage.Storage` | Read/write JSON file | `pathlib`, `json` |
| `service.TaskService` | Business logic (CRUD, status transitions) | `storage`, `models`, `exceptions` |
| `cli` | Parse `sys.argv`, format output, handle exit codes | `service`, `exceptions` |

### Dependency rule

Code may only depend on layers below it. The CLI layer depends on Service, which depends on Storage and Models. Models have no dependencies within the project.

## Consequences

**Positive:**
- Each layer can be unit-tested independently by injecting a mock storage or service.
- Adding an alternative storage (SQLite, REST API) requires only a new `Storage`-compatible class.
- The `src/` layout prevents accidental imports from the project root.

**Negative:**
- Slightly more boilerplate than a single-file approach.
- Requires `sys.path` manipulation or editable install for test discovery.
