import React, { useState, useEffect } from 'react';
import {
  LineChart, Line, AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';
import './App.css';

const API_BASE_URL = 'http://localhost:5000/api';

function App() {
  const [sensorData, setSensorData] = useState(null);
  const [historicalData, setHistoricalData] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('dashboard');

  useEffect(() => {
    fetchAllData();
    const interval = setInterval(fetchAllData, 30000); // Refresh every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchAllData = async () => {
    try {
      await Promise.all([
        fetchCurrentSensor(),
        fetchHistoricalData(),
        fetchRecommendations(),
        fetchAnalytics()
      ]);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching data:', error);
      setLoading(false);
    }
  };

  const fetchCurrentSensor = async () => {
    const response = await fetch(`${API_BASE_URL}/sensor/current`);
    const data = await response.json();
    setSensorData(data);
  };

  const fetchHistoricalData = async () => {
    const response = await fetch(`${API_BASE_URL}/sensor/history?hours=24`);
    const data = await response.json();
    setHistoricalData(data.slice(0, 48)); // Last 48 readings
  };

  const fetchRecommendations = async () => {
    const response = await fetch(`${API_BASE_URL}/maintenance/recommendations`);
    const data = await response.json();
    setRecommendations(data.recommendations || []);
  };

  const fetchAnalytics = async () => {
    const response = await fetch(`${API_BASE_URL}/analytics/performance?days=7`);
    const data = await response.json();
    setAnalytics(data);
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return '#6b7280';
    }
  };

  const getStatusColor = (value, thresholds) => {
    if (value >= thresholds.good) return '#10b981';
    if (value >= thresholds.warning) return '#f59e0b';
    return '#ef4444';
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading Solar Panel Optimizer...</p>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <h1>🌞 Solar Panel Efficiency Optimizer</h1>
          <p>AI-Powered Smart Monitoring System</p>
        </div>
        <div className="header-status">
          <span className="status-badge status-operational">● Operational</span>
          <span className="timestamp">Last updated: {new Date().toLocaleTimeString()}</span>
        </div>
      </header>

      <nav className="tabs">
        <button
          className={activeTab === 'dashboard' ? 'tab active' : 'tab'}
          onClick={() => setActiveTab('dashboard')}
        >
          Dashboard
        </button>
        <button
          className={activeTab === 'analytics' ? 'tab active' : 'tab'}
          onClick={() => setActiveTab('analytics')}
        >
          Analytics
        </button>
        <button
          className={activeTab === 'maintenance' ? 'tab active' : 'tab'}
          onClick={() => setActiveTab('maintenance')}
        >
          Maintenance
        </button>
      </nav>

      <main className="main-content">
        {activeTab === 'dashboard' && (
          <div className="dashboard">
            {/* Current Metrics */}
            <div className="metrics-grid">
              <div className="metric-card">
                <h3>Energy Output</h3>
                <div className="metric-value" style={{ color: getStatusColor(sensorData?.energy_output || 0, { good: 150, warning: 80 }) }}>
                  {sensorData?.energy_output?.toFixed(1) || '0'} W
                </div>
                <p className="metric-label">Current Generation</p>
              </div>

              <div className="metric-card">
                <h3>Efficiency</h3>
                <div className="metric-value" style={{ color: getStatusColor((sensorData?.energy_output / sensorData?.panel_capacity * 100) || 0, { good: 15, warning: 10 }) }}>
                  {((sensorData?.energy_output / sensorData?.panel_capacity * 100) || 0).toFixed(1)}%
                </div>
                <p className="metric-label">Current Efficiency</p>
              </div>

              <div className="metric-card">
                <h3>Sunlight</h3>
                <div className="metric-value">
                  {((sensorData?.sunlight_intensity || 0) * 100).toFixed(0)}%
                </div>
                <p className="metric-label">Light Intensity</p>
              </div>

              <div className="metric-card">
                <h3>Temperature</h3>
                <div className="metric-value" style={{ color: getStatusColor(sensorData?.temperature || 25, { good: 0, warning: 40 }) }}>
                  {sensorData?.temperature?.toFixed(1) || '0'}°C
                </div>
                <p className="metric-label">Panel Temperature</p>
              </div>

              <div className="metric-card">
                <h3>Dust Level</h3>
                <div className="metric-value" style={{ color: getStatusColor(100 - (sensorData?.dust_level || 0) * 100, { good: 70, warning: 50 }) }}>
                  {((sensorData?.dust_level || 0) * 100).toFixed(0)}%
                </div>
                <p className="metric-label">Accumulation</p>
              </div>

              <div className="metric-card">
                <h3>Panel Tilt</h3>
                <div className="metric-value">
                  {sensorData?.panel_tilt?.toFixed(1) || '0'}°
                </div>
                <p className="metric-label">Current Angle</p>
              </div>
            </div>

            {/* Charts */}
            <div className="charts-grid">
              <div className="chart-card">
                <h3>Energy Output (Last 24 Hours)</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <AreaChart data={historicalData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={(time) => new Date(time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    />
                    <YAxis />
                    <Tooltip
                      labelFormatter={(time) => new Date(time).toLocaleString()}
                      formatter={(value) => [`${value.toFixed(2)} W`, 'Energy']}
                    />
                    <Area type="monotone" dataKey="energy_output" stroke="#3b82f6" fill="#93c5fd" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>

              <div className="chart-card">
                <h3>Environmental Factors</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <LineChart data={historicalData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis
                      dataKey="timestamp"
                      tickFormatter={(time) => new Date(time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    />
                    <YAxis />
                    <Tooltip labelFormatter={(time) => new Date(time).toLocaleString()} />
                    <Legend />
                    <Line type="monotone" dataKey="temperature" stroke="#ef4444" name="Temp (°C)" />
                    <Line type="monotone" dataKey="dust_level" stroke="#f59e0b" name="Dust" />
                    <Line type="monotone" dataKey="humidity" stroke="#06b6d4" name="Humidity" />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Quick Recommendations */}
            <div className="quick-recommendations">
              <h3>Priority Alerts</h3>
              {recommendations.slice(0, 3).map((rec, idx) => (
                <div key={idx} className="recommendation-item" style={{ borderLeftColor: getPriorityColor(rec.priority) }}>
                  <div className="recommendation-header">
                    <span className="recommendation-type">{rec.action_type?.toUpperCase()}</span>
                    <span className="recommendation-priority" style={{ backgroundColor: getPriorityColor(rec.priority) }}>
                      {rec.priority}
                    </span>
                  </div>
                  <p>{rec.description}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'analytics' && analytics && (
          <div className="analytics">
            <div className="stats-grid">
              <div className="stat-card">
                <h4>Average Output</h4>
                <p className="stat-value">{analytics.statistics?.avg_output?.toFixed(2) || '0'} W</p>
              </div>
              <div className="stat-card">
                <h4>Peak Output</h4>
                <p className="stat-value">{analytics.statistics?.max_output?.toFixed(2) || '0'} W</p>
              </div>
              <div className="stat-card">
                <h4>Minimum Output</h4>
                <p className="stat-value">{analytics.statistics?.min_output?.toFixed(2) || '0'} W</p>
              </div>
              <div className="stat-card">
                <h4>Data Points</h4>
                <p className="stat-value">{analytics.statistics?.reading_count || '0'}</p>
              </div>
            </div>

            <div className="chart-card full-width">
              <h3>Performance Trends (7 Days)</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={analytics.trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="avg_output" fill="#3b82f6" name="Avg Output (W)" />
                  <Bar dataKey="avg_dust" fill="#f59e0b" name="Avg Dust" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {activeTab === 'maintenance' && (
          <div className="maintenance">
            <h2>Maintenance Recommendations</h2>
            <div className="recommendations-list">
              {recommendations.map((rec, idx) => (
                <div key={idx} className="recommendation-card" style={{ borderTopColor: getPriorityColor(rec.priority) }}>
                  <div className="recommendation-header">
                    <div>
                      <span className="recommendation-type-badge">{rec.action_type}</span>
                      <span className="recommendation-urgency">{rec.urgency}</span>
                    </div>
                    <span className="priority-badge" style={{ backgroundColor: getPriorityColor(rec.priority) }}>
                      {rec.priority?.toUpperCase()}
                    </span>
                  </div>
                  <p className="recommendation-description">{rec.description}</p>
                  {rec.estimated_gain && (
                    <p className="recommendation-gain">
                      <strong>Expected Benefit:</strong> {rec.estimated_gain}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      <footer className="footer">
        <p>Solar Panel Efficiency Optimizer © 2025 | Offline-First Design for Rural Deployments</p>
      </footer>
    </div>
  );
}

export default App;
