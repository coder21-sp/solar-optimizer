# 🌞 Solar Panel Efficiency Optimizer

## AI-Powered Smart Monitoring System

A comprehensive solution for monitoring and optimizing solar panel efficiency using machine learning, real-time sensor data, and predictive maintenance recommendations. Designed for deployment in residential, institutional, and rural solar installations across India.

---

## 📋 Problem Statement

Solar energy adoption in India faces efficiency losses of 10-30% due to:
- **Dust accumulation**
- **Shading and environmental factors**
- **Suboptimal panel tilt angles**
- **Temperature variations**
- **Poor maintenance practices**

Most solar systems lack real-time performance analytics or predictive maintenance capabilities, especially in rural and residential setups.

---

## ✨ Key Features

### 1. Real-Time Monitoring
- Energy output tracking
- Sunlight intensity measurement
- Temperature monitoring
- Dust level detection
- Panel tilt angle tracking
- Humidity monitoring

### 2. AI-Powered Predictions
- Machine learning model using Gradient Boosting
- Performance degradation forecasting
- Efficiency loss estimation
- Environmental impact analysis

### 3. Intelligent Maintenance Recommendations
- Automated cleaning schedule suggestions
- Optimal tilt angle recommendations
- Priority-based alert system
- Estimated efficiency gain calculations

### 4. Interactive Dashboard
- Real-time metrics visualization
- Historical performance trends
- 7-day analytics and insights
- Responsive design for all devices

### 5. Offline-First Architecture
- SQLite local database
- Minimal internet dependency
- Ideal for rural deployments
- Data sync capabilities

---

## 🏗️ Architecture

```
solar-panel-optimizer/
├── backend/              # Flask REST API
│   ├── app.py           # Main API server
│   └── maintenance_engine.py  # Recommendation engine
├── frontend/            # React dashboard
│   ├── src/
│   │   ├── App.jsx     # Main component
│   │   └── App.css     # Styling
│   └── index.html
├── ml_models/           # Machine learning models
│   └── efficiency_predictor.py
├── sensors/             # IoT sensor integration
│   └── sensor_simulator.py
├── data/                # SQLite database storage
├── tests/               # Unit and integration tests
└── docs/                # Documentation

```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+**
- **Node.js 16+**
- **pip** and **npm**

### Backend Setup

```bash
# Navigate to project directory
cd solar-panel-optimizer

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run backend server
python backend/app.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The dashboard will be available at `http://localhost:5173`

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/sensor/current` | Get current sensor readings |
| GET | `/api/sensor/history?hours=24` | Get historical data |
| POST | `/api/predict/efficiency` | Predict efficiency based on conditions |
| GET | `/api/maintenance/recommendations` | Get maintenance suggestions |
| GET | `/api/maintenance/history` | Get maintenance log |
| POST | `/api/maintenance/update` | Update maintenance status |
| GET | `/api/analytics/performance?days=7` | Get performance analytics |

---

## 🤖 Machine Learning Model

### Algorithm: Gradient Boosting Regressor
- **Features**: Sunlight intensity, temperature, dust level, panel tilt, humidity
- **Target**: Solar panel efficiency (0-20%)
- **Training**: 1000 synthetic samples based on real-world relationships
- **Accuracy**: Accounts for known efficiency loss factors

### Efficiency Loss Factors
- **Temperature**: -0.5% per °C above 25°C
- **Dust**: Up to -30% reduction
- **Tilt**: -1% per degree from optimal (30° for mid-latitude)
- **Humidity**: Up to -5% impact

---

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
# Backend
FLASK_ENV=development
FLASK_DEBUG=True
DATABASE_PATH=./data/solar_data.db
PORT=5000

# Frontend
VITE_API_BASE_URL=http://localhost:5000/api

# Sensor Configuration
PANEL_CAPACITY=1000  # Watts
LOCATION_LATITUDE=25.0  # Degrees (India)
DUST_ACCUMULATION_RATE=0.02  # 2% per day
```

---

## 🧪 Testing

```bash
# Run backend tests
pytest tests/

# Run frontend tests
cd frontend
npm test

# Run integration tests
python -m pytest tests/integration/
```

---

## 📊 Key Objectives Achieved

✅ **IoT Integration**: Simulated sensor feeds (replaceable with real sensors)  
✅ **Machine Learning**: Gradient Boosting for efficiency prediction  
✅ **Dashboard Interface**: React-based visualization with charts  
✅ **Offline-First**: SQLite database with minimal internet dependency  
✅ **Cost-Effective**: Open-source stack, lightweight deployment  
✅ **Scalable**: Suitable for small to medium installations  

---

## 🌍 Deployment Scenarios

### 1. Educational Institutions
- Monitor multiple panel arrays
- Student learning tool
- Real-time campus energy tracking

### 2. Residential Homes
- Single-panel monitoring
- Cost savings tracking
- Maintenance alerts

### 3. Rural Microgrids
- Offline-first operation
- Community energy management
- Minimal bandwidth requirements

---

## 🛠️ Technology Stack

### Backend
- **Flask**: REST API framework
- **SQLite**: Offline-first database
- **scikit-learn**: Machine learning
- **NumPy**: Numerical computations

### Frontend
- **React**: UI framework
- **Recharts**: Data visualization
- **Vite**: Build tool

### IoT (Configurable)
- **Sensor Simulator**: Built-in testing
- **Real Sensors**: ESP32/Arduino compatible
- **MQTT**: Optional IoT protocol support

---

## 📈 Performance Metrics

The system monitors and optimizes:
- ⚡ **Energy Output** (Watts)
- 📊 **Efficiency Percentage**
- 🌡️ **Temperature** (°C)
- 💨 **Dust Accumulation** (%)
- 📐 **Panel Tilt** (Degrees)
- 💧 **Humidity** (%)

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- Designed for solar installations across India
- Built with focus on rural and cost-effective deployments
- Inspired by real-world solar efficiency challenges

---

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact: [Your Email/Contact]
- Documentation: `/docs` folder

---

## 🔮 Future Enhancements

- [ ] Mobile app (React Native)
- [ ] Weather API integration
- [ ] Multi-panel array support
- [ ] Cloud sync for analytics
- [ ] WhatsApp/SMS alerts
- [ ] Energy cost savings calculator
- [ ] Comparison with nearby installations

---

**Made with ☀️ for a sustainable future**
