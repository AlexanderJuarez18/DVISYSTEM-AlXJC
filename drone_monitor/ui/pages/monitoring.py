"""
Monitoring page - CCTV style video monitoring.
Displays video grid with detection overlays.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QFrame, QPushButton, QComboBox, QSplitter
)
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QFont, QPainter, QColor, QPen

from drone_monitor.database.models import Detection


class VideoFrame(QFrame):
    """Video frame widget with detection overlay."""
    
    def __init__(self, title: str = "Cámara", parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 240)
        self._detection_active = False
        self._detection_text = ""
        self._init_ui(title)
    
    def _init_ui(self, title: str):
        """Initialize the UI."""
        self.setStyleSheet("""
            QFrame {
                background-color: #0a0a15;
                border: 2px solid #1f4068;
                border-radius: 4px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header
        header = QWidget()
        header.setStyleSheet("background-color: rgba(0, 0, 0, 0.7);")
        header.setFixedHeight(30)
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 0, 8, 0)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        title_label.setStyleSheet("color: #ffffff;")
        
        self.status_label = QLabel("● EN VIVO")
        self.status_label.setFont(QFont("Segoe UI", 8))
        self.status_label.setStyleSheet("color: #4ade80;")
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.status_label)
        
        layout.addWidget(header)
        
        # Video area (placeholder)
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("color: #333333;")
        self.video_label.setText("📹\n\nSimulación de Video\nHabilite la fuente RTSP")
        self.video_label.setFont(QFont("Segoe UI", 12))
        
        layout.addWidget(self.video_label, 1)
        
        # Detection overlay
        self.detection_label = QLabel()
        self.detection_label.setAlignment(Qt.AlignCenter)
        self.detection_label.setStyleSheet("""
            background-color: rgba(233, 69, 96, 0.3);
            color: white;
            font-weight: bold;
            padding: 4px;
        """)
        self.detection_label.setVisible(False)
        
        layout.addWidget(self.detection_label)
        
        # Info bar
        info_bar = QWidget()
        info_bar.setStyleSheet("background-color: rgba(0, 0, 0, 0.7);")
        info_bar.setFixedHeight(24)
        
        info_layout = QHBoxLayout(info_bar)
        info_layout.setContentsMargins(8, 0, 8, 0)
        
        self.info_label = QLabel("---")
        self.info_label.setFont(QFont("Segoe UI", 8))
        self.info_label.setStyleSheet("color: #a0a0a0;")
        
        info_layout.addWidget(self.info_label)
        info_layout.addStretch()
        
        layout.addWidget(info_bar)
    
    def set_detection(self, active: bool, text: str = ""):
        """Set detection overlay."""
        self._detection_active = active
        self._detection_text = text
        
        if active:
            self.detection_label.setText(f"⚠️ {text}")
            self.detection_label.setVisible(True)
            self.setStyleSheet("""
                QFrame {
                    background-color: #0a0a15;
                    border: 2px solid #e94560;
                    border-radius: 4px;
                }
            """)
        else:
            self.detection_label.setVisible(False)
            self.setStyleSheet("""
                QFrame {
                    background-color: #0a0a15;
                    border: 2px solid #1f4068;
                    border-radius: 4px;
                }
            """)
    
    def update_info(self, text: str):
        """Update info bar."""
        self.info_label.setText(text)


class MonitoringPage(QWidget):
    """CCTV monitoring page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._detections = []
    
    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Monitoreo en Tiempo Real")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Grid layout selector
        layout_label = QLabel("Grid:")
        layout_label.setFont(QFont("Segoe UI", 10))
        layout_label.setStyleSheet("color: #a0a0a0;")
        
        self.grid_combo = QComboBox()
        self.grid_combo.addItems(["1x1", "2x2", "3x3"])
        self.grid_combo.setCurrentText("2x2")
        self.grid_combo.setFixedWidth(80)
        self.grid_combo.currentTextChanged.connect(self._on_grid_changed)
        
        header_layout.addWidget(layout_label)
        header_layout.addWidget(self.grid_combo)
        
        layout.addLayout(header_layout)
        
        # Video grid
        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(8)
        
        # Create video frames
        self.video_frames = []
        for i in range(4):
            frame = VideoFrame(f"Cámara {i+1}")
            self.video_frames.append(frame)
            self.grid_layout.addWidget(frame, i // 2, i % 2)
        
        layout.addWidget(self.grid_widget, 1)
        
        # Detection panel
        detection_panel = QFrame()
        detection_panel.setFixedHeight(120)
        detection_panel.setStyleSheet("""
            QFrame {
                background-color: #16213e;
                border-radius: 8px;
                border: 1px solid #1f4068;
            }
        """)
        
        detection_layout = QVBoxLayout(detection_panel)
        detection_layout.setContentsMargins(16, 12, 16, 12)
        
        detection_title = QLabel("Última Detección")
        detection_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        detection_title.setStyleSheet("color: #ffffff;")
        
        self.last_detection_label = QLabel("Sin detecciones recientes")
        self.last_detection_label.setFont(QFont("Segoe UI", 10))
        self.last_detection_label.setStyleSheet("color: #a0a0a0;")
        
        detection_layout.addWidget(detection_title)
        detection_layout.addWidget(self.last_detection_label)
        
        # Stats
        stats_layout = QHBoxLayout()
        
        self.total_detections_label = QLabel("Total: 0")
        self.total_detections_label.setFont(QFont("Segoe UI", 10))
        self.total_detections_label.setStyleSheet("color: #a0a0a0;")
        
        self.high_risk_label = QLabel("Alto Riesgo: 0")
        self.high_risk_label.setFont(QFont("Segoe UI", 10))
        self.high_risk_label.setStyleSheet("color: #e94560;")
        
        stats_layout.addWidget(self.total_detections_label)
        stats_layout.addWidget(self.high_risk_label)
        stats_layout.addStretch()
        
        detection_layout.addLayout(stats_layout)
        
        layout.addWidget(detection_panel)
    
    def _on_grid_changed(self, grid: str):
        """Handle grid layout change."""
        # Remove all frames
        for frame in self.video_frames:
            self.grid_layout.removeWidget(frame)
            frame.deleteLater()
        
        self.video_frames.clear()
        
        # Parse grid
        rows, cols = map(int, grid.split('x'))
        total = rows * cols
        
        # Create new frames
        for i in range(total):
            frame = VideoFrame(f"Cámara {i+1}")
            self.video_frames.append(frame)
            self.grid_layout.addWidget(frame, i // cols, i % cols)
    
    def update_telemetry(self, telemetry):
        """Update telemetry display on all frames."""
        for i, frame in enumerate(self.video_frames):
            frame.update_info(
                f"Alt: {telemetry.altitude:.0f}m | "
                f"Vel: {telemetry.speed:.1f}m/s | "
                f"Bat: {telemetry.battery_level}%"
            )
    
    def add_detection(self, detection: Detection):
        """Add a new detection."""
        self._detections.append(detection)
        
        # Update label
        self.last_detection_label.setText(
            f"🔍 {detection.detection_type.upper()} - "
            f"Riesgo: {detection.risk_level.upper()} - "
            f"{detection.timestamp[:19].replace('T', ' ')}"
        )
        
        # Set detection on random frame
        if self.video_frames:
            import random
            frame = random.choice(self.video_frames)
            frame.set_detection(True, f"{detection.detection_type.upper()}")
            
            # Clear after 5 seconds
            QTimer.singleShot(5000, lambda: frame.set_detection(False))
        
        # Update stats
        from drone_monitor.database.models import db
        total = db.get_detection_count()
        high_risk = len([d for d in db.get_detections(limit=100) 
                        if d.risk_level in ['high', 'critical']])
        
        self.total_detections_label.setText(f"Total: {total}")
        self.high_risk_label.setText(f"Alto Riesgo: {high_risk}")
