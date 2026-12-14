import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from summarize_android_test_reports import inspect_reports


class AndroidReportGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_valid_executed_report_passes(self):
        self.write("TEST-pass.xml", '<testsuite><testcase classname="A" name="works"/></testsuite>')
        summary, problems = inspect_reports(self.root, "success")
        self.assertEqual(summary["total"], 1)
        self.assertEqual(summary["passed"], 1)
        self.assertEqual(problems, [])

    def test_missing_reports_fail(self):
        summary, problems = inspect_reports(self.root / "missing", "success")
        self.assertEqual(summary["total"], 0)
        self.assertTrue(any("No Android instrumentation" in p for p in problems))

    def test_malformed_report_fails(self):
        self.write("broken.xml", "<testsuite><testcase>")
        _, problems = inspect_reports(self.root, "success")
        self.assertTrue(any("Malformed/unreadable" in p for p in problems))

    def test_zero_test_report_fails(self):
        self.write("zero.xml", '<testsuite tests="0"/>')
        summary, problems = inspect_reports(self.root, "success")
        self.assertEqual(summary["total"], 0)
        self.assertTrue(any("zero executed" in p for p in problems))

    def test_all_skipped_report_fails(self):
        self.write("skipped.xml", '<testsuite><testcase name="skip"><skipped/></testcase></testsuite>')
        summary, problems = inspect_reports(self.root, "success")
        self.assertEqual(summary["skipped"], 1)
        self.assertTrue(any("All instrumentation" in p for p in problems))

    def test_failed_test_fails(self):
        self.write("failed.xml", '<testsuite><testcase classname="A" name="bad"><failure message="assertion"/></testcase></testsuite>')
        summary, problems = inspect_reports(self.root, "success")
        self.assertEqual(summary["failed"], 1)
        self.assertTrue(any("ANDROID_FAILURE" in p for p in problems))

    def test_failure_diagnostic_includes_bounded_stack_context(self):
        trace = "at androidx.compose.ui.test.SomeAssertion.check(SomeAssertion.kt:42)"
        xml = '<testsuite><testcase classname="A" name="bad"><failure message="not displayed">' + trace + '</failure></testcase></testsuite>'
        self.write("failed.xml", xml)
        _, problems = inspect_reports(self.root, "success")
        self.assertTrue(any(trace in p for p in problems))
        self.assertTrue(all(len(p) < 2000 for p in problems))

    def test_non_success_action_fails_even_with_green_xml(self):
        self.write("TEST-pass.xml", '<testsuite><testcase classname="A" name="works"/></testsuite>')
        _, problems = inspect_reports(self.root, "failure")
        self.assertTrue(any("action outcome" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
