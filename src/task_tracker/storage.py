from __future__ import annotations

import json
from pathlib import Path
from typing import List


class Storage:
    """Handles reading and writing tasks to a JSON file."""

    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path

    def load(self) -> List[dict]:
        """Load all tasks from the JSON file.

        Returns an empty list if the file does not exist.
        """
        if not self.file_path.exists():
            return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save(self, tasks: List[dict]) -> None:
        """Persist tasks to the JSON file."""
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
