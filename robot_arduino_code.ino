#include <Arduino.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

#define SOL_MOTOR_A 5
#define SOL_MOTOR_B 6
#define SAG_MOTOR_A 9
#define SAG_MOTOR_B 10
#define RGB_KIRMIZI 7
#define RGB_YESIL   12
#define RGB_MAVI    11

bool isBlinking = false;
unsigned long lastBlinkTime = 0;
bool blinkState = false;
int blinkColorR = 0;
int blinkColorG = 0;
int blinkColorB = 0;
void setup() {
  Serial.begin(115200); 
  pinMode(SOL_MOTOR_A, OUTPUT); pinMode(SOL_MOTOR_B, OUTPUT);
  pinMode(SAG_MOTOR_A, OUTPUT); pinMode(SAG_MOTOR_B, OUTPUT);
  pinMode(RGB_KIRMIZI, OUTPUT); pinMode(RGB_YESIL, OUTPUT); pinMode(RGB_MAVI, OUTPUT);
  pinMode(13, OUTPUT); digitalWrite(13, LOW); 
  
  motorDur(); 
  lcd.init(); lcd.backlight();
  lcd.setCursor(0, 0); lcd.print("S-BIR AKILLI");
  lcd.setCursor(0, 1); lcd.print("TARIHCI HAZIR");
}

void loop() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    
    if (cmd.startsWith("START:S")) { lcd.clear(); lcd.print("ANLATIM"); lcd.setCursor(0, 1); lcd.print("BASLIYOR..."); }
    
    if (cmd.startsWith("TXT:")) {
      String content = cmd.substring(4);
      int pipeIdx = content.indexOf('|');
      lcd.clear();
      if (pipeIdx != -1) {
        lcd.setCursor(0, 0); lcd.print(content.substring(0, pipeIdx));
        lcd.setCursor(0, 1); lcd.print(content.substring(pipeIdx + 1));
      } else { lcd.print(content); }
    }
    
    if (cmd.startsWith("RGB:")) {
      String color = cmd.substring(4);
      isBlinking = false;
      if (color == "RED") rgbAyarla(255, 0, 0);
      else if (color == "GREEN") rgbAyarla(0, 255, 0);
      else if (color == "BLUE") rgbAyarla(0, 0, 255);
      else if (color == "ORANGE") rgbAyarla(255, 100, 0);
      else if (color == "BLINK_RED") { isBlinking = true; blinkColorR = 255; blinkColorG = 0; blinkColorB = 0; }
      else if (color == "BLINK_GREEN") { isBlinking = true; blinkColorR = 0; blinkColorG = 255; blinkColorB = 0; }
      else if (color == "BLINK_BLUE") { isBlinking = true; blinkColorR = 0; blinkColorG = 0; blinkColorB = 255; }
      else if (color == "BLINK_ORANGE") { isBlinking = true; blinkColorR = 255; blinkColorG = 100; blinkColorB = 0; }
      else if (color == "OFF") rgbAyarla(0, 0, 0);
    }
    
    if (cmd.startsWith("MOV:")) {
      String type = cmd.substring(4);
      if (type == "DANCE") dansEt(3);
      if (type == "SHAKE") kafaSalla(3);
    }
  }

  if (isBlinking) {
    if (millis() - lastBlinkTime >= 300) {
      lastBlinkTime = millis();
      blinkState = !blinkState;
      if (blinkState) {
        rgbAyarla(blinkColorR, blinkColorG, blinkColorB);
      } else {
        rgbAyarla(0, 0, 0);
      }
    }
  }
}

void motorDur() { 
  digitalWrite(SOL_MOTOR_A, LOW); digitalWrite(SOL_MOTOR_B, LOW); 
  digitalWrite(SAG_MOTOR_A, LOW); digitalWrite(SAG_MOTOR_B, LOW); 
}

void dansEt(int t) { 
  for(int i=0; i<t; i++) { 
    analogWrite(SOL_MOTOR_A, 220); analogWrite(SAG_MOTOR_B, 220); delay(250); motorDur(); delay(50); 
    analogWrite(SOL_MOTOR_B, 220); analogWrite(SAG_MOTOR_A, 220); delay(250); motorDur(); delay(50); 
  } 
  motorDur();
}

void kafaSalla(int t) {
  for(int i=0; i<t; i++) {
    analogWrite(SOL_MOTOR_A, 180); delay(150); motorDur(); delay(80);
    analogWrite(SAG_MOTOR_A, 180); delay(150); motorDur(); delay(80);
  }
  motorDur();
}

void rgbAyarla(int r, int g, int b) { 
  analogWrite(RGB_KIRMIZI, r); analogWrite(RGB_YESIL, g); analogWrite(RGB_MAVI, b); 
}
