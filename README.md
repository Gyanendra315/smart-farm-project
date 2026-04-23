# 🌾 Smart Farm Monitoring System
### IoT + Blockchain + Real-Time Web Dashboard

---

## 📋 Overview

A complete smart agricultural monitoring system that:
- Collects real-time field data via **IoT sensors** (ESP32/Arduino)
- Securely stores every reading on a **custom SHA-256 Blockchain**
- Processes data through an **AI alert engine** with irrigation recommendations
- Displays everything on a **live web dashboard** with 5 pages

---

## 🏗️ Architecture

```
[IoT Sensors] → [ESP32 Firmware] → [Flask REST API] → [Blockchain Storage]
                                          ↕
                              [Web Dashboard (HTML/JS)]
```

### Layers
| Layer | Technology | Responsibility |
|-------|-----------|----------------|
| IoT | ESP32, DHT22, HC-SR04 | Sensor data collection |
| Backend | Python 3, Flask | REST API, data processing |
| Blockchain | Python, SHA-256, PoW | Tamper-proof data storage |
| Frontend | HTML5, CSS3, Chart.js | Real-time dashboard |

---

## 📁 Project Structure

```
smart-farm/
├── backend/
│   ├── app.py              ← Flask REST API (main server)
│   ├── blockchain.py       ← SHA-256 Blockchain engine
│   └── iot_simulator.py    ← IoT sensor simulator + Alert Engine
├── frontend/
│   └── index.html          ← Full web dashboard (single-page app)
├── esp32_firmware/
│   └── smart_farm_esp32.ino ← ESP32 Arduino firmware
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install flask flask-cors
```

### 2. Start the Backend
```bash
cd backend
python app.py
```
Server starts at: `http://localhost:5000`

### 3. Open the Dashboard
Open `frontend/index.html` in any browser.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/sensor/latest` | Get fresh sensor reading + store on blockchain |
| GET | `/api/sensor/history?limit=20` | Historical sensor readings |
| GET | `/api/blockchain/chain` | Full blockchain ledger |
| GET | `/api/blockchain/validate` | Validate blockchain integrity |
| GET | `/api/blockchain/stats` | Statistical analysis of readings |
| POST | `/api/pump/control` | Toggle irrigation pump `{"state": true/false}` |
| GET | `/api/alerts` | Current alerts and status |
| GET | `/api/system/status` | System health info |

---

## 🔗 Blockchain Design

Each sensor reading becomes an immutable block:

```json
{
  "index": 5,
  "timestamp": 1714832400.0,
  "data": {
    "type": "SENSOR_READING",
    "soil_moisture": 42.3,
    "temperature": 28.5,
    "humidity": 65.2,
    "water_level": 78.0
  },
  "previous_hash": "00a3f9b2c1...",
  "hash": "00d7e8f1a2...",
  "nonce": 143
}
```

- **SHA-256** hashing ensures data integrity
- **Proof of Work** (2-zero prefix) prevents easy tampering
- **Chain linking** (previous_hash) detects any modification

---

## 🛡️ Alert Thresholds

| Sensor | Low Threshold | High Threshold | Alert Level |
|--------|--------------|----------------|-------------|
| Soil Moisture | < 20% | > 85% | WARNING |
| Temperature | < 10°C | > 38°C | DANGER |
| Humidity | < 25% | > 90% | WARNING |
| Water Tank | < 15% | — | DANGER |

---

## 🖥️ Dashboard Pages

1. **Dashboard** — Live sensor cards, status overview, recommendations, charts
2. **Alerts** — Real-time warnings and notifications
3. **Blockchain** — Full block explorer with hash viewer
4. **Analytics** — Statistical trends across all readings
5. **Control Panel** — Pump toggle, system status, chain validation

---

## ⚙️ ESP32 Setup

1. Open `esp32_firmware/smart_farm_esp32.ino` in Arduino IDE
2. Install libraries: `WiFi`, `HTTPClient`, `ArduinoJson`, `DHT sensor library`
3. Update credentials:
   ```cpp
   const char* SSID       = "YOUR_WIFI_SSID";
   const char* PASSWORD   = "YOUR_WIFI_PASSWORD";
   const char* SERVER_URL = "http://YOUR_SERVER_IP:5000/api/sensor/ingest";
   ```
4. Flash to ESP32

### Wiring Guide
| Component | ESP32 Pin |
|-----------|-----------|
| DHT22 Data | GPIO 4 |
| Soil Moisture | GPIO 34 (ADC) |
| HC-SR04 TRIG | GPIO 5 |
| HC-SR04 ECHO | GPIO 18 |
| Rain Sensor | GPIO 35 |
| Pump Relay | GPIO 26 |
| LDR Light | GPIO 32 (ADC) |

---

## 🔮 Future Enhancements

- [ ] MongoDB / Firebase persistent storage
- [ ] SMS/Email notifications (Twilio / SendGrid)
- [ ] ML-based crop yield prediction
- [ ] Multi-field support
- [ ] Mobile app (React Native)
- [ ] Weather API integration (OpenWeatherMap)
- [ ] Solar panel power monitoring

---

## 📄 License
MIT License — Free for educational and commercial use.
