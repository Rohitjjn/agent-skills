#!/usr/bin/env python3
"""Run everything: static lint, then every functional test.

    python tests/run_all.py                 # lint + tests that need only what is installed
    RUN_SLOW=1 python tests/run_all.py      # also builds a real React artifact (needs node, npm, network)
    MCP_PYTHON_V1=/path/to/py MCP_PYTHON_V2=/path/to/py python tests/run_all.py   # also test mcp-builder on both SDK lines

Tests that need a missing tool (LibreOffice, Chromium, npm, ...) are skipped and reported as skipped, not passed.
Exit code is non-zero when the lint finds an error or any test fails.
"""
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def main() -> int:
    print("== static lint ==")
    lint = subprocess.run([sys.executable, str(HERE / "skill_lint.py"), str(ROOT)])
    print("\n== functional tests ==")
    sys.path.insert(0, str(HERE))
    suite = unittest.defaultTestLoader.discover(str(HERE), pattern="test_*.py", top_level_dir=str(HERE))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    print(f"\nlint exit {lint.returncode}; tests run {result.testsRun}, failures {len(result.failures)}, errors {len(result.errors)}, skipped {len(result.skipped)}")
    for test, why in result.skipped:
        print(f"  skipped: {test.id().split('.', 1)[-1]}: {why}")
    return 1 if lint.returncode or not result.wasSuccessful() else 0


if __name__ == "__main__":
    sys.exit(main())
