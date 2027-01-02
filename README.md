# Muse 小幫手管家套件（公開版 `muse-butler-kit`）

這是 [Muse 小幫手](https://key.7g-fortune.com/buy) 給 Muse 雲端助理閱讀的公開手冊。**本庫只有純文字規格檔（Markdown）與一份沒有程式碼的靜態範例頁，不含任何可執行程式。**

1. `SETUP.md`：讓 Muse 用內建檔案工具記下客人資料（`~/workspace/butler/`），不用反覆問答。
2. `dashboard/spec.md`：讓 Muse 建立可持續更新的「小幫手戰情總覽」`web_fullstack` 專區，分兩個分頁：「6 模組管家」看各模組開通狀態；「多線影音戰情」看每條影片線（節目／帳號）的 6 關進度，異常紅黃燈自動置頂，附一鍵複製貼給 Muse 的指令。
3. `dashboard/preview_sample.html`：用虛構店家「咖啡店老闆」做的靜態範例頁，純 HTML＋CSS、沒有任何程式碼，只供看效果與截圖，Muse 建專區時不用下載它。

想先拉 IG 留言自動私訊流程，請用線上流程畫布：<https://key.7g-fortune.com/flow>

> 注意：本公開庫不含任何付費核心技能（`SKILL.md`、`line.mjs`、`flow.py`）與個人資料。已訂閱付費模組的買家，仍由 Muse 透過安全金鑰卡（`credentials.request_api_access`）向授權伺服器 `key.7g-fortune.com` 取得。
