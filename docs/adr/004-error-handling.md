# ADR 004: Error Handling Strategy

**Status:** Accepted  
**Date:** 2026-07-06  

## Context

A CLI tool must communicate errors clearly to the user (via stderr) and return appropriate exit codes. The business logic must be decoupled from the output mechanism so it remains testable without capturing stdout/stderr.

## Decision Drivers

- Business logic should not call `print()` or `sys.exit()`
- CLI layer should own all user-facing output and exit codes
- Errors should be typed so callers can handle them specifically
- Invalid user input (nonexistent ID, non-integer ID, unknown command) should produce distinct messages

## Decision

1. **Domain exceptions** — a `TaskNotFoundError` exception (inheriting from `TaskTrackerError`) is raised by `TaskService` when an operation targets a nonexistent ID.

2. **CLI-layer error handling** — the CLI handlers catch exceptions and call `_die()`, which prints to stderr and calls `sys.exit(1)`.

3. **Input validation** — the CLI layer validates argument presence and integer conversion before calling the service, producing specific usage messages.

```
User input  →  CLI handler (validate args, parse int)  →  TaskService (raise on error)
                                                               ↓
                                              CLI handler (catch, print to stderr, exit 1)
```

4. **Exit codes:**
   - `0` — success
   - `1` — any error (invalid input, nonexistent task, unknown command)

## Consequences

**Positive:**
- `TaskService` can be unit-tested without mocking stdout/stderr or catching `SystemExit`.
- Error messages are consistent (all go through `_die()` in the CLI layer).
- Adding a different interface (e.g. a GUI) means reusing `TaskService` with a new error-presentation layer.

**Negative:**
- Two-layer error handling (exception + `sys.exit`) adds indirection.
- `ValueError` from invalid IDs is caught at the CLI layer rather than converted to a typed exception.
