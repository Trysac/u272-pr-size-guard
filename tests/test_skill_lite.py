"""Tests for the Agent Skill (lite) bundled in ``skill/pr-size-guard``."""

from __future__ import annotations

import filecmp
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "pr-size-guard"
SCRIPT = SKILL / "scripts" / "pr_size.py"
NUMSTAT = "500\t100\tsrc/big.py\n300\t0\tdocs/a.md\n900\t0\tpackage-lock.json\n-\t-\tlogo.png\n"


def run_script(*args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


def test_bundled_package_matches_the_source() -> None:
    for name in ("__init__.py", "__main__.py"):
        bundled = SKILL / "scripts" / "pr_size_guard" / name
        assert filecmp.cmp(bundled, ROOT / "src" / "pr_size_guard" / name, shallow=False), name


def test_script_reads_numstat_from_stdin() -> None:
    done = run_script("--numstat", "-", "--suggest", stdin=NUMSTAT)
    assert done.returncode == 0
    assert done.stdout.splitlines()[0] == "status: warn (900 lines counted, 900 ignored)"
    assert "slice 1: src (600 lines, oversized)" in done.stdout


def test_script_fails_above_threshold() -> None:
    done = run_script("--numstat", "-", "--warn", "100", "--fail", "200", stdin=NUMSTAT)
    assert done.returncode == 1


def test_script_reports_input_errors() -> None:
    assert run_script("--numstat", "-", stdin="not a numstat line\n").returncode == 2
    assert run_script().returncode == 2


def test_skill_frontmatter_name_matches_folder() -> None:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: pr-size-guard\n")
