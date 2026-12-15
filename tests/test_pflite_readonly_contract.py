from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "pflite-readonly-verification.yml"


class PfliteReadonlyWorkflowContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_profile_currency_backup_candidate_is_allowlisted(self):
        self.assertIn("work/pflite-profile-currency-backup-hardening", self.workflow)

    def test_expected_test_inventories_match_backup_candidate(self):
        self.assertRegex(self.workflow, r"(?m)^\\s*expected = 801\\s*$")
        self.assertRegex(self.workflow, r"(?m)^\\s*expected = 80\\s*$")

    def test_workflow_remains_read_only_and_has_no_delivery_or_upload(self):
        self.assertIn("permissions:\\n  contents: read", self.workflow)
        self.assertIn("secrets.PRIVATE_REPO_READ_TOKEN", self.workflow)
        self.assertNotIn("PFLITE_PRIVATE_REPO_WRITE_TOKEN", self.workflow)
        self.assertNotIn("actions/upload-artifact", self.workflow)
        self.assertNotIn("upload-artifact", self.workflow)
        self.assertNotIn("git push", self.workflow)
        self.assertGreaterEqual(self.workflow.count("persist-credentials: false"), 2)
        self.assertIn('rm -rf "$GITHUB_WORKSPACE/private-source"', self.workflow)

    def test_source_pin_is_validated_and_no_fallback_is_defined(self):
        self.assertIn('source_sha="${source_line#"$prefix"}"', self.workflow)
        self.assertIn('if [ "${#source_sha}" -ne 40 ]', self.workflow)
        self.assertIn('ref: ${{ steps.source.outputs.sha }}', self.workflow)
        self.assertNotIn("default_branch", self.workflow)
        self.assertNotIn("fallback", self.workflow.lower())


if __name__ == "__main__":
    unittest.main()
