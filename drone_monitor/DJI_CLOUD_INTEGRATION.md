# DJI Cloud API Integration Guide

## Overview

This document describes how to integrate Drone Monitor Pro with real DJI drones using the DJI Cloud API or DJI FlightHub 2.

## Supported Connection Modes

### 1. Demo Mode (Simulation)
- Uses simulated data for testing
- No credentials required
- Good for development and UI testing

### 2. DJI Cloud API
- Direct connection to DJI's cloud platform
- Requires API credentials from DJI Developer
- Real-time telemetry and device control

### 3. DJI FlightHub 2
- Connection via FlightHub 2 enterprise platform
- Requires FlightHub account
- Full fleet management capabilities

## Supported Drone Models

- DJI Matrice 4D / 4TD
- DJI Matrice 3D / 3TD
- DJI Matrice 350 RTK
- DJI Matrice 300 RTK
- DJI Matrice 30 Series
- DJI Mavic 3 Enterprise Series

## Getting Started

### Step 1: Get DJI Developer Credentials

1. Go to [DJI Developer Portal](https://developer.dji.com/)
2. Register an account
3. Create an application to get your:
   - `App Key` (API Key)
   - `App Secret` (API Secret)

### Step 2: Configure the Application

Edit `drone_monitor/core/config.py`:

```python
from drone_monitor.core.config import get_config

config = get_config()

# Configure DJI Cloud settings
config.dji_cloud.mode = "cloud_api"  # or "flighthub" or "demo"
config.dji_cloud.api_key = "your_api_key"
config.dji_cloud.api_secret = "your_api_secret"
config.dji_cloud.device_sn = "your_drone_serial_number"
```

### Step 3: Run the Example

```bash
# Demo mode
python -m drone_monitor.examples.dji_cloud_example --demo

# Real connection
python -m drone_monitor.examples.dji_cloud_example \
    --mode cloud_api \
    --device-sn YOUR_DEVICE_SN \
    --api-key YOUR_KEY \
    --api-secret YOUR_SECRET
```

## Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `mode` | string | "demo" | Connection mode: demo, cloud_api, flighthub |
| `api_key` | string | "" | DJI Cloud API key |
| `api_secret` | string | "" | DJI Cloud API secret |
| `cloud_api_url` | string | "https://cloud-api.dji.com" | Cloud API base URL |
| `flighthub_url` | string | "https://flighthub.dji.com" | FlightHub URL |
| `device_sn` | string | "" | Drone serial number |
| `telemetry_poll_interval` | float | 1.0 | Telemetry update interval (seconds) |
| `status_poll_interval` | float | 5.0 | Status update interval (seconds) |

## API Features

### Telemetry Data
- Position (latitude, longitude, altitude)
- Speed and heading
- Battery level and voltage
- GPS signal strength
- Flight status

### Device Control
- Device status monitoring
- Live stream management
- Flight record retrieval

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   - Verify your API credentials
   - Check that your app is approved in DJI Developer portal

2. **Device Not Found**
   - Verify the device serial number
   - Ensure the device is online in FlightHub

3. **Connection Timeout**
   - Check your network connectivity
   - Verify firewall settings allow outbound connections

### Support

- DJI Developer Forum: https://forum.dji.com/
- DJI Developer Documentation: https://developer.dji.com/doc/cloud-api-tutorial/en/
