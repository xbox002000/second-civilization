# 專案現況總表（PROJECT STATUS）

最後更新：2026-12-01（PR #11／#12／#14／#15 已合併；落點、Canon、ADR-016、M1 劇本與閘門紀錄同步）。本頁是全專案的單一現況來源；細節見各規格與備忘錄。

## 一句話現況

DEMO-02 v2 修復版已完成其自身三道閘門與成片驗收；**v3.1 工作流已更新；六項冒煙測試中，SM-LIP-1 與 SM-BLOCK-1 為 PASS 附條件（報告已入 repo）；M1 四集劇本已於 2026-12-01 全數 LOCKED，EP01 修正版獨立盲讀複核 PASS（Warn ×2）；SM-CARD-1 與 SM-SCENE-1 已放行、待執行；未發布任何內容**。不得把個別冒煙通過視為 v3 全鏈已驗證，也不得把劇本鎖稿視為全線開拍許可。

## 已鎖定（不再重議）

| 項目 | 定版內容 | 日期 |
| :--- | :--- | :--- |
| 范蠡身分基準 | 以 Creator 本人照片生成的臉為 master；傷痕恆在**左**眉尾（master 圖為鏡像，生成時須改回） | 2026-11-27 |
| 范蠡聲線 | ElevenLabs Voice Design F・胸腔共鳴（eleven_v4、stability 0.65）；對白全面 TTS 化 | 2026-11-27 |
| 通路 | 完全獨立新帳號（IG＋Threads＋YT Shorts＋Personal Lab）；不掛 @chao.and.nao、不做 Collab | 2026-11-27 |
| 入場 Canon | 范蠡本人直接肉身穿越；沿用 2022-11-30 抵達日期，2022–2026 為現代前史 | 2026-11-30 |
| 現代落點與第一接觸 | 太湖南岸・湖州溇港水網；抵達當日由巡塘青年先發現並收留；2023 年取得現代法律登記身分為故事錨，行政細節與姓名未定 | 2026-12-01（ADR-016） |
| 影片／嘴型路由 | 一般鏡＝Flow Omni 1.2 Flash；嘴型採聲音先行，Wan S2V 為主路線（SM-LIP-1 PASS 附條件），H3 原生對白為短句備援；運鏡深度控制鏈仍待 SM-CAM-1 放行與驗證 | 2026-11-30 |
| SYS-01 呈現 | SYS-01 是 AI 的擬人化／具現化敘事形式；採平視、同一地平面、半透明形象，主要以剪輯切入表現。SM-8 載體測試 6/6 PASS，但原構圖已被 2026-11-28 導演定調取代 | 2026-11-30 |
| SYS-01 定妝 | Creator 豆包角色卡為基準（短鮑伯＋黑大衣＋紅圍巾）；9 張單視角無損裁切 PNG 與 `bible/anchors/SYS01.yaml` 已 LOCKED；專屬聲線仍待試聽拍板 | 2026-11-28 |
| Seedance | 只借鑑方法層，不列入生產存取；主力維持 H3 | 2026-11-28 |

## 已完成管線實證（DEMO-02 v2 修復版，2026-11-28 全流程託管實跑）

- 三閘全過、零豁免：QC-0 preflight 抓到託管者自身 pack 的 2 處違規；QC-2 初檢打回 2 支 Take 1、重拍後簽核。
- 原 DEMO-02 六類 QC-D 失敗全數修復（臉/年齡漂移、服裝不連戲、傷痕跑邊、S4 青光消失、婦人站位、系統人像 AI 感）；收件方（Muse）抽幀複核屬實。
- 實測成本：每支 H3 四圖 clip 約 0.13–0.17 CU、Flow 鏡 12–15 點；DEMO-02 修復全程 0.83 CU＋60 Flow 點＋ElevenLabs 0 元、約 87 分鐘。
- v2 已實測規格：分鏡規格 **v2.4 FINAL**（`docs/STORYBOARD_SPEC_V2.md`）；`preflight_gate.py` 舊版自測 59/59 PASS、`diff_sheet_gen.py` 自測 15/15 PASS。這些數字不代表 v3 規格已落地。
- 已補齊缺口（2026-11-28）：`diff_sheet_gen.py` 多角色 `--anchors-dir` 與 `SYS01.yaml` 已接通；`casting/master/` 8 項暫存／禁用殘留已 move-only 歸檔；共用 48kHz `audio_lib/`（6 條 roomtone＋S00 出鞘 Foley）已就位；`docs/PROP_REGISTRY.md` 與 `docs/LOCATION_REGISTRY.md` 已建立。

## 待 Creator 拍板（發布迴路與其他製作硬閘）

1. **正式帳號名稱／ID**（新帳號建立）。
2. **EP01 正式開拍放行**：M1 劇本已 LOCKED，但仍須完成專屬聲線等獨立開拍前 Gate、v3 preflight 與 QC-D；不可因劇本鎖稿直接跳過。
3. 其他未決：范蠡現代姓名與公開身份；阿嶼與老漁民正式姓名及完整角色資料；2023 身分登記的具體行政程序；2022–2026 前史細節；獨立 Reviewer 人選；OUTFIT-03 正面圖傷痕偏淡是否補修正版。

## 資產位置

- 二進位資產（定裝圖、成片、總表圖）不入 git：生產 VM `~/drama-line/`（casting/master、demo01、demo02、demo02_v2）與 Muse 工作區；清單見 `docs/ASSETS_MANIFEST.yaml`。
- 生產規格與紀錄以本 repo 為準（docs/＋docs/memos/＋tools/＋bible/）。

## 下一步（進行中）

落點決策已同步至 Canon／時間線／ADR-016 → M3 範圍統一至 EP13–18，M4 為 EP19–20，EP21 轉場待定 → M1 四集已 LOCKED、EP01 複核 PASS（Warn ×2）→ SM-CARD-1（阿嶼跨時期角色卡）與 SM-SCENE-1（湖州溇港蟹塘／船棚場景包）已放行待執行；本兩項測試完成後依證據更新狀態，另持續補齊 2022–2026 前史。


## v3 工作流狀態（2026-12-01）

- `docs/production/WORKFLOW_V3.md` 已更新至 v3.1；`docs/production/STORYBOARD-SPEC-V3.md` 已同步；`docs/production/SMOKE_RUNBOOK_V3.md` 已新增六項測試流程。
- 六項冒煙測試：SM-LIP-1、SM-CAM-1、SM-SCENE-1、SM-CARD-1、SM-BLOCK-1、SM-H3-PI。
- **SM-LIP-1**：Wan S2V 主路線 PASS 附條件；結案報告已入 `docs/production/smoke-reports/SM-LIP-1-REPORT.md`。實際影片與部分二進位證據仍存生產工作區。
- **SM-BLOCK-1**：3D blockout 場景資產制 PASS 附條件；結案報告已入 `docs/production/smoke-reports/SM-BLOCK-1-REPORT.md`。灰盒幀不得直餵影片引擎，須先合成寫實關鍵幀並 QC。
- **SM-CARD-1**：READY／已放行待執行——阿嶼 2022 青年與 2026 成年同一人物角色卡。**SM-SCENE-1**：READY／已放行待執行——湖州溇港蟹塘／船棚場景包，採固定機位，不代替 SM-CAM-1。兩項均尚未實跑，不能標 PASS。
- **SM-CAM-1**：仍待 Creator 另行放行與執行；**SM-H3-PI**：待執行／驗證。
- `preflight_gate.py` 尚需依 v3 §9 增修；完成前新增硬閘以人工檢查執行。
- **混合公式**：`docs/production/HYBRID_FORMULA_V1.md` 已由 Creator 核准（ACCEPTED），規範 105 秒節拍與每集規則；`SCRIPT_FORMULA_V1.md` 原有智識爽點、能力邊界與校正鉤契約仍按文件層級使用。
- **第一季劇情框架**：`docs/production/STORY_FRAMEWORK_V1.md` 為 ACCEPTED 劇情基準，但不等於 Canon；第一季 24 集，M3＝EP13–18、M4＝EP19–20、M5＝EP22–24，EP21 功能待定。
- **M1 入庫與鎖稿狀態**：四集正稿已在 `scripts/`，最終閘門紀錄見 `docs/production/GATE_REPORT_M1_v1.md`；四份現行版本均標示 LOCKED。鎖稿批次來源 commit：`12a48bdacb7097d650504358c3d73d822110a770`；EP01 v2 修正版獨立盲讀複核 PASS（Warn ×2）。素材線只准引用 main 上、閘門報告列出的四份鎖定版本。
- EP01 v1 封存為學習件；EP01 v2 是現行 LOCKED 正稿。**LOCKED 僅代表劇本版本鎖定，不代表全季開拍、發布或其他技術 Gate 通過。**

## Canon 修訂（2026-12-01）

- 范蠡：春秋時代本人直接肉身穿越，非轉世、附身或現代青年恢復前世記憶。
- 抵達時間：2022-11-30；落點已接受為太湖南岸・湖州溇港水網（吳興區幻溇村一帶）；第一接觸者為先發現並收留他的巡塘青年。
- ADR-016 已接受並入庫；2023 年取得現代法律登記身分是故事錨，但姓名、公開身份與具體行政路徑仍待定。浙江浙政辦發〔2016〕86 號可作政策參照，不能把尋親公告或 DNA 零比對當作所有案件的必經事實。
- AI：這個時代普及的系統；SYS-01 是擬人化呈現，不是獨立超自然存在。
- M3 集數：EP13–18（13–15 引爆與陷落、16 真輸、17–18 付代價與重構）；M4 EP19–20；EP21 轉場功能待定。
- 分支整合：PR #14（落點與共同依據）、#15（劇情框架）、#12（混合公式）、#11（M1 劇本與閘門紀錄）均已合併 main。劇本入庫不等於定稿；定稿狀態依閘門報告與 Creator 鎖稿為準。
