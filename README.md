# 1. 宿舍發霉預警系統
因為濕度太高容易發霉，本裝置在偵測到濕度高於設定門檻時會觸發蜂鳴器告警並記錄資料，方便及早除濕或通風。

## 2. 解決的情境（使用者故事）
身為宿舍住宿生或家庭成員，我希望在房間或存放物品的環境濕度超過 70% 時收到提醒，因為食物有時尚未拆封也未過期卻因濕氣過重而發霉，光靠目測或保存期限無法及早防範。(我當初老媽叫我帶月餅來學校就發生這件事)

## 3. 硬體清單（Bill of Materials）與接線表
| 元件 | 型號 / 數量 | 元件腳位 | ESP32 腳位 | 電壓 | 備註 |
| :--- | :--- | :--- | :--- | :---: | :--- |
| 微控制器 | ESP32 開發板 × 1 | VIN / GND / 3V3 | — | 5V 輸入 / 3.3V 輸出 | 執行 `esp32/main.py`（設定參考 `esp32/wifi_config.example.py`） |
| 溫濕度感測器 | DHT11 × 1 | VCC / DATA / GND | 3V3 / GPIO4 / GND | 3.3V | 建議依模組規格搭配 10kΩ 上拉電阻 |
| 告警致動器 | 無源蜂鳴器 × 1 | VCC / I/O / GND | 3V3 / GPIO5 / GND | 3.3V | PWM 驅動，可由控制指令觸發或靜音 |
| 連接與供電 | 麵包板 × 1、杜邦線 × 6、USB 線 × 1 | — | VIN / GND | 5V | 依實際接線與供電狀態核對 |

## 4. 系統架構圖、裝置爆炸圖
- 裝置爆炸圖：`docs/exploded_view.png`
  ![裝置爆炸圖](docs/exploded_view.png)
- 系統架構圖：`docs/architecture.png`
  ![系統架構圖](docs/system.png)
  - 通訊鏈路：ESP32 → Wi-Fi / 熱點 → TLS (Port 8883) → MQTT Broker (`mqtt.clearsky.idv.tw`) → Python (`src/`) / Node-RED (`node-red/flow.json`)

## 5. MQTT Topic 規劃表
| Topic | 方向 | Payload 範例 | QoS | Retain | 說明 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `D1546907/aita/esp32/dht11` | ESP32 → Broker | `{"device":"D1546907","t":25,"h":71,"alarm":true,"muted":false}` | 1 | 否 | 定期上報溫濕度與告警狀態 |
| `D1546907/aita/esp32/cmd` | 控制端 → ESP32 | `buzzer_on` / `mute` | 1 | 否 | 遠端控制蜂鳴器或靜音 |
| `D1546907/aita/esp32/status` | ESP32 → Broker | `online` / `offline` | 1 | 是 | 裝置在線狀態與遺囑（LWT） |

## 6. uv 環境與執行步驟
1. cd src
2. uv sync
3. uv run python main.py

### 模組說明
- src/storage.py：遞迴展開巢狀 JSON（含終止條件）、with open 寫入 CSV/JSON、try/except 例外處理
- src/main.py：CLI 門檻驗證、MQTT 訂閱/發布、批次統計與 if __name__ == "__main__":

## 7. 已知問題與未來工作
### 已知問題 
- 個人能力不除
- 時間有限
### 未來工作
多節點 Mesh／跨網段雲端同步、歷史資料庫與報表匯出、Line/Email 推播、OTA 韌體更新；理由：先確保核心鏈路穩定可重現，避免範圍膨脹拖垮交件時程

## 8.  參考資料與 AI 使用聲明
### 參考資料
課堂講義、YT教學

### AI 使用聲明
生成圖片、對初稿進行優化、指導不熟悉之操作及程式、提案建議、幫忙除錯

