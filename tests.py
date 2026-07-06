import unittest
import unittest.mock
import tempfile
import json
import sys
import re
from pathlib import Path

import task_cli


class TestTaskCli(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.tasks_file = Path(self.temp_dir.name) / "tasks.json"
        self.patcher = unittest.mock.patch.object(
            task_cli, "TASKS_FILE", self.tasks_file
        )
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    # ------------------------------------------------------------------ #
    #  Helpers                                                            #
    # ------------------------------------------------------------------ #

    def _capture_stdout(self, func, *args, **kwargs):
        with unittest.mock.patch("sys.stdout") as mock_stdout:
            func(*args, **kwargs)
            written = "".join(
                call.args[0] for call in mock_stdout.write.call_args_list
            )
            return written

    def _capture_stderr(self, func, *args, **kwargs):
        with unittest.mock.patch("sys.stderr") as mock_stderr:
            try:
                func(*args, **kwargs)
            except SystemExit:
                pass
            written = "".join(
                call.args[0] for call in mock_stderr.write.call_args_list
            )
            return written

    def _add_task(self, description="Test task"):
        with unittest.mock.patch("sys.stdout"):
            task_cli.add(description)
        tasks = task_cli.load_tasks()
        return tasks[-1]["id"]

    def _run_main(self, argv):
        with unittest.mock.patch("sys.argv", ["task_cli.py"] + argv):
            try:
                task_cli.main()
            except SystemExit as e:
                return e.code
        return 0

    # ------------------------------------------------------------------ #
    #  add()                                                              #
    # ------------------------------------------------------------------ #

    def test_add_creates_task_with_defaults(self):
        output = self._capture_stdout(task_cli.add, "Buy groceries")
        tasks = task_cli.load_tasks()

        self.assertEqual(len(tasks), 1)
        self.assertEqual(output.strip(), "Task added successfully (ID: 1)")

        task = tasks[0]
        self.assertEqual(task["id"], 1)
        self.assertEqual(task["description"], "Buy groceries")
        self.assertEqual(task["status"], "todo")
        self.assertIn("createdAt", task)
        self.assertIn("updatedAt", task)

    def test_add_increments_id(self):
        id1 = self._add_task("First")
        id2 = self._add_task("Second")
        id3 = self._add_task("Third")

        self.assertEqual(id1, 1)
        self.assertEqual(id2, 2)
        self.assertEqual(id3, 3)

    def test_add_timestamps_are_iso_format(self):
        self._add_task("Task")
        tasks = task_cli.load_tasks()
        pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}"
        self.assertRegex(tasks[0]["createdAt"], pattern)
        self.assertRegex(tasks[0]["updatedAt"], pattern)

    def test_add_empty_description(self):
        output = self._capture_stdout(task_cli.add, "")
        tasks = task_cli.load_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["description"], "")

    def test_add_non_existent_json_file_creates_it(self):
        self.assertFalse(self.tasks_file.exists())
        task_cli.add("New task")
        self.assertTrue(self.tasks_file.exists())

    def test_add_preserves_existing_tasks(self):
        self._add_task("Task A")
        self._add_task("Task B")
        tasks = task_cli.load_tasks()
        self.assertEqual(len(tasks), 2)

    # ------------------------------------------------------------------ #
    #  update()                                                           #
    # ------------------------------------------------------------------ #

    def test_update_description(self):
        task_id = self._add_task("Old description")

        output = self._capture_stdout(task_cli.update, task_id, "New description")
        tasks = task_cli.load_tasks()

        self.assertEqual(output.strip(), f"Task updated successfully (ID: {task_id})")
        self.assertEqual(tasks[0]["description"], "New description")

    def test_update_updates_updatedAt(self):
        task_id = self._add_task("Task")
        original = task_cli.load_tasks()[0]["updatedAt"]

        task_cli.update(task_id, "Updated")
        current = task_cli.load_tasks()[0]["updatedAt"]

        self.assertNotEqual(original, current)

    def test_update_does_not_change_createdAt(self):
        task_id = self._add_task("Task")
        original = task_cli.load_tasks()[0]["createdAt"]

        task_cli.update(task_id, "Updated")

        self.assertEqual(task_cli.load_tasks()[0]["createdAt"], original)

    def test_update_nonexistent_id_exits(self):
        with self.assertRaises(SystemExit) as ctx:
            task_cli.update(999, "Whatever")
        self.assertEqual(ctx.exception.code, 1)

    def test_update_nonexistent_id_prints_error(self):
        err = self._capture_stderr(task_cli.update, 999, "Whatever")
        self.assertIn("not found", err)

    # ------------------------------------------------------------------ #
    #  delete()                                                           #
    # ------------------------------------------------------------------ #

    def test_delete_removes_task(self):
        id_a = self._add_task("Task A")
        self._add_task("Task B")

        output = self._capture_stdout(task_cli.delete, id_a)
        tasks = task_cli.load_tasks()

        self.assertEqual(output.strip(), f"Task deleted successfully (ID: {id_a})")
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["id"], 2)

    def test_delete_nonexistent_id_exits(self):
        with self.assertRaises(SystemExit) as ctx:
            task_cli.delete(999)
        self.assertEqual(ctx.exception.code, 1)

    def test_delete_nonexistent_id_prints_error(self):
        err = self._capture_stderr(task_cli.delete, 999)
        self.assertIn("not found", err)

    def test_delete_from_empty_list_exits(self):
        with self.assertRaises(SystemExit) as ctx:
            task_cli.delete(1)
        self.assertEqual(ctx.exception.code, 1)

    # ------------------------------------------------------------------ #
    #  mark()  (mark-in-progress / mark-done)                             #
    # ------------------------------------------------------------------ #

    def test_mark_in_progress(self):
        task_id = self._add_task("Task")

        output = self._capture_stdout(task_cli.mark, task_id, "in-progress")
        tasks = task_cli.load_tasks()

        self.assertEqual(output.strip(), f"Task marked as in-progress (ID: {task_id})")
        self.assertEqual(tasks[0]["status"], "in-progress")

    def test_mark_done(self):
        task_id = self._add_task("Task")

        output = self._capture_stdout(task_cli.mark, task_id, "done")
        tasks = task_cli.load_tasks()

        self.assertEqual(output.strip(), f"Task marked as done (ID: {task_id})")
        self.assertEqual(tasks[0]["status"], "done")

    def test_mark_progression(self):
        task_id = self._add_task("Task")
        self.assertEqual(task_cli.load_tasks()[0]["status"], "todo")

        task_cli.mark(task_id, "in-progress")
        self.assertEqual(task_cli.load_tasks()[0]["status"], "in-progress")

        task_cli.mark(task_id, "done")
        self.assertEqual(task_cli.load_tasks()[0]["status"], "done")

    def test_mark_updates_updatedAt(self):
        task_id = self._add_task("Task")
        original = task_cli.load_tasks()[0]["updatedAt"]

        task_cli.mark(task_id, "done")

        self.assertNotEqual(original, task_cli.load_tasks()[0]["updatedAt"])

    def test_mark_nonexistent_id_exits(self):
        with self.assertRaises(SystemExit) as ctx:
            task_cli.mark(999, "done")
        self.assertEqual(ctx.exception.code, 1)

    def test_mark_nonexistent_id_prints_error(self):
        err = self._capture_stderr(task_cli.mark, 999, "done")
        self.assertIn("not found", err)

    # ------------------------------------------------------------------ #
    #  list_tasks()                                                       #
    # ------------------------------------------------------------------ #

    def test_list_all(self):
        self._add_task("Task A")
        self._add_task("Task B")

        output = self._capture_stdout(task_cli.list_tasks)
        self.assertIn("Task A", output)
        self.assertIn("Task B", output)
        self.assertIn("[todo]", output)

    def test_list_filter_done(self):
        t1 = self._add_task("Task A")
        self._add_task("Task B")
        task_cli.mark(t1, "done")

        output = self._capture_stdout(task_cli.list_tasks, "done")
        self.assertIn("Task A", output)
        self.assertNotIn("Task B", output)

    def test_list_filter_todo(self):
        self._add_task("Task A")
        t2 = self._add_task("Task B")
        task_cli.mark(t2, "done")

        output = self._capture_stdout(task_cli.list_tasks, "todo")
        self.assertIn("Task A", output)
        self.assertNotIn("Task B", output)

    def test_list_filter_in_progress(self):
        t1 = self._add_task("Task A")
        self._add_task("Task B")
        task_cli.mark(t1, "in-progress")

        output = self._capture_stdout(task_cli.list_tasks, "in-progress")
        self.assertIn("Task A", output)
        self.assertNotIn("Task B", output)

    def test_list_empty(self):
        output = self._capture_stdout(task_cli.list_tasks)
        self.assertIn("No tasks found.", output)

    def test_list_empty_with_filter(self):
        output = self._capture_stdout(task_cli.list_tasks, "done")
        self.assertIn("No tasks found.", output)

    # ------------------------------------------------------------------ #
    #  main()  (CLI integration)                                          #
    # ------------------------------------------------------------------ #

    def test_main_no_args_prints_usage_and_exits(self):
        with unittest.mock.patch("sys.stderr") as mock_stderr:
            code = self._run_main([])
            written = "".join(
                call.args[0] for call in mock_stderr.write.call_args_list
            )
        self.assertEqual(code, 1)
        self.assertIn("Usage", written)

    def test_main_unknown_command_exits(self):
        code = self._run_main(["unknown"])
        self.assertEqual(code, 1)

    def test_main_add(self):
        code = self._run_main(["add", "Buy groceries"])
        tasks = task_cli.load_tasks()
        self.assertEqual(code, 0)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["description"], "Buy groceries")

    def test_main_add_missing_arg_exits(self):
        code = self._run_main(["add"])
        self.assertEqual(code, 1)

    def test_main_update(self):
        self._add_task("Old")
        code = self._run_main(["update", "1", "New"])
        tasks = task_cli.load_tasks()
        self.assertEqual(code, 0)
        self.assertEqual(tasks[0]["description"], "New")

    def test_main_update_missing_args_exits(self):
        code = self._run_main(["update", "1"])
        self.assertEqual(code, 1)

    def test_main_update_no_args_exits(self):
        code = self._run_main(["update"])
        self.assertEqual(code, 1)

    def test_main_delete(self):
        self._add_task("Task")
        code = self._run_main(["delete", "1"])
        tasks = task_cli.load_tasks()
        self.assertEqual(code, 0)
        self.assertEqual(len(tasks), 0)

    def test_main_delete_missing_arg_exits(self):
        code = self._run_main(["delete"])
        self.assertEqual(code, 1)

    def test_main_mark_in_progress(self):
        self._add_task("Task")
        code = self._run_main(["mark-in-progress", "1"])
        tasks = task_cli.load_tasks()
        self.assertEqual(code, 0)
        self.assertEqual(tasks[0]["status"], "in-progress")

    def test_main_mark_in_progress_missing_arg_exits(self):
        code = self._run_main(["mark-in-progress"])
        self.assertEqual(code, 1)

    def test_main_mark_done(self):
        self._add_task("Task")
        code = self._run_main(["mark-done", "1"])
        tasks = task_cli.load_tasks()
        self.assertEqual(code, 0)
        self.assertEqual(tasks[0]["status"], "done")

    def test_main_mark_done_missing_arg_exits(self):
        code = self._run_main(["mark-done"])
        self.assertEqual(code, 1)

    def test_main_list_all(self):
        self._add_task("Task A")
        self._add_task("Task B")
        with unittest.mock.patch("sys.stdout") as mock_stdout:
            code = self._run_main(["list"])
            written = "".join(
                call.args[0] for call in mock_stdout.write.call_args_list
            )
        self.assertEqual(code, 0)
        self.assertIn("Task A", written)
        self.assertIn("Task B", written)

    def test_main_list_done(self):
        self._add_task("Task A")
        t2 = self._add_task("Task B")
        task_cli.mark(t2, "done")
        with unittest.mock.patch("sys.stdout") as mock_stdout:
            code = self._run_main(["list", "done"])
            written = "".join(
                call.args[0] for call in mock_stdout.write.call_args_list
            )
        self.assertEqual(code, 0)
        self.assertNotIn("Task A", written)
        self.assertIn("Task B", written)

    def test_main_list_todo(self):
        self._add_task("Task A")
        t2 = self._add_task("Task B")
        task_cli.mark(t2, "done")
        with unittest.mock.patch("sys.stdout") as mock_stdout:
            code = self._run_main(["list", "todo"])
            written = "".join(
                call.args[0] for call in mock_stdout.write.call_args_list
            )
        self.assertEqual(code, 0)
        self.assertIn("Task A", written)
        self.assertNotIn("Task B", written)

    def test_main_list_in_progress(self):
        t1 = self._add_task("Task A")
        self._add_task("Task B")
        task_cli.mark(t1, "in-progress")
        with unittest.mock.patch("sys.stdout") as mock_stdout:
            code = self._run_main(["list", "in-progress"])
            written = "".join(
                call.args[0] for call in mock_stdout.write.call_args_list
            )
        self.assertEqual(code, 0)
        self.assertIn("Task A", written)
        self.assertNotIn("Task B", written)

    def test_main_list_with_unknown_filter_lists_all(self):
        self._add_task("Task A")
        with unittest.mock.patch("sys.stdout") as mock_stdout:
            code = self._run_main(["list", "unknown"])
            written = "".join(
                call.args[0] for call in mock_stdout.write.call_args_list
            )
        self.assertEqual(code, 0)
        self.assertIn("Task A", written)

    # ------------------------------------------------------------------ #
    #  JSON file integrity                                                #
    # ------------------------------------------------------------------ #

    def test_json_file_is_valid(self):
        self._add_task("Task")
        with open(self.tasks_file, "r") as f:
            data = json.load(f)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 1)

    def test_json_file_does_not_exist_before_first_add(self):
        self.assertFalse(self.tasks_file.exists())

    def test_json_file_persists_after_reload(self):
        self._add_task("Task")
        reloaded = task_cli.load_tasks()
        self.assertEqual(len(reloaded), 1)
        self.assertEqual(reloaded[0]["id"], 1)

    # ------------------------------------------------------------------ #
    #  next_id()                                                          #
    # ------------------------------------------------------------------ #

    def test_next_id_empty_list(self):
        self.assertEqual(task_cli.next_id([]), 1)

    def test_next_id_with_existing(self):
        self.assertEqual(task_cli.next_id([{"id": 5}]), 6)

    def test_next_id_with_multiple(self):
        tasks = [{"id": 1}, {"id": 3}, {"id": 7}]
        self.assertEqual(task_cli.next_id(tasks), 8)

    def test_next_id_handles_single_item(self):
        self.assertEqual(task_cli.next_id([{"id": 1}]), 2)

    # ------------------------------------------------------------------ #
    #  now()                                                              #
    # ------------------------------------------------------------------ #

    def test_now_returns_string(self):
        self.assertIsInstance(task_cli.now(), str)

    def test_now_iso_format(self):
        result = task_cli.now()
        pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}"
        self.assertRegex(result, pattern)

    # ------------------------------------------------------------------ #
    #  Edge cases / error handling                                        #
    # ------------------------------------------------------------------ #

    def test_corrupted_json_file_raises_error(self):
        self.tasks_file.write_text("{invalid json")
        with self.assertRaises(json.JSONDecodeError):
            task_cli.load_tasks()

    def test_add_special_characters(self):
        desc = "Task with $pecial @#$ characters & more"
        self._add_task(desc)
        tasks = task_cli.load_tasks()
        self.assertEqual(tasks[0]["description"], desc)

    def test_add_unicode(self):
        desc = "Café à la carte — 日本語 тоже поддерживается"
        self._add_task(desc)
        tasks = task_cli.load_tasks()
        self.assertEqual(tasks[0]["description"], desc)

    def test_update_empty_description(self):
        task_id = self._add_task("Original")
        task_cli.update(task_id, "")
        tasks = task_cli.load_tasks()
        self.assertEqual(tasks[0]["description"], "")

    def test_delete_mid_id_and_re_add(self):
        self._add_task("A")
        self._add_task("B")
        self._add_task("C")
        task_cli.delete(2)
        new_id = self._add_task("D")
        self.assertEqual(new_id, 4)

    def test_mark_after_delete_nonexistent(self):
        self._add_task("Task")
        task_cli.delete(1)
        with self.assertRaises(SystemExit):
            task_cli.mark(1, "done")

    def test_multiple_operations_sequence(self):
        self._add_task("A")
        self._add_task("B")
        task_cli.update(1, "A updated")
        task_cli.mark(2, "done")
        task_cli.delete(1)
        tasks = task_cli.load_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["id"], 2)
        self.assertEqual(tasks[0]["status"], "done")
        self.assertEqual(tasks[0]["description"], "B")
