# Muse 小幫手管家套件（公開版 `muse-butler-kit`）

這是 [Muse 小幫手](https://key.7g-fortune.com/buy) 給 Muse 雲端助理直接下載執行的公開工具包，用來：
1. **一鍵建檔**：把客人填好的基本資料、勾選模組與推薦代號寫進 `~/workspace/butler/`，不用反覆問答。
2. **生成專屬 6 模組戰情總覽表**：照 `dashboard/spec.md` 建立可持續更新的 `web_fullstack` 專區。
3. **掃描已開通模組**：自動檢查本機 `~/workspace/custom-connectors/`，分出 ✅ 已開通／🛠️ 待補設定／🔒 還沒開通。
4. **視覺化流程畫布**：`flow-canvas/index.html` 可直接在瀏覽器設定 IG 留言自動私訊流程並匯出 `campaign.json`。

> 注意：本公開庫不含任何付費核心技能（`SKILL.md`、`line.mjs`、`flow.py`）與個人資料。已訂閱付費模組的買家，仍由 Muse 透過安全金鑰卡（`credentials.request_api_access`）向授權伺服器 `key.7g-fortune.com` 取得。
