import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional
from unittest.mock import patch

# Ensure the source package is importable.
SRC_DIR = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC_DIR))

from task_tracker.cli import COMMANDS, main as cli_main
from task_tracker.exceptions import TaskNotFoundError
from task_tracker.models import Task
from task_tracker.service import TaskService
from task_tracker.storage import Storage


class TestTaskModel(unittest.TestCase):
    def test_create_task(self) -> None:
        task = Task(id=1, description="Buy groceries")
        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "Buy groceries")
        self.assertEqual(task.status, "todo")
        self.assertIsInstance(task.createdAt, str)
        self.assertIsInstance(task.updatedAt, str)

    def test_to_dict(self) -> None:
        task = Task(id=1, description="Test", status="done")
        d = task.to_dict()
        self.assertEqual(d["id"], 1)
        self.assertEqual(d["description"], "Test")
        self.assertEqual(d["status"], "done")
        self.assertIn("createdAt", d)
        self.assertIn("updatedAt", d)

    def test_from_dict(self) -> None:
        data = {
            "id": 42,
            "description": "From dict",
            "status": "in-progress",
            "createdAt": "2026-01-01T00:00:00",
            "updatedAt": "2026-01-01T00:00:00",
        }
        task = Task.from_dict(data)
        self.assertEqual(task.id, 42)
        self.assertEqual(task.description, "From dict")
        self.assertEqual(task.status, "in-progress")
        self.assertEqual(task.createdAt, "2026-01-01T00:00:00")

    def test_round_trip(self) -> None:
        original = Task(id=7, description="Round trip")
        data = original.to_dict()
        restored = Task.from_dict(data)
        self.assertEqual(original.id, restored.id)
        self.assertEqual(original.description, restored.description)
        self.assertEqual(original.status, restored.status)


class TestStorage(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.file = Path(self.tmp.name) / "tasks.json"
        self.storage = Storage(self.file)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_load_non_existent_file(self) -> None:
        self.assertEqual(self.storage.load(), [])

    def test_save_and_load(self) -> None:
        data = [{"id": 1, "description": "Task"}]
        self.storage.save(data)
        loaded = self.storage.load()
        self.assertEqual(loaded, data)

    def test_load_after_save(self) -> None:
        self.storage.save([{"id": 1}])
        self.storage.save([{"id": 2}])
        self.assertEqual(self.storage.load(), [{"id": 2}])

    def test_file_created(self) -> None:
        self.assertFalse(self.file.exists())
        self.storage.save([{"id": 1}])
        self.assertTrue(self.file.exists())


class TestTaskService(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.file = Path(self.tmp.name) / "tasks.json"
        self.service = TaskService(Storage(self.file))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    # --- add ---

    def test_add_returns_task_with_id(self) -> None:
        task = self.service.add("First")
        self.assertEqual(task.id, 1)
        self.assertEqual(task.description, "First")
        self.assertEqual(task.status, "todo")

    def test_add_increments_id(self) -> None:
        self.assertEqual(self.service.add("A").id, 1)
        self.assertEqual(self.service.add("B").id, 2)
        self.assertEqual(self.service.add("C").id, 3)

    def test_add_persists(self) -> None:
        self.service.add("Persist me")
        all_tasks = self.service.list_all()
        self.assertEqual(len(all_tasks), 1)
        self.assertEqual(all_tasks[0].description, "Persist me")

    def test_add_empty_description(self) -> None:
        task = self.service.add("")
        self.assertEqual(task.description, "")

    # --- update ---

    def test_update_description(self) -> None:
        self.service.add("Old")
        updated = self.service.update(1, "New")
        self.assertEqual(updated.description, "New")
        self.assertEqual(self.service.list_all()[0].description, "New")

    def test_update_preserves_created_at(self) -> None:
        self.service.add("Task")
        original = self.service.list_all()[0].createdAt
        self.service.update(1, "Updated")
        self.assertEqual(self.service.list_all()[0].createdAt, original)

    def test_update_nonexistent_raises(self) -> None:
        with self.assertRaises(TaskNotFoundError):
            self.service.update(999, "Nope")

    # --- delete ---

    def test_delete_removes_task(self) -> None:
        self.service.add("A")
        self.service.add("B")
        self.service.delete(1)
        tasks = self.service.list_all()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].id, 2)

    def test_delete_nonexistent_raises(self) -> None:
        with self.assertRaises(TaskNotFoundError):
            self.service.delete(999)

    def test_delete_from_empty_raises(self) -> None:
        with self.assertRaises(TaskNotFoundError):
            self.service.delete(1)

    # --- mark ---

    def test_mark_in_progress(self) -> None:
        self.service.add("Task")
        updated = self.service.mark(1, "in-progress")
        self.assertEqual(updated.status, "in-progress")
        self.assertEqual(self.service.list_all()[0].status, "in-progress")

    def test_mark_done(self) -> None:
        self.service.add("Task")
        updated = self.service.mark(1, "done")
        self.assertEqual(updated.status, "done")

    def test_mark_progression(self) -> None:
        self.service.add("Task")
        self.assertEqual(self.service.list_all()[0].status, "todo")
        self.service.mark(1, "in-progress")
        self.service.mark(1, "done")
        self.assertEqual(self.service.list_all()[0].status, "done")

    def test_mark_updates_updated_at(self) -> None:
        self.service.add("Task")
        orig = self.service.list_all()[0].updatedAt
        self.service.mark(1, "done")
        self.assertNotEqual(orig, self.service.list_all()[0].updatedAt)

    def test_mark_nonexistent_raises(self) -> None:
        with self.assertRaises(TaskNotFoundError):
            self.service.mark(999, "done")

    # --- list ---

    def test_list_all_empty(self) -> None:
        self.assertEqual(self.service.list_all(), [])

    def test_list_all(self) -> None:
        self.service.add("A")
        self.service.add("B")
        self.assertEqual(len(self.service.list_all()), 2)

    def test_list_by_status(self) -> None:
        t1 = self.service.add("A")
        self.service.add("B")
        self.service.mark(t1.id, "done")
        done = self.service.list_by_status("done")
        todo = self.service.list_by_status("todo")
        self.assertEqual(len(done), 1)
        self.assertEqual(done[0].id, t1.id)
        self.assertEqual(len(todo), 1)

    # --- edge cases ---

    def test_add_unicode(self) -> None:
        desc = "Café à la carte — 日本語"
        self.service.add(desc)
        self.assertEqual(self.service.list_all()[0].description, desc)

    def test_sequence_of_operations(self) -> None:
        self.service.add("A")
        self.service.add("B")
        self.service.update(1, "A updated")
        self.service.mark(2, "done")
        self.service.delete(1)
        tasks = self.service.list_all()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].id, 2)
        self.assertEqual(tasks[0].description, "B")
        self.assertEqual(tasks[0].status, "done")

    def test_id_after_delete(self) -> None:
        self.service.add("A")
        self.service.add("B")
        self.service.add("C")
        self.service.delete(2)
        new = self.service.add("D")
        self.assertEqual(new.id, 4)


class TestCliCommands(unittest.TestCase):
    """Test the CLI handler functions directly."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        # Override the tasks file used by the CLI.
        self.tasks_file = Path(self.tmp.name) / "tasks.json"
        self._file_patch = patch(
            "task_tracker.cli._build_service",
            return_value=TaskService(Storage(self.tasks_file)),
        )
        self._file_patch.start()

    def tearDown(self) -> None:
        self._file_patch.stop()
        self.tmp.cleanup()

    def _run_command(self, cmd: str, args: list[str]) -> Optional[str]:
        """Run a CLI command and return stdout."""
        with patch("sys.stdout") as mock_stdout:
            try:
                COMMANDS[cmd](args)
            except SystemExit:
                pass
            calls = mock_stdout.write.call_args_list
            return "".join(c.args[0] for c in calls) if calls else None

    def _run_stderr(self, cmd: str, args: list[str]) -> str:
        """Run a CLI command and return stderr."""
        with patch("sys.stderr") as mock_stderr:
            try:
                COMMANDS[cmd](args)
            except SystemExit:
                pass
            calls = mock_stderr.write.call_args_list
            return "".join(c.args[0] for c in calls)

    # --- add ---
    def test_add_command(self) -> None:
        out = self._run_command("add", ["Buy groceries"])
        self.assertIn("Task added successfully", out)
        self.assertIn("ID: 1", out)

    def test_add_missing_arg(self) -> None:
        err = self._run_stderr("add", [])
        self.assertIn("Usage", err)

    # --- update ---
    def test_update_command(self) -> None:
        self._run_command("add", ["Old"])
        out = self._run_command("update", ["1", "New"])
        self.assertIn("updated successfully", out)

    def test_update_missing_args(self) -> None:
        err = self._run_stderr("update", [])
        self.assertIn("Usage", err)

    def test_update_nonexistent(self) -> None:
        err = self._run_stderr("update", ["999", "Nope"])
        self.assertIn("not found", err)

    def test_update_invalid_id(self) -> None:
        err = self._run_stderr("update", ["abc", "Nope"])
        self.assertIn("Invalid ID", err)

    # --- delete ---
    def test_delete_command(self) -> None:
        self._run_command("add", ["Task"])
        out = self._run_command("delete", ["1"])
        self.assertIn("deleted successfully", out)

    def test_delete_missing_arg(self) -> None:
        err = self._run_stderr("delete", [])
        self.assertIn("Usage", err)

    def test_delete_nonexistent(self) -> None:
        err = self._run_stderr("delete", ["999"])
        self.assertIn("not found", err)

    def test_delete_invalid_id(self) -> None:
        err = self._run_stderr("delete", ["abc"])
        self.assertIn("Invalid ID", err)

    # --- mark-in-progress ---
    def test_mark_in_progress_command(self) -> None:
        self._run_command("add", ["Task"])
        out = self._run_command("mark-in-progress", ["1"])
        self.assertIn("marked as in-progress", out)

    def test_mark_in_progress_missing_arg(self) -> None:
        err = self._run_stderr("mark-in-progress", [])
        self.assertIn("Usage", err)

    # --- mark-done ---
    def test_mark_done_command(self) -> None:
        self._run_command("add", ["Task"])
        out = self._run_command("mark-done", ["1"])
        self.assertIn("marked as done", out)

    def test_mark_done_missing_arg(self) -> None:
        err = self._run_stderr("mark-done", [])
        self.assertIn("Usage", err)

    # --- list ---
    def test_list_all_command(self) -> None:
        self._run_command("add", ["A"])
        self._run_command("add", ["B"])
        out = self._run_command("list", [])
        self.assertIn("All tasks:", out)
        self.assertIn("A [todo]", out)
        self.assertIn("B [todo]", out)

    def test_list_done(self) -> None:
        self._run_command("add", ["A"])
        self._run_command("mark-done", ["1"])
        self._run_command("add", ["B"])
        out = self._run_command("list", ["done"])
        self.assertIn("A", out)
        self.assertNotIn("B", out)

    def test_list_todo(self) -> None:
        self._run_command("add", ["A"])
        self._run_command("mark-done", ["1"])
        self._run_command("add", ["B"])
        out = self._run_command("list", ["todo"])
        self.assertIn("B", out)
        self.assertNotIn("A", out)

    def test_list_in_progress(self) -> None:
        self._run_command("add", ["A"])
        self._run_command("mark-in-progress", ["1"])
        out = self._run_command("list", ["in-progress"])
        self.assertIn("A", out)

    def test_list_invalid_status(self) -> None:
        err = self._run_stderr("list", ["bogus"])
        self.assertIn("Invalid status", err)

    def test_list_empty(self) -> None:
        out = self._run_command("list", [])
        self.assertIn("No tasks found", out)

    # --- unknown command ---
    def test_main_unknown_command(self) -> None:
        with patch("sys.argv", ["task_cli.py", "unknown"]):
            with self.assertRaises(SystemExit):
                cli_main()

    def test_main_no_args(self) -> None:
        with patch("sys.argv", ["task_cli.py"]):
            with self.assertRaises(SystemExit):
                cli_main()

    # --- main integration ---
    def test_main_add(self) -> None:
        with patch("sys.argv", ["task_cli.py", "add", "Main task"]):
            cli_main()
        tasks = TaskService(Storage(self.tasks_file)).list_all()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].description, "Main task")

    def test_main_list(self) -> None:
        TaskService(Storage(self.tasks_file)).add("Pre-existing")
        with patch("sys.stdout"):
            with patch("sys.argv", ["task_cli.py", "list"]):
                cli_main()

    def test_main_mark_done(self) -> None:
        TaskService(Storage(self.tasks_file)).add("Task")
        with patch("sys.argv", ["task_cli.py", "mark-done", "1"]):
            cli_main()
        tasks = TaskService(Storage(self.tasks_file)).list_all()
        self.assertEqual(tasks[0].status, "done")


if __name__ == "__main__":
    unittest.main()
