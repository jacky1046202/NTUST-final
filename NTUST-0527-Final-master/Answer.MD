# 台科大資管 Python 考試作答區

---

## 基本資料

**學號：** B11208064
**系級：** 資管系大二  
**姓名：** 莊涵幃

---

## 一、 原始碼分析報告 (Static Analysis) (共8小題，每小題3分，總共24分)

### 1.1 變數與邏輯對照表

| 原始變數名稱 | 代表意義 (Business Logic) | 建議修正名稱 |
|---|---|---|
| Q1 l1 (in load_proc) | 從資料檔 lib_data.txt 讀進來的「每一行原始文字紀錄」清單 | file_lines |
| Q2 d2 (in main) | 系統記憶體中的「書籍資料集合」 | books |
| Q3 c_res (in check) | 「檢查 ISBN 是否已存在」的查詢函式 | is_isbn_exists |

### 1.2 壞味道 (Code Smells) 診斷

請列出原程式碼中至少 5 個嚴重的設計問題，並說明為什麼不好：

- **Q1：變數與函式命名極度缺乏語意。** 使用 `d2`, `l1`, `c_res` 等無意義縮寫，資料夾鍵值也用了 `t`, `i`, `s`，當團隊接手維護時，需耗費大量時間推敲商業邏輯，容易改錯程式。
- **Q2：過度依賴全域變數 (Global Variables)。** `d2` 被 `load_proc`, `c_res`, 以及 `main` 直接讀取與修改，當程式規模變大時，狀態追蹤困難，且極度不利於撰寫單元測試。
- **Q3：檔案操作未使用 Context Manager (`with open()`)。** 程式中手動呼叫 `f = open()` 與 `f.close()`，若在處理過程中發生 Exception 跳出程式，檔案會遺漏關閉，可能造成資源外洩或檔案損毀。
- **Q4：缺乏完整的錯誤處理與防呆機制 (Error Handling)。** 字串切割如 `op[7:]` 或 `x.strip().split("@@")` 直接取用陣列索引，若使用者輸入格式錯誤或檔案結構損壞，會直接觸發 `IndexError` 導致系統崩潰。
- **Q5：違反單一職責原則 (God Function & Mixing Concerns)。** `main()` 囊括了 UI（輸入/輸出列印）、路由分派（解析指令）與商業邏輯（修改 `d2` 資料），使得程式極度耦合，應該將新增、借閱、存檔拆分成獨立的函式。

---

## 二、 Vibe-Coding 協作紀錄 (共6小題，每小題3分，總共18分)

請記錄你如何引導 GitHub Copilot 進行重構。
重構的要求，請根據題目卷以及你發現的 Code Smells 來進行。

### 2.1 關鍵 Prompt 紀錄

請貼出你對 AI 下達過最有效的 3 個 Prompt：

```log
Prompt A： 
  目標： 撰寫 `modern_library.py`。
  2. 要求： 透過 Prompt 引導 Copilot 完成以下改動：
      - 模組化： 將功能拆解為類別 (Class) 或多個函式 (Function)。
      - 格式升級： 捨棄原本的 `txt` 混亂分割格式，改用標準 `json` 格式儲存。
      - 強健性： 增加對使用者輸入與檔案讀取的錯誤處理 (Try-Except)。
      - 優化： 修正原程式每次新增資料都要開啟磁碟寫入的低效率行為。
Prompt B： 
  幫我分析在此檔案中的l1, d2, c_res的| 原始變數名稱 | 代表意義 (Business Logic) | 建議修正名稱 |
Prompt C：
  請確保解析 add 指令時，先剔除前綴，再針對剩餘字串嚴格使用 split('/') 切割，同時務必加上 if len(raw) == 3: 的檢查防護，確保輸入資料完整才寫入 Dictionary
```

### 2.2 AI 錯誤處理

1. AI 在撰寫過程中是否有出錯？（例如：漏寫了某個功能、語法錯誤）你是如何發現並請它修正的？
  有。初期我使用 Copilot 進行輔助開發時，除了遭遇本機環境設定的衝突外，AI 生成的程式碼始終無法完美解析專案特定的自訂輸入格式。後續透過 Prompt 進行整體重構時，雖然核心邏輯與強健性大幅提升，但仍發生了輸出檔案命名與預期規格不符的小失誤。我是透過實際餵入 test_input_data.txt 進行測試時比對 Question 發現這些問題的。針對邏輯錯誤，我透過精確的 Prompt 引導 AI 修正；針對單純的命名問題，我則直接手動介入修改程式碼以最大化效率。

2. 發現的問題： (範例：AI 漏掉了 exit 時要印出分類統計的功能)
  輸入格式解析異常：AI 無法穩定處理 add 標題/ISBN/狀態 這種混合空格與斜線的特殊字串格式，生成的程式碼經常缺乏對 split('/') 執行後的陣列長度進行邊界檢查，導致讀取測試資料時拋出 IndexError。

  輸出檔案與變數命名不符：AI 重構後的版本，預設將 JSON 儲存檔案命名為 lib_data.json，但專案實際要求的輸出檔名（或核心操作物件）應為 books 相關的命名。

3. 修正的對話： (範例：我告訴它「請在結束前迴圈遍歷 JSON 資料並計算分類總額」)
  針對輸入解析問題，我調整了 Prompt 給予更明確的防呆指示：「請確保解析 add 指令時，先剔除前綴，再針對剩餘字串嚴格使用 split('/') 切割，同時務必加上 if len(raw) == 3: 的檢查防護，確保輸入資料完整才寫入 Dictionary」。

    針對檔案命名問題，我告知 AI（並配合手動微調）：「請將負責寫入與讀取的 JSON 目標檔案名稱，由預設的 lib_data.json 修改為 books.json，確保與系統的預期輸出規格保持一致」。

---

## 三、 成果驗證與測試  (共2小題，每小題10分，總共20分)

確保你的 `modern_library.py` 功能正確。

### 3.1 測試結果驗證 (Terminal)

請貼上執行程式並輸入 show 後，顯示資料清單。(請從呼叫執行程式到結束程式完整的把操作對話複製到下框)

```log
=== 圖書管理系統 v1.0 (Modern) ===
> add 深入淺出Python/978001/available
Success
> add 資料結構理論/978002/available
Success
> add 演算法實作/978003/available
Success
> add 重複測試書/978001/available
ISBN Exist
> borrow 978002
Updated
> show
書名: 深入淺出Python, ISBN: 978001, 狀態: available
書名: 資料結構理論, ISBN: 978002, 狀態: borrowed
書名: 演算法實作, ISBN: 978003, 狀態: available
> exit
系統關閉

```

### 3.2 產出的資料檔案格式

請貼上重構後生成的 `books.json` 前幾行內容：

```json
[
  {
    "978001": {
        "title": "深入淺出Python",
        "status": "available"
    },
    "978002": {
        "title": "資料結構理論",
        "status": "borrowed"
    },
    "978003": {
        "title": "演算法實作",
        "status": "available"
    }
  }
]
```

---

## 四、 Git 提交紀錄 (Commit History)  (共2小題，總共13分)

### 4.1. 請執行 `git log --oneline` 並將 Commit 紀錄貼在此處，以證明你的開發流程(此小題6分)


```log
# 請在此處貼上 git log 內容
e89091f (HEAD -> main, origin/main) create modern_library
1e82a31 first commit
```

### 4.2. GitHub Repository 連結(此小題7分)

將專案推送到 GitHub (Public) 若提交到 Private 連結不給分。 請設定 Repository 名稱為 `學號-0527-Final` Ex: B11526748-0527-Final **請用 - 不是 _**

```log
# 請貼上你的 Repo 網址
https://github.com/jacky1046202/B11208064-0527-Final/blob/main/NTUST-0527-Final-master/Answer.MD
```

希望這兩份 Markdown 格式能幫你省下不少排版時間！祝你的考試順利舉行！

最後請保留整份專案資料夾歐！
