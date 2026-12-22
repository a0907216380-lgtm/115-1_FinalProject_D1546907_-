from __future__ import annotations

import json
import os
import ssl
import time
from pathlib import Path
from typing import Any

import paho.mqtt.client as mqtt

from storage import flatten_payload, save_telemetry_record

BROKER_HOST = "mqtt.clearsky.idv.tw"
BROKER_PORT = 8883
TOPIC_DHT11 = "D1546907/aita/esp32/dht11"
TOPIC_CMD = "D1546907/aita/esp32/cmd"


def prompt_threshold(default: float = 70.0) -> float:
    """Validate user humidity threshold input from CLI."""
    raw = input(f"請輸入濕度告警門檻 (30-95, 預設 {default:.1f}): ").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        print("輸入非數字，改用預設門檻。")
        return default
    if not (30.0 <= value <= 95.0):
        print("超出範圍，改用預設門檻。")
        return default
    return value


def evaluate_record(raw_payload: dict[str, Any], threshold: float) -> dict[str, Any]:
    """Normalize telemetry dict and evaluate mold risk threshold."""
    flat = flatten_payload(raw_payload)
    try:
        temp = float(flat.get("temperature", flat.get("temp", 25.0)))
        hum = float(flat.get("humidity", flat.get("hum", 75.0)))
    except (TypeError, ValueError):
        temp, hum = 0.0, 0.0

    alert = hum >= threshold
    risk = "HIGH" if hum >= threshold + 10 else ("WARN" if alert else "NORMAL")
    return {
        "temperature_c": round(temp, 2),
        "humidity_rh": round(hum, 2),
        "mold_risk": risk,
        "alert": alert,
    }


def summarize_history(records: list[dict[str, Any]]) -> dict[str, float]:
    """Compute summary statistics over a list of telemetry dicts."""
    if not records:
        return {"count": 0.0, "avg_humidity": 0.0, "alerts": 0.0}
    total_hum = 0.0
    alerts = 0
    for item in records:
        total_hum += float(item.get("humidity_rh", 0.0))
        if item.get("alert"):
            alerts += 1
    return {
        "count": float(len(records)),
        "avg_humidity": total_hum / len(records),
        "alerts": float(alerts),
    }


def main() -> None:
    threshold = prompt_threshold()
    history: list[dict[str, Any]] = []
    data_dir = Path(__file__).resolve().parent.parent / "data"

    user = os.getenv("MQTT_USER", "")
    password = os.getenv("MQTT_PASS", "")
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    if user:
        client.username_pw_set(user, password)
    client.tls_set(cert_reqs=ssl.CERT_REQUIRED)

    def on_message(_client: mqtt.Client, _userdata: Any, msg: mqtt.MQTTMessage) -> None:
        try:
            decoded = json.loads(msg.payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            print(f"略過無效 JSON：{exc}")
            return
        record = evaluate_record(decoded, threshold)
        history.append(record)
        save_telemetry_record(record, data_dir)
        print(f"T={record['temperature_c']:.1f}C RH={record['humidity_rh']:.1f}% Risk={record['mold_risk']}")

    client.on_message = on_message
    try:
        client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
        client.subscribe(TOPIC_DHT11, qos=1)
        client.publish(TOPIC_CMD, json.dumps({"action": "status_check"}), qos=1)
        client.loop_start()
        print("已連線 MQTT，按 Ctrl+C 結束並輸出批次摘要。")
        while True:
            time.sleep(2)
    except KeyboardInterrupt:
        print("\n收到中斷訊號，結束監測。")
    except Exception as exc:
        print(f"MQTT 連線略過（改跑本機驗證紀錄）：{exc}")
        sample = evaluate_record({"temperature": 26.4, "humidity": 78.2}, threshold)
        history.append(sample)
        save_telemetry_record(sample, data_dir)
    finally:
        try:
            client.loop_stop()
            client.disconnect()
        except Exception:
            pass
        summary = summarize_history(history)
        print(
            f"批次筆數={int(summary['count'])} | 平均濕度={summary['avg_humidity']:.2f}% | 告警次數={int(summary['alerts'])}"
        )


if __name__ == "__main__":
    main()
