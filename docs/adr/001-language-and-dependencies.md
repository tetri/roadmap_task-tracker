# ADR 001: Language and Dependency Strategy

**Status:** Accepted  
**Date:** 2026-07-06  

## Context

The Task Tracker CLI needs to be a cross-platform tool with minimal setup friction. The target users are developers who should be able to clone the repo and run the tool immediately.

## Decision Drivers

- Zero setup friction (no `pip install`, no virtualenv required)
- Cross-platform support (Windows, macOS, Linux)
- Long-term maintainability
- Built-in JSON and filesystem modules

## Considered Options

| Option | Runtime required | Dependencies | Setup steps |
|---|---|---|---|
| Python 3 stdlib | Python 3.9+ pre-installed on most systems | 0 (stdlib only) | Clone + run |
| Python + external libs | Python 3.9+ | click, pydantic, etc. | `pip install -r requirements.txt` |
| Node.js | Node.js 18+ | 0 (fs, path only) | Clone + run |
| Rust | Rust toolchain | 0 | `cargo build` |

## Decision

**Use Python 3 with only the standard library.**

- Python 3.9+ is pre-installed on most Linux/macOS systems and easily installed on Windows.
- `json`, `pathlib`, `datetime`, `sys`, `unittest` cover all requirements: JSON persistence, filesystem operations, argument parsing, and test infrastructure.
- No build step, no dependency resolution, no lockfile.

## Consequences

**Positive:**
- Zero setup — `python task_cli.py` works immediately.
- No supply-chain risk from third-party packages.
- Trivially reproducible builds across environments.

**Negative:**
- Lacks conveniences like `argparse` declarative subcommands (manual `sys.argv` parsing).
- No type-checking at runtime without an external type checker (mypy is optional, not required).
