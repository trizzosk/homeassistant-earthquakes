# Collecting Earthquakes data using Home Assistant
Simple guide on how to collect earthquake data from USGS API and present them in Home Assistant dashboad.

# Idea

Recent earthquake (february 2026 in Slovakia) gave me an idea - collect data, have a history of events in my region.

# Architecture

One docker running python script, looping and submitting collected data to MQTT running on Home Assistant. Simple MQTT sensors in MQTT using templates. That's it.

# Components

Docker
Python (paho-mqtt, requests)
MQTT
Home Assistant
USGS integration

# Screenshot

![Dashboard in Home Assistant](<images/Screenshot 2026-02-22 at 18.22.48.png>)

# Basic setup

Place files from `./collector-docker` to whatever location on any linux machine. I haven't tested this on `WSL` or `Proxmox`. In my case this runs on my raspberry 5 where also other containers are running (wiki, grafana).

Container itself is simple - runs python script which fetches data from the `USGS` API, tranform and post it to MQTT.

Everything is configurable, see config section in `earthquake_mqtt.py` file:

```python
# ---------------- CONFIG ----------------
MQTT_BROKER = "broker_ip"
MQTT_PORT = 1883
MQTT_USER = "USERNAME"
MQTT_PWD = "CHANGE_ME"

BASE_TOPIC = "homeassistant/sensor/earthquake"
DISCOVERY_TOPIC = f"{BASE_TOPIC}/magnitude/config"
STATE_TOPIC = f"{BASE_TOPIC}/magnitude/state"
ATTR_TOPIC = f"{BASE_TOPIC}/magnitude/attributes"
AVAIL_TOPIC = f"{BASE_TOPIC}/availability"

LAT = 0.0
LON = 0.0
RADIUS_KM = 100
MIN_MAG = 0.0
INTERVAL = 60
# ---------------------------------------
```

The most important is to adjust `LAT` and `LON` variables.

>**Note:**
>In case when your `MQTT` broker does not require authentication remove following lines in `earthquake_mqtt.py`:
>```python
>client.username = MQTT_USER
>client.password = MQTT_PWD
>```

## Adjusting `docker-compose.yml` file

If needed, change values in the `docker-compose.yml` - at least `MQTT_BROKER` address:

```yaml
services:
  earthquake-mqtt:
    container_name: earthquake-mqtt
    restart: unless-stopped
    build: .
    environment:
      MQTT_BROKER: 192.168.256.256
    networks:
      - mqtt

networks:
  mqtt:
    external: true
```

>**Note:**
>When running the container using `docker compose up -d`, and getting error about uknown network, create the network manually running following command:
>```shell
>docker network create mqtt
>```

## Running container

Very simple:

```shell
docker compose up -d
```

If you are using `Portainer` (like me), you will immediately see the running container. You can check if it works - show logs from the container (using `Portainer`) or manually:

```shell
docker logs -f -n 100 CONTAINER_ID
```

You wil find your `CONTAINER_ID` using `docker ps -a` command:

![CONTAINER_ID](<images/Screenshot 2026-02-22 at 18.40.45.png>)

# Home Assistant config

Since the `earthquake_mqtt.py` is posting data using full MQTT schema for Home Assistant, the sensor is auto discovered. 

Manually - I setup entity to show the date and time of the last event. Here is the adjustment needed to be added to your `configuration.yml`:

```yaml
mqtt:
  sensor:
    - name: "Last Earthquake"
      unique_id: "last_quake_time_formatted1"
      state_topic: "homeassistant/sensor/earthquake/magnitude/attributes"
      value_template: "{{ as_timestamp(value_json.last_earthquake_time) | timestamp_custom()}}"
      payload_available: "online"
      payload_not_available: "offline"
      availability_topic: "homeassistant/sensor/earthquake/availability"
```

After this, restart of the Home Assistant is required. Finally, you can add both entities to your dashboard.

# Disclaimer

This guide is provided as it is. I am not responsible for damaging your Home Assistant setup. Everything can be done easily, I am not perfect, so any optimizations are welcome. For me - it just works.
<br>&nbsp;