"""
Sidebar navigation component.
Provides navigation menu and emergency button.
"""

import os

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QFrame, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QFont, QColor, QPainter, QPainterPath, QPixmap

from drone_monitor.core.config import get_config


class SidebarButton(QPushButton):
    """Custom sidebar navigation button."""
    
    def __init__(self, text: str, icon: str = "", parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(48)
        self.setCursor(Qt.PointingHandCursor)
        self.setFont(QFont("Segoe UI", 10))
        
        # Icon handling
        if icon:
            self.setText(f"  {icon}  {text}")
        
        # Styling
        self.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                text-align: left;
                padding-left: 20px;
                color: #a0a0a0;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.05);
                color: #ffffff;
            }
            QPushButton:pressed {
                background-color: rgba(255, 255, 255, 0.1);
            }
        """)
    
    def set_active(self, active: bool):
        """Set button as active."""
        if active:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #0f3460;
                    border-left: 3px solid #e94560;
                    text-align: left;
                    padding-left: 17px;
                    color: #ffffff;
                    font-weight: 600;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    text-align: left;
                    padding-left: 20px;
                    color: #a0a0a0;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.05);
                    color: #ffffff;
                }
            """)


class EmergencyButton(QPushButton):
    """Emergency alert button with pulsing animation."""
    
    clicked_with_confirm = Signal()
    
    def __init__(self, parent=None):
        super().__init__("  🚨  EMERGENCIA", parent)
        self.setFixedHeight(56)
        self.setCursor(Qt.PointingHandCursor)
        self.setFont(QFont("Segoe UI", 12, QFont.Bold))
        
        self.setStyleSheet("""
            QPushButton {
                background-color: #e94560;
                border: none;
                border-radius: 8px;
                color: white;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ff6b6b;
            }
            QPushButton:pressed {
                background-color: #c73e54;
            }
        """)
        
        self.clicked.connect(self._on_click)
    
    def _on_click(self):
        """Handle button click with confirmation."""
        from PySide6.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self,
            "Confirmar Emergencia",
            "¿Está seguro que desea activar la alerta de emergencia?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.clicked_with_confirm.emit()


class Sidebar(QWidget):
    """Sidebar navigation widget."""
    
    navigation_requested = Signal(str)
    emergency_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = get_config()
        self._active_button = "dashboard"
        
        self._init_ui()
    
    def _init_ui(self):
        """Initialize the UI."""
        self.setFixedWidth(240)
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = self._create_header()
        layout.addWidget(header)
        
        # Navigation buttons
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(8, 16, 8, 8)
        nav_layout.setSpacing(4)
        
        # Create navigation buttons
        self.btn_dashboard = SidebarButton("Inicio", "🏠")
        self.btn_dashboard.clicked.connect(lambda: self._navigate("dashboard"))
        
        self.btn_monitoring = SidebarButton("Monitoreo CCTV", "📹")
        self.btn_monitoring.clicked.connect(lambda: self._navigate("monitoring"))
        
        self.btn_map = SidebarButton("Mapa", "🗺️")
        self.btn_map.clicked.connect(lambda: self._navigate("map"))
        
        self.btn_history = SidebarButton("Historial", "📋")
        self.btn_history.clicked.connect(lambda: self._navigate("history"))
        
        self.btn_flighthub = SidebarButton("DVIS System", "🛸")
        self.btn_flighthub.clicked.connect(lambda: self._navigate("flighthub"))
        
        self.btn_settings = SidebarButton("Configuración", "⚙️")
        self.btn_settings.clicked.connect(lambda: self._navigate("settings"))
        
        # Add buttons to layout
        nav_layout.addWidget(self.btn_dashboard)
        nav_layout.addWidget(self.btn_monitoring)
        nav_layout.addWidget(self.btn_map)
        nav_layout.addWidget(self.btn_history)
        nav_layout.addWidget(self.btn_flighthub)
        nav_layout.addStretch()
        nav_layout.addWidget(self.btn_settings)
        
        layout.addWidget(nav_container)
        
        # Emergency button
        emergency_container = QWidget()
        emergency_layout = QVBoxLayout(emergency_container)
        emergency_layout.setContentsMargins(16, 8, 16, 16)
        
        self.emergency_btn = EmergencyButton()
        self.emergency_btn.clicked_with_confirm.connect(self._on_emergency)
        
        emergency_layout.addWidget(self.emergency_btn)
        
        layout.addWidget(emergency_container)
        
        # Set initial active button
        self._update_active_button("dashboard")
    
    def _create_header(self) -> QWidget:
        """Create sidebar header."""
        header = QWidget()
        header.setFixedHeight(80)
        header.setStyleSheet("background-color: #16213e;")
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(16, 0, 16, 0)

        # Custom logo if available, otherwise fallback to text title
        logo_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "assets",
            "logosb.png"
        )

        if os.path.exists(logo_path):
            logo_pixmap = QPixmap(logo_path)
            if not logo_pixmap.isNull():
                logo_label = QLabel()
                logo_label.setPixmap(logo_pixmap.scaledToHeight(48, Qt.SmoothTransformation))
                layout.addWidget(logo_label)
                layout.addStretch()
                return header

        title = QLabel("Drone Monitor")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")

        subtitle = QLabel("Pro")
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setStyleSheet("color: #e94560;")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()

        return header
    
    def _navigate(self, page: str):
        """Navigate to a page."""
        self._update_active_button(page)
        self.navigation_requested.emit(page)
    
    def _update_active_button(self, active: str):
        """Update active button styling."""
        buttons = {
            "dashboard": self.btn_dashboard,
            "monitoring": self.btn_monitoring,
            "map": self.btn_map,
            "history": self.btn_history,
            "flighthub": self.btn_flighthub,
            "settings": self.btn_settings
        }
        
        for name, btn in buttons.items():
            btn.set_active(name == active)
        
        self._active_button = active
    
    def _on_emergency(self):
        """Handle emergency button click."""
        self.emergency_clicked.emit()
