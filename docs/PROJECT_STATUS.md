# 專案現況總表（PROJECT STATUS）

最後更新：2026-12-08（**ADR-021 小說台灣線 A1 拍板入法與 TW-4 第一棒落地**：Creator 拍板台灣線四項開關全照推薦［TW-1＝A1 全量公開、TW-2＝A 首發僅開 CxC／Penana 後議、TW-3＝A 開書核准後已鎖稿授權按排程自動發布、TW-4＝A Ch.4–5 定稿後 Ch.1–5 轉繁入 `tw-master/`、Ch.6 起直寫繁體］，`SOURCE_OF_TRUTH.md` 升格 v1.3 納入雙版本 SSOT 路徑；小說進度已推進至 **Ch.4–5 Rev1 完成待冷讀複核、Ch.1–5 轉繁入 `docs/novel/tw-master/vol1/`（原簡體歸檔 `docs/novel/archive/legacy-cn-drafts-20261207/` 標 `SUPERSEDED`）、Ch.6 繁體首寫草稿入 `tw-master/vol1/` 待冷讀**，Hotspot Pool W50 首班 `HS-2026W50-001~003` 已入庫；2026-12-06 基礎層收尾入法總包已落地［ADR-017 增補、`ADR-019`、`ADR-020`、`FANLI_MIND` v1.0-LOCKED、程長樂 `CHAR-N01`、D2 細綱］，EP-01 組裝仍依 2026-12-06 裁示暫擱置）。本頁是全專案的單一現況來源；細節見各規格與備忘錄。

## 一句話現況

**小說台灣線 A1 方案已拍板入法（2026-12-08，`ADR-021`），Ch.1–5 已轉繁入 `tw-master/` 並完成 Ch.6 繁體首寫草稿，正推進存稿至 18 章開連載**：Creator 拍板台灣線以自有站 `novel.rocki.org`（主）＋CxC（輔）全量公開先行、全程現金支出 `$0`、`SOURCE_OF_TRUTH` 升格 **v1.3** 確立 `docs/novel/tw-master/` 為繁體母本唯一真相源（`docs/novel/cn-mainland/` 為自動產出衍生版）。小說目前已完成 Ch.1–3 黃金三章 Rev1（PR #37/#38）、Ch.4–5 獨立冷讀與 Rev1 修訂（待冷讀複核）、**Ch.1–5 全文轉繁入 `docs/novel/tw-master/vol1/`**（原簡體稿歸檔 `docs/novel/archive/legacy-cn-drafts-20261207/` 標 `SUPERSEDED`），並完成 **Ch.6 繁體首寫草稿**（待冷讀），後續續寫繁體衝刺至 **18 章（~5.4 萬字）** 鎖版啟動台灣線開連載（隨後於 W7 達 **35–45 章** 銜接 `ADR-020` 大陸開書硬閘）。基礎層治理與心智定版（`FANLI_MIND v1.0-LOCKED`、`ADR-019`、`ADR-020`、`MIND_LOAD_CONTRACT` v1.1、W50 熱點池 `HS-2026W50-001~003`）均已就位；`skills/feng-dao-perspective/` 仍待 Muse 淨本抽核升 v0.2（PENDING）；影視端 EP-01 維持暫緩組裝；**LOCKED M1 四集劇本本文一字未動；未發布任何內容、未簽約、未花錢**。

## 小說台灣線（2026-12-08，ADR-021）

- **拍板狀態**：**方案已拍板入法（`ADR-021`，2026-12-08 Creator 拍板）**，四項開關全照推薦：`TW-1＝A1`（`novel.rocki.org`＋CxC 全量公開，放棄起點／番茄盲投首發約、改以實測數據談簡體分區授權或護航自有退路）、`TW-2＝A`（首發僅開 CxC，Penana 視 W4 樣本需求後議）、`TW-3＝A`（開書閘一次性核准後，已鎖定卷一正稿授權 Muse 按週一／三／五 20:00 排程自動發布）、`TW-4＝A`（Ch.4–5 定稿後 Ch.1–5 批次轉繁入 `tw-master/`、原簡體歸檔 `archive/` 標 `SUPERSEDED`，Ch.6 起直寫繁體）。全程現金支出 **$0**；永久排除 KadoKado（§7.4 優先出版議約權）、排除鏡文學與 POPO。
- **雙版本 SSOT 與基建**：`docs/novel/tw-master/` 為繁體母本唯一真相源、`docs/novel/cn-mainland/` 為由 `tools/novel_tw2cn.py`（OpenCC＋`glossary_tw2cn.yaml`＋`DELTA_REGISTRY.yaml`）自動產出並過 6 項機檢之衍生版（禁直接改寫大陸版）。待建置 `novel.rocki.org` 靜態站生成器＋零 Cookie 遙測 Worker（9.3h，$0）與雙版本轉換／Lint 流水線。
- **目前進度與開連載門檻**：**Ch.1–5 已依 TW-4 轉繁入 `docs/novel/tw-master/vol1/`**（原簡體稿移置 `docs/novel/archive/legacy-cn-drafts-20261207/` 標 `SUPERSEDED`）；其中 **Ch.4–5 Rev1 已依獨立冷讀三卡點修訂完成、待冷讀複核**；**Ch.6 繁體首寫草稿已寫入 `docs/novel/tw-master/vol1/CH06.md`（待冷讀，本輪皆為草稿未鎖版）**。後續以 **6–8 章／週** 推進 Ch.7–18 繁體起草與冷讀鎖版，滿 **18 章（~5.4 萬字）鎖版**始開連載（首發一次上 Ch.1–3，常態週更 3 章；存稿警戒線 綠 ≥15／黃 9–14／紅 ≤6 章，嚴禁跳過冷讀閘）。
- **45 天驗證與大陸線銜接**：台灣線開書後跑滿 **45 天（Ch.1–21，Day 14 早篩＋Day 45 結算）** 檢核 K1–K8 完讀／追讀／轉換指標，同步於 W7 累計達 **35–45 章（10–12 萬字）** 總存稿，將實測數據與 `cn-mainland/` 脫敏正稿送 Creator 走 `ADR-020` 大陸開書與簽約硬閘。
- **上線前必核銷之「未查證項」**：① CxC 站內《服務條款》與《開店服務條款》逐字原文（開舖上架硬閘前必由 Creator 親核）；② Penana《Terms of Service》`sublicensable` 條文原文（僅於 W4+ 啟用前核銷）；③ 起點／番茄對台灣繁體先發作品之簡體分區簽約現行政策（於 W6–W7 大陸硬閘前實查）。

## 已鎖定（不再重議）

| 項目 | 定版內容 | 日期 |
| :--- | :--- | :--- |
| 范蠡身分基準 | 以 Creator 本人照片生成的臉為 master；傷痕恆在**左**眉尾（master 圖為鏡像，生成時須改回） | 2026-11-27 |
| 范蠡聲線 | ElevenLabs Voice Design F・胸腔共鳴（eleven_v4、stability 0.65）；對白全面 TTS 化 | 2026-11-27 |
| 通路 | 完全獨立新帳號（IG＋Threads＋YT Shorts＋Personal Lab）；不掛 @chao.and.nao、不做 Collab | 2026-11-27 |
| 入場 Canon | 范蠡本人直接肉身穿越；沿用 2022-11-30 抵達日期，2022–2026 為現代前史 | 2026-11-30 |
| 現代落點與第一接觸 | 太湖南岸・湖州溇港水網；抵達當日由巡塘青年 **何家嶼（阿嶼）** 先發現並收留，與其父退休漁民 **何根生** 構成最初庇護；2023 年取得現代法律登記身分「**范立平**」（原暫名林既明 `SUPERSEDED`），具體行政程序細節仍維持未定紅線 | 2026-12-01（ADR-016）／2026-12-06 姓名同步（ADR-020） |
| 影片／嘴型路由 | 一般鏡＝Flow Omni 1.2 Flash；嘴型採聲音先行，Wan2.2-S2V-14B 為主路線（SM-LIP-1 PASS 附條件），H3 原生對白為短句備援；草稿挑片與首尾幀銜接＝pi-H3 FL2VA 4-step（SM-H3-PI PASS 用途限定，不進對白線）；運鏡控制鏈 SM-CAM-1 FAIL 不轉正，正片運鏡回基線（固定機位＋關鍵幀 I2V＋剪輯節奏） | 2026-12-01 |
| SYS-01 呈現 | SYS-01 是 AI 的擬人化／具現化敘事形式；採平視、同一地平面、半透明形象，主要以剪輯切入表現。SM-8 載體測試 6/6 PASS，但原構圖已被 2026-11-28 導演定調取代 | 2026-11-30 |
| SYS-01 定妝與聲線 | Creator 豆包角色卡為基準（短鮑伯＋黑大衣＋紅圍巾）；9 張單視角無損裁切 PNG 與 `bible/anchors/SYS01.yaml` 已 LOCKED；聲線 C・甜美沉穩（`bible/voices/SYS01.yaml`）已 LOCKED | 2026-11-28／2026-12-02 |
| Seedance | 只借鑑方法層，不列入生產存取；主力維持 H3 | 2026-11-28 |
| FANLI_MIND 人格資產 | 2026-12-04 Phase 2 盲測 Creator 投票 **8/8 PASS**、四維均分全 ≥4.0、紅線零失誤；`bible/fanli-mind/` 正式由 DRAFT 升格 **v1.0-LOCKED**；PROMPT 模組加註 Q5 Warn（「代價承擔者可推論、不得斷言包外事實狀態」） | 2026-12-06 |
| 三層心智架構（含 Package A 增補） | 基底＝`FANLI_MIND`（**v1.0-LOCKED**）／認知層＝ONE 框架／世界層細分為 **`WORLD-MARKET`（丁元英）** 與 **`WORLD-INSTITUTION`（馮道）** 分域路由；`MIND_LOAD_CONTRACT.md` **v1.1** 強制配套（單集單子層上限、防小馮道化、≥70% 丁層常態、Gate M 反小馮道化抽查）；`skills/feng-dao-perspective/` 入庫 **PENDING**（待 Muse 淨本抽核升 v0.2） | 2026-12-01（ADR-017）／2026-12-06 增補 |
| 范蠡語言刻度與對白可讀性（方案 E） | 採納方案 E 為 EP04+ 寫作紀律（表層全白話・骨相留古意＋前置明牌＋雙向對撞翻譯＋對象雙語域＋SYS-01 雙軌分離；否決方案 B 師徒問答與 C1 AI 事後翻譯）；八二開重定為表層十成零解碼口語＋二分短句節奏與具象意象，雙禁現代／古裝黑話；**不溯及 LOCKED M1（EP00–EP03）** | 2026-12-04（ADR-018） |
| 真名與真實企業具名規則 | 三分層（Tier 1 新聞附源／Tier 2 場外變盤三無圍欄／Tier 3 嚴禁登場）＋真實企業反派禁令＋小說禁寫在世真人內心戲與幕後動機＋原話不偷渡推論＋已故人物百年三區＋大陸平台脫敏；植入 `EDITORIAL_POLICY.md` 與 Gate M `RN-01` | 2026-12-06（ADR-019） |
| 雙速同源架構與三硬閘治理 | 小說先行快軌（3–4 章＝1 局棋、否決 105s 節拍 1:1、2022 溇港黃金三章開篇、存稿 35–45 章開書）× 影視精選慢軌（12–16 集旗艦，B1 後暫停 EP07+ 等 30 天數據）；`SOURCE_OF_TRUTH` v1.2 確立小說卷鎖定正稿為劇情真相第一表達；**Creator 硬閘收斂至三項（對外發布／平台簽約／花錢）** | 2026-12-06（ADR-020） |
| 核心人物正式姓名（D3）與程長樂（Package B） | **范立平**（范蠡 2023 法律名，原林既明 `SUPERSEDED`）、**何家嶼**（阿嶼）、**沈致清**（操盤手，原沈聿 `SUPERSEDED`）、**周德明**（老周）、**何根生**（老漁民）、**吳秉鈞**（夫差資本主）；功能位（平台經理／趙處／客服等）不賦全名；小說延伸角 **`CHAR-N01` 程長樂**（馮道原型，Ch.19 首秀、非承重牆、FD-03 S1 零預留、FD-05 S2 數據閘）轉 **`ACTIVE_IN_NOVEL`** | 2026-12-06（ADR-020） |
| M3 拆批、EP21 定案與丁元英原型裁決 | M3 拆為 **M3a（EP13–15）／M3b（EP16–18）**；EP21 定案**方案 A「范蠡 × 沈致清季終前正面對坐」**（歸 B6，排除馮道 FD-04）；**丁元英原型第一季否決實體化**，改採替代三招（沈致清雙交鋒＋SYS-01 偽對等＋何家嶼成長線），重構版「前代規則建築師」留待第二季勾踐線 | 2026-12-06（ADR-020／丁案存檔） |
| 熱點候選池（D8） | `docs/hotspot-pool/POOL_INDEX.md` 骨架就位（L1/雙 L2 門檻、Bucket A/B、殼核分離＋S1/S2/S3、敏感三燈＋`mainland_novel_safe` 前移收件閘、三欄轉換橋）；週一 16:00 初掃＋週二抽驗（≤90 分／週，Creator 0 固定負擔），首批 `HS-2026W50-001~003` 待 12-07 首班填入 | 2026-12-06（ADR-020） |
| 導演規則 v1（分鏡規格 v3 導演層增補） | `docs/production/STORYBOARD-SPEC-V3-DIRECTOR-ADDENDUM.md`（編號 `DIRECTOR-RULES-v1`，§6 入法；12 條 QC 硬規則含 6a＋QC 逐項清單 8 項；只管關鍵幀生成、預演與 QC 判準，不動 LOCKED 劇本、不改分集、不碰影片層，未納入 2026-11-27 工程備忘）；**生效點＝下一批關鍵幀／預演 QC 起適用，不追溯 EP-01 已 QC 通過的 59 鏡** | 2026-12-06（Creator 核准） |
| 小說台灣線 A1 與雙版本治理 | 主通路 `novel.rocki.org`（Cloudflare R2＋零 Cookie 遙測 Worker，$0）＋輔助通路 CxC（核銷條款後開，Penana 後議）；永久排除 KadoKado、排除鏡文學／POPO；TW-1＝A1／TW-2＝A／TW-3＝A／TW-4＝A 全照推薦；`docs/novel/tw-master/` 為繁體母本唯一真相源、`docs/novel/cn-mainland/` 為自動產出衍生版；18 章開連載（週更 3 章）跑 45 天驗證，W7 滿 35–45 章銜接大陸硬閘 | 2026-12-08（ADR-021） |

## 已完成管線實證（DEMO-02 v2 修復版，2026-11-28 全流程託管實跑）

- 三閘全過、零豁免：QC-0 preflight 抓到託管者自身 pack 的 2 處違規；QC-2 初檢打回 2 支 Take 1、重拍後簽核。
- 原 DEMO-02 六類 QC-D 失敗全數修復（臉/年齡漂移、服裝不連戲、傷痕跑邊、S4 青光消失、婦人站位、系統人像 AI 感）；收件方（Muse）抽幀複核屬實。
- 實測成本：每支 H3 四圖 clip 約 0.13–0.17 CU、Flow 鏡 12–15 點；DEMO-02 修復全程 0.83 CU＋60 Flow 點＋ElevenLabs 0 元、約 87 分鐘。
- v2 已實測規格：分鏡規格 **v2.4 FINAL**（`docs/STORYBOARD_SPEC_V2.md`）；`preflight_gate.py` 舊版自測 59/59→64/64 PASS、`diff_sheet_gen.py` 自測 15/15 PASS。這些數字不代表 v3 正片分鏡包已過閘。
- 已補齊缺口（2026-11-28）：`diff_sheet_gen.py` 多角色 `--anchors-dir` 與 `SYS01.yaml` 已接通；`casting/master/` 8 項暫存／禁用殘留已 move-only 歸檔；共用 48kHz `audio_lib/`（6 條 roomtone＋S00 出鞘 Foley）已就位；`docs/PROP_REGISTRY.md` 與 `docs/LOCATION_REGISTRY.md` 已建立。

## 待 Creator 拍板（僅限三道硬閘：對外發布／平台簽約／花錢，ADR-020 D9）

> 依 2026-12-05 授權與 `ADR-020`（D9），原核心人物正式姓名（D3）、M3 拆批與 EP21（D5）、真名規則（D4）、小說先行立項（D2）、熱點池五修正（D8）與馮道 Package A/B 均已委任定案結案。目前仍歸 Creator 親自把關之硬閘僅餘三類：

1. **【對外發布硬閘】正式帳號建立與 EP-01 成片終審發布**：獨立新帳號名稱／ID，以及日後重啟 EP-01 組裝完片後之 QC-D 終審與上架動作（目前依 2026-12-06 裁示先完善基礎層、EP-01 組裝暫擱置）。
2. **【平台簽約＋發布硬閘】小說台灣線開書首發與大陸線防賣斷簽約（ADR-021／ADR-020 D6）**：
   - **台灣線開書硬閘（W3 末，滿 18 章）**：CxC 站內《服務條款》與《開店服務條款》逐字原文核銷＋台灣線開書首發總包（`novel.rocki.org` 上線＋CxC 開舖＋Ch.1–3 首發＋Threads 開書串文）由 Creator 親核放行（放行後已鎖定卷一正稿依 `TW-3＝A` 授權 Muse 按週一／三／五排程自動發布）。
   - **大陸線開書與簽約硬閘（W8–W9，滿 35–45 章＋台灣線 45 天驗證結算）**：完成起點／番茄簡體分區簽約政策與 D6 六項紅線核查後，送 Creator 親裁談判簡體分區授權或切換自有退路（影視／短劇改編權為一票否決項）。
3. **【花錢硬閘】任何突破零現金支出之費用**：含日後付費算力、工具訂閱或第二季升格新角資產預算。
4. **內部待辦（非 Creator 硬閘，由 Muse／agy 逕行收尾）**：
   - `skills/feng-dao-perspective/` 蒸餾包入庫（**PENDING**：待 Muse 完成《新五代史》卷 54 淨本 ctext 抽核升 v0.2 後另案補入 `skills/` 與 `skills/README.md`）。
   - 小說台灣線推進（ADR-021）：Ch.4–5 Rev1、Ch.1–5 轉繁入 `docs/novel/tw-master/vol1/`（原簡體歸檔 `docs/novel/archive/legacy-cn-drafts-20261207/` 標 `SUPERSEDED`）與 Ch.6 繁體首寫草稿已完成（待冷讀複核與鎖版）→ 續以繁體起草 Ch.7–18 並過冷讀推至 18 章鎖版；同步建置 `novel-webgen/build.py`＋零 Cookie 遙測 Worker 與 `tools/novel_tw2cn.py`／`tools/novel_lint.py` 流水線。
   - Hotspot Pool W50 首班 `HS-2026W50-001~003` 已入庫（PR #41/#42），續按每週一 16:00 節奏滾動維護。
   - 仍保留為 TBD（不可擅補）之設定：2023 法律身分登記具體行政程序、范立平對外公開身份細節、2022–2026 前史逐年事件；舊分支清理授權（`docs/production/BRANCH_INVENTORY_20261201.md`）；冒煙遺留三項（`SMOKE_V3_REPORT.md` §6）。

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
- **第一季劇情框架**：`docs/production/STORY_FRAMEWORK_V1.md` 為 ACCEPTED 劇情基準，但不等於 Canon；第一季 24 集，依 2026-12-05／ADR-020 補註：M3 拆為 M3a（EP13–15）／M3b（EP16–18）、M4＝EP19–20、EP21 定案為方案 A「范蠡 × 沈致清季終前正面對坐」（歸 B6）、M5＝EP22–24。
- **M1 入庫與鎖稿狀態**：四集正稿已在 `scripts/`，最終閘門紀錄見 `docs/production/GATE_REPORT_M1_v1.md`；四份現行版本均標示 LOCKED。鎖稿批次來源 commit：`12a48bdacb7097d650504358c3d73d822110a770`；EP01 v2 修正版獨立盲讀複核 PASS（Warn ×2）。素材線只准引用 main 上、閘門報告列出的四份鎖定版本。
- EP01 v1（含 `docs/memos/EP01_PRODUCTION_WORKFLOW.md` 與 `ASSETS_MANIFEST.yaml` 標記封存之 v1 資產）封存為學習件；EP01 v2 是現行 LOCKED 正稿。**LOCKED 僅代表劇本版本鎖定，不代表全季開拍、發布或其他技術 Gate 通過。**

## 寫作與心智基線同步（2026-12-04，ADR-018）

- **採納方案 E（EP04+ 寫作紀律）**：Creator 於 2026-12-04 核准 `ADR-018`（指示「先打好基礎」「現階段後期影片部分先不管、用舊有的」），採納方案 E（表層全白話・骨相留古意＋前置明牌＋雙向對撞翻譯＋對象雙語域＋SYS-01 雙軌分離），明確否決方案 B（師徒問答）與 C1（SYS-01 事後翻譯）。
- **M1 鎖稿與現階段影片產線不動**：ADR-018 嚴格向前適用於 EP04+、第一季中後段、第二季及人設短評；LOCKED M1 四集（EP00–EP03）劇本、TTS 與現階段後期影片產線維持原狀。
- **Phase 2 盲測與 v1.0-LOCKED 鎖版（2026-12-06 完成）**：2026-12-04 Phase 2 盲測 Creator 投票 **8/8 PASS**、四維均分全 ≥4.0、紅線零失誤；`bible/fanli-mind/`（SPEC、YAML、PROMPT［加註 Q5 Warn］、EXAMPLES 19 組）正式升格為 **`v1.0-LOCKED`**；`GATE_M_CHECKLIST.md` 增補 `MIND_LOAD_CONTRACT.md` v1.1 反小馮道化抽查與 `ADR-019` `RN-01` 真名合規檢核（不動 M1–M5 與評分卡 v2）。正式解鎖 EP04–06 劇本、小說先行線 Ch.1–3 黃金三章與《范蠡觀局》短評起草（對外首發仍守發布硬閘）。

## Canon 修訂（2026-12-01）

- 范蠡：春秋時代本人直接肉身穿越，非轉世、附身或現代青年恢復前世記憶。
- 抵達時間：2022-11-30；落點已接受為太湖南岸・湖州溇港水網（吳興區幻溇村一帶）；第一接觸者為先發現並收留他的巡塘青年。
- ADR-016 已接受並入庫；2023 年取得現代法律登記身分是故事錨，**法律登記名已依 ADR-020／D3 定案為「范立平」**（何家嶼／何根生／周德明／沈致清／吳秉鈞同步定案），但公開身份細節與具體行政路徑仍維持未定紅線。浙江浙政辦發〔2016〕86 號可作政策參照，不能把尋親公告或 DNA 零比對當作所有案件的必經事實。
- AI：這個時代普及的系統；SYS-01 是擬人化呈現，不是獨立超自然存在。
- M3 集數：拆批定案為 **M3a（EP13–15 引爆與陷落）／M3b（EP16–18 真輸、付代價與重構）**；M4 EP19–20；EP21 定案為**方案 A「范蠡 × 沈致清季終前正面對坐」**（歸 B6，ADR-020 D5）。
- 分支整合：PR #11–#24 均已合併 `main`（含 PR #14 落點與共同依據、#15 劇情框架、#12 混合公式、#11/#19/#20 M1 劇本與鎖稿、#22 差異壓力測試研究卡、#23 六支冒煙結案與規格 v3.2、#24 Preflight V3 定版 `f429c984`）；PR #25（Wave 0 OPT-03/04）治理複審已完成，Creator 已授權 ChatGPT 執行合併。劇本入庫不等於定稿；定稿狀態依閘門報告與 Creator 鎖稿為準。
