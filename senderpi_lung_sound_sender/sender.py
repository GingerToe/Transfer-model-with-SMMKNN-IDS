import socket
import os

RECEIVER_IP = "192.168.100.20"
RECEIVER_PORT = 5000
DATA_FOLDER = "kaggle_wav_files"

def send_file(filepath):
    filesize = os.path.getsize(filepath)
    filename = os.path.basename(filepath)

    print(f"[INFO] Sending: {filename} ({filesize} bytes)")

    s = socket.socket()
    s.connect((RECEIVER_IP, RECEIVER_PORT))

    # Send filename and size
    s.send(f"{filename}|{filesize}".encode())
    ack = s.recv(1024).decode()

    if ack == "OK":
        with open(filepath, "rb") as f:
            data = f.read(4096)
            while data:
                s.send(data)
                data = f.read(4096)

    s.close()
    print("[INFO] Done.\n")

def main():
    print("[SENDER] Starting file transmission...")

    for file in os.listdir(DATA_FOLDER):
        if file.endswith(".wav"):
            send_file(os.path.join(DATA_FOLDER, file))

    print("[SENDER] All files sent.")

if __name__ == "__main__":
    main()
