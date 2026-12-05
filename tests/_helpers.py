"""Shared helpers for the test suite."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
FIXTURES = ROOT / "tests" / "fixtures"


def load_module(path: Path, name: str):
    """Import a script by path (scripts are not packages)."""
    sys.path.insert(0, str(path.parent))
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod  # dataclasses look the module up by name
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)


def run(args, cwd=None, timeout=180, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True, cwd=cwd, timeout=timeout, env=e)
    return r.returncode, (r.stdout + r.stderr)


def py(script: Path, *args, **kw):
    return run([sys.executable, script, *args], **kw)


def have(binary: str) -> bool:
    return shutil.which(binary) is not None


def can_import(module: str) -> bool:
    return importlib.util.find_spec(module) is not None


def have_chromium() -> bool:
    if not can_import("playwright"):
        return False
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            b = pw.chromium.launch()
            b.close()
        return True
    except Exception:
        return False


SLOW = os.environ.get("RUN_SLOW") == "1"
