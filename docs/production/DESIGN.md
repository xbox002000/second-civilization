# 《第二次文明》AI 時事短劇內容轉製產線架構設計（DESIGN.md）

> **文件版本**：v1.5（v1.4.1 基準＋2026-12-01 工作流 v3 與六支冒煙結案修訂，依 Creator 2026-11-30 核准 WORKFLOW_V3 改版案與 2026-12-01 六支冒煙裁決落地；對齊 `STORYBOARD-SPEC-V3.md` v3.2。v1.4.1 沿革：v1.4 基準＋2026-11-28 §2.3–§2.5 複雜場景雙幣別路由與 12-05 退役永久性修訂，依 Creator 2026-11-28 23:03 核准 `COMPLEX_SCENE_ROUTING_AGY_MEMO.md` 落地）  
> **設計日期**：2026-11-27（§2.3–§2.5 修訂於 2026-11-28；v1.5 修訂於 2026-12-01）  
> **v1.4.1 路由與退役修訂摘要（2026-11-28，Creator 23:03 核准）**：(1) **雙幣別配額鐵律（`Equal-Quality CU-First`）**：Flow 點數（1,050 點／月）為唯一稀缺瓶頸、Colab CU（200 CU／月）為充裕算力；對白特寫鎖 H3 4-ref、無臉動作／道具／短過場鎖 Wan 2.2／LTX、複雜運鏡鎖 H3＋L3 白膜（0–2 鏡／集），Flow 點數專留 `SYS-01` 全息、主角露臉多人／群眾與動態環境中景；(2) **2026-12-05 退役永久性禁令**：永久禁止依賴 `omni_flash`（1.1）、`veo_3_1_fast`（**即刻停用**）與 `veo_3_1_quality`（`ref_cap=0`，全系列 0 鏡）；(3) **Flow 端單一型號定案（Creator Q3）**：Flow 影片端永久鎖定 **`omni_1_2_flash`** 單一型號（`3.0 點/s`、`ref_cap=7`），**不進行 `veo_3_1_lite` 畫質探針**；(4) **組裝音訊底床規範**：Stage 6A 混音前對環境音／SFX 底床執行 `loudnorm=I=-16:TP=-1.5:LRA=11`（詳見 `STORYBOARD-SPEC-V2.md` §3.F.1）。  
> **適用範圍**：上游 `second-civilization` 人工核准劇本包 →【內容轉製】→ 可發布短劇成片＋配套社群素材（止於人工發布前）  
> **執行環境**：Debian 12 VM（4 vCPU / 16GB RAM / 49GB 磁碟，剩餘約 42GB，試用壽命 ~90 天）、`python3 3.11`、`ffmpeg 5.1.9`、`git 2.39`、Docker、本機 `comfy-colab-kit` 閘道（`localhost:8080`）、本機 `gflow-cli v0.107.0`（自動化驅動 Google Flow，保留瀏覽器操作為備援）、ElevenLabs HTTPS API（VM 直呼，不需 GPU）  
> **v1.4 修訂紀錄（2026-11-27，依 Creator 2026-11-27 裁示）**：(1) **V1.4-01 對齊 ADR-002 拆分階段**：將 P0 8 支系統腳本由開拍前拆為「Phase 3 半自動先跑通 EP001／Phase 5 市場驗證後系統化自動化」，並鎖定減法紀律（不導入 Toonflow／LocalMiniDrama、不買 Kling 訂閱、不預訓 LoRA）；(2) **V1.4-02 六層輕量資產銀行**：`bible/` 擴充為身分／服裝／場景／道具／聲音／負參考六目錄，新增 `bible/assets_manifest.yaml` 譜系表、`@ASSET_ID` 顯式引用與「Creator 本人肖像原型資料治理條款」（Phase 3 採 Just-In-Time 僅建 EP001 最小集規格）；(3) **V1.4-03 預演邊界與 H3 降本備案**：明文寫死階段 3.5 LTX 預演不驗口型、同步標記 `LIP_SENSITIVE` 正臉特寫鏡、新增 H3 同引擎降清（`544×960`）挑片→升頻備案與 Phase 5 開源口型節點備案；(4) **V1.4-04 基準校準、H3 合規登錄與觀察門檻**：更新 Flow 1,050 點／ElevenLabs Starter 40,000 字・10 槽實測基準，登錄 H3 地域授權灰區並載明 Creator 2026-11-27 裁示照原設計使用（附事實併記），增訂 12/05 雙重受阻 Kling 按量 API 備援觸發條件，以及 LoRA 與 LTX-2.5 觀察門檻。  
> **v1.3 變更摘要（聲音策略翻轉，不推翻 v1.2 影像產線）**：(1) **聲音總策略定案翻轉**：全部對白改由 **ElevenLabs（`eleven_v4`）＋ Voice Design 全合成聲線**逐句 TTS 配音（不用真人配音、不用創作者錄音），Veo 3.1／MiniMax H3 原生音訊僅保留環境聲／音效／音樂層、原生人聲於組裝時捨棄，並寫入台灣讀音盲聽實測與口型貼合取捨標準；(2) **新增角色聲線資產規格**：擴充 `bible/voices/{char_id}.yaml`（含 `voice_id`、`model_id`、生成參數、發音修正表、驗收紀錄）與 Voice Design 抽樣＋驗收稿一票否決定版流程（模型升級視同換聲須回歸試聽）；(3) **新增 `tts_batch_runner.py`（P0）與 TTS 成本模型**：VM 直呼 ElevenLabs API 逐句生成並對齊 `shot_id`（API key 存 VM `~/.secrets/` 絕不進 repo），第 8 章併入每集 ≈US$0.056（含重抽 <US$0.5）與訂閱方案費用；(4) **建立 TTS 備援梯隊**：原退回軌改制為「ElevenLabs v4 → 備選 1 Fish Audio（須先過四詞驗收）→ 備選 2 CosyVoice 3 Colab 自架（Apache-2.0）→ 保底 Azure zh-TW」，並載明 MiniMax 0/4 台灣讀音淘汰紀錄；(5) **修訂 5.3 節 MVP 校準、9.1 節未查證風險與 9.2 節決策 3 定案**：新增 EP001 開拍前硬門檻「主角聲線定版驗收」、刪除 Veo/H3 音色落差 A/B 改為「TTS 對白與畫面口型／表演貼合度評分」、於 9.2 節新增創作者前置必辦「ElevenLabs 帳號註冊與 API key 取得」，並將未查證項如實載入風險表。  
> **v1.2 / v1.1 既有保留**：獨立新帳號通路定案（決策 1）、`gflow-cli` 自動化批次佇列、階段 3.5 低成本動態預演（Animatic）、`yield_log.jsonl` 動態抽卡倍率 $N$、批次啟動前成本護欄、`visual_qc_helper.py` 四維首幀自動比對、Veo 3.1 Lite-only 退役應變（2026-12-05 起）與 H3 Ref2V 補位、9:16 目標解析度與耗時校準、`.ass` 跨鏡與超窗規格。
> **v1.5 修訂總綱（2026-12-01，工作流 v3 定版＋六支冒煙結案定稿；本節與本文後續條款衝突時以本節為準，分鏡層細節以 `STORYBOARD-SPEC-V3.md` v3.2 為準）**：(1) **工作流升 v3**：核心增補＝場面級連貫層（資產前置、3D 場景資產、關鍵幀先行、QC-S），幀級不變量閘門沿用；(2) **資產銀行增層**：場景資產改 3D 母檔制（blockout `scene.json` 為母資產，環境表／站位圖／構圖幀為渲染衍生物）；角色資產增「全角色卡令」（含客串）與四步鎖卡（根肖像→獨立視角表→場景測試鏡→獨立盲測，身分錨以根肖像實圖落點為準）及根圖不疊傳規則；(3) **引擎路由修訂**：對白特寫 H3 Ref2VA 改「關鍵幀先行」、廢止參考圖直驅；**嘴型主線定案 Wan S2V**（聲音先行：TTS 定版→音訊驅動；閘道 profile `wan-s2v` 禁 `--highvram`；吞吐約每成品秒 7 分鐘、對白鏡夜間批次），**LTX Dub-It 不採用**（不吃外部 TTS 音檔、會重配聲線），H3 原生對白降短句備援；**草稿層 pi-H3 FL2VA 轉正**（草稿挑片與首尾幀銜接，預設 4-step，實測約 3.6–3.7 倍加速；不進對白線；草稿漸亮漂移、光線判讀以全步數版為準）；previs 工具化為 blockout（CLI 驅動、`scene.json` 版控）；**運鏡深度控制鏈（預演→深度→Wan Fun Control）經 SM-CAM-1 判定 FAIL 不轉正**，正片運鏡基線＝固定機位＋首尾幀端點鎖定＋剪輯節奏，重試須 Creator 裁示、一次一變因；(4) **聲音設計修訂**：配樂改整集連續底樂制（單一調性家族、交叉淡化、禁逐段換曲），Lyria 產歌改「整集底樂＋主題碎片」；(5) **證據層修訂**：事實呈現改劇情內螢幕＋真實新聞畫面（來源逐條登記、守短摘界線）；(6) **QC 體系修訂**：新增 **QC-S（場面連貫）** 於 QC-1 與 QC-D 之間（光源連續、地理／站位、全角色身分一致、道具計數與來歷、視線軸線、相鄰鏡因果），QC-S FAIL 必修；AI Studio 預審升級為含電影語法檢查；(7) **開拍前置已結案**：六支冒煙全數結案（SM-BLOCK-1／SM-LIP-1 PASS 附條件、SM-CARD-1 PASS 附註記、SM-SCENE-1 PASS 附 Warn、SM-H3-PI PASS 用途限定、SM-CAM-1 FAIL 處置如 (3)），開拍前置解除，EP-01 重製仍須過 Gate A3 與 QC-D；六支實耗 Flow 30 點＋1 支短片、Colab 約 4.95 CU（彙總見 `SMOKE_V3_REPORT.md`）；(8) **EP-01 處置**：v1 封存為學習件，第一集以 v3 重製兼試點、過 QC-D 後 v3 轉常規；劇本面 M1 四集（EP00–EP03）已於 2026-12-01 LOCKED，為重製內容來源；(9) **未變更**：雙幣原則與零支出原則、混合路由大架構、事實分層、ADR-002 節奏、Creator 硬閘四項、§2.3–§2.5 路由與 12-05 退役禁令；(10) **閘道工程教訓（冒煙實證）**：自建 profile 的 `custom_nodes` 必須宣告於 workflow 條目級（頂層不被 plan 收集）；動態必填欄位（如 BlockSparseAttention 的 `selection.tau`）不見於 object_info 基礎 spec，組裝 API 圖不得僅依 spec 過濾輸入；閘道 job 層會吞 ComfyUI 驗證錯誤，真因以 gate.db `jobs.error_message` 為準；runner 輪詢以 gate DB job 狀態或 `comfy_prompt_id` 為準。

---

## 0. 設計邊界、輸入契約與通路接入架構

### 0.1 產線邊界與設計鐵律
本設計僅涵蓋上游劇本核准後的**【內容轉製】**段，不介入劇情端（情報研究、事實查核、編劇與審稿）。全線強制遵守以下五條既有家規與產業調研共識：
1. **定妝鎖定先行**：角色卡與定妝圖未經創作者核准，禁止進入量產。
2. **每鏡專屬首幀圖**：所有影片鏡頭皆須由專屬首幀圖出發（I2V／Ref2V），禁止無首幀裸跑 T2V 導致人物漂移。
3. **有效成片率預設 20–40%**：把「批量抽卡＋半自動預篩＋集中挑片」做成一級公民，而非事後補救。
4. **頭尾各剪 0.5 秒**：所有 AI 生成影片於生成時預留頭尾緩衝，剪輯組裝階段強制頭尾各裁切 0.5 秒（消除 AI 首幀凍結與尾幀形變），成片輸出亦保持乾淨起迄幀。
5. **人工核准發布鐵律**：任何腳本或自動化流程**嚴禁**執行自動發布（Auto-Publish）；發布前一律須創作者人工審片簽核。

### 0.2 上游輸入契約（`script_pack` 規範）
上游 `second-civilization` 經人工核准後，須以單一目錄交付 `script_pack`（建議同步至 Git 專案 `episodes/EP{NNN}/input/`）：

```text
EP001/input/
├── approval_upstream.json   # 上游人工核准憑證（核准人、時間、劇本 SHA256）
├── script.md                # 人類可讀劇本（場次、台詞、動作、情緒註記）
└── script_pack.json         # 機器可讀規格（本產線唯一真相來源）
```

`script_pack.json` 核心欄位契約：

```json
{
  "schema_version": "1.3",
  "episode_id": "EP001",
  "title": "演算法背後的影子帳本",
  "track": "regular",
  "target_duration_sec": 120,
  "language": "zh-TW",
  "event_anchor": {
    "topic": "某科技巨頭財報與 AI 資本支出爭議",
    "event_timestamp": "2026-11-26T14:00:00+08:00",
    "sources": [
      {
        "source_id": "SRC01",
        "title": "Q3 官方財報 PDF",
        "url": "https://example.com/q3-report",
        "accessed_at": "2026-11-26T18:30:00+08:00"
      }
    ]
  },
  "characters": [
    { "char_id": "FANLI", "name": "范蠡", "outfit_id": "modern_trench_v1" },
    { "char_id": "ANALYST_A", "name": "林姓分析師", "outfit_id": "office_suit_v1" }
  ],
  "locations": [
    { "loc_id": "FANLI_STUDIO", "name": "范蠡現代策士工作室（夜景）" }
  ],
  "beats": [
    {
      "beat_id": "B01",
      "fact_tier": "FACT",
      "summary": "該公司單季資本支出年增 62%",
      "source_ids": ["SRC01"],
      "hud_label": "2026.11 公開財報數據"
    },
    {
      "beat_id": "B02",
      "fact_tier": "INFERENCE",
      "summary": "算力折舊將壓縮未來四季毛利",
      "source_ids": ["SRC01"],
      "hud_label": "財務結構推論"
    },
    {
      "beat_id": "B03",
      "fact_tier": "FICTION",
      "summary": "范蠡在深夜白板前與虛擬幕僚對話",
      "source_ids": [],
      "hud_label": "世界觀戲劇演繹"
    }
  ],
  "shots": [
    {
      "shot_id": "S01",
      "beat_id": "B03",
      "shot_type": "hero_dialogue",
      "priority": "hero",
      "character_ids": ["FANLI"],
      "location_id": "FANLI_STUDIO",
      "camera": "medium_close_up, slow push-in, 9:16 vertical",
      "action": "范蠡抬眼直視鏡頭，食指輕點全息數據板",
      "dialogue": "每個人手裡都有同一套 AI，為什麼有人看到紅利，有人只看到帳單？",
      "speaker": "FANLI",
      "emotion": "冷靜、銳利、略帶反問語氣",
      "tts_emotion_tags": ["sarcastically"],
      "target_net_sec": 5.0,
      "audio_ref": "audio_tts/EP001_REG_S01_tts_v1.wav",
      "duration_from_audio": true,
      "face_lock_level": "strict",
      "audio_hint": "tts_primary_native_ambience",
      "visual_text_overlay": ""
    }
  ]
}
```

> **v1.3 聲音先行欄位說明（銜接並升格 v1.2 規格，向後相容）**：自 v1.3 起，所有含對白鏡頭預設採**「TTS 聲音先行」**主流程（見第 4.1、4.4 節）。`tts_batch_runner.py` 依 `dialogue`、`speaker` 與可選 `tts_emotion_tags` 呼叫 ElevenLabs API 逐句生成正式對白音檔後，自動量測秒數並回寫 `audio_ref`（例：`audio_tts/EP001_REG_S01_tts_v1.wav`）與 `duration_from_audio: true`；`shot_router.py` 與 `drama_assembler.py` 據此以實測對白秒數（加呼吸緩衝）覆寫 `target_net_sec` 並鎖定字幕時間軸。無對白純畫面／B-roll 鏡則維持 `audio_ref: null`、`duration_from_audio: false`、`audio_hint: "native_ambience_only"`。

### 0.3 通路接入架構（已定案：獨立新帳號）
創作者已正式拍板：**`@chao.and.nao` 帳號定調擱置，本劇採「完全獨立新帳號」運作，不做 IG Collab 聯名借流量**（所有首發聯名、跨帳協作授權接受等步驟全數移除）。本劇定位為**台灣繁體中文受眾**，優先平台為 **IG Reels / Threads / YouTube Shorts**，並以 **Threads 快線爆點** 與 **Personal Lab 證據頁** 雙向互導作為獨立新帳號冷啟動期之主要起量手段，同時保留未來轉製其他語系或平台（含中國平台備案制）的擴充性：

| 通路 | 定案角色與冷啟動策略 | 發布內容型態 | 導流方向 |
| :--- | :--- | :--- | :--- |
| **IG（主戰場）** | **已定案：完全獨立《第二次文明》專屬新帳號**。與既有個人／角色帳號徹底切割，維持單一嚴肅時事推理劇 IP 調性；冷啟動期不靠聯名借量，改承接 Threads 與 Personal Lab 導入之精準受眾。 | 9:16 完整成片（1–3 分鐘）＋統一風格系列封面 | 置頂留言與簡介導流至 **Threads 討論串** 與 **Personal Lab 完整證據報告** |
| **Threads（冷啟動起量主力與時事引爆點）** | **獨立新帳號首要起量引擎**：台灣高互動時事場域，靠快線即時議題與事實分層觀點自然破圈，把討論流量精準導向 IG 獨立新帳號與 Personal Lab。 | 15–20 秒高潮鉤子片段（Cutdown）＋3 則圖文拆解（`FACT / INFERENCE / HYPOTHESIS` 條列）＋議題提問互動 | 導流回 **IG 獨立新帳號／YT Shorts** 看完整集數，並互導至 **Personal Lab 證據頁** |
| **YouTube Shorts（長尾搜尋與連載合輯）** | 獨立專屬頻道，承接時事關鍵字搜尋流量與連續追劇（播放清單連載制）。 | 9:16 完整成片（≤3 分鐘完整符合 Shorts 規範）＋標準化劇集編號標題 | 資訊欄／置頂留言連回 Personal Lab 與 IG／Threads 追更 |
| **Personal Lab（信任中樞與互導資產庫）** | 定位「evidence, signals, and bets」，與 Threads 並列獨立新帳號冷啟動期雙核心起量手段，提供外部高信任入口與長尾搜尋反哺。 | 每集同步上架一篇 **Episode Dossier（證據檔案）**：嵌入短劇（附 IG／Threads 獨立帳號追蹤入口）＋完整時間戳來源連結＋事實分層對照表＋後續觀察指標（Signals & Bets） | 成為 IP 的「事實背書中心」，與 **Threads 快線／IG 獨立新帳號** 形成雙向互導閉環，並承接電子報與長尾 SEO |

> **海外／中國平台不堵死設計**：所有成片強制額外輸出「無字幕無角標乾淨母帶（`master_clean.mp4`）」；字幕以獨立 `.ass`／`.srt` 管理、事實分層角標由腳本疊加、Metadata 保留 `region_profile` 欄位。未來若需切簡體中文、調整字體、加註 AI 生成浮水印或合規備案編號，只需重跑 `ffmpeg` 封裝層（耗時 < 1 分鐘），無須重算任何 AI 影片。

---

## 1. 產線總覽（8 階段流水線＋TTS 聲音先行與階段 3.5 預演）

本產線完整保留 v1.2 的 8 段影像流水線、**`gflow-cli` 自動化批次佇列**與**階段 3.5 低成本動態預演（Animatic）**，並於 v1.3 將**「TTS 逐句生成（聲音先行）」**升格為對白鏡標準前置流程（原可選前置轉正，全面取代原生人聲對白與真人補錄）。角色分工如下：
- **`agy`（自動執行）**：腳本與鎖定聲線驗證、**ElevenLabs API 逐句 TTS 生成與鏡長鎖定**（VM 直呼，不需 GPU）、啟動前成本護欄查詢、動態抽卡倍率路由、**雙引擎統一批次排程**（REST 呼叫 `comfy-colab-kit` ＋ `gflow-cli` 驅動 Google Flow）、四維首幀連戲自動比對、低成本動態預演片生成、技術預檢、挑片看板生成、`ffmpeg` 剪輯、TTS 對白對位＋原生環境聲混音與事實分層疊加、社群素材草稿與歸檔打包。
- **`Muse`（派工與驗收）**：上下游銜接、QC-0 驗收、TTS 單句發音抽檢、QC-1 僅審被標記項、QC-2 挑片初篩、社群文案核對與進度追蹤。
- **`創作者人工`（決策與紅線，免手動操作 Flow 瀏覽器、免真人錄音）**：EP001 前一次性角色定妝與**聲線定版驗收**、新造型核准、3 分鐘審動態預演節奏（QC-1.5，僅常線）、集中挑片拍板（QC-2）、成片終審簽核與手動發布（QC-3）。

### 1.1 文字版階段流程圖

```text
[上游已核准 script_pack]（前置硬門檻：主角聲線已定版鎖定 voice_id）
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 1：入口驗證、定妝與聲線鎖定確認（Ingest & Asset Lock）[QC-0]    │
│ 負責：agy 自動驗證 ／ Muse 驗收 ／ 創作者核准新角色定妝與聲線定版     │
│ 產出：validated_pack.json、角色/場景/聲線鎖定資產包（Bible）         │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼（v1.3 標準主流程：聲音先行，純 VM 呼叫 API、0 GPU）
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 1.5：TTS 逐句對白生成與鏡長鎖定（tts_batch_runner）             │
│ 負責：agy 呼叫 ElevenLabs v4 API 逐句生成 → 量測秒數鎖定淨時長       │
│ 產出：audio_tts/*_tts_v{V}.wav、回寫 audio_ref & duration_from_audio │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 2：分鏡企劃、成本護欄與動態工具路由（Routing & Guard）           │
│ 負責：agy 依 TTS 實測秒數算鏡長＋查餘額(gflow/gpu/tts)＋查 yield_log │
│ 產出：shot_plan.json、comfy_jobs.json、gflow_batch.json、budget快照  │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 3：逐鏡專屬首幀圖生成與連戲自動比對（First-Frame）    [QC-1]    │
│ 負責：agy 自動產圖(comfy + gflow run)＋visual_qc_helper 四維自動比對 │
│       人工僅審「被標記項＋新造型」                                    │
│ 產出：每鏡 1 張核准專屬首幀圖（frames_approved/S01.png ...）         │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼（常線強制；快線預設跳過，改走 10 秒 CPU 靜態首幀＋TTS 快檢）
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 3.5：低成本動態分鏡預演（Low-Cost Animatic）         [QC-1.5]   │
│ 負責：agy 以 LTX 低解析(N=1)全集跑動態分鏡並掛入正式 TTS 對白拼接    │
│       創作者 3 分鐘內審完整集節奏、語速與鏡頭銜接，通過才進正式抽卡  │
│ 產出：EP{NNN}_animatic.mp4（預演確認單）                             │
└─────────────────────────────────────────────────────────────────────┘
        │
        ├──────────────────────────────┐
        ▼（Colab 自動佇列）             ▼（Flow 自動佇列）
┌───────────────────────────┐  ┌─────────────────────────────┐
│ 階段 4A：Colab 批量抽卡    │  │ 階段 4B：gflow 批次佇列      │
│ 工具：comfy_batch_runner  │  │ 工具：flow_batch_runner     │
│ (H3 / Wan 2.2 / LTX)      │  │ (gflow-cli → Veo 3.1)       │
│ 影片可帶對白提示取口型節奏 │  │ 影片可帶對白提示取口型節奏   │
│ 產出：clips_raw/*.mp4     │  │ 產出：clips_raw/*_veo_*.mp4 │
└─────────────┬─────────────┘  │ （備援：人工瀏覽器操作）     │
              │                └──────────────┬──────────────┘
              └───────────────┬───────────────┘
                              ▼（雙引擎成品統一進挑片頁）
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 5：半自動預篩與集中挑片（Auto-Filter & Curation）     [QC-2]    │
│ 負責：agy 自動技術過濾＋HTML 挑片頁(頂部顯餘額) ／ Muse初篩 ／ 創作者拍板 │
│ 產出：selected_takes.json（自動回寫 yield_log.jsonl 供下集動態調 N） │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 6：剪輯、頭尾裁切、TTS 對白對位、環境聲混音與事實疊加（Assembly）│
│ 負責：agy 自動（ffmpeg：以 TTS 對白為準對位、原生只混環境聲／音效層、 │
│       原生人聲捨棄；字幕採 TTS 音訊時間軸為基準）                     │
│ 產出：master_clean.mp4、master_9x16_rc{N}.mp4（含字幕＋事實分層）    │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 7：配套社群素材與通路轉製（Social & Channel Packaging）         │
│ 負責：agy 自動產出草稿與裁切 ／ Muse 校對（對齊獨立新帳號互導規範）   │
│ 產出：IG封面、Threads 15秒預告＋串文、YT描述、Personal Lab 證據文草稿 │
└─────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────┐
│ 階段 8：終審簽核、成本回報、Drive 歸檔與人工發布交接       [QC-3]    │
│ 負責：創作者人工終審簽核 ／ agy 自動打包、產出成本回報與 Drive 同步   │
│ 產出：approval_final.json、cost_report.md、Drive 歸檔包 →【手動發布】│
└─────────────────────────────────────────────────────────────────────┘
```

### 1.2 各階段輸入／輸出／工具明細表

| 階段 | 輸入 | 輸出 | 負責者 | 使用工具 |
| :--- | :--- | :--- | :--- | :--- |
| **1. 入口驗證與定妝／聲線鎖定確認** | `script_pack.json`, `approval_upstream.json`, 角色庫與 `bible/voices/*.yaml` | `validated_pack.json`, 缺件清單, 鎖定定妝照與已定版 `voice_id` 檢核結果 | `agy` 自動查核；`Muse` 驗收；`創作者` 核准新角定妝與聲線定版 | `python3`（`pack_validator.py`）、`gflow run` 免費產圖或 `flux-klein` / `minimax-h3-image` |
| **1.5 TTS 逐句對白生成與鏡長鎖定** | `validated_pack.json`, `bible/voices/*.yaml`（含發音修正表）, VM secrets API key | `audio_tts/*_tts_v{V}.wav`（對齊 `shot_id`）, 回寫 `audio_ref` 與 `duration_from_audio: true`, `tts_usage.jsonl` | `agy` 全自動呼叫 API 逐句生成；`Muse` 抽聽專有名詞發音（單句可重生） | `python3`（`tts_batch_runner.py`）、ElevenLabs v4 HTTPS API（0 GPU）、`ffprobe` |
| **2. 分鏡企劃、成本護欄與動態路由** | `validated_pack.json`（含 TTS 實測秒數）, 資產索引, `yield_log.jsonl`, 即時餘額快照 | `shot_plan.json`, `comfy_jobs.json`, `gflow_batch.json`, `budget_snapshot.json`（備援 `flow_prompt_sheet.md`） | `agy` 自動查餘額、依 TTS 秒數定鏡長、算動態 $N$ 並路由；`Muse` 審閱派工 | `python3`（`budget_ledger.py`、`shot_router.py`）、`gflow credits` |
| **3. 專屬首幀圖生成與自動連戲比對** | `shot_plan.json`, 角色定妝三視圖, 場景基準圖 | 候選首幀 → `visual_qc_report.json` → 核准 `frames_approved/S{NN}.png` | `agy` 雙引擎自動產圖＋四維自動比對；`Muse` 僅審被標記項（新造型交創作者） | `comfy-colab-kit`、`gflow run`（免費產圖）、`visual_qc_helper.py` |
| **3.5 低成本動態分鏡預演（常線強制；快線跳過）** | `frames_approved/*.png`, `shot_plan.json`, `audio_tts/*.wav`（正式 TTS 對白） | `EP{NNN}_animatic.mp4`（含正式 TTS 對白之低解析預演片）與節奏通過簽核 | `agy` 自動跑 LTX 低解析（$N=1$）並拼接 TTS 對白；`創作者` 3 分鐘內審節奏與語速 | `comfy-colab-kit`（`wan-ltx-video` LTX）、`drama_assembler.py --mode animatic` |
| **4. 雙引擎統一批量影片抽卡** | `frames_approved/*.png`, `comfy_jobs.json`, `gflow_batch.json`, 角色參考圖 | 每鏡依動態 $N$ 產出候選片（帶對白提示以取得口型與表演節奏），統一命名進 `clips_raw/`（多抽 1 秒供頭尾裁切） | `agy` 自動雙軌排程（`comfy_batch_runner` ∥ `flow_batch_runner`）；備援為人工瀏覽器操作 | `comfy-colab-kit`（H3 / Wan 2.2 / LTX）、`gflow-cli`（`gflow video i2v/r2v`） |
| **5. 預篩與集中挑片** | 雙引擎全部候選影片、`audio_tts/*.wav`、逐鏡 QC 清單、`budget_snapshot.json` | `tech_qc.json`, `review.html`（頂部顯示餘額）, `selected_takes.json`, 回寫 `yield_log.jsonl` | `agy` 自動淘汰廢片並建看板；`Muse` 初篩；`創作者` 拍板英雄鏡與口型節奏 | `python3`、`ffmpeg`/`ffprobe`、本機 HTML 挑片頁 |
| **6. 剪輯、TTS 對白對位、環境聲混音與事實疊加** | `selected_takes.json`, `audio_tts/*.wav`, BGM／音效庫, `beats` 事實分層資料 | `master_clean.mp4`, `master_9x16_rc{N}.mp4`, `subtitles.ass`, `edl.json` | `agy` 全自動執行（以 TTS 對白為準對位、原生音訊僅保留環境聲／音效層、捨棄原生人聲；字幕採 TTS 音訊時間軸） | `python3`、`ffmpeg`（頭尾各剪 0.5s、-14 LUFS、Ducking、字幕、角標、片尾卡） |
| **7. 社群素材轉製** | `master_9x16_rc{N}.mp4`, `script_pack.json`, 高分劇照 | 獨立帳號 IG 封面、Threads 15s Cutdown＋貼文串、YT Shorts 文案、Personal Lab `.md` 互導證據文草稿 | `agy` 自動生成；`Muse` 潤稿核對 | `python3`、`ffmpeg`、`Pillow` |
| **8. 終審、成本回報、歸檔與發布交接** | RC 成片、社群包、`qc_report.json`、`budget_snapshot.json` | `approval_final.json`、`cost_report.md`（含 TTS 實耗）、Drive 歸檔＋SHA256 清單、待發布資料夾 | `創作者` 終審簽核並**手動發布**；`agy` 歸檔與清理廢片 | `git`、`python3`、Google Drive 同步工具 |

### 1.3 低成本預演段規格（階段 3.5：Animatic）
為避免直接進入多倍抽卡後才發現整集節奏拖沓、台詞過密或鏡頭景別銜接斷裂（返工一次即浪費 10+ CU 與數百 Flow 點），常線於 QC-1 首幀核准後、階段 4 正式抽卡前強制插入**低成本動態分鏡預演段**：
- **引擎與解析度設定**：預設全面採用 `wan-ltx-video`（**LTX**），解析度鎖定 **`384×672`（優先）或 `512×896`（9:16 對齊 32 倍數）**；僅極少數需確認大幅度物理位移之動作鏡可選用 Wan 2.2 降載檔（`480×832`）。2.5D 證據卡由 CPU 直接輸出草稿（0 GPU）。
- **抽卡與拼接設定**：固定抽卡數 **$N = 1$**，每鏡依 TTS 實測秒數生成目標長度後，由 `drama_assembler.py --mode animatic`（Phase 3 半自動以單次 `ffmpeg` 命令執行）加上鏡號浮水印、**正式 TTS 對白音軌（`audio_tts/*.wav`）**與簡易字幕卡，串接為單一 `EP{NNN}_animatic.mp4`。
- **明確邊界（v1.4 寫死，V1.4-03）**：**階段 3.5（LTX 預演）僅驗全集節奏、景別切換與正式 TTS 對白語速／發音，嚴禁當作口型驗收依據**。原因為 LTX 無原生對白且保臉低，且階段 4 正式抽卡將跨引擎切換至 Veo 3.1 或 MiniMax H3，換引擎重算後嘴部動作 100% 重置，並不存在「跨引擎低清驗口型再升清」之技術鏈路。
- **創作者審核規則（QC-1.5）與 `LIP_SENSITIVE` 標記**：創作者於 **3 分鐘內**一口氣看完預演片，僅確認五件事——① 前 3 秒 Hook 夠不夠抓人 ② 鏡頭景別切換有無跳軸或單調 ③ **正式 TTS 對白語氣／發音與畫面停留秒數是否合拍** ④ 需刪減或調換順序的鏡頭 ⑤ **同步標註所有正臉特寫開口鏡為 `LIP_SENSITIVE`**，凡單句過長者當場改拆為「開口 2 秒＋切合約／白板／反應鏡／證據卡＋回切收尾」，從剪輯結構根治口型風險。通過即簽核啟動正式抽卡；不通過則當場改分鏡、單句重抽 TTS 或調秒數，**零浪費正式抽卡預算**。
- **單集成本估算**：常線 19 鏡 GPU 鏡頭以 LTX 低解析度 $N=1$ 估算約 `0.5 分鐘／鏡` ≈ **9.5 分鐘 L4 算力**（加冷啟動緩衝合計 ~15 分鐘 ≈ **0.43–0.6 CU／集**、**0 Flow 點**，已併入第 8 章總表）。
- **快線取捨（明確寫死）**：**快線預設完全跳過階段 3.5 GPU 動態預演段**，改由 `drama_assembler.py --mode storyboard-still` 於 10 秒內將核准首幀＋字幕＋正式 TTS 對白合成「0 GPU 靜態動態板（Still Animatic）」供 1 分鐘快檢，確認無誤即直通正式抽卡。
  - *理由*：① 快線 SLA 僅 2.5–3.5 小時、總鏡數少（10–12 鏡）且大量複用已驗證之「范蠡工作室常駐 6 機位」與 2.5D 證據卡，鏡頭銜接結構高度標準化，整集節奏返工風險極低；② 若快線跑 GPU 預演，加上冷啟動與人工往復確認會吃掉 20–30 分鐘黃金時效，且僅為 2 顆 Hook 鏡多跑一輪 GPU 預演邊際效益過低；③ 0 GPU 靜態首幀＋正式 TTS 對白已足以驗證快線台詞密度、讀音與情緒節拍。

### 1.4 創作者人工工時重估（v1.1 → v1.2 / v1.3）
導入 `gflow-cli` 自動化批次佇列、`visual_qc_helper.py` 四維自動篩檢、階段 3.5 低成本預演，以及 v1.3 全面改由 `tts_batch_runner.py` 全自動 TTS 配音（消除創作者手機補錄與因原生讀音錯誤反覆重抽影片之耗時）後，創作者每集實際投入工時如下（註：EP001 開拍前另需一次性 1–2 小時完成主角聲線定版驗收，屬開播前資產建設，不計入每集常態工時）：

| 人工環節 | v1.1 常線預估 | v1.2/v1.3 常線預估 | v1.2/v1.3 快線預估 | 省時來源 |
| :--- | :--- | :--- | :--- | :--- |
| Flow 瀏覽器產圖／影片手動操作與搬檔 | 25–40 分鐘 | **0 分鐘**（自動化） | **0 分鐘**（自動化） | `flow_batch_runner.py` 驅動 `gflow-cli` 統一排隊與命名 |
| 單句補錄／對白重抽配音 | 5–10 分鐘（偶發救火） | **0–2 分鐘**（僅檢核單句重抽） | **0–2 分鐘** | `tts_batch_runner.py` 全自動逐句生成，免真人錄音 |
| QC-1 首幀連戲人工逐張核對 | 10–15 分鐘 | **3–5 分鐘** | **2–3 分鐘** | `visual_qc_helper.py` 四維自動比對，僅審被標記項＋新造型 |
| QC-1.5 動態預演審整集節奏與 TTS 聽感 | —（無此段） | **≤ 3 分鐘** | **0–1 分鐘**（0 GPU 靜態板） | 預演掛入正式 TTS，一次攔截節奏與發音返工 |
| QC-2 挑片看板集中拍板 | 25–35 分鐘 | **15–25 分鐘** | **8–12 分鐘** | 雙引擎成品統一進單一 `review.html`＋技術自動刪廢片（無須因原生對白誤讀報廢好畫面） |
| QC-3 終審簽核與手動發布 | 15–20 分鐘 | **10–15 分鐘** | **10–15 分鐘** | 移除 IG Collab 聯名授權往復流程＋自動化事實角標與社群包 |
| **創作者單集總人工耗時** | **75–110 分鐘** | **31–50 分鐘**（省 ~55%） | **20–33 分鐘** | **創作者聚焦於預演節奏、挑片拍板與終審三項高槓桿決策** |

---

## 2. 工具路由表（Tool Routing Matrix）

### 2.1 一致性技術棧與六層輕量資產銀行（v1.4 升級，V1.4-02／V1.4-04）
所有鏡頭嚴格依序套用四層一致性防線，並以「**Git 規格層（<1MB YAML/Markdown）＋ 本地／Google Drive 媒體層**」構成之**六層輕量資產銀行**作為底座：
1. **底座層（六層輕量資產銀行＋`@ASSET_ID` 顯式引用）**：
   - **① 身分層（`bible/characters/`）**：對接 `MASTER_FACE_DECISION.md`，鎖定主角唯一基準臉（Creator 本人肖像原型 `fanli-master-B-userface.png`）、解剖方位防錯規則、現代三視圖（正／45°／背）與跨年齡型態；配角採輕量角色卡（正＋45° 兩視圖即可，不做到主角級全套）。
   - **② 服裝層（`bible/costumes/`）**：對接 `COSTUME_REGISTRY.md`，採「一卡一 ID」鎖定各套造型（如 `FANLI-OUTFIT-01` 現代丁案、`02` 春秋布衣、`03` 春秋上大夫朝服、`04` 陶朱公鉅賈佔位）。
   - **③ 場景層（`bible/locations/`）**：定義光線色溫錨點、機位清單、禁則與基準多機位空鏡圖（`casting/locations/`），避免換鏡色溫／家具漂移。
   - **④ 英雄道具層（`bible/props/`）**：定義特寫道具尺寸、材質、無可讀字規範與特寫基準圖（避免特寫翻合約、捏方孔錢變形亂碼）。
   - **⑤ 聲音層（`bible/voices/`）**：`voice_id`、`model_id: eleven_v4`、生成參數、發音修正表與驗收 SHA256（詳見第 4.2 節）。
   - **⑥ 負參考與譜系層（`bible/negative_pack/` ＋ `bible/assets_manifest.yaml`）**：按時代（現代／春秋布衣／朝服）拆分 Negative Prompt 模板，並於本地 `casting/negative_examples/`（不進 Git）歸檔典型失敗反例圖（傷痕跑側、多指、漢式大袖）供 QC 視覺比對；所有核准資產統一登錄於 **`bible/assets_manifest.yaml`**（欄位：`asset_id`、`layer`、`parent_ref`、`engine/model`、`seed`、`prompt_hash`、`sha256`、`drive_path`、`status`）。*技術註記：seed 僅於「同模型版本＋同參考圖＋同提示詞」下具重現與局部微調可追溯性，無法跨引擎（Flow→H3→Wan）鎖臉。*
   - **`@ASSET_ID` 顯式引用與 Just-In-Time 紀律**：分鏡表與 `script_pack.json` 須以 `@ASSET_ID` 顯式引用資產銀行（例：`@FANLI-OUTFIT-01`、`@LOC-01`、`@PROP-01`、`@ACHENG-01`、`@XIA-01`）。Phase 3 嚴守 **Just-In-Time 原則**，僅建 **EP001 當集入鏡之最小資產集規格**（場景 `LOC-01` 新創辦公室／`LOC-02` 范蠡工作室 6 機位、道具 `PROP-01` 4cm 古銅方孔錢／`PROP-02` 舊銅腕錶／`PROP-05` EP001 合約附件與備忘錄、配角 `ACHENG-01` 阿呈／`XIA-01` 小夏兩視圖、主角聲線 `FANLI`；古裝道具隨閃回再補）；自動化 manifest 校驗排至 Phase 5。
2. **主體綁定層**：送進 Google Flow（Ingredients / 參考圖綁定）或 `minimax-h3-video`（Ref2V 多參考圖保臉）。
3. **首尾幀鎖定層**：每鏡必備專屬首幀圖（I2V），需要精準鏡頭銜接時補尾幀圖（First+Last Frame）。
4. **進階擴充層（Phase 5+ 條件式角色 LoRA，現行 Phase 3–4 停用）**：依 Creator 2026-11-27 裁示鎖定減法紀律，**Phase 3–4 不預訓角色 LoRA**（原因：① 現行免費 `gflow i2i` 單圖跨角度／跨朝代已實測 100% 過關；② 圖像 LoRA 僅作用於 ComfyUI `flux-klein`/`sd-latest` 首幀，無法載入 Flow／H3 影片引擎；③ 現有棚拍定妝照屬單一深灰棚光，硬訓必導致灰棚光過擬合與證件照僵硬表情）。未來僅於 **Phase 5+ 同時滿足兩項觸發門檻**始啟動訓練：① 已累積 **≥25–30 張**多光影、多表情、多景別之核准正片高分劇照；**且** ② Google Flow 免費產圖收費／限流，被迫改由 ComfyUI `flux-klein`/`sd-latest` 承接大量主角首幀而參考鎖定過稿率 **< 50%**（權重須遵守 §6.1 肖像私密治理條款）。

### 2.2 產圖 Profile 路由表（首幀圖與視覺素材）

| 產圖工具 / Profile | 適用鏡頭與素材類型 | 判斷標準 | 執行方式與成本 |
| :--- | :--- | :--- | :--- |
| **Google Flow（免費產圖，Nano Banana 2.1 / Pro）** | 主角范蠡定妝基準圖、每集片頭 3 秒 Hook 首幀、電影感極強的英雄鏡頭首幀 | 畫質與光影要求最高、對表情張力極敏感；且 Flow 產圖免費 | `agy` 以 `gflow run --config` 自動批次產圖（保留瀏覽器操作備援），**0 Flow 點、0 Colab CU** |
| **`minimax-h3-image`** | 預定送進 `minimax-h3-video` 的對白首幀、同一角色多角度補圖 | 需與 H3 影片模型美學分佈最一致，降低 I2V 起手跳動 | `agy` REST 批量呼叫，極低 L4 耗時（~0.5 分鐘/張） |
| **`flux-klein`** | **常線自動化主力**：現代寫實人物中景、都市街景、辦公室、道具特寫 | 寫實度高、構圖與自然光最穩定，適合批量跑 60% 以上常規首幀 | `agy` REST 批量呼叫，低 L4 耗時（~0.7 分鐘/張） |
| **`qwen-image`** | **含繁體中文字元素的畫面**：台灣街景招牌、手機訊息介面、報紙頭版、新聞螢幕、簡報圖表 | 畫面需直接呈現正確中文字／數據文字（其他模型極易亂碼） | `agy` REST 批量呼叫，低 L4 耗時（~0.8 分鐘/張） |
| **`moss-image`** | 歷史閃回（古代范蠡、陶朱公意象）、抽象認知結構視覺、水墨／電影概念轉場 | 風格化藝術氛圍優先於純攝影寫實 | `agy` REST 批量呼叫，低 L4 耗時（~0.8 分鐘/張） |
| **`sd-latest`** | 需特定姿勢／構圖精準控制（ControlNet）、或未來載入范蠡專屬 LoRA 之鏡頭 | 標準提示詞難以控制的複雜雙人走位或嚴格透視 | `agy` REST 呼叫（MVP 期備用，進階期啟用） |

### 2.3 影片引擎路由表（核心決策矩陣）

| 影片引擎 / Profile | 適用鏡頭類型 | 對白與音訊（v1.3 翻轉） | 動作強度 | 保臉等級 | 單鏡淨時長（生成時長） | 成本特性與抽卡數 $N$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Flow（`omni_1_2_flash` 單一型號，由 `gflow-cli` 驅動）** | ① `SYS-01` 原生體積光全息鏡（AMD-05 v3 ＋ v2.4.1）<br>② 主角露臉之多人／群眾中景與反打（`MS`/`2S`/`OTS`）<br>③ 主角露臉且帶動態環境／細微肢體表演的非口型中景 | **對白全由 TTS 配音**；原生音訊僅於 `voice_mode=none` 且驗淨時選配保留，對白鏡一律使用段級 `library_roomtone` | 中（多人互動、火光水霧、微動作自然） | **高**（`nano2` 0 點鎖首幀 `i2v_first`，或獨立 `r2v` `ref_cap=7`；兩者互斥） | `3–15s` 逐秒計費（V1 產線穩態上限生成 `7.5s`，頭尾各剪 0.5s） | 吃月配額 1,050 Flow 點（實測 **`3.0 點／生成秒`**）；**永久禁用 `omni_flash`/`veo_3_1_fast`/`veo_3_1_quality`（`veo_3_1_fast` 即刻停用）**；依 Creator Q3 **不測 `veo_3_1_lite`**；靠雙幣別重平衡控量（EP-01 僅 11 鏡、~272–294 點） |
| **`minimax-h3-video`**（SM-7A 原生 4 槽 Ref2VA 主力 ＋ L3 白膜） | ① **全部 `lip_sensitive` 正臉對白特寫／近景**（SM-7A 4 槽 `max` `544×960` 防錯邊疤與口型節奏）<br>② 嚴格保臉閉唇反應 CU<br>③ 超 L1 複雜運鏡走位弧線（**L3 白膜 Ref2VA**，限 0–2 鏡／集，`≤5.0s`） | **對白全由 TTS 配音**；H3 提示詞須帶 `<d>[Chinese]…</d>` 取得自然口型節奏，**音景欄必採正面描述、嚴禁負面音頻詞**；組裝時捨棄原生人聲 | 中（常規對話肢體、L3 精準軌跡 `3–8%` 貼合） | **極高**（4 槽 Ref2VA `0/5` 錯邊疤實證） | 最短生成 **`≥4.0s (107f)`**、按 `5+17k` 網格實算（L4 4-ref 穩態 `≤5.8s/141f`，L3 硬鎖 `≤5.0s`） | 吃充裕 Colab L4（200 CU／月；4-ref 實測 `~0.16 CU/take`、`~4.5–5.5m`；L3 `~0.24 CU/take`）；不吃 Flow 點；地域授權灰區已登錄 §9.1，依 Creator 2026-11-27 裁示照原設計使用 |
| **`wan-ltx-video`（Wan 2.2）** | ① **高動作 B-roll**（奔跑、車流、人群抗議、翻找文件、滑手機、物品互動）<br>② 無須正面對口型的過肩／背影／大遠景 | 無原生對白（搭 TTS 旁白／畫外音＋環境聲／BGM） | **最強**（物理慣性與複雜運鏡佳） | 低–中（避免正面特寫） | 淨 3–5 秒（生成 4–6 秒，頭尾各剪 0.5s） | 吃 Colab L4（~4 分鐘/次）；常線 3–5 鏡；EP001 基準 $N=2\text{–}3$（EP002 起動態調整） |
| **`wan-ltx-video`（LTX）** | ① **階段 3.5 低成本動態預演（Animatic）主力**<br>② **快線急件過場**、1.5–2.5 秒快切蒙太奇<br>③ 抽象數據流／光影轉場 | 無原生對白（預演掛正式 TTS 對白，**不驗口型**；正片搭 TTS／BGM） | 中（時間拉長易漂移） | **低（禁用於主角正臉）** | 正式鏡 **嚴限淨 1.5–2.5 秒**（預演鏡依 TTS 鏡長跑低解析） | 極省算力（正式 ~1.5 分鐘/次、低解析預演 ~0.5 分鐘/次）；正式 $N=2$、預演固定 $N=1$ |
| **`ffmpeg` 2.5D 動態圖卡（CPU）** | ① 財報／新聞截圖／時間軸證據展示<br>② 利益結構關係圖解說<br>③ 快線 FACT 段落畫面 | 搭 TTS 對白／旁白或現場音效 | 緩慢推拉縮放（Ken Burns） | 不適用（100% 資訊保真） | 淨 2–4 秒（或依對應 TTS 秒數鎖定） | **0 GPU、0 Flow 點**，100% 一次成片（固定 $N=1$ 不抽卡），文字絕不亂碼 |

> **Phase 5+ 影片引擎觀察名單：LTX-2.5（v1.4 增列，V1.4-04）**：Lightricks 發布之 22B 模型 **LTX-2.5** 支援原生同步音訊與多鏡頭生成，採 **LTX Community License（年營收 US$10M 以下免費商用）**。列入 **Phase 5 觀察名單**，不於 Phase 3–4 導入；日後評估須先實測兩項未查證門檻：① 現有 `comfy-colab-kit` 之 `wan-ltx-video` profile 內裝版本是否相容；② 22B 權重於 Colab L4（24GB VRAM）能否不 OOM 實跑且單鏡耗時達標。

### 2.4 自動化路由判斷規則與雙幣別優先序（`shot_router.py`｜v1.4.1 修訂）

> **雙幣別配額鐵律（`Equal-Quality CU-First`）**：Flow 點數（1,050 點／月）為稀缺瓶頸、Colab 算力（200 CU／月）為充裕資源。路由優先將對白特寫、無正臉動作／空景／插鏡與 L3 複雜運鏡分配至 Colab CU，稀缺 Flow 點數專留予 `SYS-01` 全息、主角露臉多人／群眾與動態環境中景。**Flow 端永久鎖定 `omni_1_2_flash` 單一型號（永久禁用 `omni_flash`/`veo_3_1_fast`/`veo_3_1_quality`，`veo_3_1_fast` 即刻停用；依 Creator Q3 不測 `veo_3_1_lite`）。**

```text
# 0) 啟動前成本護欄查詢（詳見 8.4 節）
budget = query_budget_guard()  # gflow credits user --json + gpu_usage.jsonl

# 1) 階段 3.5 動態預演（僅常線）
IF mode == "animatic":
    → 證據卡走 CPU 草稿；其餘鏡頭走 wan-ltx-video (LTX, 384x672/512x896, N=1)

# 2) 正式抽卡引擎路由（對齊 Spec v2.4.2 硬鎖與雙幣別最大化）
IF shot.type == "evidence_card" OR shot.requires_exact_chart:
    → CPU ffmpeg 2.5D 動態圖卡（0 點 / 0 CU，N=1）
ELSE IF shot.lip_sensitive == True OR (shot.face_lock_level == "strict" AND shot.shot_size IN ["CU", "MCU"] AND NOT shot.sys01_solo):
    → Colab L4: minimax-h3-video 原生 4 槽 Ref2VA（544x960 max，最小生成 4.0s/107f；花充裕 CU，Demo 不豁免）
ELSE IF shot.control_method == "L3_clay_ref2v":
    → Colab L4: minimax-h3-video L3 白膜 Ref2VA（≤5.0s, match, ≤0.35MP；每集限 0–2 鏡；花充裕 CU）
ELSE IF shot.face_visible == False AND NOT shot.sys01_in_frame:
    # Equal-Quality CU-First：無正臉空景／背影／道具／動作一律花充裕 CU，不燒 Flow 點數
    IF shot.target_net_sec <= 2.5 AND shot.motion_intensity != "high":
        → Colab L4: wan-ltx-video (LTX，硬鎖淨時長 ≤ 2.5s；若微冒煙/實測不達標則降轉 Wan 2.2 或 L4 ffmpeg)
    ELSE:
        → Colab L4: wan-ltx-video (Wan 2.2，高動作／道具／背影／環境空景)
ELSE IF budget.flow_allows(track, shot.priority):
    # 稀缺 Flow 點數專款：SYS-01 全息 (AMD-05 v3 + v2.4.1)、主角露臉多人/群眾、動態環境 MS/2S/OTS
    # Flow 端永久單一型號（Creator Q3 定案）：僅用 omni_1_2_flash，嚴禁三款退役模型且不跑 veo_3_1_lite
    → Google Flow: omni_1_2_flash (i2v_first，3.0 點/s)
ELSE:
    # Flow 警戒降級補位（黃／橘／紅燈）
    → Colab L4: minimax-h3-video (Ref2VA) 或 wan-ltx-video (Wan 2.2)

# 3) 動態抽卡倍率查表
N = resolve_dynamic_n(episode_id, shot.shot_type, engine, track, yield_log)
```

#### 2.4.1 抽卡倍率動態化規範（`yield_log.jsonl` 驅動）
為避免高過稿鏡頭白燒算力、低過稿鏡頭反覆補抽拖延工時，`shot_router.py` 的抽卡數 $N$ 自 v1.2 起改為**「鏡頭類型（`shot_type`）× 引擎（`engine`）× 歷史過稿率」動態查表**：

1. **過稿紀錄回寫（`metrics/yield_log.jsonl`）**：
   - 每集於 QC-2 挑片鎖定並匯出 `selected_takes.json` 時，由 `review_sheet_gen.py` 自動逐鏡回寫一筆 JSONL 紀錄：
     ```json
     {"episode_id":"EP001","track":"regular","shot_id":"S03","shot_type":"hero_dialogue","engine":"omni_1_2_flash","takes_generated":3,"takes_usable":2,"selected_take":"t02","fail_reasons":["t01:lip_drift"],"recorded_at":"2026-11-30T14:20:00+08:00"}
     ```
   - `takes_usable` 定義為「通過 QC-2 技術與連戲門檻、達可發布水準之片段數（含入選與可用備選）」，歷史過稿率 $Y = \sum \text{takes\_usable} / \sum \text{takes\_generated}$。
2. **啟用時機（與 5.3 節 MVP 校準銜接）**：
   - **EP001（基線集）**：強制沿用 v1.1 基準定值（Flow $N=2\text{–}3$、H3 常線 $N=3$／快線 $N=2$、Wan $N=2\text{–}3$、LTX $N=2$），並於 QC-2 後產生首份 `yield_log.jsonl` 實測基線。
   - **EP002 起（正式啟用動態表）**：完成 5.3 節 MVP 校準回填後，`shot_router.py` 以最近滑動視窗（最近 3 集或最近 ≥10 鏡，未滿則取全量歷史）查表決定每鏡 $N$。
3. **動態倍率調整規則表**：

| 條件（依 `shot_type × engine` 統計） | 抽卡數 $N$ 調整動作 | 邊界與附加觸發動作 |
| :--- | :--- | :--- |
| **樣本不足**（累積 $< 5$ 鏡，含 EP001） | 維持 v1.1 基準定值 $N_{\text{base}}$ | 記錄為冷啟動樣本，不強行升降 |
| **高過稿率（$Y > 60\%$）** | **降檔**：$N = \max(N_{\min},\, N_{\text{prev}} - 1)$ | 保底：常線英雄鏡 $N_{\min}=2$、常規鏡 $N_{\min}=1$、快線 $N_{\min}=1$；直接省 Flow 點數與 CU |
| **正常過稿率（$25\% \le Y \le 60\%$）** | **維持**：$N = N_{\text{prev}}$ | 落在業界預期成片率區間，維持穩定 |
| **低過稿率（$Y < 25\%$）** | **升檔**：$N = \min(N_{\max},\, N_{\text{prev}} + 1)$ | 上限：常線 $N_{\max}=4$、快線 $N_{\max}=3$；**同步於 `shot_plan.json` 發出 `SUGGEST_ENGINE_SWITCH` 建議（換引擎或強化首幀／調整解析度）**；若連續 2 集低於 25%，由 Muse 與創作者檢討修改 `routing_rules.yaml` |
| **2.5D 證據圖卡／階段 3.5 預演** | 固定 $N = 1$ | 不受動態倍率表影響 |

### 2.5 Flow 模型退役後常態架構（2026-12-05 起：`Omni 1.2 Flash` 單一型號主力｜三款退役模型永久封殺）

依本機 `gflow models list --json`（`gflow v0.107.0`）實查確認：**`omni_flash`（1.1）、`veo_3_1_fast` 與 `veo_3_1_quality` 均於 `2026-12-05` 退役**，且清單中無 Veo Fast/Quality 繼任者；留存且無退役日之影片模型為 **`omni_1_2_flash`**（`ref_cap=7`、`3–15s`、`3.0 點/s` 實測）、`veo_3_1_lite`（`ref_cap=3`、`4/6/8s`）與帳號受限之 `veo_3_1_lite_lower_priority`（產圖模型 Nano Banana 2.1 / Pro 維持免費無退役日）。全線路由自 2026-11-28 起依 Creator 23:03 拍板永久定調如下：

1. **三款退役模型永久禁止依賴，`veo_3_1_fast` 即刻停用**：任何規格表、`named_shots.yaml`、`shot_router.py` 預設值或正片／Demo，**即日起 100% 永久禁止使用 `omni_flash`（1.1）、`veo_3_1_fast` 與 `veo_3_1_quality`**。`veo_3_1_fast`（20 點固定、DEMO-02 v1 六類失敗）**即刻停用（retired-from-use immediately）**；`veo_3_1_quality`（100 點、`ref_cap=0`、7 天絕版無法重拍）於 EP-01 與 DEMO-03 裁定 **`0` 鏡（NONE）**。
2. **Flow 端永久鎖定 `omni_1_2_flash` 單一型號（Creator Q3 裁定：不測 `veo_3_1_lite`）**：`omni_1_2_flash` 全面取代舊版 v1.4 之 `veo-fast`/`veo-quality` 角色，並與已鎖定之 **Colab H3 4-ref 對白特寫**、**H3＋L3 白膜** 與 **Wan 2.2／LTX 無臉動作過場** 組成穩定雙幣別混合產線；**不執行 `veo_3_1_lite` 畫質探針亦不列入標準路由**，**12-05 退役對本產線零停機衝擊**。
3. **單一供應商韌性與 WAF 護欄**：批次呼叫 Flow（含 0 點 `nano2`）須分批間隔防 WAF HTTP 403 冷卻；若 Flow 長期受限，全線可依 §8.4 紅燈規則無縫轉入 Colab H3＋Wan 2.2（200 CU 充裕度足以獨立兜底 5 集／月，且全 ElevenLabs TTS 零聲線斷層）。

**雙重受阻／大動作場面之條件式商業 API 備援（Kling 4.0 API，v1.4 新增，V1.4-04）**：
- **現行立場（減法紀律，Creator 2026-11-27 裁示）**：Phase 3–4 **不購買 Kling 或其他付費影片月費訂閱**（前 10 集 90% 以上為 5–8 秒克制對話與道具互動，非高動態打鬥，且現行 Flow 1,050 點＋Colab 200 CU 尚未測出極限）。
- **唯一觸發條件（僅於 Phase 4/5 符合任一條件始啟動評估）**：
  - **觸發 A（Flow `omni_1_2_flash` ＋ H3 雙重受阻）**：Flow `omni_1_2_flash` 出現不可控限流／下架，**且** Colab `minimax-h3-video` Ref2V 補位因畫質未過關或授權紅線無法承接。
  - **觸發 B（題材進入動作大場面）**：長篇主線進入春秋大場面／複雜物理動作戲，Wan 2.2 過稿率連續兩集 **< 25%**。
- **觸發時原則**：優先評估**按量計費商業 API**（如 Kling 4.0 官方預付包或第三方 API，僅補每集 2–3 顆英雄鏡，不綁常態月費且便於腳本調用），且送圖前須由 Creator 單獨簽核本人肖像跨境雲端條款。

### 2.6 9:16 目標解析度設定與耗時影響（Colab L4 落地規範）
最終成片統一輸出 **1080×1920（9:16，30fps）**。考量 Colab L4（24GB VRAM）記憶體上限與抽卡吞吐量，AI 影片階段採**「原生 9:16 中高解析度生成 ＋ `drama_assembler.py` 統一 Lanczos 升頻至 1080×1920」**策略；送入各影片引擎前，所有核准首幀圖須先標準化為精準 9:16 比例（建議 `768×1344` 或 `1080×1920`）。

| 影片 Profile | 9:16 解析度控制參數 | 基準目標解析度（常線／英雄補位） | 降載／快線備選解析度 | 對應第 8 章耗時初估與校準狀態 |
| :--- | :--- | :--- | :--- | :--- |
| **`minimax-h3-video`**（Ref2V / I2V） | 以 `megapixels` 總像素參數搭配 9:16 首幀長寬比自動換算（對齊 16／32 倍數） | **`megapixels ≈ 1.03`（設 `1.0`）→ 約 `768×1344`**（`768×1344 ≈ 1.03 MP`，兼顧正臉細節與字體邊緣） | `megapixels ≈ 0.52–0.59` → 約 **`544×960` 或 `576×1024`**（快線或 L4 實測超時時啟用） | 第 8 章暫估 `5.0 分鐘／次`；**768×1344 實測耗時與 VRAM 峰值未知，列為 MVP 校準項（5.3 節）** |
| **`wan-ltx-video`（Wan 2.2）** | 直接指定 9:16 `width × height`（對齊 16／32 倍數） | **`720×1280`**（720p 豎屏級距，約 `0.92 MP`，保留動作紋理） | **`480×832`**（480p 豎屏級距，約 `0.40 MP`，搭配動態模糊與後製升頻） | 第 8 章暫估 `4.0 分鐘／次`；**480×832 vs 720×1280 實測耗時差未知，列為 MVP 校準項（5.3 節）** |
| **`wan-ltx-video`（LTX）** | 直接指定 9:16 `width × height`（對齊 32 倍數） | **`576×1024`**（或 `544×960`，1.5–2.5s 快切過場免跑滿 720p+ 以防閃爍） | **`384×672` 或 `512×896`**（階段 3.5 低成本動態預演 Animatic／極速快線） | 正式檔初估 `1.5 分鐘／次`、預演檔初估 `0.5 分鐘／次`；**實際 9:16 耗時未知，列為 MVP 校準項（5.3 節）** |

**解析度拉高對單次生成耗時的影響方向**：
- 擴散／DiT 影片模型之時空注意力計算量隨像素數（寬 × 高）呈**超線性增長（介於 $O(P)$ 至 $O(P^2)$ 之間）**，同時顯著推升 VRAM 占用。
- **方向性預期**：將輸出由 480p 豎屏（`~0.40 MP`）拉升至 720p／`768×1344`（`~0.92–1.03 MP`，像素數約 2.3–2.6 倍）時，單次 L4 生成耗時**必然大幅拉長（預期方向為 2 倍以上）**；若高解析度搭配較長秒數逼近 L4 24GB VRAM 門檻而觸發模型權重 CPU Offloading，耗時更會出現**階躍式暴增**。
- **誠實標記原則**：上述各 profile 在本機 `comfy-colab-kit`＋L4 上之精確單次秒數與 OOM 臨界點目前**尚未實測（未知）**，本文件不假裝已知；第 8 章所列分鐘數僅為待驗證初估，須於 EP001 完成第 5.3 節(c) 實測後回填修正，並依實測決定採「全面 768×1344 / 720×1280」或啟用下方「H3 同引擎兩段式降本備案」。
- **H3 同引擎兩段式降本備案（低清挑片→升頻，v1.4 新增，V1.4-03）**：若 EP001 實測（§5.3(c)）發現 `minimax-h3-video` 目標檔 `768×1344` 在 L4 上單次耗時超標（>8–10 分鐘）或 OOM，對**常規中景 H3 鏡頭**改採同引擎兩段式——先以 H3 降載檔 **`544×960`（~0.52 MP）** 跑 $N=3$ 抽卡，於挑片頁同步掛載 `audio_tts/*.wav` 選出**口型節奏與表演最自然的 1 支**，再僅對該支入選片段做高清放大（Phase 3/4 先採 `ffmpeg` Lanczos；Phase 5 視需求加掛輕量影片超分模型）。此路徑因不跨引擎重算而**完整保留挑中之口型與表演節奏**，預估可實質省下 **30%–45% Colab CU**；惟 `544×960` 放大至 1080×1920 於大特寫易微糊，故**限定僅用於常規中景**，片頭 Hook 與情緒特寫維持 `768×1344` 或 Flow。

---

## 3. 快線設計（重大時事快速反應產線）

### 3.1 目標時效（SLA）
當重大時事爆發並完成上游劇本包人工核准後：
- **標準快線（60–90 秒，10–14 鏡）**：目標 **3.5 小時內** 產出可發布成片＋Threads 預告素材。
- **極速快訊版（45–60 秒，8–10 鏡，僅用常駐工作室＋證據圖卡）**：目標 **2.5 小時內** 出片。

### 3.2 快線 3.5 小時壓縮時間軸

| 時段 | 耗時 | 並行動作 | 負責者 |
| :--- | :--- | :--- | :--- |
| **T+0:00 – T+0:20** | 20 分鐘 | `pack_validator` 驗證（QC-0）→ **`tts_batch_runner` 於 VM 直呼 ElevenLabs v4 API 逐句產完快線全集對白（<1 分鐘，0 GPU）並鎖定每鏡秒數**＋成本護欄查餘額＋`shot_router` 自動切換 `FAST` 模式；掛載**預存「范蠡工作室 6 機位首幀庫」**，僅補生成 3–5 張新事件首幀並經 `visual_qc_helper` 自動比對（QC-1 僅審標記項）。**跳過階段 3.5 GPU 動態預演**（10 秒 CPU 靜態首幀＋正式 TTS 對白快檢節奏即放行） | `agy` 自動 ＋ `Muse` 確認標記項與發音（QC-1） |
| **T+0:20 – T+1:45** | 85 分鐘 | **雙引擎全自動並行抽卡（創作者免守瀏覽器）**：<br>• `flow_batch_runner` 自動透過 `gflow-cli` 跑 **2 顆核心鏡**（片頭 3 秒 Hook＋結尾金句，抽 $N=2$，可帶對白提示取得口型節奏）<br>• `comfy_batch_runner` 同步喚醒一次 Colab L4 跑完 4 顆 H3 對白鏡（$N=2$）＋2 顆 Wan/LTX 快切（$N=2$），並於 CPU 產出 2–3 顆 2.5D 新聞證據動態卡；成品統一命名匯入 `clips_raw/` | `agy` 全自動並行（`flow_batch_runner` ∥ `comfy_batch_runner`） |
| **T+1:45 – T+2:15** | 30 分鐘 | `auto_tech_qc` 自動刪廢片並輸出 `review.html`（頂部顯示即時餘額）；Muse 與創作者 10–15 分鐘完成挑片鎖定（QC-2，自動回寫 `yield_log.jsonl`）；若單句 TTS 發音微瑕，直接 `tts_batch_runner --shots S{NN}` 單句糾音重抽（<15 秒，免真人錄音）；若單鏡近景口型貼合度不佳，優先以證據卡／B-roll 切鏡化解 | `agy` ＋ `Muse` ＋ `創作者` |
| **T+2:15 – T+2:50** | 35 分鐘 | `drama_assembler` 全自動剪輯（頭尾各剪 0.5s、**以 TTS 對白為準對位、原生音訊只混環境聲／音效層並捨棄原生人聲**、套用預設快線 BGM 模板、-14 LUFS、TTS 音訊時間軸繁中字幕、事實分層角標＋片尾聲明卡）＋自動裁切 Threads 15 秒預告（冷啟動引爆素材） | `agy` 自動 |
| **T+2:50 – T+3:30** | 40 分鐘 | 創作者終審成片與**事實分層核對**（QC-3），必要時微調字幕或單句重抽 TTS 重封裝（<3 分鐘）；同步 Drive 歸檔並**人工手動發布**獨立新帳號 IG Reels / Threads / Shorts＋Personal Lab 來源快訊頁 | `創作者` 終審發布 ＋ `agy` 歸檔 |

### 3.3 快線「可降級」與「絕不可省」紅線對照表

| 類別 | 項目 | 處置規範 |
| :--- | :--- | :--- |
| **可降級（省時 50%+）** | **階段 3.5 低成本動態預演（Animatic）** | **寫死規則：快線預設完全跳過 GPU 動態預演**，改以 10 秒 CPU 靜態首幀串接快檢節奏（理由見 1.3 節：快線鏡數少、複用常駐 6 機位結構穩、省下 20–30 分鐘關鍵時效） |
| **可降級（省時 50%+）** | 場景多樣性 | 優先使用「范蠡工作室預核准常駐首幀庫（6 機位）」，免重新定妝與場景測試 |
| **可降級** | B-roll 製作方式 | 以 `qwen-image` / 公開圖表＋`ffmpeg` 2.5D 動態證據卡＋LTX 2 秒快切取代高耗時動作戲 |
| **可降級** | 抽卡倍數與配角精細度 | 抽卡數從 $N=3$ 降至 $N=2$；臨時配角採背影／側面／輪廓剪影，不花時間重抽完美正臉 |
| **可降級** | 音樂與長文配套 | BGM 直接套用 3 套預設快線情緒包；Personal Lab 深度證據文可先上「精簡來源列表頁」，12–24 小時內補完深度長文 |
| **絕不可省（紅線）** | **事實分層標記與來源時間戳** | **只准更嚴、不可放鬆**！突發新聞流言多，所有 `FACT / INFERENCE / HYPOTHESIS / FICTION` 角標與片尾聲明卡必查必上 |
| **絕不可省（紅線）** | **專屬首幀圖家規** | 仍須逐鏡指定專屬首幀（允許複用已核准常駐機位圖），禁止無首幀裸跑 T2V |
| **絕不可省（紅線）** | **主角連戲底線與頭尾各剪 0.5s** | 范蠡不可變臉或服裝突變；`ffmpeg` 自動頭尾各剪 0.5 秒流程維持全強制 |
| **絕不可省（紅線）** | **發布前創作者人工核准** | 即使再趕時事，仍嚴禁自動發布；必須完成 QC-3 人工簽核後手動上架 |

---

## 4. 聲音總策略：全面 TTS 配音與原生環境聲分離混音（v1.3 定案翻轉）

依聲音方案深度研究報告（`VOICE_RESEARCH.md`，2026-11-27）與創作者拍板定案：**本產線自 v1.3 起全面翻轉聲音策略——所有對白改由全合成 TTS 配音，首選 ElevenLabs（`eleven_v4`）＋ Voice Design 全合成聲線（不用真人配音、不用創作者錄音、不 clone 未授權真人聲音）；Veo 3.1／MiniMax H3 的原生音訊僅保留環境聲、音效、音樂層，原生人聲於組裝時一律捨棄。**原第 9.2 節決策 3 之 A 案（創作者手機原聲補錄）正式作廢，「退回軌」改制為「TTS 備援梯隊」。

### 4.1 決策背景、主流程與口型貼合標準

#### 4.1.1 策略翻轉決策背景（為何棄原生人聲改全面 TTS）
1. **跨集跨引擎聲線固定只能由「單一 TTS ＋ 單一 `voice_id`」保證**：Veo 3.1 與 MiniMax H3 屬不同影片引擎，且同引擎跨鏡生成的原生對白音色必然漂移，亦無法於事後用同一聲線補錄單句；改採單一鎖定 `voice_id` 後，全劇跨集、跨引擎（甚至未來切換 H3 補位）主角聲線 100% 恆定，且可逐句重生成、逐字糾音、精準對齊字幕時間軸，品管成本遠低於原生人聲（每集 TTS 費用僅 ~US$0.056，相對影片成本可忽略）。
2. **選型第一關是「台灣讀音」（硬門檻優先於音色與情緒）**：依第三方盲聽實測（2026 年台灣配音 9 模型同稿盲聽，以「垃圾、企業、危險、星期」四詞檢驗台灣／大陸讀音）：
   - **關鍵鐵律**：**克隆只學到音色，讀音由模型本身的訓練語料決定**。
   - **實測結果**：**ElevenLabs v4 過關**（原文直送免換字；上一代 v3 則需逐字換字且聲調多錯，版本差異極大，因此**強制指定 `eleven_v4`**）；**MiniMax Speech 0/4 全錯淘汰**（克隆亦救不回）；**Fish Audio 該次盲聽偏大陸讀音**（聲音庫雖有台灣腔條目但未實測，啟用前須先過四詞驗收）。
3. **零版權與零真人依賴**：以 Voice Design 文字描述生成全合成專屬聲線，不碰任何未授權真人聲源，也完全免除創作者進錄音室或手機補錄的體力負擔。

#### 4.1.2 聲音主流程（聲音先行 → 影片帶提示生成 → 分離混音對位）
本流程直接銜接 v1.2 已建立之 `audio_ref`／`duration_from_audio` 契約，將「聲音先行」升格為所有含對白鏡頭之標準主流程：

```text
[1. 劇本對白定稿] (script_pack.json，含 speaker、dialogue、tts_emotion_tags)
        │
        ▼
[2. TTS 逐句生成（聲音先行）] tts_batch_runner.py（VM 直呼 ElevenLabs v4 API，0 GPU）
        │  • 載入 bible/voices/{char_id}.yaml（voice_id、model_id、參數、發音修正表）
        │  • 輸出 audio_tts/EP{NNN}_{TRACK}_{SHOT}_tts_v{V}.wav（檔名對齊 shot_id）
        │  • ffprobe 量測每句實際秒數 D_audio → 加呼吸緩衝 (+0.3s~+0.5s) 鎖定淨時長
        │  • 自動回寫 audio_ref 與 duration_from_audio: true 交給 shot_router.py
        ▼
[3. 影片生成（帶對白提示取得口型與表演節奏）] flow_batch_runner / comfy_batch_runner
        │  • 依 TTS 鎖定淨時長 + 1.0s（家規頭尾各剪 0.5s）生成影片
        │  • 正面露臉對白鏡於影片 prompt 帶入台詞與語氣提示，引導模型產生自然說話口型、
        │    停頓、眼神與手勢表演節奏（僅取視覺表演與環境聲，不依賴其原生人聲發音）
        ▼
[4. 組裝與分離混音] drama_assembler.py（ffmpeg 自動批處理）
        │  • 頭尾各裁 0.5s → 以 TTS 正式對白為唯一人聲主軌對位
        │  • 影片原生音訊：人聲頻段／原生對白一律捨棄；僅於環境聲／無對白動作／場景音效
        │    鏡頭保留低位環境聲與音效層（正臉對白鏡原生音軌預設靜音，改疊場景環境底噪＋SFX）
        │  • 混音規格：組裝前先統一 24fps/48kHz 立體聲，對環境聲／SFX 底床執行
        │    loudnorm=I=-16:TP=-1.5:LRA=11（配首尾 0.04–0.06s 淡入淡出）；
        │    TTS 靜音修剪＋固定 EQ，四軌混音母帶響度正規化至 -14 LUFS（True Peak -1.5 dBTP）；
        │    BGM 與環境聲／音效層透過 sidechaincompress 自動閃避（Ducking -12 dB）
        │  • 字幕（.ass）：直接以 TTS 音檔實測時間軸為基準生成
```

> **原生音訊處理補充規則**：在正臉帶對白提示生成的影片中，Veo 3.1／H3 原生音軌常將人聲與微弱環境聲混在同一立體聲軌。為避免原生人聲與 TTS 疊出「雙重人聲殘影」，組裝預設規則為：**① 含對白鏡頭（正臉帶台詞提示）→ 捨棄原片音軌，以 TTS 對白＋對應場景環境底噪庫（Room Tone）／SFX 補齊現場感**（僅在確認原片僅具純音效無殘留人聲、或經人聲分離驗證無漏音時，始保留原片環境聲層）；**② 無對白鏡頭（動作 B-roll、過場空鏡、氛圍鏡）→ 保留 Veo 3.1／H3 原生環境聲／音效層**，壓低電平與 BGM 融合。

#### 4.1.3 口型貼合的取捨與可接受標準
全面轉向 TTS 配音後，放棄「靠原生人聲硬賭聲線不漂移」而換取「100% 固定台灣腔聲線＋逐句可控演技」，在正面對白鏡上必然面對**「TTS 對白 vs 畫面口型貼合度」**的工程取捨：
- **核心取捨原則**：**聲線一致與台灣讀音正確（第一優先）＞ 情緒演技與節奏（第二優先）＞ 逐音節精準對唇（第三優先）**。不額外引入高算力／易失真的二次對嘴模型（避免臉部糊化或恐怖谷），而是靠「**TTS 聲音先行鎖定鏡長 ＋ 影片生成帶台詞提示取得表演節奏 ＋ 景別與剪輯調度**」達成自然觀感。
- **可接受標準（QC-2／5.3 節評分基準）**：
  1. **起迄對拍**：人物開口起點與閉口停頓和 TTS 對白起迄誤差控制在約 **±0.3 秒以內**（必要時於 `selected_takes.json` 設定微調 `audio_offset_ms` 或裁切起點對位）。
  2. **節奏與張合自然**：長句期間嘴部有自然開合、呼吸與表情推進，不出現「**長達 >0.8 秒全程緊閉雙唇卻有對白**」或「**對白已結束超過 0.8 秒人物仍大幅張嘴唸詞**」的顯著穿幫。
  3. **視覺景別分散風險與預演標記（`LIP_SENSITIVE`）**：單集正面超近景特寫對白佔比控制在合理比例，穿插中景、微側臉、手部／全息數據板互動、過肩與 2.5D 證據卡（J-cut／L-cut 剪輯），讓觀眾注意力留在推理資訊與角色神態而非盯著唇形；並於階段 3.5（QC-1.5）同步標註所有正臉特寫開口鏡（`LIP_SENSITIVE`），凡單句過長者當場以切鏡結構拆解。
  4. **不達標處置（嚴禁退回漂移原生人聲）**：若某顆正面近景鏡頭實測口型落差明顯出戲，依序採三種解法：① 改選同鏡其他抽卡 take 或微調裁切偏移（`audio_offset_ms`）；② 以中景／反應鏡／證據圖卡／B-roll 切鏡覆蓋該句中段；③ 僅針對該句重抽影片（不更動已鎖定之 TTS 聲線）。**任何情況皆不為遷就口型而切回原生人聲。**
  5. **Phase 5 口型進階備案（v1.4 新增，V1.4-03）**：若 EP001 實測（§5.3(b)）發現「TTS 先行＋影片 prompt 帶台詞提示＋景別調度」在少數近景特寫仍低於 **3.8 / 5.0 分**，則於 **Phase 5** 針對每集 2–3 顆關鍵正面特寫評估 Colab 開源音訊驅動口型節點（**Wan 2.2 語音驅動**或 **LatentSync**），現行 Phase 3–4 不提前引入。

---

### 4.2 角色聲線資產規格（Voice Bible）與定版流程

#### 4.2.1 聲線資產檔案規格（`bible/voices/{char_id}.yaml`）
沿用既有 `bible/voices/{char_id}.yaml` 路徑與 YAML 格式並全面擴充，納入 Git 版本化管理，作為 `tts_batch_runner.py` 與 `pack_validator.py` 的唯一聲線真相來源：

```yaml
char_id: FANLI
display_name: 范蠡（現代轉世）
status: LOCKED                       # DRAFT | LOCKED（未達 LOCKED 禁止進入 EP 量產）

tts_engine:
  provider: elevenlabs               # 首選 elevenlabs；備援 fish_audio | cosyvoice3 | azure_zhtw
  voice_source: voice_design         # voice_design（全合成）| voice_library（合規庫聲）；嚴禁未授權真人克隆
  voice_id: "<LOCKED_ELEVENLABS_VOICE_ID>"
  model_id: "eleven_v4"              # 強制鎖定版本！升級模型（如 v4→v5）視同換聲，須重跑驗收稿回歸試聽
  output_format: "pcm_44100"         # 或 mp3_44100_128；本機統一轉 48kHz WAV 供 ffmpeg 混音
  generation_params:
    stability: 0.50                  # 依定版試聽微調鎖死，日後禁止隨手更動
    similarity_boost: 0.75
    style: 0.25
    use_speaker_boost: true
    speed: 1.0
  supported_audio_tags:              # Eleven v4 inline audio tags 常用映射
    - "[calmly]"
    - "[sarcastically]"
    - "[whispers]"
    - "[tense]"
    - "[angry]"
    - "[sighs]"

voice_design_prompt: "late-20s Taiwanese Mandarin male, calm and confident, slightly sardonic, clear diction, natural Taipei accent, not a news anchor"

# 發音修正表（僅於送交 TTS 生成前套用替代文本，成片字幕一律維持正字）
pronunciation_rules:
  - term: "范蠡"
    expected_reading: "ㄈㄢˋ ㄌㄧˇ（勿誤讀為ㄌㄧˋ）"
    tts_override: "范蠡"             # 若 v4 直讀偶錯，固定改寫為實測過關之同音／拼音提示替換寫法（例：「范理」），字幕仍顯「范蠡」
    verified_on_model: "eleven_v4"
  - term: "輝達"
    expected_reading: "台灣用語，勿讀成英偉達"
    tts_override: "輝達"
    verified_on_model: "eleven_v4"

ffmpeg_post_preset:
  trim_silence: "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.25:stop_threshold=-45dB"
  eq_filter: "highpass=f=80,equalizer=f=220:t=q:w=1.2:g=1.5,equalizer=f=3200:t=q:w=1.5:g=1.0"
  target_lufs: -14.0
  true_peak_dbtp: -1.5

acceptance_record:
  accepted_at: "YYYY-MM-DD"          # EP001 開拍前由創作者與 Muse 實測填入
  reviewers: ["creator", "Muse"]
  script_version: "voice_acceptance_v1"
  four_words_test: "PENDING"         # PASS | FAIL（垃圾、企業、危險、星期）
  fanli_name_test: "PENDING"         # PASS | FAIL（「我是范蠡。」驗 ㄌㄧˇ）
  emotion_4lines_test: "PENDING"     # PASS | FAIL（冷靜敘事／嘲諷／緊張／爆發）
  reference_audio_drive_path: "SecondCivilization_Studio/03_Audio_Library/Voices/FANLI/fanli_v4_acceptance_locked.wav"
  reference_audio_sha256: ""
  notes: ""
```

#### 4.2.2 聲線建立、驗收稿原文與定版流程（一次性作業，約 1–2 小時＋<US$1 試生成費）
所有常駐角色（EP001 前主角「范蠡」為硬門檻）必須依以下四步完成定版，**未定版不得開拍**：
1. **Voice Design 多組抽樣**：以英文文字描述（通常較中文描述穩）在 ElevenLabs Voice Design 生成多組候選，描述範例依研究報告建議：
   > `late-20s Taiwanese Mandarin male, calm and confident, slightly sardonic, clear diction, natural Taipei accent, not a news anchor`
2. **以研究報告標準「驗收稿」逐組試聽（一票否決）**：
   - **四詞台灣讀音句（一票否決）**：「垃圾分類記得做好，星期三見。企業合作請聯絡我們，危險的動作不要做。」
   - **主角姓名專測（一票否決）**：「我是范蠡。」（嚴驗「蠡」讀 ㄌㄧˇ，不可讀 ㄌㄧˋ）
   - **情緒四連句（演技驗收）**：冷靜敘事／嘲諷（搭配 `[sarcastically]`）／緊張（搭配 `[whispers]` 或緊張語氣）／爆發各一句。
   - **判定規則**：任一讀音偏向大陸腔、專名讀錯或四種情緒扁平無起伏 → **立即一票否決，換候選重抽**。
   - **抽不到合格台灣腔之應變**：若 Voice Design 多輪抽樣仍抽不到合格台灣腔，退而從 ElevenLabs 聲音庫篩選 Chinese／Mandarin 標籤之年輕男聲走同一驗收稿流程；若仍不達標，才啟用 4.3 節備選 1（Fish Audio 庫內台灣腔男聲）走同一驗收稿。嚴禁使用任何未授權真人聲音克隆。
3. **定版鎖參數並版本化保存**：定版後將聲線存入帳號取得專屬 `voice_id`，連同 `model_id: eleven_v4`、生成參數、發音修正表與驗收紀錄寫入 repo 的 `bible/voices/{char_id}.yaml` 並將 `status` 設為 `LOCKED`，合格驗收音檔同步歸檔於 Google Drive `03_Audio_Library/Voices/`。
4. **版本凍結與回歸試聽鐵律**：**禁止日後隨手換聲或更改生成參數**；廠商模型升級（如 `eleven_v4` → `v5`）**視同換聲**，必須先以同一驗收稿重跑回歸試聽並經創作者簽核通過，始可更新 `model_id`。
5. **日常糾音 SOP**：先以 `eleven_v4` 原文直讀；遇冷僻字或專名誤讀，於 `pronunciation_rules` 填寫僅影響生成文本之 `tts_override`（同音字／拼音提示替代寫法），**成片 `.ass` 字幕永遠顯示正字**，規則寫入 `bible/voices/{char_id}.yaml` 全集共用。

---

### 4.3 TTS 備援梯隊與觸發條件（取代原「退回軌」概念）

原 v1.2「創作者手機原聲補錄退回軌」正式廢止，改以四層商用合規 **TTS 備援梯隊** 控管讀音、成本與供應商風險：

| 層級 | 方案 | 商用授權與成本（依 `VOICE_RESEARCH.md` 2026-11 查核） | 定位與能力摘要 | 啟用／切換觸發條件與硬門檻 |
| :--- | :--- | :--- | :--- | :--- |
| **主力（首選）** | **ElevenLabs（`eleven_v4`）＋ Voice Design 全合成聲線** | 付費方案含商用（Starter `$6/月` 實測 **40,000 字符／10 聲線槽**、Creator `$22/月` 121k credits；API v4 `$0.08/1K` 字符 ≈ **`$0.056/集`**；免費版不可商用） | 2026 第三方盲聽唯一過台灣讀音關、inline audio tags 情緒演技成熟、單一 `voice_id` 恆定；VM 直呼 API（0 GPU） | **全劇預設主力**（須先通過 4.2.2 節驗收稿定版鎖定 `voice_id`） |
| **備選 1** | **Fish Audio（S2.1 Pro／Drama 3）官方 API** | API 付費可用於商用（S2.1 Pro `$15/M bytes` ≈ `$0.03–0.04/集`；Drama 3 定價 `$50/M bytes` ≈ `$0.11–0.13/集`；免費 web 版不可商用；**禁自架 S2**，自架 Research License 商用受限） | 詞級自由情緒標籤最細（支援中文標籤）、聲音庫有台灣腔男聲條目；但第三方盲聽曾指讀音偏大陸、發音控制文件不如預期明確 | **強制前置門檻：啟用或轉正前必須先通過「台灣讀音四詞驗收」＋「我是范蠡」＋情緒四連句**。<br>觸發條件：① ElevenLabs Voice Design 與聲音庫皆抽不到合格台灣腔；或 ② 過四詞驗收後需更細情緒／更低成本時可雙軌（主角仍鎖 ElevenLabs、配角用 Fish，**同一角色嚴禁混用不同引擎**） |
| **備選 2（長期自持方案）** | **CosyVoice 3 自架（Colab L4 批次）**＋ VoxCPM2 輔助定版 | **Apache-2.0 完全商用**（程式＋權重）；零邊際 API 費（Colab L4 CU 攤提 <0.5 CU/集，批次多集共用 session 降冷啟動損耗） | 0.5B 輕量、支援中文拼音＋英文 CMU 音素糾音、instruct 情緒指令、聲線資產自持不怕漲價停服；台灣國語口音須靠參考音帶入 | 觸發條件：ElevenLabs 大幅漲價、停服、政策變動或進入長期去廠商依賴階段。<br>註：若擬拿 ElevenLabs 定版音檔作 zero-shot prompt，須先核實 ElevenLabs 服務條款（目前未查證）；**保守合規作法為以 VoxCPM2（Apache-2.0）Voice Design 純文字描述重新定版並鎖定參考音** |
| **保底／工具位** | **Microsoft Azure Speech zh-TW（`YunJhe`）** | 商用條款清晰；F0 免費層 `0.5M 字符/月`（≈700 集內免費）；付費 Neural `$15–16/M 字符`（≈`$0.011/集`） | 全場唯一原生 zh-TW 標準男聲、SSML `<phoneme>` 注音糾音最硬；但**無 speaking styles、偏播報腔，不適任主角演技聲** | 專責**系統播報／新聞道具音、冷靜純旁白、發音糾音基準，以及主／備選 API 全數故障或斷網時之緊急保底**（嚴禁改用無商用授權之非官方 Edge-TTS） |

> **淘汰方案決策紀錄（寫死不納入備選）**：
> - **MiniMax Speech（2.8 HD/Turbo）**：雖然中文自然度高且拼音字典強，但在第三方台灣讀音四詞盲聽中 **0/4 全錯**，且克隆只學音色無法修正模型語料讀音；對台灣繁中受眾屬致命硬傷，**正式淘汰**（不列備選）。
> - **F5-TTS / ChatTTS**：預訓練權重屬 CC-BY-NC 非商用授權，**商用淘汰**。
> - **Edge-TTS**：非官方逆向管道、無商用授權且曾遭封鎖，**正式產線禁用**（由 Azure F0 免費層完全取代）。
> - **OpenAI TTS**：無自訂固定聲線設計機制且 `tts-1` 系列預計 2027-01-06 停服，**淘汰**。
> - **Google Gemini 3.8 Flash TTS**：台灣讀音有實測背書，但 voice replication 仍屬 Preview 且已公布 2027-01-01 價格翻倍，**列觀察名單、不列主力／備選**。
> - **BGM 與音效庫（零版權風險）**：維持預建 4 類免版稅／CC0 情緒音庫於 Drive（`01_Suspense_Investigation`、`02_Data_Tension`、`03_Historical_Echo`、`04_FastTrack_Pulse`）＋場景環境底噪庫（Room Tone），快線直接指派標籤自動混音。

---

### 4.4 聲音先行與鏡長鎖定規格（銜接 v1.2 `audio_ref`／`duration_from_audio`）
自 v1.3 起，原 v1.2「可選聲音先行模式」正式升格為所有含對白鏡頭之**標準主流程**：
1. **逐句量測與鏡長計算**：`tts_batch_runner.py` 完成全集對白生成後，對每句正式音檔執行去頭尾過長靜音並以 `ffprobe` 精準量測實際秒數 $D_{\text{tts}, i}$，加上自然呼吸緩衝（預設 `+0.4s`，可於鏡設定 `0.3s–0.5s`）即得精準淨時長 $D_{\text{net}, i} = D_{\text{tts}, i} + 0.4\text{s}$，自動回寫 `validated_pack.json`（或 `shot_plan.json`）之 `audio_ref` 與 `duration_from_audio: true`。
2. **與生成時長緩衝之銜接**：`shot_router.py` 依家規將影片生成目標時長設為 $D_{\text{net}, i} + 1.0\text{s}$（供階段 6 頭尾各裁切 0.5 秒），並對齊各引擎支援檔位（如 Veo 4/6/8s 向上取整），根除過去手估秒數造成句尾截斷或字幕超窗問題。
3. **跨階段零重工複用**：階段 1.5 產出的 `audio_tts/*.wav` 同時直接掛載於**階段 3.5 動態預演（Animatic）**、**快線靜態動態板**與**階段 6 最終成片混音**，對白只需生成一次（單句不滿意可隨時單獨重抽覆寫版本號）。

---

## 5. 自動化地圖（`agy` 建設清單與 MVP 切片）

所有模組皆以 VM 白名單工具（`python3`、`ffmpeg`/`ffprobe`、`git`、對 `localhost:8080` 的 HTTP REST 請求、本機 `gflow-cli v0.107.0`）加上 **ElevenLabs HTTPS API（VM 直呼、不需 GPU，為 v1.3 唯一新增之低額商用 API 依賴）**實現。依**「投資報酬率（先做哪個最划算）」**排序：

### 5.1 建設優先順序清單（v1.4 對齊 ADR-002 拆分 Phase 3／Phase 5，V1.4-01）

> **階段排程裁示（Creator 2026-11-27 拍板，嚴守 ADR-002）**：
> - **Phase 3（EP001 人工／半自動跑通）**：**暫緩開發下表 8 支系統化 P0 框架腳本**（直接省下 3–5 天前置工時），改以既有單命令與極簡單檔工具跑通 EP001——`gflow` 產圖與跑 Veo、延用 R1/R2 已跑通之單支 Python 腳本呼叫 ElevenLabs 產對白、直接呼叫 `comfy-colab-kit` REST、以單次 `ffmpeg` 命令執行頭尾裁 0.5 秒／混音／燒字幕與角標；以 §6.3 強制命名規則＋Muse 逐階段驗收表控管人工銜接錯誤。
> - **Phase 5（受眾驗證後系統化自動化）**：待完成 EP001～EP003 與 30 天市場驗證復盤後，再依真實耗時瓶頸正式開發下表完整之 P0／P1 自動化腳本套件（含 `bible/assets_manifest.yaml` 自動校驗）。
> - **減法紀律鎖定**：Phase 3–4 不導入 Toonflow／LocalMiniDrama 等重型上層工作台（僅零成本借鏡 `@ASSET_ID` 引用紀律；Phase 7+ 僅視多人古裝群戲需要於個人端單機評估 3D 白模預演）、不開 Kling 付費訂閱、不預訓角色 LoRA。

| 優先級 | 模組名稱 | 排程階段（依 ADR-002） | 做什麼 | 使用工具 | 輸入 → 輸出 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P0-1a** | `pack_validator.py` | **Phase 5**（Phase 3 人工依 QC-0 清單核對） | 驗證上游 `script_pack.json`（含 v1.3 `audio_ref`/`duration_from_audio`/`tts_emotion_tags` 與 `@ASSET_ID` 欄位）結構、上游人工核准憑證、每段 `fact_tier` 與 `source_ids` 完整性、六層資產庫（`bible/assets_manifest.yaml`）與**角色聲線資產 `bible/voices/*.yaml` 是否已達 `LOCKED` 定版狀態** | `python3`、`ffprobe` | `script_pack.json` ＋ `assets_manifest.yaml` ＋ `bible/voices/*.yaml` → `validated_pack.json` ＋ 缺件報告 |
| **P0-1b**（v1.3 新增） | `tts_batch_runner.py` | **Phase 5**（Phase 3 延用既驗證單支 ElevenLabs Python 腳本） | **TTS 批次配音執行器（聲音先行核心）**：VM 直接透過 HTTPS 呼叫 ElevenLabs API（**不需 GPU**），讀取 `validated_pack.json`（由 `script_pack` 轉入）對白與 `bible/voices/{char_id}.yaml`（套用發音修正表與 audio tags），逐句生成正式對白音檔、支援逐句重生成、輸出檔名對齊 `shot_id`、以 `ffprobe` 量測實際秒數回寫 `audio_ref` 與 `duration_from_audio: true`、並寫入 `tts_usage.jsonl`；**API key 存 VM `~/.secrets/`，絕不進 repo**（詳見下方規格） | `python3`（`urllib`/`httpx`）、`ffmpeg`/`ffprobe`、ElevenLabs HTTPS API | `validated_pack.json` ＋ `bible/voices/*.yaml` ＋ `~/.secrets/elevenlabs.key` → `audio_tts/*_tts_v{V}.wav` ＋ 更新 `validated_pack.json` ＋ `tts_usage.jsonl` |
| **P0-2** | `shot_router.py` | **Phase 5**（Phase 3 人工依 §2.3/§2.4 規則表分流） | 啟動前呼叫成本護欄查餘額，依規則引擎＋**`yield_log.jsonl` 動態抽卡倍率表**（EP001 定值、EP002 起動態）將每鏡分流至 Flow / H3 / Wan / LTX / 2.5D 圖卡，**讀取 `tts_batch_runner` 回寫之實測對白秒數鎖定淨時長（`+1.0s` 生成緩衝）**，於影片提示詞注入角色底座與對白表演／口型節奏提示，並輸出階段 3.5 預演任務 | `python3` | `validated_pack.json`（含 TTS 秒數）＋ `yield_log.jsonl` ＋ `budget_snapshot.json` → `shot_plan.json`、`comfy_jobs.json`、`gflow_batch.json`（備援 `flow_prompt_sheet.md`） |
| **P0-3a** | `comfy_batch_runner.py` | **Phase 5**（Phase 3 直接呼叫 `comfy-colab-kit` REST） | 啟動前核對 Colab CU 護欄，透過 `localhost:8080` REST 呼叫 `comfy-colab-kit`，**按 profile 分組排程**（含階段 3.5 低解析 LTX 預演批次），支援斷點續傳、自動重試與實測 GPU 耗時記帳 | `python3`（`urllib`/`httpx`） | `comfy_jobs.json` ＋ 首幀/參考圖 → `frames_raw/` 或 `clips_raw/` ＋ `gpu_usage.jsonl` |
| **P0-3b** | `flow_batch_runner.py` | **Phase 5**（Phase 3 以 `gflow` 單指令執行） | **Flow 軌自動化執行器**：啟動前核對 Flow 點數護欄，讀取 `gflow_batch.json` 呼叫本機 `gflow-cli`（產圖走 `gflow run --config`、影片走 `gflow video i2v/r2v` 附 `--max-credits` 防呆），含失敗重試、斷點續傳與輸出檔名強制對齊 `shot_id`，成品統一落盤 `clips_raw/` 與 comfy 一起進挑片頁（詳見下方規格） | `python3`、`gflow-cli` | `gflow_batch.json` ＋ `frames_approved/` → `frames_raw/` 或 `clips_raw/*_veo_*.mp4` ＋ `flow_usage.jsonl` |
| **P0-4** | `review_sheet_gen.py` | **Phase 5**（Phase 3 人工集中檢視 `clips_raw/` 並手填選片表） | **抽卡挑片加速器**：統一彙整 comfy 與 flow 雙引擎候選片（可並列試播對應 `audio_tts/` 對白檢核口型節奏），用 `ffmpeg` 產出低碼率預覽與首/中/尾關鍵幀，產生單一靜態網頁 `review.html`（**頂部顯示即時餘額與成本護欄燈號**、並列對比同鏡所有抽卡、附逐鏡 QC 勾選框），點擊匯出 `selected_takes.json` 並**自動回寫 `yield_log.jsonl`** | `python3`、`ffmpeg` | `clips_raw/` ＋ `audio_tts/` ＋ `shot_plan.json` ＋ `budget_snapshot.json` → `review.html` → `selected_takes.json` ＋ `yield_log.jsonl` |
| **P0-5** | `drama_assembler.py` | **Phase 5**（Phase 3 以單次 `ffmpeg` 命令執行） | **端到端自動剪輯核心**：支援 `--mode animatic`（階段 3.5 預演片＋正式 TTS 拼接）與 `--mode storyboard-still`（快線 0 GPU 靜態動態板）；正式成片依 `selected_takes.json` 逐鏡**頭尾各剪 0.5 秒**、統一 1080×1920 30fps（Lanczos 升頻）、**以 `audio_tts/*.wav` 為唯一人聲對白主軌對位（捨棄影片原生人聲，僅保留無對白／環境聲鏡之原生環境聲與音效層＋場景底噪）**、`-14 LUFS` 正規化＋BGM Ducking、**以 TTS 音訊時間軸為基準**生成繁中 `.ass` 字幕、疊加事實分層角標與片尾聲明卡 | `python3`、`ffmpeg`、`Pillow` | `selected_takes.json` ＋ `validated_pack.json` ＋ `audio_tts/*.wav` ＋ BGM/SFX → `animatic.mp4` 或 `master_clean.mp4` ＋ `master_9x16_rc{N}.mp4` |
| **P0-6** | `archive_sync.py` | **Phase 5**（Phase 3 手動核對 SHA256 與打包上傳 Drive） | 生成單集交接包（含 SHA256 清單、單集成本回報 `cost_report.md` 併計 TTS 費用、核准憑證），同步至 Google Drive 對應結構，並在驗證成功後清理 VM 未入選抽卡廢片 | `python3`、`git`（＋Drive API 或 `rclone`） | 單集工作目錄 → Drive 歸檔目錄 ＋ `cost_report.md` ＋ Git metadata commit |
| **P1-1** | `auto_tech_qc.py` | **Phase 5** | 在人工挑片前，用 `ffprobe`＋`ffmpeg` 自動偵測黑幀、凍結幀（`freezedetect`）、時長不足、無聲/破音（`volumedetect`），自動標記淘汰底層廢片，減少 30–40% 人工眼力消耗 | `python3`、`ffmpeg`/`ffprobe` | `clips_raw/` → `tech_qc.json`（供 `review_sheet_gen` 自動摺疊劣片） |
| **P1-2**（由 P2 升格） | `visual_qc_helper.py` | **Phase 5** | **QC-1 首幀連戲自動比對引擎**：將新生成首幀與定稿定妝／首幀基準庫自動比對四大維度（**臉部相似度、髮型輪廓、服裝主色、場景光線色溫**），僅將低於門檻項與新造型標記為 `FLAGGED` 推給人工複核（**嚴禁自動退件，最終以人工覆核為準**，詳見 7.1 節） | `python3`、`ffmpeg`、輕量視覺特徵／直方圖比對（可選 `agy` 輔助） | `frames_raw/` ＋ `01_Bible/` ＋ 前鏡首幀 → `visual_qc_report.json`（併入 QC-1 檢核頁） |
| **P1-3** | `fact_card_renderer.py` | **Phase 5** | 自動將新聞標題、財報數據、時間軸與來源出處渲染為 9:16 高對比電影風證據卡與 2.5D Ken Burns 動態鏡頭（快線必備） | `python3`、`Pillow`、`ffmpeg` | `beats` ＋ 公開截圖 → `cards/S{NN}_card.mp4` |
| **P1-4** | `social_packager.py` | **Phase 5** | 一鍵從核准成片與劇本包產出獨立新帳號 IG 封面圖（4:5 與 9:16 安全裁切）、Threads 15 秒高潮預告＋3 則分層貼文草稿（冷啟動互導）、YT Shorts 標題與時間戳、Personal Lab 證據檔案 `.md` 草稿 | `python3`、`ffmpeg`、`Pillow` | `master_9x16.mp4` ＋ `script_pack.json` → `social_pack/` |
| **P1-5**（由 P2 升格） | `budget_ledger.py` | **Phase 5**（Phase 3 以 `gflow credits` 手動核對） | **成本護欄與記帳引擎**：批次啟動前自動呼叫 `gflow credits user --json`（查 Flow 點數）、彙算 `gpu_usage.jsonl`（推算 Colab CU）與 **`tts_usage.jsonl`（追蹤 ElevenLabs 字符數與費用）**，比對 8.4 節警戒線自動產出降級旗標；同步供應挑片頁頂部餘額條與單集 `cost_report.md` | `python3`、`gflow-cli` | `gpu_usage.jsonl` ＋ `flow_usage.jsonl` ＋ `tts_usage.jsonl` ＋ `gflow credits` → `budget_snapshot.json` ＋ `cost_report.md` ＋ `monthly_budget_report.md` |
| **P3-1** | `lora_dataset_builder.py` | **Phase 5+（達 §2.1 觸發門檻始啟動）** | 從已發布集數的核准鏡頭中自動抽樣范蠡高清晰多角度影格並建標註集，為日後訓練專屬 LoRA 備料 | `python3`、`ffmpeg` | 歷史歸檔成片 → `lora_prep/FANLI/` |

#### `tts_batch_runner.py` 規格（v1.3 新增，P0-1b）
1. **執行位置與機密安全**：
   - 於 Debian 12 VM 上直接以 Python 呼叫 **ElevenLabs HTTPS API**（**完全不需 GPU、不消耗 Colab 運算單元**）。
   - API key 僅存於 VM 本機受保護路徑（預設 `~/.secrets/elevenlabs.key`，權限 `chmod 600`，或執行時環境變數 `ELEVENLABS_API_KEY`），**嚴禁寫入 Git repo、日誌檔或 `cost_report.md`**（`.gitignore` 強制排除 `.env`、`*.key`、`audio_tts/`）。
2. **讀入與發音前處理**：
   - 讀取 `episodes/EP{NNN}/input/script_pack.json`（經 QC-0 驗證後之 `validated_pack.json`）與對應說話者之 `bible/voices/{speaker}.yaml`；若 `status != LOCKED` 立即中止拒絕生成。
   - 嚴格帶入鎖定之 `voice_id`、`model_id: "eleven_v4"` 與 `generation_params`；僅對送往 API 的生成文本套用 `pronunciation_rules`（`tts_override`）與 `tts_emotion_tags`（如 `[sarcastically]`），**原 `dialogue` 正字保持不動供字幕與事實查核使用**。
3. **逐句生成、逐句可重生與檔名對齊 `shot_id`**：
   - 預設僅針對尚未生成或「台詞／標籤／參數雜湊已變更」的鏡頭呼叫 API；支援 `--shots S03,S07` 指定單句強制重生成並遞增版本號（不覆寫舊檔）。
   - 輸出經 `ffmpeg` 統一轉為 48kHz WAV、修剪頭尾過長靜音並對齊命名規則：**`episodes/EP{NNN}/audio_tts/EP{NNN}_{TRACK}_{SHOT}_tts_v{V}.wav`**（100% 對齊 `shot_id`）。
   - 逐句以 `ffprobe` 量測實際秒數 $D_{\text{tts}, i}$，自動回寫 `audio_ref`、實測秒數與 `duration_from_audio: true` 至 `validated_pack.json`，同時將該次字元數、模型、重試次數與估算費用追加寫入 `metrics/tts_usage.jsonl`。
   - 預留 `provider` 介面插槽，未來觸發 4.3 節備援梯隊（Fish Audio API／Azure zh-TW／CosyVoice 3 Colab 批次）時，只需切換 `bible/voices/{char_id}.yaml` 之 provider 即可共用同一檔名與時間軸契約。

#### `flow_batch_runner.py` 規格與 `gflow-cli` 實際指令面（已驗證本機 `gflow-cli v0.107.0`）
本機已安裝 `/home/hatch/.local/bin/gflow`（`v0.107.0`）並實測核對指令面（註：實際連線扣點操作待創作者一次性互動執行 `gflow auth login` 後即可正式跑通）：
1. **指令分工（依實機 `gflow --help` 與 `gflow run --help` 確認）**：
   - **批次產圖（0 點免費）**：`gflow run` 專責執行 JSON 批次產圖佇列——`shot_router.py` 產出 `gflow_batch.json` 中的 `image_batch` 區段，由 `flow_batch_runner.py` 呼叫 `gflow run --config <image_batch.json> --output-dir <frames_raw> --project <ep_proj> --continue-on-error --resume`。
   - **批次影片（Veo 3.1 I2V / R2V）**：`flow_batch_runner.py` 讀取 `gflow_batch.json` 中的 `video_jobs[]` 佇列，逐筆呼叫 `gflow video i2v`（帶 `--initial-frame <frames_approved/S{NN}.png>`，視需要加 `--end-frame`）或 `gflow video r2v`（帶 `--ref <char_ref.png>`，不可與 `--initial-frame` 混用），統一傳入 `--aspect 9:16`、`--model <veo-fast|veo-lite>`、`--duration <4|6|8>`、`--max-credits <單筆上限>`、`--project <ep_proj>`、`--json`。
2. **失敗重試與斷點續傳規則**：
   - 維護 `episodes/EP{NNN}/plan/flow_jobs_state.json`，每筆任務以 `(shot_id, version, take_idx)` 為唯一鍵，支援 `--resume` 自動跳過已成功項。
   - 遇到**暫時性錯誤**（網路逾時、Flow 佇列繁忙、無頭瀏覽器超時）採指數退避最多重試 **2 次**（間隔 `15s` → `45s`）。
   - 遇到**確定性阻斷**（`--max-credits` 詢價超限、帳號 Session 失效／未登入、參數錯誤 exit 2）立即中止該筆並標記 `BLOCKED`（不重試浪費時間與額度），回報由創作者或護欄處理。
3. **輸出檔名對齊 `shot_id` 規則**：
   - 單支生成直接傳入 `--out-file clips_raw/EP{NNN}_{TRACK}_{SHOT}_veo_v{V}_t{T}.mp4`；若同鏡採 `--count > 1` 一次產出多支，則解析 `--json` 回傳之產出清單，立即依序原子重命名為 `_t01.mp4`、`_t02.mp4`…，確保 100% 對齊第 6.3 節命名規則並直接被 `auto_tech_qc.py` 與 `review_sheet_gen.py` 併入挑片頁，同時將實耗點數與模型寫入 `flow_usage.jsonl`。
4. **人工備援路徑**：若遇 Google Flow 網頁改版導致 `gflow-cli` 暫時失效或帳號尚未完成登入驗證，保留原 `flow_prompt_sheet.md` 人工瀏覽器操作並手動放入 `clips_raw/`（依同規則命名）作為降級備援。

#### `drama_assembler.py` 字幕時序（`.ass`）生成規格
1. **時間基底來源（v1.3：TTS 音訊時間軸為主基準，無對白鏡回退裁切淨時長累加）**：
   - **主路徑（TTS 正式音訊時間軸）**：所有含對白鏡頭一律啟用 `duration_from_audio: true` 與 `audio_ref`（指向 `audio_tts/*_tts_v{V}.wav`）；`drama_assembler.py` 直接以該句 TTS 音檔於全片時間軸之實際掛載起迄 $[T_{\text{tts\_start}, i},\, T_{\text{tts\_end}, i}]$（含 `selected_takes.json` 可選微調 `audio_offset_ms`）作為繁中字幕對齊基準，確保字幕與發聲毫秒級貼合且無需依賴影片原生音軌偵測。
   - **回退路徑（無對白純畫面鏡／空鏡／無 `audio_ref` 異常回退時）**：自動回退至裁切淨時長累加——透過 `ffprobe` 取得每鏡入選檔原始時長 $D_{\text{raw}, i}$，扣除家規頭尾各裁切 $0.5\text{s}$ 後得**實際淨時長** $D_{\text{net}, i} = D_{\text{raw}, i} - 1.0\text{s}$（2.5D 動態圖卡不裁切，取實測時長；自訂 `trim_start/trim_end` 則採裁切後淨長），依序累加建立全片時間窗 $[T_{\text{start}, i},\, T_{\text{end}, i}]$（$T_{\text{start}, 1} = 0.0\text{s}$、$T_{\text{start}, i} = T_{\text{end}, i-1}$、$T_{\text{end}, i} = T_{\text{start}, i} + D_{\text{net}, i}$）。**任何情況皆嚴禁直接以 `script_pack.json` 手估 `target_net_sec` 推算字幕時間碼**，杜絕累計漂移。
2. **單鏡台詞對應時間窗規則**：
   - 每鏡自 `validated_pack.json` 取得該鏡正字 `dialogue`（絕不使用 `tts_override` 替代字），預設落於該鏡 TTS 實際發聲區間（無音訊回退時取安全內縮區 $[T_{\text{start}, i} + 0.15\text{s},\, T_{\text{end}, i} - 0.10\text{s}]$）。
   - 9:16 繁中單行安全上限為 **14–16 字**（最多 2 行）；單鏡台詞較長時，依標點與語意自動切為 2–3 段子字幕，按**字數比例（char-weighted）**分配該鏡內時間窗；若 `selected_takes.json` 含人工微調參數（`sub_offset_ms`／自訂時間戳），則以微調值覆寫預設分配。
3. **一句台詞「跨鏡」處理規則**：
   - 常見於旁白覆蓋多顆 B-roll／證據卡，或對話反打（J-cut／L-cut）。上游 `script_pack.json`（或 `selected_takes.json`）須於相鄰鏡頭標註相同 `dialogue_group_id`（或 `continues_from_prev: true`）。
   - 處理方式：`drama_assembler.py` 自動將同組連續鏡頭合併為單一時間窗 $[T_{\text{start}, a},\, T_{\text{end}, b}]$，並以該組共用 TTS 音檔之實際掛載起迄時間碼為字幕基準，按字數比例平順切分短句跨過畫面剪輯點（不重繪閃爍）。
4. **台詞「超窗」處理規則（閱讀速率與窗長檢核）**：
   - 以繁中舒適閱讀速上限 **5.5 字／秒**（硬上限 **6.5 字／秒**）推算最低需求顯示時間 $D_{\text{read}} = \text{字數} / 5.5$；當 $D_{\text{read}} > D_{\text{net}, i}$ 即判定超窗，依序採三階處置，**絕不靜默截字或覆蓋下一鏡台詞**：
     - **輕度超窗（$D_{\text{read}} \le 1.15 \times D_{\text{net}, i}$）**：將該鏡內縮緩衝壓至 `0.05s`、拆為雙行緊湊排版，並於 `assembly_report.json` 記錄 `WARN_SUB_DENSE` 供 QC-3 目視確認。
     - **中度超窗且下一鏡為無對白鏡頭（B-roll／空鏡／反應鏡）**：允許該句字幕向後借用下一鏡前段至多 **0.8 秒**（視覺 L-cut），前提是不與後續任何字幕重疊，並標記 `WARN_SUB_SPILLOVER`。
     - **重度超窗（$D_{\text{read}} > 1.15 \times D_{\text{net}, i}$ 且下一鏡有對白，或實測 TTS 音長已超過入選片裁切淨長）**：字幕仍鎖定於該鏡窗內不侵占他鏡，同時輸出 `ERROR_SUB_OVERFLOW` **阻斷標記定版（`FINAL`）**，強制於 QC-3 由創作者二選一處置：① 於設定寫入精簡字幕版（`subtitle_override`）或調整該句 TTS 語速重抽；② 退回階段 5 改選較長淨時長候選片或調整該鏡裁切。

### 5.2 第一個 MVP 切片定義（v1.4 拆分 Phase 3 半自動／Phase 5 自動化，V1.4-01）
- **開拍前置硬門檻（啟動 EP001 前必過）**：創作者須先完成 **ElevenLabs 帳號註冊與 API key 取得（存 VM `~/.secrets/`）**，並完成 **5.3 節前置作業「主角范蠡聲線定版驗收」**，將鎖定 `voice_id` 與驗收紀錄寫入 `bible/voices/FANLI.yaml`（`status: LOCKED`）；同時於 48 小時內補齊 EP001 最小資產集（`LOC-01` 新創辦公室基準圖、核心道具卡、阿呈／小夏兩視圖，採 Just-In-Time 原則，實際生成由資產輪執行）。**未定版不得開拍。**
- **兩階段切片定義（對齊 ADR-002 與 Creator 2026-11-27 裁示）**：
  - **Phase 3（EP001 人工／半自動跑通，立即開拍）**：**不先開發 8 支系統化 P0 框架腳本**（省下 3–5 天前置開發工時），直接以既有單命令與極簡單檔腳本端到端跑通試播集 `EP001`（規模鎖定：60–75 秒、7–12 鏡、主角「范蠡」＋EP001 最小資產集＋1 則真實時事事件）。人工銜接預估使單集人工工時略增 30–60 分鐘，強制以 **§6.3 命名規則＋Muse 逐階段驗收表**控管檔名與缺件風險。
  - **Phase 5（30 天市場驗證後自動化）**：完成 EP001～EP003 發布與 30 天實驗復盤後，再依真實耗時瓶頸開發完整的 P0 腳本套件（`pack_validator.py`、`tts_batch_runner.py`、`shot_router.py`、`comfy_batch_runner.py`、`flow_batch_runner.py`、`review_sheet_gen.py`、`drama_assembler.py`、`archive_sync.py`）與 P1 套件（`auto_tech_qc.py`、`visual_qc_helper.py`、`fact_card_renderer.py`、`social_packager.py`、`budget_ledger.py`）。
- **Phase 3 半自動端到端驗證路徑（EP001）**：
  1. 放入人工核准的 `EP001/input/script_pack.json` → 人工依 QC-0 清單核對 schema、`@ASSET_ID`、`bible/assets_manifest.yaml` 與已鎖定之 `bible/voices/FANLI.yaml`（通過 QC-0）。
  2. 以 **R1/R2 已驗證之單支 ElevenLabs Python 腳本**（VM 直呼 ElevenLabs v4 API，0 GPU）→ 逐句產出 `audio_tts/*_tts_v1.wav`，以 `ffprobe` 量測秒數鎖定每鏡淨時長。
  3. 依 §2.3／§2.4 路由規則手動分流鏡頭並以 `gflow credits` 核對餘額（EP001 採基準定值 $N$，鏡長鎖定於 TTS 實測秒數）。
  4. 以 `gflow` 單指令產免費首幀並直接呼叫 `comfy-colab-kit` REST 補齊首幀 → 人工核對首幀並比對 `casting/negative_examples/`（QC-1）→ 跑階段 3.5 LTX 低解析預演（$N=1$＋單次 `ffmpeg` 掛載正式 TTS），創作者 3 分鐘內確認節奏與聽感並標註 `LIP_SENSITIVE`（**不驗口型**，QC-1.5）→ 雙引擎抽卡（`gflow video` ＋ `comfy-colab-kit` REST）統一依 §6.3 命名落盤 `clips_raw/`。
  5. 人工集中檢視 `clips_raw/` 搭 `audio_tts/` 挑片並紀錄 `selected_takes.json`（QC-2），手動補記首份 `metrics/yield_log.jsonl` 基線。
  6. 以單次 `ffmpeg` 命令執行組裝 → 輸出含頭尾裁 0.5 秒、**TTS 對白對位＋原生環境聲混音（原生人聲捨棄）**、繁中字幕、事實分層角標與片尾聲明卡的 `EP001_master_9x16_rc1.mp4` 及 `master_clean.mp4`。
  7. 創作者審片簽核（QC-3）→ 手動產出 `cost_report.md`（含 TTS 實耗）與 SHA256 清單、歸檔至 Drive 並手動試發獨立新帳號。
- **Phase 3–4 刻意不做（鎖定減法紀律）**：8 支 P0 框架腳本與 P1 自動化套件（延至 Phase 5）、Toonflow／LocalMiniDrama 等重型工作台（不導入）、Kling 付費訂閱（不開通）、角色 LoRA（Phase 5+ 達門檻始評估）。

### 5.3 MVP 實測校準清單（含 EP001 開拍前硬門檻；銜接 EP002 動態倍率表）

#### 前置硬門檻（EP001 啟動前必須完成，未定版不得開拍）

| 前置門檻項 | 執行方式與驗收稿原文（依 `VOICE_RESEARCH.md` §5） | 通過標準（Pass Criteria，一票否決） | 不通過時之備案（Fallback） |
| :--- | :--- | :--- | :--- |
| **Pre-EP001：主角「范蠡」聲線定版驗收** | 完成 ElevenLabs 付費帳號註冊與 API key 取得後，以 Voice Design 英文描述抽多組候選，**每組必跑完整驗收稿**由創作者＋Muse 試聽：<br>① 四詞句：「垃圾分類記得做好，星期三見。企業合作請聯絡我們，危險的動作不要做。」<br>② 專名句：「我是范蠡。」（驗 ㄌㄧˇ）<br>③ 情緒四連句（冷靜敘事／嘲諷／緊張／爆發各一，搭配 `[sarcastically]` 等 audio tags） | ① 四詞讀音 4/4 全為台灣讀法，無大陸腔穿幫；<br>② 「范蠡」讀 ㄌㄧˇ 正確（或實測穩定之 `tts_override` 過關）；<br>③ 四種情緒具明顯戲劇層次，非扁平播報腔；<br>④ 鎖定 `voice_id`、`model_id: eleven_v4`、參數與驗收紀錄寫入 `bible/voices/FANLI.yaml`（`status: LOCKED`）。**未定版不得開拍 EP001。** | ① Voice Design 多輪抽不到合格台灣腔 → 退而從 ElevenLabs 聲音庫篩 Chinese/Mandarin 年輕男聲走同一驗收稿；<br>② 若仍不達標 → 啟用 4.3 節備選 1（Fish Audio 庫內台灣腔男聲）走同一四詞＋專名＋情緒驗收稿（過關才轉正）；嚴禁使用未授權真人克隆。 |

#### EP001 端到端實測校準項（完成 QC-3 後 48 小時內必測並回填）
EP001 端到端跑通並於完成 QC-3 後 48 小時內，必須逐項實測下列 4 項關鍵假設，將實測數據寫入 `episodes/EP001/qc/mvp_calibration.json`，並**回填更新 `DESIGN.md` 第 8 章與 `config/routing_rules.yaml`**；同時核驗由 EP001 QC-2 自動回寫之首份 `metrics/yield_log.jsonl` 基線，始得於 **EP002 正式啟用第 2.4.1 節「抽卡倍率動態化查表」**：

| 校準項 | 實測方式與樣本 | 通過標準（Pass Criteria） | 不通過時之備案（Fallback） |
| :--- | :--- | :--- | :--- |
| **(a) TTS 全集對白聽感與原生環境聲／音效分離混音品質評分** | 以 EP001 完整成片（≥10 句 ElevenLabs v4 正式對白，須含「范蠡」及 ≥2 個台灣專有名詞／財經詞），由創作者＋Muse 關閉字幕盲聽整集音軌，檢核 TTS 跨句連貫度、台灣讀音正確率，以及組裝捨棄原生人聲後環境聲／SFX／BGM Ducking 之自然度（1–5 分制）。 | ① TTS 字詞可懂度與台灣讀音自然度平均 ≥ **4.2 / 5.0**，關鍵專名 0 誤讀；<br>② 跨句聲線一致無突兀跳躍；<br>③ **0 處原生人聲殘留重音**，環境底噪與 BGM Ducking 自然無斷層（≥ 4.0 / 5.0）。 | ① 單句發音誤讀者寫入 `bible/voices/FANLI.yaml` 之 `pronunciation_rules`（`tts_override`）並用 `tts_batch_runner --shots` 單句重抽；<br>② 若正臉對白鏡原片音軌有原生人聲漏音，強制於 `drama_assembler.py` 鎖死對白鏡原片靜音，全面改由場景環境底噪庫（Room Tone）＋SFX 補位。 |
| **(b) TTS 對白與畫面口型／表演貼合度評分**（v1.3 取代原 Veo/H3 音色落差 A/B） | 抽取 EP001 中全部正面露臉對白鏡（含階段 3.5 已標記之 `LIP_SENSITIVE` 鏡，涵蓋 Veo 3.1 與 `minimax-h3-video` 帶對白提示生成之入選片段），經組裝以 TTS 對白對位後，由創作者＋Muse 採 1–5 分制盲評「起迄開口對拍度」「嘴部張合與表情節奏自然度」「觀眾出戲感」。 | ① 整體口型與表演貼合度平均 ≥ **3.8 / 5.0**（無顯著出戲感）；<br>② 起迄開口誤差大多落在 **±0.3s 內**，**0 鏡出現 >0.8s 閉嘴長對白或張嘴無聲穿幫**；<br>③ 3 抽內至少 1 支達標。 | ① 優先透過 `selected_takes.json` 微調 `audio_offset_ms`／裁切起點對位；<br>② 下調正面超近景大特寫佔比，改以中景、微側臉、過肩、反應鏡與 2.5D 證據卡（J-cut／L-cut）分散口型注意力；<br>③ 優化影片 prompt 中的台詞斷句與表情停頓提示詞；<br>④ **Phase 5 進階備案（V1.4-03）**：若少數正面近景特寫仍低於 3.8/5.0，於 Phase 5 針對每集 2–3 顆特寫評估 Colab 開源音訊驅動口型節點（Wan 2.2 語音驅動或 LatentSync）。**嚴禁為遷就口型退回漂移原生人聲。** |
| **(c) 各 profile 在 9:16 目標解析度與預演檔下的單次實際耗時（對照第 8 章）** | 由 `comfy_batch_runner.py`（Phase 3 手動記帳）寫入 `gpu_usage.jsonl`，於 L4 實測：`minimax-h3-video`（`megapixels ≈ 1.0` 約 768×1344 與降載檔 544×960）、`wan-ltx-video` Wan 2.2（720×1280 與 480×832）、LTX 正式檔（576×1024）與**階段 3.5 LTX 預演檔（384×672 / 512×896）**及主力產圖 profile 之冷啟動、純推論耗時與 VRAM 峰值，對照第 8 章初估（5.0 / 4.0 / 1.5 / 0.5 / 0.7 分）。 | ① 目標 9:16 解析度下 **0 次 OOM**；<br>② 實測單次耗時落在第 8 章初估之 **1.5 倍以內**（H3 `768×1344` 不超 8–10 分鐘）；<br>③ 換算單集常線（含預演）≤ 18 CU、快線 ≤ 7 CU，且快線 GPU 總耗時 ≤ 85 分鐘（守住 3.5 小時 SLA）。 | ① **H3 同引擎兩段式降本備案（V1.4-03）**：若 H3 `768×1344` 超時（>8–10 分鐘或 >1.5 倍）或 OOM，常規中景 H3 鏡改以 **`544×960`（~0.52 MP）** 跑 $N=3$ 掛 TTS 挑出最佳口型表演 take，再僅對入選 1 支以 `ffmpeg` Lanczos 升頻（Phase 5 視需求加掛輕量影片超分，預估省 30%–45% CU；片頭 Hook 與情緒特寫維持 `768×1344` 或 Flow）；Wan 降載改 `480×832`；<br>② 以實測秒數立即修正第 8 章 CU 模型與預算係數；<br>③ 必要時提高 2.5D 動態證據卡佔比以保住快線時效。 |
| **(d) Flow 單次實際點數、模型可用性與 `gflow credits` 實機驗證** | 創作者完成一次性 `gflow auth login` 後，透過 `gflow` 跑 9:16 影片並以 `gflow credits user --json` 前後差值精確記帳：於 **2026-12-05 前**核驗 `veo-fast`／`veo-quality` 扣點；於 **12-05 退役切換後**立即實測 `veo-lite` 單次扣點、秒數上限、參考圖綁定與英雄鏡畫質，並複驗 `gflow run` 產圖仍為 0 點。 | ① `gflow credits user --json` 正常回傳且取得各可用模型精確扣點回填第 8 章；<br>② 進入 Lite-only 後，Lite 單次點數 ≤ 20 點且英雄鏡畫質、微表情與口型表演節奏通過 QC-2 門檻（可支撐 ≥ 5 集／月不爆 1,050 點）。 | ① 若實測單次扣點高於預期（例：≥ 25 點），壓縮每集 Flow 至 1–2 鏡（僅片頭 Hook），其餘交 H3；<br>② 若 Lite 畫質或表演節奏實測**不足以扛英雄鏡**，立即切換至 **2.5 節「Lite-only 情況 B：H3 Ref2V 補位方案」**（`shot_router.py` 改 `lite_degraded_h3_takeover`），Flow 退守免費產圖或次要中景並改採 8.3 節情境 B 預算模型；若 Lite 與 H3 雙重受阻則依 §2.5 評估按量商業 API（如 Kling 4.0 API）。 |

> **MVP 校準 → EP002 動態抽卡倍率表銜接流程**：EP001 完成前置聲線定版及上述 (a)–(d) 校準後，將實測過稿率與失敗歸因核對入 `metrics/yield_log.jsonl`，並依實測結果調整 `config/routing_rules.yaml` 預設引擎與解析度；EP002 執行 `shot_router.py` 時自動開啟 `dynamic_sampling: true`，對於 EP001 過稿率已達標且累積樣本足夠的 `shot_type × engine` 即開始自動升降 $N$，低於 25% 組合則自動標記換引擎建議。

---

## 6. 資產與檔案規範（含 VM 90 天到期對策）

### 6.1 雙層儲存架構（解決 VM 42GB 空間與 90 天試用到期）
**核心架構原則**：這台 Debian VM 視為**「無狀態可拋棄運算節點（Ephemeral Worker）」**。
- **Git 儲存庫（永久真相層，輕量 < 50MB）**：存放所有自動化程式碼、Prompt 底座、角色/音色設定 YAML、劇本包、路由表、挑片紀錄、QC 簽核、成本帳本、`Dockerfile` 與環境安裝腳本。
- **Google Drive（永久媒體層）**：存放定妝圖庫、常駐場景首幀庫、核准首幀、入選單鏡原片、最終成片（有字幕版＋無字幕乾淨母帶）、音色樣本、BGM 庫與社群包。
- **Debian VM 本地磁碟（熱暫存層，僅保留進行中集數）**：一旦單集完成 QC-3 並通過 Drive SHA256 歸檔驗證，24 小時內清除 VM 上未入選的抽卡廢片（單集抽卡廢片約 1.5–3GB，42GB 空間最多同時留存 2–3 集進行中專案）。
- **Creator 本人肖像原型資料治理條款（v1.4 新增，V1.4-02）**：
  - **授權狀態**：主角基準臉採 Creator 本人照片原型並親自核准，肖像權與商用授權乾淨，天然避開融臉侵權爭議。
  - **強制三項治理規範（涵蓋現行產線及未來若啟用 LoRA）**：
    1. **三級隔離**：Creator 原始真實照片僅存個人私密空間，**不進入 VM 工作目錄**；產線僅使用衍生基準圖（`fanli-master-B-userface.png`）；所有圖片、訓練集與 `.safetensors` 權重一律 `.gitignore` 排除，**永不進 Git repo**。
    2. **權重私密歸檔**：未來若達 §2.1 門檻訓練角色 LoRA，`.safetensors` 權重僅存私人加密 Google Drive `01_Bible/Models_Private/`，**嚴禁上傳 Civitai／Hugging Face 等公開站台**；Colab 訓練工作階段結束立即清除暫存碟。
    3. **雲端隱私查核**：送入 Google Flow 等外部雲端服務前，由 Creator 確認帳號隱私設定關閉「內容用於模型訓練」（若平台提供該選項）。

### 6.2 目錄結構規範

```text
# 1) Git 專案（/home/hatch/drama-line，同步遠端 GitHub Private Repo）
drama-line/
├── DESIGN.md
├── VOICE_RESEARCH.md             # 聲音方案深度研究報告（決策與成本基準）
├── config/
│   ├── routing_rules.yaml        # 工具路由與預算門檻設定
│   ├── comfy_profiles.yaml       # localhost:8080 各 profile 參數模板
│   └── env.example               # COMFY_URL、DRIVE_ROOT、FONT_PATH、ELEVENLABS_API_KEY_FILE=~/.secrets/elevenlabs.key（API key 存 VM secrets 絕不進 repo）
├── bible/                        # 六層輕量資產銀行規格層（純文字 YAML/MD，<1MB 進 Git，V1.4-02）
│   ├── assets_manifest.yaml      # 資產譜系總表（asset_id, layer, parent_ref, engine/model, seed, prompt_hash, sha256, drive_path, status）
│   ├── characters/               # ① 身分層（FANLI.yaml 對接 MASTER_FACE_DECISION.md；配角 ACHENG-01、XIA-01）
│   ├── costumes/                 # ② 服裝層（一卡一 ID，對接 COSTUME_REGISTRY.md：FANLI-OUTFIT-01～04）
│   ├── locations/                # ③ 場景層（LOC-01 新創辦公室、LOC-02 范蠡工作室 6 機位）
│   ├── props/                    # ④ 英雄道具層（PROP-01 方孔錢、PROP-02 舊銅腕錶、PROP-05 合約附件）
│   ├── voices/                   # ⑤ 聲音層（FANLI.yaml：voice_id、model_id、參數、發音修正表、驗收紀錄）
│   └── negative_pack/            # ⑥ 負參考層（按現代／春秋布衣／朝服拆分 Negative Prompt 模板）
├── casting/                      # （.gitignore 排除，永不進 Git）本地媒體資產：master/、locations/、props/、negative_examples/（典型失敗反例圖供 QC 對照）
├── scripts/                      # P0–P3 自動化 Python 腳本（含 tts_batch_runner.py）
├── templates/
│   ├── subtitles_zh_tw.ass       # 台灣繁中字體與安全區樣式
│   ├── fact_hud_style.json       # 四色事實分層角標樣式
│   └── endcard_layout.json       # 片尾聲明卡版面
├── metrics/                      # 跨集數據帳本（純文字 JSONL，輕量進 Git）
│   ├── yield_log.jsonl           # 每集挑片過稿率回寫（驅動 EP002+ 動態抽卡 N）
│   ├── gpu_usage.jsonl           # Colab L4 實測耗時記帳
│   ├── flow_usage.jsonl          # Flow 影片實耗點數記帳
│   ├── tts_usage.jsonl           # ElevenLabs TTS 字符數與估算費用記帳
│   └── budget_snapshot.json      # 批次啟動前最新餘額與警戒燈號快照
├── episodes/                     # 僅存文字／JSON／核准紀錄，.gitignore 排除所有影音檔
│   └── EP001/
│       ├── input/script_pack.json
│       ├── audio_tts/            # （不進 Git）tts_batch_runner 產出之逐句正式對白 WAV
│       ├── plan/
│       │   ├── shot_plan.json
│       │   ├── comfy_jobs.json
│       │   └── gflow_batch.json  # gflow-cli 產圖與影片批次佇列
│       ├── qc/
│       │   ├── visual_qc_report.json
│       │   ├── qc_report.json
│       │   └── cost_report.md    # 單集成本（含 TTS 實耗）與剩餘餘額回報
│       └── approval_final.json
└── infra/
    ├── Dockerfile                # 一鍵重建 python3 + ffmpeg + 繁中字體環境
    └── bootstrap.sh              # 新機器 15 分鐘遷移腳本

# 2) Google Drive 歸檔結構（永久資產）
SecondCivilization_Studio/
├── 00_System_Backups/            # 備份字體包、模板、設定快照
├── 01_Bible/
│   ├── Characters/FANLI/         # 定妝三視圖（v1_locked.png）與配角兩視圖
│   ├── Costumes/                 # 各套服裝鎖定參考圖（FANLI-OUTFIT-01～04）
│   ├── Locations/                # LOC-01 新創辦公室、LOC-02 范蠡工作室 6 機位首幀庫
│   ├── Props/                    # PROP-01 方孔錢、PROP-02 舊銅腕錶、PROP-05 合約附件特寫圖
│   ├── Negative_Examples/        # 典型失敗反例圖歸檔（傷痕跑側、多指、漢式大袖）
│   └── Models_Private/           # （私密加密）未來若啟用角色 LoRA 權重專區，嚴禁公開上傳
├── 02_Episodes/
│   └── EP001_REG_20261127/
│       ├── 01_Input_Pack/
│       ├── 02_Frames_Approved/   # 每鏡唯一核准首幀
│       ├── 03_Clips_Selected/    # 入選單鏡原片＋對應定版 audio_tts（廢片不進 Drive）
│       ├── 04_Masters/           # master_clean.mp4 + master_9x16_v1.mp4 + .ass
│       ├── 05_Social_Pack/       # Reels封面、Threads預告、Personal Lab文
│       └── manifest_sha256.txt   # 檔案完整性校驗清單
└── 03_Audio_Library/
    ├── Voices/                   # 定版聲線驗收音檔（如 fanli_v4_acceptance_locked.wav）
    └── BGM_SFX/                  # 免版稅情緒音樂包＋場景環境底噪庫（Room Tone）
```

### 6.3 命名與版本規則（純英數＋底線，杜絕空白與中文路徑）
- **TTS 正式對白音檔**：`EP{NNN}_{TRACK}_{SHOT}_tts_v{V}.wav`（例：`EP001_REG_S01_tts_v1.wav`，強制對齊 `shot_id`）
- **首幀圖**：`EP{NNN}_{TRACK}_{SHOT}_kf_{PROFILE}_v{V}_c{C}.png`（例：`EP001_REG_S03_kf_flux_v1_c02.png`、`EP001_REG_S01_kf_flow_v1_c01.png`）
- **低成本預演片（階段 3.5）**：`EP{NNN}_{TRACK}_animatic_v{V}.mp4`
- **抽卡影片（雙引擎統一規則）**：`EP{NNN}_{TRACK}_{SHOT}_{ENGINE}_v{V}_t{T}.mp4`（例：`EP001_REG_S03_h3_v1_t02.mp4`、`EP001_REG_S01_veo_v1_t01.mp4`，`flow_batch_runner.py` 強制對齊此命名落盤）
- **成片候選**：`EP{NNN}_{TRACK}_master_9x16_rc{N}.mp4`；核准定版去 `rc` 改為 `_FINAL.mp4`，並同步打 Git Tag（`ep001-final`）。
- **版本不覆寫原則**：重抽或重剪一律遞增 `v{V}`／`rc{N}`，於 `selected_takes.json`（及 `validated_pack.json`）指向現行生效版本，確保隨時可回滾。

### 6.4 VM 90 天到期無痛遷移機制
1. **每日自動推 Git**：每完成一階段即 commit metadata 至遠端 Private GitHub（**機密憑證含 `~/.secrets/elevenlabs.key` 絕不進 Git**）。
2. **第 75 天預警演練**：在到期前 15 天，於目標新環境（新雲端 VM、家用主機或創作者本機）執行 `git clone` ＋ `infra/bootstrap.sh`，手動安全配置 `~/.secrets/elevenlabs.key` 與 `.env` 中的 `COMFY_URL`／Drive 路徑，重跑 1 集歷史 `drama_assembler.py` 驗證輸出一致即可完成無縫交接。
3. **Drive 同步三層彈性設計**（配合白名單與憑證安全）：
   - **首選**：Python 腳本使用 Google Drive API（Service Account 或 OAuth Token 存於 `~/.secrets/`，不進 Git）自動上傳與校驗。
   - **次選**：若本機安裝並核准 `rclone`，以 `rclone copy` 同步並驗算校驗碼。
   - **保底**：`archive_sync.py` 在 VM 打包單集歸檔結構與 `manifest_sha256.txt`，由創作者／Muse 透過瀏覽器／SSH 下載上傳至 Drive。

---

## 7. QC 門設計與「事實分層」成片落地

### 7.1 QC 門規格表（含 QC-1 自動比對與 QC-1.5 預演門）

| QC 門 | 時機 | 檢查項目 | 通過標準（Pass Criteria） | 執行與簽核 |
| :--- | :--- | :--- | :--- | :--- |
| **QC-0 入口門** | 階段 1 | 劇本包 Schema（含 TTS 欄位與分鏡 `@ASSET_ID` 顯式引用）、上游核准憑證、`beats` 事實分層完整性、來源 URL 與時間戳非空、六層資產庫（`bible/assets_manifest.yaml`：身分／服裝／場景／道具／負參考）皆有當集入鏡鎖定資產且**角色聲線資產 `bible/voices/*.yaml` 已達 `LOCKED` 狀態**（Phase 3 人工依清單核對 EP001 最小集；Phase 5 由 `pack_validator.py` 自動校驗） | 零 Schema 錯誤；100% 劇情點有 `fact_tier` 標記；所有當集入鏡 `@ASSET_ID` 皆在 `assets_manifest.yaml` 具 `LOCKED` 紀錄與定版 `voice_id` | Phase 3 人工核對／Phase 5 `agy` 自動檢核 → **`Muse` 簽核** |
| **QC-1 首幀連戲門** | 階段 3 | **自動比對（Phase 5 `visual_qc_helper.py`；Phase 3 人工對照定妝與 `casting/negative_examples/` 反例圖）**：將新首幀與定稿定妝／首幀基準庫比對四維——① **臉部相似度** ② **髮型輪廓** ③ **服裝主色** ④ **場景光線色溫**，僅標記低於門檻項與新造型。<br>**人工聚焦複核**：只審被標記項（`FLAGGED`）＋新造型首次登場，並兼查 9:16 UI 安全區與中文字亂碼 | 100% 鏡頭各有 1 張核准專屬首幀圖；所有 `FLAGGED` 項皆完成人工覆核（重畫或確認誤報放行） | `visual_qc_helper`（Phase 5）自動標記 → **`Muse` 審標記項**（新角色／新造型須 **`創作者` 簽核**） |
| **QC-1.5 動態預演門** | 階段 3.5（**常線強制；快線跳過**） | 創作者於 **3 分鐘內**檢視低成本動態預演片（`animatic.mp4`，已掛載正式 TTS 對白）：片頭 3 秒抓力、全集節奏與呼吸、鏡頭景別銜接無跳軸、**TTS 對白語氣／發音與畫面秒數合拍度**；**明文不驗口型**，並同步標註正臉特寫長句為 `LIP_SENSITIVE` 當場改拆切鏡結構 | 創作者簽核通過並完成 `LIP_SENSITIVE` 標記拆鏡，始得啟動階段 4 正式抽卡；快線依 1.3 節跳過此 GPU 門，僅做 1 分鐘 CPU 靜態首幀＋TTS 快檢 | `agy` 產片 → **`創作者` 3 分鐘拍板** |
| **QC-2 抽卡挑片門** | 階段 5 | **第一段（自動技術初篩）**：無黑幀/凍結幀、淨時長達標（含頭尾各 0.5s 緩衝）。<br>**第二段（逐鏡連戲與口型節奏清單）**：臉部全程不崩、手指與道具不穿幫、服裝/背景不突變、**人物開口節奏與表情推進可貼合 TTS 對白（不因原生人聲讀音報廢好畫面）**（挑片頁頂部同步顯示餘額燈號） | 每鏡鎖定 1 支合格片段並自動回寫 `yield_log.jsonl`；若單鏡正面近景口型貼合不佳，改選他條、微調 `audio_offset_ms` 或以證據卡／B-roll 切鏡化解，**嚴禁退回原生人聲** | `agy` 自動預篩 → `Muse` 初篩 → **`創作者` 拍板英雄鏡** |
| **QC-3 成片終審門（鐵律）** | 階段 8 | ① 全片流暢播放、頭尾各剪 0.5 秒無殘幀 ② 繁體中文字幕零錯字、台灣用語無陸詞穿幫 ③ **TTS 對白發音正確（含「范蠡」ㄌㄧˇ）、無原生人聲殘留重音、口型體感自然且音量平順** ④ **事實分層角標與片尾聲明卡 100% 與劇本包一致** ⑤ 無名譽誹謗或未揭露之虛構誤導 | 全部檢核項為 Pass，寫入含版本 SHA256 之 `approval_final.json` | **`創作者本人強制人工簽核`**（通過後方可手動發布） |

#### QC-1 自動連戲比對維度與誤報處理原則（`visual_qc_helper.py`）
1. **四維自動比對基準與門檻**：
   - **臉部相似度**：比對新首幀人臉特徵向量與 `01_Bible/Characters/{char_id}/` 定妝三視圖之餘弦相似度（低於預設門檻即標記 `FACE_DRIFT`；無正臉背影鏡標記 `NO_FACE_SKIP`）。
   - **髮型輪廓**：比對頭部輪廓掩膜與髮色分佈（偏差超標記 `HAIR_SHIFT`）。
   - **服裝主色**：比對軀幹區主要 HSV 色盤直方圖與該集鎖定 `outfit_id` 基準圖（偏移超標記 `OUTFIT_COLOR_SHIFT`）。
   - **場景光線色溫**：比對全圖平均色溫／Lab 色度與同場景基準圖及相鄰前鏡（突變超標記 `LIGHTING_TEMP_SHIFT`）。
   - 四維皆達標且屬既有定妝角色／造型者，歸為 `AUTO_PASS_CANDIDATE`（縮圖頁一鍵批次放行）；任一維度未達門檻、或屬新角色／新造型首次登場，一律標為 `FLAGGED` 推送至人工必審區。
2. **誤報處理原則（鐵律）**：
   - **自動標記僅供提示，嚴禁自動退件**：`visual_qc_helper.py` 產出之 `FLAGGED` 標記僅作為縮小人工眼力範圍的輔助提示（Advisory Only），**腳本絕不得自動刪除、自動退件或自動觸發重畫消耗算力**。
   - **最終以人工覆核為準**：所有被標記項目一律由 Muse（既有造型）或創作者（新造型／英雄鏡）人工覆核決定；遇劇情刻意設計之合理偏差（例如紅色警報霓虹光導致色溫偏移、大遠景背影、角色臨時換穿雨衣），人工於檢核頁點選「**誤報放行（`override_pass`＋備註）**」即可直接核准進入下一階段，並記回日誌供後續微調門檻。

### 7.2 「事實分層在成片中的呈現」具體落地規範
把《第二次文明》的 `FACT / INFERENCE / HYPOTHESIS / FICTION` 轉化為**高辨識度、不破壞戲劇沉浸感**的視覺系統（全程由 `drama_assembler.py` 讀取 `script_pack.json` 自動渲染，人工不需逐鏡手貼）：

1. **片中動態角標（HUD Badge，固定於左上角安全區 `x=54, y=140`，避開 IG/Shorts 頂部與右側 UI）**：
   - 依每個 `beat` 的時間碼自動切換，採半透明深色毛玻璃底框（透明度 65%）＋色點識別：
     - **`FACT`**（青綠色 `#2DD4BF`）：`● 事實 | {hud_label}`（例如 `● 事實 | 2026.11 公開財報`）
     - **`INFERENCE`**（琥珀黃 `#FBBF24`）：`◐ 推論 | {hud_label}`（例如 `◐ 推論 | 成本結構分析`）
     - **`HYPOTHESIS`**（靛紫色 `#818CF8`）：`◎ 假說 | {hud_label}`（例如 `◎ 假說 | 博弈推演`）
     - **`FICTION`**（暖霧灰 `#94A3B8`）：`◇ 戲劇演繹`
   - 呈現節奏：層級切換時淡入顯示 **3 秒後自動降為極簡色點縮略標**（或由創作者拍板是否全段低調常駐），兼顧資訊透明與電影觀感。
2. **片尾 3.5 秒「事實分層聲明卡（Truth Ledger Card）」**：
   - 成片最後強制接 3.5 秒結構化資訊卡（可搭配片尾餘韻音樂），由程式自動從 `script_pack.json` 填入：
     - **【本集真實事件錨點】**：條列 1–2 筆核心 `FACT` 摘要與發生日期。
     - **【分層聲明】**：「本片角色『范蠡』與人物對話屬世界觀戲劇演繹（FICTION）；結構與利益分析屬推論／假說（INFERENCE / HYPOTHESIS），不構成投資或法律建議。」
     - **【查核來源】**：「完整來源連結與時間戳 → 見置頂留言／Personal Lab（附簡短網址）」。
3. **通路證據閉環**：發布時同步於置頂留言貼上核心來源摘要，並連結至 Personal Lab 單集檔案頁，讓觀眾可追溯每一個 `FACT` 的原始出處。

---

## 8. 成本與產能估算

### 8.1 預算上限與明確假設（所有估算皆基於以下假設）
- **預算上限與商用訂閱（v1.3 納入低額 TTS 商用授權）**：
  - Google Colab：**200 運算單元（CU）／月** ≈ **117 小時 L4 GPU**（換算率 **1.71 CU／小時**，約 **0.0285 CU／分鐘**；註：依 `VOICE_RESEARCH.md` 彙整，Google 未官方公布 L4 費率，2026-10 底使用者實測區間約 1.5–1.94 CU/小時）。
  - Google Flow：**1,050 Flow 點／月**（v1.4 依 2026-11-27 帳戶實測基準更新，原 v1.3 暫估 1,000 點；實務仍以 `gflow credits` 即時回傳為準；Flow 產圖免費，僅影片計點）。
  - **ElevenLabs TTS 商用預算（v1.3 新增、v1.4 依帳戶實測校準）**：
    - **API 按量計價**：Eleven v4 `$0.08 / 1K 字符`（`$80 / M`；v4 Turbo/Flash `$0.04 / 1K`）。
    - **月訂閱方案（二擇一，免費版不可商用）**：初期低量可選 **Starter `US$6／月`**（**40,000 字符上限／10 聲線槽**，依 `VOICE_AUDITION_REPORT_R2.md` 2026-11-27 帳戶實測值更新，取代原 v1.3 寫法 30k credits；≈ 57 集／月，起含商用授權）；常態／高產推薦 **Creator `US$22／月`**（121k credits ≈ 170 集／月，含商用授權與 PVC）。
- **核心作業假設**：
  1. **有效成片率（Yield）與動態抽卡倍率**：EP001 取調研中位數 **33%** 基準定值 → 常線平均每鏡抽卡 **$N = 3$ 次**、快線 **$N = 2$ 次**；EP002 起啟用第 2.4.1 節動態倍率表（高過稿鏡頭自動降 $N$ 省額度，以下預算試算以保守中位基準計）。
  2. **Flow（Veo 3.1）計費假設**：
     - **基準方案（2026-12-05 前現行）**：常規核心鏡採 **Veo 3.1 Fast（假設 20 點／次生成）**；僅特別重要單集之片頭 Hook 視需要升級 **Veo 3.1 Quality（假設 100 點／次生成）**。
     - **Lite-only 退役應變情境（2026-12-05 起）**：`gflow models list` 已確認 2026-12-05 起 Fast 與 Quality 退役、僅餘 **Veo 3.1 Lite**。目前 **Lite 單次點數未知（待驗證假設）**，下方試算先採情境假設 **10 點／次生成**，並同步試算「Lite 畫質不足改由 H3 Ref2V 補位英雄鏡」之算力成本；實際點數須依第 5.3 節(d) 透過 `gflow credits user --json` 實測回填。
     - *敏感度備註*：若因版本或方案變動導致全部 Flow 鏡頭皆須以 100 點／次計費，見 8.3 降載對照。
  3. **Colab L4 生成耗時初估假設（對應 2.6 節 9:16 目標解析度，均列為 MVP 校準項）**：
     - 產圖（`flux-klein` / `qwen-image` / `minimax-h3-image`）：**0.7 分鐘／張**（每鏡產 2 張候選挑 1）。
     - **階段 3.5 低成本動態預演（`wan-ltx-video` LTX，低解析 `384×672`/`512×896`，$N=1$）**：初估 **0.5 分鐘／鏡**（僅常線執行，快線跳過；*待 5.3 節(c) 一併實測校準*）。
     - `minimax-h3-video`（5–6 秒 9:16，基準目標 `megapixels ≈ 1.0` 約 768×1344）：初估 **5.0 分鐘／次**（*精確 768×1344 耗時待 5.3 節(c) 實測校準*）。
     - `wan-ltx-video`（Wan 2.2，5 秒動作鏡，目標 720×1280 或降載 480×832）：初估 **4.0 分鐘／次**（*待實測校準*）。
     - `wan-ltx-video`（LTX，3 秒正式快切鏡，目標 576×1024）：初估 **1.5 分鐘／次**（*待實測校準*）。
     - **系統開銷緩衝**：每次喚醒與切換 profile 冷啟動合計 **20 分鐘／集（常線）**、**12 分鐘／集（快線）**；另加 **25% 重跑與異常緩衝**。
  4. **TTS 對白字數與重生成假設（來源：`VOICE_RESEARCH.md` §2 換算）**：
     - 常線單集對白（約 2 分鐘，含停頓中文語速 300–350 字／分）：**≈ 700 中文字／集** → API 單次生成 `700 × $0.08/1K` **≈ `US$0.056／集`**；含 2–3 倍重生成（調情緒／糾音）≈ **`US$0.12–0.17／集`**（仍遠低於 **`< US$0.5／集`**）。
     - 快線單集對白（60–75 秒）：約 **400–500 中文字／集** → 基準 ≈ **`US$0.032–0.040／集`**（含重生成 ≈ `US$0.08–0.12／集`）。
     - 純 VM 直呼 HTTPS API，消耗 **0 Colab CU、0 Flow 點**；若採訂閱方案（Starter `$6/月` 或 Creator `$22/月`），月內額度折算每集有效邊際成本更低。

### 8.2 單集資源消耗拆解

#### A. 常線單集（目標 2 分鐘，20 鏡，含 TTS 聲音先行與階段 3.5 低成本動態預演）
- 鏡頭配比：Flow 4 鏡（Fast）＋ H3 9 鏡 ＋ Wan 2.2 4 鏡 ＋ LTX 2 鏡 ＋ 2.5D 證據卡 1 鏡（0 GPU）。
- **ElevenLabs TTS（VM 直呼，0 GPU）**：≈ 700 字 × `$0.08/1K` = **≈ `US$0.056／集`**（含 2–3× 重生成約 **`US$0.12–0.17／集`**，仍 `< US$0.5`；訂閱額度內消耗約 700–2,100 credits）。
- **Google Flow 點數**：4 鏡 × 3 次抽卡 × 20 點 = **240 點／集**（預演段全走 LTX，**0 Flow 點**；若其中 1 鏡升級 Quality 抽 2 次，則為 380 點／集；基準估算採 240 點）。
- **Colab L4 耗時與 CU**：
  - 首幀產圖：16 鏡 × 2 張 × 0.7 分 = 22.4 分鐘（4 鏡 Flow 走 `gflow run` 免費產圖）
  - **階段 3.5 動態預演（Animatic）**：19 鏡 GPU 鏡頭 × 1 次 × 0.5 分 = **9.5 分鐘**（含緩衝與一次小冷啟動約 +0.45–0.6 CU）
  - H3 影片：9 鏡 × 3 次 × 5.0 分 = 135.0 分鐘
  - Wan 2.2：4 鏡 × 3 次 × 4.0 分 = 48.0 分鐘
  - LTX 正式鏡：2 鏡 × 2 次 × 1.5 分 = 6.0 分鐘
  - 小計：220.9 分鐘 → 加 25% 緩衝（+55.2 分）＋冷啟動（20 分）= **296.1 分鐘（約 4.94 小時 L4）**
  - **換算 CU**：`4.94 × 1.71 ≈ 8.45 CU` → 保守取 **9.5–11.5 CU／集**（較 v1.1 僅增約 +0.5 CU，卻可提前攔截整集節奏返工）。

#### B. 快線單集（目標 75 秒，12 鏡，含 TTS 聲音先行、預設跳過階段 3.5 GPU 預演）
- 鏡頭配比：Flow 2 鏡（Fast）＋ H3 4 鏡 ＋ Wan 2.2 2 鏡 ＋ LTX 2 鏡 ＋ 2.5D 證據卡 2 鏡（0 GPU）；常駐場景直接複用首幀庫，僅補生成 6 鏡新首幀；**階段 3.5 跳過 GPU 預演**（0 額外 CU，僅 10 秒 CPU 靜態板＋正式 TTS 快檢）。
- **ElevenLabs TTS（VM 直呼，0 GPU）**：≈ 400–500 字 → 基準 **≈ `US$0.032–0.040／集`**（含重生成 `< US$0.12／集`）。
- **Google Flow 點數**：2 鏡 × 2 次抽卡 × 20 點 = **80 點／集**（預留 1 次救火重抽 = **100 點／集**）。
- **Colab L4 耗時與 CU**：
  - 首幀產圖：6 鏡 × 2 張 × 0.7 分 = 8.4 分鐘
  - H3 影片：4 鏡 × 2 次 × 5.0 分 = 40.0 分鐘
  - Wan 2.2：2 鏡 × 2 次 × 4.0 分 = 16.0 分鐘
  - LTX：2 鏡 × 2 次 × 1.5 分 = 6.0 分鐘
  - 小計：70.4 分鐘 → 加 25% 緩衝（+17.6 分）＋冷啟動（12 分）= **100.0 分鐘（約 1.67 小時 L4）**
  - **換算 CU**：`1.67 × 1.71 ≈ 2.85 CU` → 保守取 **3.5–4.5 CU／集**。

#### C. Lite-only 退役應變單集拆解（2026-12-05 起；*假設 Lite = 10 點／次，待驗證*）
- **情況 A（Lite 畫質達標，沿用原英雄鏡配比）**：
  - **常線單集（含 TTS 與預演）**：Flow 4 鏡 × 3 次 × 10 點（待驗證假設）= **120 點／集**；Colab 維持 **9.5–11.5 CU／集**；TTS 維持 **≈ `US$0.056`（含重抽 `< US$0.5`）**。
  - **快線單集**：Flow 2 鏡 × 2 次 × 10 點 ＋ 1 次救火預留 = **50 點／集**；Colab 維持 **3.5–4.5 CU／集**；TTS 維持 **≈ `US$0.032–0.040`（含重抽 `< US$0.12`）**。
- **情況 B（Lite 畫質不足以扛英雄鏡，由 H3 Ref2V 補位英雄鏡）**：
  - **常線單集（含 TTS 與預演）**：原 4 顆 Flow 英雄鏡改交 H3 Ref2V（抽卡提升至 $N=4$），H3 增耗 `4 × 4 × 5.0 = +80 分`（含 25% 緩衝為 +100 分 ≈ +1.67 小時 ≈ `+2.85 CU`）→ 單集 Colab 升至 **12.5–14.5 CU／集**；Flow 點數降至 **0–60 點／集**（僅次要中景或全面退守免費產圖）；TTS 維持 **≈ `US$0.056`（含重抽 `< US$0.5`）**。
  - **快線單集**：原 2 顆 Flow 英雄鏡改交 H3 Ref2V（$N=3$），H3 增耗 `2 × 3 × 5.0 = +30 分`（含 25% 緩衝 ≈ `+1.07 CU`）→ 單集 Colab 升至 **4.5–5.5 CU／集**；Flow 點數降至 **0–30 點／集**；TTS 維持 **≈ `US$0.032–0.040`**。

### 8.3 月度產能上限與瓶頸分析（已納入常線預演段與 TTS 成本）

| 營運配置情境 | 月產量組合 | Flow 點數預估（上限 1,050） | Colab CU 預估（上限 200） | ElevenLabs TTS 預估（API 等值／訂閱） | 說明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **建議穩態（首選，12/05 前基準）** | **3 集常線 ＋ 2 集快線（共 5 集／月）** | `3×240 + 2×100` = **920 點**（剩 130 點緩衝） | `3×10.5 + 2×4` ＋ 定妝測試 12 = **52 CU**（僅用 26%） | API 等值 ≈ **`$0.25`**（含 3× 重抽 `< $0.8`）；訂閱 **Starter `$6/月`**（40,000 字／10 槽，綽綽有餘）或 **Creator `$22/月`** | 畫質、時事靈敏度與創作者審片體力（每月 ~3.5 小時人工）最平衡 |
| **週更常線型（12/05 前基準）** | **4 集常線 ＋ 0 集快線（共 4 集／月）** | `4×240` = **960 點** | `4×10.5` ＋ 測試 10 = **52 CU**（僅用 26%） | API 等值 ≈ **`$0.22`**（含重抽 `< $0.7`）；**Starter `$6/月`** 覆蓋 | 穩定連載，遇大新聞時該週改走快線不超額 |
| **高產極限型（壓縮 Flow 佔比）** | **4 集常線 ＋ 4 集快線（共 8 集／月）** | 每集 Flow 限 2 鏡 Fast（常線 120 點、快線 80 點）= **800 點** | `4×13.5 + 4×4.5` ＋ 測試 15 = **87 CU**（用 44%） | API 等值 ≈ **`$0.38`**（含重抽 `< $1.2`）；**Starter `$6/月`** 仍足夠（40,000 字／≈57 集額度） | 主力對白改全交 H3；受 `gflow-cli` 與 TTS 自動化加持，人力瓶頸大幅緩解 |
| **Lite-only 情境 A（2026-12-05 起，Lite 達標）** | **穩態 5 集（3 常＋2 快）**<br>**上限 10 集（6 常＋4 快）** | *假設 10 點／次（待驗證）*：<br>5 集 = **460 點**；<br>10 集 = `6×120 + 4×50` = **920 點** | 5 集 ≈ **52 CU**（26%）；<br>10 集 ≈ **93–103 CU**（~50%） | 5–10 集 API 等值 ≈ **`$0.25–0.50`**（含重抽 `< $1.5`）；**Starter `$6/月`** 或 **Creator `$22/月`** | 若 10 點假設成立且畫質達標，Flow 不再是 5 集穩態瓶頸（若實測為 20 點則回到上列基準） |
| **Lite-only 情境 B（2026-12-05 起，Lite 不扛英雄鏡 → H3 Ref2V 補位）** | **穩態 5 集（3 常＋2 快）**<br>**高產 8 集（4 常＋4 快）** | **0–240 點**（Flow 僅跑免費產圖或極少次要中景） | 5 集 = `3×13.5 + 2×5` ＋ 測試 12 ≈ **63 CU**（32%）；<br>8 集 = `4×13.5 + 4×5` ＋ 測試 15 ≈ **89 CU**（45%） | API 等值 ≈ **`$0.25–0.38`**（含重抽 `< $1.2`）；**Starter `$6/月`** 或 **Creator `$22/月`** | Colab 200 CU 充裕度足以完全兜底 Flow 退役衝擊；全面 TTS 使切換引擎零聲線斷層 |
| **敏感度備案（若 Flow 全採 100 點 Quality）** | **3 集常線 ＋ 2 集快線（共 5 集／月）** | 僅每集片頭 1 顆 Hook 走 Flow（抽 2 次 = 200 點/集，快線全走 H3）= **600 點** | H3 承接原 Flow 對白，增耗約 +15 CU → 合計 **~67 CU** | 同上（**Starter `$6/月`** 覆蓋） | 產線具備完整彈性，不因 Flow 計費調整而停擺 |

> **關鍵架構洞察**：在每月 200 CU 與 1,050 Flow 點的結構下，**Colab GPU 算力非常充裕（含常線預演段也僅用 26%–32%，即便全面 H3 補位也僅 ~32%–45%）**；新增之 **ElevenLabs TTS 成本每集僅約 US$0.056（含重生成倍率仍 <US$0.5，Starter US$6/月含 40,000 字符／10 聲線槽或 Creator US$22/月即可涵蓋全月產量）**，相對影片生成成本幾乎可忽略，卻徹底解決了跨集跨引擎聲線漂移與台灣讀音痛點。

### 8.4 成本護欄自動化與自動降級策略
為避免批次自動排程（`tts_batch_runner` ＋ `flow_batch_runner` ＋ `comfy_batch_runner`）在無人看守時意外燒光月度配額，影響突發時事快線出片，自 v1.2 起於每次路由與批次啟動前強制執行**自動成本護欄（Pre-Flight Budget Guard）**：

1. **批次啟動前自動查餘額機制（`budget_ledger.py`）**：
   - **Google Flow 點數餘額**：執行 `gflow credits user --json`（或 `gflow credits list --json`）直接向 Flow 讀取帳戶即時剩餘點數（**已驗證本機 `gflow-cli v0.107.0` 內建此指令且零扣點**；待創作者完成一次性 `gflow auth login` 後即可實機連線查詢，登入前暫以本機 `flow_usage.jsonl` 扣減帳本備援並標註 `OFFLINE_ESTIMATE`）。另於每筆 `gflow video` 指令強制掛入 `--max-credits` 作為單筆扣點硬熔斷。
   - **Colab CU 餘額**：自動彙算當月 `metrics/gpu_usage.jsonl` 累積 L4 GPU 分鐘數 × `0.0285 CU/分`，自 200 CU 月上限扣除並額外預留 **15% 記帳誤差安全緩衝**，寫入 `metrics/budget_snapshot.json`。
   - **ElevenLabs TTS 額度與費用追蹤**：彙算當月 `metrics/tts_usage.jsonl` 累積字符數、credits 消耗與估算美元費用（單集對白字符超過 `3,000 字` 即發異常防呆告警，防迴圈重複呼叫 API）。
2. **警戒線與自動降級策略表**：

| 資源維度 | 剩餘餘額區間（月配額） | 護欄燈號 | 自動降級策略（`shot_router.py` 與批次執行器強制生效） |
| :--- | :--- | :--- | :--- |
| **Flow 點數**<br>（上限 1,050 點） | **> 300 點（>30%）** | 🟢 綠燈（正常） | 維持既定常線／快線路由規則 |
| **Flow 點數** | **150–300 點（15%–30%，警戒線 L1）** | 🟡 黃燈（降級補位） | **英雄鏡依序降級 H3 Ref2V 補位**：常線僅保留片頭 1–2 顆最高優先 Hook 走 Flow，其餘英雄對白鏡自動改由 `minimax-h3-video`（Ref2V `768×1344`）補位；快線保留原 Flow 配額優先 |
| **Flow 點數** | **50–150 點（5%–15%，警戒線 L2）** | 🟠 橘燈（保快線） | **新常線集暫停啟動 Flow 影片段**（常線全面轉 H3 Ref2V 補位＋0 點 Flow 免費產圖；若同步逼近 CU 警戒則暫停開新常線集）；剩餘 Flow 點數**專款保留給快線優先** |
| **Flow 點數** | **< 50 點（<5%，硬停線 L3）** | 🔴 紅燈（熔斷） | 自動鎖死所有 Flow 付費影片佇列（僅放行 0 點 `gflow run` 免費產圖），全線強制切入 H3 Ref2V 補位並發告警 |
| **Colab CU**<br>（上限 200 CU） | **> 60 CU（>30%）** | 🟢 綠燈（正常） | 維持既定目標解析度與動態倍率表 |
| **Colab CU** | **30–60 CU（15%–30%，警戒線 L1）** | 🟡 黃燈（省算力） | 常線非英雄鏡自動降一檔解析度（H3 `544×960`、Wan `480×832`）並將動態 $N$ 上限鎖為 3 |
| **Colab CU** | **15–30 CU（7.5%–15%，警戒線 L2）** | 🟠 橘燈（停常線、保快線） | **自動暫停啟動新常線集**，剩餘 CU **優先保留給突發時事快線**（每集約需 3.5–5 CU）與進行中集數之補抽（創作者可明確帶 `--force-override` 覆寫） |
| **Colab CU** | **< 15 CU（<7.5%，硬停線 L3）** | 🔴 紅燈（熔斷） | 暫停所有常線與非必要 GPU 抽卡；快線自動降級為「2.5D 證據圖卡（CPU）＋預存工作室常駐圖＋**ElevenLabs TTS 正式對白（VM 直呼，0 GPU）**」極速保底模式，待次月重置 |
| **ElevenLabs TTS**<br>（Starter 40,000 字・10 槽 / Creator 121k） | **月餘額 < 15% 或單集 > 3,000 字** | 🟡/🔴 警示熔斷 | 單集防呆熔斷防止腳本無限重試；月額度低於 15% 時通知創作者決定升級訂閱或依 4.3 節備援梯隊處置（**不自動無預警切換主角聲線**） |

3. **餘額狀態強制顯示位置**：
   - **挑片頁頂部狀態列（`review.html`）**：每次產出挑片頁時，於頁面最上方固定橫幅顯示「🟢/🟡/🟠/🔴 護欄燈號｜Flow 剩餘點數（標明即時 `gflow credits` 或離線推算）｜Colab 剩餘 CU｜ElevenLabs TTS 本月已耗字數與費用｜是否觸發降級規則」。
   - **每集成本回報（`episodes/EP{NNN}/qc/cost_report.md` 與 `archive_sync.py` 交接摘要）**：列明本集 Flow 實耗點數、L4 總分鐘與 CU 實耗、**TTS 字符數／重抽次數／實估費用**、階段 3.5 預演佔比、單鏡均耗、動態倍率省下的抽卡數，以及截至本集完成後之月度剩餘餘額。

---

## 9. 風險清單與需創作者拍板／辦理事項

### 9.1 關鍵風險、未查證事項與緩解對策

| 風險項目 | 等級 | 緩解對策 |
| :--- | :--- | :--- |
| **時事內容法務／名譽風險** | 高 | 嚴格執行 QC-0（來源與時間戳必驗）與 QC-3（創作者終審）；成片透過四色角標與片尾聲明卡清楚區隔 `FACT` 與 `FICTION`，避免把假說演成既定事實。 |
| **MiniMax H3 開源權重地域授權灰區（v1.4 登錄，V1.4-04）** | 高（已登錄） | **風險已登錄，Creator 2026-11-27 裁示照原設計使用，路由不改**。客觀事實併記：MiniMax H3 開源權重授權條款（Community License Section V.4）明確排除 US／EU／UK／南韓（含產出使用）；Colab 實例多配發位於美區機房，實務上構成地域授權灰區。Creator 裁示理由：使用者為台灣用戶（「我是台灣不是美區沒事的」），由 Creator 本人拍板維持原設計使用。 |
| **Flow 模型退役（2026-12-05 起僅餘 Veo 3.1 Lite）** | 高 | 已於第 2.5、8.2、8.3 節預備 Lite-only 雙分支應變：透過 `shot_router.py` 支援一鍵切換 `lite_only`／`lite_degraded_h3_takeover`；若 Lite 畫質不足以扛英雄鏡，即由 H3 Ref2V（`768×1344`、$N=4$）補位並善用 Flow 免費產圖作為高質感首幀底座；若 Lite 與 H3 雙重受阻則依 §2.5 評估按量商業 API（如 Kling 4.0 API）。 |
| **ElevenLabs Voice Design 指定台灣腔的穩定性〔未查證〕** | 高 | 依 `VOICE_RESEARCH.md`「Could not verify」：ElevenLabs 官方 accent 選項清單未查證有 Taiwan 專項，**不得視為已保證一次命中之能力**。緩解方式：以「英文描述多組抽樣＋驗收稿（四詞句＋『我是范蠡』＋情緒四連句）一票否決」流程控管，抽不到則退選 ElevenLabs 聲音庫年輕男聲同流程驗收，並將「聲線定版驗收」列為 EP001 開拍前硬門檻。 |
| **備選 1 Fish Audio 庫內台灣腔男聲實際讀音〔未查證〕** | 中 | 依 `VOICE_RESEARCH.md`：Fish 聲音庫雖存在台灣腔男聲條目，但第三方盲聽曾指 Fish 讀音偏大陸，且**庫內台灣腔男聲未經四詞標準實測（不得寫作已確認能力）**。硬門檻：啟用或轉正前必須先自測四詞驗收稿過關，未過不啟用。 |
| **TTS 供應商漲價、停服或模型版本升級漂移** | 中 | ① 嚴格鎖定 `model_id: eleven_v4` 並將模型升級視同換聲，強制重跑驗收稿回歸試聽；② 建立第 4.3 節四層 TTS 備援梯隊（Fish Audio → CosyVoice 3 Apache-2.0 Colab 自架 → Azure zh-TW 保底）；③ **〔未查證〕**若日後轉由 CosyVoice 3 接手，拿 ElevenLabs 定版合成音當 zero-shot prompt 是否符合 ElevenLabs 服務條款未經法務查核，保守合規作法為以 VoxCPM2（Apache-2.0）Voice Design 重新定版。 |
| **跨模型（Veo vs H3）畫風斷層與 TTS 口型貼合落差** | 中 | 人聲斷層已由單一 ElevenLabs `voice_id` 根除；畫風靠統一首幀圖與提示詞底座控制；TTS 口型貼合靠「聲音先行鎖定鏡長＋影片帶對白提示生成＋景別調度與 J/L-cut 切鏡」化解，並於 EP001 5.3 節(b) 實測校準（嚴禁為遷就口型退回漂移原生人聲）。 |
| **`gflow-cli` 自動化遇上游 Flow UI 改版或 Session 失效** | 中 | `flow_batch_runner.py` 遇 Session 過期即中止不重試，並支援 `gflow credits --refresh` 續期；若 Flow 網頁改版導致 CLI 暫失效，隨時降級至 `flow_prompt_sheet.md` 人工瀏覽器操作或 8.4 節 H3 Ref2V 補位。 |
| **Colab 連線中斷或 L4 配額／CU 費率波動〔L4 官方費率未公布〕** | 中 | `comfy_batch_runner.py` 實作任務狀態檔（`jobs_state.json`）與斷點續傳；快線優先備妥 2.5D 證據卡＋VM TTS 降級方案（0 GPU）；L4 實際 CU 費率（2026-10 底有調漲回報）於 5.3 節(c) 實測校準回填。 |
| **VM 磁碟爆滿（42GB）或 90 天試用到期** | 中 | 單集歸檔驗證後 24 小時內清除 VM 抽卡廢片；所有腳本與設定進 Git（API key 與憑證存 `~/.secrets/` 不進 Git）；第 75 天執行遷移演練。 |

### 9.2 創作者決策清單與 MVP 啟動前必辦事項（2 題已定案，餘 5 題分級＋2 項前置必辦）

7 道設計決策中，**決策 1（通路架構，v1.2）與決策 3（聲音總策略與 TTS 備援梯隊，v1.3）已正式拍板定案**；其餘 5 道未決項目分為**【A 組：MVP 啟動前必須拍板／辦理】**（含 2 道待拍板決策＋2 項 EP001 開拍前必辦作業）與**【B 組：可延後決定】**（皆提供暫行預設值，EP001 MVP 可先行啟動跑通）：

| 分級／狀態 | 編號與主題 | 結論／建議選項／辦理責任 | 暫行預設值／備註 |
| :--- | :--- | :--- | :--- |
| **✅ 已定案（v1.2 拍板）** | 決策 1：IG 通路主場與冷啟動架構 | **已定案：完全獨立新帳號** | 擱置 `@chao.and.nao`、移除 Collab 流程；改以 Threads 快線＋Personal Lab 證據頁互導起量 |
| **✅ 已定案（v1.3 拍板）** | 決策 3：聲音總策略與備援音源（原退回軌音源） | **已定案：全面改採 ElevenLabs v4 ＋ Voice Design 全合成 TTS 配音；原 A 案（創作者手機原聲補錄）作廢** | Veo 3.1／H3 原生音訊僅留環境聲／音效／音樂層、捨棄原生人聲；原退回軌改制為「TTS 備援梯隊」；MiniMax 因台灣讀音 0/4 正式淘汰 |
| **A 組：MVP 啟動前必辦** | **前置必辦 1（v1.3 新增）：ElevenLabs 帳號註冊與 API key 取得** | **創作者本人辦理**（選 Starter `$6/月` 或 Creator `$22/月` 商用方案；免費版不可商用） | API key 交付存入 VM `~/.secrets/elevenlabs.key`（權限 600，絕不進 repo），供 `tts_batch_runner.py` 與聲線驗收使用 |
| **A 組：MVP 啟動前必辦** | **前置必辦 2（v1.3 新增）：主角「范蠡」聲線定版驗收** | **創作者＋Muse 辦理**（見 4.2.2 與 5.3 節前置硬門檻） | 未通過驗收稿（四詞＋「我是范蠡」＋情緒四連句）並鎖定 `voice_id` 至 `bible/voices/FANLI.yaml` 不得開拍 EP001 |
| **A 組：MVP 啟動前必須拍板** | 決策 4：成片「事實分層角標」顯示方式 | 選項 A | —（決定 P0-5 疊加渲染規格） |
| **A 組：MVP 啟動前必須拍板** | 決策 5：頭尾各剪 0.5 秒之「生成時長緩衝」 | 選項 A | —（決定 P0-2／P0-5 時長與裁切規則） |
| **B 組：可延後決定** | 決策 2：Flow（1,050 點/月）點數使用策略 | 選項 A（含 Lite 切換） | EP001 先跑 2 顆 Flow 現行可用鏡＋其餘 H3，待 5.3 節實測後拍板 |
| **B 組：可延後決定** | 決策 6：Google Drive 歸檔自動化層級 | 選項 A | 先走選項 B（VM 不放憑證，自動打包＋手動上傳），穩態後再升級 OAuth |
| **B 組：可延後決定** | 決策 7：上線初期連載節奏 | 選項 A | 暫採選項 A（雙週 1 常線＋機動快線）作預算基準，EP001 後依體力重估 |

---

#### 【已定案】拍板決策（2 題）

##### 決策 1（✅ 已定案，v1.2）：IG 通路主場與冷啟動架構
- **已拍板定案**：**`@chao.and.nao` 帳號定調擱置，本劇採「完全獨立新帳號」運作，不做 IG Collab 聯名借流量**。
- **執行落地**：
  1. 全面移除所有 Collab 相關流程（首發聯名、跨帳協作邀請與授權接受等步驟）。
  2. 新帳號冷啟動期以 **Threads 快線（15–20 秒高潮鉤子＋分層拆解串文）** 與 **Personal Lab 證據頁（完整來源檔案＋獨立帳號追蹤入口）** 雙向互導作為主要起量手段。
  3. IG Reels、Threads、YouTube Shorts 與 Personal Lab 全面以《第二次文明》統一品牌視覺與純粹時事推理劇調性建置。

##### 決策 3（✅ 已定案，v1.3）：聲音總策略與 TTS 備援梯隊（原退回軌音源）
- **原方案作廢說明**：原 v1.2 選項 A（創作者本人手機原聲補錄優先）依創作者「不用真人配音、不用創作者錄音」之明確指示**正式作廢**；原「雙軌原生人聲優先＋退回軌」架構同步翻轉。
- **已拍板定案**：
  1. **對白全面改由 TTS 全合成配音**：首選 **ElevenLabs（`eleven_v4`）＋ Voice Design 全合成聲線**（不碰未授權真人聲源、免創作者出聲）；由 `tts_batch_runner.py` 於 VM 直呼 API 逐句生成並鎖定鏡長（聲音先行）。
  2. **原生音訊分層保留**：Veo 3.1／MiniMax H3 影片生成可帶對白提示以取得口型與表演節奏，但組裝時**捨棄原生人聲**，原生音訊只保留環境聲、音效、音樂層。
  3. **原「退回軌」改制為「TTS 備援梯隊」**：主力 ElevenLabs v4 → **備選 1 Fish Audio 官方 API**（啟用前必須先過台灣讀音四詞驗收）→ **備選 2 CosyVoice 3 自架 Colab**（長期自持方案、Apache-2.0 商用）→ **保底 Microsoft Azure Speech zh-TW（`YunJhe`）**（旁白／系統音／緊急保底）。
  4. **選型與淘汰紀錄（來源：`VOICE_RESEARCH.md`）**：選型第一關為台灣讀音（克隆只學音色，讀音由模型語料決定）。依第三方盲聽四詞實測（「垃圾、企業、危險、星期」），ElevenLabs v4 過關定案；**MiniMax Speech（2.8 HD/Turbo）因台灣讀音 0/4 全錯且克隆無法修正，正式淘汰不列備選**；F5-TTS／ChatTTS（CC-BY-NC）與 Edge-TTS（非官方無商用授權）亦不列入產線。

---

#### 【A 組】MVP 啟動前必須拍板／辦理（2 項必辦＋2 題待拍板）

##### 前置必辦 1（v1.3 新增）：ElevenLabs 帳號註冊與 API key 取得
- **負責者**：**創作者本人辦理**（MVP 啟動前必完成）。
- **辦理細則**：註冊 ElevenLabs 帳號並開通含商用授權之付費方案（初期低量推薦 **Starter `US$6/月`**，常態或需 PVC 選 **Creator `US$22/月`**；**免費版無商用授權不可使用**），建立產線專用 API key 後存入 VM 受保護路徑 `~/.secrets/elevenlabs.key`（權限 `chmod 600`，**絕不提交進 Git repo**）。

##### 前置必辦 2（v1.3 新增）：主角「范蠡」聲線定版驗收
- **負責者**：**創作者＋Muse 辦理**（EP001 開拍前硬門檻，未定版不得開拍）。
- **辦理細則**：依第 4.2.2 節與第 5.3 節前置門檻，以 Voice Design 多組抽樣並逐組試聽研究報告驗收稿（四詞句＋「我是范蠡」＋情緒四連句，一票否決），定版後將鎖定 `voice_id`、`model_id: eleven_v4`、參數與驗收紀錄寫入 `bible/voices/FANLI.yaml`（`status: LOCKED`）。（註：另須完成一次性 `gflow auth login` 以啟動 `flow_batch_runner.py` 與即時點數查詢。）

##### 決策 4：成片「事實分層角標」的視覺顯示方式
- **選項 A（推薦）**：**層級切換時顯示 3 秒完整標籤（如 `● 事實 | 2026.11 公開財報`），之後縮為左上角極簡色點**＋片尾 3.5 秒完整聲明卡。
  - *理由*：兼顧視覺乾淨與高度透明，最像高質感紀錄劇／新聞電影。
- **選項 B**：全片左上角常駐完整文字標籤（資訊最醒目，但視覺略顯新聞台感）。
- **選項 C**：片中不放角標，僅放片尾 4 秒聲明卡（視覺最純粹，但觀眾滑走前無法即時辨識真實與虛構）。

##### 決策 5：頭尾各剪 0.5 秒家規的「生成時長緩衝」
- **選項 A（推薦）**：在 `shot_router.py` 強制設定「生成時長 = 劇本淨時長 + 1.0 秒」（對白鏡一律以 TTS 實測音檔秒數＋呼吸緩衝作為淨時長），剪輯時固定頭尾各切 0.5 秒，維持原劇本節奏不縮水。
- **選項 B**：直接依原長度生成後頭尾各切 0.5 秒（節奏更緊湊，但部分對白與畫面尾拍容易被切斷，不建議）。

---

#### 【B 組】可延後決定（3 題，附暫行預設值以便產線先跑）

##### 決策 2：Google Flow（1,050 點/月）點數使用策略（含 2026-12-05 退役切 Lite-only）
- **暫行預設值**：EP001 MVP 先採**「2 顆核心鏡走 Flow 現行可用模型（12/05 前測 Fast，12/05 後測 Lite，均由 `flow_batch_runner.py` 自動執行）＋其餘對白走 H3」**執行實測；待完成第 5.3 節(d) 驗證 Lite 實際單次點數與英雄鏡畫質後，再於 EP002 前正式拍板長期配額（若 Lite 畫質不達標則自動啟用 2.5 節 H3 Ref2V 補位預設）。
- **選項 A（推薦）**：12/05 前以 **Veo 3.1 Fast**、12/05 後以 **Veo 3.1 Lite**（畫質達標前提下）覆蓋每集 4 顆核心對白／Hook 鏡（穩態 5 集／月起）。
- **選項 B**：嚴格壓縮 Flow 用量（每集 0–1 顆 Hook，或僅用 `gflow run` 免費產圖），主力對白與英雄鏡全部交由 `minimax-h3-video`（Ref2V）自動跑完（不耗 Flow 點，產能可衝 8 集/月）。

##### 決策 6：Google Drive 歸檔自動化層級
- **暫行預設值**：MVP 期間暫採**選項 B（保守保底模式）**——VM 不放任何 Drive 憑證，由 `archive_sync.py` 打包符合第 6.2 節結構之單集歸檔目錄與 `manifest_sha256.txt`，由創作者／Muse 手動下載上傳至 Drive；待進入常態連載確認資安邊界後再升級為選項 A。
- **選項 A（推薦）**：於 VM 設定最小權限 OAuth（僅存取 `SecondCivilization_Studio/` 資料夾），由 `archive_sync.py` 自動上傳並驗證 SHA256。
- **選項 B**：VM 不放任何 Drive 憑證，由 `archive_sync.py` 打包單集歸檔目錄，創作者或 Muse 手動拉回上傳 Drive（最保守安全，但每集多 10 分鐘人工搬檔）。

##### 決策 7：上線初期連載節奏
- **暫行預設值**：暫以**選項 A（雙週 1 集常線＋機動快線）**作為 `config/routing_rules.yaml` 與月預算試算預設值，待 EP001 實測完實際生成耗時與人工挑片體力後再拍板是否調整。
- **選項 A（推薦）**：**雙週 1 集常線（2 集/月）＋ 視大新聞插播 1–2 集快線**，先穩跑 2 個月（4–6 集）把抽卡與腳本磨順，再拉升至每週 1 集。
- **選項 B**：首月即挑戰 **週更常線（4 集/月）＋ 快線**（流量起量快，但初期容易被挑片與定妝磨合拖垮節奏）。
