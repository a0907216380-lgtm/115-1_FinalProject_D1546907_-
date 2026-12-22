# 115-1 Final Project (D1546907 郭宏傑)

## uv 環境與執行步驟
1. cd src
2. uv sync
3. uv run python main.py

## 模組說明
- src/storage.py：遞迴展開巢狀 JSON（含終止條件）、with open 寫入 CSV/JSON、try/except 例外處理
- src/main.py：CLI 門檻驗證、MQTT 訂閱/發布、批次統計與 if __name__ == "__main__":
