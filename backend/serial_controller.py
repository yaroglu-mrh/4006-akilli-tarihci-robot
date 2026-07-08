import os
import serial
import threading
import time
from dotenv import load_dotenv

load_dotenv()

class SerialController:
    def __init__(self, callback_on_message=None):
        self.port = os.getenv("SERIAL_PORT", "COM4")
        self.baudrate = int(os.getenv("BAUD_RATE", 115200))
        self.serial_conn = None
        self.is_running = False
        self.callback_on_message = callback_on_message
        self.lock = threading.Lock()

    def connect(self):
        with self.lock:
            try:
                if self.serial_conn and self.serial_conn.is_open:
                    self.serial_conn.close()
                
                self.serial_conn = serial.Serial(self.port, self.baudrate, timeout=0.1)
                self.is_running = True
                
                # Sadece bir tane thread çalıştırdığımızdan emin olalım
                if not hasattr(self, 'thread') or not self.thread.is_alive():
                    self.thread = threading.Thread(target=self._read_loop, daemon=True)
                    self.thread.start()
                
                print(f"CONNECTED: {self.port} @ {self.baudrate}", flush=True)
                return True
            except Exception as e:
                print(f"CONNECTION ERROR: {e}", flush=True)
                return False

    def _read_loop(self):
        while self.is_running:
            if self.serial_conn and self.serial_conn.is_open:
                try:
                    if self.serial_conn.in_waiting > 0:
                        line = self.serial_conn.readline().decode('utf-8', errors='ignore').strip()
                        if line:
                            print(f"ROBOT IN: {line}", flush=True)
                            if self.callback_on_message:
                                self.callback_on_message(line)
                except Exception as e:
                    print(f"READ ERROR: {e}", flush=True)
                    time.sleep(1)
                    self.connect() # Yeniden bağlanmayı dene
            else:
                time.sleep(1)
            time.sleep(0.01)

    def send_command(self, cmd):
        with self.lock:
            if self.serial_conn and self.serial_conn.is_open:
                try:
                    self.serial_conn.write(f"{cmd}\n".encode('utf-8'))
                    self.serial_conn.flush()
                    print(f"SERIAL OUT: {cmd}", flush=True)
                except Exception as e:
                    print(f"WRITE ERROR: {e}", flush=True)
                    # Hata durumunda bağlantıyı tazeleme denenebilir
            else:
                print(f"MOCK SERIAL OUT: {cmd}", flush=True)

    def stop(self):
        self.is_running = False
        if self.serial_conn:
            self.serial_conn.close()

serial_manager = SerialController()
