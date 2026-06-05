"""
DJI Cloud API integration service for FlightHub 2.
Provides real-time telemetry and drone control via DJI Cloud API.
"""

import json
import time
import threading
import asyncio
import aiohttp
from datetime import datetime
from typing import Optional, Callable, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum

from ..core.logger import get_logger
from drone_monitor.database.models import DroneTelemetry, db


logger = get_logger(__name__)


class ConnectionMode(Enum):
    """Connection mode for DJI Cloud API."""
    FLIGHTHUB = "flighthub"  # Via DJI FlightHub 2
    CLOUD_API = "cloud_api"  # Direct Cloud API
    DEMO = "demo"  # Simulation mode


@dataclass
class DJICloudConfig:
    """Configuration for DJI Cloud API connection."""
    # Connection settings
    mode: str = ConnectionMode.DEMO.value
    api_key: str = ""
    api_secret: str = ""
    base_url: str = "https://cloud-api.dji.com"
    
    # FlightHub specific
    flighthub_url: str = "https://flighthub.dji.com"
    flighthub_enterprise_id: str = ""
    
    # Device settings
    device_sn: str = ""  # Serial number of the drone/dock
    gateway_id: str = ""  # Gateway ID for the device
    
    # Polling settings
    telemetry_poll_interval: float = 1.0  # seconds
    status_poll_interval: float = 5.0  # seconds
    
    # Feature flags
    enable_live_stream: bool = True
    enable_telemetry: bool = True
    enable_media_download: bool = False


@dataclass
class DJIDroneStatus:
    """Extended drone status from DJI Cloud API."""
    # Basic info
    device_sn: str = ""
    device_name: str = ""
    device_model: str = ""
    online: bool = False
    
    # Flight status
    flight_status: str = "ground"  # ground, taking_off, in_flight, landing, landed
    flight_mode: str = ""
    
    # Position
    latitude: float = 0.0
    longitude: float = 0.0
    altitude: float = 0.0  # Relative altitude (m)
    absolute_altitude: float = 0.0  # Absolute altitude (m)
    
    # Movement
    speed: float = 0.0  # m/s
    heading: float = 0.0  # degrees
    vertical_speed: float = 0.0  # m/s
    
    # Battery
    battery_level: int = 100  # percentage
    battery_voltage: int = 0  # mV
    battery_temperature: float = 0.0  # celsius
    
    # GPS
    gps_signal: str = "weak"
    satellites: int = 0
    gps_positioning_status: str = ""
    
    # Storage
    storage_remaining: float = 0.0  # GB
    
    # Camera/Gimbal
    camera_mode: str = "normal"
    gimbal_angle: Dict[str, float] = field(default_factory=lambda: {"pitch": 0, "roll": 0, "yaw": 0})
    
    # RTH
    rth_altitude: float = 0.0
    low_battery_warning: bool = False
    critical_battery: bool = False
    
    # Timestamp
    last_update: str = ""


class DJICloudService:
    """
    Service for integrating with DJI Cloud API / FlightHub 2.
    Provides real-time telemetry, device status, and control capabilities.
    """
    
    def __init__(self, config: Optional[DJICloudConfig] = None):
        self.config = config or DJICloudConfig()
        self._status = DJIDroneStatus()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._session: Optional[aiohttp.ClientSession] = None
        
        # Callbacks
        self._telemetry_callbacks: List[Callable[[DroneTelemetry], None]] = []
        self._status_callbacks: List[Callable[[DJIDroneStatus], None]] = []
        self._connection_callbacks: List[Callable[[bool, str], None]] = []
        self._error_callbacks: List[Callable[[str], None]] = []
        
        # Token
        self._access_token: Optional[str] = None
        self._token_expires_at: float = 0
        
        logger.info(f"DJI Cloud Service initialized in {self.config.mode} mode")
    
    @property
    def status(self) -> DJIDroneStatus:
        """Get current drone status."""
        return self._status
    
    @property
    def is_connected(self) -> bool:
        """Check if connected to DJI Cloud."""
        return self._status.online and self._access_token is not None
    
    # ==================== Authentication ====================
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def authenticate(self) -> bool:
        """
        Authenticate with DJI Cloud API.
        
        Returns:
            True if authentication successful
        """
        if self.config.mode == ConnectionMode.DEMO.value:
            logger.info("Demo mode - skipping authentication")
            return True
        
        try:
            auth_url = f"{self.config.base_url}/v1/iam/authen/login"
            payload = {
                "app_key": self.config.api_key,
                "app_secret": self.config.api_secret,
                "expires_in": 7200  # 2 hours
            }
            
            session = await self._get_session()
            async with session.post(auth_url, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    self._access_token = data.get("access_token")
                    self._token_expires_at = time.time() + data.get("expires_in", 7200)
                    logger.info("Successfully authenticated with DJI Cloud API")
                    return True
                else:
                    error = await response.text()
                    logger.error(f"Authentication failed: {response.status} - {error}")
                    return False
                    
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    async def _ensure_authenticated(self) -> bool:
        """Ensure we have a valid token."""
        if self._access_token and time.time() < self._token_expires_at - 300:
            return True
        return await self.authenticate()
    
    # ==================== Connection ====================
    
    def connect(self, device_sn: str = "") -> bool:
        """
        Connect to DJI Cloud and start receiving telemetry.
        
        Args:
            device_sn: Device serial number (drone or dock)
        
        Returns:
            True if connection successful
        """
        if device_sn:
            self.config.device_sn = device_sn
        
        # Run async connection in sync context
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(self._connect_async())
            loop.close()
            return result
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False
    
    async def _connect_async(self) -> bool:
        """Async connection implementation."""
        try:
            # Authenticate
            if not await self._ensure_authenticated():
                self._notify_connection(False, "Authentication failed")
                return False
            
            # Get device info
            if self.config.device_sn:
                if not await self._fetch_device_status():
                    self._notify_connection(False, "Device not found or offline")
                    return False
            
            # Start polling
            self._running = True
            self._thread = threading.Thread(target=self._poll_loop, daemon=True)
            self._thread.start()
            
            self._notify_connection(True, "Connected")
            logger.info(f"Connected to DJI Cloud device: {self.config.device_sn}")
            return True
            
        except Exception as e:
            logger.error(f"Connection error: {e}")
            self._notify_connection(False, str(e))
            return False
    
    def disconnect(self):
        """Disconnect from DJI Cloud."""
        self._running = False
        
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        
        if self._session and not self._session.closed:
            asyncio.run(self._session.close())
        
        self._status = DJIDroneStatus()
        self._notify_connection(False, "Disconnected")
        logger.info("Disconnected from DJI Cloud")
    
    # ==================== API Calls ====================
    
    async def _fetch_device_status(self) -> bool:
        """Fetch device status from DJI Cloud API."""
        if self.config.mode == ConnectionMode.DEMO.value:
            self._status = self._get_demo_status()
            return True
        
        try:
            url = f"{self.config.base_url}/v1/device/{self.config.device_sn}/status"
            headers = {"Authorization": f"Bearer {self._access_token}"}
            
            session = await self._get_session()
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    self._parse_device_status(data)
                    return True
                else:
                    logger.error(f"Failed to fetch device status: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error fetching device status: {e}")
            return False
    
    def _parse_device_status(self, data: Dict[str, Any]):
        """Parse device status from API response."""
        self._status = DJIDroneStatus(
            device_sn=data.get("deviceSN", ""),
            device_name=data.get("deviceName", ""),
            device_model=data.get("deviceModel", ""),
            online=data.get("online", False),
            flight_status=data.get("flightStatus", "ground"),
            flight_mode=data.get("flightMode", ""),
            latitude=data.get("position", {}).get("latitude", 0.0),
            longitude=data.get("position", {}).get("longitude", 0.0),
            altitude=data.get("position", {}).get("relativeAltitude", 0.0),
            absolute_altitude=data.get("position", {}).get("absoluteAltitude", 0.0),
            speed=data.get("flightSpeed", 0.0),
            heading=data.get("heading", 0.0),
            vertical_speed=data.get("verticalSpeed", 0.0),
            battery_level=data.get("batteryLevel", 100),
            battery_voltage=data.get("batteryVoltage", 0),
            battery_temperature=data.get("batteryTemperature", 0.0),
            gps_signal=data.get("gpsSignal", "weak"),
            satellites=data.get("satellites", 0),
            gps_positioning_status=data.get("gpsPositioningStatus", ""),
            storage_remaining=data.get("storageRemaining", 0.0),
            camera_mode=data.get("cameraMode", "normal"),
            rth_altitude=data.get("rthAltitude", 0.0),
            low_battery_warning=data.get("lowBatteryWarning", False),
            critical_battery=data.get("criticalBattery", False),
            last_update=datetime.now().isoformat()
        )
    
    def _get_demo_status(self) -> DJIDroneStatus:
        """Get demo status for simulation."""
        import random
        return DJIDroneStatus(
            device_sn=self.config.device_sn or "DEMO-M4TD-001",
            device_name="Demo Matrice 4TD",
            device_model="Matrice 4TD",
            online=True,
            flight_status="in_flight",
            flight_mode="AUTO",
            latitude=40.416775 + random.uniform(-0.005, 0.005),
            longitude=-3.703790 + random.uniform(-0.005, 0.005),
            altitude=random.uniform(40, 80),
            absolute_altitude=random.uniform(500, 600),
            speed=random.uniform(5, 15),
            heading=random.uniform(0, 360),
            vertical_speed=random.uniform(-1, 1),
            battery_level=random.randint(60, 95),
            battery_voltage=random.randint(42000, 50000),
            battery_temperature=random.uniform(25, 45),
            gps_signal="strong",
            satellites=random.randint(10, 18),
            gps_positioning_status="FIXED",
            storage_remaining=random.uniform(20, 45),
            camera_mode="normal",
            rth_altitude=100.0,
            low_battery_warning=False,
            critical_battery=False,
            last_update=datetime.now().isoformat()
        )
    
    # ==================== Polling ====================
    
    def _poll_loop(self):
        """Main polling loop (runs in separate thread)."""
        while self._running:
            try:
                # Run async poll
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self._poll_async())
                loop.close()
                
                # Notify status callbacks
                self._notify_status()
                
                # Create telemetry record
                if self._status.online:
                    telemetry = DroneTelemetry(
                        timestamp=datetime.now().isoformat(),
                        latitude=self._status.latitude,
                        longitude=self._status.longitude,
                        altitude=self._status.altitude,
                        speed=self._status.speed,
                        battery_level=self._status.battery_level,
                        heading=self._status.heading,
                        connection_status="connected",
                        drone_id=self._status.device_sn
                    )
                    db.save_telemetry(telemetry)
                    self._notify_telemetry(telemetry)
                
                time.sleep(self.config.telemetry_poll_interval)
                
            except Exception as e:
                logger.error(f"Error in poll loop: {e}")
                self._notify_error(str(e))
                time.sleep(self.config.status_poll_interval)
    
    async def _poll_async(self):
        """Async polling implementation."""
        if self.config.mode == ConnectionMode.DEMO.value:
            self._status = self._get_demo_status()
            return
        
        await self._fetch_device_status()
    
    # ==================== Callbacks ====================
    
    def register_telemetry_callback(self, callback: Callable[[DroneTelemetry], None]):
        """Register callback for telemetry updates."""
        self._telemetry_callbacks.append(callback)
    
    def register_status_callback(self, callback: Callable[[DJIDroneStatus], None]):
        """Register callback for status updates."""
        self._status_callbacks.append(callback)
    
    def register_connection_callback(self, callback: Callable[[bool, str], None]):
        """Register callback for connection status changes."""
        self._connection_callbacks.append(callback)
    
    def register_error_callback(self, callback: Callable[[str], None]):
        """Register callback for errors."""
        self._error_callbacks.append(callback)
    
    def _notify_telemetry(self, telemetry: DroneTelemetry):
        """Notify telemetry callbacks."""
        for callback in self._telemetry_callbacks:
            try:
                callback(telemetry)
            except Exception as e:
                logger.error(f"Error in telemetry callback: {e}")
    
    def _notify_status(self):
        """Notify status callbacks."""
        for callback in self._status_callbacks:
            try:
                callback(self._status)
            except Exception as e:
                logger.error(f"Error in status callback: {e}")
    
    def _notify_connection(self, connected: bool, message: str):
        """Notify connection callbacks."""
        for callback in self._connection_callbacks:
            try:
                callback(connected, message)
            except Exception as e:
                logger.error(f"Error in connection callback: {e}")
    
    def _notify_error(self, error: str):
        """Notify error callbacks."""
        for callback in self._error_callbacks:
            try:
                callback(error)
            except Exception as e:
                logger.error(f"Error in error callback: {e}")
    
    # ==================== Utility ====================
    
    def to_telemetry(self) -> DroneTelemetry:
        """Convert DJI status to standard telemetry."""
        return DroneTelemetry(
            timestamp=datetime.now().isoformat(),
            latitude=self._status.latitude,
            longitude=self._status.longitude,
            altitude=self._status.altitude,
            speed=self._status.speed,
            battery_level=self._status.battery_level,
            heading=self._status.heading,
            connection_status="connected" if self._status.online else "disconnected",
            drone_id=self._status.device_sn
        )
    
    def get_flight_status_display(self) -> str:
        """Get human-readable flight status."""
        status_map = {
            "ground": "En suelo",
            "taking_off": "Despegando",
            "in_flight": "En vuelo",
            "landing": "Aterrizando",
            "landed": "Aterrizado",
            "emergency": "Emergencia"
        }
        return status_map.get(self._status.flight_status, self._status.flight_status)
    
    def get_battery_status_display(self) -> str:
        """Get battery status description."""
        if self._status.critical_battery:
            return "Batería crítica"
        elif self._status.low_battery_warning:
            return "Batería baja"
        elif self._status.battery_level > 60:
            return "Batería OK"
        elif self._status.battery_level > 20:
            return "Batería media"
        else:
            return "Batería baja"


# ==================== FlightHub Specific ====================

class FlightHubService:
    """
    Service for DJI FlightHub 2 specific features.
    Provides additional functionality beyond basic Cloud API.
    """
    
    def __init__(self, base_url: str = "https://flighthub.dji.com"):
        self.base_url = base_url
        self._session: Optional[aiohttp.ClientSession] = None
        self._access_token: Optional[str] = None
    
    async def get_session(self) -> aiohttp.ClientSession:
        """Get or create session."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def authenticate(self, enterprise_id: str, username: str, password: str) -> bool:
        """Authenticate with FlightHub."""
        try:
            url = f"{self.base_url}/api/v1/auth/login"
            payload = {
                "enterpriseId": enterprise_id,
                "username": username,
                "password": password
            }
            
            session = await self.get_session()
            async with session.post(url, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    self._access_token = data.get("token")
                    return True
                return False
        except Exception as e:
            logger.error(f"FlightHub authentication error: {e}")
            return False
    
    async def get_live_streams(self) -> List[Dict[str, Any]]:
        """Get list of active live streams."""
        if not self._access_token:
            return []
        
        try:
            url = f"{self.base_url}/api/v1/live-stream"
            headers = {"Authorization": f"Bearer {self._access_token}"}
            
            session = await self.get_session()
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("streams", [])
                return []
        except Exception as e:
            logger.error(f"Error fetching live streams: {e}")
            return []
    
    async def get_flight_records(self, device_sn: str, start_time: str = "", end_time: str = "") -> List[Dict[str, Any]]:
        """Get flight records for a device."""
        if not self._access_token:
            return []
        
        try:
            url = f"{self.base_url}/api/v1/flight-records"
            params = {"deviceSN": device_sn}
            if start_time:
                params["startTime"] = start_time
            if end_time:
                params["endTime"] = end_time
            
            headers = {"Authorization": f"Bearer {self._access_token}"}
            
            session = await self.get_session()
            async with session.get(url, params=params, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("records", [])
                return []
        except Exception as e:
            logger.error(f"Error fetching flight records: {e}")
            return []
