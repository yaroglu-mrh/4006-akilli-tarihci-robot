import serial
import time
import os
from dotenv import load_dotenv

load_dotenv()

port = os.getenv("SERIAL_PORT", "COM4")
baud = int(os.getenv("BAUD_RATE", 115200))

print(f"Testing connection on {port}...")

try:
    ser = serial.Serial(port, baud, timeout=2)
    time.sleep(2) # Arduino resetlemesi için bekle
    
    # Menü açma komutu gönderelim
    print("Sending MENU_ON command...")
    ser.write(b"MENU_ON\n")
    time.sleep(1)

    # Bir senaryo başlatalım
    print("Sending START:S1 command...")
    ser.write(b"START:S1\n")
    
    # Robot'tan gelen tüm mesajları okumaya çalışalım
    print("Waiting for responses from robot (3 seconds)...")
    start_time = time.time()
    while time.time() - start_time < 3:
        if ser.in_waiting > 0:
            response = ser.readline().decode('utf-8', errors='ignore').strip()
            if response:
                print(f"Robot responded: {response}")
    
    ser.close()
    print("Test finished.")

except Exception as e:
    print(f"Error: {e}")
