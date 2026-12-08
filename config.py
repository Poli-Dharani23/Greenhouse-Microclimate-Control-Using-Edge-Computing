"""
Greenhouse Microclimate Control Configuration
Thresholds, physical boundaries, and simulation timings.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'greenhouse.db')

# Microclimate Thresholds
THRESHOLDS = {
    'temperature': {
        'normal_min': 18.0,
        'normal_max': 30.0,
        'warning': 30.0,
        'critical': 35.0,
    },
    'humidity': {
        'normal_min': 40.0,
        'normal_max': 70.0,
        'warning': 70.0,
    },
    'soil_moisture': {
        'normal_min': 40.0,
        'normal_max': 70.0,
        'low_warning': 40.0,
        'critical_low': 25.0,
    },
    'light_intensity': {
        'normal_min': 300.0,
        'normal_max': 800.0,
        'low_warning': 300.0,
    }
}

# Physical bounds for validation
PHYSICAL_LIMITS = {
    'temperature': (-10.0, 65.0),
    'humidity': (0.0, 100.0),
    'soil_moisture': (0.0, 100.0),
    'light_intensity': (0.0, 3000.0),
}

# Edge Computing Settings
MEDIAN_WINDOW_SIZE = 5
SIMULATION_INTERVAL_SECONDS = 2
SUMMARY_INTERVAL_COUNT = 5  # Store cloud summary every 5 edge samples (10 sec)
