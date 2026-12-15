from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "room-schema-recovery.yml"


class RoomSchemaRecoveryContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_v4_to_v8_source_anchors_are_exact_and_pinned(self):
        pins = {
            4: "89a0cb9852696777a13d724112eb827cb2662bcd",
            5: "42afa59bf1d296c542bf2f7b720d2fcf45320861",
            6: "d691f9dd94739bd0e6657ff3ee561ba547265a5c",
            7: "7f913791488167ee98ef9b6bc236d3e96eaae05f",
            8: "a651ca7efaceba8ee81f3a65a9ab39b2c95e577e",
        }
        for version, sha in pins.items():
            with self.subTest(version=version):
                self.assertIn(f"- version: {version}\n            source_sha: {sha}", self.workflow)

    def test_expected_entity_sets_include_v7_and_v8_tables(self):
        self.assertIn('7: {"ledger_accounts"', self.workflow)
        self.assertIn('"recurring_obligations", "obligation_occurrences", "obligation_payments"', self.workflow)
        self.assertIn('8: {"ledger_accounts"', self.workflow)
        self.assertIn('"obligation_payments", "app_preferences"', self.workflow)

    def test_schema_generation_remains_read_only_and_short_lived(self):
        self.assertIn("permissions: {}", self.workflow)
        self.assertIn("secrets.PRIVATE_REPO_READ_TOKEN", self.workflow)
        self.assertNotIn("PFLITE_PRIVATE_REPO_WRITE_TOKEN", self.workflow)
        self.assertIn("retention-days: 1", self.workflow)
        self.assertIn('rm -rf "$GITHUB_WORKSPACE/private-source"', self.workflow)


if __name__ == "__main__":
    unittest.main()
