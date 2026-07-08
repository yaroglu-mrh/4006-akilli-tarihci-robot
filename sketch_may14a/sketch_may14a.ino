#include <Arduino.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

/*
 * AKILLI TARİHÇİ ROBOT - TAM ENTEGRE KONTROL KODU (V2)
 * Bu kod robotun orijinal Hareket, RGB ve OLED özelliklerini korur
 * ve yeni Web Arayüzü/AI sistemi ile tam senkronize çalışır.
 */

// LCD Tanımlama (0x27 veya 0x3F)
LiquidCrystal_I2C lcd(0x27, 16, 2);

// PIN TANIMLAMALARI
#define SOL_MOTOR_A 5
#define SOL_MOTOR_B 6
#define SAG_MOTOR_A 9
#define SAG_MOTOR_B 10

#define RGB_KIRMIZI 13
#define RGB_YESIL 12
#define RGB_MAVI 11

#define JOY_X A1
#define JOY_Y A2
#define JOY_BTN 2

// Değişkenler
int robotDurum = 0; // 0: Bekleme/Menü, 1: Konuşuyor, 2: Seçim Bekliyor
unsigned long lastCommandTime = 0;
const int debounce = 500;

void setup() {
  Serial.begin(115200); // Hızlı iletişim için 115200
  
  lcd.init();
  lcd.backlight();
  showStatus("S-BIR ROBOT", "Sistem Hazir");
  
  pinMode(SOL_MOTOR_A, OUTPUT); pinMode(SOL_MOTOR_B, OUTPUT);
  pinMode(SAG_MOTOR_A, OUTPUT); pinMode(SAG_MOTOR_B, OUTPUT);
  pinMode(RGB_KIRMIZI, OUTPUT); pinMode(RGB_YESIL, OUTPUT); pinMode(RGB_MAVI, OUTPUT);
  pinMode(JOY_BTN, INPUT_PULLUP);
  
  rgbAyarla(0, 255, 255); // Açılışta Turkuaz
  delay(1000);
  dur();
}

void loop() {
  handleSerial();
  handleJoystick();
  
  // Konuşma sırasında LED animasyonu
  if (robotDurum == 1) {
    rgbKonusmaAnimasyonu();
  }
}

// PC'den Gelen Komutları İşle
void handleSerial() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    
    if (cmd.startsWith("cal:")) {
      String fileName = cmd.substring(4);
      robotDurum = 1; // Konuşma moduna geç
      showStatus("Oynatiliyor:", fileName);
      heyecanliHareket();
    }
    else if (cmd == "DONE") {
      robotDurum = 2; // Seçim moduna/beklemeye geç
      showStatus("Kararini Ver!", "Sol / Sag / Sec");
      rgbAyarla(0, 255, 0); // Hazır (Yeşil)
      dur();
    }
  }
}

// Joystick ve Buton Kontrolü
void handleJoystick() {
  int x = analogRead(JOY_X);
  int y = analogRead(JOY_Y);
  bool btn = digitalRead(JOY_BTN) == LOW;

  if (millis() - lastCommandTime < debounce) return;

  // 1. Senaryo Başlatma (Menüdeyken)
  if (robotDurum == 0) {
    if (y < 200) { sendCommand("START:S1"); showStatus("Senaryo 1", "Istanbul'un Fethi"); }
    else if (y > 800) { sendCommand("START:S2"); showStatus("Senaryo 2", "Milli Mucadele"); }
    else if (x < 200) { sendCommand("START:S3"); showStatus("Senaryo 3", "Gobeklitepe"); }
    else if (x > 800) { sendCommand("START:S4"); showStatus("Senaryo 4", "Bilim Hazinesi"); }
  } 
  
  // 2. Seçim Kararları
  if (x < 200) { sendCommand("SOL"); lastCommandTime = millis(); }
  else if (x > 800) { sendCommand("SAG"); lastCommandTime = millis(); }
  if (btn) { sendCommand("SEC"); lastCommandTime = millis(); }
}

void sendCommand(String c) {
  Serial.println(c);
  lastCommandTime = millis();
}

void showStatus(String t1, String t2) {
  lcd.clear();
  lcd.setCursor(0,0); lcd.print(t1);
  lcd.setCursor(0,1); lcd.print(t2);
}

// HAREKET VE GÖRSEL FONKSİYONLAR
void dur() {
  digitalWrite(SOL_MOTOR_A, LOW); digitalWrite(SOL_MOTOR_B, LOW);
  digitalWrite(SAG_MOTOR_A, LOW); digitalWrite(SAG_MOTOR_B, LOW);
}

void solaDon() {
  digitalWrite(SOL_MOTOR_A, LOW); analogWrite(SOL_MOTOR_B, 150);
  analogWrite(SAG_MOTOR_A, 150); digitalWrite(SAG_MOTOR_B, LOW);
}

void sagaDon() {
  analogWrite(SOL_MOTOR_A, 150); digitalWrite(SOL_MOTOR_B, LOW);
  digitalWrite(SAG_MOTOR_A, LOW); analogWrite(SAG_MOTOR_B, 150);
}

void heyecanliHareket() {
  for(int i=0; i<2; i++) {
    solaDon(); delay(150);
    sagaDon(); delay(150);
  }
  dur();
}

void rgbAyarla(int r, int g, int b) {
  analogWrite(RGB_KIRMIZI, r);
  analogWrite(RGB_YESIL, g);
  analogWrite(RGB_MAVI, b);
}

void rgbKonusmaAnimasyonu() {
  int v = (millis() / 100) % 2;
  if (v == 0) rgbAyarla(255, 100, 0); // Turuncu
  else rgbAyarla(255, 0, 100); // Pembe/Kırmızı
}
