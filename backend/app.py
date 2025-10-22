from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
import sqlite3
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from ml_models.efficiency_predictor import EfficiencyPredictor
from sensors.sensor_simulator import SensorSimulator
from backend.maintenance_engine import MaintenanceEngine

app = Flask(__name__)
CORS(app)

# Initialize components
predictor = EfficiencyPredictor()
simulator = SensorSimulator()
maintenance_engine = MaintenanceEngine()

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
