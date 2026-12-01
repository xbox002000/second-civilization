# Repo Sync Pre-Push Checklist (v2)

> Grounded in `sync_batch1.sh`, `sync_batch2.sh`, `ASSET_PROD_REPORT.md` §4.3 (`857e719`), `SYS01_DIRECTION_PATCH_REPORT.md` §1 (`1bd6712`), and Wave 0 OPT-03/OPT-04 standardization (2026-12-01).
> Canonical local clone: `~/repos/second-civilization`
> Canonical remote: `git@github-sc:xbox002000/second-civilization.git`

Verify every item inside `~/repos/second-civilization` using **one command per step** (no command chaining, no inline env prefixes) before running the consolidated topic-batch `git push`:

- [ ] **1. Remote & base branch verified**:
  - `git remote -v` confirms `git@github-sc:xbox002000/second-civilization.git`.
  - `git fetch origin` completed and branch is cut from the instructed base (`origin/main` or active `agy/*` target), NOT stale local state.
- [ ] **2. Active `agy/*` branch confirmed**:
  - `git branch --show-current` matches `agy/<topic>-YYYYMMDD` and is **NOT `main`**.
- [ ] **3. Canonical v2 path mapping**:
  - Every added/updated file follows `vm_to_repo_path_map.yaml` (v2, including `docs/production/*` and `scripts/*`), with no accidental hyphen/underscore duplicates.
- [ ] **4. Read-only doc sync & hygiene check PASS**:
  - `python3 tools/doc_sync_check.py` exits `0` (`preflight_gate.py` docstring/version aligned, 6/6 smoke reports present, zero banned binaries or `> 500 KB` files, valid YAML in `docs/ASSETS_MANIFEST.yaml` and `bible/`).
- [ ] **5. In-clone gate selftests PASS**:
  - `python3 tools/preflight_gate.py --selftest` → PASS (`64/64` on v2.4 main or `103/103`（PR #24 已合併定版）, exit `0`).
  - `python3 tools/diff_sheet_gen.py --selftest` → `15/15 PASS` (exit `0`).
- [ ] **6. Diff sanity review & topic-batch completeness**:
  - `git status --short` and `git diff --stat` contain ONLY in-scope changes with zero unintended deletions, zero `secrets/`, and zero LOCKED script/Canon violations.
  - All files for the current task order are verified locally and bundled for **one consolidated push** (主題批次推送紀律).
- [ ] **7. Push ONLY the `agy/*` branch**:
  - `git push -u origin agy/<topic>-YYYYMMDD` (`main` untouched; do not open PR; do not delete any remote branch).
- [ ] **8. Provenance logged**:
  - Recorded branch name, base commit SHA, new commit SHA (`git rev-parse HEAD`), `doc_sync_check.py` / selftest results, and open items in the task delivery report.
