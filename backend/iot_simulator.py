"""
IoT Sensor Simulator
Simulates ESP32/Arduino sensor data for:
- Soil Moisture Sensor
- Temperature Sensor (DHT22)
- Humidity Sensor (DHT22)
- Water Level Sensor
- Light Intensity (LDR)
- Rain Sensor
"""

import random
import time
from datetime import datetime


class SensorSimulator:
    def __init__(self):
        # Base values mimicking real agricultural conditions
        self._soil_moisture = 45.0  # percentage
        self._temperature = 26.0    # Celsius
        self._humidity = 60.0       # percentage
        self._water_level = 75.0    # percentage
        self._light_intensity = 600  # lux
        self._rain = False
        self._pump_active = False
        self.field_id = "FIELD-001"
        self.device_id = "ESP32-FARM-01"

    def _fluctuate(self, value, delta, min_val, max_val):
        """Simulate natural sensor fluctuation"""
        change = random.uniform(-delta, delta)
        return round(max(min_val, min(max_val, value + change)), 2)

    def read_sensors(self):
        """Generate realistic sensor readings"""
        hour = datetime.now().hour

        # Temperature: higher during day (8am-6pm)
        if 8 <= hour <= 18:
            self._temperature = self._fluctuate(self._temperature, 0.8, 15, 42)
        else:
            self._temperature = self._fluctuate(self._temperature, 0.4, 10, 28)

        # Humidity: inverse relationship with temperature
        humidity_target = 80 - (self._temperature * 0.5)
        self._humidity = self._fluctuate(self._humidity, 1.2, 20, 95)

        # Soil moisture decreases over time; pump refills it
        if self._pump_active:
            self._soil_moisture = min(90, self._soil_moisture + random.uniform(1, 3))
        else:
            self._soil_moisture = self._fluctuate(self._soil_moisture, 0.5, 5, 95)
            self._soil_moisture = max(5, self._soil_moisture - random.uniform(0, 0.3))

        # Water level in tank
        if self._pump_active:
            self._water_level = max(5, self._water_level - random.uniform(0.5, 1.5))
        else:
            self._water_level = self._fluctuate(self._water_level, 0.2, 5, 100)

        # Light: simulate day/night
        if 6 <= hour <= 19:
            self._light_intensity = self._fluctuate(self._light_intensity, 50, 200, 1200)
        else:
            self._light_intensity = self._fluctuate(self._light_intensity, 10, 0, 50)

        # Rain simulation (random event)
        self._rain = random.random() < 0.05  # 5% chance
        if self._rain:
            self._soil_moisture = min(95, self._soil_moisture + random.uniform(5, 15))
            self._humidity = min(95, self._humidity + random.uniform(5, 15))

        return {
            "type": "SENSOR_READING",
            "device_id": self.device_id,
            "field_id": self.field_id,
            "timestamp_iso": datetime.now().isoformat(),
            "soil_moisture": round(self._soil_moisture, 2),
            "temperature": round(self._temperature, 2),
            "humidity": round(self._humidity, 2),
            "water_level": round(self._water_level, 2),
            "light_intensity": round(self._light_intensity, 2),
            "rain_detected": self._rain,
            "pump_active": self._pump_active
        }

    def toggle_pump(self, state: bool):
        self._pump_active = state
        return self._pump_active


class AlertEngine:
    """Generates smart alerts and recommendations based on sensor data"""

    THRESHOLDS = {
        "soil_moisture": {"low": 20, "high": 85},
        "temperature": {"low": 10, "high": 38},
        "humidity": {"low": 25, "high": 90},
        "water_level": {"low": 15, "high": 95},
    }

    @classmethod
    def analyze(cls, data: dict) -> dict:
        alerts = []
        recommendations = []
        status = "NORMAL"

        sm = data.get("soil_moisture", 50)
        temp = data.get("temperature", 25)
        hum = data.get("humidity", 60)
        wl = data.get("water_level", 70)
        rain = data.get("rain_detected", False)

        # --- Soil Moisture ---
        if sm < cls.THRESHOLDS["soil_moisture"]["low"]:
            alerts.append({"type": "WARNING", "sensor": "Soil Moisture", "message": f"Soil moisture critically low ({sm}%). Irrigation needed!"})
            recommendations.append("🌱 Activate irrigation pump immediately. Soil is too dry.")
            status = "WARNING"
        elif sm < 35:
            alerts.append({"type": "INFO", "sensor": "Soil Moisture", "message": f"Soil moisture low ({sm}%). Consider irrigation soon."})
            recommendations.append("💧 Schedule irrigation within the next 2 hours.")
        elif sm > cls.THRESHOLDS["soil_moisture"]["high"]:
            alerts.append({"type": "WARNING", "sensor": "Soil Moisture", "message": f"Soil is over-saturated ({sm}%). Risk of root rot."})
            recommendations.append("🚫 Stop irrigation. Check for drainage issues.")
            status = "WARNING"

        # --- Temperature ---
        if temp > cls.THRESHOLDS["temperature"]["high"]:
            alerts.append({"type": "DANGER", "sensor": "Temperature", "message": f"Temperature too high ({temp}°C). Crop stress risk!"})
            recommendations.append("🌡️ Deploy shade nets and increase irrigation frequency.")
            status = "DANGER"
        elif temp < cls.THRESHOLDS["temperature"]["low"]:
            alerts.append({"type": "WARNING", "sensor": "Temperature", "message": f"Temperature too low ({temp}°C). Frost risk possible."})
            recommendations.append("❄️ Cover sensitive crops. Use frost protection methods.")
            status = "WARNING"

        # --- Humidity ---
        if hum > cls.THRESHOLDS["humidity"]["high"]:
            alerts.append({"type": "WARNING", "sensor": "Humidity", "message": f"High humidity ({hum}%). Fungal disease risk."})
            recommendations.append("🍄 Improve ventilation. Monitor for fungal signs.")
        elif hum < cls.THRESHOLDS["humidity"]["low"]:
            alerts.append({"type": "INFO", "sensor": "Humidity", "message": f"Low humidity ({hum}%). Increase misting."})

        # --- Water Level ---
        if wl < cls.THRESHOLDS["water_level"]["low"]:
            alerts.append({"type": "DANGER", "sensor": "Water Tank", "message": f"Water tank critically low ({wl}%). Refill urgently!"})
            recommendations.append("🚰 Refill water tank immediately before irrigation fails.")
            status = "DANGER"
        elif wl < 30:
            alerts.append({"type": "WARNING", "sensor": "Water Tank", "message": f"Water tank at {wl}%. Plan refilling soon."})

        # --- Rain ---
        if rain:
            alerts.append({"type": "INFO", "sensor": "Rain Sensor", "message": "Rain detected. Suspending automated irrigation."})
            recommendations.append("🌧️ Rain detected — irrigation paused automatically.")

        # --- Overall crop health ---
        if not alerts:
            recommendations.append("✅ All conditions are optimal. Crops are healthy!")

        # Irrigation recommendation
        irrigation_score = (100 - sm) * 0.6 + (temp / 40) * 0.3 + (1 - hum / 100) * 0.1
        if irrigation_score > 60 and not rain:
            irrigation_rec = "High"
        elif irrigation_score > 35 and not rain:
            irrigation_rec = "Moderate"
        else:
            irrigation_rec = "Low" if not rain else "None (Rain Active)"

        return {
            "status": status,
            "alerts": alerts,
            "recommendations": recommendations,
            "irrigation_recommendation": irrigation_rec,
            "crop_health_score": max(0, min(100, round(100 - (len(alerts) * 15), 0))),
            "alert_count": len(alerts)
        }


# Singleton instances
sensor = SensorSimulator()
alert_engine = AlertEngine()