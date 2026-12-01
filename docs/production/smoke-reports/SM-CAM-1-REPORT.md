# SM-CAM-1 結案報告｜運鏡控制鏈（blockout 預演 → 深度 → Wan Fun Control）

日期：2026-12-01
判定：**FAIL（本輪組態）**——運鏡軌跡軸 PASS、身分／場景保真軸 FAIL。依 runbook FAIL 退路：試點 profile 整包移除並記錄，不動正式 profile。

## 測試組態
- 預演：SM-BLOCK-1 書房母場景（scene.json 副本 study-cam1.json）新增 cam1-move 鏡：9.0 秒、24fps、1280×720；運鏡＝推軌前進 2.32 m＋下降 0.3 m＋左搖 8.6°、easeInOut（canvas brief 實測值）。產出 `cam1-previs.mp4`。
- 起始寫實關鍵幀：預演首幀經 gflow i2i 轉寫實（`key-cam1.jpg`，Flow 靜圖不扣點）：男子背對坐書桌前、左牆書櫃、窗在前方，構圖與預演首幀對應。
- 深度序列：**替代路徑**——試點 profile 內 comfyui_controlnet_aux 未成功載入（object_info 無 DepthAnythingV2Preprocessor 及任何 preprocessor 節點），改於 VM 以 Depth Anything V2 Small（ONNX、CPU 推論、216 幀、逐片百分位正規化）生成 `depth-cam1.mp4`。深度 QC：尾幀幾何正確（人／桌近、書櫃與窗為牆面中景）；首幀邊緣有亮邊偽影（灰盒渲染暗角被誤讀）。
- 生成：試點 profile `wan-fun-cam1`（自建、僅存於 profiles/custom/）；Wan 2.1 Fun Control 1.3B bf16＋umt5 fp8＋wan 2.1 VAE＋clip_vision_h；832×480、145 幀 @16fps＝9.06 秒、20 steps、cfg 6.0、seed 1201；控制影片＝深度序列，另給 start_image＋CLIP Vision 錨定首幀。產出 `gen-cam1-fun.mp4`，L4 生成牆鐘約 11–12 分鐘。

## 對照結果
| 檢查項 | 結果 |
|---|---|
| 起始構圖 | ✅ 與寫實關鍵幀／預演首幀對應（背對坐姿、書櫃左、窗前） |
| 結束構圖方向 | ✅ 明顯推近、略左搖，與預演同向；無反向漂移 |
| 運鏡節奏 | ✅ 全程平順前推，無跳切 |
| 身分保真 | ❌ 中段起坐姿男子溶解、變形為家具狀色塊，並在書櫃前另生出一個小尺寸人物 |
| 場景保真 | ❌ 桌面中段起出現異常白色平面、椅背變形為棕色塊；書櫃／窗位置大致維持 |
| 成本 | ⚠️ 見下（CU 內含兩次額外喚醒的浪費） |

## 根因研判
1. 深度訊號無法分離主體：灰盒人物與椅、桌在深度圖中連成單一亮塊（DA-V2 Small 對此場景的深度對比不足；且為替代路徑，非原規格的 V2 完整模型），Fun Control 只能鎖住「塊」的幾何，內容由模型先驗重編，中段即漂移。
2. 1.3B 模型＋145 幀長鏡：漂移隨時間累積，首幀錨定（start_image／CLIP Vision）只守得住開頭。

## 成本
- Colab：當日 CU 0.1806 → 約 1.13，本支實耗約 **0.95 CU**（預算 ≤2 CU）。內含：第一次喚醒 Colab 分配逾時失敗（約 0.22）、aux 節點失效後會話自動睡眠導致的額外喚醒一輪。純生成段（第三次喚醒＋生成）約 0.4 CU 級。
- Flow：**0 點**（靜圖 i2i 不扣點）。

## 處置與後續
- 試點 profile `wan-fun-cam1` 依 FAIL 退路整包移除（profiles/custom/ 目錄＋.env 註冊），正式 profile 未動。
- 若日後重試，須改的變因（一次一個）：①深度改用 DA-V2 Large 且先修好 aux 節點載入（或以 Colab 端 GPU 推論深度）；②或 Fun Control 升 14B；③或縮短單鏡至 ≤5 秒分段控制。本輪不自動重跑，待 Creator 裁示。
- 可保留的結論：blockout 預演→深度→Fun Control 的**運鏡方向傳遞是成立的**（推／搖方向、起訖景別變化皆跟隨預演），敗在保真，不敗在控制。
