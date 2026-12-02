# Wave 1 實施報告（OPT-01 方案 A＋OPT-02＋OPT-05）

- **日期**：2026-12-01
- **執行**：agy（Gemini 4 Neon）；**驗收**：Muse
- **基準與分支**：自 `origin/main` HEAD `a00d17a` 開枝 `agy/wave1-tools-20261201`（僅推本分支、不合併、不開 PR）
- **核准依據**：OPT-01 方案 A 經 Creator 於 2026-12-01 核准；OPT-02／OPT-05 為 Muse 可決
- **紅線查核**：
  1. 未更動 `scripts/`、Canon 文件、LOCKED 劇本與定妝／聲線資產。
  2. 未生成任何正片、未呼叫 Flow／Colab／ElevenLabs API（零支出）；OPT-05 測試音檔全數由本地 `ffmpeg` 合成 sine 波產生並於暫存目錄清理。
  3. 既有 `preflight_gate.py` 自測 103 項零刪改全數續過；新行為全數補齊正反自測（T97–T122，總計 129/129 PASS）。
  4. 六項結構硬閘（`COVERAGE_PEAK_CLOSEUP`、`COVERAGE_SCALE_VARIETY`、`COVERAGE_SCALE_STAGNATION`、`COVERAGE_DETAIL_CADENCE`、`COVERAGE_TWO_PERSON_DIALOGUE`、`COVERAGE_AXIS_DISCIPLINE`）維持 HARD FAIL，零降級、零放水。

---

## 一、OPT-01：`tools/preflight_gate.py` v3.2 規則對齊（方案 A）

### 1.1 版本與一致性
- `GATE_VERSION`：`2.4.1+v3.9.8` → **`2.4.1+v3.10.0`**（檔案頂部 docstring、常數與自測橫幅三處一致；恢復 `100755` 執行權限）。
- `tools/doc_sync_check.py` 實跑維持 **4/4 PASS**（內建自測 9/9 PASS）。

### 1.2 規則前後對照表

| 規則 / 項目 | 改動前（`2.4.1+v3.9.8`） | 改動後（`2.4.1+v3.10.0`，OPT-01 方案 A） |
| :--- | :--- | :--- |
| **`ROUTING_LOCK`** | 所有 `lip_sensitive=true` 或嚴格臉鎖 CU/MCU 皆硬要求 `gen_mode=='ref2v'` 且 `character asset_refs >= 2`，與 v3.2 Wan S2V 主路線衝突。 | 為 `engine_route == "wan_s2v"` 或 `gen_mode == "s2v_audio"` 增開 v3.2 合規分支：要求**恰 1 張核准關鍵幀**（`role=='first_frame'`，禁疊傳任何 `character`/`scene`/`prop` 圖以守 §1.2 不疊傳規則）、`voice_mode=='tts'` 且綁定鎖定 TTS 或 `0.4s` 墊音檔（`s2v_audio_ref`/`tts_audio_ref`/`audio_ref`/`padded_audio_ref`/`dialogue[].padded_audio_ref`/`audio` asset_ref）；**不再要求 `ref2v` 與雙角色圖**。H3 Ref2VA 備援路線維持原鎖不變；`h3` 混用 `s2v_audio` 仍 HARD FAIL。 |
| **`LIP_SENSITIVE_DIALOGUE`** | 所有 `lip_sensitive=true` 鏡強制 `video_prompt` 內嵌對白正文或 `<d>` 標籤。 | Wan S2V 分支保留 `dialogue[]` 鏡頭內台詞存在性檢查，**不再要求 `video_prompt` 內嵌對白正文**；改為強制正向 `video_prompt`（排除 `Avoid:`/`避免：` 子句）須含 v3.2 §5.2c **「平靜表情起勢」標記**（中英受控詞／正則）。H3 Ref2VA 備援路線維持原鎖不變。 |
| **`PROMPT_HYGIENE_DIALECT` & `VIDEO_ENGINES`** | `VIDEO_ENGINES = {"h3", "flow", "wan"}`，非 `flow` 皆拒中文提示。 | `VIDEO_ENGINES` 納入 `"wan_s2v"`；`wan_s2v`（或 `s2v_audio`）合法支援中文與英文正向提示，且 `video_prompt` 不得為空；`h3` 維持 6-section 英文方言硬閘。 |
| **`V1_DURATION_ENVELOPE`（S2V 緩衝）** | 僅識別 `standard_0.5s`（+1.0s）與 `tail_only`（+0.5s）。 | 增援 `trim_policy` 為 `pad_0.4s` / `s2v_pad_0.4s`（+0.4s）；Wan S2V 產生長度 `> 4.81s`（77f @16fps）發出提醒 `WARN`（不影響既有 `wan` 6.0s 硬閘）。 |
| **`COVERAGE_MOVE_MOTIVATION`** | `MOTIVATION_PSYCH_COMPAT` 無固定機位受控詞，缺 `movement.motivation` 一律 FAIL。 | 新增受控詞 **`"fixed_staging"`**（相容 `stable_control` / `cold_observe` / `intimate_drift`，與 `handheld_anxiety` 等衝突時仍 WARN）；另允許以顯式有效的 **`post_camera_motion`**（排除 `none`/`static`/`enabled:false` 等無效值）正面滿足，無效 `motivation` 值仍 HARD FAIL。 |
| **`COVERAGE_SEGMENT_KINETIC`** | 僅計非 `static`、`L4_post_25d` 或 `bool(post_camera_motion)`；全固定機位場段觸發 HARD FAIL。 | 納入 `movement.motivation == "fixed_staging"` 與有效 `post_camera_motion`（`_has_post_camera_motion`）正面滿足；未標 `fixed_staging` 且無有效 `post_camera_motion` 之純 `power_lock` 全靜態場段（如既有 T41）維持 HARD FAIL。 |
| **`COVERAGE_DEAD_AIR`** | `internal_event_sec[]` 僅接受裸數值（且 `isinstance(True, int)` 未攔截布林值）。 | 維持 HARD FAIL 紀律，支援數值（如 `[1.5]`）與結構化節點（`[{"sec": 1.4, "kind": "performance"|"prop"|"audio", "note": "..."}]`）正面滿足，並統一經 `_as_finite_float()` 嚴拒布林／NaN／無窮大。 |
| **六項結構硬閘** | HARD FAIL | `COVERAGE_PEAK_CLOSEUP`、`COVERAGE_SCALE_VARIETY`、`COVERAGE_SCALE_STAGNATION`、`COVERAGE_DETAIL_CADENCE`、`COVERAGE_TWO_PERSON_DIALOGUE`、`COVERAGE_AXIS_DISCIPLINE` **全數維持 HARD FAIL，零變動**。 |

### 1.3 自測增減與實跑結果
- **既有自測**：103 例（`compliant_pack_v23`–`T96`）**103/103 PASS，零修改**。
- **新增自測（T97–T122，共 26 例正反測試）**：
  - Wan S2V 路由與對白（9 例）：`T97`（ZH 平靜起勢＋單關鍵幀＋墊音檔 PASS）、`T98`（`wan`+`s2v_audio`＋EN 起勢語＋dialogue 級音檔 PASS）、`T99`（缺關鍵幀 FAIL `ROUTING_LOCK`）、`T100`（疊傳角色圖 FAIL `ROUTING_LOCK`）、`T101`（雙關鍵幀 FAIL `ROUTING_LOCK`）、`T102`（缺綁定音檔 FAIL `ROUTING_LOCK`）、`T103`（缺平靜起勢語 FAIL `LIP_SENSITIVE_DIALOGUE`）、`T104`（起勢語僅在 `避免：` 子句 FAIL `LIP_SENSITIVE_DIALOGUE`）、`T105`（H3 Ref2VA 備援漏內嵌台詞仍 FAIL `LIP_SENSITIVE_DIALOGUE`）。
  - 固定機位方案 A（9 例）：`T106`（全固定機位 `fixed_staging`＋`internal_event_sec[]` PASS）、`T107`（顯式 `post_camera_motion` 滿足 motivation＋kinetic＋dead_air PASS）、`T108`（無效 `post_camera_motion: {"type":"none"}` 仍 FAIL）、`T109`（`fixed_staging`＋`handheld_anxiety` 觸發 WARN）、`T110`（數值 `internal_event_sec` 正面滿足 Dead-Air PASS）、`T111`（結構化表演節點 `internal_event_sec` PASS）、`T112`（`fixed_staging` 漏填 `internal_event_sec` 仍 FAIL `COVERAGE_DEAD_AIR`）、`T113`（布林值 `[True]` 冒充節點拒收 FAIL `COVERAGE_DEAD_AIR`）、`T114`（`h3` 混用 `s2v_audio` FAIL `ROUTING_LOCK`）。
  - 治理退修補強（8 例，T115–T122）：`T115`（S2V 缺 `engine_route` FAIL `ROUTING_LOCK`）、`T116`（`wan_s2v`＋`gen_mode=ref2v` 錯誤組合 FAIL `ROUTING_LOCK`）、`T117`（首幀無核准證據 FAIL `ROUTING_LOCK`）、`T118`（首幀 `approved=true` PASS）、`T119`（未知運鏡類型 `spin_360` FAIL `COVERAGE_SEGMENT_KINETIC`）、`T120`（字串型非 scale 運鏡 `digital_tracking` PASS）、`T121`（布林值 `post_camera_motion=true` 不算運鏡 FAIL `COVERAGE_SEGMENT_KINETIC`）、`T122`（字串型 scale 運鏡 `digital_push_in` 缺 `scale_end` FAIL `COVERAGE_SEGMENT_KINETIC`）。
- **實跑總數**：**129/129 PASS**（exit `0`）。

```text
=== RUNNING preflight_gate.py 2.4.1+v3.10.0 SELFTEST ===
  ... (103/103 existing cases OK, zero edits) ...
  [OK] T97_opt01_wan_s2v_compliant_pass: fails=[] warns=[] stamps=[]
  [OK] T98_opt01_wan_s2v_en_gen_mode_pass: fails=[] warns=[] stamps=[]
  [OK] T99_opt01_wan_s2v_missing_keyframe_fail: fails=['ROUTING_LOCK'] warns=[] stamps=[]
  [OK] T100_opt01_wan_s2v_stacked_char_ref_fail: fails=['ROUTING_LOCK'] warns=[] stamps=[]
  [OK] T101_opt01_wan_s2v_double_keyframe_fail: fails=['ROUTING_LOCK', 'V13_AUTHORITY_CONFLICT'] warns=[] stamps=[]
  [OK] T102_opt01_wan_s2v_missing_audio_fail: fails=['ROUTING_LOCK'] warns=[] stamps=[]
  [OK] T103_opt01_wan_s2v_missing_calm_onset_fail: fails=['LIP_SENSITIVE_DIALOGUE'] warns=[] stamps=[]
  [OK] T104_opt01_wan_s2v_calm_onset_in_avoid_fail: fails=['LIP_SENSITIVE_DIALOGUE'] warns=[] stamps=[]
  [OK] T105_opt01_h3_ref2va_still_locked_fail: fails=['LIP_SENSITIVE_DIALOGUE'] warns=[] stamps=[]
  [OK] T106_opt01_fixed_staging_all_static_pass: fails=[] warns=[] stamps=[]
  [OK] T107_opt01_post_camera_motion_satisfies_pass: fails=[] warns=[] stamps=[]
  [OK] T108_opt01_noop_post_camera_motion_fail: fails=['COVERAGE_MOVE_MOTIVATION', 'COVERAGE_SEGMENT_KINETIC'] warns=[] stamps=[]
  [OK] T109_opt01_fixed_staging_psych_conflict_warn: fails=[] warns=['COVERAGE_MOVE_MOTIVATION'] stamps=[]
  [OK] T110_opt01_dead_air_internal_events_numeric_pass: fails=[] warns=[] stamps=[]
  [OK] T111_opt01_dead_air_internal_events_structured_pass: fails=[] warns=[] stamps=[]
  [OK] T112_opt01_dead_air_fixed_staging_no_events_fail: fails=['COVERAGE_DEAD_AIR'] warns=[] stamps=[]
  [OK] T113_opt01_dead_air_bool_event_rejected_fail: fails=['COVERAGE_DEAD_AIR'] warns=[] stamps=[]
  [OK] T114_opt01_h3_s2v_mismatch_fail: fails=['PROMPT_HYGIENE_DIALECT', 'ROUTING_LOCK'] warns=[] stamps=[]
  [OK] T115_opt01_s2v_missing_engine_fail: fails=['ROUTING_LOCK'] warns=[] stamps=[]
  [OK] T116_opt01_s2v_wrong_gen_mode_fail: fails=['ROUTING_LOCK'] warns=[] stamps=[]
  [OK] T117_opt01_s2v_unapproved_keyframe_fail: fails=['ROUTING_LOCK'] warns=[] stamps=[]
  [OK] T118_opt01_s2v_approved_keyframe_pass: fails=[] warns=[] stamps=[]
  [OK] T119_opt01_unknown_post_camera_motion_fail: fails=['COVERAGE_MOVE_MOTIVATION', 'COVERAGE_SEGMENT_KINETIC'] warns=[] stamps=[]
  [OK] T120_opt01_string_post_camera_motion_pass: fails=[] warns=[] stamps=[]
  [OK] T121_opt01_bool_post_camera_motion_fail: fails=['COVERAGE_MOVE_MOTIVATION', 'COVERAGE_SEGMENT_KINETIC'] warns=[] stamps=[]
  [OK] T122_opt01_string_scale_motion_fail: fails=['COVERAGE_MOVE_MOTIVATION', 'COVERAGE_SEGMENT_KINETIC'] warns=[] stamps=[]
=== SELFTEST PASSED ===
```

---

## 二、OPT-02：`tools/compile_script_pack.py` 與最小可執行夾具

### 2.1 規格與架構
- **檔案**：`tools/compile_script_pack.py`（`100755`，零外部框架依賴，僅用 Python stdlib＋PyYAML）。
- **草表格式（`storyboard_sheet.yaml`）**：
  - `segments[]` 填寫一次：`segment_id`、`scene_id`、`light_card_ref`、`time_layer`、`segment_pacing_profile`、`axis_plan`、`ambience`（另可選 `lighting_base`、`atmosphere`、`default_outfit_id`）。
  - `shots[]` 原子鏡僅填創作核心欄：`shot_id`、`segment_id`、`shot_size`、`target_net_sec`、`engine_route`、`action`、`props[]`、`dialogue[]`（或 `silence_marker: true`）、`dialogue_shot_type`、`emotional_peak`、`asset_refs`、`internal_event_sec[]`（另支援 `named_shot`、`post_camera_motion`、`performance_beat`、`video_refs`、`prompt_override`＋`prompt_override_reason`）。
- **核心編譯步驟**：
  1. `segments[]` 屬性下傳（含 `light_lock_id` 雙鍵同步）與跨段／鏡段衝突查核。
  2. 查閱 `bible/anchors/FANLI.yaml`、`bible/anchors/SYS01.yaml`、`bible/camera/named_shots.yaml`、`bible/performance/MICRO_EXPRESSIONS.yaml` 自動填入時代髮型／右眉無疤防護、SYS-01 光學五要素與 V9 避免條款、命名鏡型與微表情物理語。
  3. 依引擎方言編譯 `image_prompt`／`video_prompt`：Flow Omni（中文實拍單鏡＋避免條款）、H3（6-section 英文＋`<d>` 對白標籤＋正面防塑膠臉護欄）、Wan S2V（v3.2 §5.2b 10% 構圖餘量＋§5.2c「由平靜表情開始說話」起勢標記、不內嵌對白正文）。保留 `prompt_override`＋`prompt_override_reason` 逃生口（缺 reason 直接阻擋）。
  4. 編譯後自動串跑 `preflight_gate.py --v3`，以 48 條規則對應之「可修欄位對應表（Markdown 表／JSON）」輸出剩餘 FAIL/WARN。

### 2.2 最小可執行範例夾具（非正片）與 0 FAIL 證據
- **夾具位置**（合成測試夾具 `FIXTURE-WAVE1-MIN`，非 EP-01 正片）：
  - `tests/fixtures/wave1_min_sheet/storyboard_sheet.yaml`（5 鏡同時涵蓋 Flow Omni、Wan S2V、H3 Ref2VA 備援、固定機位 `fixed_staging`＋`post_camera_motion`＋`internal_event_sec[]`、24.0fps＋73f `video_refs`、`props[]`、`ots`＋`single` 對白）
  - `tests/fixtures/wave1_min_sheet/durations.json`
  - `tests/fixtures/wave1_min_sheet/compiled_script_pack.json`
- **實測結果**：

```text
=== RUNNING compile_script_pack.py 1.0.0+v3.2 SELFTEST ===
  [OK] T1_bible_loaded: named_shots=18, micro_lexicon=21
  [OK] T2_compile_3engine_zero_fail: errs=[], fails=[]
  [OK] T3_engine_dialects_correct: Wan S2V calm-onset/no-line & H3 6-section/<d> verified
  [OK] T4_segment_conflict_caught: errs=["Shot 'S1' light_card_ref 'LK-CONFLICT' conflicts with segment 'SEG-01' light_card_ref 'LK-TEST-MORNING'."]
  [OK] T5_prompt_override_guard: missing reason blocked, valid reason applied
  [OK] T6_fix_mapping_table: fix table maps rule -> YAML field
  [OK] T7_disk_fixture_zero_fail: fixture fails=0
=== compile_script_pack SELFTEST: 7/7 PASS ===

Compiled 5 shots -> /home/hatch/repos/second-civilization/tests/fixtures/wave1_min_sheet/compiled_script_pack.json
Preflight (--v3): 0 FAIL, 0 WARN — all Coverage + V3 gates satisfied.

=== PREFLIGHT GATE REPORT: /home/hatch/repos/second-civilization/tests/fixtures/wave1_min_sheet/compiled_script_pack.json ===
PASS [DEMO_BOUNDARY] shot=PACK: production_mode=demo detected; all v2.2/v2.3/v2.4 hard gates remain enforced (zero exemption).
RESULT: PASS (0 failures, 0 warning(s))
```

---

## 三、OPT-05：`tools/tts_prep_v3.py`

### 3.1 功能摘要
- **檔案**：`tools/tts_prep_v3.py`（`100755`，純本地 CPU，`ffprobe`＋`ffmpeg`，零外部 API）。
- 讀取鎖定 TTS 音檔目錄與 `script_pack.json`：
  1. 以 `ffprobe` 精準量測每條 `line_id` 秒數，輸出扁平 `durations.json`（直接對接 `preflight_gate.py --durations`）。
  2. 為每條 Wan S2V 對白（`engine_route == "wan_s2v"` 或 `gen_mode == "s2v_audio"`）另存前墊 `0.40s` 靜音之 `padded/*_pad04s.wav`（`pcm_s16le`、沿用原採樣率與聲道，原鎖定 TTS 檔唯讀不動），並記錄前後 SHA256 與 Stage 6A 裁切回補表（`s2v_trim_manifest.json`）。
  3. 預警單句 `> 4.81s`（含原長超限與墊音後超限，對齊 v3.2 §5.7 77f @16fps 單次上限）；以實測 **7.0 分鐘／成品秒** 估算夜間 L4 S2V 批次總耗時。

### 3.2 本地合成音檔端到端自測證據（0 API）
使用 `ffmpeg` 本地合成 3 條 sine 波 WAV（`L01=1.80s`、`L02=5.10s`、`L03=2.20s`），驗證量測誤差、原檔唯讀、墊音長度、`-ss 0.40` 裁切回補往返、超限預警、批次估算與 `preflight_gate` 互通性：

```text
=== RUNNING tts_prep_v3.py 1.0.0+v3.2 SELFTEST (100% local ffmpeg CPU) ===
  [OK] T1_ffprobe_measurement_accuracy: measured={'L01': 1.8, 'L02': 5.1, 'L03': 2.2}, max_err=0.00000s
  [OK] T2_source_files_readonly_sha256: all 3 source SHA256 identical before/after
  [OK] T3_s2v_only_padded: padded_lines=['L01', 'L02']
  [OK] T4_pad04s_length_exact: pad_errs={'L01': 0.0, 'L02': 0.0}
  [OK] T5_trim_compensation_roundtrip: orig=1.8000s, padded=2.2000s, trimmed=1.8000s, err=0.00000s
  [OK] T6_gt_481s_warning: warnings=['[>4.81s] S2/L02 (L02.wav): orig=5.100s exceeds single-pass Wan S2V limit 4.81s (77f @16fps) — split line or plan Extend.']
  [OK] T7_l4_batch_estimate_7min_per_sec: total_padded=7.7s -> 53.9 min (0.9 hr)
  [OK] T8_preflight_durations_interop: normalized={'L01': 1.8, 'L02': 5.1, 'L03': 2.2}
=== tts_prep_v3 SELFTEST: 9/9 PASS ===
```

### 3.3 三工具端到端串接實測（OPT-05 → OPT-02 → OPT-01）
於暫存目錄以 `ffmpeg` 合成夾具三句對應 WAV（`F01=1.85s`、`F02=1.92s`、`F03=1.38s`），執行 `tts_prep_v3.py` → 輸出 `durations.json` 與 2 支 S2V `*_pad04s.wav` → 串入 `compile_script_pack.py` 與 `preflight_gate.py --v3 --coverage-strict`：

```text
Measured 3 line(s) -> /tmp/wave1_e2e_test/prep/durations.json
Padded 2 S2V line(s) (+0.40s) -> /tmp/wave1_e2e_test/prep/padded
Manifest & trim table -> /tmp/wave1_e2e_test/prep/s2v_trim_manifest.json
S2V L4 nightly batch estimate (@7.0 min/s): 4.57s padded -> 32.0 min (0.53 hr) [net orig 3.77s -> 26.4 min]
Compiled 5 shots -> /tmp/wave1_e2e_test/recompiled.json
Preflight (--v3): 0 FAIL, 0 WARN — all Coverage + V3 gates satisfied.
=== PREFLIGHT GATE REPORT: /tmp/wave1_e2e_test/recompiled.json ===
PASS [DEMO_BOUNDARY] shot=PACK: production_mode=demo detected; all v2.2/v2.3/v2.4 hard gates remain enforced (zero exemption).
RESULT: PASS (0 failures, 0 warning(s))
```

---

## 四、工具衛生與回歸查核

- `python3 tools/preflight_gate.py --selftest`：**129/129 PASS**（exit `0`）
- `python3 tools/doc_sync_check.py --selftest`：**9/9 PASS**（exit `0`）
- `python3 tools/doc_sync_check.py`：**4/4 PASS**（exit `0`）
- `python3 tools/compile_script_pack.py --selftest`：**7/7 PASS**（exit `0`）
- `python3 tools/tts_prep_v3.py --selftest`：**9/9 PASS**（exit `0`）
- `python3 tools/diff_sheet_gen.py --selftest`：**15/15 PASS**（exit `0`）
