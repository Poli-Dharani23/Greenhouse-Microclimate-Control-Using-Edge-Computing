"""
Greenhouse Sensor Simulator Module
Simulates realistic microclimate dynamics, gradual environmental stress,
sensor measurement noise, and 8-stage automated demo scenarios.
"""

import time
import random
from datetime import datetime

class SensorSimulator:
    def __init__(self):
        self.current_temp = 24.5
        self.current_humidity = 58.0
        self.current_soil = 55.0
        self.current_light = 620.0

        self.target_temp = 24.5
        self.target_humidity = 58.0
        self.target_soil = 55.0
        self.target_light = 620.0

        self.sequence_id = 0
        self.mode = 'NORMAL'
        self.is_demo = False
        self.demo_stage_index = 0
        self.demo_remaining_seconds = 0

        self.demo_stages = [
            {'stage': 1, 'title': 'Normal Baseline', 'target_t': 24.5, 'target_h': 58.0, 'target_s': 56.0, 'target_l': 620, 'duration': 8},
            {'stage': 2, 'title': 'Solar Heating (Temp > 30°C)', 'target_t': 31.8, 'target_h': 52.0, 'target_s': 53.0, 'target_l': 780, 'duration': 10},
            {'stage': 3, 'title': 'Critical Heat Wave (Temp > 35°C)', 'target_t': 36.5, 'target_h': 46.0, 'target_s': 48.0, 'target_l': 850, 'duration': 10},
            {'stage': 4, 'title': 'Evaporative Soil Loss (< 40%)', 'target_t': 32.0, 'target_h': 54.0, 'target_s': 34.0, 'target_l': 720, 'duration': 10},
            {'stage': 5, 'title': 'Critical Root Drought (< 25%)', 'target_t': 28.5, 'target_h': 56.0, 'target_s': 22.0, 'target_l': 650, 'duration': 10},
            {'stage': 6, 'title': 'Cloud Cover (< 300 lux)', 'target_t': 23.0, 'target_h': 68.0, 'target_s': 42.0, 'target_l': 180, 'duration': 10},
            {'stage': 7, 'title': 'Grow Light & Humidity Stress', 'target_t': 24.0, 'target_h': 73.0, 'target_s': 45.0, 'target_l': 250, 'duration': 10},
            {'stage': 8, 'title': 'Equilibrium Restored', 'target_t': 24.2, 'target_h': 58.0, 'target_s': 56.0, 'target_l': 600, 'duration': 10}
        ]

    def reset(self):
        self.current_temp = 24.5
        self.current_humidity = 58.0
        self.current_soil = 55.0
        self.current_light = 620.0
        self.target_temp = 24.5
        self.target_humidity = 58.0
        self.target_soil = 55.0
        self.target_light = 620.0
        self.sequence_id = 0
        self.mode = 'NORMAL'
        self.is_demo = False
        self.demo_stage_index = 0
        self.demo_remaining_seconds = 0

    def set_mode(self, mode):
        self.mode = mode
        self.is_demo = False
        if mode == 'NORMAL':
            self.target_temp, self.target_humidity, self.target_soil, self.target_light = 24.5, 58.0, 56.0, 620.0
        elif mode == 'HIGH_TEMP':
            self.target_temp, self.target_humidity = 37.0, 45.0
        elif mode == 'LOW_SOIL':
            self.target_soil = 21.0
        elif mode == 'HIGH_HUMIDITY':
            self.target_humidity = 82.0
        elif mode == 'LOW_LIGHT':
            self.target_light = 170.0
        elif mode == 'RANDOM_STRESS':
            self.target_temp, self.target_humidity, self.target_soil, self.target_light = 34.0, 75.0, 32.0, 220.0

    def start_demo(self):
        self.is_demo = True
        self.demo_stage_index = 0
        stage = self.demo_stages[0]
        self.target_temp, self.target_humidity, self.target_soil, self.target_light = stage['target_t'], stage['target_h'], stage['target_s'], stage['target_l']
        self.demo_remaining_seconds = stage['duration']

    def stop_demo(self):
        self.is_demo = False
        self.set_mode('NORMAL')

    def generate_reading(self):
        self.sequence_id += 1

        # Demo scenario transition handler
        if self.is_demo:
            self.demo_remaining_seconds -= 2
            if self.demo_remaining_seconds <= 0:
                if self.demo_stage_index < len(self.demo_stages) - 1:
                    self.demo_stage_index += 1
                    nxt = self.demo_stages[self.demo_stage_index]
                    self.target_temp, self.target_humidity, self.target_soil, self.target_light = nxt['target_t'], nxt['target_h'], nxt['target_s'], nxt['target_l']
                    self.demo_remaining_seconds = nxt['duration']
                else:
                    self.is_demo = False
                    self.set_mode('NORMAL')

        # Realistic thermal inertia: exponential approach towards target
        alpha = 0.20
        self.current_temp += (self.target_temp - self.current_temp) * alpha
        self.current_humidity += (self.target_humidity - self.current_humidity) * alpha
        self.current_soil += (self.target_soil - self.current_soil) * alpha
        self.current_light += (self.target_light - self.current_light) * alpha

        # Small sensor measurement noise
        temp_val = self.current_temp + random.uniform(-0.25, 0.25)
        humidity_val = self.current_humidity + random.uniform(-0.5, 0.5)
        soil_val = self.current_soil + random.uniform(-0.4, 0.4)
        light_val = self.current_light + random.uniform(-10.0, 10.0)

        # Synthetic sensor spike injection (~5% probability) to demonstrate median filter effectiveness
        if random.random() < 0.05 and self.sequence_id > 5:
            spike_sensor = random.randint(0, 3)
            if spike_sensor == 0: temp_val += random.choice([8.0, -6.5])
            elif spike_sensor == 1: humidity_val += random.choice([16.0, -14.0])
            elif spike_sensor == 2: soil_val += random.choice([18.0, -15.0])
            else: light_val += random.choice([380.0, -320.0])

        now_str = datetime.now().strftime('%H:%M:%S')

        return {
            'id': self.sequence_id,
            'timestamp': now_str,
            'temperature': round(max(-5.0, min(60.0, temp_val)), 1),
            'humidity': round(max(5.0, min(99.0, humidity_val)), 1),
            'soil_moisture': round(max(2.0, min(99.0, soil_val)), 1),
            'light_intensity': int(max(0, min(2000, light_val)))
        }
