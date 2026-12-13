#include <WiFi.h>
#include <HTTPClient.h>
#include "BluetoothSerial.h"

// ================= WIFI SETTINGS =================

const char* WIFI_SSID = "Ketki";
const char* WIFI_PASSWORD = "13091969";
const char* THINGSPEAK_WRITE_KEY = "Y4XA7OCKKIB8FOJD";
const char* THINGSPEAK_URL = "http://api.thingspeak.com/update";

// ================= BLUETOOTH =================

BluetoothSerial SerialBT;
String bluetoothLine = "";

// ================= ARDUINO SERIAL =================

const int ESP_RX_PIN = 13;
const int ESP_TX_PIN = 14;

String incomingLine = "";

// ================= WIFI CONNECTION =================

void connectWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;

  Serial.println("Connecting to WiFi...");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi connected!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWiFi connection failed");
  }
}

// ================= THINGSPEAK UPLOAD =================

void uploadToThingSpeak(String dataLine) {
  float temperature;
  int rain, ldrLeft, ldrRight, unusedLDR, louverAngle, modeCode;

//validating sensor data
  int result = sscanf(
    dataLine.c_str(), "%f,%d,%d,%d,%d,%d,%d",
    &temperature, &rain, &ldrLeft, &ldrRight, &unusedLDR, &louverAngle, &modeCode
  );

  if (result != 7) {
    Serial.println("Invalid sensor data received");
    return;
  }

  SerialBT.println(dataLine);

  Serial.println("Sensor data received:");
  Serial.println("Temp: " + String(temperature) + " | Rain: " + String(rain) +
                 " | L1: " + String(ldrLeft) + " | L2: " + String(ldrRight) +
                 " | Angle: " + String(louverAngle) + " | Mode: " + String(modeCode));

  connectWiFi();
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Upload cancelled: no WiFi");
    return;
  }

  String postData = "api_key=" + String(THINGSPEAK_WRITE_KEY) +
                    "&field1=" + String(temperature, 1) +
                    "&field2=" + String(rain) +
                    "&field3=" + String(ldrLeft) +
                    "&field4=" + String(ldrRight) +
                    "&field6=" + String(louverAngle) +
                    "&field7=" + String(modeCode);

  WiFiClient client;
  HTTPClient http;
  http.begin(client, THINGSPEAK_URL);
  http.addHeader("Content-Type", "application/x-www-form-urlencoded");

  Serial.println("Uploading to ThingSpeak...");
  int httpCode = http.POST(postData);
  String response = http.getString();
  http.end();

  Serial.println("HTTP response: " + String(httpCode));
  Serial.println("ThingSpeak entry: " + response);

  if (httpCode == 200 && response.toInt() > 0) {
    Serial.println("ThingSpeak upload successful!");
    Serial2.println("OK");
  } else {
    Serial.println("ThingSpeak upload failed");
  }
}

// ================= BLUETOOTH COMMAND HANDLING =================

void checkBluetooth() {
  while (SerialBT.available()) {
    char received = SerialBT.read();

    if (received == '\n') {
      bluetoothLine.trim();

      if (bluetoothLine.length() > 0) {
        Serial.println("Bluetooth command received: " + bluetoothLine);

        // Forward Bluetooth command to Arduino
        Serial2.println(bluetoothLine);

        SerialBT.println("Command sent to Arduino");
      }

      bluetoothLine = "";
    }
    else if (received != '\r') {
      if (bluetoothLine.length() < 20) {
        bluetoothLine += received;
      } else {
        bluetoothLine = "";
        Serial.println("Bluetooth message too long");
      }
    }
  }
}

// ================= SETUP =================

void setup() {
  Serial.begin(9600);

  Serial2.begin(9600, SERIAL_8N1, ESP_RX_PIN, ESP_TX_PIN);

  // Start Bluetooth
  SerialBT.begin("Vi_ESP32");

  Serial.println("\nSMARTBUILD ESP32 starting...");
  Serial.println("Bluetooth started: Vi_ESP32");

  connectWiFi();
}

// ================= MAIN LOOP =================

void loop() {

  // Receive Bluetooth commands
  checkBluetooth();

  // Receive Arduino sensor data
  while (Serial2.available()) {
    char received = Serial2.read();

    if (received == '\n') {
      incomingLine.trim();

      if (incomingLine.length() > 0) {
        Serial.println("\nNew Arduino data:");
        uploadToThingSpeak(incomingLine);
      }

      incomingLine = "";
    }
    else if (received != '\r') {
      if (incomingLine.length() < 100) {
        incomingLine += received;
      } else {
        incomingLine = "";
        Serial.println("Incoming message too long");
      }
    }
  }
}