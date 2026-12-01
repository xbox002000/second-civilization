#!/usr/bin/env python3
"""Read-only repository doc/sync hygiene checker (Wave 0 OPT-04).

Zero writes. Checks:
  1. tools/preflight_gate.py docstring matches GATE_VERSION constant (when defined).
  2. docs/production/smoke-reports/ contains all 6 canonical smoke reports.
  3. git status contains no banned binary extensions or files > 500 KB.
  4. docs/ASSETS_MANIFEST.yaml and all bible/**/*.yaml files are valid YAML.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

import yaml

MAX_FILE_BYTES = 512_000
BANNED_EXTS = {
    ".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov",
    ".wav", ".mp3", ".safetensors", ".ckpt", ".pt",
}
REQUIRED_SMOKE_REPORTS = (
    "SM-BLOCK-1-REPORT.md",
    "SM-LIP-1-REPORT.md",
    "SM-CARD-1-REPORT.md",
    "SM-SCENE-1-REPORT.md",
    "SM-CAM-1-REPORT.md",
    "SM-H3-PI-REPORT.md",
)


def check_preflight_version_text(text: str) -> Tuple[bool, str]:
    m_const = re.search(r'^GATE_VERSION\s*=\s*["\']([^"\']+)["\']', text, re.MULTILINE)
    if not m_const:
        return True, "GATE_VERSION constant not defined (pre-PR #24 baseline)"
    const_ver = m_const.group(1)
    m_doc = re.search(r'^\s*(?:#![^\n]*\n)?\s*"""(.*?)"""', text, re.DOTALL)
    if not m_doc:
        return False, f"GATE_VERSION={const_ver} set, but top docstring missing"
    if const_ver in m_doc.group(1):
        return True, f"docstring matches GATE_VERSION={const_ver}"
    return False, f"docstring mismatch: expected {const_ver} in module docstring"


def check_smoke_reports(repo_root: Path) -> Tuple[bool, str]:
    report_dir = repo_root / "docs" / "production" / "smoke-reports"
    missing = [
        name for name in REQUIRED_SMOKE_REPORTS
        if not (report_dir / name).is_file() or (report_dir / name).stat().st_size == 0
    ]
    if missing:
        return False, f"missing/empty smoke reports ({len(REQUIRED_SMOKE_REPORTS) - len(missing)}/6): {', '.join(missing)}"
    return True, "6/6 canonical smoke reports present and non-empty"


def evaluate_status_entries(entries: List[Tuple[str, int]]) -> Tuple[bool, str]:
    violations: List[str] = []
    for rel_path, size_bytes in entries:
        ext = Path(rel_path).suffix.lower()
        if ext in BANNED_EXTS:
            violations.append(f"banned binary {rel_path}")
        if size_bytes > MAX_FILE_BYTES:
            violations.append(f"oversized ({size_bytes} B > {MAX_FILE_BYTES} B) {rel_path}")
    if violations:
        return False, "; ".join(violations)
    return True, f"clean ({len(entries)} changed/untracked path(s) checked)"


def check_git_hygiene(repo_root: Path) -> Tuple[bool, str]:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), "status", "--porcelain", "-uall"],
        capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        return False, f"git status failed: {proc.stderr.strip()}"
    entries: List[Tuple[str, int]] = []
    for line in proc.stdout.splitlines():
        if len(line) < 4:
            continue
        status_code, path_part = line[:2], line[3:]
        if "D" in status_code:
            continue
        rel = path_part.split(" -> ")[-1].strip('"')
        full = repo_root / rel
        if full.is_file():
            entries.append((rel, full.stat().st_size))
    return evaluate_status_entries(entries)


def check_yaml_content(label: str, text: str) -> Tuple[bool, str]:
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return False, f"{label}: YAML parse error ({exc})"
    if data is None:
        return False, f"{label}: empty YAML document"
    return True, f"{label}: valid"


def check_yaml_files(repo_root: Path) -> Tuple[bool, str]:
    targets = [repo_root / "docs" / "ASSETS_MANIFEST.yaml"]
    bible_dir = repo_root / "bible"
    if bible_dir.is_dir():
        targets.extend(sorted(p for p in bible_dir.rglob("*") if p.suffix.lower() in {".yaml", ".yml"}))
    failures: List[str] = []
    for path in targets:
        rel = str(path.relative_to(repo_root))
        if not path.is_file():
            failures.append(f"{rel}: missing")
            continue
        ok, msg = check_yaml_content(rel, path.read_text(encoding="utf-8"))
        if not ok:
            failures.append(msg)
    if failures:
        return False, "; ".join(failures)
    return True, f"{len(targets)} YAML file(s) valid (ASSETS_MANIFEST + bible/)"


def run_selftest() -> int:
    cases = [
        ("T1_version_match", check_preflight_version_text('#!/usr/bin/env python3\n"""\nGATE_VERSION 2.4.1+v3.9.4\n"""\nGATE_VERSION = "2.4.1+v3.9.4"\n')[0] is True),
        ("T2_version_mismatch", check_preflight_version_text('"""GATE_VERSION 2.4.1+v3.9.3"""\nGATE_VERSION = "2.4.1+v3.9.4"\n')[0] is False),
        ("T3_version_pre_v3", check_preflight_version_text('"""Workflow V2.4"""\nX = 1\n')[0] is True),
        ("T4_hygiene_clean", evaluate_status_entries([("docs/a.md", 1200)])[0] is True),
        ("T5_hygiene_binary", evaluate_status_entries([("docs/img.png", 100)])[0] is False),
        ("T6_hygiene_oversized", evaluate_status_entries([("docs/big.md", 600_000)])[0] is False),
        ("T7_yaml_valid", check_yaml_content("ok.yaml", "version: 3\nitems:\n  - a\n")[0] is True),
        ("T8_yaml_invalid", check_yaml_content("bad.yaml", "a: [1, 2\n")[0] is False),
        ("T9_version_multi_docstring", check_preflight_version_text('#!/usr/bin/env python3\n"""\nGATE_VERSION 2.4.1+v3.9.8\n"""\nGATE_VERSION = "2.4.1+v3.9.8"\ndef f():\n    """later docstring"""\n    pass\n')[0] is True),
    ]
    failed = [name for name, passed in cases if not passed]
    for name, passed in cases:
        print(f"  [{'OK' if passed else 'FAIL'}] {name}")
    print(f"=== doc_sync_check SELFTEST: {len(cases) - len(failed)}/{len(cases)} PASS ===")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only repo doc/sync hygiene checker (0 writes).")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent, help="Repo root path")
    parser.add_argument("--selftest", action="store_true", help="Run in-memory self-tests (0 writes)")
    args = parser.parse_args()
    if args.selftest:
        return run_selftest()
    repo = args.repo.resolve()
    pf_path = repo / "tools" / "preflight_gate.py"
    pf_res = check_preflight_version_text(pf_path.read_text(encoding="utf-8")) if pf_path.is_file() else (False, "tools/preflight_gate.py missing")
    checks = [
        ("1. preflight_version", pf_res),
        ("2. smoke_reports", check_smoke_reports(repo)),
        ("3. git_hygiene", check_git_hygiene(repo)),
        ("4. yaml_syntax", check_yaml_files(repo)),
    ]
    failures = 0
    for name, (ok, detail) in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
        if not ok:
            failures += 1
    print(f"=== doc_sync_check SUMMARY: {len(checks) - failures}/{len(checks)} PASS ===")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
