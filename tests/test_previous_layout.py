"""Existing sectioned-v1 packages still work in place through both public CLIs."""
import tempfile
import unittest
from pathlib import Path

from package_fixture import complete_compact_package, run


class PreviousLayoutCLI(unittest.TestCase):
    def test_existing_package_keeps_its_names_on_review_and_reclassification(self):
        names = {
            'user-scenarios.md': 'feature-charter.md',
            'requirements-and-risks.md': 'requirements.md',
            'system-boundaries.md': 'system-context.md',
            'solution-architecture.md': 'target-architecture.md',
            'rollout-and-acceptance.md': 'delivery-plan.md',
            'council-findings.md': 'council-review.md',
        }
        with tempfile.TemporaryDirectory() as root:
            package = Path(root) / 'package'
            complete_compact_package(package)
            for path in list(package.rglob('*.md')):
                body = path.read_text().replace('sectioned-v2', 'sectioned-v1')
                for current, previous in names.items():
                    body = body.replace(current, previous)
                path.write_text(body)
                if path.name in names:
                    path.rename(path.with_name(names[path.name]))
            (package / 'implementation-plan.md').write_text("""---
architecture_revision: r1
artifact_language: en
code_revision: fixture
task_source: tasknotes
---
# Work items
<!-- AC:IMPLEMENTATION_TASKS -->

| Task |
|---|
| [TASK-001](obsidian://open?vault=Product&file=Tasks%2FExport.md) |
""")
            result = run('record_classification.py', package)
            self.assertEqual(result.returncode, 0, result.stderr)
            before = {p.relative_to(package): p.read_bytes() for p in package.rglob('*.md')}
            result = run('validate_package.py', package, '--level', 'L2', '--context', 'greenfield',
                         '--language', 'en', '--implementation-plan', '--allow-missing-render')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('[WARN] TaskNotes', result.stdout)
            self.assertEqual(before, {p.relative_to(package): p.read_bytes() for p in package.rglob('*.md')})

            (package / 'target-architecture.md').rename(package / 'solution-architecture.md')
            result = run('validate_package.py', package, '--level', 'L2', '--context', 'greenfield',
                         '--language', 'en', '--template-mode')
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn('Отсутствует обязательный артефакт: target-architecture.md', result.stdout)
