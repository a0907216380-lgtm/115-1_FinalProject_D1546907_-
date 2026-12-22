# Q2 怎麼規劃完成

## 1. 系統資料流
DHT11 量測（`esp32/main.py`）→ Wi-Fi / MQTT 傳送（QoS 1）→ Broker（`mqtt.clearsky.idv.tw:8883`）→ Python（`src/main.py`、`src/storage.py`）門檻判斷與持久化（`data/latest.json` / CSV）→ Node-RED 儀表板顯示與蜂鳴器告警控制

## 2. 分工與時程（2026-12-23 17:00 截止）

### 2-1 定情境與通訊規格
- 完成 Q1 使用者故事、MVP 與未來工作取捨
- 繪製系統與網路架構圖（`docs/architecture.png`）
- 定義 Topic、JSON 欄位、QoS、Retain 與斷線失效處理（`docs/topics.md`）

### 2-2 接線與跑通 ESP32
- 完成接線並繪製爆炸圖（`docs/exploded_view.png`）
- 確認 `esp32/main.py` 與 `esp32/wifi_config.example.py`（無硬寫帳密）
- 驗證正常上報 JSON、接收指令控制蜂鳴器、感測器讀取失敗不當機

### 2-3 Node-RED 與 Dashboard
- 訂閱 Topic 接出至少一張 chart 或 gauge 與告警顯示
- 匯出 `node-red/flow.json` 備份並確認無明文密碼

### 2-4 Python 程式與 GitHub 紀錄
- 於 `src/` 建立 `uv` 環境（`pyproject.toml`、`uv.lock`），拆成多模組並含 `if __name__ == "__main__":`
- 完成 CLI 驗證、精度控制、遞迴函式、容器與 `try/except` 存檔
- 分批 commit（至少 5 次）並推送至 GitHub，跑完 Q5 測試案例

### 2-5 簡報
簡報製作

### 2-6 錄影與打包
錄影

## 3. 功能取捨（MVP vs. 未來工作）
- **MVP（本次必做）**：單節點溫濕度採集、MQTT 即時傳輸、門檻告警、Node-RED 儀表板、最新快照留存與斷線重連保護。
- **未來工作（暫不納入）**：多節點 Mesh／跨網段雲端同步、歷史資料庫與報表匯出、Line/Email 推播、OTA 韌體更新；理由：先確保核心鏈路穩定可重現，避免範圍膨脹拖垮交件時程。

# Q3 需要哪些裝置

## 爆炸圖
看exploded_view.png

## 硬體清單與接線表
| 元件 | 型號 / 數量 | 元件腳位 | ESP32 腳位 | 電壓 | 備註 |
| :--- | :--- | :--- | :--- | :---: | :--- |
| 微控制器 | ESP32 開發板 × 1 | VIN / GND / 3V3 | — | 5V 輸入 / 3.3V 輸出 | 執行 `esp32/main.py` |
| 溫濕度感測器 | DHT11 × 1 | VCC / DATA / GND | 3V3 / GPIO4 / GND | 3.3V | 依模組規格搭配 10kΩ 上拉電阻 |
| 告警致動器 | 無源蜂鳴器 × 1 | VCC / I/O / GND | 3V3 / GPIO5 / GND | 3.3V | PWM 驅動，接收 `cmd` 觸發 |
| 連接與供電 | 麵包板 × 1、杜邦線、USB 線 × 1 | — | VIN / GND | 5V | 無外殼配置，以實際接線核對 |

# Q4.1 網路通訊怎麼設計

## 網路架構鏈路
ESP32 → Wi-Fi / 熱點 → TLS (Port 8883) → MQTT Broker (`mqtt.clearsky.idv.tw`) → Python (`src/`) / Node-RED (`node-red/flow.json`) → 瀏覽器
