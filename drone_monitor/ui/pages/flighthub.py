"""
FlightHub 2 integration page.
Embedded browser for DJI FlightHub 2 platform.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QMessageBox
)
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QFont

# Try to import QWebEngineView
try:
    from PySide6.QtWebEngineWidgets import QWebEngineView
    WEBENGINE_AVAILABLE = True
except ImportError:
    WEBENGINE_AVAILABLE = False


class FlightHubPage(QWidget):
    """FlightHub 2 integration page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QWidget()
        header.setFixedHeight(60)
        header.setStyleSheet("background-color: #16213e;")
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)
        
        title = QLabel("DVIS System")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        
        header_layout.addWidget(title)
        
        self.status_label = QLabel("● No conectado")
        self.status_label.setFont(QFont("Segoe UI", 10))
        self.status_label.setStyleSheet("color: #e94560;")
        
        header_layout.addWidget(self.status_label)
        header_layout.addStretch()
        
        # Controls
        self.btn_reload = QPushButton("🔄 Recargar")
        self.btn_reload.clicked.connect(self._reload)
        
        self.btn_back = QPushButton("⬅ Atrás")
        self.btn_back.clicked.connect(self._go_back)
        
        self.btn_forward = QPushButton("➡ Adelante")
        self.btn_forward.clicked.connect(self._go_forward)
        
        header_layout.addWidget(self.btn_reload)
        header_layout.addWidget(self.btn_back)
        header_layout.addWidget(self.btn_forward)
        
        layout.addWidget(header)
        
        # Web view or placeholder
        if WEBENGINE_AVAILABLE:
            try:
                self.web_view = QWebEngineView()
                self._load_flighthub()
                layout.addWidget(self.web_view, 1)
                
                # Update status when loaded
                self.web_view.loadFinished.connect(self._on_load_finished)
                
            except Exception as e:
                self._show_placeholder(str(e))
        else:
            self._show_placeholder("WebEngine no disponible")
    
    def _show_placeholder(self, error: str = ""):
        """Show placeholder when web view is not available."""
        placeholder = QFrame()
        placeholder.setStyleSheet("background-color: #0a0a15;")
        
        layout = QVBoxLayout(placeholder)
        layout.setAlignment(Qt.AlignCenter)
        
        icon = QLabel("🛸")
        icon.setFont(QFont("Segoe UI", 64))
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("color: #333333;")
        
        title = QLabel("DVIS System")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #666666;")
        
        desc = QLabel(
            "Plataforma DVIS System integrada\n\n"
            "Esta función requiere PyQtWebEngine.\n"
            "Instale con: pip install PyQtWebEngine"
        )
        desc.setFont(QFont("Segoe UI", 11))
        desc.setAlignment(Qt.AlignCenter)
        desc.setStyleSheet("color: #555555;")
        
        if error:
            error_label = QLabel(f"Error: {error}")
            error_label.setFont(QFont("Segoe UI", 9))
            error_label.setAlignment(Qt.AlignCenter)
            error_label.setStyleSheet("color: #e94560;")
            layout.addWidget(error_label)
        
        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addWidget(desc)
        
        self.layout().addWidget(placeholder, 1)
    
    def _load_flighthub(self):
        """Load FlightHub 2 in web view."""
        flighthub_url = "https://fh.dji.com/organization/5f7f48af-4652-4d4c-8ffe-6dff996be31e/project-list#/"
        self.web_view.setUrl(QUrl(flighthub_url))
    
    def _on_load_finished(self, ok: bool):
        """Handle page load finished."""
        if ok:
            self.status_label.setText("● Conectado")
            self.status_label.setStyleSheet("color: #4ade80;")
        else:
            self.status_label.setText("● Error de carga")
            self.status_label.setStyleSheet("color: #e94560;")
    
    def _reload(self):
        """Reload the page."""
        if hasattr(self, 'web_view'):
            self.web_view.reload()
    
    def _go_back(self):
        """Go back in history."""
        if hasattr(self, 'web_view') and self.web_view.history().canGoBack():
            self.web_view.back()
    
    def _go_forward(self):
        """Go forward in history."""
        if hasattr(self, 'web_view') and self.web_view.history().canGoForward():
            self.web_view.forward()
