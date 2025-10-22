# System Architecture

## Overview

The Solar Panel Efficiency Optimizer is built with a three-tier architecture:

1. **Presentation Layer**: React-based web dashboard
2. **Application Layer**: Flask REST API
3. **Data Layer**: SQLite database + ML models

---

## Components

### 1. Backend (Flask API)

#### `backend/app.py`
- REST API endpoints for sensor data, predictions, and maintenance
- SQLite database initialization and management
- Integration with ML models and sensor simulator

#### `backend/maintenance_engine.py`
- Rule-based recommendation system
- Analyzes sensor data for maintenance needs
- Calculates efficiency gains from actions

### 2. Machine Learning

#### `ml_models/efficiency_predictor.py`
- Gradient Boosting Regressor model
- Trained on synthetic data based on real-world relationships
- Features: sunlight, temperature, dust, tilt, humidity
- Predicts efficiency and identifies loss factors

### 3. IoT Sensors

#### `sensors/sensor_simulator.py`
- Simulates realistic sensor readings
- Time-of-day and seasonal variations
- Replaceable with real IoT sensors (ESP32, Arduino)

### 4. Frontend (React)

#### `frontend/src/App.jsx`
- Three-tab interface: Dashboard, Analytics, Maintenance
- Real-time data visualization with Recharts
- Responsive design for mobile/desktop

---

## Data Flow

```
┌─────────────┐
│   Sensors   │
│  (Real/Sim) │
└──────┬──────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│  Flask API  │◄────►│ ML Predictor │
└──────┬──────┘      └──────────────┘
       │
       ▼
┌─────────────┐      ┌──────────────┐
│   SQLite    │      │ Maintenance  │
│  Database   │      │    Engine    │
└──────┬──────┘      └──────┬───────┘
       │                    │
       └────────┬───────────┘
                ▼
        ┌───────────────┐
        │ React Dashboard│
        └───────────────┘
```

---

## Database Schema

### `sensor_readings`
- id, timestamp, energy_output, sunlight_intensity
- temperature, dust_level, panel_tilt, humidity

### `predictions`
- id, timestamp, predicted_efficiency, expected_output
- efficiency_loss, factors (JSON)

### `maintenance_logs`
- id, timestamp, action_type, priority
- description, status

---

## Deployment Options

### Development
- Flask dev server + Vite dev server
- Hot reload enabled

### Production
- **Backend**: Gunicorn + Nginx
- **Frontend**: Static build served by Nginx
- **Database**: SQLite (can upgrade to PostgreSQL)

### Edge/Rural Deployment
- Single-board computer (Raspberry Pi)
- Offline-first operation
- Periodic sync when internet available

---

## Security Considerations

- CORS configured for development
- Environment variables for sensitive config
- Input validation on all API endpoints
- Rate limiting recommended for production
- HTTPS required for production deployment

---

## Scalability

### Current Capacity
- Single panel monitoring
- ~10,000 readings/day
- Local SQLite storage

### Future Scaling
- Multi-panel support
- Cloud database migration
- Distributed sensor networks
- Time-series database (InfluxDB)

---

## Performance

- **API Response Time**: <100ms
- **Dashboard Load Time**: <2s
- **Data Refresh Rate**: 30s (configurable)
- **Prediction Time**: <50ms
- **Database Size**: ~1MB per month of data
