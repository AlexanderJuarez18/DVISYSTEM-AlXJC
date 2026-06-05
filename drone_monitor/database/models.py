"""
Database models and connection management.
Provides SQLite database setup and ORM-like models for the application.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field, asdict
from enum import Enum

from ..core.logger import get_logger
from drone_monitor.core.config import get_config


logger = get_logger(__name__)


class RiskLevel(Enum):
    """Risk level enumeration for detections."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DetectionType(Enum):
    """Types of AI detections."""
    PERSON = "person"
    VEHICLE = "vehicle"
    ANIMAL = "animal"
    FIRE = "fire"
    SMOKE = "smoke"
    INTRUSION = "intrusion"
    UNKNOWN = "unknown"


@dataclass
class Detection:
    """Detection event data model."""
    id: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    detection_type: str = DetectionType.UNKNOWN.value
    confidence: float = 0.0
    risk_level: str = RiskLevel.LOW.value
    latitude: float = 0.0
    longitude: float = 0.0
    altitude: float = 0.0
    image_path: Optional[str] = None
    video_path: Optional[str] = None
    description: str = ""
    processed: bool = False


@dataclass
class EmergencyEvent:
    """Emergency event data model."""
    id: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    latitude: float = 0.0
    longitude: float = 0.0
    operator_id: str = ""
    operator_name: str = ""
    description: str = ""
    screenshot_path: Optional[str] = None
    notifications_sent: str = "[]"  # JSON array of notification types
    status: str = "active"  # active, resolved


@dataclass
class DroneTelemetry:
    """Drone telemetry data model."""
    id: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    latitude: float = 0.0
    longitude: float = 0.0
    altitude: float = 0.0
    speed: float = 0.0
    battery_level: int = 100
    heading: float = 0.0
    connection_status: str = "disconnected"
    drone_id: str = ""


@dataclass
class FlightPath:
    """Flight path data model."""
    id: Optional[int] = None
    start_time: str = field(default_factory=lambda: datetime.now().isoformat())
    end_time: Optional[str] = None
    drone_id: str = ""
    path_data: str = "[]"  # JSON array of coordinates
    total_distance: float = 0.0
    max_altitude: float = 0.0
    detection_count: int = 0


@dataclass
class Geofence:
    """Geofence zone data model."""
    id: Optional[int] = None
    name: str = ""
    zone_type: str = "restricted"  # restricted, warning, safe
    coordinates: str = "[]"  # JSON array of polygon coordinates
    color: str = "#FF0000"
    active: bool = True


class DatabaseManager:
    """SQLite database manager with connection pooling."""
    
    _instance: Optional['DatabaseManager'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        config = get_config()
        self.db_path = config.database.path
        self._ensure_data_directory()
        self._initialized = True
        self._init_database()
    
    def _ensure_data_directory(self):
        """Create data directory if it doesn't exist."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Initialize database schema."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Detections table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                detection_type TEXT NOT NULL,
                confidence REAL DEFAULT 0.0,
                risk_level TEXT DEFAULT 'low',
                latitude REAL DEFAULT 0.0,
                longitude REAL DEFAULT 0.0,
                altitude REAL DEFAULT 0.0,
                image_path TEXT,
                video_path TEXT,
                description TEXT,
                processed INTEGER DEFAULT 0
            )
        """)
        
        # Emergency events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emergency_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                latitude REAL DEFAULT 0.0,
                longitude REAL DEFAULT 0.0,
                operator_id TEXT,
                operator_name TEXT,
                description TEXT,
                screenshot_path TEXT,
                notifications_sent TEXT DEFAULT '[]',
                status TEXT DEFAULT 'active'
            )
        """)
        
        # Drone telemetry table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS drone_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                latitude REAL DEFAULT 0.0,
                longitude REAL DEFAULT 0.0,
                altitude REAL DEFAULT 0.0,
                speed REAL DEFAULT 0.0,
                battery_level INTEGER DEFAULT 100,
                heading REAL DEFAULT 0.0,
                connection_status TEXT DEFAULT 'disconnected',
                drone_id TEXT
            )
        """)
        
        # Flight paths table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS flight_paths (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT NOT NULL,
                end_time TEXT,
                drone_id TEXT,
                path_data TEXT DEFAULT '[]',
                total_distance REAL DEFAULT 0.0,
                max_altitude REAL DEFAULT 0.0,
                detection_count INTEGER DEFAULT 0
            )
        """)
        
        # Geofences table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS geofences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                zone_type TEXT DEFAULT 'restricted',
                coordinates TEXT DEFAULT '[]',
                color TEXT DEFAULT '#FF0000',
                active INTEGER DEFAULT 1
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_detections_timestamp ON detections(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_detections_type ON detections(detection_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_emergency_timestamp ON emergency_events(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_telemetry_timestamp ON drone_telemetry(timestamp)")
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at: {self.db_path}")
    
    # Detection methods
    def save_detection(self, detection: Detection) -> int:
        """Save a detection event to the database."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO detections 
            (timestamp, detection_type, confidence, risk_level, latitude, longitude, 
             altitude, image_path, video_path, description, processed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            detection.timestamp,
            detection.detection_type,
            detection.confidence,
            detection.risk_level,
            detection.latitude,
            detection.longitude,
            detection.altitude,
            detection.image_path,
            detection.video_path,
            detection.description,
            1 if detection.processed else 0
        ))
        
        detection_id = cursor.lastrowid
        conn.commit()
        conn.close()
        logger.info(f"Detection saved with ID: {detection_id}")
        return detection_id
    
    def get_detections(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        detection_type: Optional[str] = None,
        risk_level: Optional[str] = None,
        limit: int = 100
    ) -> List[Detection]:
        """Get detections with optional filters."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM detections WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date)
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date)
        if detection_type:
            query += " AND detection_type = ?"
            params.append(detection_type)
        if risk_level:
            query += " AND risk_level = ?"
            params.append(risk_level)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [Detection(**dict(row)) for row in rows]
    
    def get_detection_count(self) -> int:
        """Get total detection count."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM detections")
        result = cursor.fetchone()
        conn.close()
        return result['count'] if result else 0
    
    # Emergency event methods
    def save_emergency_event(self, event: EmergencyEvent) -> int:
        """Save an emergency event to the database."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO emergency_events 
            (timestamp, latitude, longitude, operator_id, operator_name, 
             description, screenshot_path, notifications_sent, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event.timestamp,
            event.latitude,
            event.longitude,
            event.operator_id,
            event.operator_name,
            event.description,
            event.screenshot_path,
            event.notifications_sent,
            event.status
        ))
        
        event_id = cursor.lastrowid
        conn.commit()
        conn.close()
        logger.info(f"Emergency event saved with ID: {event_id}")
        return event_id
    
    def get_emergency_events(self, limit: int = 50) -> List[EmergencyEvent]:
        """Get emergency events."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM emergency_events 
            ORDER BY timestamp DESC LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [EmergencyEvent(**dict(row)) for row in rows]
    
    def update_emergency_status(self, event_id: int, status: str):
        """Update emergency event status."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE emergency_events SET status = ? WHERE id = ?", (status, event_id))
        conn.commit()
        conn.close()
    
    # Telemetry methods
    def save_telemetry(self, telemetry: DroneTelemetry):
        """Save drone telemetry to the database."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO drone_telemetry 
            (timestamp, latitude, longitude, altitude, speed, battery_level, 
             heading, connection_status, drone_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            telemetry.timestamp,
            telemetry.latitude,
            telemetry.longitude,
            telemetry.altitude,
            telemetry.speed,
            telemetry.battery_level,
            telemetry.heading,
            telemetry.connection_status,
            telemetry.drone_id
        ))
        
        conn.commit()
        conn.close()
    
    def get_latest_telemetry(self) -> Optional[DroneTelemetry]:
        """Get the most recent telemetry data."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM drone_telemetry 
            ORDER BY timestamp DESC LIMIT 1
        """)
        row = cursor.fetchone()
        conn.close()
        return DroneTelemetry(**dict(row)) if row else None
    
    # Geofence methods
    def save_geofence(self, geofence: Geofence) -> int:
        """Save a geofence to the database."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO geofences (name, zone_type, coordinates, color, active)
            VALUES (?, ?, ?, ?, ?)
        """, (
            geofence.name,
            geofence.zone_type,
            geofence.coordinates,
            geofence.color,
            1 if geofence.active else 0
        ))
        
        geofence_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return geofence_id
    
    def get_geofences(self, active_only: bool = True) -> List[Geofence]:
        """Get geofences."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM geofences"
        if active_only:
            query += " WHERE active = 1"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        return [Geofence(**dict(row)) for row in rows]
    
    def delete_geofence(self, geofence_id: int):
        """Delete a geofence."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM geofences WHERE id = ?", (geofence_id,))
        conn.commit()
        conn.close()


# Singleton instance
db = DatabaseManager()
