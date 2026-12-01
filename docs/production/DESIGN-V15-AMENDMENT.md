> **STATUS: SUPERSEDED（2026-12-01）**——本修訂案十項變更已併入 VM 主檔升版 v1.5，並隨主檔全文入庫為 `docs/production/DESIGN.md`（唯一真相源）。本案自此僅作歷史變更紀錄，不再作為有效規範；其後修訂一律走 `docs/production/DESIGN.md` 的 PR。

# DESIGN v1.5 修訂案（待併入 VM `~/drama-line/DESIGN.md`）

- 日期：2026-11-30 立案；**2026-12-01 冒煙結案後定稿**（第 3、7 項依六支冒煙裁決改寫，新增第 10 項閘道工程教訓）
- 用法：將下列變更併入 DESIGN v1.4.1 → 升版 v1.5。VM 主檔併入完成前，本案與 WORKFLOW_V3.md／STORYBOARD-SPEC-V3.md（現行 v3.2）併行有效，衝突以本案為準。

## 變更清單
1. **工作流版本**：生產工作流由 v2 升 v3。核心增補＝場面級連貫層（資產前置、場景資產、關鍵幀先行、QC-S），幀級不變量閘門沿用。
2. **資產銀行增層**：在既有六層之上，場景資產改 3D 母檔制——scene.json（blockout）為母資產，環境表/站位圖/構圖幀為渲染衍生物；角色資產增「全角色卡令」（含客串）與根圖不疊傳規則。
3. **引擎路由修訂**：
   - 對白特寫：H3 Ref2VA 沿用，但改「關鍵幀先行」（先合成靜態關鍵幀過 QC-1 再生成），廢止參考圖直驅。
   - 嘴型：主線定案 **Wan S2V**（聲音先行：TTS 定版 → 音訊驅動；閘道 profile `wan-s2v`，禁 --highvram）；**LTX Dub-It 不採用**（SM-LIP-1 查證：不吃外部 TTS 音檔、會自行重配聲線，與鎖定聲線架構衝突）；H3 原生對白降短句備援。吞吐約每成品秒 7 分鐘，對白鏡夜間批次。
   - 草稿層：pi-H3 FL2VA（DWD adapter）作草稿挑片與首尾幀銜接——**SM-H3-PI PASS（用途限定）已轉正**，預設 4-step（實測約 3.6–3.7 倍加速）；草稿有漸亮漂移、光線判讀以全步數版為準；不進對白線。
   - previs：白膜 L3 路線工具化為 blockout（agent CLI 驅動、scene.json 版控），取代手作白膜。**運鏡深度控制鏈（預演→深度→Wan Fun Control）經 SM-CAM-1 判定 FAIL 不轉正**：正片運鏡基線＝固定機位＋首尾幀端點鎖定＋剪輯節奏；重試須 Creator 裁示、一次一變因。
4. **聲音設計修訂**：配樂改整集連續底樂制（單一調性家族、交叉淡化、禁逐段換曲）；Lyria 產歌改「整集底樂＋主題碎片」。
5. **證據層修訂**：事實卡改劇情內螢幕＋真實新聞畫面（來源逐條登記、短摘界線）。
6. **QC 體系修訂**：新增 QC-S（場面連貫）於 QC-1 與 QC-D 之間；AI Studio 預審升級為含電影語法檢查；QC-S FAIL 必修。
7. **開拍前置（已結案）**：六支冒煙全數結案（SM-BLOCK-1／SM-LIP-1 PASS 附條件、SM-CARD-1 PASS 附註記、SM-SCENE-1 PASS 附 Warn、SM-H3-PI PASS 用途限定、SM-CAM-1 FAIL 處置為運鏡鏈不轉正），開拍前置解除；EP-01 重製仍須過 Gate A3 與 QC-D。彙總見 SMOKE_V3_REPORT.md；預算上限見 WORKFLOW_V3 第七章（六支實耗：Flow 30 點＋1 支短片、Colab 約 4.95 CU）。
8. **EP-01 處置**：v1 封存為學習件；第一集以新骨架（醒來已在現代＋閃回）＋v3 重製，兼 v3 試點；試點過 QC-D 後 v3 為常規。（劇本面後續：M1 四集 EP00–EP03 已於 2026-12-01 LOCKED，為重製內容來源。）
9. 未變更：雙幣原則與零支出原則、混合路由大架構、事實分層、ADR-002 節奏、Creator 硬閘四項。
10. **閘道工程教訓（2026-12-01 冒煙實證，新增）**：①自建 profile 的 custom_nodes 必須宣告於 workflow 條目級，profile 頂層宣告不被 plan 收集（SM-CAM-1 aux 與 SM-H3-PI piFlow 兩度同因失敗）；②動態必填欄位（如 BlockSparseAttention 於 sol-attn 時的 `selection.tau`）不見於 object_info 基礎 spec，組裝 API 圖不得僅依 spec 過濾輸入；③閘道 job 層會吞 ComfyUI 驗證錯誤，history 訊息為空時以 gate.db（jobs.error_message）為真因來源；runner 輪詢以 gate DB job 狀態或 comfy_prompt_id 為準。
