"""Verify that each declared scenario has its own target sequence in the package."""
import tempfile
import unittest
from pathlib import Path

from package_fixture import complete_compact_package, run, set_meta


class ScenarioFlowCLI(unittest.TestCase):
    def test_scenario_coverage(self):
        for level in ("L1", "L2", "L3"):
            with self.subTest(level=level), tempfile.TemporaryDirectory() as temp:
                package = Path(temp) / "package"
                complete_compact_package(package, level=level)
                set_meta(package / "README.md", scenario_diagrams="per-scenario")
                charter = package / "user-scenarios.md"
                charter.write_text(charter.read_text() + "\n## Scenario SCN-002: Cancel export\n")
                stamp = run("record_classification.py", package)
                self.assertEqual(stamp.returncode, 0, stamp.stderr)
                target = package / "solution-architecture.md"
                first = target.read_text().replace("ac_id: key-flow", "ac_id: scn-001-flow")
                second = first[first.index("```mermaid\n%% ac_id: scn-001-flow"):]
                second = second.replace("scn-001-flow", "scn-002-flow").replace(
                    "User->>Writer: Export", "User->>Writer: Cancel export\nWriter-->>User: Cancelled")
                cases = [
                    (first + second, None),
                    (first, "отсутствует обязательная схема scn-002-flow"),
                    (first + second + second, "повторный ac_id scn-002-flow"),
                    (first + second.replace("scn-002-flow", "scn-003-flow"), "нет сценария в уставе"),
                    (first + second.replace("sequenceDiagram", "flowchart LR"), "требует sequenceDiagram"),
                    (first + second.replace("ac_state: target", "ac_state: current"), "ac_state: target"),
                    (first.replace("User->>Writer: Export", "") + second, "нет сообщения"),
                    (first.replace("User->>Writer: Export", "participant U as User\n%% U->>Writer: hidden\n"
                                   "Note over U: U->>Writer: example") + second, "нет сообщения"),
                    (first.replace("User->>Writer: Export", "User--)+Writer: Export") + second, None),
                ]
                for body, diagnostic in cases:
                    with self.subTest(diagnostic=diagnostic):
                        target.write_text(body)
                        result = run("validate_package.py", package, "--level", level, "--context",
                                     "greenfield", "--language", "en")
                        if diagnostic:
                            self.assertEqual(result.returncode, 1, result.stdout)
                            self.assertIn(diagnostic, result.stdout)
                        else:
                            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
