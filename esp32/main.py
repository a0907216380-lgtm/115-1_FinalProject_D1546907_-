import json
import time
import dht
import network
from machine import Pin, PWM
from umqtt.simple import MQTTClient


WIFI_SSID = "Jerry"
WIFI_PASSWORD = "88888888"


MQTT_HOST = "mqtt.clearsky.idv.tw"
MQTT_PORT = 8883
MQTT_USER = "aita"
MQTT_PASSWORD = "AITAb109" 
MQTT_CLIENT_ID = "D1546907"

TOPIC_DHT = b"D1546907/aita/esp32/dht11"
TOPIC_CMD = b"D1546907/aita/esp32/cmd"
TOPIC_STATUS = b"D1546907/aita/esp32/status"

HUMIDITY_THRESHOLD = 70.0
PUBLISH_INTERVAL = 10

sensor = dht.DHT11(Pin(4))
buzzer = PWM(Pin(5))
buzzer.duty(0)
muted = False


def beep_alarm():
    if muted:
        buzzer.duty(0)
        return
    for freq in (1000, 600, 1000):
        buzzer.freq(freq)
        buzzer.duty(512)
        time.sleep(0.15)
    buzzer.duty(0)


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        return wlan
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)
    for _ in range(30):
        if wlan.isconnected():
            break
        time.sleep(0.5)
    return wlan


def on_mqtt_message(topic, msg):
    global muted
    cmd = msg.decode().strip().lower()
    if cmd == "buzzer_on":
        muted = False
        beep_alarm()
    elif cmd in ("buzzer_off", "mute"):
        muted = True
        buzzer.duty(0)
    elif cmd == "unmute":
        muted = False


def connect_mqtt():
    client = MQTTClient(
        client_id=MQTT_CLIENT_ID,
        server=MQTT_HOST,
        port=MQTT_PORT,
        user=MQTT_USER,
        password=MQTT_PASSWORD,
        keepalive=60,
        ssl=True,
    )
    client.set_last_will(TOPIC_STATUS, b"offline", retain=True, qos=1)
    client.set_callback(on_mqtt_message)
    client.connect()
    client.publish(TOPIC_STATUS, b"online", retain=True, qos=1)
    client.subscribe(TOPIC_CMD, qos=1)
    return client


def main():
    wlan = connect_wifi()
    if not wlan.isconnected():
        print("Wi-Fi 連線失敗，請檢查 Jerry 熱點")
        return

    client = None
    last_pub = 0

    while True:
        try:
            if client is None:
                client = connect_mqtt()
                print("MQTT 已連線")

            client.check_msg()

            now = time.time()
            if now - last_pub >= PUBLISH_INTERVAL:
                last_pub = now
                try:
                    sensor.measure()
                    temp = sensor.temperature()
                    hum = sensor.humidity()
                    alarm = hum > HUMIDITY_THRESHOLD
                    payload = json.dumps({
                        "device": "D1546907",
                        "t": temp,
                        "h": hum,
                        "alarm": alarm,
                        "muted": muted,
                    })
                    client.publish(TOPIC_DHT, payload.encode(), qos=1)
                    print("已發布:", payload)
                    if alarm:
                        beep_alarm()
                except OSError as e:
                    print("DHT11 讀取失敗:", e)
                    buzzer.duty(0)

        except Exception as e:
            print("MQTT 斷線或錯誤，稍後重連:", e)
            buzzer.duty(0)
            client = None
            time.sleep(3)

        time.sleep(0.2)


if __name__ == "__main__":
    main()

