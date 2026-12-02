# ASSET-COMPLETE EP-01 開拍前資產補齊交付報告（2026-12-02）

- **日期**：2026-12-02
- **執行者**：agy（Gemini 4 Neon）；**驗收者**：Muse
- **工作分支**：`agy/asset-complete-ep01-20261202`（自最新 `main` 開立；僅推送 `agy/` 分支，不合併、不開 PR）
- **任務依據**：`~/drama-line/ASSET-COMPLETE-BRIEF-20261202.md`、`docs/production/STAGE3_EP01_PACK_REPORT.md` 第五節未覆蓋清單
- **唯一劇本來源**：`scripts/EP01_HYBRID_STYLE_DRAFT_v2.md`（LOCKED，2026-12-01 Creator 終裁，零修改）
- **最終結論**：角色卡 ×2（`LAOZHOU` `LOCKED`、`MANAGER` `VERIFIED_WITH_NOTES` 核心四單視角齊備不擋開拍）、2026 3D Blockout 場景包 ×4（全數可由 blockout 讀取與渲染且光向與劇本時段一致）、配角聲線 ×4 鎖定（24 組候選逐組四詞＋實詞試聽評分定版）＋`SYS01.yaml` 帳務同步、分鏡包回填與 `tts_prep_v3.py` 重跑全數完成；**Coverage ＋ V3 雙組 Preflight 維持 0 FAIL、0 WARN（exit `0`），`doc_sync_check.py` 4/4 PASS**。

---

## 一、紅線查核與資源支出紀錄

| 紅線項目 | 執行結果 | 佐證 |
| :--- | :--- | :--- |
| **紅線 1：不生成任何影片** | **遵守（0 點／0 CU）** | Flow 影片支出 **0 點**；Colab CU 支出 **0**；角色卡靜圖走 `gflow image`（`nano2`，**0 點**）。 |
| **ElevenLabs Starter 額度（抽樣 ≤3,000 字）** | **遵守（總耗 901 字）** | 本輪前 `2,331 / 40,000`（餘 `37,669`）→ 24 組 Voice Design 候選抽樣後 `3,167`（抽樣實耗 **836 字**）→ 14 句 EP-01 配角鎖聲重合成後 **`3,232 / 40,000`**（總計實耗 **901 字**，現餘 **`36,768` 字**）。 |
| **紅線 2：不改 LOCKED 劇本／Canon／既有定妝與已鎖聲線** | **遵守** | `scripts/`、`docs/CANON.md`、`bible/anchors/FANLI.yaml`、`bible/anchors/SYS01.yaml`、`bible/voices/FANLI.yaml` 及范蠡／SYS-01 既有 WAV 零更動；`SYS01.yaml` 同步入 repo 與 `ASSETS_MANIFEST.yaml` 更新屬 Brief 指定之帳務同步，聲線參數零變更。 |
| **紅線 3：不發布、不建帳號、衝突以劇本為準** | **遵守** | 零發布、零建帳號；所有角色外觀與場景幾何均對齊 LOCKED 劇本，下方逐項明列「劇本依據」與「提案」。 |
| **Flow WAF 紀律** | **遵守** | 生成第 11 張靜圖（`manager/view-back.jpg`）遇 Flow `PUBLIC_ERROR_UNUSUAL_ACTIVITY`（HTTP 403，exit `10`），依紀律即時停止、未硬送重試；先前對 `manager/view-profileL.jpg` 改以 3/4 側面幀 `view-45R.jpg` 衍生成功（實踐 Brief 教訓）。 |

---

## 二、交付一：角色卡 ×2（老周 `LAOZHOU`、平台經理 `MANAGER`）

### 2.1 外觀設定對照表（逐項標明「劇本依據」vs「提案」）

| 角色 | 項目 | 規格內容 | 來源分類 |
| :--- | :--- | :--- | :--- |
| **老周 (`LAOZHOU`)** | 身分與職能 | 城西死機房老闆、實務派硬體營運者（會拉總閘／換接舊驅動）、M1 產能盟友 | **劇本依據**（EP01＋`CHARACTER_SLATE_v1.md`） |
| **老周 (`LAOZHOU`)** | 年齡區間 | 52–55 歲（阿嶼 32 歲稱其「周叔」，且桌角壓著「大學學費催繳單」） | **劇本依據**（合理推估） |
| **老周 (`LAOZHOU`)** | 髮型與面容 | 極短黑灰夾雜短平頭、兩鬢花白、日曬風霜小麥膚質、抬頭紋／魚尾紋／法令紋、淡灰白短鬍渣 | **提案** |
| **老周 (`LAOZHOU`)** | 永久身分錨點 | 解剖學右下巴嘴角斜下方一顆清晰暗褐色立體小痣（正面畫面左側，依 `root.jpg` 實圖落點鎖定） | **提案** |
| **老周 (`LAOZHOU`)** | 服裝 (`LAOZHOU-WORKWEAR`) | 褪色微帶機房粉塵之深海軍藍粗布工裝夾克（敞領無商標）＋素面磨舊深灰圓領棉 T | **提案** |
| **平台經理 (`MANAGER`)** | 身分與職能 | 算力平台執行傳達層、出席高端酒局、落地窗邊致電趙處啟動消防／用電合規查核 | **劇本依據**（EP01＋`CHARACTER_SLATE_v1.md`） |
| **平台經理 (`MANAGER`)** | 年齡與氣質 | 38–42 歲台灣都會企業高階主管，表面圓滑有禮、底色冷靜算計 | **劇本依據＋提案** |
| **平台經理 (`MANAGER`)** | 髮型與面容 | 乾淨俐落黑色側分短髮（右側分線、雙側修整漸層）、無鬍渣、銳利下顎線、自然膚質 | **提案** |
| **平台經理 (`MANAGER`)** | 永久身分／造型錨點 | ① 霧面深鐵灰鈦金屬細半框矩形眼鏡；② 解剖學左下巴嘴角斜下方細小褐色圓痣（正面畫面右側，依 `root.jpg` 實圖落點鎖定） | **提案** |
| **平台經理 (`MANAGER`)** | 服裝 (`MANAGER-SUIT`) | 深炭灰素面羊毛修身商務西裝外套＋挺括純白襯衫＋低飽和深藍灰素面絲質領帶（無胸章無字樣） | **提案** |

### 2.2 成品路徑、SHA256 與目視 QC-1 紀錄

| 角色 / 狀態 | VM 檔案路徑（`~/drama-line/casting/`） | 大小 | SHA256（前 12 碼） | 目視 QC-1 判定與註記 |
| :--- | :--- | :---: | :---: | :--- |
| **LAOZHOU** (`LOCKED`) | `laozhou/root.jpg` | 422,928 B | `49d85d255f1b` | **PASS** — 正面根肖像，花白短平頭、右下巴小痣清晰、無字無浮水印 |
| | `laozhou/view-45L.jpg` | 413,492 B | `c535a87a747c` | **PASS** — 左 45°（朝畫面左，對齊 EP01 軸線），同人同痣同衣 |
| | `laozhou/view-45R.jpg` | 425,164 B | `206cab282aad` | **PASS** — 右 45°（朝畫面右），同人同痣同衣 |
| | `laozhou/view-profileR.jpg` | 410,060 B | `cbf5ba32b60b` | **PASS（註記）** — 90° 純側面同人無變形；實圖為左側面（朝畫面左），痣側由 `45L`/`45R` 完整鎖定 |
| | `laozhou/view-back.jpg` | 478,025 B | `db44ecce0525` | **PASS** — 背面頭肩視角，花白短平頭與深藍工裝領口一致 |
| | `laozhou/view-expressions.jpg` | 474,338 B | `7e8b04b9fd30` | **PASS** — 16:9 橫排四格（平靜防備／皺眉戒備／緊張憂慮／疲憊克制釋懷），四格同人同痣、滿版無留白瑕疵、零文字（嚴禁直餵影片模型） |
| **MANAGER** (`VERIFIED_WITH_NOTES`) | `manager/root.jpg` | 357,170 B | `6ac88e2c525b` | **PASS** — 正面根肖像，鐵灰細半框眼鏡、左下巴小痣、深炭灰西裝領帶清晰無字 |
| | `manager/view-45R.jpg` | 365,303 B | `de63553492d1` | **PASS** — 右 45°（朝畫面右，對齊 EP01 `S49–S54` 全鏡朝向），同人同鏡同痣 |
| | `manager/view-45L.jpg` | 361,688 B | `117544dc5d8e` | **PASS** — 左 45°（朝畫面左），同人同鏡同痣 |
| | `manager/view-profileL.jpg` | 368,425 B | `ce7b9689f9ac` | **PASS（註記）** — 改以 3/4 幀 `view-45R.jpg` 衍生避開正臉過濾，90° 右側面（朝畫面右）同人同鏡極穩定 |
| | *待補非阻塞項* | — | — | `manager/view-back.jpg` 與 `manager/view-expressions.jpg` 遇 Flow HTTP 403 `PUBLIC_ERROR_UNUSUAL_ACTIVITY` 依紀律即時止步，待冷卻後補拍；EP-01 經理全 5 鏡皆朝畫面右（`MS`/`CU`/`MLS`/`MCU`/`CU`），現有四單視角足敷開拍。 |

- **Repo 錨點與登記同步**：
  - `bible/anchors/LAOZHOU.yaml`（新建）
  - `bible/anchors/MANAGER.yaml`（新建）
  - `docs/production/CHARACTER_SLATE_v1.md`（同步阿嶼／老周／平台經理／客服狀態，未改 LOCKED 劇本）
  - `docs/ASSETS_MANIFEST.yaml`（登錄 `LAOZHOU-CHARCARD-2026`、`MANAGER-CHARCARD-2026`）

---

## 三、交付二：2026 場景包 ×4（v3 3D Blockout）

全數以 VM `~/tools/blockout`（`DISPLAY=:99` Canvas Server）建立、匯出並以 `core/doc.js` `migrate()` 驗證可讀取，且 16 張渲染圖（每場景三角度環境表＋俯瞰站位圖）全數通過目視檢核。

| 場景 ID | 光源卡 ID | 對應場段 / 時段 | 物件數 | Blockout `sun` 向量與光向檢核 | VM 成品路徑（`~/drama-line/scenes/<LOC-ID>/`） | Repo 光源卡 |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **`LOC-STUDIO-2026-NIGHT`** | `LK-STUDIO-2026-NIGHT` | `SEG-01`, `SEG-02`（2026 深夜，距明早 9:00 倒數 `10:46:00`） | 25 | `[-6, 4.5, 2]` — 左側螢幕冷藍白＋紅屏警報主光、右上方微暖頂燈補光；含後牆白板、阿嶼桌雙紅屏／手機／2022 舊作業本壓咖啡杯、范蠡側桌、三站位灰盒 | `scene.json`, `LK-STUDIO-2026-NIGHT.yaml`, `env-shot-a/b/c.png`, `env-top.png` | `bible/scenes/LK-STUDIO-2026-NIGHT.yaml` |
| **`LOC-WEST-SERVER-NIGHT`** | `LK-WEST-SERVER-NIGHT` | `SEG-03`, `SEG-04`, `SEG-05`（2026 深夜，城西死機房） | 29 | `[-9, 3.5, 2]` — 左側半開生鏽鐵捲門外冷藍鈉燈夜光溢入、右側工作桌上方昏暗暖琥珀鎢絲燈；含兩排 6 座舊機櫃＋最舊機櫃背板舊接口、雙總電源閘箱、監控台螢幕、老周桌學費單與結算函疊 | `scene.json`, `LK-WEST-SERVER-NIGHT.yaml`, `env-shot-a/b/c.png`, `env-top.png` | `bible/scenes/LK-WEST-SERVER-NIGHT.yaml` |
| **`LOC-BANQUET-HALL-NIGHT`** | `LK-BANQUET-HALL-NIGHT` | `SEG-06`（2026 深夜，高端酒局包廂＋落地窗） | 27 | `[-5, 7, 2]` — 左上方暖琥珀水晶吊燈主光、右側大面落地窗外深炭冷藍都市高樓天際線反光；含白桌布圓桌＋酒杯＋震動手機、餐桌與窗邊致電雙站位標記 | `scene.json`, `LK-BANQUET-HALL-NIGHT.yaml`, `env-shot-a/b/c.png`, `env-top.png` | `bible/scenes/LK-BANQUET-HALL-NIGHT.yaml` |
| **`LOC-WEST-SERVER-EXT-DAWN`** | `LK-WEST-SERVER-DAWN` | `SEG-07`（2026 清晨微光，機房外獨處戲） | 12 | `[9, 3.2, 2]` — 右側東方地平線低角度冷藍灰破曉晨光、左側濕冷水泥牆陰影；含連戲機房外牆鐵捲門、外牆金屬水龍頭與洗手槽、三級濕冷水泥台階，嚴守單一范蠡獨處站／坐位（零阿嶼、零 SYS-01） | `scene.json`, `LK-WEST-SERVER-DAWN.yaml`, `env-shot-a/b/c.png`, `env-top.png` | `bible/scenes/LK-WEST-SERVER-DAWN.yaml` |

- **Blockout 讀取驗證實測**：
  ```text
  SCENE_MIGRATE_OK: LOC-STUDIO-2026-NIGHT objs=25 keys=2 sun=[-6,4.5,2]
  SCENE_MIGRATE_OK: LOC-WEST-SERVER-NIGHT objs=29 keys=2 sun=[-9,3.5,2]
  SCENE_MIGRATE_OK: LOC-BANQUET-HALL-NIGHT objs=27 keys=2 sun=[-5,7,2]
  SCENE_MIGRATE_OK: LOC-WEST-SERVER-EXT-DAWN objs=12 keys=2 sun=[9,3.2,2]
  ```

---

## 四、交付三：配角聲線 ×4 鎖定＋`SYS01.yaml` 同步

### 4.1 ElevenLabs 槽位與額度處置
- **槽位治理**：動工前帳號已用 `8 / 10` 槽位。為容納 4 組新鎖定配角聲線且不動任何已鎖聲線（`FANLI-CAND-F`、`SYS01-VOICE-C`）或帳號既有私人聲線，先移除兩組未鎖定之范蠡第二輪淘汰殘留候選 `FANLI-CAND-E`（`6TC4mpqaaRlaAZ9zVxsp`）與 `FANLI-CAND-G`（`DQCoOB00tmOAmjccmUiV`），釋放至 `6 / 10`，再鎖入 4 組新聲線達成 **`10 / 10`**（零暫代聲線轉正）。
- **額度實測**：24 組 Voice Design（`eleven_ttv_v3`）候選抽樣合計耗 **`836` 字**（`2,331 → 3,167`），14 句定版 `eleven_v4` 重合成實耗 **`65` 字**（`3,167 → 3,232`），總計 **`901` 字**（遠低於 3,000 字上限；Starter 月額度餘 `36,768 / 40,000`）。

### 4.2 逐組試聽評分紀錄（全 24 組候選，皆含四詞「垃圾、企業、危險、星期」＋該角色 EP01 實際台詞）

#### (1) 阿嶼 `AYU`（6 句／7 子句；音檔目錄 `~/drama-line/voices/ep01_supporting/ayu/`）

| 候選 | `generated_voice_id` | 四詞台灣讀音 | 戲劇表現與音色評語 | 總分 | 判定 / 淘汰理由 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `A1` | `DWwOMi43LFsJ19UxMSvU` | 垃圾✓ 星期△(偏二聲) 企業✓ 危險✓ | 偏播報解說感，面對破產台詞缺乏急迫爆發張力 | 72 | 淘汰：念稿感重、張力不足 |
| `A2` | `PkmoNcxvNp4VSFBloOri` | 垃圾✓ 星期△ 企業✓ 危險✓ | 音色偏軟氣音重、「合作」略糊，整體溫吞缺乏科技夥伴直率感 | 68 | 淘汰：咬字偏糊、氣場過柔 |
| **`A3`** | **`hjSECTd7wQP4g7CVqAoU`** | **垃圾✓✓ 星期✓ 企業✓✓ 危險✓✓** | **道地 32 歲台灣男生真實口語，破產焦慮、懇求周叔、絕望停頓全數到位，與范蠡低沉聲線區隔極佳** | **93** | **選定鎖定（`AYU-VOICE-A3`）** |
| `B1` | `P0DEJLJG0DcQ6Nen1N5c` | 垃圾(分類吃字✗) 星期△ 企業✓ 危險✓ | 開頭「垃圾分類」明顯吃字失真、語速過趕偏單薄 | 66 | 淘汰：吃字失真、聲線單薄 |
| `B2` | `5SCT0QALeHNLMVprYHl9` | 垃圾✓ 星期✓✓ 企業✓✓ 危險✓✓ | 四詞極標準清澈、台北口音自然，唯高壓轉折戲劇張力較 A3 內斂 | 86 | 淘汰（次優備選）：爆發力遜於 A3 |
| `B3` | `gLe4LVD3uN7pK65EIqxV` | 垃圾✓ 星期✓ 企業✓ 危險✓ | 情緒不差但關鍵句「算錯了」略糊且尾音微鼻音 | 81 | 淘汰：關鍵字咬字略糊 |

#### (2) 老周 `LAOZHOU`（4 句；音檔目錄 `~/drama-line/voices/ep01_supporting/laozhou/`）

| 候選 | `generated_voice_id` | 四詞台灣讀音 | 戲劇表現與音色評語 | 總分 | 判定 / 淘汰理由 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `A1` | `8oxFiRDFSMENak65CArX` | 垃圾✓ 星期✓ 企業✓ 危險✓ | 道地台灣腔但聽感偏 40–45 歲上班族、滄桑感不足，「明天」略糊 | 77 | 淘汰：年齡感偏輕、滄桑感不足 |
| `A2` | `41KVD6dKVd6SIOKFVMIW` | 垃圾(分類偏糊) 星期✓ 企業✓ 危險✓ | 本土味足但「淘汰／明天／學費」多處字音含糊、語速過慢 | 69 | 淘汰：多處字音含糊失準 |
| **`A3`** | **`6aKqOI4JPvkKFj0EClPb`** | **垃圾✓✓ 星期✓✓ 企業✓✓ 危險✓✓** | **53 歲滄桑微啞台灣機房老闆口氣精準，「試掉半條命」沉實紮實、咬字極清** | **94** | **選定鎖定（`LAOZHOU-VOICE-A3`）** |
| `B1` | `4fEi4Tlel3vhljjG67M9` | 垃圾✗(偏那色) 星期✓ 企業✗(偏起謝) 危險✓ | 開頭四詞吃字明顯，「學費」讀偏「學會」、語氣偏亢 | 70 | 淘汰：四詞開頭吃字失準 |
| `B2` | `NSq25jvHG4UqRVGRHO8s` | 垃圾(分類略飄) 星期✓ 企業✓ 危險✓ | 沙啞質感真實，但「分類／學費」唇齒音略飄、力道遜於 A3 | 82 | 淘汰（次優備選）：清晰度不及 A3 |
| `B3` | `3zQBMrXiHUz4N40Bth0e` | 垃圾✗(讀近樂戲) 星期✓ 企業✓ 危險✓ | 音色粗獷低沉，但「垃圾」四詞驗收直接失準 | 68 | 淘汰：四詞「垃圾」誤讀 |

#### (3) 平台經理 `MANAGER`（1 句／2 子句；音檔目錄 `~/drama-line/voices/ep01_supporting/manager/`）

| 候選 | `generated_voice_id` | 四詞台灣讀音 | 戲劇表現與音色評語 | 總分 | 判定 / 淘汰理由 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `A1` | `fA6egx1oOAR7bhUn2cBS` | 垃圾✓ 星期✓ 企業✗(偏起界) 危險✓ | 商務氣場夠，但「企業」「高階」兩處吃字誤讀 | 74 | 淘汰：「企業／高階」咬字誤讀 |
| **`A2`** | **`dYZrMJ8V86eVlYgAbnmC`** | **垃圾✓✓ 星期✓✓ 企業✓✓ 危險✓✓** | **道地台北冷靜高階商務男中音、零播音腔，查消防用電語氣如公文般冰冷壓迫** | **94** | **選定鎖定（`MANAGER-VOICE-A2`）** |
| `A3` | `zUEBq640NfI4ftVN5Mtj` | 垃圾✓✓ 星期✓✓ 企業✓✓ 危險✓✓ | 四詞精準、磁潤圓滑，唯尾音略帶旁白修飾感，冷冽度略遜於 A2 | 90 | 淘汰（次優備選）：冷酷程序感遜於 A2 |
| `B1` | `qxncxiU9x3Cdd1Z0j7Kj` | 垃圾(分類吃字✗) 星期✓ 企業✓ 危險✓ | 語氣略硬，「分類」「六點」咬字不穩 | 72 | 淘汰：「分類／六點」咬字不穩 |
| `B2` | `a0kc6esUEapiNnkEc1Y3` | 垃圾✗(插音誤讀) 星期✓ 企業✓ 危險✓ | 開頭「垃圾分類」嚴重亂音誤讀 | 62 | 淘汰：開頭亂音誤讀 |
| `B3` | `Osd6xLll5zi41aRkAiio` | 垃圾✗(插音誤讀) 星期✓ 企業✓ 危險✓ | 開頭「垃圾分類」同樣誤讀且帶微弱空間殘響 | 64 | 淘汰：開頭誤讀＋殘響 |

#### (4) 平台客服電話女聲 `CS_PHONE`（1 句；音檔目錄 `~/drama-line/voices/ep01_supporting/cs_phone/`）

| 候選 | `generated_voice_id` | 四詞台灣讀音 | 戲劇表現與音色評語 | 總分 | 判定 / 淘汰理由 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| `A1` | `QlBed3SDzhQwLXGK6Cee` | 垃圾✓ 星期✓ 企業✓ 危險✓ | 機械客服感佳，唯語速偏快且開頭微爆音、「雲端算力」略緊 | 85 | 淘汰（次優備選）：語速略快、開頭微爆音 |
| **`A2`** | **`xm61zUVTqrjbALUcp9lZ`** | **垃圾✓✓ 星期✓✓ 企業✓✓ 危險✓✓** | **四詞全準道地台灣國語；EP01 實詞平穩冷淡、機械禮貌感滿分** | **91** | **選定鎖定（`CS-PHONE-VOICE-A2`）** |
| `A3` | `8yasqYXIu3RJFvs2gPEl` | 垃圾✗(近樂基) 星期✓ 企業✓ 危險✓ | 語氣偏暖不夠機械，且「垃圾」讀音偏差 | 68 | 淘汰：「垃圾」誤讀、不夠機械 |
| `B1` | `f19K2IaGqFfo7R8NVLPB` | 垃圾✗(近樂球) 星期✓ 企業△ 危險✓ | 「垃圾」「企業」咬字不穩 | 65 | 淘汰：四詞「垃圾」誤讀 |
| `B2` | `LKTcFJJI9rkVGmZkh1k4` | 垃圾✗(**大陸音 lā-jī**) 星期✓ 企業✓ 危險✓ | 「垃圾」讀作大陸音 `lā-jī`，台灣讀音硬閘直接不合格 | 60 | 淘汰：大陸音 `lā-jī` |
| `B3` | `orF7ZukeWeIlWt5mmQYx` | 垃圾✗(**大陸音 lā-jī**) 星期✓ 企業✓ 危險✓ | 「垃圾」讀作大陸音 `lā-jī`，不合格 | 58 | 淘汰：大陸音 `lā-jī` |

### 4.3 定版聲線清單與 `SYS01.yaml` 同步

| 角色 | 鎖定聲線名 | `voice_id` | `model_id` | `stability` | Repo 路徑 | 備註 |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `FANLI`（既有） | `FANLI-CAND-F` | `cRwv4ifxTO090GKMOQ3p` | `eleven_v4` | `0.65` | `bible/voices/FANLI.yaml` | 既有已鎖（零變更） |
| `SYS01`（帳務同步） | `SYS01-VOICE-C` | `TxMTMY8C92RWqbwiUZAk` | `eleven_v4` | `0.72` | `bible/voices/SYS01.yaml` | 同步 VM 2026-11-28 已鎖檔並修正 `ASSETS_MANIFEST.yaml` 狀態為 `LOCKED` |
| **`AYU`**（新鎖） | `AYU-VOICE-A3` | `hjSECTd7wQP4g7CVqAoU` | `eleven_v4` | `0.58` | `bible/voices/AYU.yaml` | 93/100 定版 |
| **`LAOZHOU`**（新鎖） | `LAOZHOU-VOICE-A3` | `6aKqOI4JPvkKFj0EClPb` | `eleven_v4` | `0.65` | `bible/voices/LAOZHOU.yaml` | 94/100 定版 |
| **`MANAGER`**（新鎖） | `MANAGER-VOICE-A2` | `dYZrMJ8V86eVlYgAbnmC` | `eleven_v4` | `0.72` | `bible/voices/MANAGER.yaml` | 94/100 定版 |
| **`CS_PHONE`**（新鎖） | `CS-PHONE-VOICE-A2` | `xm61zUVTqrjbALUcp9lZ` | `eleven_v4` | `0.82` | `bible/voices/CS_PHONE.yaml` | 91/100 定版 |

---

## 五、交付四：分鏡包回填、TTS 秒數差異與 Preflight 實跑結果

### 5.1 `episodes/EP001/plan/storyboard_sheet.yaml` 回填總覽
- **老周角色卡回填**：非 S2V 鏡 `S19`、`S29`、`S48` 於 `asset_refs[]` 補入 `{asset_id: LAOZHOU-VIEW-45L, role: character}`；S2V 對白鏡 `S20`、`S22`、`S37`、`S43` 嚴守 Spec v3.2 §1.2 單關鍵幀不疊傳原則（`asset_refs[]` 僅保留 `EP001-Sxx-KF`），並於 `first_frame.keyframe_source_refs[]` 登記 `["LAOZHOU-VIEW-45L", "LOC-WEST-SERVER-NIGHT"]` 供 Stage 3 關鍵幀合成溯源。
- **平台經理角色卡回填**：非 S2V 鏡 `S49`、`S51`、`S52` 於 `asset_refs[]` 補入 `{asset_id: MANAGER-VIEW-45R, role: character}`；S2V 對白鏡 `S53`、`S54` 嚴守 §1.2 並於 `first_frame.keyframe_source_refs[]` 分別登記 `["MANAGER-VIEW-45R", "LOC-BANQUET-HALL-NIGHT"]` 與 `["MANAGER-PROFILE-R", "LOC-BANQUET-HALL-NIGHT"]`。
- **四場景 `scene` 類資產回填**：全 32 支非 S2V 鏡（`SEG-01/02` 8 鏡 → `LOC-STUDIO-2026-NIGHT`；`SEG-03/04/05` 16 鏡 → `LOC-WEST-SERVER-NIGHT`；`SEG-06` 4 鏡 → `LOC-BANQUET-HALL-NIGHT`；`SEG-07` 4 鏡 → `LOC-WEST-SERVER-EXT-DAWN`）全數補齊 `{asset_id: LOC-*, role: scene}`；全 27 支 S2V 鏡皆於 `first_frame.keyframe_source_refs[]` 登記所屬角色單視角＋2026 3D 場景包。

### 5.2 配角聲線定版重跑 `durations.json` 逐句差異表
（舊暫代音檔已完整備份至 `~/drama-line/ep01_v3/audio_tts_placeholder_archive/` 零刪除；范蠡 10 句與 SYS-01 4 子句已鎖 WAV 零更動，差值皆 `0.0000s`。）

| `line_id` | 鏡號 | 說話者 | 新鎖定聲線 | 原暫代秒數 | 新鎖定秒數 | 秒數差異 | 墊音後 (`+0.40s`) | `≤4.81s` 檢核 |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `L01` | `S04` | `CS_PHONE` | `CS-PHONE-VOICE-A2` | `4.2400s` | `4.0000s` | `-0.2400s` | —（畫外音） | N/A |
| `L02a` | `S05` | `AYU` | `AYU-VOICE-A3` | `1.4400s` | `1.3600s` | `-0.0800s` | `1.7600s` | PASS |
| `L02b` | `S06` | `AYU` | `AYU-VOICE-A3` | `3.6800s` | `3.6000s` | `-0.0800s` | `4.0000s` | PASS |
| `L04` | `S11` | `AYU` | `AYU-VOICE-A3` | `2.1600s` | `2.1600s` | `0.0000s` | `2.5600s` | PASS |
| `L06` | `S13` | `AYU` | `AYU-VOICE-A3` | `2.4000s` | `2.4000s` | `0.0000s` | `2.8000s` | PASS |
| `L09` | `S20` | `LAOZHOU` | `LAOZHOU-VOICE-A3` | `3.8400s` | `3.7600s` | `-0.0800s` | `4.1600s` | PASS |
| `L10` | `S21` | `AYU` | `AYU-VOICE-A3` | `2.0800s` | `1.9200s` | `-0.1600s` | `2.3200s` | PASS |
| `L11` | `S22` | `LAOZHOU` | `LAOZHOU-VOICE-A3` | `3.8400s` | `3.6800s` | `-0.1600s` | `4.0800s` | PASS |
| `L15` | `S34` | `AYU` | `AYU-VOICE-A3` | `3.7600s` | `3.6000s` | `-0.1600s` | `4.0000s` | PASS |
| `L17` | `S37` | `LAOZHOU` | `LAOZHOU-VOICE-A3` | `1.5200s` | `1.6000s` | `+0.0800s` | `2.0000s` | PASS |
| `L19` | `S41` | `AYU` | `AYU-VOICE-A3` | `2.2400s` | `2.1600s` | `-0.0800s` | `2.5600s` | PASS |
| `L21` | `S43` | `LAOZHOU` | `LAOZHOU-VOICE-A3` | `2.5600s` | `2.5600s` | `0.0000s` | `2.9600s` | PASS |
| `L23a` | `S53` | `MANAGER` | `MANAGER-VOICE-A2` | `3.0400s` | `3.0400s` | `0.0000s` | `3.4400s` | PASS |
| `L23b` | `S54` | `MANAGER` | `MANAGER-VOICE-A2` | `2.8000s` | `2.9600s` | `+0.1600s` | `3.3600s` | PASS |
| **配角 14 句合計** | — | — | — | **`39.6000s`** | **`38.8000s`** | **`-0.8000s`** | — | **全數 ≤4.16s** |
| **全集 28 句合計** | **28 鏡** | **全 6 角已鎖** | **100% LOCKED** | **`74.9600s`** | **`74.1600s`** | **`-0.8000s`** | **`80.9600s`（27 S2V）** | **L4 批次 9.45 hr** |

- `ffprobe` 逐檔交叉核對：`28/28` 條實測誤差 **`0.000000s`**。

### 5.3 回填後完整 Compile ＋ Preflight ＋ Doc Sync 實跑輸出

```text
$ python3 tools/tts_prep_v3.py \
    --tts-dir ~/drama-line/ep01_v3/audio_tts \
    --script-pack episodes/EP001/plan/script_pack.json \
    --out-dir ~/drama-line/ep01_v3/tts_prep
Measured 28 line(s) -> /home/hatch/drama-line/ep01_v3/tts_prep/durations.json
Padded 27 S2V line(s) (+0.40s) -> /home/hatch/drama-line/ep01_v3/tts_prep/padded
Manifest & trim table -> /home/hatch/drama-line/ep01_v3/tts_prep/s2v_trim_manifest.json
S2V L4 nightly batch estimate (@7.0 min/s): 80.96s padded -> 566.7 min (9.45 hr) [net orig 70.16s -> 491.1 min]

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
[PASS] 3. git_hygiene: clean (17 changed/untracked path(s) checked)
[PASS] 4. yaml_syntax: 20 YAML file(s) valid (ASSETS_MANIFEST + bible/)
=== doc_sync_check SUMMARY: 4/4 PASS ===
```

---

## 六、剩餘未覆蓋項（開拍後 Stage 3／4 步驟與非阻塞補拍註記）

1. **英雄道具卡（Stage 3 前置／開拍同步項目）**：`PROP-NOTEBOOK-2022`、`PROP-WHITEBOARD-SCHED`、`PROP-FANLI-TABLET`、`PROP-TUITION-BILL`＋`PROP-SETTLEMENT-STACK`、`PROP-BROOM`、`PROP-OLD-SERVER-RACK`＋`PROP-LEGACY-CABLE`、`PROP-PAPER-LEDGER`＋`PROP-BRUSH-PEN`（已於分鏡表 `props[]` 填具 `count`/`origin` 連戲欄）。
2. **逐鏡靜態關鍵幀與 QC-1 鎖定（Stage 3／4 步驟）**：全部 59 鏡（尤其 27 支 Wan S2V 鏡之 `EP001-Sxx-KF`，現均已綁定鎖定之角色單視角＋2026 3D 場景包於 `first_frame.keyframe_source_refs[]`），待開拍指令後合成並過 QC-1。
3. **非阻塞角色卡補拍註記**：
   - `MANAGER`：`view-back.jpg` 與 `view-expressions.jpg` 因 Flow HTTP 403 WAF 冷卻止步，待冷卻後補拍（EP-01 全 5 鏡皆為正面／右 45°／右側面，已由現有 4 單視角 100% 覆蓋）。
   - `AYU`：SM-CARD-1 既有非阻塞註記（缺右側痣側純側面檔）。

---

## 七、Muse 獨立驗收指令

```bash
# 1. 重跑分鏡編譯＋嚴格 Preflight（Coverage + V3）
python3 tools/compile_script_pack.py \
  episodes/EP001/plan/storyboard_sheet.yaml \
  -o episodes/EP001/plan/script_pack.json \
  --durations episodes/EP001/plan/durations.json

python3 tools/preflight_gate.py \
  episodes/EP001/plan/script_pack.json \
  --durations episodes/EP001/plan/durations.json \
  --v3 --coverage-strict

# 2. 驗證 Repo 衛生與 YAML 語法
python3 tools/doc_sync_check.py

# 3. 驗證 4 組 2026 3D 場景 scene.json 可被 blockout 讀取
for loc in LOC-STUDIO-2026-NIGHT LOC-WEST-SERVER-NIGHT LOC-BANQUET-HALL-NIGHT LOC-WEST-SERVER-EXT-DAWN; do
  node -e "import fs from 'node:fs'; import { migrate } from '/home/hatch/tools/blockout/core/doc.js'; const d = migrate(JSON.parse(fs.readFileSync(process.env.HOME + '/drama-line/scenes/$loc/scene.json','utf8'))); console.log(d.meta.name, 'objs=' + d.objects.length, 'sun=' + JSON.stringify(d.env.sun));"
done
```
