# ADR 003: Data Persistence Strategy

**Status:** Accepted  
**Date:** 2026-07-06  

## Context

The application must persist tasks between invocations. The storage mechanism should be simple, human-readable, and require zero infrastructure.

## Decision Drivers

- No external services (database server, cloud storage)
- Human-readable format for debugging and manual inspection
- Portable across operating systems
- Fits within the "no external dependencies" constraint

## Considered Options

| Option | Human-readable | Setup | Concurrent writes |
|---|---|---|---|
| JSON file | Yes | None | Not safe |
| SQLite | Partially (binary format) | Python built-in `sqlite3` | Safe |
| CSV | Yes | None | Not safe |
| Plain text | Yes | None | Not safe |
| pickle | No | None | Not safe |

## Decision

**Use a single JSON file (`tasks.json`) in the project root.**

- `json` is built into the Python standard library.
- The file stores a JSON array of task objects with `id`, `description`, `status`, `createdAt`, `updatedAt`.
- The file is created lazily on the first `add` operation.
- The entire file is read into memory on load and fully rewritten on save.

### Why not SQLite?

SQLite would be the correct choice for a multi-user or concurrent-access scenario, but this is a single-user CLI tool. The simplicity of JSON outweighs the concurrency and query benefits of SQLite for this use case.

## Consequences

**Positive:**
- Zero setup — the file appears automatically.
- Editable in any text editor.
- Easy to back up, copy, or version.

**Negative:**
- No concurrent-write safety (two simultaneous CLI invocations can corrupt the file).
- Entire file must be read/written on every operation (not a concern at this scale).
- No query language — filtering is done in Python.
- `json` module does not natively enforce a schema; malformed files raise `JSONDecodeError`.
