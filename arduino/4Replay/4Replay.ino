#define BLYNK_TEMPLATE_ID "YOUR_TEMPLATE_ID"
#define BLYNK_TEMPLATE_NAME "4REPLAY"
#define BLYNK_AUTH_TOKEN "YOUR_BLYNK_AUTH_TOKEN"
#define BLYNK_PRINT Serial
#include <ESP8266WiFi.h>
#include <WiFiClient.h>
#include <BlynkSimpleEsp32.h>

// WiFi
char ssid[] = "YOUR_WIFI_SSID";
char pass[] = "YOUR_WIFI_PASSWORD";

// Khai báo chân
const int btn[4] = {13, 12, 14, 27};   // Nút nhấn
const int out[4] = {26, 25, 33, 32};   // LED/Output
bool state[4] = {false, false, false, false}; // Trạng thái LED

BlynkTimer timer;

// Đồng bộ trạng thái LED lên Blynk
void syncLEDs() {
  for (int i = 0; i < 4; i++) {
    Blynk.virtualWrite(V1 + i, state[i]); // V1, V2, V3, V4
  }
}

// Xử lý khi nhấn nút Blynk
BLYNK_WRITE(V1) { state[0] = param.asInt(); digitalWrite(out[0], state[0]); }
BLYNK_WRITE(V2) { state[1] = param.asInt(); digitalWrite(out[1], state[1]); }
BLYNK_WRITE(V3) { state[2] = param.asInt(); digitalWrite(out[2], state[2]); }
BLYNK_WRITE(V4) { state[3] = param.asInt(); digitalWrite(out[3], state[3]); }

// Kiểm tra nút nhấn vật lý
void checkButtons() {
  for (int i = 0; i < 4; i++) {
    if (!digitalRead(btn[i])) { // Nhấn = LOW
      state[i] = !state[i]; // Đảo trạng thái
      digitalWrite(out[i], state[i]);
      Blynk.virtualWrite(V1 + i, state[i]); // Cập nhật lên app
      delay(200); // Chống dội
    }
  }
}

// Gửi thời gian chạy lên Blynk
void sendUptime() {
  Blynk.virtualWrite(V0, millis() / 1000);
}

void setup() {
  Serial.begin(921600);
  Blynk.begin(BLYNK_AUTH_TOKEN, ssid, pass);

  for (int i = 0; i < 4; i++) {
    pinMode(out[i], OUTPUT);
    pinMode(btn[i], INPUT_PULLUP);
  }

  syncLEDs();
  timer.setInterval(1000L, sendUptime);
  timer.setInterval(200L, checkButtons);
}

void loop() {
  Blynk.run();
  timer.run();
}