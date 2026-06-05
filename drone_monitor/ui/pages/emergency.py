"""
Emergency page - Emergency event management and notifications.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QFrame, QTableWidget, QTableWidgetItem,
    QMessageBox, QCheckBox, QComboBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from datetime import datetime
from drone_monitor.database.models import EmergencyEvent, db
from ..services.notifications import notification_service
from ..services.drone import drone_service


class EmergencyPage(QWidget):
    """Emergency event management page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._load_events()
    
    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        title = QLabel("Gestión de Emergencias")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        
        layout.addWidget(title)
        
        # Emergency form
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: #16213e;
                border-radius: 8px;
                border: 1px solid #1f4068;
            }
        """)
        
        form_layout = QVBoxLayout(form_frame)
        form_layout.setSpacing(12)
        
        form_title = QLabel("Nueva Alerta de Emergencia")
        form_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        form_title.setStyleSheet("color: #ffffff;")
        
        form_layout.addWidget(form_title)
        
        # Description
        desc_label = QLabel("Descripción del evento:")
        desc_label.setStyleSheet("color: #a0a0a0;")
        
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Describa la emergencia...")
        self.desc_edit.setFixedHeight(80)
        self.desc_edit.setStyleSheet("""
            QTextEdit {
                background-color: #0a0a15;
                border: 1px solid #1f4068;
                border-radius: 4px;
                color: #e0e0e0;
                padding: 8px;
            }
        """)
        
        form_layout.addWidget(desc_label)
        form_layout.addWidget(self.desc_edit)
        
        # Notification options
        notif_label = QLabel("Notificar mediante:")
        notif_label.setStyleSheet("color: #a0a0a0;")
        
        notif_layout = QHBoxLayout()
        
        self.chk_email = QCheckBox("Correo")
        self.chk_email.setChecked(True)
        
        self.chk_whatsapp = QCheckBox("WhatsApp")
        self.chk_telegram = QCheckBox("Telegram")
        self.chk_sms = QCheckBox("SMS")
        
        notif_layout.addWidget(self.chk_email)
        notif_layout.addWidget(self.chk_whatsapp)
        notif_layout.addWidget(self.chk_telegram)
        notif_layout.addWidget(self.chk_sms)
        notif_layout.addStretch()
        
        form_layout.addWidget(notif_label)
        form_layout.addLayout(notif_layout)
        
        # Activate button
        btn_activate = QPushButton("🚨 ACTIVAR EMERGENCIA")
        btn_activate.setFixedHeight(50)
        btn_activate.setFont(QFont("Segoe UI", 14, QFont.Bold))
        btn_activate.setStyleSheet("""
            QPushButton {
                background-color: #e94560;
                border: none;
                border-radius: 8px;
                color: white;
            }
            QPushButton:hover {
                background-color: #ff6b6b;
            }
            QPushButton:pressed {
                background-color: #c73e54;
            }
        """)
        btn_activate.clicked.connect(self._activate_emergency)
        
        form_layout.addWidget(btn_activate)
        
        layout.addWidget(form_frame)
        
        # History section
        history_label = QLabel("Historial de Emergencias")
        history_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        history_label.setStyleSheet("color: #ffffff;")
        
        layout.addWidget(history_label)
        
        # Events table
        self.events_table = QTableWidget()
        self.events_table.setColumnCount(6)
        self.events_table.setHorizontalHeaderLabels([
            "Fecha/Hora", "Descripción", "Latitud", "Longitud", "Notificaciones", "Estado"
        ])
        
        self.events_table.setStyleSheet("""
            QTableWidget {
                background-color: #16213e;
                border: 1px solid #1f4068;
                color: #e0e0e0;
                gridline-color: #1f4068;
            }
            QHeaderView::section {
                background-color: #0f3460;
                color: #ffffff;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        layout.addWidget(self.events_table, 1)
    
    def _activate_emergency(self):
        """Activate emergency alert."""
        # Get current drone position
        telemetry = drone_service.get_current_telemetry()
        
        if telemetry:
            lat = telemetry.latitude
            lon = telemetry.longitude
            altitude = telemetry.altitude
        else:
            lat = 40.416775
            lon = -3.703790
            altitude = 0
        
        # Create event
        event = EmergencyEvent(
            timestamp=datetime.now().isoformat(),
            latitude=lat,
            longitude=lon,
            operator_id="OP-001",
            operator_name="Operador Principal",
            description=self.desc_edit.toPlainText() or "Emergencia activada",
            status="active"
        )
        
        # Save to database
        event_id = db.save_emergency_event(event)
        
        # Send notifications
        notifications_sent = []
        
        event_data = {
            "timestamp": event.timestamp,
            "latitude": lat,
            "longitude": lon,
            "operator_id": event.operator_id,
            "operator_name": event.operator_name,
            "description": event.description,
            "location": f"{lat:.4f}, {lon:.4f}"
        }
        
        if self.chk_email.isChecked():
            result = notification_service.send_email(
                subject=f"🚨 EMERGENCIA - {event.timestamp[:19]}",
                body=notification_service._build_emergency_message(event_data)
            )
            if result.success:
                notifications_sent.append("email")
        
        if self.chk_whatsapp.isChecked():
            result = notification_service.send_whatsapp(
                message=event.description
            )
            if result.success:
                notifications_sent.append("whatsapp")
        
        if self.chk_telegram.isChecked():
            result = notification_service.send_telegram(
                message=event.description
            )
            if result.success:
                notifications_sent.append("telegram")
        
        if self.chk_sms.isChecked():
            result = notification_service.send_sms(
                message=f"EMERGENCIA: {event.description}"
            )
            if result.success:
                notifications_sent.append("sms")
        
        # Update event with notification status
        event.notifications_sent = str(notifications_sent)
        
        # Clear form
        self.desc_edit.clear()
        
        # Show confirmation
        QMessageBox.information(
            self,
            "Emergencia Activada",
            f"Alerta de emergencia registrada.\n"
            f"Notificaciones enviadas: {', '.join(notifications_sent) if notifications_sent else 'Ninguna'}"
        )
        
        # Reload events
        self._load_events()
    
    def _load_events(self):
        """Load emergency events."""
        events = db.get_emergency_events(limit=50)
        
        self.events_table.setRowCount(0)
        
        for event in events:
            row = self.events_table.rowCount()
            self.events_table.insertRow(row)
            
            self.events_table.setItem(row, 0, QTableWidgetItem(
                event.timestamp[:19].replace('T', ' ')
            ))
            self.events_table.setItem(row, 1, QTableWidgetItem(event.description))
            self.events_table.setItem(row, 2, QTableWidgetItem(
                f"{event.latitude:.6f}"
            ))
            self.events_table.setItem(row, 3, QTableWidgetItem(
                f"{event.longitude:.6f}"
            ))
            self.events_table.setItem(row, 4, QTableWidgetItem(
                event.notifications_sent
            ))
            
            status_item = QTableWidgetItem(event.status.upper())
            if event.status == "active":
                status_item.setForeground(QFont().resolve("#e94560"))
            else:
                status_item.setForeground(QFont().resolve("#4ade80"))
            
            self.events_table.setItem(row, 5, status_item)
