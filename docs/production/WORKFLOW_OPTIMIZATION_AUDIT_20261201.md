# 《第二次文明》工作流盤點與優化提案（2026-12-01）

> **文件狀態**：**PROPOSAL / DRAFT**（依授權書交付之首件盤點與提案文件；未經 Muse 驗收與 Creator 核准前，不改動任何現行規格與 Runbook 的規範性內容）  
> **主責執行**：agy（Gemini 4 Neon）  
> **發文授權**：Muse（受 Creator 指示，2026-12-01）  
> **盤點基準**：`main` HEAD `d7be06c`（PR #23 squash 合併：六支冒煙結案＋分鏡規格 v3.2＋DESIGN v1.5 修訂案定稿）  
> **未合併增量註記**：PR #24（遠端分支 `origin/agy/preflight-v3-20261201`，HEAD `b072b96`：`tools/preflight_gate.py` `GATE_VERSION = "2.4.1+v3.9.4"`、六項 v3 §9.3 硬閘、自測 79/79＋`STORYBOARD-SPEC-V3.md` §9.3⑥／§4.5 變因四補遺）  
> **遵循紅線**：依 `docs/SOURCE_OF_TRUTH.md` 權威順序，不補完其 §4 未定空白、不改動已 LOCKED 之 M1 四集劇本與 Canon；守 `ADR-002` 減法紀律；本次盤點 0 生產生成、0 Flow 點、0 Colab CU、0 現金支出。

---

## 一、現況基準與工具／文件盤點總覽

### 1.1 基準核實（實機檢核結果）

1. **倉庫基準**：`main` HEAD 為 `d7be06c`；工作樹乾淨；遠端 `origin` 已設為 `git@github-sc:xbox002000/second-civilization.git`。
2. **`main` 既有閘門實測**：
   - `python3 tools/preflight_gate.py --selftest`：**64/64 PASS**（`exit 0`，v2.4.1 基線）。
   - `python3 tools/preflight_gate.py docs/memos/DEMO02_V2_SCRIPT_PACK.json --coverage-strict`：**13 FAIL / 4 WARN**（證實既有 v2.3 合規包開啟 v2.4 Coverage 規則後會大量觸發硬駁回，見 §3.3）。
3. **PR #24 未合併增量核對**（以 `git log` / `git diff` / `git show` 唯讀檢視 `origin/agy/preflight-v3-20261201`）：
   - 新增 `_validate_v3_rules()` 實作 6 項 v3 硬閘（`V3_DIALOGUE_DURATION`、`V3_SILENCE_MARKER`、`V3_PROP_FIELDS`、`V3_SCENE_LIGHT_CONSISTENCY`、`V3_DIALOGUE_SHOT_TYPE`、`V3_VIDEO_REF_FPS`），自測由 64 例擴充至 **79/79 OK**（`docs/production/PREFLIGHT_V3_SELFTEST.log`）。
   - `docs/production/STORYBOARD-SPEC-V3.md` 增補 §9.3⑥（24.0fps＋17k+5 網格死鎖）與 §4.5 變因四（H3 側線框控制，僅登記、重跑須另行裁示）。
   - `docs/production/PREFLIGHT_V3_REPORT.md` 明確記錄：以 v2.3 夾具升級為 `schema_version: "3.0"` 實跑 CLI 時，V3 規則 0 FAIL，但觸發 **16 項既有 v2.4 coverage FAIL**；且 Creator 裁示此 16 項為**階段 3 阻擋項**，不得以「非本次增修造成」略過。
4. **啟動鏈現況（不可跳階）**：`PR #24 合併` → `階段 3 真實 EP-01 重製分鏡包驗證（Coverage 與 V3 兩組全過）` → `Gate A3` → `Creator 明確確認開拍`。

### 1.2 現行工具盤點（`tools/`）

| 工具 | `main` 現況 | PR #24 增量 | 對 v3.2 生產線的適配缺口 |
| :--- | :--- | :--- | :--- |
| `tools/preflight_gate.py` | 3,372 行，v2.4.1（64/64 自測） | 增至 3,756 行（`2.4.1+v3.9.4`，79/79 自測，加 6 項 V3 硬閘） | ① `ROUTING_LOCK` 與 `LIP_SENSITIVE_DIALOGUE` 仍硬綁 H3 `ref2v`＋雙角色圖＋prompt 內嵌台詞，與 v3.2 Wan S2V 主路線衝突；② v2.4 Coverage 動態規則與 v3.2 固定機位基線衝突；③ PR #24 有 3 處輕微衛生漂移（見 §3.3）。 |
| `tools/diff_sheet_gen.py` | 2,005 行，支援 `--mode qc1/qc2`、`--anchors-dir`、`--verify`（15/15 自測） | 無變更 | 未支援 v3.2 §5.2c **S2V 首幀安定專用抽幀位（0/4/8/中/尾）**；未支援 **QC-S 跨鏡場景／光向／道具對照表**。 |
| `tools/run_gflow_helper.py` | 139 行，封裝 `gflow image/video`、WAF 403 exit-10 硬停、SHA256 紀錄 | 無變更 | 未內建批次冷卻節流（需人工或外層腳本控 45–60s）；未自動記錄點數前後快照。 |
| `tools/sys01_composite.py` | v2.2/v2.4 SYS-01 四層合成工具 | 無變更 | 依 `DEMO02_V2_FULL_RUN_REPORT.md` §8 與 `EP01_PRODUCTION_WORKFLOW.md` §1，需核對預設垂直光暈半徑 `ry`（0.28→0.21）與 v2.4.1/v3 平視半透明站位規格是否一致（**待驗證**）。 |
| `tools/make_ep01_audio_lib.py` | 366 行，CPU 合成 6 條 48kHz 環境音＋Foley | 無變更 | 硬寫舊 EP-01 v1 場景（台北街頭、台北套房等），未含 M1 重製場景（溇港蟹塘／船棚、城西機房等）；亦無 Stage 1.5 TTS `ffprobe -> durations.json` 與 `0.4s` 靜音墊音工具。 |

### 1.3 現行治理／規格／Skill 文件狀態核對

| 類別 | 核心檔案 | `main` 狀態 | 觀察到的版本／同步問題 |
| :--- | :--- | :--- | :--- |
| 治理權威 | `docs/SOURCE_OF_TRUTH.md`、`docs/DECISIONS.md`（ADR-001–016） | 生效（v1.1） | 結構清晰，無衝突；其 §4 九項未定空白持續鎖定。 |
| 現況總表 | `docs/PROJECT_STATUS.md` | **落後於 PR #23** | 仍記 `SM-CARD-1`/`SM-SCENE-1` 待執行、`SM-CAM-1` 待放行、`SM-H3-PI` 待驗證，與 `SMOKE_V3_REPORT.md` 六支全數結案矛盾。 |
| 工作流規格 | `docs/production/WORKFLOW_V3.md`、`STORYBOARD-SPEC-V3.md`（v3.2）、`DESIGN-V15-AMENDMENT.md` | 生效（v3.2） | `DESIGN.md` 主檔僅存於 VM `~/drama-line/DESIGN.md`、不在 repo；`STORYBOARD_SPEC_V2.md`（v2.4.1）仍為 v3.2 繼承母檔，查規則須跨兩份文件對照。 |
| 冒煙文件 | `docs/production/SMOKE_RUNBOOK_V3.md`、`SMOKE_V3_REPORT.md`、`smoke-reports/*.md` | **部分落後／缺件** | `SMOKE_RUNBOOK_V3.md` 仍記 `SM-LIP-1` 報告未入庫、`SM-CARD-1`/`SM-SCENE-1` 待執行；`smoke-reports/` 僅收 4/6 份報告（缺 `SM-CARD-1`、`SM-SCENE-1` 獨立報告）。 |
| 劇本與鎖稿 | `scripts/EP00–EP03`、`docs/production/GATE_REPORT_M1_v1.md`、`HYBRID_FORMULA_V1.md` | **LOCKED** | 四集版本指紋完整；惟由敘事 Markdown 劇本轉譯至原子分鏡表尚無標準中間格式。 |
| 資產與聖經 | `docs/ASSETS_MANIFEST.yaml`、`bible/anchors/{FANLI,SYS01}.yaml`、`bible/voices/FANLI.yaml` | **部分落後** | `ASSETS_MANIFEST.yaml` 停在 2026-11-28（v2），缺阿嶼角色卡與溇港 3D `scene.json`；`bible/anchors/` 尚未收阿嶼錨點 YAML。 |
| 操作 Skills | `skills/`（6 份 Phase-1 生效、6 份 Deferred） | 停留在 v2.4.1 | 全部仍引用 `STORYBOARD-SPEC-V2.md`、`64/64` 自測、`~/repos/sc-sync` 與 `GIT_SSH_COMMAND` 推法。 |

---

## 二、現行工作流地圖（端到端流程與人工介入點）

### 2.1 流程總圖（對齊 `WORKFLOW_V3.md`、`STORYBOARD-SPEC-V3.md` v3.2、`EP01_PRODUCTION_WORKFLOW.md` 與 PR #24）

```text
[Stage 0 劇本鎖稿]
  M1 劇本 (scripts/) ──▶ 五關檢核 (含獨立冷讀) ──▶ 【Creator 硬閘：鎖稿 LOCKED】
                                                         │
                                                         ▼
[Pre-1 資產前置] (與 Stage 0.5 可部分並行)
  全角色卡四步鎖卡 (根肖像→獨立視角→場景測試→盲測)
  ＋ 3D blockout 場景母檔 (scene.json → 環境表/站位圖/光源卡)
  ＋ 英雄道具動態 QC ＋ 專屬聲線試聽 (SYS-01／配角)
  ──▶ 【Creator 硬閘：Gate Pre-1（資產與台灣讀音終裁）】
                                                         │
                                                         ▼
[Stage 0.5 導演闡述 & Stage 1 分鏡包編譯]
  Muse/agy 撰寫 DIRECTOR_STATEMENT ──▶ 【人工組裝 script_pack.json (v3.0)】
  ──▶ 自動閘門 QC-0 (Pass 1)：preflight_gate.py --v3（目前卡 Coverage＋v3 衝突）
                                                         │
                                                         ▼
[Stage 1.5 聲音先行 TTS 與墊音]
  ElevenLabs eleven_v4 產對白 ──▶ 【Creator／Muse 人工盲聽台灣讀音（QC-1.0）】
  ──▶ 【人工/暫時腳本量測 ffprobe → durations.json ＋ 產 0.4s 墊音檔】
  ──▶ 自動閘門 QC-0 (Pass 2)：preflight_gate.py --v3 --durations durations.json
  ──▶ 【Creator 硬閘：Gate A3（真實分鏡包＋前置全過 → 授權開拍）】
                                                         │
                                                         ▼
[Stage 2–3 關鍵幀先行與 QC-1]
  blockout 渲染每鏡構圖幀 ──▶ Flow nano2 (WAF 節流，0 點) 合成寫實關鍵幀（質感錨＋光向）
  ──▶ diff_sheet_gen.py --mode qc1 ──▶ 【Muse/agy 2.5× 視覺判讀 ＋ Creator 審英雄鏡（QC-1）】
                                                         │
                                                         ▼
[Stage 3.5 草稿挑片（用途限定）]
  Colab pi-H3 FL2VA 4-step 草稿／首尾幀銜接（或 Omni 短秒測試鏡；不進對白線）
  ──▶ 【Creator 審節奏與構圖（QC-1.5；光線不以草稿為準）】
                                                         │
                                                         ▼
[Stage 4 多引擎分流生成（固定機位基線）]
  ├─ 對白特寫／半身 ──▶ Colab Wan S2V（0.4s 墊音＋平靜起勢；L4 ~7 分/成品秒，夜間批次）
  ├─ 一般鏡／空景／反打 ──▶ Flow Omni 1.2 Flash（i2v_first，--max-credits）
  └─ 非對白保臉／備援短句 ──▶ Colab H3 4-ref Ref2VA（5+17k 網格，try...finally 停機）
                                                         │
                                                         ▼
[Stage 5 合成、QC-2 與場面連貫 QC-S]
  SYS-01 後製精修 ＋ 剪除 S2V 0.4s 墊音 ──▶ diff_sheet_gen.py --mode qc2
  ──▶ 【人工抽幀 0/4/8/中/尾（S2V 首幀安定）＋ 1.0x 戴耳機逐句核嘴型（QC-2）】
  ──▶ 【人工逐場核六項場面連貫：光向/站位/全角色/道具計數來歷/視線/因果（QC-S）】
  ──▶ 【Creator 挑片拍板】
                                                         │
                                                         ▼
[Stage 6A 粗剪 & QC-D 導演檢核]
  ffmpeg 粗剪（整集連續底樂＋48kHz 環境音＋劇情內新聞螢幕）
  ──▶ 【AI Studio 電影語法預審（人工打包送審）＋ Muse/agy 抽幀 ＋ Creator 六維終判（QC-D）】
                                                         │
                                                         ▼
[Stage 6B 精修母帶 & Stage 7–8 終審發布]
  乾淨母帶 + .ass 字幕 + 事實角標 + -14 LUFS ──▶ 【Creator 硬閘：QC-3 終審與手動發布】
```

### 2.2 逐階段依據文件、工具與人工介入點清冊

| 階段 | 主要依據文件（含 PR #24 註記） | 現行工具／Skill | 人工介入點（紅線／摩擦高點標粗） | 自動／機械閘門 |
| :--- | :--- | :--- | :--- | :--- |
| **0. 劇本與鎖稿** | `HYBRID_FORMULA_V1.md`、`SCRIPT_FORMULA_V1.md`、`WORKFLOW_V3.md` 劇本紀律、`GATE_REPORT_M1_v1.md` | `scorecard-v2-redteam-eval`、NotebookLM／AI Studio | **Muse** 跑五關與退修、手動切換冷讀池；**Creator 硬閘**鎖稿（已對 M1 四集完成）。 | 無（純文件與盲讀紀錄入庫） |
| **Pre-1. 資產前置** | `STORYBOARD-SPEC-V3.md` §1/§2/§6、`SMOKE_V3_REPORT.md`、`ASSETS_MANIFEST.yaml` | `asset-prod-and-qc1`、`run_gflow_helper.py`、`blockout`（VM 無頭） | **agy/Muse** 手動調度 blockout 環境、分批 WAF 產圖、補錄清單；**Creator 硬閘**鎖定主角／配角卡、常駐場景、專屬聲線台灣讀音。 | `run_gflow_helper.py` WAF exit-10；Lab/blowout 計算 |
| **0.5 / 1. 導演闡述與分鏡編譯** | `STORYBOARD-SPEC-V3.md` v3.2（＋PR #24 §9.3⑥）、`STORYBOARD_SPEC_V2.md` v2.4.1、`bible/**/*.yaml` | **無編譯器**（`script-pack-compile-and-qc0` 為 Deferred） | **Muse** 撰寫導演闡述；**agy／Muse 人工組裝整份 2,000+ 行 `script_pack.json`**（易漏欄位、易觸發 Coverage/V3 FAIL）；**GitHub 推送逐次點核准卡**。 | QC-0 Pass 1：`preflight_gate.py --v3`（PR #24 生效後） |
| **1.5. 聲音先行 TTS** | `STORYBOARD-SPEC-V3.md` §5.1/§5.2c/§5.3、`bible/voices/FANLI.yaml` | ElevenLabs API 單檔腳本（VM）、**無 repo 化定長／墊音工具** | **Creator 硬閘**盲聽台灣繁中讀音（LLM/Whisper 禁用）；**人工/手寫指令**量 `ffprobe` 寫 `durations.json` 與生 `0.4s` 墊音版。 | QC-0 Pass 2：`preflight_gate.py --v3 --durations`（PR #24） |
| **Gate A3 授權** | `WORKFLOW_V3.md`、`PREFLIGHT_V3_REPORT.md`（PR #24） | 人工核對清單 | **Creator 硬閘**：確認真實重製分鏡包（Coverage＋V3 全過）與前置到位後授權開拍。 | 無 |
| **2–3. 路由排程與關鍵幀 QC-1** | `STORYBOARD-SPEC-V3.md` §2.10/§3、`asset-prod-and-qc1` | `blockout`、`run_gflow_helper.py`、`diff_sheet_gen.py --mode qc1` | **agy** 查 Flow/CU 餘額、人工對 C 向反打鏡加光向提示；**Muse/agy** 2.5× 視覺評分填 `qc1_gate.json`；**Creator** 審新場／英雄鏡。 | `diff_sheet_gen.py --verify qc1_gate.json`（SHA256 驗簽） |
| **3.5. 草稿挑片 QC-1.5** | `STORYBOARD-SPEC-V3.md` §4.4、`SM-H3-PI-REPORT.md` | Colab `h3-pi-pilot`（4-step FL2VA）、Omni 短秒測試 | **agy** 手動排程並備註草稿漸亮漂移；**Creator** 審全集節奏與構圖（不驗光線與口型）。 | 預算上限與 `try...finally` 停機 |
| **4. 雙引擎＋S2V 生成** | `STORYBOARD-SPEC-V3.md` §4.5/§5.2/§5.7、`DESIGN-V15-AMENDMENT.md` §3/§10 | `run_gflow_helper.py`、Colab 閘道（`wan-s2v`、`minimax-h3-video`） | **agy** 夜間分批排程 S2V、人工排障閘道 `gate.db` 錯誤與 Colab 分配逾時；遇 429 須人工／wrapper 介入續跑。 | `--max-credits`、WAF exit-10、`qc1_gate.json` 入口驗簽 |
| **5. 合成、QC-2 與 QC-S** | `STORYBOARD-SPEC-V3.md` §5.2c/§5.5/§6.2/§9.1 | `sys01_composite.py`、`diff_sheet_gen.py --mode qc2`（**無 S2V 首幀條／QC-S 模式**） | **agy/Muse** 手工抽 0/4/8/中/尾幀驗 S2V 首幀、**1.0x 戴耳機逐句人工核嘴型**、人工逐場核 QC-S 六項；**Creator** 挑片與重拍拍板。 | `diff_sheet_gen.py --verify qc2_gate.json` |
| **6A–8. 粗剪、QC-D、精修與發布** | `STORYBOARD-SPEC-V3.md` §7/§8/§9.2、`WORKFLOW_V3.md` §四/§五、`ADR-004`/`007` | `ffmpeg` 單指令／組裝腳本、AI Studio 預審（**人工打包**） | **Muse/agy** 打包送 AI Studio 電影語法預審；**Creator 硬閘**判 QC-D 六維、審 QC-3 母帶、手動發布至獨立新帳號。 | 音訊 `-14 LUFS`／字幕超窗檢查（規劃中） |

---

## 三、現行摩擦、重複與缺口清單

> 以下共列 **8 項**具檔案／程式碼／實測證據之摩擦與缺口（`F-01`–`F-05` 對應授權書必覆蓋項目，`F-06`–`F-08` 為盤點過程實證發現之高槓桿缺口）。

### F-01｜GitHub 核准卡逐次跳出造成的推送摩擦（高頻阻塞）

- **現象與根因**：
  1. **指令寫法破壞前綴自動核准**：現行 `skills/repo-sync-and-hygiene/SKILL.md`（§3 步驟 1、§7）與 `sync_checklist.md`（第 7 項）仍明文指示使用 `GIT_SSH_COMMAND="ssh -i ~/.ssh/github-second-civilization" git push ...`，且 `vm_to_repo_path_map.yaml` 第 4 行仍寫 `git@github.com:...`（而非 clone 實際已配好的 `git@github-sc:xbox002000/second-civilization.git`）。在指令前加環境變數、使用 `&&`/`;` 串連或命令替換 `$(...)`，會使 CLI 前綴比對失效、退化為逐次整行比對，導致每次推送都彈出核准卡。
  2. **高頻細碎分支推送放大點擊次數**：`git branch -a` 顯示遠端已累積 **27 條以上分支**（含多條已合併之單檔文件分支）。在「產出先入庫、再交付」紀律下，每次小修單獨開枝推送與建 PR，讓推送核准與 PR 合併操作成倍增加。
  3. **三處工作目錄與舊路徑映射摩擦**：專案同時存在 VM `~/drama-line/`、Muse 本地 `~/workspace/ep001-script/`，以及文件混用 `~/repos/sc-sync`（Skill 舊名）與 `~/repos/second-civilization`（現行 clone），同步時須人工搬檔並對照停留在 v2.4 的 `vm_to_repo_path_map.yaml`（完全未收 `docs/production/*` 與 `scripts/*`）。
  4. **本機沙箱設定觀察（待驗證跨會話影響）**：本次在 `~/repos/second-civilization` 執行標準沙箱指令時，系統回報 `sandbox configuration error: readwrite /home/hatch/**: globs not supported`，迫使指令改走非沙箱模式；此設定錯誤是否同時為他端或互動介面核准卡頻繁跳出之觸因，標為**待驗證**。

### F-02｜`script_pack.json` 編譯仍靠人工組裝（階段 3 主要工時瓶頸）

- **現象與根因**：
  1. **欄位規模超出人工維護合理區間**：實查 `docs/memos/DEMO02_V2_SCRIPT_PACK.json`，僅 **6 顆鏡頭**即達 **559 行**（每鏡約 35–40 個鍵值，含 H3 六段式英文長文 `subject_definitions`／`retention_analysis`／`detailed_description` 等）。推算一集 105 秒 M1 劇本（約 25–30 顆原子鏡），整包將達 **2,200–2,800 行 JSON**。
  2. **v2.4＋v3 疊加使手填出錯率驟升**：除了原本 v2.3 欄位外，真實 v3 分鏡包現在必須同時手填 v2.4 Coverage 規則欄位（`segment_pacing_profile`、`axis_plan`、`emotional_peak`、`movement.motivation`、`internal_event_sec`、`coverage_role`、`framing_flags`）與 v3 六閘欄位（`props[]`、`scene_id`、`light_card_ref`、`silence_marker`、`dialogue_shot_type`、`video_refs[]`）。
  3. **上游劇本與下游 JSON 斷層**：已 LOCKED 的 M1 四集劇本（如 `scripts/EP01_HYBRID_STYLE_DRAFT_v2.md`）為按時間節拍撰寫的敘事 Markdown，不含原子鏡編號、景別、道具計數與資產 ID；`skills/README.md` 亦註明 `script-pack-compile-and-qc0` 為 Deferred（0 次 Schema 2.4/3.0 實跑）。
  4. **Stage 1.5 聲音前處理缺自動化橋接**：PR #24 的 `V3_DIALOGUE_DURATION` 需輸入 `durations.json`，v3.2 §5.2c 需為每個 S2V 對白音檔另存前墊 `0.4s` 靜音的 padded 版，但 `tools/` 內目前沒有對應的自動量測＋墊音腳本。

### F-03｜Preflight Coverage 規則對 v3 包的 16 項既有 FAIL（階段 3 阻擋項）＋ v2.4／v3.2 規則衝突

- **現象與實證**：
  1. **階段 3 既有阻擋項**：PR #24 `PREFLIGHT_V3_REPORT.md` 實測顯示，將 v2.3 夾具升為 `schema_version: "3.0"` 後，6 項新 V3 規則 0 FAIL，但因 `is_v24 = schema_ver >= (2, 4)` 自動開啟全部 12 條 v2.4 Coverage 硬閘，觸發 **16 項既有 FAIL**。本盤點於 `main` 上對 `docs/memos/DEMO02_V2_SCRIPT_PACK.json --coverage-strict` 複驗，重現 **13 FAIL / 4 WARN**：
     - `COVERAGE_MOVE_MOTIVATION` ×6（每鏡缺 `movement.motivation`，連 `static` 鏡也 FAIL）
     - `COVERAGE_NON_DIALOGUE_CAP` ×3（無對白鏡超過 `escalation` 3.5s 上限）
     - `COVERAGE_DETAIL_CADENCE` ×2（連續 >10s 無 CU/ECU、每 12s 缺細節／反應鏡）
     - `COVERAGE_PEAK_CLOSEUP` ×1（場段缺 `emotional_peak=true`）
     - `COVERAGE_SCALE_STAGNATION` ×1（連 3 鏡同級景別 `MS`）
  2. **程式碼層級發現之 v2.4 舊閘與 v3.2 規格直接衝突（高風險阻擋）**：
     - **衝突 ①：v3.2 固定機位基線 vs v2.4 動態 Coverage 硬閘**：SM-CAM-1 FAIL 後，`STORYBOARD-SPEC-V3.md` §4.5 明定正片運鏡回到「**固定機位＋首尾幀端點鎖定＋剪輯節奏**」。但實查 `tools/preflight_gate.py`：
       - `COVERAGE_SEGMENT_KINETIC`（L2389–2398）：`≥3` 非卡鏡場段若全為 `movement.type == "static"` 且無 `L4_post_25d`／`post_camera_motion`，直接 **HARD FAIL**。
       - `COVERAGE_MOVE_MOTIVATION`（L2255–2263）：即使是 `static` 固定機位鏡，缺 `movement.motivation` 仍 **HARD FAIL**。
       - `COVERAGE_DEAD_AIR`（L2286–2301）：`static` 鏡若無 `vfx_beats`／`visual_text_overlay`／`post_camera_motion`／`internal_event_sec[]`，只要超過 `2.5s`（hook/climax）或 `3.5s`（escalation/confrontation）即 **HARD FAIL**。
     - **衝突 ②：v3.2 Wan S2V 主路線 vs v2.4 `ROUTING_LOCK` 與 `LIP_SENSITIVE_DIALOGUE`**：
       - `ROUTING_LOCK`（L818–858）：凡 `lip_sensitive=true`（或 `face_lock_level="strict"` 且 CU/MCU），強制要求 `gen_mode == "ref2v"` **且** `len(char_refs) >= 2`，否則 **HARD FAIL**。但 v3.2 §5.2 已將對嘴主路線定案為 **Wan S2V**（單張核准關鍵幀＋鎖定 TTS 音訊驅動，非 `ref2v`），且 §1.2 明令「只傳單張視角圖、根圖與視角表不疊傳」。現行規則將迫使每一顆合法的 S2V 對白特寫都 FAIL 或被迫誤用 `creator_waiver_signed`。
       - `LIP_SENSITIVE_DIALOGUE`（L1047–1094）：強制要求 `video_prompt` 內嵌對白正文（v2.3 H3 文字驅動 `<d>` 遺規），但 S2V 是音訊驅動，其提示詞反而是 v3.2 §5.2c 要求的「由平靜表情開始說話」。
  3. **PR #24 細部漂移與未覆蓋條款**：
     - 實查 PR #24 diff：`tools/preflight_gate.py` 第 3 行 docstring 仍寫 `GATE_VERSION 2.4.1+v3.9.3`（與程式常數 `2.4.1+v3.9.4` 不符）、`PREFLIGHT_V3_REPORT.md` 節標題仍寫「增修內容（五項）」而內文為六項、檔案權限由 `100755` 變 `100644`。
     - v3.2 尚有四項未機械化條款（§4.1 單鏡單動作、§5.2c S2V 墊音與平靜起勢語、§2.10 C 向反打光向提示、§6.3 畫內文字載體指定），目前全靠人工核對；是否納入自動閘門須守 ADR-002 防膨脹原則（見 OPT-10）。

### F-04｜QC 迴圈的人工往返與工具斷鏈

- **現象與根因**：
  1. **串行關卡密集且審片節點碎片化**：從鎖稿到發布橫跨 8–9 道關卡（劇本五關→A3→Pre-1→0.5→QC-0 兩輪→QC-1→QC-1.5→QC-2→QC-S→QC-D→QC-3），依 `EP01_PRODUCTION_WORKFLOW.md` §4.2，Creator 審片分散於 5 個以上異步節點；任何單節點重拍都拉長跨日往返。
  2. **v3 新增 QC 項目缺乏專屬聯絡表工具**：`tools/diff_sheet_gen.py` 目前只有 `qc1`（單首幀）與 `qc2`（均勻 5 幀），尚未支援：
     - **S2V 首幀安定專用抽幀位**（v3.2 §5.2c 規定固定抽 `0 / 4 / 8 / 中段 / 尾幀`，0–8 幀變形即 FAIL）。
     - **QC-S 場面連貫比對頁**（將 3D 環境表、站位圖、光源卡與多鏡關鍵幀／成片並列，連同 `props[]` count/origin 一次核對）。
     - **AI Studio 電影語法預審包**：v3.2 §9.2 升級預審要求，但尚無固定提示詞範本＋抽幀自動打包腳本。
  3. **慢吞吐放大返工成本**：`SM-LIP-1-REPORT.md` 實測 Wan S2V 於 L4 約 **每成品秒 7 分鐘**（60 秒對白約 7 小時，須夜間批次）。若關鍵幀預留 10% 構圖餘量、墊音 0.4s 或起勢語在前置漏檢，一輪重抽即損失半夜算力與一天日程。
  4. **外部冷讀／預審單點不穩定**：`GATE_REPORT_M1_v1.md` 記錄 AI Studio 預設模型連續 3 次回報 `"Model isn't available right now"`，被迫臨時人工切往 NotebookLM；尚未將雙池自動退路寫成標準打包流程。

### F-05｜`agy` 額度與模型路由的韌性缺口

- **現象與根因**：
  1. **已多次實戰撞限並中斷**：2026-11-28 單日即發生 3 次實戰中斷（`DEMO02_v2` 50 分鐘 `--print-timeout`、Gemini `Individual quota reached` 429、Anthropic `Third-party quota reached` 4h28m 429，見 `skills/quota-dispatch-and-recovery/SKILL.md` §6）；2026-11-29 `agy` 額度枯竭，改由 Muse 接手主筆 `WORKFLOW_V3.md`（見該文第 3 行）。
  2. **派工模板硬編碼且池深不足**：`skills/quota-dispatch-and-recovery/run_wrapper.sh.tmpl` 將 `FALLBACK_MODEL` 硬寫死為 `"Claude Opus 5.5 (Medium)"`（僅 Gemini 預設池 ↔ 單一外部模型雙點切換），未依 `skills/README.md` §2 的 7 類任務分層表動態選池，亦未區分 Tier 1／Tier 2／Tier 3。
  3. **任務顆粒過粗導致 Tier 1 額度浪費**：將「寫規格／視覺判讀」與「檔案搬運／`ffprobe`／WAF 節流等待／git 同步」綁進同一支 50 分鐘長指令，既讓昂貴的判斷層額度耗在機械步驟上，又提高中途逾時與 429 斷鏈風險。
  4. **跨角色接手缺統一狀態帳本**：`agy` 枯竭由 Muse 接手時，產物落在不同目錄（`~/workspace/ep001-script/` vs `~/drama-line/`），且無統一任務狀態快照，直接導致 §3.6 的多份文件未同步。

### F-06｜單一真相來源漂移與文件／資產帳本不同步（盤點新增發現）

- **實證清單**：
  - `docs/PROJECT_STATUS.md` 與 `docs/production/SMOKE_RUNBOOK_V3.md` 在 PR #23 合併後未同步更新，仍將已結案的四支冒煙標為「待執行／待放行／報告未入庫」。
  - `docs/ASSETS_MANIFEST.yaml` 停留在 2026-11-28（v2），仍列舊 EP-01 v1 台北場景，未納 `SM-CARD-1` 阿嶼雙時期卡與 `SM-SCENE-1` 溇港 3D `scene.json`。
  - `docs/production/smoke-reports/` 僅有 4 份報告（`SM-BLOCK-1`、`SM-LIP-1`、`SM-CAM-1`、`SM-H3-PI`），缺少 `SM-CARD-1` 與 `SM-SCENE-1` 獨立報告（僅存摘要於 `SMOKE_V3_REPORT.md` 與本地路徑）。
  - `DESIGN.md` 主檔僅存在於 VM `~/drama-line/DESIGN.md`，repo 內僅有修訂差量 `DESIGN-V15-AMENDMENT.md`，增加雙邊合併漏 sync 風險。
  - `skills/` 全 6 份 Phase-1 Skills 仍停在 v2.4.1／64 自測基準；且 `STORYBOARD-SPEC-V3.md` 採差量條文（繼承 v2.4.1），閱讀與編譯時須跨兩檔拼接。

### F-07｜Colab 閘道工程摩擦與喚醒重下載 CU 損耗（盤點新增發現）

- **實證數據**：
  - `SM-H3-PI-REPORT.md` §4／§6：三支實際生成推論合計僅耗 **0.076 CU**，但全程實耗 **0.91 CU**（差額主因為多次喚醒重複下載 41.4 GB 權重與排障——**逾 91% CU 耗在喚醒／下載與重試開銷**）。
  - `SM-CAM-1-REPORT.md` §成本：全程約 0.95 CU，其中約 0.55 CU 耗於首次分配逾時（~0.22 CU）與 aux 節點失效導致的二次喚醒，純生成段僅約 0.4 CU。
  - `DESIGN-V15-AMENDMENT.md` §10 歸納 4 項重複踩坑（`custom_nodes` 須宣告於 workflow 層、動態必填欄 `selection.tau` 不見於 `object_info`、閘道吞錯須查 `gate.db`、`runner` 輪詢 `/history` 易誤讀終態），尚未沉澱為共用的 `tools/` 閘道客戶端模組。

### F-08｜3D `blockout` 環境相依與舊試拍文件殘留（盤點新增發現）

- **實證清單**：
  - `SM-BLOCK-1-REPORT.md` 與 `SM-SCENE-1`（見 `SMOKE_V3_REPORT.md`）：`blockout` 在 VM 無頭運行須前置 nvm Node 20+ PATH、常駐 Xvfb `:99` Chrome 分頁、預留 3.5 分鐘／20s 匯出時間、遵守「加人前先存環境底圖」順序，且 `fog` 為密度值（0.02 級，誤設 20 即全白幀）——全靠操作者人腦記憶，缺單一防呆封裝。
  - `docs/memos/EP01_PRODUCTION_WORKFLOW.md` 等 2026-11-28 舊 v2 台北版試拍稿仍在 `docs/memos/` 中，未於開頭標示 `SUPERSEDED (EP-01 v1)`，新進 Agent 容易誤引舊場段與舊資產 ID。

---

## 四、優化提案清單（共 10 項）

> **原則**：全部提案限於**文件層與工具層**，嚴守 `ADR-002`（不建重型 Web 工作台、不加付費訂閱、不改已鎖定劇本／Canon／定妝／聲線）。所有尚未實測的量化收益均標明「**待驗證**」。

### OPT-01（P0）｜`preflight_gate.py` v3.2 規則對齊與 PR #24 尾項修補

- **對應摩擦**：F-03（階段 3 阻擋項＋v2.4/v3.2 結構衝突）
- **具體改法**（於 PR #24 合併後單獨開枝實施）：
  1. **補齊 Wan S2V 合法路由分支**：在 `ROUTING_LOCK` 與 `LIP_SENSITIVE_DIALOGUE` 中，針對 `engine_route == "wan_s2v"`（或 `gen_mode == "s2v_audio"`）建立 v3.2 合規分支——要求單張核准關鍵幀（守 §1.2 不疊傳）、綁定鎖定 TTS 音訊／`0.4s` padded 檔、正向提示含「平靜表情起勢」標記，**不再錯誤要求 `ref2v` 雙角色圖與 prompt 內嵌對白正文**；H3 Ref2VA 備援短句維持原鎖。
  2. **釐清 v3.2 固定機位與 v2.4 Coverage 規則邊界**：
     - 保留真正確保短劇可看性的結構硬閘（`COVERAGE_PEAK_CLOSEUP`、`COVERAGE_SCALE_VARIETY`、`COVERAGE_SCALE_STAGNATION`、`COVERAGE_DETAIL_CADENCE`、`COVERAGE_TWO_PERSON_DIALOGUE`、`COVERAGE_AXIS_DISCIPLINE`），由分鏡設計＋OPT-02 編譯器正面滿足，不放水。
     - 對受 SM-CAM-1 FAIL（固定機位基線）直接撞擊的兩條規則提出二擇一裁決案供 Creator 拍板：
       - **方案 A（推薦）**：固定機位鏡頭允許透過 `movement.motivation: "fixed_staging"`（新增受控詞）或顯式 `post_camera_motion`（後製微推／數位推近）滿足 `COVERAGE_MOVE_MOTIVATION` 與 `COVERAGE_SEGMENT_KINETIC`；`COVERAGE_DEAD_AIR` 仍保留，改以填寫 `internal_event_sec[]`（表演／物證／聲音節點）滿足。
       - **方案 B**：在 `schema_version >= 3.0` 且宣告 `camera_baseline: "fixed_v32"` 時，將 `COVERAGE_SEGMENT_KINETIC` 降級為 `WARN`（保留提醒、不阻擋固定機位）。
  3. **PR #24 三處衛生修補**：統一 `preflight_gate.py` docstring 為 `2.4.1+v3.9.4`、修正 `PREFLIGHT_V3_REPORT.md` 標題「五項→六項」、恢復 `chmod +x tools/preflight_gate.py`，並補上對應 T73+ 正反回歸自測。
- **預估收益**：直接解除階段 3 真實 EP-01 重製分鏡包的假性阻擋，避免合法 v3.2 固定機位與 Wan S2V 對白鏡被迫濫用豁免或卡關。
- **風險／代價**：工時約 2–3 小時（含正反單元測試）；若方案 B 過度放寬恐降低運鏡節奏紀律，故優先推薦方案 A 保持結構嚴謹。
- **核准層級**：**Creator 硬閘**（凡調整 HARD FAIL 閘門語意須 Creator 核准；僅第 3 點 PR #24 文案／權限微修為 **Muse 可決**）。

### OPT-02（P0）｜輕量分鏡編譯器 `tools/compile_script_pack.py`（YAML 草表 → `script_pack.json` v3）

- **對應摩擦**：F-02（人工組裝 2,500+ 行 JSON）＋F-03（漏填 Coverage／V3 欄位）
- **具體改法**：
  1. 定義極簡、人類與 Muse 易審的單集草表格式 `storyboard_sheet.yaml`：
     - `segments[]` 只填一次：`segment_id`、`scene_id`、`light_card_ref`、`time_layer`、`segment_pacing_profile`、`axis_plan`、`ambience`。
     - 每顆原子鏡只填 ~10–12 個創作核心欄：`shot_id`、`segment_id`、`shot_size`、`dialogue_shot_type`、`engine_route`、`target_net_sec`、`emotional_peak`、`props[]`、`action`、`dialogue[]`（或 `silence_marker: true`）、`asset_refs`、`internal_event_sec`。
  2. 撰寫單檔無外部框架依賴之 `tools/compile_script_pack.py`（約 300–450 行 Python）：
     - 自動將 `segments[]` 屬性下傳並做一致性查核；自動查閱 `bible/anchors/*.yaml`、`bible/camera/named_shots.yaml`、`bible/performance/MICRO_EXPRESSIONS.yaml` 填入標準結構與時代禁則。
     - 依引擎方言（Flow Omni／H3 6-section／Wan S2V 平靜起勢）自動編譯標準 `image_prompt`／`video_prompt` 骨架（仍保留顯式 `prompt_override`＋`prompt_override_reason` 逃生口）。
     - 編譯結束自動串跑 `tools/preflight_gate.py --v3`，以「可修欄位對應表」輸出任何剩餘 FAIL/WARN。
  3. 附帶一份最小可執行範例（非正片，純單元測試夾具）驗證 0 FAIL 通過 Coverage＋V3 兩組規則。
- **預估收益**：單集分鏡包初編與除錯工時預估可縮減 50%–70%（**待驗證**，須於 EP-01 重製階段 3 實測），並大幅消滅手抄 JSON 漏欄位與欄位拼錯。
- **風險／代價**：初期開發與測試約 4–6 小時；須避免編譯器把導演創意寫死成模板腔（透過 `prompt_override` 與保留人工審閱段緩解）。
- **核准層級**：**Muse 可決**（純工具層，不改動現行規格與閘門規則；編譯產出仍受 `preflight_gate.py` 與 Gate A3 硬閘約束）。

### OPT-03（P0）｜GitHub 推送零摩擦規範化與 `repo-sync-and-hygiene` v3 升級

- **對應摩擦**：F-01（GitHub 核准卡逐次跳出＋多工作區與舊分支混亂）
- **具體改法**：
  1. 更新 `skills/repo-sync-and-hygiene/`（`SKILL.md`、`sync_checklist.md`、`vm_to_repo_path_map.yaml`）：
     - 統一改用既配好 Deploy Key 的 `git@github-sc:xbox002000/second-civilization.git`，**全面移除 `GIT_SSH_COMMAND=...` 環境變數前綴與 `&&`/`;` 指令串連**，每步單一固定前綴指令（`git fetch origin`、`git status`、`git add ...`、`git commit -m ...`、`git push -u origin agy/...`），最大化前綴自動核准命中率。
     - 收斂同步目標 clone 為單一路徑 `~/repos/second-civilization`（淘汰 `~/repos/sc-sync` 雙軌稱呼），並把 `docs/production/*`、`scripts/*` 納入 `vm_to_repo_path_map.yaml` v2。
  2. 採「**主題批次推送紀律**」：同一張任務書內相關多檔於本機驗證無誤後集中提交一次推送，避免每寫一檔推一次。
  3. 產出一份唯讀的「已合併舊分支清點表」（目前遠端 27+ 條），由 Creator／Muse 勾選後再由人工於 GitHub UI 清理（agy 不執行遠端刪除）。
  4. 提報本機沙箱設定檔 `readwrite /home/hatch/**` glob 語法報錯問題，請主機管理側檢視修正（具體影響與修後效果標「**待驗證**」）。
- **預估收益**：推送核准卡跳出頻率可望下降 60%–80%（**待驗證**，視主機端前綴匹配規則與沙箱修正而定）；消除 VM→repo 漏檔與路徑打架。
- **風險／代價**：工時約 1–2 小時，零破壞性；批次推送若單次改動過大會增加 PR 審查負擔，故限縮於單一任務主題內。
- **核准層級**：Skill／規範更新與只讀清點表為 **Muse 可決**；刪除遠端舊分支與調整主機沙箱設定屬 **Creator 硬閘**。

### OPT-04（P0）｜單一真相來源同步批次＋唯讀一致性檢查腳本 `tools/doc_sync_check.py`

- **對應摩擦**：F-06（現況總表、Runbook、資產清單、冒煙報告不同步）
- **具體改法**：
  1. **一次性現況同步 PR**（經核准後開枝執行，不改規範性條文與 Canon）：
     - 更新 `docs/PROJECT_STATUS.md` 與 `docs/production/SMOKE_RUNBOOK_V3.md` 對齊 PR #23 六支冒煙全數結案現況（並附 PR #24 狀態）。
     - 升級 `docs/ASSETS_MANIFEST.yaml` 至 v3：補錄 `SM-CARD-1` 阿嶼跨時期角色卡與 `SM-SCENE-1` 溇港 3D `scene.json`（舊 EP-01 v1 資產標記保留／歸檔，不靜默刪除）。
     - 將本地／VM 已產出之 `SM-CARD-1`、`SM-SCENE-1` 獨立結案報告補入 `docs/production/smoke-reports/`，收齊 6/6。
     - 於 `docs/memos/EP01_PRODUCTION_WORKFLOW.md` 等舊 v2 台北試拍稿開頭加註 `SUPERSEDED (EP-01 v1 學習件參考)` 標頭，避免與 M1 重製線混淆。
  2. **新增輕量只讀檢核腳本 `tools/doc_sync_check.py`**（約 120 行，0 寫入）：推送前自動檢查：① `preflight_gate.py` docstring 與 `GATE_VERSION` 一致性；② `smoke-reports/` 齊全度；③ `git status` 無禁傳二進位與 >500KB 檔案；④ `ASSETS_MANIFEST.yaml` 與 `bible/` YAML 語法合法性。
  3. **明確請示 `DESIGN.md` 歸屬**：決定 VM `~/drama-line/DESIGN.md` 併入 v1.5 後是否同步入 repo `docs/production/DESIGN.md` 作唯一真相源，或維持「VM 主檔＋repo 修訂案」雙軌。
- **預估收益**：根治新會話或換模型接手時讀到過期 `PROJECT_STATUS.md` 而做出錯誤判斷的風險；每次推送前 3 秒內完成自動防呆。
- **風險／代價**：工時約 2 小時；風險極低（只讀檢查＋現況表同步，不動任何 Canon 與鎖定劇本）。
- **核准層級**：現況同步與只讀檢核工具為 **Muse 可決**；`DESIGN.md` 主檔是否收進 repo 建議 **Creator 確認**。

### OPT-05（P1）｜Stage 1.5 TTS 定長量測與 `0.4s` 靜音墊音自動封裝（`tools/tts_prep_v3.py`）

- **對應摩擦**：F-02＋F-04（Stage 1.5 手動量測 `durations.json` 與手工造 S2V 墊音易錯）
- **具體改法**：
  - 撰寫純 CPU（`ffprobe`＋`ffmpeg`）單檔腳本 `tools/tts_prep_v3.py`（約 150 行），輸入既有鎖定 TTS `.wav/.mp3` 目錄＋`script_pack.json`：
    1. 自動以 `ffprobe` 精確量測每條 `line_id` 秒數，輸出標準 `durations.json`（直接對接 PR #24 `preflight_gate.py --durations`）。
    2. 依 v3.2 §5.2c 自動為每條 S2V 對白另存前墊 `0.40s` 靜音之 `*_pad04s.wav`（原鎖定 TTS 檔唯讀不動），並記錄 SHA256 與裁切回補表供 Stage 6A 精準等長剪除。
    3. 自動預警單句 `> 4.81s`（須 Extend 或拆句）與估算該集 S2V L4 夜間批次總耗時（按實測 7 分鐘／成品秒）。
- **預估收益**：把 Stage 1.5 的結構性前處理降為 1 條零成本、零錯秒數指令，徹底避免忘墊 0.4s 或剪錯位移導致的口型不同步。
- **風險／代價**：工時約 2 小時；0 API 消耗、不取代 Creator 台灣讀音人工盲聽（QC-1.0 仍為 Human Only）。
- **核准層級**：**Muse 可決**（純本地 CPU 音訊工具）。

### OPT-06（P1）｜`diff_sheet_gen.py` v3 擴充（S2V 首幀條＋QC-S 對照表）與審片批次整併

- **對應摩擦**：F-04（QC 往返輪次多、S2V 首幀與 QC-S 缺專屬檢核頁、預審打包靠手動）
- **具體改法**：
  1. **工具擴充（`tools/diff_sheet_gen.py`）**：
     - 新增 `--mode s2v_stability`：自動抽取 `0 / 4 / 8 / 中段 / 尾幀`（對齊 v3.2 §5.2c）＋2.5× 臉部／嘴部放大條，取代人工下 `ffmpeg` 抽幀。
     - 新增 `--mode qcs`：輸入場段 `env_sheet`、`staging_map`、光源卡摘要與同場多鏡關鍵幀／成片中幀，自動拼出單張 **QC-S 場面連貫總表**（附 `props[]` count/origin 文字核對欄與光向提示）。
     - 附一支 ~80 行預審打包腳本，自動依 v3.2 §9.2 產出「電影語法預審提示詞＋對應總表路徑清單」，並明文內建「AI Studio 不可用→切換 NotebookLM 備援冷讀池」退路。
  2. **審片節點成組打包（零跳閘、減往返）**：
     - 將原本分散的 5+ 次 Creator 異步確認收斂為 **3 個成組審片包**（加最終發布閘）：
       - **審片包 1（開拍前）**：Gate A3 真實分鏡包（QC-0 兩輪全過）＋Gate Pre-1 缺件資產與台灣讀音一次呈核。
       - **審片包 2（進 Stage 4 前）**：QC-1 關鍵幀總表＋QC-1.5 pi-H3 草稿全集一次審節奏與構圖。
       - **審片包 3（粗剪驗收）**：QC-2（含 S2V 首幀條與 1.0x 口型初檢清單）＋QC-S 總表＋Stage 6A 粗剪 QC-D 一次呈核。
       - **終閘（不合併）**：QC-3 精修母帶與發布授權維持獨立硬閘。
- **預估收益**：大幅壓縮人工抽幀拼圖工時（每集估省 40–60 分鐘，**待驗證**）與 Creator 異步等待天數（由 5+ 輪往返壓至 3 輪＋發布終閘，**待驗證**）。
- **風險／代價**：工具開發約 4–5 小時（含 `--selftest` 新增案例）；打包審片須確保 Muse/agy 先把明顯硬缺陷篩乾淨，避免整包退回重來。
- **核准層級**：`diff_sheet_gen.py` 與預審打包腳本擴充為 **Muse 可決**；Creator 審片節點整併為 **Creator 硬閘**。

### OPT-07（P1）｜`agy` 分層派工與彈性配額路由升級（`quota-dispatch-and-recovery` v2）

- **對應摩擦**：F-05（單點 429 停擺、舊模型寫死、長任務浪費 Tier 1 額度、跨接手狀態斷裂）
- **具體改法**：
  1. **彈性模型池配置**：改造 `skills/quota-dispatch-and-recovery/run_wrapper.sh.tmpl`，由外部設定檔讀取任務類別對應的「有序候選模型池」（如 `MODEL_POOL=(...)` 跨供應商輪轉），取代寫死的單一 `"Claude Opus 5.5 (Medium)"` 字串；嚴守 `skills/README.md` §2 紅線（判斷層跨池同級切換，絕不無複核靜默降級給輕量模型）。
  2. **機械步驟下沉 Tier 3**：將檔案同步檢查、WAF 節流批次、TTS 量測墊音、抽幀拼圖全部封裝為純 Python/Bash 工具（OPT-02/04/05/06/08），讓 LLM 只做決策與視覺判讀，實質降低每集 token／額度消耗。
  3. **微任務切分＋標準化接手快照**：所有多階段任務拆成單階段 `≤15 分鐘` 斷點；每階段收尾自動更新單一 repo-相對路徑進度檔（含目前分支、已完成資產 SHA256、剩餘待辦與已耗 Flow/CU），確保 agy 枯竭轉 Muse 或跨池續跑時零資訊遺失。
- **預估收益**：降低單集 Tier 1 配額消耗（**待驗證**，預估 30%–50%）並消除單池 429 造成整日停擺與跨接手文件漏同步。
- **風險／代價**：工時約 2–3 小時；須注意各模型池實際 CLI 名稱可能隨供應商更新，改由設定檔維護可降低維護成本。
- **核准層級**：**Muse 可決**（派工模板、Skill 與進度帳本格式升級；不動成本紅線與 `NEVER-Skillify` 邊界）。

### OPT-08（P1）｜Colab 閘道工程護欄與「同 Profile 批次排程」協議

- **對應摩擦**：F-07（SM-H3-PI 逾 91% CU 耗於喚醒重下載＋四項閘道重複踩坑）
- **具體改法**：
  1. **共用閘道客戶端模組（`tools/colab_gate_client.py`）**：將 `DESIGN-V15-AMENDMENT.md` §10 四項實證教訓固化為單一 Python 模組（約 200 行）：
     - 喚醒前靜態校驗自建 profile YAML 的 `custom_nodes` 是否宣告於 workflow 條目級。
     - 送圖前自動補齊已知動態必填欄白名單（如 `BlockSparseAttention` 的 `selection.tau`），不再只依 `/object_info` 過濾。
     - 強制 `try...finally` 360s 分配逾時自動呼叫 `/_gate/stop`。
     - 輪詢改以 `gate.db` job 狀態／`comfy_prompt_id` 為準，遇錯直接讀 `jobs.error_message` 輸出真因；續跑前自動查 `/history/` 搶救已完成成片（0 額外 CU）。
  2. **「同 Profile 集中批次」排程紀律**：規範 Stage 3.5／Stage 4 嚴禁混穿喚醒不同大權重 profile——一次喚醒集中跑完該集全部 pi-H3 草稿、一次夜間喚醒集中跑完該集全部 `wan-s2v` 對白、一次集中跑完 `minimax-h3-video` Ref2VA 鏡頭，並在跑前強制通過 `qc1_gate.json` 與 `tts_prep_v3.py` 預檢。
- **預估收益**：預估可把 41.4 GB 級大權重 profile 的喚醒／下載 CU 損耗佔比由 SM-H3-PI 的 ~91% 壓降至 <25%（**待驗證**，須於 EP-01 重製 Stage 3.5/4 實測帳本驗證）；消滅重複踩到的閘道吞錯與輪詢誤讀問題。
- **風險／代價**：工具封裝約 3–4 小時；直接讀取 `gate.db` 須先確認 VM 權限與表結構版本（**待驗證**），不改動 `comfy-colab-kit` 上游核心碼。
- **核准層級**：`tools/colab_gate_client.py` 與排程協議為 **Muse 可決**；若後續需要修改 VM 上 `comfy-colab-kit` 閘道核心程式碼（如修 `apps/gate/plan.py` 支援頂層 `custom_nodes`），則列為 **Creator 核准**。

### OPT-09（P2）｜`blockout` 無頭防呆封裝＋Phase-1 Skills 同步至 v3.2

- **對應摩擦**：F-08＋F-06（`blockout` 操作細節易錯＋6 份 Skills 仍停在 v2.4.1）
- **具體改法**：
  1. 新增 `tools/blockout_wrapper.sh`（約 80 行）：自動載入 nvm Node 20+ PATH、檢查 Xvfb `:99` Chrome 專用 profile 分頁存活、強制先匯出無灰盒人環境底圖再載入灰盒站位、匯出前掃描 `scene.json` 若 `fog > 0.1` 立即警告中止（防全白幀）。
  2. 同步升級 6 份 Phase-1 Skills 的規格版本引用（對齊 `STORYBOARD-SPEC-V3.md` v3.2、PR #24 79/79+ 自測數、Wan S2V 主路線與 `github-sc` 推送規範）；其餘 6 份 Deferred Skills 仍嚴守 ADR-002，待 EP-01 重製完成首輪實跑後再補寫。
- **預估收益**：降低 3D 場景建置與重匯出時的低級操作失誤（fog 全白、底圖含人、Node 版本錯誤）；讓跨會話 Agent 直接讀到現行 v3.2 準則。
- **風險／代價**：工時約 2–3 小時，無外部依賴與風險。
- **核准層級**：**Muse 可決**（工具防呆封裝與既有 Skill 版本維護）。

### OPT-10（P2｜條件式／EP-01 重製後復盤）｜v3.2 第二波自動檢查與 S2V 吞吐加速評估

- **對應摩擦**：F-03 未涵蓋條款＋F-04 S2V L4 吞吐瓶頸（~7 分鐘／成品秒）
- **具體改法**（嚴格延至 EP-01 重製首輪實跑後依真實數據決定，現在不搶跑）：
  1. 依 EP-01 重製 QC 實績，檢視 v3.2 §4.1（單鏡單動作）、§2.10（C 向光向提示）、§6.3（畫內文字載體）是否確有漏網，僅將高頻可機械判定項升格為 `preflight_gate.py` ADVISORY `WARN`（守 ADR-002 防規則膨脹）。
  2. 若 EP-01 重製實證 S2V 單集約 7 小時夜間批次成為連載瓶頸，另立單獨冒煙提案評估 S2V 降步數／Lightning 類加速對台灣中文唇形精度的影響（目前完全**待驗證**，不預先消耗 CU）。
- **預估收益**：若 S2V 加速成立且唇形不降級，單集對白生成時間可望縮短 40%–60%（**待驗證**）。
- **風險／代價**：加速若犧牲唇形或引發首幀變形，反而拉高重抽率；必須透過獨立小額冒煙實測裁決。
- **核准層級**：**Creator 硬閘**（新增 preflight 規則與開立耗 CU 冒煙均須 Creator 核准）。

---

## 五、建議執行順序（嚴格對齊現行啟動鏈）

> 現行不可跳階啟動鏈：**PR #24 合併 → 階段 3 真實 EP-01 重製分鏡包驗證（Coverage＋V3 全過）→ Gate A3 → Creator 確認開拍**。下方波次完全嵌合此鏈，絕不搶跑任何正片生成。

| 波次 | 時機（對齊啟動鏈） | 納入提案 | 主要執行者 | 前置核准 | 解除的關鍵瓶頸 |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **Wave 0** | **立即**（可與 PR #24 合併並行，0 衝突） | **OPT-03**（推送規範化）、**OPT-04**（文件/狀態/報告同步＋`doc_sync_check.py`） | agy | **Muse 可決**（刪舊分支／沙箱／`DESIGN.md` 歸屬另請示 Creator） | 立刻止血推送核准卡摩擦與文件真相漂移 |
| **Wave 1** | **PR #24 合併後**、階段 3 真實分鏡包編譯前 | **OPT-01**（`preflight_gate.py` v3.2 對齊）、**OPT-02**（`compile_script_pack.py`）、**OPT-05**（`tts_prep_v3.py`） | agy | **OPT-01 須 Creator 拍板**；OPT-02/05 **Muse 可決** | **直接解鎖階段 3 真實 EP-01 重製分鏡包（Coverage＋V3 0 FAIL）→ 送交 Gate A3** |
| **Wave 2** | **Gate A3 核准前後**、進入 Stage 3–5 製作前 | **OPT-06**（`diff_sheet_gen` v3＋審片打包）、**OPT-07**（配額路由 v2）、**OPT-08**（Colab 閘道客戶端＋同 Profile 批次） | agy | 工具層 **Muse 可決**；**審片打包節點須 Creator 確認** | 壓縮生產期 QC 人工往返、Colab CU 損耗與 429 停擺風險 |
| **Wave 3** | **EP-01 重製完成首輪實跑後** | **OPT-09**（`blockout` 封裝＋Skills v3.2 同步）、**OPT-10**（條件式二波檢查＋S2V 加速冒煙評估） | agy | OPT-09 **Muse 可決**；**OPT-10 須 Creator 硬閘** | 長期連載穩定化與週更產能擴張 |

---

## 六、待驗證項目清冊（集中標註，不作結論）

| 編號 | 待驗證事項 | 對應摩擦／提案 | 建議驗證方法與時機 |
| :---: | :--- | :---: | :--- |
| **V-01** | 本機沙箱錯誤（`readwrite /home/hatch/**: globs not supported`）是否為互動介面核准卡逐次跳出的主因之一，以及改用無前綴 `github-sc` 單指令後核准卡的實際降幅 | F-01 / OPT-03 | 檢查主機端沙箱與核准白名單設定，於 Wave 0 連續 3 次標準推送實測記錄跳卡次數。 |
| **V-02** | `tools/compile_script_pack.py` 導入後對真實 105 秒 M1 分鏡包的實際省時幅度與一次過 `preflight_gate.py`（Coverage＋V3）比率 | F-02 / OPT-02 | Wave 1 結束時，以真實 EP-01 重製分鏡包（階段 3）實測編譯時間與修改輪次。 |
| **V-03** | OPT-01 方案 A（`fixed_staging`＋`post_camera_motion`＋`internal_event_sec`）是否足以讓真實 EP-01 固定機位分鏡包兼顧節奏張力與 0 Coverage FAIL | F-03 / OPT-01 | Creator 選定方案後，以 EP-01 重製真實分鏡包實跑 `preflight_gate.py --v3` 驗證。 |
| **V-04** | `tools/sys01_composite.py` 現有實作之預設參數（如 `ry`）與 v2.4.1／v3.2 平視半透明站位規格是否尚有未對齊項 | §1.2 | Wave 2 讀碼與純 CPU 靜圖試跑驗證（0 Flow / 0 CU）。 |
| **V-05** | `tools/colab_gate_client.py` 直接讀取 VM `data/state/gate.db` 的實際檔案路徑、讀取權限與資料表結構穩定性 | F-07 / OPT-08 | Wave 2 於 VM 以唯讀 `sqlite3` 檢查表結構後再落地客戶端。 |
| **V-06** | 「同 Profile 集中批次排程」在真實全集製作下能把 Colab 喚醒／重下載 CU 佔比壓低至何種比例 | F-07 / OPT-08 | EP-01 重製 Stage 3.5／4 實跑結束後，依 CU 帳本拆算推論 CU vs 喚醒 CU。 |
| **V-07** | Creator 審片改為「3 個成組打包節點＋獨立發布終閘」後，是否確實縮短端到端牆鐘時間而不增加單包返工率 | F-04 / OPT-06 | EP-01 重製全流程實測記錄各包退回率與牆鐘時間。 |
| **V-08** | 彈性模型池輪轉與機械步驟下沉 Tier 3 後，單集 Tier 1 配額消耗的實際降幅與 429 零停擺率 | F-05 / OPT-07 | 連續追蹤 Wave 1–2 與 EP-01 重製期間 `*_PROGRESS.log` 429 紀錄與耗時。 |
| **V-09** | Wan S2V 若採降步數或 Lightning 類加速，對台灣中文唇形同步與首幀穩定性的實質影響 | F-04 / OPT-10 | 僅於 EP-01 重製後若確認 7 小時吞吐成瓶頸，經 Creator 另案核准小額冒煙實測。 |

---

## 七、交付摘要

### 做了什麼
1. 以 `main` HEAD `d7be06c` 為基準，完整盤點治理文件（`SOURCE_OF_TRUTH.md`、`DECISIONS.md`、`PROJECT_STATUS.md`、`AGENT_CONTRACT.md`）、v3.2 製作規格與冒煙結案報告（`WORKFLOW_V3.md`、`STORYBOARD-SPEC-V3.md`、`DESIGN-V15-AMENDMENT.md`、`SMOKE_RUNBOOK_V3.md`、`SMOKE_V3_REPORT.md`、`smoke-reports/*.md`）、6 份 Phase-1 Skills 及 `tools/` 5 支工具。
2. 唯讀比對待合併之 PR #24（`origin/agy/preflight-v3-20261201`，commit `b072b96`），實測 `main` 既有自測（64/64 PASS）與 `DEMO02_V2_SCRIPT_PACK.json --coverage-strict`（13 FAIL / 4 WARN），並於程式碼層級精準定位出 **v2.4 舊閘（`ROUTING_LOCK`、`LIP_SENSITIVE_DIALOGUE`、`COVERAGE_SEGMENT_KINETIC`/`MOVE_MOTIVATION`/`DEAD_AIR`）與 v3.2 規格（Wan S2V 主路線、固定機位基線）之結構衝突**。
3. 產出完整現行工作流地圖（標註每步人工介入點）、8 大類證據化摩擦清單（涵蓋授權書指定之全部 5 項＋3 項實測高槓桿缺口）、10 項分級優化提案（附核准層級與對齊啟動鏈之 4 波執行順序）與 9 項待驗證清冊。
4. 紅線自檢全過：僅新建本提案文件、未更動任何現行規格／Runbook／LOCKED M1 劇本／Canon／`SOURCE_OF_TRUTH.md` §4 空白；0 生產生成、0 Flow 點、0 Colab CU、0 現金支出。

### 檔案位置與分支
- **檔案路徑**：`docs/production/WORKFLOW_OPTIMIZATION_AUDIT_20261201.md`
- **推送分支**：`agy/workflow-opt-20261201`（基於 `main` `d7be06c`；推送結果附註於交付回報）

### 未決問題（待 Muse 驗收／Creator 裁示）
1. **【Creator 硬閘｜影響階段 3】OPT-01 規則對齊方案**：
   - 是否同意在 `preflight_gate.py` 為 v3.2 Wan S2V 主路線增開合法路由分支（免除對 `ref2v` 雙角色圖與 prompt 內嵌對白的舊要求）？
   - 針對 v3.2 固定機位基線與 v2.4 Coverage 動態規則衝突，拍板採**方案 A（推薦：新增 `fixed_staging` 動機＋`post_camera_motion`／`internal_event_sec`）**或**方案 B（固定機位模式將 `COVERAGE_SEGMENT_KINETIC` 降級 WARN）**？
2. **【Creator 確認】`DESIGN.md` 主檔歸屬與遠端舊分支清理**：
   - VM `~/drama-line/DESIGN.md` 併入 v1.5 後，是否同步納入 repo `docs/production/DESIGN.md` 作唯一真相源？
   - 是否授權於盤點確認後由人工清理 `origin` 上已合併之舊分支（目前 27+ 條），並請主機側排查 `readwrite /home/hatch/**` 沙箱 glob 報錯？
3. **【Creator 確認】OPT-06 審片節點整併**：是否同意在零跳閘前提下，將生產期審片收斂為「3 個成組打包節點＋獨立 QC-3 發布終閘」？
4. **【Muse 可決】Wave 0／Wave 1 派工放行**：請 Muse 驗收本盤點報告並核可首批實施清單（建議優先派工 Wave 0 之 OPT-03／OPT-04，以及 PR #24 合併後立即啟動 Wave 1 之 OPT-01／OPT-02／OPT-05）。
