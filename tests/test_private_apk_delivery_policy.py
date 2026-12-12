import unittest
from pathlib import Path


class PrivateApkDeliveryPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = (Path(__file__).resolve().parents[1] / ".github/workflows/pflite-verification.yml").read_text(encoding="utf-8")

    def test_delivery_uses_a_separate_explicit_secret(self):
        self.assertIn("PFLITE_PRIVATE_REPO_WRITE_TOKEN", self.workflow)
        self.assertIn("steps.delivery_token.outputs.enabled == 'true'", self.workflow)
        self.assertIn("PRIVATE_DELIVERY_TOKEN", self.workflow)

    def test_delivery_is_gated_on_complete_success(self):
        self.assertIn("if: success() && steps.delivery_token.outputs.enabled == 'true'", self.workflow)
        self.assertIn("summarize_android_test_reports.py", self.workflow)

    def test_destination_is_the_private_delivery_branch(self):
        self.assertIn("zigzag4you/personal-finance-android", self.workflow)
        self.assertIn("delivery/pflite-internal-apk", self.workflow)
        self.assertIn("releases/internal", self.workflow)

    def test_integrity_and_size_limits_are_recorded(self):
        self.assertIn("sha256sum", self.workflow)
        self.assertIn("apk_sha256", self.workflow)
        self.assertIn("94371840", self.workflow)


    def test_linux_emulator_requires_kvm_access(self):
        self.assertIn("Enable KVM access for Android emulator", self.workflow)
        self.assertIn("test -r /dev/kvm", self.workflow)
        self.assertIn("test -w /dev/kvm", self.workflow)
        self.assertIn("disable-linux-hw-accel: false", self.workflow)

    def test_unsupported_tcg_fallback_is_not_enabled(self):
        self.assertNotIn("ANDROID_I_WANT_MY_TCG", self.workflow)

    def test_public_ci_never_uploads_apk_artifacts(self):
        self.assertNotIn("actions/upload-artifact", self.workflow)
        self.assertIn("permissions:\n  contents: read", self.workflow)


if __name__ == "__main__":
    unittest.main()
