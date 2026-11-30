# 專案現況總表（PROJECT STATUS）

最後更新：2026-11-30（Muse 分支整合＋Canon 對齊；v3 規格待冒煙驗證）。本頁是全專案的單一現況來源；細節見各規格與備忘錄。

## 一句話現況

DEMO-02 v2 修復版已完成其自身三道閘門與成片驗收；**v3 工作流已定版但尚未完成五項冒煙測試，EP-01 v3 重製尚未驗證，亦尚未發布任何內容**。不得把 v2 demo 的通過視為 v3 全鏈已驗證。

## 已鎖定（不再重議）

| 項目 | 定版內容 | 日期 |
| :--- | :--- | :--- |
| 范蠡身分基準 | 以 Creator 本人照片生成的臉為 master；傷痕恆在**左**眉尾（master 圖為鏡像，生成時須改回） | 2026-11-27 |
| 范蠡聲線 | ElevenLabs Voice Design F・胸腔共鳴（eleven_v4、stability 0.65）；對白全面 TTS 化 | 2026-11-27 |
| 通路 | 完全獨立新帳號（IG＋Threads＋YT Shorts＋Personal Lab）；不掛 @chao.and.nao、不做 Collab | 2026-11-27 |
| 入場 Canon | 范蠡本人直接肉身穿越；沿用 2022-11-30 抵達日期，2022–2026 為現代前史 | 2026-11-30 |
| 影片引擎路由 | 對白特寫＝H3 原生四圖 Ref2VA（SM-7A 定版）；一般鏡＝Flow Omni 1.2 Flash（預設）；白膜 L3 每集 0–2 英雄鏡 | 2026-11-28 |
| SYS-01 呈現 | SYS-01 是 AI 的擬人化／具現化敘事形式；採平視、同一地平面、半透明形象，主要以剪輯切入表現。SM-8 載體測試 6/6 PASS，但原構圖已被 2026-11-28 導演定調取代 | 2026-11-30 |
| SYS-01 定妝 | Creator 豆包角色卡為基準（短鮑伯＋黑大衣＋紅圍巾）；9 張單視角無損裁切 PNG 與 `bible/anchors/SYS01.yaml` 已 LOCKED；專屬聲線仍待試聽拍板 | 2026-11-28 |
| Seedance | 只借鑑方法層，不列入生產存取；主力維持 H3 | 2026-11-28 |

## 已完成管線實證（DEMO-02 v2 修復版，2026-11-28 全流程託管實跑）

- 三閘全過、零豁免：QC-0 preflight 抓到託管者自身 pack 的 2 處違規；QC-2 初檢打回 2 支 Take 1、重拍後簽核。
- 原 DEMO-02 六類 QC-D 失敗全數修復（臉/年齡漂移、服裝不連戲、傷痕跑邊、S4 青光消失、婦人站位、系統人像 AI 感）；收件方（Muse）抽幀複核屬實。
- 實測成本：每支 H3 四圖 clip 約 0.13–0.17 CU、Flow 鏡 12–15 點；DEMO-02 修復全程 0.83 CU＋60 Flow 點＋ElevenLabs 0 元、約 87 分鐘。
- v2 已實測規格：分鏡規格 **v2.4 FINAL**（`docs/STORYBOARD_SPEC_V2.md`）；`preflight_gate.py` 舊版自測 59/59 PASS、`diff_sheet_gen.py` 自測 15/15 PASS。這些數字不代表 v3 規格已落地。
- 已補齊缺口（2026-11-28）：`diff_sheet_gen.py` 多角色 `--anchors-dir` 與 `SYS01.yaml` 已接通；`casting/master/` 8 項暫存／禁用殘留已 move-only 歸檔；共用 48kHz `audio_lib/`（6 條 roomtone＋S00 出鞘 Foley）已就位；`docs/PROP_REGISTRY.md` 與 `docs/LOCATION_REGISTRY.md` 已建立。

## 待 Creator 拍板（發布迴路的啟動鑰匙）

1. **Gate A3**：EP-01 劇本 v0.3.2 終判（組裝參考分 80/100、四閘全 PASS，待判讀）。
2. **正式帳號名稱／ID**（新帳號建立）。
3. **EP-01 開拍放行**（SYS-01 定妝已鎖；剩專屬聲線一個開拍前 Gate，規格已備妥待試聽拍板）。
4. 其他未決：范蠡現代姓名（暫定林既明、未入 Canon）；獨立 Reviewer 人選；OUTFIT-03 正面圖傷痕偏淡是否補修正版。

## 資產位置

- 二進位資產（定裝圖、成片、總表圖）不入 git：生產 VM `~/drama-line/`（casting/master、demo01、demo02、demo02_v2）與 Muse 工作區；清單見 `docs/ASSETS_MANIFEST.yaml`。
- 生產規格與紀錄以本 repo 為準（docs/＋docs/memos/＋tools/＋bible/）。

## 下一步（進行中）

EP-01 生產工作流與 agy 討論定案 → 2022–2026 時間線聖經草案 → SYS-01 定妝候選 → 連同 Gate A3 與帳號決策組成一次決策包呈 Creator。


## v3 工作流狀態（2026-11-30）

- `docs/production/WORKFLOW_V3.md`、`docs/production/STORYBOARD-SPEC-V3.md` 與 `docs/production/DESIGN-V15-AMENDMENT.md` 已整合進本分支。
- v3 規格要求五項冒煙測試：SM-LIP-1、SM-SCENE-1、SM-CARD-1、SM-BLOCK-1、SM-H3-PI；目前狀態為待執行／待驗證，不可標記 PASS。
- `preflight_gate.py` 尚需依 v3 §9 增修；完成前新增硬閘以人工檢查執行。
- EP-01 v1 封存為學習件；EP-01 v3 全面重製兼作 v3 試點，通過 QC-D 後才可把 v3 升為正式常規。

## Canon 修訂（2026-11-30）

- 范蠡：春秋時代本人直接肉身穿越，非轉世、附身或現代青年恢復前世記憶。
- 抵達時間：沿用 ADR-011 的 2022-11-30；四年現代生活前史需另行補齊並與劇本一致。
- AI：這個時代普及的系統；SYS-01 是擬人化呈現，不是獨立超自然存在。
- 分支整合：整合分支 `integration/muse-sync-20261130` 已透過 PR #6 合併回 `main`（2026-11-30）；後續 Canon 清理由獨立 PR 處理。
