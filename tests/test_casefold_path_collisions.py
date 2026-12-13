from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_casefold_path_collisions import find_casefold_collisions


class CasefoldPathCollisionTests(unittest.TestCase):
    def test_detects_case_only_collision(self):
        collisions = find_casefold_collisions([
            "docs/quality/INCIDENTS.json",
            "docs/quality/incidents.json",
        ])
        self.assertEqual(
            [["docs/quality/INCIDENTS.json", "docs/quality/incidents.json"]],
            collisions,
        )

    def test_keeps_distinct_project_register_paths(self):
        collisions = find_casefold_collisions([
            "docs/quality/incidents.json",
            "docs/quality/PFLITE_INCIDENTS_LEGACY.json",
            "docs/quality/pflite/INCIDENTS.json",
        ])
        self.assertEqual([], collisions)

    def test_detects_unicode_normalization_and_case_collision(self):
        collisions = find_casefold_collisions([
            "docs/Caf\u00e9.json",
            "docs/Cafe\u0301.json",
        ])
        self.assertEqual(1, len(collisions))
        self.assertEqual(2, len(collisions[0]))

    def test_pflite_workflow_runs_guard_before_gradle_setup(self):
        workflow = (ROOT / ".github" / "workflows" / "pflite-verification.yml").read_text(encoding="utf-8")
        guard = workflow.find("- name: Reject case-insensitive source path collisions")
        jdk = workflow.find("- name: Set up JDK 17")
        self.assertGreaterEqual(guard, 0)
        self.assertGreater(jdk, guard)
        self.assertIn("check_casefold_path_collisions.py", workflow)


if __name__ == "__main__":
    unittest.main()
