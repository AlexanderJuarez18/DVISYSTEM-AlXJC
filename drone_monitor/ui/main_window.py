"""Main window and application runner for Drone Monitor Pro.

Integrates the `TitleBar`, `Sidebar`, `StatusBar` and a central
stacked area for pages (dashboard, monitoring, map, history, etc.).
"""

import sys
from PySide6.QtWidgets import (
	QApplication, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget
)
from PySide6.QtCore import Qt
from PySide6.QtCore import QTimer
from PySide6.QtGui import QPalette, QColor

from drone_monitor.core.config import get_config

# UI components
from .components.titlebar import TitleBar
from .components.sidebar import Sidebar
from .components.statusbar import StatusBar
from .pages.dashboard import DashboardPage
from .pages.monitoring import MonitoringPage
from .pages.map import MapPage
from .pages.histoy import HistoryPage
from .pages.flighthub import FlightHubPage
from .pages.settings import SettingsPage


class MainWindow(QWidget):
	def __init__(self):
		super().__init__()
		self.setWindowTitle("SoftBank")
		self.resize(1200, 800)
		self._init_ui()
		self.apply_theme(get_config().ui.theme)
		self.set_sidebar_collapsed(get_config().ui.sidebar_collapsed)

	def _init_ui(self):
		# Main layout: sidebar + content
		main_layout = QHBoxLayout(self)
		main_layout.setContentsMargins(0, 0, 0, 0)

		# Sidebar
		self.sidebar = Sidebar()
		self.sidebar.navigation_requested.connect(self.on_navigate)
		self.sidebar.emergency_clicked.connect(self.on_emergency)

		main_layout.addWidget(self.sidebar)

		# Right area: titlebar, stacked pages, statusbar
		right_container = QWidget()
		right_layout = QVBoxLayout(right_container)
		right_layout.setContentsMargins(0, 0, 0, 0)
		right_layout.setSpacing(0)

		# Title bar
		self.titlebar = TitleBar()
		self.titlebar.minimize_clicked.connect(self.showMinimized)
		self.titlebar.maximize_clicked.connect(self._toggle_max_restore)
		self.titlebar.close_clicked.connect(self.close)

		right_layout.addWidget(self.titlebar)

		# Stacked pages
		self.pages = QStackedWidget()
		self.page_dashboard = DashboardPage()
		self.pages.addWidget(self.page_dashboard)

		# Real pages
		self.page_monitoring = MonitoringPage()
		self.page_map = MapPage()
		self.page_history = HistoryPage()
		self.page_flighthub = FlightHubPage()
		self.page_settings = SettingsPage()

		self.pages.addWidget(self.page_monitoring)
		self.pages.addWidget(self.page_map)
		self.pages.addWidget(self.page_history)
		self.pages.addWidget(self.page_flighthub)
		self.pages.addWidget(self.page_settings)

		right_layout.addWidget(self.pages, 1)

		# Status bar
		self.statusbar = StatusBar()
		right_layout.addWidget(self.statusbar)

		main_layout.addWidget(right_container, 1)

	def _toggle_max_restore(self):
		if self.isMaximized():
			self.showNormal()
		else:
			self.showMaximized()

	def apply_theme(self, theme: str):
		app = QApplication.instance()
		if app is None:
			return
		if theme == "light":
			palette = QPalette()
			palette.setColor(QPalette.Window, QColor("#f5f7fa"))
			palette.setColor(QPalette.WindowText, QColor("#202124"))
			palette.setColor(QPalette.Base, QColor("#ffffff"))
			palette.setColor(QPalette.AlternateBase, QColor("#e8eaed"))
			palette.setColor(QPalette.ToolTipBase, QColor("#ffffff"))
			palette.setColor(QPalette.ToolTipText, QColor("#202124"))
			palette.setColor(QPalette.Text, QColor("#202124"))
			palette.setColor(QPalette.Button, QColor("#f5f7fa"))
			palette.setColor(QPalette.ButtonText, QColor("#202124"))
			palette.setColor(QPalette.Highlight, QColor("#1a73e8"))
			palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
			app.setPalette(palette)
			app.setStyleSheet(
				"""
				QWidget { background-color: #f5f7fa; color: #202124; }
				QGroupBox { background-color: #ffffff; border: 1px solid #cfd8dc; }
				QTabWidget::pane { background-color: #ffffff; border: 1px solid #cfd8dc; }
				QTabBar::tab { background-color: #e8eaed; color: #202124; }
				QTabBar::tab:selected { background-color: #ffffff; color: #202124; }
				"""
			)
		else:
			palette = QPalette()
			palette.setColor(QPalette.Window, QColor("#0b1220"))
			palette.setColor(QPalette.WindowText, QColor("#f0f0f0"))
			palette.setColor(QPalette.Base, QColor("#12203b"))
			palette.setColor(QPalette.AlternateBase, QColor("#16213e"))
			palette.setColor(QPalette.ToolTipBase, QColor("#ffffff"))
			palette.setColor(QPalette.ToolTipText, QColor("#f0f0f0"))
			palette.setColor(QPalette.Text, QColor("#f0f0f0"))
			palette.setColor(QPalette.Button, QColor("#16213e"))
			palette.setColor(QPalette.ButtonText, QColor("#f0f0f0"))
			palette.setColor(QPalette.Highlight, QColor("#3f51b5"))
			palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
			app.setPalette(palette)
			app.setStyleSheet(
				"""
				QWidget { background-color: #0b1220; color: #f0f0f0; }
				QGroupBox { background-color: #0f3460; border: 1px solid #1f4068; }
				QTabWidget::pane { background-color: #16213e; border: 1px solid #1f4068; }
				QTabBar::tab { background-color: #0f3460; color: #a0a0a0; }
				QTabBar::tab:selected { background-color: #16213e; color: #ffffff; }
				"""
			)

	def set_sidebar_collapsed(self, collapsed: bool):
		self.sidebar.setVisible(not collapsed)

	def on_navigate(self, page: str):
		mapping = {
			"dashboard": 0,
			"monitoring": 1,
			"map": 2,
			"history": 3,
			"flighthub": 4,
			"settings": 5,
		}
		index = mapping.get(page, 0)
		self.pages.setCurrentIndex(index)

	def on_emergency(self):
		# Forward to statusbar for now
		self.statusbar.showMessage("Emergencia activada", 5000)


def run_app():
	app = QApplication(sys.argv)
	window = MainWindow()
	window.show()

	# Start services and wire callbacks to UI (use QTimer.singleShot to ensure
	# UI updates run on the main thread)
	try:
		from drone_monitor.services.detection import detection_service
		from drone_monitor.services.drone import drone_service

		def _qcall(fn, *a, **kw):
			QTimer.singleShot(0, lambda: fn(*a, **kw))

		# Detection callbacks
		detection_service.register_detection_callback(
			lambda d: _qcall(window.page_dashboard.add_detection, d)
		)
		detection_service.register_detection_callback(
			lambda d: _qcall(window.page_monitoring.add_detection, d)
		)
		detection_service.register_detection_callback(
			lambda d: _qcall(window.statusbar.update_detection, d)
		)

		# Telemetry callbacks
		drone_service.register_telemetry_callback(
			lambda t: _qcall(window.page_dashboard.update_telemetry, t)
		)
		drone_service.register_telemetry_callback(
			lambda t: _qcall(window.page_monitoring.update_telemetry, t)
		)
		drone_service.register_telemetry_callback(
			lambda t: _qcall(window.statusbar.update_telemetry, t)
		)

		# Connection status
		drone_service.register_connection_callback(
			lambda c: _qcall(window.statusbar.update_connection, c)
		)

		# Start services
		detection_service.start()
		drone_service.connect()

	except Exception:
		# If services fail to import/start, continue without blocking UI
		import traceback
		traceback.print_exc()

	sys.exit(app.exec())

