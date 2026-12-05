"""Role lists survive the formatting performed by the Obsidian editor."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from package_fixture import complete_compact_package, run


class YamlRolesCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.package = Path(temp.name) / "package"
        complete_compact_package(self.package)
        self.charter = self.package / "user-scenarios.md"
        self.review = self.package / "evidence/council-findings.md"

    def validate(self):
        return run("validate_package.py", self.package, "--level", "L2", "--context",
                   "greenfield", "--language", "en", "--validation-candidate")

    def test_editor_reformats_roles_without_invalidating_classification(self):
        for path in (self.charter, self.review):
            body = path.read_text()
            match = re.search(r"^selected_roles: (.+)$", body, re.M)
            roles = json.loads(match[1])
            block = "selected_roles:" + "".join("\n  - " + role for role in reversed(roles))
            path.write_text(body.replace(match[0], block))
        result = self.validate()
        self.assertEqual(0, result.returncode, result.stdout)
        before = self.charter.read_bytes()
        stamp = run("record_classification.py", self.package)
        self.assertEqual(0, stamp.returncode, stamp.stderr)
        self.assertEqual(before, self.charter.read_bytes())
        self.charter.write_text(self.charter.read_text().replace("  - arbiter\n", ""))
        self.assertNotEqual(0, self.validate().returncode)
        stamp = run("record_classification.py", self.package)
        self.assertEqual(0, stamp.returncode, stamp.stderr)
        self.assertNotIn("\n  - ", self.charter.read_text().split("---\n", 2)[1])
        result = self.validate()
        self.assertEqual(0, result.returncode, result.stdout)

    def test_conditional_run_blocks_candidate_without_instructing_to_record_pass(self):
        body = self.review.read_text()
        body, changes = re.subn(r"(^\| RUN-001 [^\n]*?\| )PASS( \|)", r"\g<1>CONDITIONAL_PASS\2",
                                body, count=1, flags=re.M)
        self.assertEqual(1, changes)
        self.review.write_text(body)
        result = self.validate()
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("[ERROR][GATE] Role Runs RUN-001", result.stdout)
        self.assertIn("structure=0, open_gates=1", result.stdout)
        self.assertNotIn("зафиксируй PASS", result.stdout)
