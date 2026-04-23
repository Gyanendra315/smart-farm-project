/**
 * Smart Farm IoT Firmware
 * Target: ESP32 / Arduino with Wi-Fi
 * Sensors: DHT22, Soil Moisture, HC-SR04 (Water Level)
 * 
 * Sends JSON sensor data to Flask backend every 30 seconds.
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>

// ─── CONFIG ────────────────────────────────────────────────────────────────
const char* SSID        = "YOUR_WIFI_SSID";
const char* PASSWORD    = "YOUR_WIFI_PASSWORD";
const char* SERVER_URL  = "http://YOUR_SERVER_IP:5000/api/sensor/ingest";
const char* DEVICE_ID   = "ESP32-FARM-01";
const char* FIELD_ID    = "FIELD-001";
const int   INTERVAL_MS = 30000;  // 30 seconds

// ─── PIN DEFINITIONS ───────────────────────────────────────────────────────
#define DHT_PIN         4     // DHT22 Data Pin
#define DHT_TYPE        DHT22
#define SOIL_PIN        34    // Analog Soil Moisture Sensor (ADC1)
#define TRIG_PIN        5     // HC-SR04 Trigger
#define ECHO_PIN        18    // HC-SR04 Echo
#define RAIN_PIN        35    // Rain sensor (digital)
#define PUMP_RELAY_PIN  26    // Relay for irrigation pump
#define LDR_PIN         32    // Light sensor (analog)

DHT dht(DHT_PIN, DHT_TYPE);

// Tank height in cm (calibrate to your tank)
const float TANK_HEIGHT_CM = 50.0;

void setup() {
  Serial.begin(115200);
  dht.begin();
  
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(RAIN_PIN, INPUT);
  pinMode(PUMP_RELAY_PIN, OUTPUT);
  digitalWrite(PUMP_RELAY_PIN, LOW);  // Pump off by default

  connectWiFi();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) connectWiFi();

  // Read all sensors
  float temperature   = dht.readTemperature();
  float humidity      = dht.readHumidity();
  float soilMoisture  = readSoilMoisture();
  float waterLevel    = readWaterLevel();
  float lightIntensity = readLightIntensity();
  bool  rainDetected  = digitalRead(RAIN_PIN) == LOW;

  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("DHT22 read failed, retrying...");
    delay(2000);
    return;
  }

  Serial.printf("Temp: %.1f°C | Hum: %.1f%% | Soil: %.1f%% | Water: %.1f%% | Rain: %s\n",
    temperature, humidity, soilMoisture, waterLevel, rainDetected ? "YES" : "NO");

  sendToServer(temperature, humidity, soilMoisture, waterLevel, lightIntensity, rainDetected);
  delay(INTERVAL_MS);
}

// ─── SENSOR FUNCTIONS ──────────────────────────────────────────────────────

float readSoilMoisture() {
  int raw = analogRead(SOIL_PIN);  // 0–4095 (12-bit ADC)
  // Map: 4095 = dry (0%), 1500 = wet (100%) — calibrate as needed
  float pct = map(raw, 4095, 1500, 0, 100);
  return constrain(pct, 0, 100);
}

float readWaterLevel() {
  // HC-SR04 ultrasonic distance measurement
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  long duration = pulseIn(ECHO_PIN, HIGH, 30000);
  float distanceCm = (duration * 0.034) / 2.0;
  
  // Convert distance to fill percentage (farther = less water)
  float pct = 100.0 - ((distanceCm / TANK_HEIGHT_CM) * 100.0);
  return constrain(pct, 0, 100);
}

float readLightIntensity() {
  int raw = analogRead(LDR_PIN);
  // Map ADC to approximate lux (0–1200)
  return map(raw, 0, 4095, 0, 1200);
}

// ─── WIFI ──────────────────────────────────────────────────────────────────

void connectWiFi() {
  Serial.printf("Connecting to %s...\n", SSID);
  WiFi.begin(SSID, PASSWORD);
  int retries = 0;
  while (WiFi.status() != WL_CONNECTED && retries < 20) {
    delay(500); Serial.print("."); retries++;
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\nConnected! IP: %s\n", WiFi.localIP().toString().c_str());
  } else {
    Serial.println("\nWiFi failed. Will retry next cycle.");
  }
}

// ─── HTTP POST ──────────────────────────────────────────────────────────────

void sendToServer(float temp, float hum, float soil, float water, float light, bool rain) {
  HTTPClient http;
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");

  StaticJsonDocument<256> doc;
  doc["device_id"]      = DEVICE_ID;
  doc["field_id"]       = FIELD_ID;
  doc["type"]           = "SENSOR_READING";
  doc["temperature"]    = temp;
  doc["humidity"]       = hum;
  doc["soil_moisture"]  = soil;
  doc["water_level"]    = water;
  doc["light_intensity"] = light;
  doc["rain_detected"]  = rain;

  String payload;
  serializeJson(doc, payload);

  int code = http.POST(payload);
  Serial.printf("HTTP POST → %d\n", code);

  if (code == 200) {
    String response = http.getString();
    Serial.println("Server: " + response);
    
    // Check if server wants pump toggled
    StaticJsonDocument<128> resp;
    deserializeJson(resp, response);
    if (resp.containsKey("pump_command")) {
      bool pumpOn = resp["pump_command"];
      digitalWrite(PUMP_RELAY_PIN, pumpOn ? HIGH : LOW);
      Serial.printf("Pump → %s\n", pumpOn ? "ON" : "OFF");
    }
  }

  http.end();
}