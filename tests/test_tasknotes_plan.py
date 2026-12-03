"""Exercise the TaskNotes reference-only plan through the package CLI."""
import tempfile
import unittest
from pathlib import Path

from package_fixture import complete_compact_package, run


class TaskNotesPlanCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.package = Path(temp.name) / "package"
        complete_compact_package(self.package)

    def validate(self, rows):
        plan = self.package / "work-breakdown.md"
        plan.write_text("""---
architecture_revision: r1
artifact_language: en
code_revision: fixture-snapshot
task_source: tasknotes
---
# Implementation
<!-- AC:IMPLEMENTATION_TASKS -->
| Task |
|---|
""" + rows)
        return run("validate_package.py", self.package, "--level", "L2", "--context",
                   "greenfield", "--language", "en", "--allow-missing-render",
                   "--implementation-plan")

    def test_external_index_needs_no_local_cards_and_reports_verification_limit(self):
        result = self.validate("| [TASK-001](obsidian://open?vault=Product&file=Tasks%2FExport.md) |\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[WARN] TaskNotes", result.stdout)
        self.assertIn("проверки через проектное подключение tasknotes", result.stdout)

    def test_invalid_and_duplicate_references_are_rejected(self):
        first = "| [TASK-001](obsidian://open?vault=Product&file=Tasks%2FExport.md) |\n"
        for row, error in (
            (first, "повторный ID"),
            ("| [TASK-002](obsidian://open?file=Tasks/Export&vault=Product) |", "повторный ID"),
            ("| [TASK-002](obsidian://open?vault=Other&file=Import.md) |", "разным vault"),
            ("| [TASK-002](obsidian://open?vault=Product) |", "vault и file"),
            ("| [TASK-002](implementation/Import.md) |", "vault и file"),
            ("| [TASK-002](obsidian://open?vault=Product&file=Import.md) | READY |", "только ссылку"),
        ):
            with self.subTest(row=row):
                result = self.validate(first + row)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(error, result.stdout)
