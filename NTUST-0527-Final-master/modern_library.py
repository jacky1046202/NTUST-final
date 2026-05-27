import os
import json
import sys

class LibrarySystem:
    def __init__(self, data_file="books.json"):
        self.data_file = data_file
        # 使用 Dictionary 提升搜尋效能 O(1)，格式: {isbn: {"title": title, "status": status}}
        self.books = {}
        self._load_data()

    def _load_data(self):
        """讀取 JSON 檔案，加入強健的錯誤處理"""
        if not os.path.exists(self.data_file):
            return
            
        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                self.books = json.load(f)
        except json.JSONDecodeError:
            print("[警告] 資料檔格式損毀，將以空資料庫啟動。")
            self.books = {}
        except Exception as e:
            print(f"[錯誤] 讀取檔案時發生未預期錯誤: {e}")
            self.books = {}

    def _save_data(self):
        """將資料寫入 JSON 檔案"""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.books, f, ensure_ascii=False, indent=4)
            print("系統關閉")
        except Exception as e:
            print(f"[錯誤] 儲存檔案時失敗: {e}")

    def add_book(self, title, isbn, status):
        if isbn in self.books:
            print("ISBN Exist")
            return
        
        self.books[isbn] = {"title": title, "status": status}
        print("Success")

    def show_books(self):
        for isbn, info in self.books.items():
            print(f"書名: {info['title']}, ISBN: {isbn}, 狀態: {info['status']}")

    def borrow_book(self, target_isbn):
        book = self.books.get(target_isbn)
        if book:
            if book["status"] != "borrowed":
                book["status"] = "borrowed"
                print("Updated")
            else:
                print("Already Borrowed")
        else:
            # 相容舊版：舊版找不到時不輸出任何東西，若需提示可在此擴充
            pass

    def run(self):
        print("=== 圖書管理系統 v1.0 (Modern) ===")
        
        while True:
            try:
                op = input("> ").strip()
                if not op:
                    continue
                
                if op == "exit":
                    self._save_data()
                    break
                    
                elif op.startswith("add "):
                    raw = op[4:].split("/")
                    if len(raw) == 3:
                        self.add_book(title=raw[0], isbn=raw[1], status=raw[2])
                    else:
                        print("Format Error")
                        
                elif op == "show":
                    self.show_books()
                    
                elif op.startswith("borrow "):
                    target_isbn = op[7:].strip()
                    self.borrow_book(target_isbn)
                    
                else:
                    print("Unknown Command")
                    
            except (KeyboardInterrupt, EOFError):
                # 處理 Ctrl+C 或 Ctrl+D 意外中斷，確保資料落地
                print("\n檢測到強制中斷，正在儲存資料...")
                self._save_data()
                sys.exit(0)
            except Exception as e:
                print(f"[錯誤] 指令執行異常: {e}")

if __name__ == "__main__":
    app = LibrarySystem()
    app.run()