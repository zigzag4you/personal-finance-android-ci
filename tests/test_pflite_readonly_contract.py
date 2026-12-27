from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "pflite-readonly-verification.yml"


class PfliteReadonlyWorkflowContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_profile_currency_backup_candidate_is_allowlisted(self):
        self.assertIn("work/pflite-profile-currency-backup-hardening", self.workflow)

    def test_each_allowlisted_branch_has_its_own_expected_test_inventory(self):
        expected = {
            "feature/pflite-iso4217-currency": (792, 80),
            "product/pflite-experience-redesign": (825, 129),
            "fix/pflite-obligations-activity-integration": (825, 130),
            "fix/pflite-dashboard-preferences-atomic": (780, 90),
            "feature/pflite-multi-currency-opening-balances": (780, 90),
            "work/pflite-iso4217-integration": (792, 80),
            "work/pflite-profile-currency-backup-hardening": (801, 80),
        }
        for branch, (jvm, android) in expected.items():
            match = re.search(
                rf"(?m)^\s*{re.escape(branch)}\)\s*\n\s*expected_jvm=(\d+)\s*\n\s*expected_android=(\d+)\s*\n",
                self.workflow,
            )
            self.assertIsNotNone(match, f"Missing explicit inventory block for {branch}")
            self.assertEqual((jvm, android), tuple(map(int, match.groups())), branch)
        self.assertIn('EXPECTED_JVM_CASES: ${{ steps.source.outputs.expected_jvm }}', self.workflow)
        self.assertIn('EXPECTED_ANDROID_CASES: ${{ steps.source.outputs.expected_android }}', self.workflow)
        self.assertIn('expected = int(os.environ["EXPECTED_JVM_CASES"])', self.workflow)
        self.assertIn('expected = int(os.environ["EXPECTED_ANDROID_CASES"])', self.workflow)

    def test_workflow_remains_read_only_and_has_no_delivery_or_upload(self):
        self.assertIn("permissions:\n  contents: read", self.workflow)
        self.assertIn("secrets.PRIVATE_REPO_READ_TOKEN", self.workflow)
        self.assertNotIn("PFLITE_PRIVATE_REPO_WRITE_TOKEN", self.workflow)
        self.assertNotIn("actions/upload-artifact", self.workflow)
        self.assertNotIn("upload-artifact", self.workflow)
        self.assertNotIn("git push", self.workflow)
        self.assertGreaterEqual(self.workflow.count("persist-credentials: false"), 2)
        self.assertIn('rm -rf "$GITHUB_WORKSPACE/private-source"', self.workflow)

    def test_android_verification_uses_ubuntu_with_linux_kvm_not_macos(self):
        self.assertIn("runs-on: ubuntu-24.04", self.workflow)
        self.assertIn("Grant ephemeral runner access to Linux KVM device", self.workflow)
        self.assertIn("sudo chmod 666 /dev/kvm", self.workflow)
        self.assertIn("Verify Linux KVM acceleration", self.workflow)
        self.assertIn("/dev/kvm", self.workflow)
        self.assertLess(
            self.workflow.index("Grant ephemeral runner access to Linux KVM device"),
            self.workflow.index("Verify Linux KVM acceleration"),
        )
        self.assertIn("-gpu swiftshader_indirect", self.workflow)
        self.assertNotIn("macos-", self.workflow)
        self.assertNotIn("kern.hv_support", self.workflow)

    def test_android_10_obligation_regression_suite_is_pinned_and_report_gated(self):
        self.assertIn("Run targeted obligation editor tests on Android 10 API 29", self.workflow)
        self.assertIn("api-level: 29", self.workflow)
        self.assertIn("target: default", self.workflow)
        self.assertIn("arch: x86_64", self.workflow)
        self.assertIn("PfliteObligationsScreenUiTest", self.workflow)
        self.assertIn("MainActivityObligationsIntegrationTest", self.workflow)
        self.assertIn("Require all nine obligation Activity and editor tests on Android 10", self.workflow)
        self.assertIn("total != 9 or failed or skipped", self.workflow)
        self.assertIn("ANDROID10_FAILURE", self.workflow)
        self.assertIn("FATAL EXCEPTION", self.workflow)
        self.assertIn("PFLITE_ACTIVITY_READINESS:V", self.workflow)
        self.assertIn("PFLITE_ACTIVITY_READINESS", self.workflow)
        self.assertIn('rm -f "$RUNNER_TEMP/pflite-readonly-logcat.txt" "$RUNNER_TEMP/pflite-api29-logcat.txt"', self.workflow)

    def test_new_exact_source_run_supersedes_stale_queued_runs(self):
        self.assertIn("cancel-in-progress: true", self.workflow)

    def test_source_pin_is_validated_and_no_fallback_is_defined(self):
        self.assertIn('source_sha="${source_line#"$prefix"}"', self.workflow)
        self.assertIn('if [ "${#source_sha}" -ne 40 ]', self.workflow)
        self.assertIn('ref: ${{ steps.source.outputs.branch }}', self.workflow)
        self.assertIn('EXPECTED_SOURCE_SHA: ${{ steps.source.outputs.sha }}', self.workflow)
        self.assertIn('actual_sha="$(git rev-parse HEAD)"', self.workflow)
        self.assertIn('ref: ${{ steps.source.outputs.branch }}', self.workflow)
        self.assertIn('EXPECTED_SOURCE_SHA: ${{ steps.source.outputs.sha }}', self.workflow)
        self.assertNotIn("default_branch", self.workflow)
        self.assertNotIn("fallback", self.workflow.lower())


if __name__ == "__main__":
    unittest.main()
