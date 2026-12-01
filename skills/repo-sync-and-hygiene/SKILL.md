# Skill: `repo-sync-and-hygiene`

> **Status**: `distilled-from-run` (v2 — 2026-12-01 Wave 0 OPT-03 規範化)  
> **Pipeline Coverage**: Inventory #12 — Repo Sync (`~/drama-line/` → `~/repos/second-civilization` on `agy/*`)  
> **Companion Files**: [vm_to_repo_path_map.yaml](vm_to_repo_path_map.yaml), [sync_checklist.md](sync_checklist.md)

---

## 1. Purpose & Trigger

**Purpose**: Synchronize approved documentation, specs, production records, scripts, anchor/camera/voice YAML bibles, registries, Python gate tools, and skills from the production VM (`~/drama-line/`) into the GitHub-controlled `second-civilization` repository (`~/repos/second-civilization`) with deterministic path normalization, zero binary leakage, in-clone selftest proof, topic-batch push discipline, and absolute `main` branch protection.

**Trigger**: Invoke at the end of any completed spec amendment, tool patch, asset-registry lock, smoke-test report, or skill build that needs to be synced to GitHub `xbox002000/second-civilization`.

---

## 2. Inputs

| Input | Required | Description / Grounding |
| :--- | :---: | :--- |
| **Changed VM File List** | Yes | Exact paths under `~/drama-line/` or repo working tree (text/YAML/JSON/Python/Markdown only). |
| **Base Branch** | Yes | `origin/main` (default when starting a new wave/topic) or a specified active `agy/*` branch when appending a targeted patch. |
| **New Branch Name** | Yes | Must match `agy/<topic>-YYYYMMDD` (e.g., `agy/wave0-sync-20261201`, `agy/preflight-v3-20261201`). Never `main`. |
| **Canonical Remote & SSH Host** | Yes | `git@github-sc:xbox002000/second-civilization.git` (SSH alias `github-sc` configured in `~/.ssh/config` pointing to `~/.ssh/github-second-civilization`; never pass per-command environment variable prefixes). |
| **Canonical Local Clone** | Yes | `~/repos/second-civilization` (retired legacy clone alias; all syncs converge on this single working copy). |
| **Path Map (v2)** | Yes | [vm_to_repo_path_map.yaml](vm_to_repo_path_map.yaml) (covers core docs, `docs/production/*`, `scripts/*`, `bible/*`, `tools/*`, `docs/memos/*`, and `skills/*`). |
| **Task Report Path** | Yes | Target delivery report (e.g., `docs/production/<TOPIC>_DELIVERY_YYYYMMDD.md`) where branch name, base SHA, new commit SHA, and verification results will be recorded. |

---

## 3. Command Discipline & Topic-Batch Push Rules

### 3.1 Single-Command Execution Rule
Every terminal command during repo sync **MUST** be executed as a single, standalone command:
- **Never** chain multiple commands with logical/sequential operators (one command per invocation).
- **Never** prepend inline environment variables before `git` commands; rely on `origin` configured as `git@github-sc:xbox002000/second-civilization.git` and `~/.ssh/config`.

### 3.2 主題批次推送紀律（Topic-Batch Push Discipline）
- **同一任務書內多檔於本機驗證後集中一次推送**：Within a single task order / topic branch (`agy/<topic>-YYYYMMDD`), accumulate all in-scope edits, run all local verification gates (`preflight_gate.py --selftest`, `diff_sheet_gen.py --selftest`, `doc_sync_check.py`) inside `~/repos/second-civilization`, verify `git status` and `git diff --stat`, commit cleanly, and perform **one consolidated `git push`** for the topic branch.
- Avoid micro-pushes per single file or unverified intermediate commits.
- Never open PRs, never merge into `main`, and never delete remote branches without explicit Creator authorization.

---

## 4. Protocol (Step-by-Step Single Commands)

Run each step individually inside `~/repos/second-civilization`:

1. **Verify remote URL** (must be `git@github-sc:xbox002000/second-civilization.git`):
   ```bash
   git remote -v
   ```
   If cloning fresh on a clean machine:
   ```bash
   git clone git@github-sc:xbox002000/second-civilization.git ~/repos/second-civilization
   ```
2. **Fetch latest remote state**:
   ```bash
   git fetch origin
   ```
3. **Create a NEW `agy/*` branch from the instructed base** (e.g., `origin/main`):
   ```bash
   git checkout -b agy/<topic>-YYYYMMDD origin/main
   ```
4. **Verify active branch starts with `agy/` and is NEVER `main`**:
   ```bash
   git branch --show-current
   ```
5. **Verify local git identity** (`user.name` = `agy (workhorse-90d)`, `user.email` = `agy@workhorse.local`):
   ```bash
   git config --list --local
   ```
6. **Copy / update deliverables using the canonical v2 path map** — Follow [vm_to_repo_path_map.yaml](vm_to_repo_path_map.yaml) (normalizing legacy hyphenated VM names where mapped, and placing v3 production docs under `docs/production/` and scripts under `scripts/`). Never copy `secrets/`, `*.log` (except explicitly approved gate logs), `*.out`, or working scratch files.
7. **Run in-clone verification gates** (each as a separate single command):
   ```bash
   python3 tools/doc_sync_check.py
   ```
   ```bash
   python3 tools/preflight_gate.py --selftest
   ```
   ```bash
   python3 tools/diff_sheet_gen.py --selftest
   ```
8. **Review status and diff before staging**:
   ```bash
   git status --short
   ```
   ```bash
   git diff --stat
   ```
9. **Stage intended files and commit cleanly**:
   ```bash
   git add <in-scope-files>
   ```
   ```bash
   git commit -m "<scope>: <concise summary>"
   ```
10. **Consolidated single push ONLY to the `agy/*` branch** (never push `main`, never force-push shared branches):
    ```bash
    git push -u origin agy/<topic>-YYYYMMDD
    ```
11. **Record provenance in the delivery report** — Log the branch name, base commit SHA, new commit SHA (`git rev-parse HEAD`), verification outputs, and open items in the task's delivery report.

---

## 5. Gates & Tools

| Gate / Tool | Command / Check | Pass Criterion | Source |
| :--- | :--- | :--- | :--- |
| **Branch Protection Gate** | `git branch --show-current` | Output matches `^agy/` and is never `main` | `sync_batch1.sh`, `ASSET_PROD_REPORT.md` §1 |
| **Remote URL Gate** | `git remote -v` | `git@github-sc:xbox002000/second-civilization.git` | Wave 0 OPT-03 (2026-12-01) |
| **Doc Sync & Hygiene Check** | `python3 tools/doc_sync_check.py` | `0 FAIL` (preflight version sync, 6/6 smoke reports, zero banned binaries or `> 500 KB` files, valid YAML in `ASSETS_MANIFEST.yaml` and `bible/`) | Wave 0 OPT-04 (2026-12-01) |
| **In-Clone Preflight Selftest** | `python3 tools/preflight_gate.py --selftest` | `64/64 PASS` (v2.4 main) or `103/103 PASS` (v3 定版，PR #24 已合併，GATE_VERSION 2.4.1+v3.9.8), exit `0` | `SYS01_DIRECTION_PATCH_REPORT.md` §3, `PREFLIGHT_V3_REPORT.md` |
| **In-Clone Diff-Sheet Selftest** | `python3 tools/diff_sheet_gen.py --selftest` | `15/15 PASS` (exit `0`) | `SYS01_DIRECTION_PATCH_REPORT.md` §3 |
| **Checklist Sign-off** | Complete [sync_checklist.md](sync_checklist.md) | All items checked before the single batch push | Proven syncs + Wave 0 OPT-03 |

---

## 6. Node Model Tiers

| Judgment Node | Preferred Model | Acceptable Substitute | Sign-Off Rule |
| :--- | :--- | :--- | :--- |
| **Mechanical file copy, path normalization, hygiene check, selftests, git commit & batch push to `agy/*`** | **Tier 2** (`Claude Sonnet 5.5` / `Gemini Pro Std`) driving deterministic single commands | **Flash / lightweight model** following [vm_to_repo_path_map.yaml](vm_to_repo_path_map.yaml) + [sync_checklist.md](sync_checklist.md) | Branch != `main`, `0` binaries, `doc_sync_check.py` + in-clone selftests PASS. |
| **Deciding whether a new memo/draft belongs in repo vs stays VM-only** | **Tier 2** (`Claude Sonnet 5.5` / `Gemini Pro Std`) | Cross-pool **Tier 1** (`Claude Opus 5.5` / `Gemini Pro High`) | Documented in the sync/delivery report; never commit `secrets/` or raw run logs. |
| **Merging `agy/*` PR into `main` or deleting old remote branches** | **Human Only (Creator)** | **None** | `agy` is permanently forbidden from pushing `main`, opening/merging PRs, or deleting remote branches without explicit authorization. |

- **Forbidden-Alone**: Any model pushing to `main`, skipping in-clone selftests, committing binary media/secrets, or deleting remote branches.

---

## 7. Evidence

This workflow is **proven across completed GitHub syncs on `workhorse-90d`**:

1. **Batch 1 (`sync_batch1.sh`, 2026-11-28)**: Branch `agy/production-system-sync-20261128`, commit `456b84c` — initial production system sync (`docs/STORYBOARD_SPEC_V2.md`, 20+ memos, `tools/`).
2. **Batch 2 (`sync_batch2.sh`, 2026-11-28)**: Branch `agy/production-system-sync-20261128`, commits `418a1fe` & `9fa587f` — `DEMO02_v2` records, `bible/anchors/FANLI.yaml`, `PROJECT_STATUS.md`, `ASSETS_MANIFEST.yaml`, `ADR-005..012`, `ROADMAP.md` updates.
3. **Asset Prod + SM-8 + Spec v2.4 (2026-11-28)**: Branch `agy/asset-prod-v24-sm8-20261128`, commit `857e719` — `19 files changed`, `0` binaries, in-clone `59/59` + `15/15` selftests PASS, `main` untouched.
4. **SYS-01 Direction Patch (2026-11-28)**: Branch `agy/sys01-manifestation-direction-20261128`, commit `1bd6712` — `7 files changed`, `0` binaries, in-clone `64/64` + `15/15` selftests PASS, `main` untouched.
5. **Wave 0 OPT-03/OPT-04 Standardization (2026-12-01)**: Converged local clone to `~/repos/second-civilization`, unified `git@github-sc:xbox002000/second-civilization.git`, upgraded path map to v2 (`docs/production/*`, `scripts/*`), added `tools/doc_sync_check.py`, and enforced single-command + topic-batch push discipline.

---

## 8. Failure Modes & Fallbacks

| Failure Mode | Observed Signal | Fallback & Recovery Action |
| :--- | :--- | :--- |
| **SSH Auth Failure on Fetch/Push** | `Permission denied (publickey)` or unknown host | Inspect `git remote -v` to confirm `git@github-sc:xbox002000/second-civilization.git`. If `~/.ssh/config` alias `github-sc` or deploy key permissions fail, stop and report — never prepend ad-hoc env overrides, modify SSH keys, or bypass auth. |
| **Path-Naming Drift (`-` vs `_`)** | Duplicate file created (e.g., `docs/STORYBOARD-SPEC-V2.md` alongside `docs/STORYBOARD_SPEC_V2.md`) | Look up exact destination in [vm_to_repo_path_map.yaml](vm_to_repo_path_map.yaml) and check `git status --short` for unexpected untracked duplicates before committing. |
| **Accidental Binary or Oversized File Staged** | `doc_sync_check.py` flags banned extension (`.jpg`/`.png`/`.mp4`/`.wav`/etc.) or `> 500 KB` file | Unstage and remove from `~/repos/second-civilization` working tree (never delete VM source); record asset metadata in `docs/ASSETS_MANIFEST.yaml` instead. |
| **In-Clone Selftest Fails While VM Passes** | `preflight_gate.py` or `diff_sheet_gen.py` fails inside `~/repos/second-civilization` | Missing companion file (e.g., updated `bible/anchors/SYS01.yaml` or `bible/camera/named_shots.yaml` not yet copied). Copy missing dependency and re-run selftests until 100% PASS before committing. |
| **Base Branch Staleness** | Branching off stale local `main` misses recent merged PRs | Always run `git fetch origin` first and inspect `git log -n 5 --oneline origin/main` before running `git checkout -b agy/<topic>-YYYYMMDD origin/main`. |
| **HTTP 429 Quota Interruption During Dispatch** | `RESOURCE_EXHAUSTED (code 429)` | Switch to fallback model tier per `quota-dispatch-and-recovery`. Inspect `git status` and `git log -n 2` inside `~/repos/second-civilization` before resuming so commits are never duplicated. |
