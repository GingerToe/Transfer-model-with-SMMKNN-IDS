import paho.mqtt.client as mqtt
import os
from datetime import datetime

BROKER_IP = "0.0.0.0"
PORT = 1883
TOPIC = "lung/audio"
SAVE_FOLDER = "received_wav"


os.makedirs(SAVE_FOLDER, exist_ok=True)


def on_message(client, userdata, msg):
	filename = os.path.join(SAVE_FOLDER, f"lung_{timestamp}.wav")
	path = os.path.join(SAVE_FOLDER,filename)
	with open(path, "+") as f:
		f.write(msg.payload)
	print(f"Saved: {filename}")




client = mqtt.Client(client_id="", protocol=mqtt.MQTTv5)
client.on_message = on_message
client.subscribe(TOPIC)

client.connect(BROKER_IP, PORT)
client.loop_forever()
