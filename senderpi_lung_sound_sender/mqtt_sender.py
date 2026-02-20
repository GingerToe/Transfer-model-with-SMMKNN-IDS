import paho.mqtt.client as mqtt
import glob
import time
import os

BROKER_IP = "192.168.100.20"
PORT = 1883
TOPIC = "lung/audio"

WAV_FOLDER = "/home/senderpi/lung_sound_sender/sent_wav"

CHECK_INTERVAL = 2


client = mqtt.Client(client_id="", protocol=mqtt.MQTTv5)

def on_connect(client, userdata, flags, rc, properties=None):
	print("connected to the broker:", rc)

client.on_connect = on_connect
client.connect(BROKER_IP, PORT)
client.loop_start()
print("MQTT sender connected to broker:", BROKER_IP)

print("Watching folder for new WAV files...")

try:
    while True:
        files = glob.glob(os.path.join(WAV_FOLDER, "*.wav"))

        if files:
            print(f"Found {len(files)} WAV file(s): {[os.path.basename(f) for f in files]}")
        else:
            time.sleep(CHECK_INTERVAL)
            continue

        for file in files:
            with open(file, "rb") as f:
                data = f.read()
                if data:
                    client.publish(TOPIC, data)
                    print(f"Sent: {os.path.basename(file)} ({len(data)} bytes)")
                else:
                    print("Skipped empty file:", file)


        time.sleep(CHECK_INTERVAL)

except KeyboardInterrupt:
    print("\nStopped by user")

finally:
    client.disconnect()
    print("MQTT disconnected")
