"""
Drone service for managing drone connection and telemetry.
Supports both simulation mode and real DJI Cloud API integration.
"""

import time
import random
import threading
from datetime import datetime
from typing import Optional, Callable, Dict, Any, List
from dataclasses import dataclass

from drone_monitor.core.config import get_config
from drone_monitor.core.logger import get_logger
from drone_monitor.database.models import DroneTelemetry, db

# Import DJI Cloud service
try:
    from .dji_cloud import DJICloudService, DJICloudConfig, DJIDroneStatus
    DJI_CLOUD_AVAILABLE = True
except ImportError:
    DJI_CLOUD_AVAILABLE = False
    DJICloudService = None
    DJICloudConfig = None
    DJIDroneStatus = None


logger = get_logger(__name__)


@dataclass
class DroneState:
    """Current drone state."""
    connected: bool = False
    drone_id: str = ""
    latitude: float = 0.0
    longitude: float = 0.0
    altitude: float = 0.0
    speed: float = 0.0
    battery_level: int = 100
    heading: float = 0.0
    satellites: int = 0
    gps_signal: str = "weak"
    camera_mode: str = "normal"
    storage_remaining: float = 0.0


class DroneService:
    """Service for managing drone connection and receiving telemetry.
    
    Supports two modes:
    - Simulation (demo): Uses simulated data for testing
    - DJI Cloud: Connects to real DJI drones via Cloud API / FlightHub 2
    """
    
    def __init__(self, use_dji_cloud: bool = False):
        self.config = get_config().drone
        self._state = DroneState()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._telemetry_callbacks: List[Callable[[DroneTelemetry], None]] = []
        self._connection_callbacks: List[Callable[[bool], None]] = []
        
        # DJI Cloud integration
        self._use_dji_cloud = use_dji_cloud and DJI_CLOUD_AVAILABLE
        self._dji_cloud_service: Optional[DJICloudService] = None
        
        # Demo coordinates (Madrid, Spain)
        self._base_lat = 40.416775
        self._base_lon = -3.703790
        
        logger.info(f"DroneService initialized (DJI Cloud: {self._use_dji_cloud})")
    
    @property
    def state(self) -> DroneState:
        """Get current drone state."""
        return self._state
    
    def connect(self, drone_id: str = "DJI-M4TD-001") -> bool:
        """
        Connect to the drone.
        
        Args:
            drone_id: Drone identifier (or device serial number for DJI Cloud)
        
        Returns:
            True if connection successful
        """
        # Use DJI Cloud if enabled
        if self._use_dji_cloud:
            return self._connect_dji_cloud(drone_id)
        
        # Otherwise use simulation
        return self._connect_simulated(drone_id)
    
    def _connect_dji_cloud(self, device_sn: str) -> bool:
        """Connect via DJI Cloud API."""
        try:
            logger.info(f"Connecting to DJI Cloud device: {device_sn}")
            
            # Get DJI Cloud config
            cloud_config = get_config().dji_cloud
            
            # Create DJI Cloud service
            dji_config = DJICloudConfig(
                mode=cloud_config.mode,
                api_key=cloud_config.api_key,
                api_secret=cloud_config.api_secret,
                base_url=cloud_config.cloud_api_url,
                flighthub_url=cloud_config.flighthub_url,
                device_sn=device_sn or cloud_config.device_sn,
                telemetry_poll_interval=cloud_config.telemetry_poll_interval,
                status_poll_interval=cloud_config.status_poll_interval,
                enable_telemetry=cloud_config.enable_telemetry,
                enable_live_stream=cloud_config.enable_live_stream
            )
            
            self._dji_cloud_service = DJICloudService(dji_config)
            
            # Register callbacks
            self._dji_cloud_service.register_telemetry_callback(
                self._on_dji_telemetry
            )
            self._dji_cloud_service.register_connection_callback(
                self._on_dji_connection
            )
            self._dji_cloud_service.register_error_callback(
                self._on_dji_error
            )
            
            # Connect
            if self._dji_cloud_service.connect(device_sn):
                # Sync initial state
                self._sync_from_dji_cloud()
                logger.info(f"Connected to DJI Cloud device: {device_sn}")
                return True
            else:
                logger.error(f"Failed to connect to DJI Cloud device: {device_sn}")
                return False
                
        except Exception as e:
            logger.error(f"DJI Cloud connection error: {e}")
            return False
    
    def _sync_from_dji_cloud(self):
        """Sync state from DJI Cloud service."""
        if self._dji_cloud_service:
            status = self._dji_cloud_service.status
            self._state = DroneState(
                connected=status.online,
                drone_id=status.device_sn,
                latitude=status.latitude,
                longitude=status.longitude,
                altitude=status.altitude,
                speed=status.speed,
                battery_level=status.battery_level,
                heading=status.heading,
                satellites=status.satellites,
                gps_signal=status.gps_signal,
                camera_mode=status.camera_mode,
                storage_remaining=status.storage_remaining
            )
    
    def _on_dji_telemetry(self, telemetry: DroneTelemetry):
        """Handle DJI Cloud telemetry updates."""
        # Notify local callbacks
        for callback in self._telemetry_callbacks:
            try:
                callback(telemetry)
            except Exception as e:
                logger.error(f"Error in telemetry callback: {e}")
    
    def _on_dji_connection(self, connected: bool, message: str):
        """Handle DJI Cloud connection changes."""
        logger.info(f"DJI Cloud connection: {connected} - {message}")
        for callback in self._connection_callbacks:
            try:
                callback(connected)
            except Exception as e:
                logger.error(f"Error in connection callback: {e}")
    
    def _on_dji_error(self, error: str):
        """Handle DJI Cloud errors."""
        logger.error(f"DJI Cloud error: {error}")
    
    def _connect_simulated(self, drone_id: str = "DJI-M4TD-001") -> bool:
        """Connect to simulated drone."""
        try:
            logger.info(f"Connecting to simulated drone: {drone_id}")
            
            # Simulate connection delay
            time.sleep(1)
            
            # Initialize drone state
            self._state = DroneState(
                connected=True,
                drone_id=drone_id,
                latitude=self._base_lat + random.uniform(-0.01, 0.01),
                longitude=self._base_lon + random.uniform(-0.01, 0.01),
                altitude=50.0,
                speed=0.0,
                battery_level=random.randint(80, 100),
                heading=random.randint(0, 360),
                satellites=random.randint(8, 15),
                gps_signal="strong",
                storage_remaining=random.uniform(20, 50)
            )
            
            # Start telemetry updates
            self._start_telemetry()
            
            # Notify connection callbacks
            for callback in self._connection_callbacks:
                callback(True)
            
            logger.info(f"Drone connected: {drone_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to drone: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from the drone."""
        # Disconnect from DJI Cloud if connected
        if self._dji_cloud_service:
            self._dji_cloud_service.disconnect()
            self._dji_cloud_service = None
        
        self._running = False
        
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        
        self._state = DroneState(connected=False)
        
        # Notify disconnection callbacks
        for callback in self._connection_callbacks:
            callback(False)
        
        logger.info("Drone disconnected")
    
    def _start_telemetry(self):
        """Start receiving telemetry updates."""
        if self._running:
            return
        
        # If using DJI Cloud, the service handles its own telemetry
        if self._use_dji_cloud and self._dji_cloud_service:
            # DJI Cloud service has its own polling thread
            logger.info("Using DJI Cloud telemetry")
            return
        
        self._running = True
        self._thread = threading.Thread(target=self._telemetry_loop, daemon=True)
        self._thread.start()
    
    def _telemetry_loop(self):
        """Telemetry update loop (runs in separate thread)."""
        # If using DJI Cloud, sync state from it
        if self._use_dji_cloud and self._dji_cloud_service:
            while self._running:
                try:
                    self._sync_from_dji_cloud()
                    time.sleep(self.config.telemetry_update_rate / 1000.0)
                except Exception as e:
                    logger.error(f"Error syncing from DJI Cloud: {e}")
                    time.sleep(1.0)
            return
        
        # Otherwise use simulation
        update_interval = self.config.telemetry_update_rate / 1000.0
        
        while self._running:
            try:
                # Simulate telemetry data
                self._update_telemetry()
                
                # Save to database
                telemetry = DroneTelemetry(
                    timestamp=datetime.now().isoformat(),
                    latitude=self._state.latitude,
                    longitude=self._state.longitude,
                    altitude=self._state.altitude,
                    speed=self._state.speed,
                    battery_level=self._state.battery_level,
                    heading=self._state.heading,
                    connection_status="connected" if self._state.connected else "disconnected",
                    drone_id=self._state.drone_id
                )
                db.save_telemetry(telemetry)
                
                # Notify callbacks
                for callback in self._telemetry_callbacks:
                    callback(telemetry)
                
                time.sleep(update_interval)
                
            except Exception as e:
                logger.error(f"Error in telemetry loop: {e}")
                time.sleep(update_interval)
    
    def _update_telemetry(self):
        """Update simulated telemetry data."""
        if not self._state.connected:
            return
        
        # Simulate movement
        lat_delta = random.uniform(-0.0001, 0.0001)
        lon_delta = random.uniform(-0.0001, 0.0001)
        
        self._state.latitude += lat_delta
        self._state.longitude += lon_delta
        
        # Update other values
        self._state.altitude += random.uniform(-1, 1)
        self._state.altitude = max(10, min(500, self._state.altitude))
        
        self._state.speed = random.uniform(0, 15)
        
        # Battery drain
        self._state.battery_level -= random.uniform(0, 0.1)
        self._state.battery_level = max(0, self._state.battery_level)
        
        # Heading change
        self._state.heading += random.uniform(-5, 5)
        self._state.heading = self._state.heading % 360
    
    def register_telemetry_callback(self, callback: Callable[[DroneTelemetry], None]):
        """Register callback for telemetry updates."""
        if callback not in self._telemetry_callbacks:
            self._telemetry_callbacks.append(callback)
    
    def register_connection_callback(self, callback: Callable[[bool], None]):
        """Register callback for connection status changes."""
        if callback not in self._connection_callbacks:
            self._connection_callbacks.append(callback)
    
    def get_current_telemetry(self) -> Optional[DroneTelemetry]:
        """Get current telemetry data."""
        if self._state.connected:
            return DroneTelemetry(
                timestamp=datetime.now().isoformat(),
                latitude=self._state.latitude,
                longitude=self._state.longitude,
                altitude=self._state.altitude,
                speed=self._state.speed,
                battery_level=self._state.battery_level,
                heading=self._state.heading,
                connection_status="connected",
                drone_id=self._state.drone_id
            )
        return None
    
    def get_battery_status(self) -> Dict[str, Any]:
        """Get battery status information."""
        level = self._state.battery_level
        
        if level > self.config.battery_warning_level:
            status = "normal"
            color = "green"
        elif level > self.config.battery_critical_level:
            status = "warning"
            color = "orange"
        else:
            status = "critical"
            color = "red"
        
        return {
            "level": level,
            "status": status,
            "color": color,
            "estimated_flight_time": int(level * 2)  # rough estimate
        }


# Singleton instance
drone_service = DroneService()
