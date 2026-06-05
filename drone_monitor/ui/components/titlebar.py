"""
Title bar component.
Custom title bar with window controls.
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QFrame
from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QFont, QPainter, QColor


class TitleBar(QWidget):
    """Custom title bar widget."""
    
    minimize_clicked = Signal()
    maximize_clicked = Signal()
    close_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """Initialize the UI."""
        self.setFixedHeight(40)
        self.setStyleSheet("background-color: #16213e;")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 8, 0)
        layout.setSpacing(8)
        
        # Title
        title = QLabel("Panel de Control")
        title.setFont(QFont("Segoe UI", 11))
        title.setStyleSheet("color: #a0a0a0;")
        
        layout.addWidget(title)
        layout.addStretch()
        
        # Window controls
        self.btn_minimize = self._create_button("─")
        self.btn_minimize.clicked.connect(self.minimize_clicked.emit)
        
        self.btn_maximize = self._create_button("□")
        self.btn_maximize.clicked.connect(self.maximize_clicked.emit)
        
        self.btn_close = self._create_button("✕")
        self.btn_close.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #a0a0a0;
                font-size: 14px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #e94560;
                color: white;
            }
        """)
        self.btn_close.clicked.connect(self.close_clicked.emit)
        
        layout.addWidget(self.btn_minimize)
        layout.addWidget(self.btn_maximize)
        layout.addWidget(self.btn_close)
    
    def _create_button(self, text: str) -> QPushButton:
        """Create a window control button."""
        btn = QPushButton(text)
        btn.setFixedSize(32, 32)
        btn.setFont(QFont("Segoe UI", 12))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #a0a0a0;
                font-size: 14px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.1);
                color: white;
            }
        """)
        return btn
    
    def set_title(self, title: str):
        """Set the title bar text."""
        self.findChild(QLabel).setText(title)
