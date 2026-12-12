# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Development Commands

### Backend (Flask API)

**Start the backend server:**
```powershell
python backend/app.py
```
The API runs on `http://localhost:5000` by default.

**Install Python dependencies:**
```powershell
pip install -r requirements.txt
```

**Run backend tests:**
```powershell
pytest tests/
# Or for integration tests specifically:
python -m pytest tests/integration/
```

### Frontend (React + Vite)

**Start the development server:**
```powershell
cd frontend
npm run dev
```
The dashboard runs on `http://localhost:5173` by default.

**Install frontend dependencies:**
```powershell
cd frontend
npm install
```

**Build for production:**
```powershell
cd frontend
npm run build
```

**Lint frontend code:**
```powershell
cd frontend
npm run lint
```

**Preview production build:**
```powershell
cd frontend
npm run preview
```

### Environment Setup

Create a `.env` file in the project root based on `.env.example`. Key configuration:
- `FLASK_ENV`: Set to `development` or `production`
- `DATABASE_PATH`: SQLite database location (default: `./data/solar_data.db`)
- `VITE_API_BASE_URL`: Frontend API endpoint (default: `http://localhost:5000/api`)

## Architecture Overview

### High-Level Design

This is an **offline-first IoT monitoring system** for solar panel efficiency optimization. The architecture follows a 3-tier model:

1. **Data Layer**: SQLite database for offline-first storage
2. **Processing Layer**: Flask REST API with ML prediction engine
3. **Presentation Layer**: React SPA with real-time data visualization

### Core Components

**Backend (`backend/`)**
- `app.py`: Main Flask REST API server handling all endpoints
- `maintenance_engine.py`: Rule-based recommendation engine analyzing sensor data

**Machine Learning (`ml_models/`)**
- `efficiency_predictor.py`: Gradient Boosting Regressor trained on synthetic data
  - Features: sunlight intensity, temperature, dust level, panel tilt, humidity
  - Target: Solar panel efficiency (0-20%)
  - Uses StandardScaler normalization

**IoT Simulation (`sensors/`)**
- `sensor_simulator.py`: Realistic sensor data generator (replaceable with real sensors)
  - Simulates time-of-day variations, seasonal patterns, dust accumulation
  - Can be swapped with actual ESP32/Arduino sensor integration

**Frontend (`frontend/`)**
- React 18 + Vite build system
- Recharts for data visualization
- Three main views: Dashboard, Analytics, Maintenance

### Data Flow

1. **Sensor data** → `sensor_simulator.py` (or real sensors)
2. **Data ingestion** → `GET /api/sensor/current` stores in SQLite
3. **ML prediction** → `efficiency_predictor.py` analyzes conditions
4. **Recommendations** → `maintenance_engine.py` generates actionable alerts
5. **Visualization** → React dashboard polls API every 30 seconds

### Database Schema

**sensor_readings**: Stores all sensor measurements with timestamps
- Fields: energy_output, sunlight_intensity, temperature, dust_level, panel_tilt, humidity

**predictions**: ML model predictions log
- Fields: predicted_efficiency, expected_output, efficiency_loss, factors

**maintenance_logs**: Maintenance action tracking
- Fields: action_type, priority, description, status (pending/completed)

## Key API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health` | Health check |
| GET | `/api/sensor/current` | Get current sensor readings (auto-stores in DB) |
| GET | `/api/sensor/history?hours=24` | Historical data query |
| POST | `/api/predict/efficiency` | ML-based efficiency prediction |
| GET | `/api/maintenance/recommendations` | Get AI-generated maintenance actions |
| GET | `/api/maintenance/history` | Maintenance action log |
| POST | `/api/maintenance/update` | Update maintenance status |
| GET | `/api/analytics/performance?days=7` | Performance trends and statistics |

## Development Patterns

### Backend Patterns

- **Database connections**: Always use context managers or explicit close() calls
- **Path handling**: Use `os.path.join()` for cross-platform compatibility
- **Module imports**: Backend modules add parent directory to `sys.path` for imports

### ML Model Patterns

- **Synthetic training**: Model pre-trained on 1000 synthetic samples based on real-world efficiency loss factors
- **Feature scaling**: Always use StandardScaler before prediction
- **Loss factors**: Temperature (-0.5%/°C above 25°C), Dust (up to -30%), Tilt (-1%/degree from optimal), Humidity (up to -5%)

### Frontend Patterns

- **API polling**: 30-second refresh interval for real-time updates
- **Data visualization**: Recharts library with ResponsiveContainer for all charts
- **Error handling**: Graceful degradation with loading states

## Technology Stack

**Backend**: Flask 3.0.0, scikit-learn 1.3.2, NumPy 1.26.2, SQLite3  
**Frontend**: React 18, Vite 5, Recharts 2.10  
**Data**: Offline-first SQLite database  
**ML**: Gradient Boosting Regressor with StandardScaler  

## Important Implementation Details

### Efficiency Loss Modeling

The ML model accounts for:
- **Temperature**: 0.5% loss per °C above 25°C
- **Dust**: Up to 30% loss at maximum accumulation
- **Tilt**: Optimal at 30° for mid-latitude (India ~25°N); seasonal adjustments in maintenance engine (15° summer, 35° winter)
- **Humidity**: Minor 5% impact at maximum

### Maintenance Thresholds

Defined in `maintenance_engine.py`:
- High dust threshold: 70%
- Medium dust threshold: 50%
- High temperature threshold: 45°C
- Efficiency loss alert: 15% below expected

### Sensor Simulation Realism

`sensor_simulator.py` models:
- Solar position: Sine wave peaking at noon (6 AM - 6 PM)
- Seasonal variations: Stronger sun in summer, reduced during monsoon
- Dust accumulation: 2% per day, higher in dry months (March-June), lower in monsoon
- Panel heating: Panels run 10°C hotter than ambient in full sun

## Windows-Specific Notes

- Use PowerShell for commands (not bash)
- Virtual environment activation: `venv\Scripts\activate`
- File paths use backslashes but code uses `os.path.join()` for compatibility

## Project-Specific Context

- **Target deployment**: Rural India, educational institutions, residential homes
- **Design constraints**: Offline-first for minimal internet dependency, cost-effective open-source stack
- **Panel capacity**: Default 1kW (configurable via PANEL_CAPACITY env var)
- **Location**: Assumes mid-latitude India (~25°N) for tilt optimization
