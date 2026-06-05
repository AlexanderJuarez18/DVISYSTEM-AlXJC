"""
Application configuration and settings module.
Contains all configurable parameters for the drone monitoring application.
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
import json


@dataclass
class DatabaseConfig:
    """Database configuration settings."""
    type: str = "sqlite"
    path: str = "data/drone_monitor.db"
    backup_enabled: bool = True
    backup_interval_hours: int = 24


@dataclass
class DroneConfig:
    """Drone connection and telemetry settings."""
    connection_timeout: int = 30
    telemetry_update_rate: int = 1000  # milliseconds
    max_altitude_meters: float = 500.0
    max_speed_mps: float = 20.0
    battery_warning_level: int = 20
    battery_critical_level: int = 10


@dataclass
class NotificationConfig:
    """Notification service configuration."""
    email_enabled: bool = False
    email_smtp_server: str = ""
    email_smtp_port: int = 587
    email_username: str = ""
    email_password: str = ""
    email_recipients: list = field(default_factory=list)
    
    whatsapp_enabled: bool = False
    whatsapp_api_url: str = ""
    whatsapp_api_key: str = ""
    whatsapp_recipients: list = field(default_factory=list)
    
    telegram_enabled: bool = False
    telegram_bot_token: str = ""
    telegram_chat_ids: list = field(default_factory=list)
    
    sms_enabled: bool = False
    sms_api_url: str = ""
    sms_api_key: str = ""
    sms_recipients: list = field(default_factory=list)


@dataclass
class UIConfig:
    """User interface configuration."""
    theme: str = "dark"  # "light" or "dark"
    language: str = "es"  # Spanish
    sidebar_collapsed: bool = False
    window_width: int = 1920
    window_height: int = 1080
    show_minimap: bool = True
    grid_layout: str = "2x2"  # "1x1", "2x2", "3x3"


@dataclass
class MapConfig:
    """Map and geolocation settings."""
    provider: str = "leaflet"  # "leaflet" or "mapbox"
    mapbox_token: str = ""
    default_lat: float = 40.416775
    default_lon: float = -3.703790
    default_zoom: int = 15
    show_geofences: bool = True
    show_flight_path: bool = True


@dataclass
class AIDetectionConfig:
    """AI detection settings."""
    model_path: str = "models/yolov11.pt"
    confidence_threshold: float = 0.5
    detection_classes: list = field(default_factory=lambda: [
        "person", "vehicle", "animal", "fire", "smoke", "intrusion"
    ])
    enable_real_time: bool = True
    save_snapshots: bool = True
    snapshot_quality: int = 95


@dataclass
class FlightHubConfig:
    """DJI FlightHub 2 integration settings."""
    base_url: str = "https://flighthub.dji.com"
    auto_login: bool = False
    session_timeout: int = 3600  # seconds


@dataclass
class DJICloudConfig:
    """DJI Cloud API / FlightHub 2 connection settings."""
    # Connection mode: "demo", "flighthub", "cloud_api"
    mode: str = "demo"
    
    # API credentials (for Cloud API)
    api_key: str = ""
    api_secret: str = ""
    cloud_api_url: str = "https://cloud-api.dji.com"
    
    # FlightHub specific
    flighthub_url: str = "https://flighthub.dji.com"
    flighthub_enterprise_id: str = ""
    flighthub_username: str = ""
    flighthub_password: str = ""
    
    # Device settings
    device_sn: str = ""  # Drone serial number
    gateway_id: str = ""  # Dock gateway ID
    
    # Polling intervals (seconds)
    telemetry_poll_interval: float = 1.0
    status_poll_interval: float = 5.0
    
    # Feature flags
    enable_live_stream: bool = True
    enable_telemetry: bool = True
    enable_media_download: bool = False
    enable_telemetry: bool = True


@dataclass
class AppConfig:
    """Main application configuration."""
    app_name: str = "Drone Monitor Pro"
    version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    log_file: str = "logs/drone_monitor.log"
    data_dir: str = "data"
    assets_dir: str = "assets"
    
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    drone: DroneConfig = field(default_factory=DroneConfig)
    notifications: NotificationConfig = field(default_factory=NotificationConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    map: MapConfig = field(default_factory=MapConfig)
    ai_detection: AIDetectionConfig = field(default_factory=AIDetectionConfig)
    flighthub: FlightHubConfig = field(default_factory=FlightHubConfig)
    dji_cloud: DJICloudConfig = field(default_factory=DJICloudConfig)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'AppConfig':
        """Load configuration from JSON file."""
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            config = cls()
            for key, value in data.items():
                if hasattr(config, key):
                    current_value = getattr(config, key)
                    if isinstance(current_value, (DatabaseConfig, DroneConfig, NotificationConfig, UIConfig, MapConfig, AIDetectionConfig, FlightHubConfig, DJICloudConfig)):
                        if isinstance(value, dict):
                            setattr(config, key, current_value.__class__(**value))
                        else:
                            setattr(config, key, value)
                    else:
                        setattr(config, key, value)
            return config
        return cls()
    
    def save_to_file(self, filepath: str):
        """Save configuration to JSON file."""
        config_dict = {
            'app_name': self.app_name,
            'version': self.version,
            'debug': self.debug,
            'log_level': self.log_level,
            'log_file': self.log_file,
            'data_dir': self.data_dir,
            'assets_dir': self.assets_dir,
            'database': self.database.__dict__,
            'drone': self.drone.__dict__,
            'notifications': self.notifications.__dict__,
            'ui': self.ui.__dict__,
            'map': self.map.__dict__,
            'ai_detection': self.ai_detection.__dict__,
            'flighthub': self.flighthub.__dict__,
        }
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=4)


# Global configuration instance
config = AppConfig()


def get_config() -> AppConfig:
    """Get the global configuration instance."""
    return config


def get_data_path(filename: str) -> Path:
    """Get full path for data files."""
    return Path(config.data_dir) / filename


def get_assets_path(filename: str) -> Path:
    """Get full path for asset files."""
    return Path(config.assets_dir) / filename
