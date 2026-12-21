# 《第二次文明》熱點候選池索引｜Hotspot Pool Index（D8）

- **版本**：v1.0（骨架啟用版）
- **建立日期**：2026-12-06
- **上位依據**：`ADR-019`（真名與真實企業具名規則）、`ADR-020`（D8 熱點池五修正與週掃啟動）、`docs/SOURCE_OF_TRUTH.md` v1.2 §1（現實燃料層，L1）、`docs/EDITORIAL_POLICY.md`。
- **定位**：小說先行快軌、105s 短劇改編慢軌與《范蠡觀局》人設短評的**唯一統一現實事實輸入源**（向下相容 `schemas/event-card.schema.json`）。

---

## 一、D8 五項實戰修正硬規則

1. **Tier 來源分層與 `FACT` 入庫門檻**：
   - 升格 `READY` 的最低門檻為 **≥1 條 L1 一手源**（官方公告、監管公報、財報、公開定價／SLA 條款與雲廠狀態頁存證），**或 ≥2 條獨立具名 L2 權威媒體交叉印證**（如 Reuters、FT、The Information、SemiAnalysis、財新、晚點 LatePost）。
   - 嚴禁未讀付費牆全文憑標題入庫；僅有 L3 社群爆料／論壇貼文者**停在 `WATCHLIST`**，嚴禁升格 `READY`。
2. **Bucket A／B 雙桶分流（對齊母題容器法，防陰謀論）**：
   - **`A_COMPUTE_DIRECT`（Bucket A｜直接算力／AI 基礎設施）**：雲廠限流、GPU 出口管制、模型 API 定價改規則、資料中心配電與算力地產、合規審查停機 → 直餵主線／M 單元或 SYS-01 簡報。
   - **`B_ISOMORPHIC_MECHANISM`（Bucket B｜跨業同構機制）**：平台單方改抽成、供應鏈對賭與清退、創辦人功高被踢出局、輿論矩陣控盤 → 餵日常集（母題容器）、小說支線商戰或《范蠡觀局》短評。
3. **殼核分離＋三級保鮮窗（Freshness Windows）**：
   - 每張卡強制拆分 **`surface_peg`（時效殼）** 與 **`mechanism_core`（機制核）**。
   - **`S1_FLASH`（快訊窗，48h–7 天）**：僅供《范蠡觀局》文字／圖卡短評與社群互動，**嚴禁排入影片生成線**；7 天後無機制價值標 `DROPPED`，挖出結構則剝殼轉 `EXPIRED_TO_MECHANISM`。
   - **`S2_ARC`（中波段結構窗，2–8 週）**：供小說卷內真實背景（Tier 1–2）、SYS-01 簡報卡、輕量觀點片；8 週後停止作最新熱點宣傳，`mechanism_core` 永久保留。
   - **`S3_EVERGREEN`（長尾機制窗，3–18 個月）**：供主線與 M 單元棋步、小說核心大卷與旗艦 105s 短劇；每季回顧一次真實進展以驗證 `hypotheses`。
4. **敏感三燈與 `mainland_novel_safe` 前移至收件閘**：
   - 入池當下強制判定 **`sensitivity`（`GREEN` / `AMBER` / `RED`）** 與 **`mainland_novel_safe: true / false`**（對齊 `ADR-019` 大陸平台涉台／本土企業／公權力紅線）。
   - **`GREEN`**：免打擾 Creator，直接入 `READY` 池供三線領用。
   - **`AMBER`**：由 Muse＋agy 依 `ADR-019` 收斂脫敏邊界；僅觸及對外發布／簽約／花錢三硬閘才送 Creator。
   - **`RED`**：**自動排除出大陸小說線**（`mainland_novel_safe: false`），不得進入起點／番茄大綱；僅限海外觀點線經發布硬閘特批使用。
5. **池內不掛 `FICTION`，領用必走「三欄轉換橋」**：
   - 候選池內只存在 `FACT`、`INFERENCE`、`HYPOTHESIS`（及待核之 `UNVERIFIED`），**嚴禁在池卡內出現 `FICTION`**。
   - 寫作批次領料時，必須於該局大綱／分集卡填寫「三欄轉換橋」並綁定 `lineage_id`（即 `pool_id`），完成後回填該卡 `usage_log` 與 `FANLI_PERSPECTIVE_LOG`：
     1. **`FACT` 錨點（原樣鎖定）**：引用 `HS-id` 的 `fact_claims`、`data_cutoff_at` 與 `source_id`，不得偷改數字或事後改時間戳。
     2. **`INFERENCE` 機制抽取**：沿用 `mechanism_core` 與 `switch_or_gate`，抽取戲劇博弈引擎。
     3. **`FICTION` 戲劇落子**：明寫虛構陣營（范蠡／何家嶼／沈致清／吳秉鈞／周德明等）如何演繹該機制，顯式註記 `divergences`，嚴守 `ADR-019` 真實企業反派禁令。

---

## 二、每週固定掃描節奏（≤90 分鐘／週，Creator 0 固定週負擔）

| 時段（台北時間） | 工序 | 執行者 | 產出與標準 |
| :--- | :--- | :--- | :--- |
| **週一 16:00** | 初掃與利益結構初判（巡檢 L1 官方頻道、L2 權威線、L3 雷達） | AI Studio／Neon Deep Research | 產出 5–8 條原始線索卡（初判 `interest_structure` 與 `mechanism_core`），濾除口水戰 |
| **週二上午** | L1 連結／日期／數字抽驗＋補 `red_team_counter`＋標 `sensitivity`／`mainland_novel_safe` | Muse＋NotebookLM 交叉核對 | 查無 L1 或雙 L2 者降格 `WATCHLIST`；每週淨入庫 **2–3 條 `READY` 卡**（單檔存 `docs/hotspot-pool/HS-YYYYWww-NNN.yaml`） |

> 零付費爬蟲原則：完全複用既有 AI Studio／Neon／NotebookLM 免費與額度池，現金成本 ＝ 0。

---

## 三、`READY` 池卡標準 YAML 格式模板（單檔 ≤45 行）

```yaml
pool_id: "HS-2026W50-001"
captured_at: "2026-12-07T16:00:00+08:00"
event_time: "YYYY-MM-DDTHH:MM:SS+08:00"
data_cutoff_at: "2026-12-07T16:00:00+08:00"
domain_bucket: "A_COMPUTE_DIRECT"            # A_COMPUTE_DIRECT | B_ISOMORPHIC_MECHANISM
sensitivity: "GREEN"                         # GREEN | AMBER | RED
mainland_novel_safe: true                    # false 即禁入大陸小說線（ADR-019）
shelf_life_tier: "S3_EVERGREEN"              # S1_FLASH | S2_ARC | S3_EVERGREEN
status: "READY"                              # WATCHLIST | READY | ASSIGNED | EXPIRED_TO_MECHANISM | DROPPED

surface_peg: "一句話白話事件（純 FACT，供短評／SYS-01 新聞簡報用）"
sources:
  - id: "SRC01"
    tier: "L1"                               # L1 | L2 | L3（僅 L3 不可升 READY，停 WATCHLIST）
    publisher: "機構／媒體名"
    url: "https://..."
    published_at: "YYYY-MM-DD"
    paywalled: false
    snapshot_note: "關鍵頁碼／條文／歸檔說明"

fact_claims:                                 # [FACT] 原子主張，每條必掛 source_id
  - id: "C01"
    claim: "可驗證的單一客觀事實或數字"
    sources: ["SRC01"]

interest_structure:                          # [INFERENCE] 利益結構拆解
  mover: "誰改規則／出招"
  beneficiary: "誰短中期得利"
  cost_bearer: "誰被卡死或買單（須具象到群體；禁斷言包外事實）"
  switch_or_gate: "真正的開關／閘門在哪"
  exit_option: "弱勢方原本有沒有退路"

mechanism_core: "去日期、去人名後的可復用博弈機制"

hypotheses:                                  # [HYPOTHESIS] 供觀察與 Prediction Ledger 用
  - claim: "二階後果推演"
    falsification_signal: "什麼可觀察訊號出現即算推演錯誤"
    check_by: "YYYY-MM-DD"

red_team_counter: "至少 1 條最強反方解釋（防同溫層與陰謀論）"
usage_log: []                                # 例：["NOVEL:CH19-22", "VIDEO:EP04", "CMT:20261209"]
```

---

## 四、熱點池總索引表（首批預留，待 2026-12-07 週一首班填入）

| `pool_id` | 擷取週次 | `domain_bucket` | 來源 Tier | `shelf_life_tier` | `sensitivity` | `mainland_novel_safe` | `status` | `surface_peg`（時效殼） | `mechanism_core`（機制核） | `usage_log` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `HS-2026W50-001` | 2026-W50 | `A_COMPUTE_DIRECT` | L1（BIS FAQ）＋2×L2 | `S3_EVERGREEN` | `AMBER` | `false` | `READY` | 美國 BIS 澄清遠端存取新規：90 天寬限只保既有遠端算力、不保實體出貨 | 管制點從實體貨物移到遠端存取量：總量門檻＋個案核准閘，逼依賴方限期選邊 | `[]` |
| `HS-2026W50-002` | 2026-W50 | `A_COMPUTE_DIRECT` | 3×L2（Reuters／Bloomberg／Moneycontrol） | `S3_EVERGREEN` | `GREEN` | `true` | `READY` | DeepSeek 公布系統性風險政策：前沿模型無安全邊際即不公開權重 | 開放承諾裝上可執行的收回閘門：分級＋委員會＋去防護實測 | `[]` |
| `HS-2026W50-003` | 2026-W50 | `A_COMPUTE_DIRECT` | L1（GitHub 官方倉庫）＋L2 | `S3_EVERGREEN` | `GREEN` | `true` | `READY` | DeepSeek 開源 DeepInfer 昇騰 950DT 生產推理碼：單叢集日服 155 兆 tokens | 開源生產環境本身：第二條硬體路徑削弱封鎖定價權 | `[]` |
| `HS-2026W51-001` | 2026-W51 | `A_COMPUTE_DIRECT` | L1（SEC 10-Q）＋L2 | `S3_EVERGREEN` | `AMBER` | `false` | `READY` | Nvidia 10-Q 自承 H200 許可賣不完、認列 $0.4B、停供且不申請後繼許可 | 雙閘交集：許可不等於市場，先備貨者承擔庫存費用 | `[]` |
| `HS-2026W51-002` | 2026-W51 | `A_COMPUTE_DIRECT` | 2×L2（Bloomberg／澎湃全文對照） | `S3_EVERGREEN` | `GREEN` | `true` | `READY` | 華為稱 2026 昇騰出貨逾百萬、五年拚十倍，供應為主要瓶頸 | 公開出貨量是擴產動員訊號，閘門從需求轉到供應上限 | `[]` |
| `HS-2026W51-003` | 2026-W51 | `A_COMPUTE_DIRECT` | L1（FR Doc. 2026-25447）＋L2 | `S3_EVERGREEN` | `AMBER` | `false` | `READY` | BIS 四類量子／BSPD 工具全球領照，12-15 生效 | 管制前移到工具鏈，目的地分組決定能不能做 | `[]` |
| `HS-2026W52-001` | 2026-W52 | `A_COMPUTE_DIRECT` | L1（FR Doc. 2026-26009）＋L2 | `S3_EVERGREEN` | `AMBER` | `false` | `READY` | BIS 新增 47 家實體清單，遠端提供大量算力明文列為轉運風險 | 管制從貨物延伸到服務存取，名單即市場清退工具 | `[]` |
| `HS-2026W52-002` | 2026-W52 | `A_COMPUTE_DIRECT` | 2×L2（中央社／BI Taiwan） | `S3_EVERGREEN` | `AMBER` | `false` | `READY` | 華碩主動暫停東南亞 D:1 AI 伺服器出貨並申請核准，產能轉歐美 | 寒蟬式合規：禁令落下前先停貨自保，成本前置為存貨與訂單重分配 | `[]` |
| `HS-2026W52-003` | 2026-W52 | `B_ISOMORPHIC_MECHANISM` | L1（FTC／DOJ 聯合聲明）＋L2 | `S3_EVERGREEN` | `GREEN` | `true` | `READY` | FTC／DOJ 定調反向收購（授權＋挖角）通常須 HSR 事前申報 | 繞道結構的實質認定：殼留原地、事業實體已搬家 | `[]` |
