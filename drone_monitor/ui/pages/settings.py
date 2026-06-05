"""
Settings page - Application configuration.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QComboBox, QLineEdit, QCheckBox, QSpinBox,
    QGroupBox, QScrollArea, QMessageBox, QTabWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from drone_monitor.core.config import get_config


class SettingsPage(QWidget):
    """Application settings page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = get_config()
        self._init_ui()
    
    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Configuración")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Save button
        btn_save = QPushButton("💾 Guardar")
        btn_save.setFixedWidth(120)
        btn_save.clicked.connect(self._save_settings)
        
        header_layout.addWidget(btn_save)
        
        layout.addLayout(header_layout)
        
        # Settings tabs
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                background-color: #16213e;
                border: 1px solid #1f4068;
                border-radius: 4px;
            }
            QTabBar::tab {
                background-color: #0f3460;
                color: #a0a0a0;
                padding: 8px 16px;
                border: none;
            }
            QTabBar::tab:selected {
                background-color: #16213e;
                color: #ffffff;
            }
        """)
        
        # General settings
        general_tab = self._create_general_tab()
        tabs.addTab(general_tab, "General")
        
        # UI settings
        ui_tab = self._create_ui_tab()
        tabs.addTab(ui_tab, "Interfaz")
        
        # Notifications settings
        notif_tab = self._create_notifications_tab()
        tabs.addTab(notif_tab, "Notificaciones")
        
        # Drone settings
        drone_tab = self._create_drone_tab()
        tabs.addTab(drone_tab, "Dron")
        
        # Map settings
        map_tab = self._create_map_tab()
        tabs.addTab(map_tab, "Mapa")
        
        layout.addWidget(tabs)
    
    def _create_general_tab(self) -> QWidget:
        """Create general settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)
        
        # App info
        group = QGroupBox("Información de la Aplicación")
        group.setStyleSheet("""
            QGroupBox {
                color: #ffffff;
                border: 1px solid #1f4068;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
            }
        """)
        
        group_layout = QVBoxLayout(group)
        
        self.lbl_version = QLabel(f"Versión: {self.config.version}")
        self.lbl_version.setStyleSheet("color: #a0a0a0;")
        
        self.lbl_app_name = QLabel(f"Nombre: {self.config.app_name}")
        self.lbl_app_name.setStyleSheet("color: #a0a0a0;")
        
        group_layout.addWidget(self.lbl_version)
        group_layout.addWidget(self.lbl_app_name)
        
        layout.addWidget(group)
        
        # Debug settings
        group_debug = QGroupBox("Depuración")
        group_debug.setStyleSheet(group.styleSheet())
        
        debug_layout = QHBoxLayout(group_debug)
        
        self.chk_debug = QCheckBox("Modo depuración")
        self.chk_debug.setChecked(self.config.debug)
        
        debug_layout.addWidget(self.chk_debug)
        debug_layout.addStretch()
        
        layout.addWidget(group_debug)
        
        layout.addStretch()
        return widget
    
    def _create_ui_tab(self) -> QWidget:
        """Create UI settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)
        
        # Theme
        group = QGroupBox("Apariencia")
        group.setStyleSheet("""
            QGroupBox {
                color: #ffffff;
                border: 1px solid #1f4068;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
            }
        """)
        
        theme_layout = QVBoxLayout(group)
        
        theme_row = QHBoxLayout()
        theme_row.addWidget(QLabel("Tema:"))
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["dark", "light"])
        self.theme_combo.setCurrentText(self.config.ui.theme)
        
        theme_row.addWidget(self.theme_combo)
        theme_row.addStretch()
        theme_layout.addLayout(theme_row)
        
        self.chk_hide_sidebar = QCheckBox("Ocultar menú lateral")
        self.chk_hide_sidebar.setChecked(self.config.ui.sidebar_collapsed)
        theme_layout.addWidget(self.chk_hide_sidebar)
        
        layout.addWidget(group)
        
        # Language
        group_lang = QGroupBox("Idioma")
        group_lang.setStyleSheet(group.styleSheet())
        
        lang_layout = QHBoxLayout(group_lang)
        
        lang_layout.addWidget(QLabel("Idioma:"))
        
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Español", "English"])
        self.lang_combo.setCurrentText(
            "Español" if self.config.ui.language == "es" else "English"
        )
        
        lang_layout.addWidget(self.lang_combo)
        lang_layout.addStretch()
        
        layout.addWidget(group_lang)
        
        layout.addStretch()
        return widget
    
    def _create_notifications_tab(self) -> QWidget:
        """Create notifications settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)
        
        # Email
        group = QGroupBox("Correo Electrónico")
        group.setStyleSheet("""
            QGroupBox {
                color: #ffffff;
                border: 1px solid #1f4068;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
            }
        """)
        
        email_layout = QVBoxLayout(group)
        
        self.chk_email_enabled = QCheckBox("Habilitar notificaciones por correo")
        self.chk_email_enabled.setChecked(self.config.notifications.email_enabled)
        
        email_layout.addWidget(self.chk_email_enabled)
        
        email_layout.addWidget(QLabel("Servidor SMTP:"))
        self.edit_smtp_server = QLineEdit(self.config.notifications.email_smtp_server)
        
        email_layout.addWidget(self.edit_smtp_server)
        
        email_layout.addWidget(QLabel("Puerto:"))
        self.spin_smtp_port = QSpinBox()
        self.spin_smtp_port.setRange(1, 65535)
        self.spin_smtp_port.setValue(self.config.notifications.email_smtp_port)
        
        email_layout.addWidget(self.spin_smtp_port)
        
        email_layout.addWidget(QLabel("Usuario:"))
        self.edit_email_user = QLineEdit(self.config.notifications.email_username)
        
        email_layout.addWidget(self.edit_email_user)
        
        email_layout.addWidget(QLabel("Contraseña:"))
        self.edit_email_pass = QLineEdit(self.config.notifications.email_password)
        self.edit_email_pass.setEchoMode(QLineEdit.Password)
        
        email_layout.addWidget(self.edit_email_pass)
        
        layout.addWidget(group)
        
        # Telegram
        group_telegram = QGroupBox("Telegram")
        group_telegram.setStyleSheet(group.styleSheet())
        
        telegram_layout = QVBoxLayout(group_telegram)
        
        self.chk_telegram = QCheckBox("Habilitar Telegram")
        self.chk_telegram.setChecked(self.config.notifications.telegram_enabled)
        
        telegram_layout.addWidget(self.chk_telegram)
        
        telegram_layout.addWidget(QLabel("Bot Token:"))
        self.edit_telegram_token = QLineEdit(self.config.notifications.telegram_bot_token)
        
        telegram_layout.addWidget(self.edit_telegram_token)
        
        layout.addWidget(group_telegram)
        
        layout.addStretch()
        return widget
    
    def _create_drone_tab(self) -> QWidget:
        """Create drone settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)
        
        # Connection
        group = QGroupBox("Conexión")
        group.setStyleSheet("""
            QGroupBox {
                color: #ffffff;
                border: 1px solid #1f4068;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
            }
        """)
        
        conn_layout = QVBoxLayout(group)
        
        conn_layout.addWidget(QLabel("Tiempo de conexión (seg):"))
        self.spin_conn_timeout = QSpinBox()
        self.spin_conn_timeout.setRange(5, 300)
        self.spin_conn_timeout.setValue(self.config.drone.connection_timeout)
        
        conn_layout.addWidget(self.spin_conn_timeout)
        
        conn_layout.addWidget(QLabel("Frecuencia de telemetría (ms):"))
        self.spin_telemetry = QSpinBox()
        self.spin_telemetry.setRange(100, 10000)
        self.spin_telemetry.setValue(self.config.drone.telemetry_update_rate)
        
        conn_layout.addWidget(self.spin_telemetry)
        
        layout.addWidget(group)
        
        # Battery
        group_battery = QGroupBox("Batería")
        group_battery.setStyleSheet(group.styleSheet())
        
        battery_layout = QHBoxLayout(group_battery)
        
        battery_layout.addWidget(QLabel("Nivel de advertencia (%):"))
        self.spin_battery_warning = QSpinBox()
        self.spin_battery_warning.setRange(5, 50)
        self.spin_battery_warning.setValue(self.config.drone.battery_warning_level)
        
        battery_layout.addWidget(self.spin_battery_warning)
        
        battery_layout.addWidget(QLabel("Nivel crítico (%):"))
        self.spin_battery_critical = QSpinBox()
        self.spin_battery_critical.setRange(1, 30)
        self.spin_battery_critical.setValue(self.config.drone.battery_critical_level)
        
        battery_layout.addWidget(self.spin_battery_critical)
        
        battery_layout.addStretch()
        
        layout.addWidget(group_battery)
        
        layout.addStretch()
        return widget
    
    def _create_map_tab(self) -> QWidget:
        """Create map settings tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)
        
        # Provider
        group = QGroupBox("Proveedor de Mapas")
        group.setStyleSheet("""
            QGroupBox {
                color: #ffffff;
                border: 1px solid #1f4068;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
            }
        """)
        
        map_layout = QHBoxLayout(group)
        
        map_layout.addWidget(QLabel("Proveedor:"))
        
        self.map_provider = QComboBox()
        self.map_provider.addItems(["OpenStreetMap", "Mapbox"])
        self.map_provider.setCurrentText(self.config.map.provider)
        
        map_layout.addWidget(self.map_provider)
        map_layout.addStretch()
        
        layout.addWidget(group)
        
        # Default location
        group_loc = QGroupBox("Ubicación Predeterminada")
        group_loc.setStyleSheet(group.styleSheet())
        
        loc_layout = QHBoxLayout(group_loc)
        
        loc_layout.addWidget(QLabel("Latitud:"))
        self.edit_default_lat = QLineEdit(str(self.config.map.default_lat))
        
        loc_layout.addWidget(self.edit_default_lat)
        
        loc_layout.addWidget(QLabel("Longitud:"))
        self.edit_default_lon = QLineEdit(str(self.config.map.default_lon))
        
        loc_layout.addWidget(self.edit_default_lon)
        
        loc_layout.addStretch()
        
        layout.addWidget(group_loc)
        
        # Options
        group_opts = QGroupBox("Opciones")
        group_opts.setStyleSheet(group.styleSheet())
        
        opts_layout = QVBoxLayout(group_opts)
        
        self.chk_show_geofences = QCheckBox("Mostrar geocercas")
        self.chk_show_geofences.setChecked(self.config.map.show_geofences)
        
        self.chk_show_flight_path = QCheckBox("Mostrar ruta de vuelo")
        self.chk_show_flight_path.setChecked(self.config.map.show_flight_path)
        
        opts_layout.addWidget(self.chk_show_geofences)
        opts_layout.addWidget(self.chk_show_flight_path)
        
        layout.addWidget(group_opts)
        
        layout.addStretch()
        return widget
    
    def _save_settings(self):
        """Save settings to config."""
        # Update config
        self.config.ui.theme = self.theme_combo.currentText()
        self.config.ui.language = "es" if self.lang_combo.currentText() == "Español" else "en"
        self.config.ui.sidebar_collapsed = self.chk_hide_sidebar.isChecked()
        
        self.config.notifications.email_enabled = self.chk_email_enabled.isChecked()
        self.config.notifications.email_smtp_server = self.edit_smtp_server.text()
        self.config.notifications.email_smtp_port = self.spin_smtp_port.value()
        self.config.notifications.email_username = self.edit_email_user.text()
        self.config.notifications.email_password = self.edit_email_pass.text()
        
        self.config.notifications.telegram_enabled = self.chk_telegram.isChecked()
        self.config.notifications.telegram_bot_token = self.edit_telegram_token.text()
        
        self.config.drone.connection_timeout = self.spin_conn_timeout.value()
        self.config.drone.telemetry_update_rate = self.spin_telemetry.value()
        self.config.drone.battery_warning_level = self.spin_battery_warning.value()
        self.config.drone.battery_critical_level = self.spin_battery_critical.value()
        
        self.config.map.provider = self.map_provider.currentText().lower()
        self.config.map.show_geofences = self.chk_show_geofences.isChecked()
        self.config.map.show_flight_path = self.chk_show_flight_path.isChecked()
        
        self.config.debug = self.chk_debug.isChecked()
        
        # Apply new UI settings immediately if possible
        main_window = self.window()
        if hasattr(main_window, "apply_theme"):
            main_window.apply_theme(self.config.ui.theme)
        if hasattr(main_window, "set_sidebar_collapsed"):
            main_window.set_sidebar_collapsed(self.config.ui.sidebar_collapsed)
        
        # Save to file
        try:
            self.config.save_to_file("config.json")
            QMessageBox.information(self, "Éxito", "Configuración guardada correctamente")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error al guardar: {str(e)}")
