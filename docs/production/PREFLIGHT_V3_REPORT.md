# Preflight Gate v3 增修報告（STORYBOARD-SPEC-V3 v3.2 §9.3）

- 日期：2026-12-01；執行：Muse（用戶同日授權「preflight 可並行先做」）
- 對象：`tools/preflight_gate.py`（repo main 版 SHA 4d1c3d48 為基準，3,372 行 → 增修後 3,906 行，含 §9.3 六項檢查、自測案例與版本標記）
- 程式版本：`GATE_VERSION = "2.4.1+v3.9.8"`（程式 docstring、自測橫幅與本報告三處一致）
- 測試證據：`docs/production/PREFLIGHT_V3_SELFTEST.log`（2026-12-01 實跑全錄，103/103 OK、exit 0）
- 工作副本：`~/workspace/ep001-script/preflight/preflight_gate.py`（尚未入庫；入庫隨 Gate A3 證據包一併推送）

## 增修內容（六項，皆為硬閘 FAIL）

啟用條件：pack 宣告 `schema_version >= 3.0`，或 CLI 加 `--v3`。2.x pack 行為完全不變（新參數皆有預設值、檢查區塊受版本閘控）。

1. **V3_DIALOGUE_DURATION**（§5.3 對白長度閘）：CLI 新增 `--durations durations.json`（line_id→實測秒數，支援扁平或 per-shot 巢狀）。逐句驗：單句實測 ≤ 該鏡 target_net_sec − 0.3s；全鏡台詞＋pause_after 總和亦須 ≤ 預算；缺實測值＝無法驗證＝FAIL。實測時長為強制要求：完全未提供 durations（未帶 `--durations`）、或鏡位宣告 `voice_mode="tts"` 卻無 dialogue entries 可量測，皆 FAIL（2026-12-01 治理審查補遺修正，見下節）。
2. **V3_SILENCE_MARKER**（§5.4 無對白鏡靜音標記）：無對白鏡須有 `silence_marker: true`，或提示詞含閉口語（中英詞表＋`lips/mouth … closed` 正則，容「lips remain completely closed」等自然寫法）。
3. **V3_PROP_FIELDS**（§6.2 道具欄位）：每鏡必須宣告 `props`（可為空清單）；每項須有數字 `count` 與非空 `origin`。
4. **V3_SCENE_LIGHT_CONSISTENCY**（§2.4 場景/光源）：每鏡須能解析 scene_id 與 light_card_ref（鏡位欄位優先、segment 為 fallback；兩者衝突＝FAIL）；同一 scene_id 全集只能有一張 light card。
5. **V3_DIALOGUE_SHOT_TYPE**（§4.2 對白鏡型）：對白鏡須宣告 `dialogue_shot_type ∈ {single, ots, group_frontal}`；group_frontal 須附**可追溯簽核紀錄** `director_waiver = {signed_by, date, staging_ref|note}`——2026-12-01 用戶審查要求強化：裸布林旗標不算簽核（T66 驗證拒收）、缺任一追溯欄位＝FAIL、完整紀錄才通過（T66b）。
6. **V3_VIDEO_REF_FPS**（§9.3 補遺，2026-12-01 用戶核准併入）：鏡位宣告的 `video_refs`（預演／控制／遮罩／參考影片）每項 `{kind, fps, frames}` 須死鎖 **fps = 24.0** 且**幀數合 17k+5 網格**；未宣告 fps／幀數＝FAIL（不可驗證即不通過）。依據：帧率錯配會毀 H3 原生音訊音高（12fps 入→+100%、60fps 入→−60%，外部實測，H3 觀察清單 §8）。

## 自測證據

- **內建 selftest 全過：103/103 OK**（原 64 例零回歸＋新增 T60–T96 共 39 例：v3 基準無 V3 FAIL、靜音標記缺失、道具 origin 缺失、props 欄位缺失、光卡不一致、鏡型缺失、group_frontal 無簽核／裸旗標拒收／完整簽核紀錄通過、時長超限、時長未測、影片參考合規／fps 錯配／幀數離網格／fps 未宣告、未提供 durations 繞過封堵、tts 無對白條目繞過封堵、無效秒數（0／負數／NaN／±∞）與負 pause 封堵、target_net_sec 非有限／零／負數封堵、不可轉換 duration 值與 pause 值封堵（回報 FAIL 不崩潰）、型別層畸形輸入封堵（超大整數 OverflowError／布林冒充數字／pause 顯式 null／非 dict 對白條目／fps NaN／frames 非整數））。
- **CLI 實跑（v3 夾具＋durations）**：V3 findings = 0。註：夾具由 2.3 合規包升級，另有 16 項**舊有** v2.4 coverage FAIL（情緒峰值標記、CU 密度、運鏡動機等）——該夾具本非為 coverage 規則而建，與本次增修無關；真實 v3 分鏡包須同時滿足 coverage 與 v3 兩組規則。
- **CLI 實跑（突變夾具）**：移除 S1 的 silence_marker → 正確觸發 `FAIL V3_SILENCE_MARKER S1`。
- **回歸實跑（EP-01 v1 的 2.x pack）**：V3 findings = 0，新檢查對舊包完全休眠（其 12 項 FAIL 為 repo 現行閘門既有規則所致，非本次增修引入；增修對 2.x 路徑僅新增受版本閘控的區塊與有預設值的新參數）。

## 補遺修正（2026-12-01，治理審查 PR #24 阻擋意見）

- **缺口**：原實作以 `durations is not None` 為前提——完全不帶 `--durations` 執行時，V3_DIALOGUE_DURATION 整段跳過，未量測的分鏡包可繞過硬閘；`voice_mode="tts"` 但無 dialogue entries 的鏡同樣無從查核。原 T68 僅覆蓋「有提供但為空」的情況，未覆蓋「完全未提供」。
- **修正**（GATE_VERSION 升 `2.4.1+v3.9.5`）：v3 對白鏡的實測時長改為強制——未提供 durations、任一句未量測、宣告 tts 卻無對白條目，三種情況皆 FAIL；新增自測 T73／T74 鎖定此行為，自測總數 79→81/81。
- **CLI 實證**：同一 v3 夾具包不帶 `--durations` 時正確觸發 `FAIL V3_DIALOGUE_DURATION`；帶量測檔時為 0。
- **複審修正（第二輪，同日）**：治理複審再指出 `_normalize_durations()` 未驗證數值合理性——0／負數／NaN／±∞ 可能被當成合法量測（NaN 更會使超時比較失效）。修正（GATE_VERSION 升 `2.4.1+v3.9.6`）：雙層防禦——正規化層只保留有限且 > 0 的秒數；閘門層對每句量測值再驗一次（有限且 > 0 才算數），同類的 `pause_after_sec` 一併驗證（有限且 ≥ 0）。新增自測 T75–T80（0／負數／NaN／+∞／−∞／負 pause），自測總數 81→**87/87**；CLI 實證 durations.json 內含 0 或 −1 同樣 FAIL。
- **複審修正（第四輪，同日）**：治理複審再查出六個型別層缺口——①超大整數轉 float 的 OverflowError 未被捕捉（崩潰）；②布林值被當成 1 秒（`float(True)`）；③`pause_after_sec: null` 被默認 0（應僅「欄位缺失」才默認）；④非 dict 的 dialogue entry 被靜默略過；⑤`fps: NaN` 因比較恆假而通過；⑥`frames: 124.5` 被 `int()` 截斷成 124 而通過網格。修正（GATE_VERSION 升 `2.4.1+v3.9.8`）：全閘門統一改用單一數值入口 `_as_finite_float()`（拒布林、捕 OverflowError、非有限值回 None），九個取用點（正規化×2、主驗證秒數、coverage 秒數、target、duration、pause、fps、frames）全數改道；pause 改以欄位存在性判定默認；非 dict 對白條目改為明確 FAIL；frames 須整數值才查網格。新增自測 T89–T96，自測總數 95→**103/103**。同輪一併校正本報告行數（3,756→3,906）與各處現況數字；第三輪推送的報告內文曾因產製時序只同步到首段，本輪於推送前逐項 grep 核對全文關鍵字串與程式／紀錄三方一致後才推送。
- **複審修正（第三輪，同日）**：治理複審再指出三處殘留輸入路徑——①`target_net_sec` 未驗非有限值（NaN 使超時比較失效、+∞ 形成無限預算）；②直接以 dict 傳入不可轉換的 duration 值（None／"abc"／list）會讓 `float()` 例外崩潰而非回報 FAIL；③`pause_after_sec` 轉換失敗時默認 0、低估總時長。修正（GATE_VERSION 升 `2.4.1+v3.9.7`）：閘門層驗 target 須有限且 > 0、duration 轉換失敗即 FAIL、pause 僅「欄位缺失」才默認 0（有值但不可轉換即 FAIL）；另在源頭淨化兩處秒數推導（主驗證與 coverage 的 `target_net_sec` 解析、H3 網格助手），非有限值一律降為 0 交由規則判定，確保畸形輸入永遠只產生 FAIL、永不崩潰。新增自測 T81–T88（target NaN／+∞／−∞／0／負數、duration "abc"／None、pause "abc"），自測總數 87→**95/95**；CLI 實證 durations.json 含 "abc" 時正確 FAIL 且無 traceback。第二輪交付時自測紀錄橫幅曾因產製時序停留在舊版字串，本輪已於推送前逐項核對三處版本一致。

## 用戶裁決（2026-12-01）

- **Preflight V3 技術驗證通過、待入庫**；不代表正式開拍條件通過。三者分開看：程式自測通過（103/103）≠ 重製分鏡包通過（真實包未建立；且 coverage FAIL 是階段 3 的阻擋項，不得以「非本次增修造成」為由忽略）≠ 開拍授權（仍須 Gate A3＋Creator 明確確認）。
- 2026-12-01 用戶另核准兩項建議並已執行：①24.0fps 死鎖併入本閘門（上列第 6 項，隨 PR #24 補遺提交）；②SM-CAM-1 重試變因第四案（H3 側線框控制）已寫入分鏡規格 §4.5 補遺——屬登記入規格，實際重跑仍須 Creator 另行裁示並先立 runbook 增修。
- 後續（依用戶啟動鏈）：PR #23 合併 → 本增修＋本報告入庫 → 以真實 EP-01 重製分鏡包產出完整 Preflight 結果（Coverage 與 V3 兩組全過）→ 提交 Gate A3。
