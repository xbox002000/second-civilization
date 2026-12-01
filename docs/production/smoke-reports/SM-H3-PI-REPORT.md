# SM-H3-PI 結案報告（pi-H3 草稿路線＋FL2VA 首尾幀銜接）

- 日期：2026-12-01
- 規格出處：`docs/production/SMOKE_RUNBOOK_V3.md`（SM-H3-PI）
- 判定：**PASS（用途限定）**——pi-H3 准作「草稿挑片」與「FL2VA 首尾幀銜接」兩用途；**不進對白線**（FL2VA 與 Ref2VA 互斥，硬閘不變）

## 1. 目的

驗證 pixelaigc/ComfyUI-MiniMax-H3-pi-H3-Workflow（Lakonik piFlow DWD adapter 路線）能否以 2-step／4-step 蒸餾步數大幅縮短 H3 出片時間，供草稿挑片；並驗證 FL2VA 首尾幀銜接一組相鄰鏡（尾首幀順接）。

## 2. 環境（試點獨立，未動正式 profile）

- 閘道試點 profile `h3-pi-pilot`（ComfyUI f40a4fb、frontend 1.59.15，對齊 minimax-h3-video）；喚醒下載約 41.4 GB。
- 模型（全 core）：FL2VA base `minimax_h3_fl2va_pruned_int8_convrot`（19.53 GB）、pi 2-step／4-step DWD adapter int8（各 2.04 GB）、Qwen3VL-32B nvfp4 編碼器（共用既有檔）、video VAE int8、audio VAE fp32。
- 自定義節點：ComfyUI-piFlow（Lakonik，Apache-2.0）。
- 上游工作流：`pi-H3-DWD-3060-2.json`（repo commit 791b258），子圖手工展開為扁平 API 圖。

## 3. 踩坑與根因（兩項，均已定位並修正）

1. **閘道 plan 只收 workflow 級 `custom_nodes`**：`apps/gate/plan.py` 組裝時，custom_nodes 僅由各 workflow 條目與 smoke 條目收集，profile 頂層宣告不被收。試點初版只在頂層宣告 → piFlow 節點未安裝（`Load LakonLab Adapter`／`pi-Flow Scheduler`／`DWD Decode` 全缺）。修法：workflow 條目內加 `custom_nodes: [comfyui-piflow]`。**此亦為 SM-CAM-1 試點 aux 節點未載入的同源根因。**
2. **BlockSparseAttention 動態必填 `selection.tau`**：object_info 基礎 spec 不列此欄；`selection='sol-attn'` 時驗證層要求 `selection.tau`（值 2，依上游工作流 widget 順序）。缺此欄位 → ComfyUI 以 400 `prompt_outputs_failed_validation` 拒絕，且閘道 job 層吞掉 node_errors（history 訊息為空），須查閘道 SQLite（`data/state/gate.db` 的 jobs.error_message）才見真因。以 spec 動態組裝輸入的寫法會漏掉此欄，必須強制帶入。
3. 附帶確認：DWD Decode 要求 latent 來自「經 LakonLab DWD adapter patch 的模型」的採樣輸出（bare 圖無 adapter 必 FAIL 於此節點，屬預期行為，非故障）。
4. 閘道 /history 對 client_prompt_id 的回應可能先於實際 job 完成而呈終態樣貌；runner 輪詢須以 gate DB 的 job 狀態或 comfy_prompt_id 為準（本次三跑即因 runner 誤讀而未即時取回產物，事後由 DB 對照補取，產物完整）。

## 4. 三跑結果（同題材：SM-SCENE-1 船棚 key-b 首幀；bridge 尾幀 key-c；0.4 MP、16:9、5.0 秒、seed 881201）

| 跑次 | 模式 | 牆鐘（gate job elapsed） | CU | 產物 |
|---|---|---|---|---|
| A | FL2VA 2-step（首幀） | 52.5 s | 0.0249 | `SM_H3PI_2STEP_00001_.mp4`（5.17 s） |
| B | FL2VA 4-step（首幀） | 55.0 s | 0.0261 | `SM_H3PI_4STEP_00001_.mp4`（5.17 s） |
| C | FL2VA 4-step（首＋尾幀銜接） | 53.0 s | 0.0252 | `SM_H3PI_BRIDGE_00001_.mp4`（5.17 s） |

- 速度對照基線：SM-SCENE-1 B 鏡 Ref2VA 全步數 195.7 s／5.17 s → **pi 路線約 3.6–3.7× 加速**，達 runbook「≥2 倍」門檻。
- 2-step 與 4-step 牆鐘幾乎相同：瓶頸在 Qwen3VL 編碼＋VAE 解碼＋模型常駐開銷，非採樣步數；步數選擇可純按畫質取捨。

## 5. QC（抽幀目視）

- **A／B（首幀 only）**：起幀忠實 key-b 構圖（棚內望水道、木樁、蘆葦、左側船首）；全程幾何穩定、無變形。兩版皆有**整體漸亮漂移**（起幀暗藍調 → 尾幀明顯增亮、水面反光與地板細節浮現），屬光線漂移而非構圖漂移；4-step 尾幀紋理略乾淨（水紋、地板泥痕較不糊），2-step 尾幀地板略濁。草稿用途（辨構圖／動作）兩版皆可讀。
- **C（bridge）**：首幀＝key-b 構圖；中段鏡頭連續穿出棚口、越過繫船樁至水面，運動連貫；尾幀落點與 key-c 構圖對應（右側棚牆、中央蘆葦叢、左側水面、土路），略緊於 key-c 原構圖但銜接成立 → **尾首幀順接 PASS**。

## 6. 成本

- 三跑生成合計約 0.076 CU；本冒煙全程（含多次喚醒下載、探針與失敗重試）當日 CU 由約 1.13 增至約 2.04，歸屬本支約 **0.91 CU**（預算 ≤2 CU，內含主導成本＝41.4 GB 權重的多次喚醒重下載）。
- Flow 點數：0。

## 7. 結論與規格落點

- **PASS（用途限定）**：pi-H3（FL2VA＋DWD adapter）列為草稿挑片與首尾幀銜接路線；2-step 已足敷草稿辨讀，4-step 紋理略優、時間成本相同，草稿預設建議 4-step。
- 紅線維持：不進對白線（Ref2VA 互斥）；正片仍走現行全步數路線，本路線產物不得直接作正片素材。
- 注意事項入規格：①草稿判讀時須知悉漸亮漂移（光線判讀以全步數版為準）；②閘道自建 profile 的 custom_nodes 必須宣告在 workflow 條目級；③動態輸入欄位（如 `selection.tau`）不得僅依 object_info 基礎 spec 組裝。
- 試點 profile `h3-pi-pilot` 保留註冊，待 SMOKE_V3 彙總與規格更新時定其正式地位；本地與 VM 產物存 `smoke-h3pi/`（本地 `~/workspace/ep001-script/smoke-h3pi/`、VM `~/drama-line/sm-h3pi/`）。
