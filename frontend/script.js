let robotHost = localStorage.getItem('robot_host') || window.location.hostname;
if (robotHost !== 'localhost' && robotHost !== '127.0.0.1' && !robotHost.includes('.')) {
    robotHost = 'localhost';
}
const wsUrl = `ws://${robotHost}:8000/ws`;
let socket, currentScenario = "", appState = "MENU", isJoystickLocked = true, lastJoystickAction = 0;
let decisionLevel = 1, currentBranch = "", selectedScenarioIdx = 1, currentChoice = "SOL";
const audioPlayer = document.getElementById('main-audio');

function connectWS() {
    socket = new WebSocket(wsUrl);
    socket.onopen = () => { 
        console.log("WebSocket Bağlandı");
        document.getElementById('connection-status').textContent = "Robot Hazır"; 
        document.getElementById('connection-status').className = "status-pill online"; 
    };
    socket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (data.type === "chat_response") {
                addMessageToUI("ai", data.content);
                sendToRobot("RGB:BLINK_GREEN");
                sendToRobot("MOV:SHAKE");
            }
        } catch(e) { console.error("Mesaj okuma hatası:", e); }
    };
    socket.onclose = () => {
        document.getElementById('connection-status').textContent = "Bağlantı Koptu";
        document.getElementById('connection-status').className = "status-pill offline";
        setTimeout(connectWS, 2000); // 2 saniye sonra tekrar dene
    };
}

// JOYSTICK (Tıklama ve Hareket)
const joyHandle = document.getElementById('joy-handle');
let isDragging = false, startX = 0, startY = 0, limit = 70;

joyHandle.onmousedown = (e) => { isDragging = true; startX = e.clientX; startY = e.clientY; joyHandle.style.transition = 'none'; };
window.onmousemove = (e) => {
    if (!isDragging) return;
    let deltaX = e.clientX - startX;
    let deltaY = e.clientY - startY;
    if (deltaX > limit) deltaX = limit; if (deltaX < -limit) deltaX = -limit;
    if (deltaY > limit) deltaY = limit; if (deltaY < -limit) deltaY = -limit;
    joyHandle.style.transform = `translate(${deltaX}px, ${deltaY}px)`;

    const now = Date.now();
    if (now - lastJoystickAction > 800) {
        if (appState === "MENU") {
            if (deltaY <= -limit + 10) { triggerScenario('S1'); lastJoystickAction = now; }
            else if (deltaY >= limit - 10) { triggerScenario('S2'); lastJoystickAction = now; }
            else if (deltaX <= -limit + 10) { triggerScenario('S3'); lastJoystickAction = now; }
            else if (deltaX >= limit - 10) { triggerScenario('S4'); lastJoystickAction = now; }
        } else if (appState === "CHOICE") {
            if (deltaX >= limit - 10) { currentChoice = "SAG"; updateChoiceDisplay(); lastJoystickAction = now; }
            else if (deltaX <= -limit + 10) { currentChoice = "SOL"; updateChoiceDisplay(); lastJoystickAction = now; }
        }
    }
};
window.onmouseup = () => { isDragging = false; joyHandle.style.transform = 'translate(0px, 0px)'; joyHandle.style.transition = 'transform 0.5s ease-out'; };

joyHandle.onclick = () => { 
    if (isDragging) return;
    if (appState === "CHOICE") confirmChoice();
    else if (appState === "MENU") { /* Ortaya basınca bir şey yapmasın, yön seçsin */ }
};

function triggerScenario(id) {
    currentScenario = id; appState = "PLAYING"; decisionLevel = 1; currentBranch = "";
    document.getElementById('active-scenario').textContent = id;
    sendToRobot(`START:${id}`);
    sendToRobot("RGB:BLINK_RED");
    sendToRobot("MOV:DANCE");
    playAudio(`${id}_BILGI.mp3`);
}

function confirmChoice() {
    if (appState !== "CHOICE") return;
    appState = "PLAYING";
    let audioFile = "";
    if (decisionLevel === 1) {
        currentBranch = (currentChoice === "SAG") ? "A" : "B";
        audioFile = `${currentScenario}_${currentBranch}_SONUC.mp3`;
        decisionLevel = 2;
    } else {
        audioFile = `${currentScenario}_${currentBranch}_${currentChoice}.mp3`;
    }
    sendToRobot("RGB:BLINK_GREEN");
    sendToRobot("MOV:DANCE");
    playAudio(audioFile);
}

function playAudio(f) {
    audioPlayer.src = `/sesler/${f}`;
    audioPlayer.play().catch(e => console.log("Ses oynatılamadı:", e));
    if (socket?.readyState === 1) socket.send(JSON.stringify({ type: "playback_started", content: f }));
}

audioPlayer.onended = () => {
    const rawUrl = audioPlayer.src.split('/').pop().split('?')[0];
    const p = decodeURIComponent(rawUrl);
    if (p === "0_GIRIS.mp3") { sendToRobot("RGB:BLINK_BLUE"); playAudio("0_MENU.mp3"); }
    else if (p === "0_MENU.mp3") { unlockInterface(); sendToRobot("RGB:BLUE"); }
    else if (p.endsWith("_BILGI.mp3")) { playAudio(p.replace("_BILGI.mp3", "_K1.mp3")); }
    else if (p.endsWith("_K1.mp3")) { appState = "CHOICE"; decisionLevel = 1; currentChoice = "SOL"; updateChoiceDisplay(); sendToRobot("RGB:ORANGE"); sendToRobot("MOV:SHAKE"); }
    else if (p.endsWith("_SONUC.mp3")) { appState = "CHOICE"; decisionLevel = 2; currentChoice = "SOL"; updateChoiceDisplay(); sendToRobot("RGB:ORANGE"); sendToRobot("MOV:SHAKE"); }
    else if (p.includes("_SOL.mp3") || p.includes("_SAG.mp3")) {
        sendToRobot("TXT:Hikaye Bitti|Menu'ye Donuluyor");
        setTimeout(() => { appState = "MENU"; sendToRobot("RGB:BLINK_BLUE"); playAudio("0_MENU.mp3"); }, 4000);
    }
};

function updateChoiceDisplay() {
    const t = currentChoice === "SOL" ? "> SOL SECENEK" : "> SAG SECENEK";
    sendToRobot(`TXT:Karar Zamani:|${t}`);
    sendToRobot("RGB:BLUE");
}

// CHATBOT (Garantili Versiyon)
function addMessageToUI(type, text) {
    const box = document.getElementById('chat-messages');
    if (!box) return;
    const div = document.createElement('div');
    div.className = `message ${type}`;
    div.textContent = text;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}

function sendMessage() {
    const input = document.getElementById('chat-input');
    const text = input.value.trim();
    if (!text) return;
    
    // Mesajı her durumda ekrana bas
    addMessageToUI("user", text);
    
    if (socket && socket.readyState === 1) {
        socket.send(JSON.stringify({ type: "chat_message", content: text }));
        input.value = "";
        sendToRobot("RGB:BLUE");
    } else {
        addMessageToUI("ai", "Sistem şu an bağlı değil, lütfen robotun hazır olmasını bekleyin.");
    }
}

// Bağlantıları kur
document.getElementById('btn-send').onclick = sendMessage;
document.getElementById('chat-input').onkeypress = (e) => { if (e.key === 'Enter') sendMessage(); };
document.getElementById('btn-intro-start').onclick = () => { sendToRobot("RGB:BLINK_BLUE"); playAudio("0_GIRIS.mp3"); unlockInterface(); };

// Bağlantı durumuna tıklayınca IP değiştirme
const statusEl = document.getElementById('connection-status');
if (statusEl) {
    statusEl.style.cursor = 'pointer';
    statusEl.title = 'Robot IP adresini değiştirmek için tıklayın';
    statusEl.onclick = () => {
        const newHost = prompt("Robotun IP Adresini Girin (Yerel cihaz için 'localhost' veya bilgisayarınızın yerel IP'sini yazın):", robotHost);
        if (newHost !== null && newHost.trim() !== "") {
            localStorage.setItem('robot_host', newHost.trim());
            window.location.reload();
        }
    };
}

function restartSystem() { window.location.reload(); }
function skipAudio() { audioPlayer.pause(); audioPlayer.dispatchEvent(new Event('ended')); }
function stopRobot() { audioPlayer.pause(); sendToRobot("RGB:OFF"); sendToRobot("TXT:DURDURULDU|BEKLIYOR"); appState = "MENU"; }
function sendToRobot(c) { if (socket?.readyState === 1) socket.send(JSON.stringify({ type: "robot_display", content: c })); }
function unlockInterface() { document.getElementById('intro-overlay').classList.add('fade-out'); isJoystickLocked = false; appState = "MENU"; sendToRobot("TXT:Yon Secin|Hazirim..."); }

connectWS();
