# Muse 分支整合紀錄｜2026-11-30

## 整合目標
把 Muse 最近分散在多個 `agy/*` 分支的製作、角色、資產、工作流與 Agent Skills 文件整合到單一候選版本，並把 Creator 最新確認的故事 Canon 同步至主文件。

## 整合策略
- 整合分支：`integration/muse-sync-20261130`
- 基底：`agy/skills-phase1-20261128`（此分支已包含 production-system-sync、asset-prod、SYS-01 顯現定調等較早提交）。
- 不直接覆寫 `main`；所有內容先經整合分支與 PR 檢視。
- 二進位定妝照、影片與私人來源照片仍不提交 Git。

## 已納入的 Muse 分支／PR

| 來源 | 內容 | 整合方式 |
|---|---|---|
| `agy/asset-prod-v24-sm8-20261128` | 資產聖經、場景／道具登記、v2.4 分鏡、DEMO-02 QC 與製作紀錄 | 作為 skills 分支的祖先內容納入 |
| `agy/production-system-sync-20261128` | 專案狀態、資產 manifest、製作系統同步紀錄 | 作為基底祖先內容納入 |
| `agy/sys01-manifestation-direction-20261128` | SYS-01 平視、半透明、以剪輯切入為主的導演定調與 preflight 修訂 | 作為基底祖先內容納入 |
| `agy/skills-phase1-20261128` | 6 組 Agent Skills、模板、QC 與同步規範 | 整合分支基底 |
| PR #1 `agy/workflow-v3-20261130` | WORKFLOW v3、STORYBOARD SPEC v3、DESIGN v1.5 amendment | 已合併至整合分支 |
| PR #2 `agy/fanli-aliveness-v1` | 范蠡活人感與角色簽名規格 | 已合併至整合分支 |
| PR #3 `agy/hit-structure-v1` | 短劇高留存結構框架 | 已合併至整合分支 |
| PR #4 `agy/workflow-opt-v1` | 時事轉劇本、EP-001 與工作流優化草案 | 已合併；明確保留為草案，不取代正式工作流 |
| PR #5 `agy/master-face-v1` | Master face 決策與服裝登記 | 已合併；私人原始照片與二進位資產不入 Git |

補充：`agy/voice-lock-v1` 的 `bible/voices/FANLI.yaml` 與已納入的資產分支內容一致，已核對聲線 ID、模型與參數相同，不需再重複合併。

## Creator 最新 Canon 同步

1. 范蠡是春秋時代本人直接肉身穿越到現代，不是轉世、附身或現代青年恢復前世記憶。
2. 抵達時間沿用 ADR-011 已記錄的 2022-11-30；2022–2026 是現代生活與觀察前史，不得寫成 2026 才首次抵達。
3. AI 就是這個時代普及的系統；人人都能使用 AI，范蠡沒有獨占模型或隱藏權限。
4. SYS-01 是 AI 的擬人化／具現化敘事呈現，不是另一個超自然生命。
5. 范蠡與 SYS-01 是互相校正的搭檔；AI 可以反駁范蠡，范蠡也要檢驗 AI 的資料與推論。

已同步文件：
- `docs/CANON.md`
- `docs/AI_SYSTEM_DESIGN.md`
- `docs/FAN_LI_PERSONA.md`
- `docs/OPENING_ARC_001.md`
- `docs/SEASON_1_STORY_ENGINE.md`
- `examples/story-scenes/CHAPTER-001-AWAKENING.md`
- `docs/production/WORKFLOW_V3.md`
- `docs/DECISIONS.md`（新增 ADR-013、ADR-014）
- `README.md`
- `docs/PROJECT_STATUS.md`

## 必須保留的歷史文件與待修正區

- `docs/memos/DRYRUN_EP01_ARRIVAL_V032.md` 是舊版 dry-run 記錄，不可當作最新 Canon；若其內容與直接肉身穿越設定衝突，應在後續修訂中標註 SUPERSEDED，而不是抹除歷史紀錄。
- 舊版故事草稿、示範場景與公開內容可能仍有「轉世／青年身體」字樣；本次先同步核心 Canon 與開局主文件，後續需逐檔掃描並標註過期稿。
- 2022–2026 四年間的居留方式、身份、生活軌跡與資金來源仍待創作者設計，不可由 Agent 自行補成既定事實。
- SYS-01 的外觀／投影技術規格可以保留；其「具現化」只代表戲劇視覺化，不得被寫成 AI 獨立生命或主角獨占能力。

## 生產狀態與風險

- DEMO-02 v2 的三道 QC 與成片驗收，是已完成的 v2 實證；不能當成 v3 已驗證。
- v3 五項冒煙測試仍待執行：SM-LIP-1、SM-SCENE-1、SM-CARD-1、SM-BLOCK-1、SM-H3-PI。
- `preflight_gate.py` 尚需依 STORYBOARD SPEC v3 §9 增修；未完成前新增硬閘需人工檢查。
- EP-01 v1 封存；EP-01 v3 重製兼作 v3 試點，須通過 QC-D 才能把 v3 升為正式常規。
- 本分支目前比 `main` 領先 31 個 commits，未落後 main；整合 PR 建立後仍需檢查 GitHub 合併狀態與 CI。

## 下一步
1. 逐檔掃描舊草稿中的轉世／現代青年設定，保留歷史版本但標註過期。
2. 補齊 2022–2026 時間線聖經。
3. 執行 v3 五項冒煙測試與 preflight gate v3 patch。
4. **已完成：** PR #6（整合分支 → `main`）於 2026-11-30 成功合併，merge commit `6bc72d98ddff97b3ef92180b4b366607c0c4f4c2`。\n5. 進行後續 Canon 殘留用語清理，並逐檔標註歷史草稿與現行規格的優先關係。
