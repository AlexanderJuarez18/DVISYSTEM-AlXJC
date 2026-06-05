# Drone Monitor Pro 🛸

**Plataforma profesional de escritorio para monitoreo y gestión de seguridad con drones DJI Matrice 4TD.**

![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.10+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Descripción

Drone Monitor Pro es una aplicación de escritorio tipo Centro de Comando y Control (C2) que centraliza:

- 🔴 Monitoreo en tiempo real estilo CCTV
- 🤖 Detecciones por IA (personas, vehículos, animales, incendios, humo, intrusiones)
- 🚨 Sistema de alertas de emergencia
- 📋 Historial de detecciones con filtros y exportación
- 🗺️ Mapa interactivo con posición del dron
- 🛸 Integración con DJI FlightHub 2
- 📧 Notificaciones por email, WhatsApp, Telegram y SMS

## 🖥️ Capturas de Pantalla

La aplicación incluye:
- Panel de control con estadísticas en tiempo real
- Cuadrícula de monitoreo CCTV
- Mapa interactivo con Leaflet
- Historial de detecciones con exportación Excel
- Gestión de emergencias con notificaciones
- Configuración completa

## 🚀 Instalación

### Requisitos Previos

- Windows 10/11 (64-bit)
- Python 3.10 o superior

### Pasos de Instalación

1. **Clonar o descargar el código**

2. **Crear entorno virtual (recomendado)**
```bash
python -m venv venv
venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Ejecutar la aplicación**
```bash
python drone_monitor/main.py
```

## 🔨 Construcción del Ejecutable

### Usando PyInstaller

```bash
# Instalar PyInstaller
pip install pyinstaller

# Generar ejecutable
pyinstaller --name="DroneMonitorPro" ^
            --windowed ^
            --onefile ^
            --icon=assets/icon.ico ^
            --add-data="drone_monitor;drone_monitor" ^
            drone_monitor/main.py
```

El ejecutable se generará en la carpeta `dist/`.

## 📁 Estructura del Proyecto

```
drone_monitor/
├── core/                  # Configuración y logger
│   ├── config.py
│   └── logger.py
├── database/              # Capa de base de datos
│   └── models.py
├── services/             # Servicios externos
│   ├── detection.py
│   ├── drone.py
│   └── notifications.py
├── ui/                   # Interfaz de usuario
│   ├── components/        # Componentes reutilizables
│   │   ├── sidebar.py
│   │   ├── statusbar.py
│   │   └── titlebar.py
│   ├── pages/            # Páginas de la aplicación
│   │   ├── dashboard.py
│   │   ├── emergency.py
│   │   ├── flighthub.py
│   │   ├── history.py
│   │   ├── map.py
│   │   ├── monitoring.py
│   │   └── settings.py
│   └── main_window.py
├── assets/               # Recursos estáticos
├── main.py               # Punto de entrada
├── requirements.txt      # Dependencias
└── setup.py             # Script de configuración
```

## ⚙️ Configuración

La aplicación crea un archivo `config.json` en la carpeta de datos con la configuración:

- Tema (claro/oscuro)
- Configuración de notificaciones
- Parámetros de conexión del dron
- Configuración del mapa

## 🔌 Integraciones

### DJI FlightHub 2
La aplicación incluye un navegador embebido para acceder a FlightHub 2 directamente desde la interfaz.

### Notificaciones
Configurable para enviar alertas por:
- 📧 Correo electrónico (SMTP)
- 💬 WhatsApp Business API
- ✈️ Telegram Bot
- 📱 SMS (API configurable)

## 🔮 Funcionalidades Futuras

- [ ] Integración con cámaras RTSP
- [ ] Reconocimiento de matrículas (ANPR)
- [ ] Reconocimiento facial autorizado
- [ ] Control de múltiples drones
- [ ] Generación automática de reportes
- [ ] Dashboard analítico con KPIs
- [ ] Integración con Odoo

## 📄 Licencia

MIT License - Véase el archivo LICENSE para más detalles.

## 👤 Autor

**Drone Security Solutions**

---

*Esta aplicación está diseñada para uso profesional en centros de monitoreo de seguridad.*
