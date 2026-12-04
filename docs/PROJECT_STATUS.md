# 專案現況總表（PROJECT STATUS）

最後更新：2026-12-04（增補 ADR-018 方案 E 基礎修訂——採納 EP04+ 零解碼對白寫作紀律、LOCKED M1 劇本與現階段後期影片維持原狀、`FANLI_MIND` 維持 DRAFT 並改於本修訂落地後始啟動 Phase 2 盲測；前次更新 2026-12-01：PR #11–#24 已合併，含六支冒煙全數結案、規格 v3.2／DESIGN v1.5 定稿與 Preflight V3 定版 `f429c984`；Wave 0 PR #25 已完成治理複審，Creator 已授權 ChatGPT 執行合併）。本頁是全專案的單一現況來源；細節見各規格與備忘錄。

## 一句話現況

DEMO-02 v2 修復版已完成其自身三道閘門與成片驗收；**M1 四集劇本已於 2026-12-01 全數 LOCKED，EP01 修正版獨立盲讀複核 PASS（Warn ×2）；v3 開拍前六支冒煙已全數結案並隨 PR #23 入庫（五支 PASS 附條件／註記／用途限定，SM-CAM-1 FAIL 不轉正、試點已移除，6/6 結案報告與盲測紀錄已齊全）；PR #24（`preflight_gate.py` v3 §9.3 六項硬閘、自測 103/103、`GATE_VERSION 2.4.1+v3.9.8`）已合併入 main（`f429c984`），啟動鏈階段 2 完成；專案下一階段為 PR #25（Wave 0）完成 main 整合後進入 Wave 1（OPT-01 方案 A → EP-01 重製分鏡包 Preflight → Gate A3／QC-D）；未生成正片、未發布任何內容**。不得把冒煙通過、劇本鎖稿或工具自測通過視為正式開拍許可。

## 已鎖定（不再重議）

| 項目 | 定版內容 | 日期 |
| :--- | :--- | :--- |
| 范蠡身分基準 | 以 Creator 本人照片生成的臉為 master；傷痕恆在**左**眉尾（master 圖為鏡像，生成時須改回） | 2026-11-27 |
| 范蠡聲線 | ElevenLabs Voice Design F・胸腔共鳴（eleven_v4、stability 0.65）；對白全面 TTS 化 | 2026-11-27 |
| 通路 | 完全獨立新帳號（IG＋Threads＋YT Shorts＋Personal Lab）；不掛 @chao.and.nao、不做 Collab | 2026-11-27 |
| 入場 Canon | 范蠡本人直接肉身穿越；沿用 2022-11-30 抵達日期，2022–2026 為現代前史 | 2026-11-30 |
| 現代落點與第一接觸 | 太湖南岸・湖州溇港水網；抵達當日由巡塘青年先發現並收留；2023 年取得現代法律登記身分為故事錨，行政細節與姓名未定 | 2026-12-01（ADR-016） |
| 影片／嘴型路由 | 一般鏡＝Flow Omni 1.2 Flash；嘴型採聲音先行，Wan2.2-S2V-14B 為主路線（SM-LIP-1 PASS 附條件），H3 原生對白為短句備援；草稿挑片與首尾幀銜接＝pi-H3 FL2VA 4-step（SM-H3-PI PASS 用途限定，不進對白線）；運鏡控制鏈 SM-CAM-1 FAIL 不轉正，正片運鏡回基線（固定機位＋關鍵幀 I2V＋剪輯節奏） | 2026-12-01 |
| SYS-01 呈現 | SYS-01 是 AI 的擬人化／具現化敘事形式；採平視、同一地平面、半透明形象，主要以剪輯切入表現。SM-8 載體測試 6/6 PASS，但原構圖已被 2026-11-28 導演定調取代 | 2026-11-30 |
| SYS-01 定妝 | Creator 豆包角色卡為基準（短鮑伯＋黑大衣＋紅圍巾）；9 張單視角無損裁切 PNG 與 `bible/anchors/SYS01.yaml` 已 LOCKED；專屬聲線仍待試聽拍板 | 2026-11-28 |
| Seedance | 只借鑑方法層，不列入生產存取；主力維持 H3 | 2026-11-28 |
| 三層心智架構 | 基底＝FANLI_MIND（DRAFT，待 Phase 2 盲測升 v1.0）／認知層＝ONE 框架（僅影響如何思考）／世界層＝丁元英視角（世界運作邏輯，非台詞聲音）；`MIND_LOAD_CONTRACT.md` 載入契約強制配套；不入 Canon | 2026-12-01（ADR-017） |
| 范蠡語言刻度與對白可讀性（方案 E） | 採納方案 E 為 EP04+ 寫作紀律（表層全白話・骨相留古意＋前置明牌＋雙向對撞翻譯＋對象雙語域＋SYS-01 雙軌分離；否決方案 B 師徒問答與 C1 AI 事後翻譯）；八二開重定為表層十成零解碼口語＋二分短句節奏與具象意象，雙禁現代／古裝黑話；**不溯及 LOCKED M1（EP00–EP03）**；`FANLI_MIND` 維持 DRAFT，須於本修訂落地後始啟動 Phase 2 盲測 | 2026-12-04（ADR-018） |

## 已完成管線實證（DEMO-02 v2 修復版，2026-11-28 全流程託管實跑）

- 三閘全過、零豁免：QC-0 preflight 抓到託管者自身 pack 的 2 處違規；QC-2 初檢打回 2 支 Take 1、重拍後簽核。
- 原 DEMO-02 六類 QC-D 失敗全數修復（臉/年齡漂移、服裝不連戲、傷痕跑邊、S4 青光消失、婦人站位、系統人像 AI 感）；收件方（Muse）抽幀複核屬實。
- 實測成本：每支 H3 四圖 clip 約 0.13–0.17 CU、Flow 鏡 12–15 點；DEMO-02 修復全程 0.83 CU＋60 Flow 點＋ElevenLabs 0 元、約 87 分鐘。
- v2 已實測規格：分鏡規格 **v2.4 FINAL**（`docs/STORYBOARD_SPEC_V2.md`）；`preflight_gate.py` 舊版自測 59/59→64/64 PASS、`diff_sheet_gen.py` 自測 15/15 PASS。這些數字不代表 v3 正片分鏡包已過閘。
- 已補齊缺口（2026-11-28）：`diff_sheet_gen.py` 多角色 `--anchors-dir` 與 `SYS01.yaml` 已接通；`casting/master/` 8 項暫存／禁用殘留已 move-only 歸檔；共用 48kHz `audio_lib/`（6 條 roomtone＋S00 出鞘 Foley）已就位；`docs/PROP_REGISTRY.md` 與 `docs/LOCATION_REGISTRY.md` 已建立。

## 待 Creator 拍板（發布迴路與其他製作硬閘）

1. **正式帳號名稱／ID**（新帳號建立）。
2. **EP01 正式開拍放行**：M1 劇本已 LOCKED、六支冒煙已結案、PR #24（Preflight V3）已入庫，但仍須完成 PR #25（Wave 0）main 整合、Wave 1 OPT-01 方案 A、專屬聲線等開拍前 Gate、EP-01 重製真實分鏡包 Preflight（Coverage＋V3 全過）、Gate A3 與 QC-D；不可因劇本鎖稿、冒煙結案或工具自測通過直接跳過。
3. **冒煙結案遺留三項裁示**（見 `SMOKE_V3_REPORT.md` §6）：SM-CAM-1 是否重試及單一變因選擇（深度 Large／14B／≤5 秒分段／H3 側線框控制）；`SM-SCENE-1` `key-c` 光向重合成或僅於正片提示明定；阿嶼痣側（右）側面檔是否補拍。
4. **舊分支清理授權**：已合併舊分支清點表見 `docs/production/BRANCH_INVENTORY_20261201.md`（唯讀盤點，實際刪除待 Creator 授權）。
5. 其他未決：范蠡現代姓名與公開身份；阿嶼與老漁民正式姓名及完整角色資料；2023 身分登記的具體行政程序；2022–2026 前史細節；獨立 Reviewer 人選；OUTFIT-03 正面圖傷痕偏淡是否補修正版。

## 資產位置

- 二進位資產（定裝圖、成片、總表圖、冒煙素材與 3D `scene.json`）不入 git：生產 VM `~/drama-line/`（`casting/master`、`demo01`、`demo02`、`demo02_v2`、`sm-card-1`、`sm-scene-1`、`lougang-scene.json`）與 Muse 工作區；清單見 `docs/ASSETS_MANIFEST.yaml`（v3）。
- 生產規格與紀錄以本 repo 為準（`docs/`＋`docs/production/`＋`docs/memos/`＋`scripts/`＋`tools/`＋`bible/`）。

## 下一步（啟動鏈階段，2026-12-01）

PR #23 已合併（`d7be06c`：六支冒煙結案＋規格 v3.2＋DESIGN v1.5）→ **PR #24 已合併（`f429c984`：Preflight V3 定版 103/103、`GATE_VERSION 2.4.1+v3.9.8`，啟動鏈階段 2 完成）** → **PR #25（Wave 0 `agy/wave0-sync-20261201`，OPT-03＋OPT-04 同步）已完成治理複審並獲授權合併**與 **Wave 1（OPT-01 方案 A，Creator 2026-12-01 核准定案）**：為固定機位鏡增設 `movement.motivation: "fixed_staging"`／顯式 `post_camera_motion`、以 `internal_event_sec[]` 滿足 `COVERAGE_DEAD_AIR`、並為 Wan S2V 增開合法路由分支 → 以 M1 鎖定劇本鑄造真實 EP-01 重製分鏡包並通過 Coverage＋V3 完整 Preflight → Gate A3 與 QC-D → Creator 開拍裁決。

## v3 工作流狀態（2026-12-01，PR #24 合併後）

- **規格與彙總已入庫（PR #23，`d7be06c`）**：`docs/production/WORKFLOW_V3.md`（v3.1）、`docs/production/STORYBOARD-SPEC-V3.md`（v3.2）、`docs/production/DESIGN-V15-AMENDMENT.md`（v1.5 修訂案定稿）、`docs/production/SMOKE_V3_REPORT.md`（六支冒煙彙總報告）。
- **六支冒煙全數結案（6/6 報告已齊全於 `docs/production/smoke-reports/`）**：
  - **SM-BLOCK-1**：PASS 附條件（`SM-BLOCK-1-REPORT.md`）——3D blockout 場景母資產制成立；灰盒幀不得直餵影片引擎，須先合成寫實關鍵幀並過 QC-1。
  - **SM-LIP-1**：PASS 附條件（`SM-LIP-1-REPORT.md`）——Wan2.2-S2V-14B 定案為主路線，LTX Dub-It 出局；須守首幀安定協議、禁 `--highvram` 與逐句 1.0x 人工 QC。
  - **SM-CARD-1**：PASS 附註記（`SM-CARD-1-REPORT.md`＋獨立盲測 `SM-CARD-1-BLIND.md`）——阿嶼 2022／2026 雙時期角色卡成立，身分錨為右臉頰小痣，零背景盲測 4/4 確認同一人；註記缺右側（痣側）側面檔與白板內容須於正片指定。
  - **SM-SCENE-1**：PASS 附 Warn（`SM-SCENE-1-REPORT.md`）——溇港 3D 場景包（`lougang-scene.json` 29 物件）三鏡全鏈通過 QC-S；Warn：`key-c` 光向讀感偏西待處置。
  - **SM-CAM-1**：**FAIL（本輪組態）**（`SM-CAM-1-REPORT.md`）——軌跡跟隨成立但保真軸失敗，**不轉正**且試點 profile 已整包移除；正片運鏡回基線（固定機位＋關鍵幀 I2V＋剪輯節奏），重試待 Creator 裁示。
  - **SM-H3-PI**：PASS 用途限定（`SM-H3-PI-REPORT.md`）——pi-H3 FL2VA（預設 4-step）列草稿挑片與首尾幀銜接正式路線（加速 3.6–3.7×），不進對白線。
- **Preflight Gate v3（PR #24 已合併，`f429c984`）**：`tools/preflight_gate.py` §9.3 六項硬閘（含 `V3_VIDEO_REF_FPS` 24.0fps＋17k+5 死鎖）與四輪審查補遺已入庫定版（報告見 `docs/production/PREFLIGHT_V3_REPORT.md`、實測全錄見 `docs/production/PREFLIGHT_V3_SELFTEST.log`），內建自測 **103/103 PASS**（`GATE_VERSION 2.4.1+v3.9.8`），啟動鏈階段 2 完成；PR #25 已完成治理複審並獲授權合併；main 整合後進入 Wave 1 實施 OPT-01 方案 A。
- **唯讀同步檢查工具**：Wave 0 新增 `tools/doc_sync_check.py`（零寫入檢查版本一致、6/6 冒煙報告、git 衛生與 YAML 語法）。
- **混合公式**：`docs/production/HYBRID_FORMULA_V1.md` 已由 Creator 核准（ACCEPTED），規範 105 秒節拍與每集規則；`SCRIPT_FORMULA_V1.md` 原有智識爽點、能力邊界與校正鉤契約仍按文件層級使用。
- **第一季劇情框架**：`docs/production/STORY_FRAMEWORK_V1.md` 為 ACCEPTED 劇情基準，但不等於 Canon；第一季 24 集，M3＝EP13–18、M4＝EP19–20、M5＝EP22–24，EP21 功能待定。
- **M1 入庫與鎖稿狀態**：四集正稿已在 `scripts/`，最終閘門紀錄見 `docs/production/GATE_REPORT_M1_v1.md`；四份現行版本均標示 LOCKED。鎖稿批次來源 commit：`12a48bdacb7097d650504358c3d73d822110a770`；EP01 v2 修正版獨立盲讀複核 PASS（Warn ×2）。素材線只准引用 main 上、閘門報告列出的四份鎖定版本。
- EP01 v1（含 `docs/memos/EP01_PRODUCTION_WORKFLOW.md` 與 `ASSETS_MANIFEST.yaml` 標記封存之 v1 資產）封存為學習件；EP01 v2 是現行 LOCKED 正稿。**LOCKED 僅代表劇本版本鎖定，不代表全季開拍、發布或其他技術 Gate 通過。**

## 寫作與心智基線同步（2026-12-04，ADR-018）

- **採納方案 E（EP04+ 寫作紀律）**：Creator 於 2026-12-04 核准 `ADR-018`（指示「先打好基礎」「現階段後期影片部分先不管、用舊有的」），採納方案 E（表層全白話・骨相留古意＋前置明牌＋雙向對撞翻譯＋對象雙語域＋SYS-01 雙軌分離），明確否決方案 B（師徒問答）與 C1（SYS-01 事後翻譯）。
- **M1 鎖稿與現階段影片產線不動**：ADR-018 嚴格向前適用於 EP04+、第一季中後段、第二季及人設短評；LOCKED M1 四集（EP00–EP03）劇本、TTS 與現階段後期影片產線維持原狀。
- **Phase 2 盲測執行順序**：`FANLI_MIND` 維持 `DRAFT` 狀態；須待本批 §6 基礎修訂（`FANLI_MIND_SPEC_v0.1_DRAFT.md` §2/§6、`FANLI_MIND.yaml`、`FANLI_MIND_PROMPT.md`、`FANLI_MIND_EXAMPLES.yaml` v0.2.1-calibrated、`GATE_M_CHECKLIST.md`、`HYBRID_FORMULA_V1.md` §4）落地後，再啟動 Phase 2 盲測，達 §4.4 門檻並經 Creator 最終鎖定後方升 v1.0。

## Canon 修訂（2026-12-01）

- 范蠡：春秋時代本人直接肉身穿越，非轉世、附身或現代青年恢復前世記憶。
- 抵達時間：2022-11-30；落點已接受為太湖南岸・湖州溇港水網（吳興區幻溇村一帶）；第一接觸者為先發現並收留他的巡塘青年。
- ADR-016 已接受並入庫；2023 年取得現代法律登記身分是故事錨，但姓名、公開身份與具體行政路徑仍待定。浙江浙政辦發〔2016〕86 號可作政策參照，不能把尋親公告或 DNA 零比對當作所有案件的必經事實。
- AI：這個時代普及的系統；SYS-01 是擬人化呈現，不是獨立超自然存在。
- M3 集數：EP13–18（13–15 引爆與陷落、16 真輸、17–18 付代價與重構）；M4 EP19–20；EP21 轉場功能待定。
- 分支整合：PR #11–#24 均已合併 `main`（含 PR #14 落點與共同依據、#15 劇情框架、#12 混合公式、#11/#19/#20 M1 劇本與鎖稿、#22 差異壓力測試研究卡、#23 六支冒煙結案與規格 v3.2、#24 Preflight V3 定版 `f429c984`）；PR #25（Wave 0 OPT-03/04）治理複審已完成，Creator 已授權 ChatGPT 執行合併。劇本入庫不等於定稿；定稿狀態依閘門報告與 Creator 鎖稿為準。
