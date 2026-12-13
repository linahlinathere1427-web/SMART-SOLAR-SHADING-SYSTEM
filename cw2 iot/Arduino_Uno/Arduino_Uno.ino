#include <Servo.h>
#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <IRremote.hpp>
#include <SoftwareSerial.h>

const int BUZZER_PIN = 5;
const int DHT_PIN    = 6;
const int ESP_RX_PIN = 7;
const int ESP_TX_PIN = 8;
const int LOUVER_PIN = 9;
const int RAIN_PIN   = 11;
const int IR_PIN     = 12;
const int LDR1_PIN   = A1;
const int LDR2_PIN   = A2;

const int TEMP_LOW     = 20;
const int TEMP_HIGH    = 30;
const int LIGHT_DIM    = 400;
const int LIGHT_BRIGHT = 800;
const int RAIN_ANGLE   = 45;
const int ALARM_AFTER  = 30; // Failed ThingSpeak upload cycles before buzzer sounds

#define IR_0     0x19
#define IR_1     0x45
#define IR_2     0x46
#define IR_3     0x47
#define IR_4     0x44
#define IR_5     0x40
#define IR_6     0x43
#define IR_7     0x07
#define IR_8     0x15
#define IR_9     0x09
#define IR_OK    0x1C
#define IR_UP    0x18
#define IR_DOWN  0x52
#define IR_STAR  0x16
#define IR_HASH  0x0D

DHT dht(DHT_PIN, DHT11);
Servo louver;
LiquidCrystal_I2C lcd(0x27, 16, 2);
SoftwareSerial espSerial(ESP_RX_PIN, ESP_TX_PIN);

float temperature = 0;
bool isRaining = false;
int ldr1 = 0;
int ldr2 = 0;
int louverAngle = 45;
bool manualMode = false;
String typed = "";
String espLine = "";
int tick = 0;
int failedUploads = 0;
bool awaitingUploadAck = false;

void moveLouver(int angle) {
  louverAngle = constrain(angle, 0, 90);
  louver.write(louverAngle);
}

void chooseAutoAngle() {
  if (isRaining) {
    moveLouver(RAIN_ANGLE);
    return;
  }

  int avgLight = (ldr1 + ldr2) / 2;
  int tempAngle = constrain(map((int)temperature, TEMP_LOW, TEMP_HIGH, 90, 0), 0, 90);
  int lightAngle = constrain(map(avgLight, LIGHT_DIM, LIGHT_BRIGHT, 90, 0), 0, 90);
  moveLouver(min(tempAngle, lightAngle));
}

int buttonToDigit(int cmd) {
  if (cmd == IR_0) return 0;
  if (cmd == IR_1) return 1;
  if (cmd == IR_2) return 2;
  if (cmd == IR_3) return 3;
  if (cmd == IR_4) return 4;
  if (cmd == IR_5) return 5;
  if (cmd == IR_6) return 6;
  if (cmd == IR_7) return 7;
  if (cmd == IR_8) return 8;
  if (cmd == IR_9) return 9;
  return -1;
}

void checkRemote() {
  if (!IrReceiver.decode()) return;

  int cmd = IrReceiver.decodedIRData.command;
  int digit = buttonToDigit(cmd);

  if (digit >= 0) {
    if (typed.length() < 3) {
      typed += String(digit);
      Serial.print("Typed: ");
      Serial.println(typed);
    }
  } else if (cmd == IR_OK) {
    if (typed.length() > 0) {
      manualMode = true;
      moveLouver(typed.toInt());
      typed = "";
    }
  } else if (cmd == IR_UP) {
    manualMode = true;
    moveLouver(90);
    typed = "";
  } else if (cmd == IR_DOWN) {
    manualMode = true;
    moveLouver(0);
    typed = "";
  } else if (cmd == IR_STAR) {
    typed = "";
    Serial.println("Cleared");
  } else if (cmd == IR_HASH) {
    manualMode = false;
    chooseAutoAngle();
    Serial.println("Automatic mode");
  }

  IrReceiver.resume();
}

void handleMessage(String msg) {
  msg.trim();
  if (msg.indexOf("OK") >= 0) {
    failedUploads = 0;
    awaitingUploadAck = false;
  } else if (msg == "A") {
    manualMode = false;
    chooseAutoAngle();
    Serial.println("Automatic mode (from ESP32)");
  } else if (msg.startsWith("M")) {
    manualMode = true;
    moveLouver(msg.substring(1).toInt());
    Serial.println("Manual mode (from ESP32)");
  }
}

void checkESP32() {
  while (espSerial.available()) {
    char c = espSerial.read();
    if (c == '\n') {
      handleMessage(espLine);
      espLine = "";
    } else if (c != '\r' && espLine.length() < 20) {
      espLine += c;
    }
  }
}

void sendToESP32() {
  if (awaitingUploadAck && failedUploads < 100) {
    failedUploads++;
  }

  int modeCode = 0;
  if (isRaining) modeCode = 2;
  else if (manualMode) modeCode = 1;

  espSerial.print(temperature, 1);
  espSerial.print(",");
  espSerial.print(isRaining ? 1 : 0);
  espSerial.print(",");
  espSerial.print(ldr1);
  espSerial.print(",");
  espSerial.print(ldr2);
  espSerial.print(",0,");
  espSerial.print(louverAngle);
  espSerial.print(",");
  espSerial.println(modeCode);

  awaitingUploadAck = true;
  Serial.println("Data sent to ESP32");
}

void updateBuzzer() {
  if (failedUploads > ALARM_AFTER) {
    digitalWrite(BUZZER_PIN, (tick % 10 < 2) ? HIGH : LOW);
  } else {
    digitalWrite(BUZZER_PIN, LOW);
  }
}

void readSensors() {
  float t = dht.readTemperature();
  if (!isnan(t)) {
    temperature = t;
  } else {
    Serial.println("DHT read failed - check wiring");
  }

  isRaining = (digitalRead(RAIN_PIN) == LOW);
  ldr1 = analogRead(LDR1_PIN);
  ldr2 = analogRead(LDR2_PIN);

  if (!manualMode) {
    chooseAutoAngle();
  }

  char modeLetter = 'A';
  if (manualMode) modeLetter = 'M';
  else if (isRaining) modeLetter = 'R';

  int avgLight = (ldr1 + ldr2) / 2;

  Serial.print("Temp: ");
  Serial.print(temperature);
  Serial.print(" | Rain: ");
  Serial.print(isRaining ? "WET" : "DRY");
  Serial.print(" | Light: ");
  Serial.print(ldr1);
  Serial.print(",");
  Serial.print(ldr2);
  Serial.print(" | Louver: ");
  Serial.print(louverAngle);
  Serial.print(" | Mode: ");
  Serial.print(modeLetter);
  Serial.print(" | FailedUploads: ");
  Serial.println(failedUploads);

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("T:");
  lcd.print(temperature, 1);
  lcd.print((char)223);
  lcd.print("C ");
  lcd.print(isRaining ? "[RAIN]" : "[DRY]");

  lcd.setCursor(0, 1);
  lcd.print("A:");
  lcd.print(louverAngle);
  lcd.print(" L:");
  lcd.print(avgLight);
  lcd.print(" ");
  lcd.print(modeLetter);

  if (failedUploads > ALARM_AFTER) {
    lcd.setCursor(15, 1);
    lcd.print("!");
  }
}

void setup() {
  Serial.begin(9600);
  espSerial.begin(9600);

  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(RAIN_PIN, INPUT);

  dht.begin();
  louver.attach(LOUVER_PIN);
  moveLouver(45);

  IrReceiver.begin(IR_PIN, ENABLE_LED_FEEDBACK);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("System Starting");
  delay(1000);
  lcd.clear();

  Serial.println("System ready");
}

void loop() {
  checkRemote();
  checkESP32();

  if (tick % 20 == 0) readSensors();
  if (tick == 0) sendToESP32();

  updateBuzzer();

  tick = (tick + 1) % 200;
  delay(100);
}
