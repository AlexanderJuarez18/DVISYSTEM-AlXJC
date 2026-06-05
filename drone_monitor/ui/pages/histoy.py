"""
History page - Detection history with filters and export.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QLabel, QPushButton, QComboBox,
    QDateEdit, QFrame, QHeaderView, QFileDialog,
    QMessageBox
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor

from drone_monitor.database.models import db, Detection


class HistoryPage(QWidget):
    """Detection history page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._load_data()
    
    def _init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Historial de Detecciones")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #ffffff;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Export buttons
        btn_export_pdf = QPushButton("📄 Exportar PDF")
        btn_export_pdf.clicked.connect(self._export_pdf)
        
        btn_export_excel = QPushButton("📊 Exportar Excel")
        btn_export_excel.clicked.connect(self._export_excel)
        
        header_layout.addWidget(btn_export_pdf)
        header_layout.addWidget(btn_export_excel)
        
        layout.addLayout(header_layout)
        
        # Filters
        filters_frame = QFrame()
        filters_frame.setStyleSheet("""
            QFrame {
                background-color: #16213e;
                border-radius: 8px;
                padding: 8px;
            }
        """)
        
        filters_layout = QHBoxLayout(filters_frame)
        filters_layout.setSpacing(16)
        
        # Type filter
        filters_layout.addWidget(QLabel("Tipo:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Todos", "person", "vehicle", "animal", "fire", "smoke", "intrusion"])
        self.type_combo.currentTextChanged.connect(self._apply_filters)
        filters_layout.addWidget(self.type_combo)
        
        # Risk filter
        filters_layout.addWidget(QLabel("Riesgo:"))
        self.risk_combo = QComboBox()
        self.risk_combo.addItems(["Todos", "low", "medium", "high", "critical"])
        self.risk_combo.currentTextChanged.connect(self._apply_filters)
        filters_layout.addWidget(self.risk_combo)
        
        # Date from
        filters_layout.addWidget(QLabel("Desde:"))
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        self.date_from.dateChanged.connect(self._apply_filters)
        filters_layout.addWidget(self.date_from)
        
        # Date to
        filters_layout.addWidget(QLabel("Hasta:"))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        self.date_to.dateChanged.connect(self._apply_filters)
        filters_layout.addWidget(self.date_to)
        
        # Refresh button
        btn_refresh = QPushButton("🔄 Actualizar")
        btn_refresh.clicked.connect(self._load_data)
        filters_layout.addWidget(btn_refresh)
        
        filters_layout.addStretch()
        
        layout.addWidget(filters_frame)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Fecha/Hora", "Tipo", "Confianza", "Riesgo", "Latitud", "Longitud", "Descripción"
        ])
        
        # Style
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #16213e;
                border: 1px solid #1f4068;
                color: #e0e0e0;
                gridline-color: #1f4068;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #0f3460;
                color: #ffffff;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        
        # Resize columns
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.Stretch)
        
        layout.addWidget(self.table, 1)
        
        # Stats
        stats_layout = QHBoxLayout()
        
        self.lbl_total = QLabel("Total: 0")
        self.lbl_total.setStyleSheet("color: #a0a0a0;")
        
        self.lbl_filtered = QLabel("Mostrando: 0")
        self.lbl_filtered.setStyleSheet("color: #a0a0a0;")
        
        stats_layout.addWidget(self.lbl_total)
        stats_layout.addWidget(self.lbl_filtered)
        stats_layout.addStretch()
        
        layout.addLayout(stats_layout)
    
    def _load_data(self):
        """Load detection data."""
        detections = db.get_detections(limit=500)
        self._populate_table(detections)
        self.lbl_total.setText(f"Total: {db.get_detection_count()}")
    
    def _apply_filters(self):
        """Apply filters to the table."""
        detection_type = self.type_combo.currentText()
        risk_level = self.risk_combo.currentText()
        
        start_date = self.date_from.date().toPython().isoformat()
        end_date = self.date_to.date().toPython().isoformat() + " 23:59:59"
        
        # Build filter params
        kwargs = {}
        if detection_type != "Todos":
            kwargs['detection_type'] = detection_type
        if risk_level != "Todos":
            kwargs['risk_level'] = risk_level
        kwargs['start_date'] = start_date
        kwargs['end_date'] = end_date
        
        detections = db.get_detections(**kwargs, limit=500)
        self._populate_table(detections)
        self.lbl_filtered.setText(f"Mostrando: {len(detections)}")
    
    def _populate_table(self, detections: list):
        """Populate the table with detection data."""
        self.table.setRowCount(0)
        
        risk_colors = {
            "low": "#4ade80",
            "medium": "#fbbf24",
            "high": "#f97316",
            "critical": "#e94560"
        }
        
        for detection in detections:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Timestamp
            self.table.setItem(row, 0, QTableWidgetItem(
                detection.timestamp[:19].replace('T', ' ')
            ))
            
            # Type
            self.table.setItem(row, 1, QTableWidgetItem(detection.detection_type))
            
            # Confidence
            self.table.setItem(row, 2, QTableWidgetItem(
                f"{detection.confidence*100:.1f}%"
            ))
            
            # Risk
            risk_item = QTableWidgetItem(detection.risk_level.upper())
            color = risk_colors.get(detection.risk_level, "#a0a0a0")
            risk_item.setForeground(QColor(color))
            self.table.setItem(row, 3, risk_item)
            
            # Coordinates
            self.table.setItem(row, 4, QTableWidgetItem(
                f"{detection.latitude:.6f}"
            ))
            self.table.setItem(row, 5, QTableWidgetItem(
                f"{detection.longitude:.6f}"
            ))
            
            # Description
            self.table.setItem(row, 6, QTableWidgetItem(detection.description))
    
    def _export_pdf(self):
        """Export data to PDF."""
        QMessageBox.information(
            self, "Exportar PDF",
            "Esta función requiere la biblioteca reportlab.\n"
            "pip install reportlab"
        )
    
    def _export_excel(self):
        """Export data to Excel."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Guardar Excel", "detections.xlsx",
            "Excel Files (*.xlsx)"
        )
        
        if file_path:
            try:
                import openpyxl
                from openpyxl.styles import Font, PatternFill
                
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "Detecciones"
                
                # Headers
                headers = ["Fecha/Hora", "Tipo", "Confianza", "Riesgo", "Latitud", "Longitud", "Descripción"]
                for col, header in enumerate(headers, 1):
                    cell = ws.cell(1, col, header)
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill("solid", fgColor="0f3460")
                    cell.font = Font(bold=True, color="ffffff")
                
                # Data
                detections = db.get_detections(limit=1000)
                for row, d in enumerate(detections, 2):
                    ws.cell(row, 1, d.timestamp[:19].replace('T', ' '))
                    ws.cell(row, 2, d.detection_type)
                    ws.cell(row, 3, f"{d.confidence*100:.1f}%")
                    ws.cell(row, 4, d.risk_level)
                    ws.cell(row, 5, d.latitude)
                    ws.cell(row, 6, d.longitude)
                    ws.cell(row, 7, d.description)
                
                wb.save(file_path)
                QMessageBox.information(self, "Éxito", f"Datos exportados a {file_path}")
                
            except ImportError:
                QMessageBox.warning(
                    self, "Error",
                    "Se requiere openpyxl: pip install openpyxl"
                )
