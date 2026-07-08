import serial.tools.list_ports
ports = list(serial.tools.list_ports.comports())
for p in ports:
    print(f"Port: {p.device}, Description: {p.description}")
if not ports:
    print("No COM ports found.")
