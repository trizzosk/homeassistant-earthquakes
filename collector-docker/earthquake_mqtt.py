import requests
import json
import time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

# ---------------- CONFIG ----------------
MQTT_BROKER = "192.168.256.256"
MQTT_PORT = 1883
MQTT_USER = "USER"
MQTT_PWD = "CHANGE_ME"

BASE_TOPIC = "homeassistant/sensor/earthquake"
DISCOVERY_TOPIC = f"{BASE_TOPIC}/magnitude/config"
STATE_TOPIC = f"{BASE_TOPIC}/magnitude/state"
ATTR_TOPIC = f"{BASE_TOPIC}/magnitude/attributes"
AVAIL_TOPIC = f"{BASE_TOPIC}/availability"

LAT = 48.1486
LON = 17.1077
RADIUS_KM = 100
MIN_MAG = 0.0
INTERVAL = 60
# ---------------------------------------

client = mqtt.Client()

# Onece your broker does not require auth, remove next 2 lines
client.username = MQTT_USER
client.password = MQTT_PWD

client.will_set(AVAIL_TOPIC, "online", retain=True)
client.connect(MQTT_BROKER, MQTT_PORT)

# ---- MQTT DISCOVERY ----
discovery_payload = {
    "name": "Earthquake Magnitude",
    "state_topic": STATE_TOPIC,
    "json_attributes_topic": ATTR_TOPIC,
    "availability_topic": AVAIL_TOPIC,
    "payload_available": "online",
    "payload_not_available": "offline",
    "unit_of_measurement": "M",
    "state_class": "measurement",
    "value_template": "{{ value | float }}",
    "unique_id": "earthquake_magnitude_01",
    "icon": "mdi:pulse",
    "device": {
        "identifiers": ["earthquake_sensor"],
        "name": "Earthquake Monitor",
        "manufacturer": "USGS",
        "model": "Earthquake API"
    }
}

client.publish(DISCOVERY_TOPIC, json.dumps(discovery_payload), retain=True)
client.publish(AVAIL_TOPIC, "online", retain=True)

# ---- FETCH FUNCTION ----
def fetch_earthquakes():
    url = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query?"
        "format=geojson"
        f"&latitude={LAT}&longitude={LON}"
        f"&maxradiuskm={RADIUS_KM}"
        f"&minmagnitude={MIN_MAG}"
        "&orderby=time"
    )

    r = requests.get(url, timeout=10)
    data = r.json()

    return data["features"]

# ---- MAIN LOOP ----
while True:
    features = fetch_earthquakes()

    if features:
    	# Pick the most recent earthquake
        latest_eq = features[0]
        mag = latest_eq["properties"]["mag"]
        eq_time_ms = latest_eq["properties"]["time"]
        eq_time = datetime.fromtimestamp(eq_time_ms / 1000, tz=timezone.utc).isoformat()

        print(f"Date of last earthquake: {eq_time}")
        print(f"Magnitute: {mag}")

        # Attributes for HA
        attrs = {
            "event_count": len(features),
            "last_earthquake_time": eq_time
        }

        client.publish(STATE_TOPIC, mag, retain=True)
        client.publish(ATTR_TOPIC, json.dumps(attrs), retain=True)

    time.sleep(INTERVAL)
