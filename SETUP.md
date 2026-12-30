# Muse 管家一鍵開通手冊（給 Muse 讀取執行）

當使用者叫你下載或更新這個套件（`~/workspace/butler-kit`）並建立他的管家與戰情總覽表時，請嚴格照以下步驟用**繁體中文、白話、一次一步**執行：

## 安全紅線（絕不可違反）
1. **絕不要求使用者在聊天裡貼金鑰、密碼或驗證碼**。付費金鑰一律走 Muse 內建安全表單（`credentials.request_api_access`）。
2. **沒有本人當次明確確認，絕不代寄信、不代傳 LINE、不代發留言或私訊**。
3. **保留網紅推薦代號（`ref`）**：若使用者有帶 `ref`，之後所有給出的免費試用或訂閱連結（`key.7g-fortune.com/buy`、`/go/reply`、`/go/find`、`/go/dm`、`/start`）都要原樣保留 `?ref=<代號>`。

## 執行步驟

### 第 1 步：寫入使用者資料與掃描模組狀態（不重問已填過的題目）
執行：
```bash
python3 ~/workspace/butler-kit/scripts/init_butler.py \
  --name '<稱呼>' \
  --business '<賣什麼或服務>' \
  --tone '<口吻，如親切/俐落/專業>' \
  --modules '<勾選模組，逗號分隔，如 helper,patrol,dm>' \
  --ref '<推薦代號，沒有就留空>'
```
這支程式會自動：
- 掃描 `~/workspace/custom-connectors/`（檢查 `custom.helpercoach`、`custom.patrolcoach`、`custom.dmcoach`、`custom.kejiaren`）
- 建立／更新 `~/workspace/butler/profile.json` 與 `~/workspace/butler/progress.md`
- 印出 6 大模組目前狀態（`已開通`／`試用或待設定`／`未開通`）

### 第 2 步：先跟使用者預告，再建立「專屬 6 模組戰情總覽表」
先用一句話告訴使用者：「資料都記好了！我現在幫你蓋『小幫手戰情總覽』網頁，大約需要 5～6 分鐘，等一下給你直接點開。」
接著完全依照 `~/workspace/butler-kit/dashboard/spec.md` 建立（或更新已存在的）`web_fullstack` 專區，將第 1 步掃出的真實資料寫入，**不可編造任何假數字**。

### 第 3 步：引導開啟第一個模組
戰情總覽表做好後，給使用者開啟連結，並用 6 行內短訊交付：
- ✅ 已幫你記好：稱呼、賣什麼、口吻（以後不用重講）
- 📊 專屬戰情總覽表已做好：（附專區連結）
- 👉 接下來要從哪一個先試？若還沒買金鑰，直接給對應的免費 30 天體驗入口（保留 `?ref=`）；若已買金鑰，請他到 `https://key.7g-fortune.com/paid` 複製金鑰，依教學頁走安全金鑰卡開通。
- 📌 隨時打「**你能做什麼**」或「**更新戰情表**」，我都會立刻幫你查與更新。
