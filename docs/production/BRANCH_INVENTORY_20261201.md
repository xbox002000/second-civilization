# 已合併舊分支清點表（BRANCH INVENTORY — 2026-12-01）

- **性質**：唯讀清點報告（Wave 0 OPT-03）。**本次未刪除任何遠端或本地分支**；實際清理須待 Creator 另行授權。
- **盤點基準**：`origin/main` @ `d7be06c`（PR #23 合併後；盤點時間 2026-12-01）。
- **後續狀態註記（2026-12-01 補記）**：本表為 `d7be06c` 基準之歷史快照。PR #24 其後經治理四輪複審定版並合併入 `main`（`f429c984`，自測 103/103）；表中涉及 `agy/preflight-v3-20261201` 的「PR #24 待合併」描述已過時，勿作現況讀。
- **遠端總覽**：`origin` 共 29 支非 `main` 分支（不含 `origin/main` 與 `origin/HEAD`）：
  - **組 A（已直系合併至 `main`，`git branch -r --merged main`）**：16 支（可列首波清理候選）。
  - **組 B（已透過 Squash PR／後續同步併入 `main`，內容已落地但非直系祖先）**：10 支（可列次波清理候選，清理前建議於 GitHub 再次核對 PR 狀態）。
  - **組 C（未合併／活躍／待裁示）**：3 支（**不得刪除**，除 `smoke-card-scene` 待 Wave 0 合併後再議）。

---

## 1. 組 A：已直系合併至 `main`（16 支｜首波清理候選，待 Creator 授權）

以下分支之 HEAD 均為 `main`（`d7be06c`）的直系祖先：

| 遠端分支 | Tip SHA | 日期 | 對應 PR / 併入來源 | 摘要 | 建議處置 |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `origin/agy/fanli-aliveness-v1` | `6416c33` | 2026-11-27 | PR #2 (`a9a44ac`) | Fan Li aliveness & signature design v1 | 候選刪除（待授權） |
| `origin/agy/hit-structure-v1` | `b175036` | 2026-11-27 | PR #3 (`54c9e77`) | Hit AI drama structure research & EP-001 restructure | 候選刪除（待授權） |
| `origin/agy/workflow-opt-v1` | `eb68a30` | 2026-11-27 | PR #4 (`643d67d`) | News-to-script engine & workflow opt drafts | 候選刪除（待授權） |
| `origin/agy/master-face-v1` | `dc37051` | 2026-11-27 | PR #5 (`1325495`) | Master face decision v2 & costume registry | 候選刪除（待授權） |
| `origin/agy/production-system-sync-20261128` | `9fa587f` | 2026-11-28 | PR #1 祖先鏈 (`66d7511`) | Production system sync batches 1–2 & SYS-01 lock | 候選刪除（待授權） |
| `origin/agy/asset-prod-v24-sm8-20261128` | `857e719` | 2026-11-28 | PR #1 祖先鏈 (`66d7511`) | Asset prod + SM-8 GO + Spec v2.4 sync | 候選刪除（待授權） |
| `origin/agy/sys01-manifestation-direction-20261128` | `1bd6712` | 2026-11-28 | PR #1 祖先鏈 (`66d7511`) | SYS-01 eye-level/cut-in manifestation patch (v2.4.1) | 候選刪除（待授權） |
| `origin/agy/skills-phase1-20261128` | `6456ed9` | 2026-11-28 | PR #1 祖先鏈 (`66d7511`) | Skills Phase 1 Tranche 1 | 候選刪除（待授權） |
| `origin/agy/workflow-v3-20261130` | `c549458` | 2026-11-30 | PR #1 (`66d7511`) | Workflow v3 + STORYBOARD-SPEC-V3 v3.0 + DESIGN v1.5 | 候選刪除（待授權） |
| `origin/integration/muse-sync-20261130` | `11143da` | 2026-11-30 | PR #6 (`6bc72d9`) | Muse branch integration & Canon reconciliation | 候選刪除（待授權） |
| `origin/fix/canon-consistency-20261130` | `18e7601` | 2026-11-30 | PR #7 (`ab07886`) | Canon consistency fixes | 候選刪除（待授權） |
| `origin/agy/workflow-v31-20261130` | `cef6a9d` | 2026-11-30 | PR #8 (`90a82bc`) | Workflow v3.1 (S2V route, first-frame stability, SM-CAM-1) | 候選刪除（待授權） |
| `origin/agy/script-formula-v1-20261130` | `d4e72ee` | 2026-11-30 | PR #9 (`c5e623d`) | Script formula v1 integrated draft | 候選刪除（待授權） |
| `origin/docs/source-of-truth-timeline-20261130` | `dcfc90b` | 2026-11-30 | PR #10 (`253a083`) | Source-of-truth governance & timeline alignment | 候選刪除（待授權） |
| `origin/agy/m1-form-debut-20261201` | `21fa1f0` | 2026-12-01 | PR #19 (`f1b77f7`) | EP01 review & EP02 SYS-01 form debut | 候選刪除（待授權） |
| `origin/lock/m1-four-episodes-20261201` | `4bede25` | 2026-12-01 | PR #20 (`7f5b532`) | Lock M1 four episodes & release asset smoke tests | 候選刪除（待授權） |

---

## 2. 組 B：已透過 Squash PR／後續同步落地 `main`（10 支｜次波清理候選，待 Creator 授權）

以下分支因 GitHub Squash Merge 或檔案已由後續批次併入，`git branch --merged` 不顯示為直系祖先，但變更內容均已在 `main`（`d7be06c`）落地：

| 遠端分支 | Tip SHA | 日期 | `main` 對應 commit / PR | 摘要 | 建議處置 |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `origin/agy/voice-lock-v1` | `8a59428` | 2026-11-27 | 內容已併入 `418a1fe`（PR #1） | `bible/voices/FANLI.yaml` 鎖定 | 候選刪除（待授權） |
| `origin/agy/m1-scripts-gate-20261201` | `78047e0` | 2026-12-01 | PR #11 (`fd0e290`) | M1 scripts & gate report入庫 | 候選刪除（待授權） |
| `origin/agy/hybrid-formula-v1-20261130` | `249bc41` | 2026-12-01 | PR #12 (`40989fe`) | Hybrid formula v1 (ACCEPTED) | 候選刪除（待授權） |
| `origin/agy/viewpoint-engine-v1-20261130` | `d7631bd` | 2026-11-30 | PR #13 (`a9146c7`) | Viewpoint engine workflow v1 proposal | 候選刪除（待授權） |
| `origin/agy/landing-decision-20261130` | `3766f7b` | 2026-12-01 | PR #14 (`6d05d9f`) | Landing decision record (Taihu south shore, ADR-016) | 候選刪除（待授權） |
| `origin/agy/story-framework-v1-20261130` | `2144af0` | 2026-12-01 | PR #15 (`1805a4c`) | Story framework v1 (ACCEPTED) | 候選刪除（待授權） |
| `origin/agy/smoke-reports-20261130` | `8b24a91` | 2026-11-30 | PR #16 (`4315fc7`) | Archive SM-LIP-1 & SM-BLOCK-1 reports | 候選刪除（待授權） |
| `origin/docs/project-status-sync-20261201` | `0623507` | 2026-12-01 | PR #17 (`35686ee`) | Project status & accepted formula index | 候選刪除（待授權） |
| `origin/docs/workflow-versioning-clarification-20261201` | `2ee85c0` | 2026-12-01 | PR #18 (`f3c4e89`) | Clarify merge-to-main vs script finality | 候選刪除（待授權） |
| `origin/agy/smoke-v3-closeout-20261201` | `1e95308` | 2026-12-01 | PR #23 (`d7be06c`) | Six smoke tests closeout + Spec v3.2 + DESIGN v1.5 | 候選刪除（待授權） |

---

## 3. 組 C：未合併／活躍／待決分支（3 支｜保留，不得刪除）

| 遠端分支 | Tip SHA | 日期 | 狀態 | 備註 |
| :--- | :--- | :---: | :--- | :--- |
| `origin/agy/preflight-v3-20261201` | `b072b96`（Wave 0 衛生修補後 `b14f5e0`） | 2026-12-01 | **活躍（PR #24 待合併）** | Preflight Gate v3 §9.3（六項硬閘，79/79）；保留至 PR #24 合併 |
| `origin/agy/workflow-opt-20261201` | `c83f1b1` | 2026-12-01 | **待決（稽核報告分支）** | 含 `docs/production/WORKFLOW_OPTIMIZATION_AUDIT_20261201.md`（未合併 `main`）；保留至決定是否併入或封存 |
| `origin/agy/smoke-card-scene-20261201` | `732e0dc` | 2026-12-01 | **將被 Wave 0 涵蓋** | 含 `SM-CARD-1-REPORT.md`、`SM-CARD-1-BLIND.md`、`SM-SCENE-1-REPORT.md`（未合併 `main`）；本次 Wave 0（`agy/wave0-sync-20261201`）已原樣補齊三檔，待 Wave 0 合併後可改列清理候選 |

> 另：本輪新增工作分支 `agy/wave0-sync-20261201`（Wave 0 OPT-03＋OPT-04），推送後屬活躍待審分支。

---

## 4. 本地 clone（`~/repos/second-civilization`）殘留舊分支清點

盤點時本地尚留存 4 支早期已併入分支（`agy/fanli-aliveness-v1`、`agy/hit-structure-v1`、`agy/master-face-v1`、`agy/voice-lock-v1`）與 1 支待決分支（`agy/workflow-opt-20261201`）。依本輪唯讀原則未執行刪除；待 Creator 核准遠端分支清理時再同步以 `git fetch --prune` 與本地分支整理收尾。
