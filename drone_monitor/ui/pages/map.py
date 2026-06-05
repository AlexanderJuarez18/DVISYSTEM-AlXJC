"""
Map page with interactive cartographic view.
Uses embedded browser for Leaflet/Mapbox integration.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QComboBox, QSlider
)
from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QFont

# Try to import QWebEngineView, fallback to QTextBrowser if not available
try:
    from PySide6.QtWebEngineWidgets import QWebEngineView
    WEBENGINE_AVAILABLE = True
except ImportError:
    from PySide6.QtWebWidgets import QWebEngineView
    WEBENGINE_AVAILABLE = True


class MapPage(QWidget):
    """Interactive map page with drone tracking."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # Default to Monterrey, Nuevo León, México
        self._drone_lat = 25.686613
        self._drone_lon = -100.316116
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
        
        title = QLabel("Mapa Interactivo")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Map controls
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["OpenStreetMap", "Satellite"])
        self.provider_combo.setFixedWidth(120)
        
        header_layout.addWidget(QLabel("Proveedor:"))
        header_layout.addWidget(self.provider_combo)
        
        layout.addWidget(header)
        
        # Map container
        map_container = QWidget()
        map_layout = QHBoxLayout(map_container)
        map_layout.setContentsMargins(0, 0, 0, 0)
        
        # Map widget (placeholder for web view)
        self.map_widget = QFrame()
        self.map_widget.setStyleSheet("background-color: #0a0a15;")
        
        map_placeholder = QVBoxLayout(self.map_widget)
        
        # Map info
        info_label = QLabel("🗺️")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setFont(QFont("Segoe UI", 48))
        info_label.setStyleSheet("color: #333333;")
        
        self.map_label = QLabel("Mapa Interactivo\n\n"
                              "• Posición en tiempo real del dron\n"
                              "• Marcadores de detecciones\n"
                              "• Rutas de vuelo\n"
                              "• Zonas de interés y geocercas\n\n"
                              "Requiere: PyQtWebEngine")
        self.map_label.setAlignment(Qt.AlignCenter)
        self.map_label.setFont(QFont("Segoe UI", 11))
        self.map_label.setStyleSheet("color: #666666;")
        
        map_placeholder.addWidget(info_label)
        map_placeholder.addWidget(self.map_label)
        
        # Try to create web view
        self.web_view = None
        if WEBENGINE_AVAILABLE:
            try:
                self.web_view = QWebEngineView()
                self._load_map()
                map_placeholder.deleteLater()
                map_layout.addWidget(self.web_view, 1)
            except Exception as e:
                print(f"WebEngine not available: {e}")
        
        if not self.web_view:
            map_layout.addWidget(self.map_widget, 1)
        
        # Side panel
        side_panel = QFrame()
        side_panel.setFixedWidth(280)
        side_panel.setStyleSheet("background-color: #16213e;")
        
        side_layout = QVBoxLayout(side_panel)
        side_layout.setContentsMargins(16, 16, 16, 16)
        side_layout.setSpacing(12)
        
        # Drone position
        panel_title = QLabel("Posición del Dron")
        panel_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        panel_title.setStyleSheet("color: #ffffff;")
        
        self.lbl_position = QLabel("Lat: --\nLon: --")
        self.lbl_position.setFont(QFont("Segoe UI", 10))
        self.lbl_position.setStyleSheet("color: #a0a0a0;")
        
        # Altitude
        self.lbl_altitude = QLabel("Altitud: -- m")
        self.lbl_altitude.setFont(QFont("Segoe UI", 10))
        self.lbl_altitude.setStyleSheet("color: #a0a0a0;")
        
        # Speed
        self.lbl_speed = QLabel("Velocidad: -- m/s")
        self.lbl_speed.setFont(QFont("Segoe UI", 10))
        self.lbl_speed.setStyleSheet("color: #a0a0a0;")
        
        # Heading
        self.lbl_heading = QLabel("Rumbo: --°")
        self.lbl_heading.setFont(QFont("Segoe UI", 10))
        self.lbl_heading.setStyleSheet("color: #a0a0a0;")
        
        # Geofences section
        geo_title = QLabel("Geocercas")
        geo_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        geo_title.setStyleSheet("color: #ffffff;")
        
        self.lbl_geofences = QLabel("Sin geocercas activas")
        self.lbl_geofences.setFont(QFont("Segoe UI", 10))
        self.lbl_geofences.setStyleSheet("color: #a0a0a0;")
        
        # Add to side layout
        side_layout.addWidget(panel_title)
        side_layout.addWidget(self.lbl_position)
        side_layout.addWidget(self.lbl_altitude)
        side_layout.addWidget(self.lbl_speed)
        side_layout.addWidget(self.lbl_heading)
        side_layout.addSpacing(16)
        side_layout.addWidget(geo_title)
        side_layout.addWidget(self.lbl_geofences)
        side_layout.addStretch()
        
        map_layout.addWidget(side_panel)
        
        layout.addWidget(map_container, 1)
    
    def _load_map(self):
        """Load the map in web view."""
        if not self.web_view:
            return
        
        # Leaflet map HTML
        map_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                html, body, #map { width: 100%; height: 100%; }
                body { background-color: #0a0a15; }
                .leaflet-container { background-color: #0a0a15; }
            </style>
        </head>
        <body>
            <div id="map"></div>
            <script>
                var map = L.map('map').setView([{{LAT}}, {{LON}}], 13);
                
                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                    attribution: '© OpenStreetMap',
                    maxZoom: 19
                }).addTo(map);
                
                var droneIcon = L.divIcon({
                    className: 'drone-marker',
                    html: '<div style="background-color: #4ade80; width: 20px; height: 20px; border-radius: 50%; border: 3px solid white; box-shadow: 0 0 10px #4ade80;"></div>',
                    iconSize: [20, 20],
                    iconAnchor: [10, 10]
                });
                
                var droneMarker = L.marker([{{LAT}}, {{LON}}], {icon: droneIcon}).addTo(map);
                droneMarker.bindPopup('<b>DJI Matrice 4TD</b><br>Conectado');
                
                window.updateDronePosition = function(lat, lon) {
                    droneMarker.setLatLng([lat, lon]);
                    map.setView([lat, lon], map.getZoom());
                };
            </script>
        </body>
        </html>
        """
        
        # Substitute placeholders safely (avoid f-string due to many braces in JS/CSS)
        map_html = map_html.replace("{{LAT}}", str(self._drone_lat)).replace("{{LON}}", str(self._drone_lon))
        self.web_view.setHtml(map_html)
    
    def update_drone_position(self, lat: float, lon: float):
        """Update drone position on map."""
        self._drone_lat = lat
        self._drone_lon = lon
        
        # Update labels
        self.lbl_position.setText(f"Lat: {lat:.6f}\nLon: {lon:.6f}")
        
        # Update map if available
        if self.web_view:
            self.web_view.page().runJavaScript(
                f"window.updateDronePosition({lat}, {lon});"
            )
    
    def update_telemetry(self, telemetry):
        """Update telemetry display."""
        self.lbl_altitude.setText(f"Altitud: {telemetry.altitude:.1f} m")
        self.lbl_speed.setText(f"Velocidad: {telemetry.speed:.1f} m/s")
        self.lbl_heading.setText(f"Rumbo: {telemetry.heading:.0f}°")
