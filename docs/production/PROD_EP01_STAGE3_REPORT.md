# EP-01 階段 3 關鍵幀定版與階段 3.5 預演片收尾交付報告（2026-12-03）

- **日期**：2026-12-03（UTC）
- **執行班別**：`PROD-STAGE3-TAIL2`＋`PROD-STAGE3-FINISHER` 收尾班
- **工作分支**：`agy/prod-ep01-keyframes-20261202`（自 `origin/main` `1e4293e` 建立；僅推送本分支，不直推 `main`、不合併）
- **閘門狀態**：**階段 3 關鍵幀 59/59 定版完成；階段 3.5 預演片（`EP001_animatic.mp4`）已重出；QC-1.5 待 Creator 放行；階段 4 尚未啟動。**

---

## 一、紅線與治理查核

| 紅線項目 | 執行結果 | 佐證 |
| :--- | :--- | :--- |
| **不進階段 4 正式抽卡** | **嚴格遵守（階段 4 未啟動）** | 僅執行階段 3 收尾與階段 3.5 低解析預演片（LTX 384×672 N=1）重出；未啟動任何階段 4 正式正片／S2V／Flow 抽卡。 |
| **QC-1.5 待 Creator 放行** | **等待核准** | `EP001_animatic.mp4` 已完成產出並通過時長與抽幀目視核對，待 Creator 檢視預演片並核發 QC-1.5 放行後始得進入階段 4。 |
| **不改 LOCKED 劇本與 Canon** | **嚴格遵守** | `scripts/`、`docs/CANON.md`、`bible/` 零變更；僅回填 `episodes/EP001/plan/storyboard_sheet.yaml` 之 27 個 `approval_ref` 槽位並重編譯 `script_pack.json`。 |
| **不做新的 QC 判定** | **嚴格遵守** | `PROD-STAGE3-FINISHER` 未重跑 QC 判定，僅依 `keyframes_web/` 現行 59 張定版同步重建 `frames_approved/` 並更新 `qc1_manifest.json` 之 SHA-256。 |
| **不發布** | **嚴格遵守** | 無任何對外發布或帳號動作；僅推至 `agy/prod-ep01-keyframes-20261202`。 |
| **不刪任何舊檔** | **嚴格遵守** | 覆蓋前皆完整備份：`EP001_animatic_v1.mp4`、`EP001_animatic_v1.ass`、`EP001_animatic_v1.manifest.json`、`frames_approved_v1/`、`qc1_manifest_v1.json`、`animatic_clips_v1/`、`animatic_workflows_v1/`、`ltx_animatic_telemetry_v1.json`、`ltx_animatic_progress_v1.json`、`preflight_tail2_v1.log`。 |
| **來源純度（嚴禁舊線幀）** | **100% 符合** | 59/59 張 `frames_approved/S01.png…S59.png` 全數溯源至 `~/drama-line/ep01_v3/keyframes_web/`（Flow 網頁版 NB21 角色卡線），未使用任何 `keyframes_flow/`、`keyframes_raw/` 或灰盒幀。 |

---

## 二、59/59 關鍵幀定版與 `frames_approved` 同步驗證

### 2.1 定版狀態總覽
- **來源目錄**：`/home/hatch/drama-line/ep01_v3/keyframes_web/`（`S01.jpg`–`S59.jpg`，共 **59/59 張定版**）
- **定版輸出目錄**：`/home/hatch/drama-line/ep01_v3/frames_approved/`（`S01.png`–`S59.png`，統一 `768×1344` RGB PNG，沿用 `run_qc1_web.py` 置中裁切＋`LANCZOS` 縮放＋`optimize=True` 轉換邏輯）
- **QC-1 Manifest**：`/home/hatch/drama-line/ep01_v3/qc1_manifest.json`（batch `QC1-EP001-20261203`，`approved_count: 59/59`，`flagged_shots: []`，`missing_pack_shots: []`；已同步更新 59 張 SHA-256，原檔備份為 `qc1_manifest_v1.json`）

### 2.2 像素一致性自驗（32×57 灰階 MAD）
以與 Muse 實測相同之 `32×57` 灰階 `BILINEAR` MAD 方法，逐張比對 `keyframes_web/Sxx.jpg` 與重建後之 `frames_approved/Sxx.png`（完整數據存於 `/home/hatch/drama-line/ep01_v3/frames_sync_mad.json`）：

- **驗收門檻**：全 59 張均須 `MAD < 6.0`
- **同步前狀態**：49 張 `MAD 1.714–4.961`（轉檔噪聲），今日換版 10 張 `MAD 26.032–83.897`（舊版殘留）
- **同步後結果**：**59/59 PASS（0 FAIL）**
  - 最小值：`1.714`（`S43`）
  - 最大值：`5.604`（`S50`）
  - 平均值：`3.064`

### 2.3 今日換版 10 張清單（同步前後 MAD 與預演片重繪紀錄）

| 鏡號 | 場段 | 景別 | 引擎路由 | 目標淨長 | 同步前 MAD | 同步後 MAD | 重繪 LTX 片段 |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| `S04` | `SEG-01` | `MS` | `wan` | `4.6s` | `46.111` | `3.163` | `S04_ltx.mp4` (`5.04s`, 188,585 B) |
| `S05` | `SEG-01` | `MCU` | `wan_s2v` | `2.0s` | `48.929` | `4.459` | `S05_ltx.mp4` (`2.38s`, 131,339 B) |
| `S06` | `SEG-01` | `CU` | `wan_s2v` | `4.1s` | `33.904` | `3.836` | `S06_ltx.mp4` (`4.38s`, 183,099 B) |
| `S08` | `SEG-02` | `MS` | `flow` | `1.8s` | `26.032` | `2.741` | `S08_ltx.mp4` (`2.04s`, 140,430 B) |
| `S16` | `SEG-02` | `CU` | `flow` | `1.5s` | `36.131` | `3.261` | `S16_ltx.mp4` (`1.71s`, 116,729 B) |
| `S17` | `SEG-02` | `CU` | `wan_s2v` | `3.8s` | `44.241` | `2.500` | `S17_ltx.mp4` (`4.04s`, 203,232 B) |
| `S31` | `SEG-04` | `ECU` | `wan` | `1.6s` | `26.575` | `3.831` | `S31_ltx.mp4` (`2.04s`, 112,315 B) |
| `S50` | `SEG-06` | `ECU` | `wan` | `1.6s` | `83.897` | `5.604` | `S50_ltx.mp4` (`2.04s`, 142,753 B) |
| `S55` | `SEG-07` | `MS` | `flow` | `2.2s` | `42.264` | `3.271` | `S55_ltx.mp4` (`2.38s`, 218,820 B) |
| `S56` | `SEG-07` | `MLS` | `flow` | `2.0s` | `32.998` | `2.933` | `S56_ltx.mp4` (`2.38s`, 233,817 B) |

---

## 三、Storyboard 回填與 Preflight 結果

執行 `/home/hatch/drama-line/ep01_v3/scripts/apply_qc1_web_and_preflight.py`（日誌存於 `/home/hatch/drama-line/ep01_v3/preflight_finisher.log`）：

1. **QC-1 Manifest 溯源驗證**：`batch=QC1-EP001-20261203`，`approved=59/59`，`flagged=[]`，100% 源自 `keyframes_web/`。
2. **Storyboard Sheet 回填狀態**：`episodes/EP001/plan/storyboard_sheet.yaml` 原 27 個 `PENDING-STAGE3-QC1-EP001-Sxx` 槽位已全數替換為 `QC1-EP001-20261203-Sxx`，殘留 `PENDING` 槽位數為 **0**。
3. **重編譯（`tools/compile_script_pack.py`）**：
   - `Compiled 59 shots -> episodes/EP001/plan/script_pack.json`
   - `Preflight (--v3): 0 FAIL, 0 WARN — all Coverage + V3 gates satisfied.`
4. **獨立 Preflight 閘門（`tools/preflight_gate.py --v3 --durations episodes/EP001/plan/durations.json`）**：
   - **`RESULT: PASS (0 failures, 0 warning(s))`**

---

## 四、階段 3.5 預演片（`EP001_animatic.mp4`）重渲染與驗證

### 4.1 執行路徑與背景 Runner
- **舊檔備份**：覆蓋前完整備份舊預演片為 `/home/hatch/drama-line/ep01_v3/EP001_animatic_v1.mp4`（`27,601,521 B`），同步備份 `animatic_clips_v1/` 等 v1 產物。
- **獨立背景執行器**：以 `setsid nohup` 啟動 `/home/hatch/drama-line/ep01_v3/scripts/run_finisher_animatic.py`（PID `1223200`，進度檔 `/home/hatch/drama-line/ep01_v3/finisher_animatic_progress.json`、日誌 `/home/hatch/drama-line/ep01_v3/finisher_animatic_runner.log`），主會話僅做啟動與定時輪詢。
- **換版 10 鏡 LTX 重繪**：針對同步更新之 10 鏡（`S04, S05, S06, S08, S16, S17, S31, S50, S55, S56`）於 Colab L4（`ltx-video-2b-v0.9.5.safetensors` + `t5xxl_fp8_e4m3fn.safetensors`，`384×672`，`N=1`，`steps=15`）重出 `animatic_clips/Sxx_ltx.mp4`，`10/10` 成功、`0` 錯誤，本次會話 CU 增量 `0.3281 CU`（結束後 Colab 閘道已切回 `sleeping`，CU 餘額 `185.25 CU`）。其餘 49 鏡延用既有相同關鍵幀產出之 LTX 片段。
- **最終組裝**：呼叫 `tools/drama_assembler.py --mode animatic` 掛載全 59 支 LTX 片段、鎖定正式 TTS（`audio_tts/*.wav`，28 條對白）與繁中 `.ass` 字幕／鏡號浮水印／`[LIP_SENSITIVE]` 標記（27 鏡）。

### 4.2 檔案位置與 `ffprobe` 驗證結果

| 項目 | 實測值 |
| :--- | :--- |
| **新版預演片路徑** | `/home/hatch/drama-line/ep01_v3/EP001_animatic.mp4` |
| **新版字幕檔 / 清單** | `/home/hatch/drama-line/ep01_v3/EP001_animatic.ass`、`/home/hatch/drama-line/ep01_v3/EP001_animatic.manifest.json` |
| **舊版備份路徑** | `/home/hatch/drama-line/ep01_v3/EP001_animatic_v1.mp4`（完整保留未刪） |
| **檔案大小** | `26,904,331 B`（約 `25.7 MiB`） |
| **實測總時長（`ffprobe`）** | **`145.334s`**（對齊 59 鏡淨時長加總 `145.2s`，誤差 `+0.134s` 屬 24fps 幀對齊尾差） |
| **視訊規格** | `h264`，`720×1280`（9:16），`24 fps`，`yuv420p`，碼率約 `1,481 kbps` |
| **音訊規格** | `aac`，`48,000 Hz`，雙聲道，`loudnorm (I=-16, TP=-1.5, LRA=11)` |
| **鏡頭與對白覆蓋** | `59/59` 鏡全數使用 LTX 動態片段（`still_fallback_count=0`）、`28` 條正式 TTS 對白、`27` 鏡標註 `[LIP_SENSITIVE]` |

### 4.3 抽 3 幀目視確認（含 `S05`、`S50`、`S55`）
由新版 `EP001_animatic.mp4` 抽取 3 幀（存於 `/home/hatch/drama-line/ep01_v3/finisher_verify_frames/`）並與新版 `keyframes_web/` 及舊版 `EP001_animatic_v1.mp4` 同時間點畫面逐張目視對照：

1. **`S05`**（`t=9.75s`，`SEG-01 / MCU / wan_s2v / [LIP_SENSITIVE]`，字幕「阿嶼：四十八小時？」）：舊版 `v1` 殘留身後大片白色排程白板；新版已切換為無白板的暗牆＋木桌前景構圖（與新版 `keyframes_web/S05.jpg` 一致，與 `v1` 差異 MAD `42.45`）。註：既設 LTX 2B 低解析草片管線（`384×672, strength=0.15`）於部分快動作鏡具顯著動態漂移，本預演片僅供節奏／景別／配音校核，非正片畫質或口型驗收依據。
2. **`S50`**（`t=121.454s`，`SEG-06 / ECU / wan`）：舊版 `v1` 為暗調斜側視角無通知白卡；新版清晰呈現白桌布上斜置黑手機、暖色散景反光與中央白色通知橫幅（與新版 `keyframes_web/S50.jpg` 構圖完全吻合，MAD 由 `91.01` 降至 `18.45`）。
3. **`S55`**（`t=133.254s`，`SEG-07 / MS / flow`）：舊版 `v1` 為范蠡面向右側玻璃牆；新版已替換為左側鏽蝕鐵捲門＋灰泥牆、范蠡立於右側面向左側洗手槽之新構圖（與新版 `keyframes_web/S55.jpg` 一致，MAD 由 `45.67` 降至 `16.69`）。

---

## 五、Repo 提交檔案與下一步（QC-1.5 閘門）

### 本次提交於分支 `agy/prod-ep01-keyframes-20261202` 之檔案
- `episodes/EP001/plan/storyboard_sheet.yaml`（27 個 S2V `approval_ref` 回填完成）
- `episodes/EP001/plan/script_pack.json`（重編譯定版分鏡包，preflight 0 FAIL / 0 WARN）
- `tools/drama_assembler.py`（階段 3.5 預演片組裝工具，支援 `--mode animatic` 與 `--mode storyboard-still`）
- `docs/production/PROD_EP01_STAGE3_REPORT.md`（本報告）

### 下一步閘門
- **QC-1.5 待 Creator 放行**：請 Creator 檢視 `/home/hatch/drama-line/ep01_v3/EP001_animatic.mp4` 驗收節奏、景別切換與正式 TTS 聽感／停頓。
- **階段 4 尚未啟動**：在獲得 Creator 明確 QC-1.5 放行前，不執行任何階段 4 正式抽卡（Wan S2V / Wan I2V / Flow）。

---

## 六、QC-1.5 放行紀錄（2026-12-03）

QC-1.5 於 2026-12-03 由 Creator 放行（以 LTX 低解析預演片判節奏／站位／銜接，畫質與口型不在此階驗收），階段 4 啟動。
