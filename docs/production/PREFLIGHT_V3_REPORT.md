# Preflight Gate v3 增修報告（STORYBOARD-SPEC-V3 v3.2 §9.3）

- 日期：2026-12-01；執行：Muse（用戶同日授權「preflight 可並行先做」）
- 對象：`tools/preflight_gate.py`（repo main 版 SHA 4d1c3d48 為基準，3,372 行 → 增修後 3,692 行，含 §9.3 五項檢查、自測案例與版本標記）
- 程式版本：`GATE_VERSION = "2.4.1+v3.9.3"`（程式 docstring、自測橫幅與本報告三處一致）
- 測試證據：`docs/production/PREFLIGHT_V3_SELFTEST.log`（2026-12-01 實跑全錄，75/75 OK、exit 0）
- 工作副本：`~/workspace/ep001-script/preflight/preflight_gate.py`（尚未入庫；入庫隨 Gate A3 證據包一併推送）

## 增修內容（五項，皆為硬閘 FAIL）

啟用條件：pack 宣告 `schema_version >= 3.0`，或 CLI 加 `--v3`。2.x pack 行為完全不變（新參數皆有預設值、檢查區塊受版本閘控）。

1. **V3_DIALOGUE_DURATION**（§5.3 對白長度閘）：CLI 新增 `--durations durations.json`（line_id→實測秒數，支援扁平或 per-shot 巢狀）。逐句驗：單句實測 ≤ 該鏡 target_net_sec − 0.3s；全鏡台詞＋pause_after 總和亦須 ≤ 預算；缺實測值＝無法驗證＝FAIL。未提供 durations 時本項不啟用。
2. **V3_SILENCE_MARKER**（§5.4 無對白鏡靜音標記）：無對白鏡須有 `silence_marker: true`，或提示詞含閉口語（中英詞表＋`lips/mouth … closed` 正則，容「lips remain completely closed」等自然寫法）。
3. **V3_PROP_FIELDS**（§6.2 道具欄位）：每鏡必須宣告 `props`（可為空清單）；每項須有數字 `count` 與非空 `origin`。
4. **V3_SCENE_LIGHT_CONSISTENCY**（§2.4 場景/光源）：每鏡須能解析 scene_id 與 light_card_ref（鏡位欄位優先、segment 為 fallback；兩者衝突＝FAIL）；同一 scene_id 全集只能有一張 light card。
5. **V3_DIALOGUE_SHOT_TYPE**（§4.2 對白鏡型）：對白鏡須宣告 `dialogue_shot_type ∈ {single, ots, group_frontal}`；group_frontal 須附**可追溯簽核紀錄** `director_waiver = {signed_by, date, staging_ref|note}`——2026-12-01 用戶審查要求強化：裸布林旗標不算簽核（T66 驗證拒收）、缺任一追溯欄位＝FAIL、完整紀錄才通過（T66b）。

## 自測證據

- **內建 selftest 全過：75/75 OK**（原 64 例零回歸＋新增 T60–T68 共 11 例：v3 基準無 V3 FAIL、靜音標記缺失、道具 origin 缺失、props 欄位缺失、光卡不一致、鏡型缺失、group_frontal 無簽核／裸旗標拒收／完整簽核紀錄通過、時長超限、時長未測）。
- **CLI 實跑（v3 夾具＋durations）**：V3 findings = 0。註：夾具由 2.3 合規包升級，另有 16 項**舊有** v2.4 coverage FAIL（情緒峰值標記、CU 密度、運鏡動機等）——該夾具本非為 coverage 規則而建，與本次增修無關；真實 v3 分鏡包須同時滿足 coverage 與 v3 兩組規則。
- **CLI 實跑（突變夾具）**：移除 S1 的 silence_marker → 正確觸發 `FAIL V3_SILENCE_MARKER S1`。
- **回歸實跑（EP-01 v1 的 2.x pack）**：V3 findings = 0，新檢查對舊包完全休眠（其 12 項 FAIL 為 repo 現行閘門既有規則所致，非本次增修引入；增修對 2.x 路徑僅新增受版本閘控的區塊與有預設值的新參數）。

## 用戶裁決（2026-12-01）

- **Preflight V3 技術驗證通過、待入庫**；不代表正式開拍條件通過。三者分開看：程式自測通過（75/75）≠ 重製分鏡包通過（真實包未建立；且 coverage FAIL 是階段 3 的阻擋項，不得以「非本次增修造成」為由忽略）≠ 開拍授權（仍須 Gate A3＋Creator 明確確認）。
- 後續（依用戶啟動鏈）：PR #23 合併 → 本增修＋本報告入庫 → 以真實 EP-01 重製分鏡包產出完整 Preflight 結果（Coverage 與 V3 兩組全過）→ 提交 Gate A3。
