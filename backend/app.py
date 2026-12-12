from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
import sqlite3
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
try:
    from ml_models.efficiency_predictor import EfficiencyPredictor
    _REAL_PREDICTOR_AVAILABLE = True
except Exception:
    # ML dependencies (numpy/scikit-learn) may be missing; fallback to a lightweight predictor
    EfficiencyPredictor = None
    _REAL_PREDICTOR_AVAILABLE = False

from sensors.sensor_simulator import SensorSimulator
from backend.maintenance_engine import MaintenanceEngine

app = Flask(__name__)
CORS(app)

# Initialize components
simulator = SensorSimulator()
maintenance_engine = MaintenanceEngine()

# Initialize predictor (use a dummy fallback if ML stack is unavailable)
if _REAL_PREDICTOR_AVAILABLE:
    try:
        predictor = EfficiencyPredictor()
    except Exception:
        # If initialization fails for any reason, fall back to dummy predictor
        _REAL_PREDICTOR_AVAILABLE = False

if not _REAL_PREDICTOR_AVAILABLE:
    print("⚠️  ML predictor not available. Using lightweight fallback predictor.")

    class DummyPredictor:
        def predict(self, sunlight_intensity, temperature, dust_level, panel_tilt, humidity):
            # Simple deterministic estimation (no numpy/scikit-learn required)
            base_eff = 0.20 * (sunlight_intensity or 0)
            eff = base_eff

            # Temperature effect
            if temperature is not None and temperature > 25:
                temp_loss = (temperature - 25) * 0.005
                eff *= max(0.0, 1 - temp_loss)

            # Dust effect
            if dust_level is not None:
                dust_loss = dust_level * 0.30
                eff *= max(0.0, 1 - dust_loss)

            # Tilt effect (optimal ~30°)
            tilt = panel_tilt if panel_tilt is not None else 30
            tilt_eff = 1 - abs(tilt - 30) * 0.01
            eff *= max(0.7, tilt_eff)

            # Humidity effect
            if humidity is not None:
                humidity_loss = humidity * 0.05
                eff *= max(0.0, 1 - humidity_loss)

            # Expected output assuming 1kW panel
            expected_output = eff * 1000

            ideal_efficiency = 0.20 * (sunlight_intensity or 0)
            efficiency_loss = ideal_efficiency - eff

            return {
                'efficiency': round(eff, 4),
                'efficiency_percentage': round(eff * 100, 2),
                'expected_output': round(expected_output, 2),
                'efficiency_loss': round(efficiency_loss, 4),
                'efficiency_loss_percentage': round(efficiency_loss * 100, 2),
                'loss_factors': [],
            'conditions': {
                    'sunlight_intensity': sunlight_intensity,
                    'temperature': temperature,
                    'dust_level': dust_level,
                    'panel_tilt': panel_tilt,
                    'humidity': humidity
                }
            }

    predictor = DummyPredictor()

# Database setup
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'solar_data.db')

def init_db():
    """Initialize SQLite database for offline-first storage"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            energy_output REAL,
            sunlight_intensity REAL,
            temperature REAL,
            dust_level REAL,
            panel_tilt REAL,
            humidity REAL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            predicted_efficiency REAL,
            expected_output REAL,
            efficiency_loss REAL,
            factors TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS maintenance_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            action_type TEXT,
            priority TEXT,
            description TEXT,
            status TEXT DEFAULT 'pending'
        )
    ''')
    
    conn.commit()
    conn.close()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/sensor/current', methods=['GET'])
def get_current_sensor_data():
    """Get current sensor readings (simulated or real)"""
    data = simulator.get_current_reading()
    
    # Store in database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO sensor_readings 
        (energy_output, sunlight_intensity, temperature, dust_level, panel_tilt, humidity)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (data['energy_output'], data['sunlight_intensity'], data['temperature'],
          data['dust_level'], data['panel_tilt'], data['humidity']))
    conn.commit()
    conn.close()
    
    return jsonify(data)

@app.route('/api/sensor/history', methods=['GET'])
def get_sensor_history():
    """Get historical sensor data"""
    hours = request.args.get('hours', 24, type=int)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM sensor_readings 
        WHERE timestamp >= datetime('now', '-' || ? || ' hours')
        ORDER BY timestamp DESC
    ''', (hours,))
    
    columns = [desc[0] for desc in cursor.description]
    data = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify(data)

@app.route('/api/predict/efficiency', methods=['POST'])
def predict_efficiency():
    """Predict solar panel efficiency based on current conditions"""
    data = request.json
    
    prediction = predictor.predict(
        sunlight_intensity=data.get('sunlight_intensity'),
        temperature=data.get('temperature'),
        dust_level=data.get('dust_level'),
        panel_tilt=data.get('panel_tilt'),
        humidity=data.get('humidity')
    )
    
    # Store prediction
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO predictions 
        (predicted_efficiency, expected_output, efficiency_loss, factors)
        VALUES (?, ?, ?, ?)
    ''', (prediction['efficiency'], prediction['expected_output'],
          prediction['efficiency_loss'], str(prediction['loss_factors'])))
    conn.commit()
    conn.close()
    
    return jsonify(prediction)

@app.route('/api/maintenance/recommendations', methods=['GET'])
def get_maintenance_recommendations():
    """Get maintenance recommendations based on current conditions"""
    # Get latest sensor data
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT 1')
    
    columns = [desc[0] for desc in cursor.description]
    latest_data = dict(zip(columns, cursor.fetchone() or []))
    conn.close()
    
    if not latest_data:
        return jsonify({'recommendations': [], 'message': 'No sensor data available'})
    
    recommendations = maintenance_engine.generate_recommendations(latest_data)
    
    # Store recommendations
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    for rec in recommendations:
        cursor.execute('''
            INSERT INTO maintenance_logs (action_type, priority, description)
            VALUES (?, ?, ?)
        ''', (rec['action_type'], rec['priority'], rec['description']))
    conn.commit()
    conn.close()
    
    return jsonify({'recommendations': recommendations, 'timestamp': datetime.now().isoformat()})

@app.route('/api/maintenance/history', methods=['GET'])
def get_maintenance_history():
    """Get maintenance action history"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM maintenance_logs ORDER BY timestamp DESC LIMIT 50')
    
    columns = [desc[0] for desc in cursor.description]
    data = [dict(zip(columns, row)) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify(data)

@app.route('/api/maintenance/update', methods=['POST'])
def update_maintenance_status():
    """Update maintenance action status"""
    data = request.json
    action_id = data.get('id')
    status = data.get('status')
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE maintenance_logs SET status = ? WHERE id = ?', (status, action_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'id': action_id, 'status': status})

@app.route('/api/analytics/performance', methods=['GET'])
def get_performance_analytics():
    """Get performance analytics and trends"""
    days = request.args.get('days', 7, type=int)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Average efficiency over time
    cursor.execute('''
        SELECT DATE(timestamp) as date, 
               AVG(energy_output) as avg_output,
               AVG(sunlight_intensity) as avg_sunlight,
               AVG(temperature) as avg_temp,
               AVG(dust_level) as avg_dust
        FROM sensor_readings
        WHERE timestamp >= datetime('now', '-' || ? || ' days')
        GROUP BY DATE(timestamp)
        ORDER BY date
    ''', (days,))
    
    columns = [desc[0] for desc in cursor.description]
    trends = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    # Overall statistics
    cursor.execute('''
        SELECT 
            AVG(energy_output) as avg_output,
            MAX(energy_output) as max_output,
            MIN(energy_output) as min_output,
            AVG(dust_level) as avg_dust,
            COUNT(*) as reading_count
        FROM sensor_readings
        WHERE timestamp >= datetime('now', '-' || ? || ' days')
    ''', (days,))
    
    stats = dict(zip([desc[0] for desc in cursor.description], cursor.fetchone() or []))
    conn.close()
    
    return jsonify({'trends': trends, 'statistics': stats})


@app.route('/api/model/info', methods=['GET'])
def get_model_info():
    """Return information about which predictor is active and feature importances if available"""
    trained_model_path = os.path.join(os.path.dirname(__file__), '..', 'ml_models', 'trained_model.pkl')

    if not _REAL_PREDICTOR_AVAILABLE:
        return jsonify({'active_model': 'dummy', 'model_type': None, 'feature_importances': None})

    # If a trained model file exists but the running predictor isn't using it,
    # try to load it so the API reflects the trained model without restarting.
    active = 'demo'
    feature_importances = None

    if os.path.exists(trained_model_path):
        try:
            # Load trained predictor instance
            global predictor
            predictor = EfficiencyPredictor(trained_model_path)
            active = 'trained'
        except Exception:
            # If loading fails, keep demo predictor
            active = 'demo'

    try:
        if hasattr(predictor, 'get_feature_importance'):
            feature_importances = predictor.get_feature_importance()
    except Exception:
        feature_importances = None

    model_type = None
    try:
        if predictor is not None:
            model_type = getattr(predictor, 'model_type', None) or getattr(predictor, 'model', None).__class__.__name__
    except Exception:
        model_type = None

    return jsonify({'active_model': active, 'model_type': model_type, 'feature_importances': feature_importances})


@app.route('/api/train/add_sample', methods=['POST'])
def add_training_sample():
    """Add a sensor reading to the training DB (useful to collect labeled samples)."""
    data = request.json or {}
    required = ['energy_output', 'sunlight_intensity', 'temperature', 'dust_level', 'panel_tilt', 'humidity']
    if not all(k in data for k in required):
        return jsonify({'success': False, 'error': 'Missing required fields', 'required': required}), 400

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO sensor_readings (energy_output, sunlight_intensity, temperature, dust_level, panel_tilt, humidity)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (data['energy_output'], data['sunlight_intensity'], data['temperature'], data['dust_level'], data['panel_tilt'], data['humidity']))
    conn.commit()
    conn.close()

    return jsonify({'success': True})


@app.route('/api/train/retrain', methods=['POST'])
def retrain_model():
    """Trigger retraining of the ML model using DB data. Returns training stats.
    JSON body may include {"model_type": "random_forest"} (optional)
    """
    if not _REAL_PREDICTOR_AVAILABLE:
        return jsonify({'success': False, 'error': 'ML stack not available on server'}), 400

    body = request.json or {}
    model_type = body.get('model_type', 'random_forest')

    try:
        # Import trainer class and run training
        from ml_models.train_model import ModelTrainer

        trainer = ModelTrainer(db_path=DB_PATH)
        df = trainer.load_data_from_database(min_samples=100)
        if df.empty:
            return jsonify({'success': False, 'error': 'No data available for training'}), 400

        X, y = trainer.prepare_data(df)
        results = trainer.train(X, y, model_type=model_type)
        # Save model
        trainer.save_model(os.path.join(os.path.dirname(__file__), '..', 'ml_models', 'trained_model.pkl'))

        # Reload predictor
        global predictor
        predictor = EfficiencyPredictor(os.path.join(os.path.dirname(__file__), '..', 'ml_models', 'trained_model.pkl'))

        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/model/set_dummy', methods=['POST'])
def set_dummy_model():
    """Force the backend to use the dummy predictor (no ML)."""
    global predictor
    class DummyPredictorLocal:
        def predict(self, sunlight_intensity, temperature, dust_level, panel_tilt, humidity):
            base_eff = 0.20 * (sunlight_intensity or 0)
            eff = base_eff
            if temperature is not None and temperature > 25:
                temp_loss = (temperature - 25) * 0.005
                eff *= max(0.0, 1 - temp_loss)
            if dust_level is not None:
                dust_loss = dust_level * 0.30
                eff *= max(0.0, 1 - dust_loss)
            tilt = panel_tilt if panel_tilt is not None else 30
            tilt_eff = 1 - abs(tilt - 30) * 0.01
            eff *= max(0.7, tilt_eff)
            if humidity is not None:
                humidity_loss = humidity * 0.05
                eff *= max(0.0, 1 - humidity_loss)
            expected_output = eff * 1000
            ideal_efficiency = 0.20 * (sunlight_intensity or 0)
            efficiency_loss = ideal_efficiency - eff
            return {
                'efficiency': round(eff, 4),
                'efficiency_percentage': round(eff * 100, 2),
                'expected_output': round(expected_output, 2),
                'efficiency_loss': round(efficiency_loss, 4),
                'efficiency_loss_percentage': round(efficiency_loss * 100, 2),
                'loss_factors': [],
                'conditions': {
                    'sunlight_intensity': sunlight_intensity,
                    'temperature': temperature,
                    'dust_level': dust_level,
                    'panel_tilt': panel_tilt,
                    'humidity': humidity
                }
            }

    predictor = DummyPredictorLocal()
    return jsonify({'success': True, 'active_model': 'dummy'})

if __name__ == '__main__':
    init_db()
    print("🌞 Solar Panel Efficiency Optimizer API")
    print("=" * 50)
    print("Initializing database...")
    print("Starting Flask server on http://localhost:5000")
    print("API Endpoints:")
    print("  - GET  /api/health")
    print("  - GET  /api/sensor/current")
    print("  - GET  /api/sensor/history")
    print("  - POST /api/predict/efficiency")
    print("  - GET  /api/maintenance/recommendations")
    print("  - GET  /api/maintenance/history")
    print("  - POST /api/maintenance/update")
    print("  - GET  /api/analytics/performance")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
