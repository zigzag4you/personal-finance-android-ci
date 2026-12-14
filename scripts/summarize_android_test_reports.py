#!/usr/bin/env python3
"""Fail-closed summarizer for Android instrumentation JUnit XML reports."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def inspect_reports(report_root: Path, action_outcome: str):
    problems = []
    if action_outcome != "success":
        problems.append(f"Android instrumentation action outcome was {action_outcome!r}, not 'success'.")

    reports = sorted(report_root.rglob("*.xml")) if report_root.is_dir() else []
    if not reports:
        problems.append(f"No Android instrumentation JUnit XML reports found under {report_root}.")
        return {"total": 0, "failed": 0, "skipped": 0, "passed": 0, "reports": 0}, problems

    total = failed = skipped = 0
    for report in reports:
        try:
            root = ET.parse(report).getroot()
        except (OSError, ET.ParseError) as exc:
            problems.append(f"Malformed/unreadable report {report}: {exc}")
            continue

        for case in root.iter("testcase"):
            total += 1
            if case.find("skipped") is not None:
                skipped += 1
            issue = case.find("failure")
            if issue is None:
                issue = case.find("error")
            if issue is not None:
                failed += 1
                name = f"{case.attrib.get('classname', '')}.{case.attrib.get('name', '')}"
                message = " ".join((issue.attrib.get("message") or "").split())
                detail = " ".join((issue.text or "").split())
                # Keep assertion/stack context bounded; never dump full instrumentation reports.
                diagnostic = f"{message} | {detail}".strip(" |")[:1800]
                problems.append(f"ANDROID_FAILURE {name}: {diagnostic}")

    passed = total - failed - skipped
    summary = {"total": total, "failed": failed, "skipped": skipped, "passed": passed, "reports": len(reports)}
    if total == 0:
        problems.append("JUnit reports contained zero executed test cases.")
    if skipped == total and total > 0:
        problems.append("All instrumentation test cases were skipped.")
    elif skipped:
        problems.append(f"Instrumentation reports contain {skipped} skipped test case(s).")
    if failed:
        problems.append(f"Instrumentation reports contain {failed} failed/error test case(s).")
    return summary, problems


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 2:
        print("Usage: summarize_android_test_reports.py REPORT_ROOT ACTION_OUTCOME", file=sys.stderr)
        return 2
    summary, problems = inspect_reports(Path(argv[0]), argv[1])
    print("PFLITE_ANDROID_SUMMARY " + " ".join(f"{key}={value}" for key, value in summary.items()))
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
