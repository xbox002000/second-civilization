# Wave 0 交付摘要（OPT-03＋OPT-04＋PR #24 衛生修補）

- **交付日期**：2026-12-01
- **核准依據**：Creator 於 2026-12-01 16:50 核准「照驗收建議放行 Wave 0，OPT-01 採方案 A」
- **執行**：agy（Gemini 4 Neon）
- **紅線查核**：僅推送 `agy/` 分支、不合併、不開 PR、不刪除任何遠端或本地分支、不生成正片（Flow 0 點／Colab 0 CU）、不發布、未動 LOCKED 劇本／Canon／規格規範性條文；全程採逐步單一指令執行，本機驗證通過後集中推送。

---

## 1. 兩分支 Commit SHA 與變更摘要

| 任務 | 分支 | Base SHA | Commit SHA | 內容摘要 |
| :--- | :--- | :--- | :--- | :--- |
| **任務 A｜Wave 0（OPT-03＋OPT-04）** | `agy/wave0-sync-20261201` | `d7be06c` (`main`, PR #23) | `67c670ed861961eb117d9e448181bbf0d57138f8` (`67c670e`)<br>*（後續緊接本交付摘要檔 commit，同批次一次推送）* | OPT-03：`repo-sync-and-hygiene` 三檔規範化（`git@github-sc`、`~/repos/second-civilization`、單一指令與主題批次推送紀律、路徑映射 v2）＋唯讀分支清點表 `BRANCH_INVENTORY_20261201.md`。<br>OPT-04：`PROJECT_STATUS.md` 與 `SMOKE_RUNBOOK_V3.md` 同步至 PR #23 現況；`ASSETS_MANIFEST.yaml` 升 v3（補錄 `AYU-CHARCARD-DUAL-ERA`、`LOC-LOUGANG-3D-SCENE`、`SM-CARD-1`/`SM-SCENE-1`，舊 EP-01 v1 資產標記 `ARCHIVED_EP01_V1` 保留不刪）；自 `~/drama-line/wave0-supply/` 原樣補齊 `SM-CARD-1-REPORT.md`、`SM-SCENE-1-REPORT.md`、`SM-CARD-1-BLIND.md`（`cmp` 位元組完全一致，收齊 6/6）；`docs/memos/EP01_PRODUCTION_WORKFLOW.md` 加註 `SUPERSEDED (EP-01 v1 學習件參考)`；新增唯讀工具 `tools/doc_sync_check.py`（`100755`，0 寫入）。 |
| **任務 B｜PR #24 衛生修補** | `agy/preflight-v3-20261201` | `b072b96` (`origin/agy/preflight-v3-20261201`) | `b14f5e0c0ba8befe9a474f342d4cec376e425d65` (`b14f5e0`) | Wave 0 衛生修補（OPT-01 第 3 點，Muse 可決項）：`tools/preflight_gate.py` 第 3 行 docstring 版本由 `2.4.1+v3.9.3` 同步為 `2.4.1+v3.9.4`、`docs/production/PREFLIGHT_V3_REPORT.md` 節標題改為「增修內容（六項，皆為硬閘 FAIL）」、恢復 `tools/preflight_gate.py` 執行權限 `100644 => 100755`。未動任何閘門規則語意。 |

---

## 2. `tools/doc_sync_check.py` 自測與實跑結果（Wave 0 分支）

### 2.1 內建自測（`python3 tools/doc_sync_check.py --selftest`，0 寫入）
```text
  [OK] T1_version_match
  [OK] T2_version_mismatch
  [OK] T3_version_pre_v3
  [OK] T4_hygiene_clean
  [OK] T5_hygiene_binary
  [OK] T6_hygiene_oversized
  [OK] T7_yaml_valid
  [OK] T8_yaml_invalid
=== doc_sync_check SELFTEST: 8/8 PASS ===
```

### 2.2 本機實跑（`python3 tools/doc_sync_check.py`，exit `0`）
```text
[PASS] 1. preflight_version: GATE_VERSION constant not defined (pre-PR #24 baseline)
[PASS] 2. smoke_reports: 6/6 canonical smoke reports present and non-empty
[PASS] 3. git_hygiene: clean (12 changed/untracked path(s) checked)
[PASS] 4. yaml_syntax: 6 YAML file(s) valid (ASSETS_MANIFEST + bible/)
=== doc_sync_check SUMMARY: 4/4 PASS ===
```
- 註：Wave 0 分支切自 `main`（`d7be06c`），此時 `tools/preflight_gate.py` 尚未併入 PR #24 的 `GATE_VERSION` 常數，因此第 1 項以 `pre-PR #24 baseline` 通過；待 PR #24 合併後將自動啟用 docstring 與 `GATE_VERSION` 嚴格比對（已由 `T1_version_match`／`T2_version_mismatch` 自測驗證）。

### 2.3 Wave 0 分支其他本機回歸驗證
- `python3 tools/preflight_gate.py --selftest`（v2.4.1 基線）：**64/64 PASS**（exit `0`）
- `python3 tools/diff_sheet_gen.py --selftest`：**15/15 PASS**（exit `0`）
- `skills/repo-sync-and-hygiene/vm_to_repo_path_map.yaml`：YAML 語法通過（`version: 2`，`repo_remote: git@github-sc:xbox002000/second-civilization.git`）；`skills/repo-sync-and-hygiene/` 全面檢索 `sc-sync`、`GIT_SSH_COMMAND`、`git@github.com`、`&&` 均為 **0 筆殘留**。
- `cmp` 比對 `~/drama-line/wave0-supply/` 三份檔案與 `docs/production/smoke-reports/` 對應檔：全數 **exit 0（位元組完全一致）**。

---

## 3. PR #24 分支自測 79/79 證據（`agy/preflight-v3-20261201` @ `b14f5e0`）

修補 diff 核對：
- `tools/preflight_gate.py`：`old mode 100644` → `new mode 100755`；第 3 行 `GATE_VERSION 2.4.1+v3.9.3` → `GATE_VERSION 2.4.1+v3.9.4`（與第 33 行 `GATE_VERSION = "2.4.1+v3.9.4"` 一致）。
- `docs/production/PREFLIGHT_V3_REPORT.md`：第 9 行 `## 增修內容（五項，皆為硬閘 FAIL）` → `## 增修內容（六項，皆為硬閘 FAIL）`。

實跑 `python3 tools/preflight_gate.py --selftest`（exit `0`）：
```text
=== RUNNING preflight_gate.py 2.4.1+v3.9.4 SELFTEST ===
  [OK] compliant_pack_v23 ... T59_sys01_eye_level_cut_in_clean_no_warn  (原 64 例零回歸)
  [OK] T60_v3_base_no_v3_fails: v3_fails=[] expected=[]
  [OK] T61_v3_silence_marker_missing: v3_fails=['V3_SILENCE_MARKER'] expected=['V3_SILENCE_MARKER']
  [OK] T62_v3_prop_origin_missing: v3_fails=['V3_PROP_FIELDS'] expected=['V3_PROP_FIELDS']
  [OK] T62b_v3_props_field_missing: v3_fails=['V3_PROP_FIELDS'] expected=['V3_PROP_FIELDS']
  [OK] T63_v3_light_card_inconsistent: v3_fails=['V3_SCENE_LIGHT_CONSISTENCY'] expected=['V3_SCENE_LIGHT_CONSISTENCY']
  [OK] T64_v3_dialogue_shot_type_missing: v3_fails=['V3_DIALOGUE_SHOT_TYPE'] expected=['V3_DIALOGUE_SHOT_TYPE']
  [OK] T65_v3_group_frontal_no_waiver: v3_fails=['V3_DIALOGUE_SHOT_TYPE'] expected=['V3_DIALOGUE_SHOT_TYPE']
  [OK] T66_v3_group_frontal_bare_flag_rejected: v3_fails=['V3_DIALOGUE_SHOT_TYPE'] expected=['V3_DIALOGUE_SHOT_TYPE']
  [OK] T66b_v3_group_frontal_traceable_waiver: v3_fails=[] expected=[]
  [OK] T67_v3_duration_overflow: v3_fails=['V3_DIALOGUE_DURATION'] expected=['V3_DIALOGUE_DURATION']
  [OK] T68_v3_duration_unmeasured: v3_fails=['V3_DIALOGUE_DURATION'] expected=['V3_DIALOGUE_DURATION']
  [OK] T69_v3_video_ref_locked: v3_fails=[] expected=[]
  [OK] T70_v3_video_ref_fps_mismatch: v3_fails=['V3_VIDEO_REF_FPS'] expected=['V3_VIDEO_REF_FPS']
  [OK] T71_v3_video_ref_frames_off_grid: v3_fails=['V3_VIDEO_REF_FPS'] expected=['V3_VIDEO_REF_FPS']
  [OK] T72_v3_video_ref_fps_undeclared: v3_fails=['V3_VIDEO_REF_FPS'] expected=['V3_VIDEO_REF_FPS']
=== SELFTEST PASSED ===
```
- 計數確認：64 原例 ＋ 15 例 v3（T60–T72）＝ **79/79 OK**，exit `0`。

---

## 4. 已定案記錄（本輪未動規則語意，移列 Wave 1）

- **OPT-01 採方案 A**（Creator 2026-12-01 核准）：固定機位鏡以 `movement.motivation: "fixed_staging"`（新增受控詞）或顯式 `post_camera_motion` 滿足 `COVERAGE_MOVE_MOTIVATION`／`COVERAGE_SEGMENT_KINETIC`；`COVERAGE_DEAD_AIR` 以 `internal_event_sec[]` 滿足；另為 Wan S2V 增開合法路由分支。**實施時機＝Wave 1（PR #24 合併後由治理線另行派工）**。

---

## 5. 未決事項（待 Muse／Creator 推進）

1. **PR 審查與合併**：
   - **PR #24**：已合併 `main`（Squash Merge `f429c984`，定版自測 103/103）。
   - **PR #25**（Wave 0，`agy/wave0-sync-20261201`）：治理複審已完成；Creator 於 2026-12-01 將本支交由 ChatGPT 全權審核與執行合併，原「待 Creator 逐支決定」狀態已被此授權取代。
2. **Wave 1 派工（OPT-01 方案 A）**：PR #24 已合併，待本 PR（#25）合併後由治理線派工，修改 `tools/preflight_gate.py` 規則語意並補齊自測，再進入真實 EP-01 重製分鏡包 Preflight 與 Gate A3。
3. **舊分支清理授權**：`docs/production/BRANCH_INVENTORY_20261201.md` 已完成唯讀清點（16 支直系合併＋10 支 Squash 併入＋3 支活躍／待決）；實際遠端與本地刪除須待 Creator 授權。
4. **未合併稽核分支處置**：`origin/agy/workflow-opt-20261201`（`c83f1b1`，含 `WORKFLOW_OPTIMIZATION_AUDIT_20261201.md`）尚未併入 `main`，待決定是否開 PR 或封存；`origin/agy/smoke-card-scene-20261201`（`732e0dc`）在 Wave 0 合併後即完整被涵蓋，屆時可併入清理清單。
5. **冒煙結案遺留裁示（見 `SMOKE_V3_REPORT.md` §6）**：SM-CAM-1 是否重試及單一變因選擇；`SM-SCENE-1` `key-c` 光向處置；阿嶼右側（痣側）側面檔是否補拍。
6. **開拍前既有未決項（見 `PROJECT_STATUS.md`）**：正式獨立帳號名稱／ID、`SYS01-VOICE` 試聽拍板、范蠡現代姓名／阿嶼與老漁民正式姓名、獨立 Reviewer 人選。

---

## 6. 合併後同步與嚴格重跑紀錄（2026-12-01，治理複審補記）

PR #24 於 2026-12-01 經治理線 Squash Merge 入 `main`（`f429c984`）後，本分支同步與重跑結果如下（首次合併後驗收 checkpoint 為 `3b7cb97`，屬歷史紀錄；其後文件收尾 commit 與目前最新 HEAD 見 PR #25 描述）：

- **同步**：`git merge origin/main`（`776528e`）乾淨合併、無衝突；對 PR #24 定版四檔（`tools/preflight_gate.py`、`STORYBOARD-SPEC-V3.md`、`PREFLIGHT_V3_REPORT.md`、`PREFLIGHT_V3_SELFTEST.log`）與 `main` 的 diff 為空，定版內容零修改。
- **`doc_sync_check.py` 嚴格模式**：合併後首次實跑 3/4（第 1 項版本比對 FAIL），根因為本工具第 41 行 shebang 正則在 `re.DOTALL` 下跨行貪婪匹配、未擷取頂部 docstring（`main` 內容本身正確）；已修為單行匹配並新增自測 `T9_version_multi_docstring`（`7356837`），自測升至 **9/9**，最終實跑 **4/4 PASS**。
- **`preflight_gate.py --selftest`**：**103/103 PASS**（GATE_VERSION `2.4.1+v3.9.8`）。
- **`PROJECT_STATUS.md`**：已更新 7 行至合併後事實（`3b7cb97`：PR #24 已合併、啟動鏈階段 2 完成、下一階段為本 PR 複審與 Wave 1）。
- 本節之前各節的 79/79 與「PR #24 待合併」等記載為交付當時的歷史證據，保留不改；現況以本節與 `PROJECT_STATUS.md` 為準。
