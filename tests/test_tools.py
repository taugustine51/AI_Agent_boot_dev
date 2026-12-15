"""Offline tool tests use a fresh workspace instead of editing the calculator."""

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from functions.get_file_content import MAX_CHARS, get_file_content
from functions.get_files_info import get_files_info
from functions.get_writing_file import write_file
from functions.run_python import run_python_file


class ToolTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "workspace"
        self.root.mkdir()

    def test_write_read_and_list(self):
        write_file(self.root, "pkg/note.txt", "first draft")
        write_file(self.root, "pkg/note.txt", "café")
        self.assertEqual(get_file_content(self.root, "pkg/note.txt"), "café")
        self.assertIn("is_dir=True", get_files_info(self.root))
        self.assertIn("note.txt: file_size=5 bytes", get_files_info(self.root, "pkg"))

    def test_truncation_only_when_content_remains(self):
        full = "a" * MAX_CHARS
        write_file(self.root, "note.txt", full)
        self.assertEqual(get_file_content(self.root, "note.txt"), full)
        write_file(self.root, "note.txt", full + "b")
        self.assertEqual(
            get_file_content(self.root, "note.txt"),
            full + f'[...File "note.txt" truncated at {MAX_CHARS} characters]',
        )

    def test_all_tools_reject_outside_paths(self):
        for tool, args in [
            (get_files_info, ("..",)),
            (get_file_content, ("../note.txt",)),
            (write_file, ("../note.txt", "outside")),
            (run_python_file, ("../main.py",)),
        ]:
            with self.subTest(tool=tool.__name__):
                self.assertIn("outside the permitted", tool(self.root, *args))
        self.assertFalse((self.root.parent / "note.txt").exists())

    def test_symlink_to_parent_is_rejected(self):
        try:
            (self.root / "link").symlink_to(self.root.parent, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Cannot create a directory symlink here: {exc}")
        self.assertIn("outside the permitted", write_file(self.root, "link/note.txt", "test"))
        self.assertFalse((self.root.parent / "note.txt").exists())

    def test_non_python_files_and_missing_files(self):
        write_file(self.root, "note.txt", "test")
        self.assertIn("not a Python file", run_python_file(self.root, "note.txt"))
        self.assertIn("Error:", get_file_content(self.root, "missing.txt"))
        self.assertIn("Error:", write_file(self.root, ".", "test"))

    def test_script_uses_workspace_and_arguments(self):
        write_file(self.root, "example.txt", "hello")
        write_file(
            self.root,
            "demo.py",
            "import sys\nfrom pathlib import Path\n"
            "print(Path('example.txt').read_text(), sys.argv[1])",
        )
        self.assertEqual(run_python_file(self.root, "demo.py", ["world"]), "STDOUT:\nhello world")

    def test_timeout_is_reported_without_waiting(self):
        write_file(self.root, "demo.py", "pass")
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("python", 30)) as run:
            result = run_python_file(self.root, "demo.py")
        self.assertEqual(run.call_args.kwargs["timeout"], 30)
        self.assertIn("timed out", result)
