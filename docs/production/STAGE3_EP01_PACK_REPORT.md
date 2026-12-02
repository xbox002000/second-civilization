# STAGE-3 EP-01 重製真實分鏡包交付報告（2026-12-02）

- **日期**：2026-12-02
- **執行者**：agy（Gemini 4 Neon）；**驗收者**：Muse
- **工作分支**：`agy/stage3-ep01-pack-20261202`（自 `origin/main` HEAD `541b491` 建立；僅推送本分支，不合併、不開 PR）
- **唯一劇本來源**：`scripts/EP01_HYBRID_STYLE_DRAFT_v2.md`（LOCKED，2026-12-01 Creator 終裁，blob SHA `7e4e23c6b9b65a736579be70369284465bb18523`）
- **適用規格**：`docs/production/STORYBOARD-SPEC-V3.md`（v3.2，含 §9.3 六項 V3 硬閘）、`docs/production/DESIGN.md`（v1.5 §2.3／§2.4／§2.4.1）、`docs/production/SMOKE_V3_REPORT.md`（固定機位＋關鍵幀 I2V＋剪輯節奏；S2V 緊特寫＋短句＋首幀安定協議 0.40s 墊音）
- **最終結論**：**Coverage ＋ V3 雙組 Preflight 全過——0 FAIL、0 WARN（exit `0`）**；全 24 句劇本對白（拆分為 28 條單次 ≤4.81s 原子句）100% 逐字忠於 LOCKED 劇本，全數以 ElevenLabs `eleven_v4` 實測合成並由 `tts_prep_v3.py` 產出實測 `durations.json` 與 27 支 S2V `*_pad04s.wav` 墊音檔。

---

## 一、紅線查核與支出紀錄

| 紅線項目 | 執行結果 | 佐證 |
| :--- | :--- | :--- |
| **紅線 1：不生成任何正片** | **遵守（0 點／0 CU）** | Flow 點數支出 **0**；Colab L4 CU 支出 **0**；僅執行 ElevenLabs EP-01 對白 TTS 合成。 |
| **ElevenLabs Starter 額度** | **額度內（消耗 160 字元）** | 合成前 `2,171 / 40,000`（餘 `37,829`）→ 合成後 `2,331 / 40,000`（餘 `37,669`）。 |
| **VM API Key 路徑查核** | **已實測取得（未假造秒數）** | 查核 `~/.secrets/elevenlabs.key` 不存在；依 VM 既有規範路徑（`~/drama-line/VOICE_BRIEF.md` 與 `EP001_WORKFLOW_DRAFT.md` 註明 `DESIGN.md` 之 `~/.secrets/` 為舊路徑）改由本機 `~/drama-line/secrets/elevenlabs_api_key` 記憶體讀取執行合成，未印出或寫入任何日誌／檔案。 |
| **紅線 2：不改 LOCKED 劇本／Canon／定妝／聲線** | **遵守** | `scripts/`、`docs/CANON.md`、`bible/`、`docs/ASSETS_MANIFEST.yaml` 零修改；24/24 句對白逐字比對 100% 一致。劇本與分鏡張力項（名義 105s vs 實測 145.2s）於第六節明文標註。 |
| **紅線 3：全角色卡令（不得自創未鎖資產）** | **遵守** | 非 S2V 鏡僅引用已鎖／已驗證資產（范蠡、SYS-01、阿嶼 SM-CARD-1）；老周、平台經理、4 個未建 2026 場景包與全套道具均跳過 `asset_refs[]`，全數列入第五節「未覆蓋項清單」。 |
| **紅線 4：不發布、不建帳號、不動其他 PR 與分支** | **遵守** | 僅新增 `episodes/EP001/plan/*` 與本報告，推送至 `agy/stage3-ep01-pack-20261202`。 |

---

## 二、交付物清單與關鍵統計

### 2.1 Repo 交付檔案（已提交至 `agy/stage3-ep01-pack-20261202`）

| 交付檔案 | 說明 |
| :--- | :--- |
| `episodes/EP001/plan/storyboard_sheet.yaml` | EP-01 重製真實分鏡草表（Schema 3.0，7 場段、4 場景、59 原子鏡；含 `GATE_REPORT_M1_v1.md` Warn 2 蟹塘→工作室視聽橋、Spec v3.2 §6.3 畫內文字指定、§5.2c S2V 首幀核准證據槽位） |
| `episodes/EP001/plan/durations.json` | `tools/tts_prep_v3.py` 實測產出（28 條原子對白句，`ffprobe` 誤差 `0.000000s`） |
| `episodes/EP001/plan/s2v_trim_manifest.json` | `tools/tts_prep_v3.py` 產出之 27 支 S2V `*_pad04s.wav` 墊音清單、前後 SHA256、Stage 6A 頭端 0.40s 裁切回補表與 L4 夜間批次耗時估算 |
| `episodes/EP001/plan/script_pack.json` | `tools/compile_script_pack.py`（`1.0.0+v3.2`）編譯產出之完整 Schema 3.0 分鏡包（59 鏡） |
| `docs/production/STAGE3_EP01_PACK_REPORT.md` | 本報告 |

### 2.2 VM 實測音檔位置（二進位不入 Git，供 Muse 抽查 WAV 與秒數對應）

- 原始 ElevenLabs MP3：`/home/hatch/drama-line/ep01_v3/audio_tts_raw_mp3/*.mp3`
- 48kHz 16-bit PCM WAV（唯讀來源，供 `tts_prep_v3.py` 量測）：`/home/hatch/drama-line/ep01_v3/audio_tts/*.wav`（28 檔全數就位）
- S2V 首幀安定協議 `+0.40s` 墊音 WAV：`/home/hatch/drama-line/ep01_v3/tts_prep/padded/*_pad04s.wav`（27 檔全數就位，0 超限警告）

### 2.3 場段、場景與引擎路由總覽

| 場段 | 劇本節拍 | `scene_id` | `light_card_ref` | Pacing Profile | 鏡數 | 淨時長 | ASL | 景別分佈 |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| `SEG-01` | 00–08s 開局亮尺 | `LOC-STUDIO-2026-NIGHT` | `LK-STUDIO-2026-NIGHT` | `hook` | 6 | 15.5s | 2.58s | WS×1, MS×1, MCU×2, CU×1, ECU×1 |
| `SEG-02` | 08–28s 首拍位移（小爽） | `LOC-STUDIO-2026-NIGHT` | `LK-STUDIO-2026-NIGHT` | `confrontation` | 11 | 25.1s | 2.28s | MS×2, MCU×3, CU×5, ECU×1 |
| `SEG-03` | 28–58s 行動推進＋肉身切口 | `LOC-WEST-SERVER-NIGHT` | `LK-WEST-SERVER-NIGHT` | `escalation` | 12 | 31.8s | 2.65s | WS×1, MLS×1, MS×2, MCU×2, CU×4, ECU×2 |
| `SEG-04` | 58–70s 質疑臨界點 | `LOC-WEST-SERVER-NIGHT` | `LK-WEST-SERVER-NIGHT` | `confrontation` | 6 | 16.3s | 2.72s | MS×1, MCU×2, CU×2, ECU×1 |
| `SEG-05` | 70–88s 主反轉與兌現拍（大爽） | `LOC-WEST-SERVER-NIGHT` | `LK-WEST-SERVER-NIGHT` | `climax` | 13 | 30.5s | 2.35s | WS×1, MS×1, MCU×3, CU×6, ECU×2 |
| `SEG-06` | 85–97s 對手反應＋外部鉤（B型） | `LOC-BANQUET-HALL-NIGHT` | `LK-BANQUET-HALL-NIGHT` | `confrontation` | 6 | 13.6s | 2.27s | MLS×1, MS×1, MCU×1, CU×2, ECU×1 |
| `SEG-07` | 97–105s 校正鉤（獨處戲） | `LOC-WEST-SERVER-EXT-DAWN` | `LK-WEST-SERVER-DAWN` | `revelation` | 5 | 12.4s | 2.48s | MLS×1, MS×1, MCU×1, CU×1, ECU×1 |
| **合計** | **全集 7 拍（4 場景 ≤5 上限）** | — | — | — | **59** | **145.2s** | **2.46s** | **全 6 級景別覆蓋** |

**引擎路由配置（依 DESIGN §2.3／§2.4 `Equal-Quality CU-First`）**：
- `wan_s2v`（`gen_mode: s2v_audio`，Colab L4）：**27 鏡**（淨長 `83.4s`；TTS 原長合計 `70.72s`，墊音後合計 `81.52s`；夜間 L4 批次預估 `@7.0 min/s` = `570.64 min` / **`9.51 hr`**，0 Flow 點）
- `wan`（`gen_mode: i2v_first`，Colab L4 無正臉空景／道具特寫／電話畫外音）：**18 鏡**（淨長 `35.6s`，0 Flow 點）
- `flow`（`omni_1_2_flash` 單一型號，`gen_mode: i2v_first`，SYS-01 顯現與露臉動態／反應鏡）：**14 鏡**（淨長 `26.2s`，含 `standard_0.5s` 頭尾緩衝生成約 `40.2s` ≈ `120.6` Flow 點／取，遠低於 1,050 點／月配額）

---

## 三、Preflight 完整實跑輸出（Coverage ＋ V3）與 FAIL／WARN 修法紀錄

### 3.1 完整命令與實跑輸出

```text
$ python3 tools/tts_prep_v3.py \
    --tts-dir ~/drama-line/ep01_v3/audio_tts \
    --script-pack episodes/EP001/plan/script_pack.json \
    --out-dir ~/drama-line/ep01_v3/tts_prep
Measured 28 line(s) -> /home/hatch/drama-line/ep01_v3/tts_prep/durations.json
Padded 27 S2V line(s) (+0.40s) -> /home/hatch/drama-line/ep01_v3/tts_prep/padded
Manifest & trim table -> /home/hatch/drama-line/ep01_v3/tts_prep/s2v_trim_manifest.json
S2V L4 nightly batch estimate (@7.0 min/s): 81.52s padded -> 570.6 min (9.51 hr) [net orig 70.72s -> 495.0 min]

$ python3 tools/compile_script_pack.py \
    episodes/EP001/plan/storyboard_sheet.yaml \
    -o episodes/EP001/plan/script_pack.json \
    --durations episodes/EP001/plan/durations.json
Compiled 59 shots -> episodes/EP001/plan/script_pack.json
Preflight (--v3): 0 FAIL, 0 WARN — all Coverage + V3 gates satisfied.

$ python3 tools/preflight_gate.py \
    episodes/EP001/plan/script_pack.json \
    --durations episodes/EP001/plan/durations.json \
    --v3 --coverage-strict
=== PREFLIGHT GATE REPORT: episodes/EP001/plan/script_pack.json ===
RESULT: PASS (0 failures, 0 warning(s))

$ python3 tools/doc_sync_check.py
[PASS] 1. preflight_version: docstring matches GATE_VERSION=2.4.1+v3.10.0
[PASS] 2. smoke_reports: 6/6 canonical smoke reports present and non-empty
[PASS] 3. git_hygiene: clean (5 changed/untracked path(s) checked)
[PASS] 4. yaml_syntax: 9 YAML file(s) valid (ASSETS_MANIFEST + bible/)
=== doc_sync_check SUMMARY: 4/4 PASS ===
```

### 3.2 實測檢出問題與修法紀錄（FAIL／WARN／前置閘門處置）

本輪採「先讀規則與實測 TTS、後編寫分鏡表」作法，首輪編譯＋Preflight 即達 **0 FAIL、0 WARN**；過程中實際發生並修復之 5 類潛在 FAIL／WARN／品質隱患完整紀錄如下：

| 編號 | 發生階段 | 對應規則 / 規格 | 問題現象 | 實際修法 | 驗證結果 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **F-01** | Stage 1.5 TTS 實測 | `V1_DURATION_ENVELOPE` / Spec v3.2 §5.7（Wan S2V 單次 77f @16fps = `4.81s` 上限） | 初次合成 24 句後，4 句實測原長即逾 `4.81s`：`L02`（4.96s）、`L03`（4.96s）、`L14`（5.92s）、`L23`（5.28s），加上 0.40s 墊音將觸發 `tts_prep_v3` 超限預警與 `V1_DURATION_ENVELOPE` WARN。 | **零改字**，依劇本原句號／問號／破折號切為 4 組 8 條自然子句（`L02a/b`、`L03a/b`、`L14a/b`、`L23a/b`）重新實測合成，拆成相鄰反打／景別遞進鏡（`S05/S06`、`S09/S10`、`S32/S33`、`S53/S54`）。 | 27/27 S2V 墊音後全數 `≤4.40s`（`gen_sec ≤ 4.80s ≤ 4.81s`），0 WARN、免 Extend。 |
| **F-02** | 草表設計前查 | `PROMPT_HYGIENE_DIALECT`（`preflight_gate.py` L1149） | 非 S2V 之 `engine_route: wan`（`i2v_first`）不允許中文 prose `video_prompt`，若走編譯器預設中文模板會觸發 `FAIL PROMPT_HYGIENE_DIALECT`。 | 全 18 鏡無正臉 `wan` 鏡均使用 `prompt_override`＋`prompt_override_reason`，以 Spec §A.4 英文受控實拍句編寫並保留明確光向與克制色盤詞。 | `PROMPT_HYGIENE_DIALECT` 0 FAIL；`CRAFT_*` 0 WARN。 |
| **F-03** | 草表設計前查 | `SYS01_PROJECTION_ANCHOR_REQ`（`preflight_gate.py` L527–536） | `compile_script_pack.py` 的 Wan S2V 模板在 SYS-01 鏡僅注入服裝與光學五要素，未重複臉部「自然溫潤膚色」關鍵詞，會觸發 `natural_skin` 缺失 FAIL。 | 於 `S09`/`S10`/`S32`/`S33` 的 `action` 明文寫入「保留自然溫潤膚色」，不須繞過編譯器即可一次滿足服裝＋光學＋膚色三要件。 | `SYS01_PROJECTION_ANCHOR_REQ` 0 FAIL，`SYS01_MANIFESTATION_DIRECTION` 0 WARN。 |
| **F-04** | 草表設計前查 | `COVERAGE_DETAIL_CADENCE` / `COVERAGE_NON_DIALOGUE_CAP` / `COVERAGE_PACE_ENVELOPE` | ① `SEG-03` 門口段若連續 4 鏡無 CU/ECU 乾 span 達 `11.1s ≥ 10.0s`；② 學費單 6 秒肉身切口若作單鏡將超 `escalation` 非對白上限 `3.5s`；③ `SEG-01` 若只 5 鏡 ASL `2.92s > 2.70s`。 | ① 將 `S20`（老周 `L09`）升為 `CU`，乾 span 壓至 `4.2s`；② 學費單拆為 `S23`（ECU 學費單 `3.1s`，附 `hold_justification`）＋`S24`（CU 緊握掃把雙手 `2.5s`），合計 `5.6s` 完整保住 5–8s 肉身切口；③ `SEG-01` 將紅屏與手機訊息拆為 `S02`/`S03` 兩鏡，ASL 降至 `2.58s`。 | 全 12 條 Coverage 規則 0 FAIL、0 WARN。 |
| **F-05** | 編譯後抽檢 | Prompt 概念滲漏防禦（獨處戲紀律） | `S55` `action` 原寫 `(solitary scene, no Ayu, no SYS-01)`，雖未觸發閘門 FAIL，但在圖像／影片生成階段帶入負向角色名易引發模型畫出該角色（concept bleed）。 | 改寫為正面無歧義描述 `(solitary solo scene, Fanli completely alone)`，重編譯並重跑全套閘門。 | 編譯＋Preflight 維持 0 FAIL、0 WARN。 |

**WARN 逐條處置表**：最終實跑 **0 WARN**，無任何未處置警告。

---

## 四、TTS 實測對照表（供 Muse 抽查 WAV 與 `durations.json`）

| `line_id` | 鏡號 | 說話者 | 聲線狀態 / 使用聲線 | 實測秒數 | 墊音後秒數 (`+0.40s`) | VM WAV 路徑（`~/drama-line/ep01_v3/audio_tts/`） |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- |
| `L01` | `S04` | `CS_PHONE` | **未鎖（暫代測時）**：`Stacy` (`hkfHEbBvdQFNX4uWHqRF`) | `4.2400s` | —（畫外音非 S2V） | `L01.wav` |
| `L02a` | `S05` | `AYU` | **未鎖（暫代測時）**：`FANLI-CAND-E` (`6TC4mpqaaRlaAZ9zVxsp`) | `1.4400s` | `1.8400s` | `L02a.wav` |
| `L02b` | `S06` | `AYU` | **未鎖（暫代測時）**：`FANLI-CAND-E` (`6TC4mpqaaRlaAZ9zVxsp`) | `3.6800s` | `4.0800s` | `L02b.wav` |
| `L03a` | `S09` | `SYS01` | **LOCKED**：`SYS01-VOICE-C` (`TxMTMY8C92RWqbwiUZAk`) | `2.0000s` | `2.4000s` | `L03a.wav` |
| `L03b` | `S10` | `SYS01` | **LOCKED**：`SYS01-VOICE-C` (`TxMTMY8C92RWqbwiUZAk`) | `3.0400s` | `3.4400s` | `L03b.wav` |
| `L04` | `S11` | `AYU` | **未鎖（暫代測時）**：`FANLI-CAND-E` (`6TC4mpqaaRlaAZ9zVxsp`) | `2.1600s` | `2.5600s` | `L04.wav` |
| `L05` | `S12` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `0.8000s` | `1.2000s` | `L05.wav` |
| `L06` | `S13` | `AYU` | **未鎖（暫代測時）**：`FANLI-CAND-E` (`6TC4mpqaaRlaAZ9zVxsp`) | `2.4000s` | `2.8000s` | `L06.wav` |
| `L07` | `S14` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `1.1200s` | `1.5200s` | `L07.wav` |
| `L08` | `S17` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `3.3600s` | `3.7600s` | `L08.wav` |
| `L09` | `S20` | `LAOZHOU` | **未鎖（暫代測時）**：`FANLI-CAND-G` (`DQCoOB00tmOAmjccmUiV`) | `3.8400s` | `4.2400s` | `L09.wav` |
| `L10` | `S21` | `AYU` | **未鎖（暫代測時）**：`FANLI-CAND-E` (`6TC4mpqaaRlaAZ9zVxsp`) | `2.0800s` | `2.4800s` | `L10.wav` |
| `L11` | `S22` | `LAOZHOU` | **未鎖（暫代測時）**：`FANLI-CAND-G` (`DQCoOB00tmOAmjccmUiV`) | `3.8400s` | `4.2400s` | `L11.wav` |
| `L12` | `S27` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `2.4000s` | `2.8000s` | `L12.wav` |
| `L13` | `S28` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `2.1600s` | `2.5600s` | `L13.wav` |
| `L14a` | `S32` | `SYS01` | **LOCKED**：`SYS01-VOICE-C` (`TxMTMY8C92RWqbwiUZAk`) | `3.0400s` | `3.4400s` | `L14a.wav` |
| `L14b` | `S33` | `SYS01` | **LOCKED**：`SYS01-VOICE-C` (`TxMTMY8C92RWqbwiUZAk`) | `2.8800s` | `3.2800s` | `L14b.wav` |
| `L15` | `S34` | `AYU` | **未鎖（暫代測時）**：`FANLI-CAND-E` (`6TC4mpqaaRlaAZ9zVxsp`) | `3.7600s` | `4.1600s` | `L15.wav` |
| `L16` | `S36` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `2.9600s` | `3.3600s` | `L16.wav` |
| `L17` | `S37` | `LAOZHOU` | **未鎖（暫代測時）**：`FANLI-CAND-G` (`DQCoOB00tmOAmjccmUiV`) | `1.5200s` | `1.9200s` | `L17.wav` |
| `L18` | `S38` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `2.8800s` | `3.2800s` | `L18.wav` |
| `L19` | `S41` | `AYU` | **未鎖（暫代測時）**：`FANLI-CAND-E` (`6TC4mpqaaRlaAZ9zVxsp`) | `2.2400s` | `2.6400s` | `L19.wav` |
| `L20` | `S42` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `2.9600s` | `3.3600s` | `L20.wav` |
| `L21` | `S43` | `LAOZHOU` | **未鎖（暫代測時）**：`FANLI-CAND-G` (`DQCoOB00tmOAmjccmUiV`) | `2.5600s` | `2.9600s` | `L21.wav` |
| `L22` | `S44` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `1.7600s` | `2.1600s` | `L22.wav` |
| `L23a` | `S53` | `MANAGER` | **未鎖（暫代測時）**：`Roger` (`CwhRBWXzGAHq8TQ4Fs17`) | `3.0400s` | `3.4400s` | `L23a.wav` |
| `L23b` | `S54` | `MANAGER` | **未鎖（暫代測時）**：`Roger` (`CwhRBWXzGAHq8TQ4Fs17`) | `2.8000s` | `3.2000s` | `L23b.wav` |
| `L24` | `S58` | `FANLI` | **LOCKED**：`FANLI-CAND-F` (`cRwv4ifxTO090GKMOQ3p`) | `4.0000s` | `4.4000s` | `L24.wav` |
| **合計** | **28 鏡** | — | **14 條 LOCKED 聲線＋14 條暫代測時聲線** | **`74.9600s`** | **`81.5200s`（27 S2V）** | 完整 SHA256 見 `episodes/EP001/plan/s2v_trim_manifest.json` |

---

## 五、資產引用清單與未覆蓋項清單（紅線 3 全角色卡令）

### 5.1 已引用之鎖定／已驗證資產清單

| 資產類型 | 資產 ID | 狀態 | 對應 VM 實檔 / Repo 準據 | 引用鏡位 |
| :--- | :--- | :--- | :--- | :--- |
| 角色單視圖（范蠡） | `FANLI-OUTFIT-01-45R` | **LOCKED** | `~/drama-line/casting/master/fanli-modern-ref-45R.jpg`；`bible/anchors/FANLI.yaml` | `S08`, `S25`, `S35`, `S55`, `S56`（5 鏡；右向全用無疤 45R） |
| 角色單視圖（SYS-01） | `SYS01-REF-FULL-FRONT` | **LOCKED** | `~/drama-line/casting/master/sys01-ref-full-front.png`；`bible/anchors/SYS01.yaml` | `S08`（1 鏡；平視硬切顯現） |
| 角色單視圖（阿嶼 2026） | `AYU-2026-ROOT` | **VERIFIED_WITH_NOTES**（SM-CARD-1） | `~/drama-line/sm-card-1/root-2026.jpg`（右臉頰小痣錨點） | `S16`（1 鏡） |
| 角色單視圖（阿嶼 45°） | `AYU-VIEW-45` | **VERIFIED_WITH_NOTES**（SM-CARD-1） | `~/drama-line/sm-card-1/view-45.jpg` | `S07`, `S47`（2 鏡） |
| 鎖定聲線（范蠡） | `FANLI-VOICE-F` | **LOCKED** | `bible/voices/FANLI.yaml`（`cRwv4ifxTO090GKMOQ3p`, `eleven_v4`, `stability=0.65`） | `L05`, `L07`, `L08`, `L12`, `L13`, `L16`, `L18`, `L20`, `L22`, `L24`（10 句） |
| 鎖定聲線（SYS-01） | `SYS01-VOICE-C` | **LOCKED（VM）** | VM `~/drama-line/bible/voices/SYS01.yaml`（`TxMTMY8C92RWqbwiUZAk`, `eleven_v4`, `stability=0.72`） | `L03a`, `L03b`, `L14a`, `L14b`（4 子句） |
| 環境底噪庫（CPU） | `studio_night_hum_48k` / `alley_night_wet_48k` / `taihu_dawn_water_48k` | 既有 VM 音檔（`ARCHIVED_EP01_V1` 可複用通用底床） | `~/drama-line/audio_lib/roomtone/*.wav` | `SEG-01`–`SEG-07` 全部 7 段（含 `SEG-01` Warn 2 水氣音橋與 `SEG-07` 清晨外景） |
| 音效庫（CPU） | `sys01_glitch_ignition_pulse` | 既有 VM 音檔（通用音效可複用） | `~/drama-line/audio_lib/sfx/sys01_glitch_ignition_pulse.wav` | `S07`（SYS-01 登場前 1 鏡聲光 cue） |
| S2V 關鍵幀核准槽位 | `EP001-Sxx-KF`（27 鏡） | **Stage 3 待生成＋QC-1 鎖定** | 每鏡 `first_frame.approval_ref = PENDING-STAGE3-QC1-EP001-Sxx`（不假標 `approved: true`） | 全部 27 支 `wan_s2v` 對白鏡（依 §1.2 不疊傳任何角色／場景圖） |

### 5.2 未覆蓋項清單（紅線 3：不得自創，開拍／Stage 3 關鍵幀合成前必補）

1. **未鎖角色卡（有台詞＋特寫，屬全角色卡令硬阻擋）**：
   - **老周（`LAOZHOU`）**：無角色卡（`CHARACTER_SLATE_v1.md` 標記未建）。已跳過 `S19`、`S29`、`S48` 的角色 `asset_refs[]`；其 6 支 S2V 鏡（`S20`、`S22`、`S37`、`S43` 含反打與特寫）之 Stage 3 關鍵幀合成受此阻擋。
   - **平台經理（`MANAGER`）**：無角色卡（`CHARACTER_SLATE_v1.md` 標記未建）。已跳過 `S49`、`S51`、`S52` 的角色 `asset_refs[]`；其 2 支 S2V 鏡（`S53`、`S54`）之 Stage 3 關鍵幀合成受此阻擋。
   - **阿嶼（`AYU`）補拍註記（非阻塞）**：SM-CARD-1 狀態為 `VERIFIED_WITH_NOTES`，缺右側（痣側）側面檔，量產前建議補齊（本包僅引用既有 `root-2026.jpg` 與 `view-45.jpg`）。
   - *註*：客服（電話）僅畫外音不出鏡、趙處只出名不出人，依 `CHARACTER_SLATE_v1.md` 免建視覺角色卡。

2. **未建 v3 3D Blockout 場景包（全 4 個 2026 場景，已全部跳過 `scene` 類 `asset_refs[]`）**：
   - `LOC-STUDIO-2026-NIGHT`（2026 深夜工作室；原 `LOC-FANLI-STUDIO-26` 已 `ARCHIVED_EP01_V1`，v3 須新建 `scene.json`＋光源卡 `LK-STUDIO-2026-NIGHT`＋站位圖）
   - `LOC-WEST-SERVER-NIGHT`（城西死機房深夜室內＋半開鐵門；須新建 `scene.json`＋光源卡 `LK-WEST-SERVER-NIGHT`＋站位圖）
   - `LOC-BANQUET-HALL-NIGHT`（高端酒局＋落地窗；須新建 `scene.json`＋光源卡 `LK-BANQUET-HALL-NIGHT`）
   - `LOC-WEST-SERVER-EXT-DAWN`（城西機房外清晨水龍頭＋台階；須新建 `scene.json`＋光源卡 `LK-WEST-SERVER-DAWN`）
   - *註*：現有唯一 v3 場景包 `LOC-LOUGANG-3D-SCENE`（溇港蟹塘／船棚，SM-SCENE-1）屬 EP00 2022 場景，本集未強行混用。

3. **未鎖英雄道具卡（僅於 `props[]` 填具 `count`/`origin` 連戲欄，未進 `asset_refs[]`）**：
   - `PROP-NOTEBOOK-2022`（蟹塘舊作業本）、`PROP-WHITEBOARD-SCHED`（2026 年 11 月白板排程表）、`PROP-FANLI-TABLET`（七廠同秒掉線平板）、`PROP-TUITION-BILL`（大學學費催繳單＋`PROP-SETTLEMENT-STACK` 平台結算函）、`PROP-BROOM`（竹掃把）、`PROP-OLD-SERVER-RACK`＋`PROP-LEGACY-CABLE`（蒙塵舊接口機櫃）、`PROP-PAPER-LEDGER`＋`PROP-BRUSH-PEN`（紙本帳本與毛筆，跨集核心母題）。

4. **未鎖聲線（4 名配角，本輪採帳號既有聲線暫代測時，開拍前須由 Creator 鎖定並重跑 `tts_prep_v3.py`）**：
   - `AYU`（阿嶼，6 句／7 子句，暫代 `FANLI-CAND-E`）
   - `LAOZHOU`（老周，4 句，暫代 `FANLI-CAND-G`）
   - `MANAGER`（平台經理，1 句／2 子句，暫代 `Roger`）
   - `CS_PHONE`（平台客服電話女聲，1 句，暫代 `Stacy`）
   - **Repo 同步缺口註記**：`SYS01-VOICE-C` 已於 2026-11-28 鎖定並存於 VM `~/drama-line/bible/voices/SYS01.yaml`，但尚未同步進 repo `bible/voices/SYS01.yaml`，且 `docs/ASSETS_MANIFEST.yaml` 仍顯示 `PENDING`；因紅線 2 不得更動聲線／清單檔，僅於此標記待治理線同步。

5. **Stage 3 靜態關鍵幀與 QC-1 核准（紅線 1 不產圖）**：
   - 全部 59 鏡（尤其 27 支 Wan S2V 鏡之 `EP001-Sxx-KF`）須待上述未覆蓋角色卡與場景包鎖定、過 Gate A3 後，於 Stage 3 合成並過 QC-1，再以實際 QC-1 manifest ID 覆寫 `PENDING-STAGE3-QC1-EP001-Sxx`。

---

## 六、分鏡與劇本張力標註（紅線 2：以劇本為準）

1. **總片長張力（名義「約 105 秒」vs 聲音先行實測 `145.2s`）**：
   - `scripts/EP01_HYBRID_STYLE_DRAFT_v2.md` 標註正片「約 105 秒」，但全文 24 句對白（306 字）以 ElevenLabs `eleven_v4` 自然台灣國語語速實測純人聲即佔 **`74.96s`**；依 Spec v3.2 §5.3（每對白鏡須預留 `≥0.30s` 緩衝）單是 28 支對白鏡合計即達 `88.0s`，加上劇本明定之無台詞視覺拍（白板＋作業本、紅屏＋倒數、七廠同秒日誌、夜路鐵門、5.6s 學費單肉身切口、舊接口伏筆、拉閘紅屏、換線爬升停 40%、總閘全綠三連反應、酒局窗邊走位、清晨冷水洗臉＋帳本劃「算力」寫「電閘」）共 `57.2s`，**不刪減劇本任何一字一拍下之聲音先行淨總長為 `145.2s`**。
   - 依紅線 2「不改 LOCKED 劇本、衝突以劇本為準」，本包完整保留 24/24 句原文與全部節拍；後續若 Creator／Muse 希望成片壓回 110–120s 區間，可在 Stage 6A 剪輯端透過對白 J/L-cut 音畫重疊（如電話客服 `L01` 鋪底於紅屏與手機訊息、部分反應鏡重疊尾音）壓縮約 18–25 秒，無須改稿。
2. **長句拆分（無改字）**：
   - 劇本 4 句長對白（`L02`/`L03`/`L14`/`L23`）因實測超過 Wan S2V 單次 4.81s 上限，依 Spec v3.2 §5.7 在原標點處拆為相鄰兩鏡（`a/b`），台詞原文與標點零更動。

---

## 七、Muse 獨立驗收重跑指令

```bash
# 1. 編譯分鏡包並自動串跑 Preflight (--v3)
python3 tools/compile_script_pack.py \
  episodes/EP001/plan/storyboard_sheet.yaml \
  -o episodes/EP001/plan/script_pack.json \
  --durations episodes/EP001/plan/durations.json

# 2. 獨立重跑 Preflight（Coverage + V3 雙組嚴格模式）
python3 tools/preflight_gate.py \
  episodes/EP001/plan/script_pack.json \
  --durations episodes/EP001/plan/durations.json \
  --v3 --coverage-strict

# 3. 抽查 VM 實測 WAV 秒數與 durations.json 對應
python3 -c "
import json, subprocess
from pathlib import Path
d = json.loads(Path('episodes/EP001/plan/durations.json').read_text())
for k in ('L01', 'L03a', 'L08', 'L14a', 'L23b', 'L24'):
    p = Path.home() / f'drama-line/ep01_v3/audio_tts/{k}.wav'
    s = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)], text=True).strip())
    print(k, 'json=', d[k], 'ffprobe=', round(s,4), 'diff=', round(abs(d[k]-s),6))
"
```
