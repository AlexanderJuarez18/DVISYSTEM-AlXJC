"""
Dashboard page - Main overview page.
Shows system status, recent detections, and drone telemetry.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QFrame, QScrollArea, QPushButton
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont

from drone_monitor.database.models import Detection, db


class StatCard(QFrame):
    """Statistics card widget."""
    
    def __init__(self, title: str, value: str, icon: str = "", color: str = "#0f3460"):
        super().__init__()
        self.setFixedHeight(100)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 8px;
                border: 1px solid #1f4068;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        
        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 10))
        title_label.setStyleSheet("color: #a0a0a0;")
        
        # Value
        value_label = QLabel(f"{icon} {value}")
        value_label.setFont(QFont("Segoe UI", 20, QFont.Bold))
        value_label.setStyleSheet("color: #ffffff;")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)


class DetectionCard(QFrame):
    """Detection event card."""
    
    def __init__(self, detection: Detection):
        super().__init__()
        self.setFixedHeight(80)
        self.setStyleSheet("""
            QFrame {
                background-color: #16213e;
                border-radius: 8px;
                border: 1px solid #1f4068;
            }
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        
        # Risk indicator
        risk_colors = {
            "low": "#4ade80",
            "medium": "#fbbf24",
            "high": "#f97316",
            "critical": "#e94560"
        }
        
        risk_indicator = QFrame()
        risk_indicator.setFixedSize(4, 60)
        risk_indicator.setStyleSheet(f"""
            background-color: {risk_colors.get(detection.risk_level, '#a0a0a0')};
            border-radius: 2px;
        """)
        
        layout.addWidget(risk_indicator)
        
        # Info
        info_layout = QVBoxLayout()
        
        type_label = QLabel(f"🔍 {detection.detection_type.upper()}")
        type_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        type_label.setStyleSheet("color: #ffffff;")
        
        time_label = QLabel(f"🕐 {detection.timestamp[:19].replace('T', ' ')}")
        time_label.setFont(QFont("Segoe UI", 9))
        time_label.setStyleSheet("color: #a0a0a0;")
        
        location_label = QLabel(
            f"📍 {detection.latitude:.4f}, {detection.longitude:.4f}"
        )
        location_label.setFont(QFont("Segoe UI", 9))
        location_label.setStyleSheet("color: #a0a0a0;")
        
        info_layout.addWidget(type_label)
        info_layout.addWidget(time_label)
        info_layout.addWidget(location_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        # Confidence
        conf_label = QLabel(f"{detection.confidence*100:.0f}%")
        conf_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        conf_label.setStyleSheet("color: #4ade80;")
        
        layout.addWidget(conf_label)


class DashboardPage(QWidget):
    """Dashboard page widget."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._load_data()
    
    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Title
        title = QLabel("Panel de Control")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        
        layout.addWidget(title)
        
        # Stats grid
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        self.card_detections = StatCard(
            "Total Detecciones", "0", "🔍", "#0f3460"
        )
        self.card_emergencies = StatCard(
            "Emergencias", "0", "🚨", "#7c1d1d"
        )
        self.card_battery = StatCard(
            "Batería", "0%", "🔋", "#1d4d2c"
        )
        self.card_status = StatCard(
            "Estado", "Conectado", "✅", "#1d2d4d"
        )
        
        stats_layout.addWidget(self.card_detections)
        stats_layout.addWidget(self.card_emergencies)
        stats_layout.addWidget(self.card_battery)
        stats_layout.addWidget(self.card_status)
        
        layout.addLayout(stats_layout)
        
        # Recent detections section
        detections_title = QLabel("Detecciones Recientes")
        detections_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        detections_title.setStyleSheet("color: #ffffff;")
        
        layout.addWidget(detections_title)
        
        # Detections scroll area
        self.detections_container = QWidget()
        self.detections_layout = QVBoxLayout(self.detections_container)
        self.detections_layout.setSpacing(8)
        self.detections_layout.addStretch()
        
        scroll = QScrollArea()
        scroll.setWidget(self.detections_container)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #1a1a2e;
                width: 8px;
            }
            QScrollBar::handle:vertical {
                background-color: #0f3460;
                border-radius: 4px;
            }
        """)
        
        layout.addWidget(scroll, 1)
        
        # Drone info section
        drone_info = QLabel("Información del Dron")
        drone_info.setFont(QFont("Segoe UI", 16, QFont.Bold))
        drone_info.setStyleSheet("color: #ffffff;")
        
        layout.addWidget(drone_info)
        
        # Drone details
        drone_layout = QHBoxLayout()
        drone_layout.setSpacing(16)
        
        self.lbl_drone_id = QLabel("ID: --")
        self.lbl_drone_id.setFont(QFont("Segoe UI", 10))
        self.lbl_drone_id.setStyleSheet("color: #a0a0a0;")
        
        self.lbl_altitude = QLabel("Altitud: -- m")
        self.lbl_altitude.setFont(QFont("Segoe UI", 10))
        self.lbl_altitude.setStyleSheet("color: #a0a0a0;")
        
        self.lbl_speed = QLabel("Velocidad: -- m/s")
        self.lbl_speed.setFont(QFont("Segoe UI", 10))
        self.lbl_speed.setStyleSheet("color: #a0a0a0;")
        
        self.lbl_position = QLabel("Posición: --, --")
        self.lbl_position.setFont(QFont("Segoe UI", 10))
        self.lbl_position.setStyleSheet("color: #a0a0a0;")
        
        drone_layout.addWidget(self.lbl_drone_id)
        drone_layout.addWidget(self.lbl_altitude)
        drone_layout.addWidget(self.lbl_speed)
        drone_layout.addWidget(self.lbl_position)
        drone_layout.addStretch()
        
        layout.addLayout(drone_layout)
    
    def _load_data(self):
        """Load initial data."""
        # Detection count
        count = db.get_detection_count()
        self._update_detection_count(count)
        
        # Emergency count
        emergencies = db.get_emergency_events()
        self._update_emergency_count(len(emergencies))
    
    def update_telemetry(self, telemetry):
        """Update telemetry display."""
        self.lbl_drone_id.setText(f"ID: {telemetry.drone_id}")
        self.lbl_altitude.setText(f"Altitud: {telemetry.altitude:.1f} m")
        self.lbl_speed.setText(f"Velocidad: {telemetry.speed:.1f} m/s")
        self.lbl_position.setText(
            f"Posición: {telemetry.latitude:.4f}, {telemetry.longitude:.4f}"
        )
        
        # Update battery card
        battery = telemetry.battery_level
        self.card_battery.findChild(QLabel, "value").setText(f"🔋 {battery}%")
    
    def add_detection(self, detection: Detection):
        """Add a new detection to the list."""
        # Update count
        count = db.get_detection_count()
        self._update_detection_count(count)
        
        # Add card to top
        card = DetectionCard(detection)
        self.detections_layout.insertWidget(0, card)
        
        # Keep only last 10
        while self.detections_layout.count() > 11:
            item = self.detections_layout.takeAt(10)
            if item:
                item.widget().deleteLater()
    
    def _update_detection_count(self, count: int):
        """Update detection count display."""
        # Find the value label in stat card
        for child in self.card_detections.findChildren(QLabel):
            if "🔍" in child.text():
                child.setText(f"🔍 {count}")
                break
    
    def _update_emergency_count(self, count: int):
        """Update emergency count display."""
        for child in self.card_emergencies.findChildren(QLabel):
            if "🚨" in child.text():
                child.setText(f"🚨 {count}")
                break
