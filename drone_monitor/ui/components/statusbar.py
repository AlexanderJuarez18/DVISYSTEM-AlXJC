"""
Status bar component.
Shows connection status, telemetry data, and notifications.
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

from drone_monitor.database.models import Detection


class StatusBar(QWidget):
    """Status bar widget showing system status."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        
        # Timer for updating time
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_time)
        self._timer.start(1000)
    
    def _init_ui(self):
        """Initialize the UI."""
        self.setFixedHeight(32)
        self.setStyleSheet("background-color: #0f3460;")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(16)
        
        # Connection status
        self.lbl_connection = QLabel("● Desconectado")
        self.lbl_connection.setFont(QFont("Segoe UI", 9))
        self.lbl_connection.setStyleSheet("color: #e94560;")
        
        # Separator
        layout.addWidget(self._create_separator())
        
        # Battery status
        self.lbl_battery = QLabel("🔋 --%")
        self.lbl_battery.setFont(QFont("Segoe UI", 9))
        self.lbl_battery.setStyleSheet("color: #a0a0a0;")
        
        # Separator
        layout.addWidget(self._create_separator())
        
        # Altitude
        self.lbl_altitude = QLabel("Alt: -- m")
        self.lbl_altitude.setFont(QFont("Segoe UI", 9))
        self.lbl_altitude.setStyleSheet("color: #a0a0a0;")
        
        # Separator
        layout.addWidget(self._create_separator())
        
        # Speed
        self.lbl_speed = QLabel("Vel: -- m/s")
        self.lbl_speed.setFont(QFont("Segoe UI", 9))
        self.lbl_speed.setStyleSheet("color: #a0a0a0;")
        
        # Separator
        layout.addWidget(self._create_separator())
        
        # GPS coordinates
        self.lbl_gps = QLabel("GPS: --, --")
        self.lbl_gps.setFont(QFont("Segoe UI", 9))
        self.lbl_gps.setStyleSheet("color: #a0a0a0;")
        
        # Stretch
        layout.addStretch()
        
        # Detection count
        self.lbl_detections = QLabel("Detecciones: 0")
        self.lbl_detections.setFont(QFont("Segoe UI", 9))
        self.lbl_detections.setStyleSheet("color: #a0a0a0;")
        
        layout.addWidget(self.lbl_detections)
        
        # Separator
        layout.addWidget(self._create_separator())
        
        # Time
        self.lbl_time = QLabel("--:--:--")
        self.lbl_time.setFont(QFont("Segoe UI", 9))
        self.lbl_time.setStyleSheet("color: #ffffff;")
        
        layout.addWidget(self.lbl_time)
        
        # Initial time update
        self._update_time()
    
    def _create_separator(self) -> QFrame:
        """Create a vertical separator."""
        sep = QFrame()
        sep.setFixedSize(1, 16)
        sep.setStyleSheet("background-color: #333333;")
        return sep
    
    def _update_time(self):
        """Update current time display."""
        from datetime import datetime
        self.lbl_time.setText(datetime.now().strftime("%H:%M:%S"))
    
    def update_connection(self, connected: bool):
        """Update connection status."""
        if connected:
            self.lbl_connection.setText("● Conectado")
            self.lbl_connection.setStyleSheet("color: #4ade80;")
        else:
            self.lbl_connection.setText("● Desconectado")
            self.lbl_connection.setStyleSheet("color: #e94560;")
    
    def update_telemetry(self, telemetry):
        """Update telemetry displays."""
        # Battery
        battery = telemetry.battery_level
        if battery > 60:
            color = "#4ade80"
        elif battery > 20:
            color = "#fbbf24"
        else:
            color = "#e94560"
        
        self.lbl_battery.setText(f"🔋 {battery}%")
        self.lbl_battery.setStyleSheet(f"color: {color};")
        
        # Altitude
        self.lbl_altitude.setText(f"Alt: {telemetry.altitude:.1f} m")
        
        # Speed
        self.lbl_speed.setText(f"Vel: {telemetry.speed:.1f} m/s")
        
        # GPS
        self.lbl_gps.setText(
            f"GPS: {telemetry.latitude:.4f}, {telemetry.longitude:.4f}"
        )
    
    def update_detection(self, detection: Detection):
        """Update detection count."""
        from drone_monitor.database.models import db
        count = db.get_detection_count()
        self.lbl_detections.setText(f"Detecciones: {count}")
        
        # Flash effect for new detection
        if detection.risk_level in ["high", "critical"]:
            self.lbl_detections.setStyleSheet(
                "color: #e94560; font-weight: bold;"
            )
            QTimer.singleShot(2000, lambda: self.lbl_detections.setStyleSheet(
                "color: #a0a0a0;"
            ))
    
    def showMessage(self, message: str, timeout: int = 3000):
        """Show a temporary message."""
        self.lbl_detections.setText(message)
        
        if timeout > 0:
            QTimer.singleShot(timeout, self._clear_message)
    
    def _clear_message(self):
        """Clear the message display."""
        from drone_monitor.database.models import db
        count = db.get_detection_count()
        self.lbl_detections.setText(f"Detecciones: {count}")
        self.lbl_detections.setStyleSheet("color: #a0a0a0;")
