import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List
import json
import asyncio

from ai_service import ask_history_question
from serial_controller import serial_manager

app = FastAPI()

# Frontend dosyalarını sunmak için
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
sesler_path = os.path.join(frontend_path, "sesler")

# Logoları kopyalama (BİLSEM ve TÜBİTAK)
try:
    import shutil
    img_dir = os.path.join(frontend_path, "img")
    os.makedirs(img_dir, exist_ok=True)
    
    # BİLSEM logosu
    src_left = r"C:\Users\USER\.gemini\antigravity\brain\0d348c2e-f5fa-4a73-a686-6dce92d976a4\media__1779352108712.png"
    if not os.path.exists(src_left):
        src_left = r"C:\Users\USER\.gemini\antigravity\brain\0d348c2e-f5fa-4a73-a686-6dce92d976a4\media__1779349628246.png"
        
    dest_left = os.path.join(img_dir, "logo_left.png")
    if os.path.exists(src_left):
        shutil.copy(src_left, dest_left)
        print(f"[BAŞARILI] Sol logo kopyalandı: {dest_left}")
        
    # TÜBİTAK logosu
    src_right = r"C:\Users\USER\.gemini\antigravity\brain\0d348c2e-f5fa-4a73-a686-6dce92d976a4\media__1779352108073.png"
    dest_right = os.path.join(img_dir, "logo_right.png")
    if os.path.exists(src_right):
        shutil.copy(src_right, dest_right)
        print(f"[BAŞARILI] Sağ logo kopyalandı: {dest_right}")
except Exception as e:
    print(f"[HATA] Logolar kopyalanırken hata: {e}")

# Veri modelleri
class ChatRequest(BaseModel):
    message: str
    scenario: str = ""

# WebSocket bağlantı yöneticisi
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_text(json.dumps(message))

manager = ConnectionManager()

# Robot'tan mesaj geldiğinde Frontend'e ilet
def on_robot_message(message):
    # 'cal:dosya.mp3' formatındaysa Frontend'e çal komutu gönder
    asyncio.run_coroutine_threadsafe(
        manager.broadcast({"type": "robot_command", "content": message}),
        loop
    )

@app.on_event("startup")
async def startup_event():
    global loop
    loop = asyncio.get_event_loop()
    serial_manager.callback_on_message = on_robot_message
    serial_manager.connect()

@app.on_event("shutdown")
def shutdown_event():
    serial_manager.stop()

# --- API Uç Noktaları ---

@app.post("/api/chat")
def chat_endpoint(request: ChatRequest):
    response = ask_history_question(request.message, request.scenario)
    return {"reply": response}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Robot'tan gelen Joyistik verisi (Format: J:X,Y,B)
            if message.get("type") == "robot_input":
                # Zaten broadcast edilecek, burada bir şey yapmaya gerek yok
                pass

            # Frontend ses çalmaya başladığında robot'u tetikle
            elif message.get("type") == "playback_started":
                fileName = message.get("content")
                print(f"PLAYBACK: {fileName}")
                # Robot'a bu ses için bir görsel hazırlık yapmasını söyleyebiliriz
                # serial_manager.send_command(f"RGB:BLUE")

            # Frontend'den robot ekranına yazı veya ışık komutu
            elif message.get("type") == "robot_display":
                cmd = message.get("content")
                serial_manager.send_command(cmd)

            # Frontend ses çalmayı bitirdiğinde
            elif message.get("type") == "playback_finished":
                pass
                
            # Frontend'den manuel senaryo tetikleme
            elif message.get("type") == "trigger_scenario":
                cmd = message.get("content")
                serial_manager.send_command(cmd)

            # --- SOHBET MESAJI İŞLEME ---
            elif message.get("type") == "chat_message":
                user_msg = message.get("content")
                print(f"Sohbet Mesajı: {user_msg}")
                try:
                    # ai_service'i asenkron (ayrı bir iş parçacığında/thread) çalıştırıyoruz.
                    # Böylece AI cevabını beklerken WebSocket ve joystick işlemleri kilitlenmez.
                    response = await asyncio.to_thread(ask_history_question, user_msg, "Genel")
                    await websocket.send_text(json.dumps({
                        "type": "chat_response",
                        "content": response
                    }))
                except Exception as e:
                    print(f"Chat Hatası: {e}")
                    await websocket.send_text(json.dumps({
                        "type": "chat_response",
                        "content": "Sistemsel bir hata oluştu, lütfen tekrar sorunuz."
                    }))

    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Ses dosyalarını ve frontend'i dışarı aç
if os.path.exists(sesler_path):
    app.mount("/sesler", StaticFiles(directory=sesler_path), name="sesler")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

# Proje kök dizinindeki PDF vb. dökümanlara erişim için
app.mount("/docs", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "..")), name="docs")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
