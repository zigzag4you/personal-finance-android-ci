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
        self.assertIn("shasum -a 256", self.workflow)
        self.assertIn("apk_sha256", self.workflow)
        self.assertIn("94371840", self.workflow)


    def test_macos_emulator_uses_hypervisor_framework(self):
        self.assertIn("runs-on: macos-15-intel", self.workflow)
        self.assertIn("Verify macOS hardware virtualization support", self.workflow)
        self.assertIn("kern.hv_support", self.workflow)
        self.assertIn("arch: x86_64", self.workflow)
        self.assertNotIn("/dev/kvm", self.workflow)
        self.assertNotIn("disable-linux-hw-accel", self.workflow)

    def test_delivery_commands_are_portable_to_macos(self):
        self.assertIn("stat -f '%z'", self.workflow)
        self.assertIn("shasum -a 256", self.workflow)
        self.assertNotIn("stat -c", self.workflow)
        self.assertNotIn("sha256sum", self.workflow)
        self.assertNotIn("base64 -w0", self.workflow)

    def test_delivery_cleans_ephemeral_source_changes_before_branch_switch(self):
        delivery = self.workflow.split("Commit verified APK to private delivery branch", 1)[1].split(
            "Record exact-source verification summary", 1
        )[0]
        self.assertIn('git reset --hard "$SOURCE_SHA"', delivery)
        self.assertIn("git clean -fdx", delivery)
        self.assertLess(delivery.index('git reset --hard "$SOURCE_SHA"'), delivery.index("git checkout -B"))
        self.assertLess(delivery.index("git clean -fdx"), delivery.index("git checkout -B"))
        self.assertLess(delivery.index('cp "$apk" "$delivery_dir/PFLITE-debug-$SOURCE_SHA.apk"'),
                        delivery.index('git reset --hard "$SOURCE_SHA"'))

    def test_public_ci_never_uploads_apk_artifacts(self):
        self.assertNotIn("actions/upload-artifact", self.workflow)
        self.assertIn("permissions:\n  contents: read", self.workflow)


if __name__ == "__main__":
    unittest.main()
