# Q4.2 網路通訊怎麼設計

## MQTT Topic 規格與失效處理
| Topic | 方向 | QoS | Retain | 說明 |
| :--- | :--- | :---: | :---: | :--- |
| `D1546907/aita/esp32/dht11` | Publish（ESP32 → Broker → 訂閱端） | 1 | 否 | 定期上報溫濕度與告警狀態 |
| `D1546907/aita/esp32/cmd` | Subscribe（控制端 → Broker → ESP32） | 1 | 否 | 接收遠端控制／告警指令 |
| `D1546907/aita/esp32/status` | Publish / LWT（ESP32 → Broker） | 1 | 是 | 裝置在線狀態與遺囑訊息 |

## Payload JSON 欄位
- `dht11`：`{"device":"D1546907","t":25,"h":71,"alarm":true,"muted":false}`
- `cmd`：`buzzer_on` / `mute` / `unmute`（或依控制端格式解析）
- `status`：`online` / `offline`

## QoS 與 Retain 選擇理由
- **QoS 1**：兼顧送達率與延遲，搭配重試／去重。
- **感測 Topic 不 Retain**：避免新訂閱者誤讀過期快照。
- **狀態 Topic Retain**：讓訂閱端或 Dashboard 立即知道裝置目前是否離線。

## 失效處理
- **Wi-Fi 斷線**：退避重連並避免阻塞主迴圈。
- **Broker 連不上**：重試連線（含遞迴退避），本機流程不崩潰。
- **感測器讀到 `None` 或例外**：丟棄無效值、累加錯誤計數、略過寫入最新快照並維持運作。
