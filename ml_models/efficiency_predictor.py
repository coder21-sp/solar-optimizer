import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
import pickle
import os

class EfficiencyPredictor:
    """
    Machine Learning model for predicting solar panel efficiency
    Uses environmental factors to estimate performance degradation
    """
    
    def __init__(self, model_path=None):
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
        else:
            # Initialize with pre-trained model (for demo purposes)
            self._initialize_demo_model()
    
    def _initialize_demo_model(self):
        """Initialize a demo model with synthetic training data"""
        # Generate synthetic training data based on known relationships
        np.random.seed(42)
        n_samples = 1000
        
        # Features: sunlight_intensity, temperature, dust_level, panel_tilt, humidity
        X_train = np.random.rand(n_samples, 5)
        
        # Adjust ranges for realistic values
        X_train[:, 0] = X_train[:, 0]  # sunlight: 0-1
        X_train[:, 1] = X_train[:, 1] * 30 + 20  # temp: 20-50°C
        X_train[:, 2] = X_train[:, 2]  # dust: 0-1
        X_train[:, 3] = X_train[:, 3] * 60  # tilt: 0-60°
        X_train[:, 4] = X_train[:, 4]  # humidity: 0-1
        
        # Calculate target efficiency based on known factors
        y_train = self._calculate_theoretical_efficiency(X_train)
        
        # Train model
        self.scaler.fit(X_train)
        X_train_scaled = self.scaler.transform(X_train)
        
        # Use RandomForestRegressor for demo model (robust, fast to train)
        from sklearn.ensemble import RandomForestRegressor
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model_type = 'random_forest'
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
    
    def _calculate_theoretical_efficiency(self, X):
        """
        Calculate theoretical efficiency based on environmental factors
        This simulates real-world efficiency degradation
        """
        base_efficiency = 0.20  # 20% base efficiency for typical solar panels
        
        efficiencies = []
        for row in X:
            sunlight, temp, dust, tilt, humidity = row
            
            # Start with base efficiency
            eff = base_efficiency
            
            # Sunlight effect (linear relationship)
            eff *= sunlight
            
            # Temperature effect (negative correlation)
            # Panels lose ~0.5% per degree above 25°C
            if temp > 25:
                temp_loss = (temp - 25) * 0.005
                eff *= (1 - temp_loss)
            
            # Dust effect (reduces light transmission)
            dust_loss = dust * 0.30  # Up to 30% loss
            eff *= (1 - dust_loss)
            
            # Optimal tilt is ~30° for mid-latitudes
            tilt_efficiency = 1 - abs(tilt - 30) * 0.01  # 1% loss per degree from optimal
            eff *= max(tilt_efficiency, 0.7)  # Minimum 70% tilt efficiency
            
            # Humidity effect (minor impact)
            humidity_loss = humidity * 0.05  # Up to 5% loss
            eff *= (1 - humidity_loss)
            
            # Add some noise
            eff += np.random.normal(0, 0.01)
            
            efficiencies.append(max(0, min(eff, base_efficiency)))
        
        return np.array(efficiencies)
    
    def predict(self, sunlight_intensity, temperature, dust_level, panel_tilt, humidity):
        """
        Predict solar panel efficiency based on current conditions
        
        Parameters:
        - sunlight_intensity: 0-1 (0 = no sun, 1 = full sun)
        - temperature: Celsius
        - dust_level: 0-1 (0 = clean, 1 = very dusty)
        - panel_tilt: Degrees (0-90)
        - humidity: 0-1 (0 = dry, 1 = very humid)
        
        Returns:
        - Dictionary with efficiency prediction and loss factors
        """
        if not self.is_trained:
            raise ValueError("Model is not trained. Initialize or load a trained model first.")
        
        # Prepare input
        X = np.array([[sunlight_intensity, temperature, dust_level, panel_tilt, humidity]])
        X_scaled = self.scaler.transform(X)
        
        # Predict efficiency
        predicted_efficiency = self.model.predict(X_scaled)[0]
        
        # Calculate expected output (assuming 1kW panel capacity)
        panel_capacity = 1000  # Watts
        expected_output = predicted_efficiency * panel_capacity
        
        # Analyze loss factors
        loss_factors = self._analyze_loss_factors(
            sunlight_intensity, temperature, dust_level, panel_tilt, humidity
        )
        
        # Calculate ideal efficiency (no losses)
        ideal_efficiency = 0.20 * sunlight_intensity  # 20% base efficiency
        efficiency_loss = ideal_efficiency - predicted_efficiency
        
        return {
            'efficiency': round(predicted_efficiency, 4),
            'efficiency_percentage': round(predicted_efficiency * 100, 2),
            'expected_output': round(expected_output, 2),
            'efficiency_loss': round(efficiency_loss, 4),
            'efficiency_loss_percentage': round(efficiency_loss * 100, 2),
            'loss_factors': loss_factors,
            'conditions': {
                'sunlight_intensity': sunlight_intensity,
                'temperature': temperature,
                'dust_level': dust_level,
                'panel_tilt': panel_tilt,
                'humidity': humidity
            }
        }
    
    def _analyze_loss_factors(self, sunlight, temp, dust, tilt, humidity):
        """Identify and quantify the main efficiency loss factors"""
        factors = []
        
        # Temperature loss
        if temp > 25:
            temp_loss = (temp - 25) * 0.005
            factors.append({
                'factor': 'temperature',
                'impact': 'high' if temp_loss > 0.1 else 'medium' if temp_loss > 0.05 else 'low',
                'loss_percentage': round(temp_loss * 100, 2),
                'description': f'Temperature at {temp}°C (optimal: 25°C)'
            })
        
        # Dust loss
        if dust > 0.2:
            dust_loss = dust * 0.30
            factors.append({
                'factor': 'dust_accumulation',
                'impact': 'high' if dust > 0.6 else 'medium' if dust > 0.4 else 'low',
                'loss_percentage': round(dust_loss * 100, 2),
                'description': f'Dust level at {dust*100:.1f}%'
            })
        
        # Tilt suboptimal
        optimal_tilt = 30
        tilt_deviation = abs(tilt - optimal_tilt)
        if tilt_deviation > 10:
            tilt_loss = tilt_deviation * 0.01
            factors.append({
                'factor': 'panel_tilt',
                'impact': 'medium' if tilt_deviation > 20 else 'low',
                'loss_percentage': round(tilt_loss * 100, 2),
                'description': f'Tilt at {tilt}° (optimal: ~{optimal_tilt}°)'
            })
        
        # Humidity loss
        if humidity > 0.5:
            humidity_loss = humidity * 0.05
            factors.append({
                'factor': 'humidity',
                'impact': 'low',
                'loss_percentage': round(humidity_loss * 100, 2),
                'description': f'Humidity at {humidity*100:.1f}%'
            })
        
        # Sunlight
        if sunlight < 0.5:
            factors.append({
                'factor': 'low_sunlight',
                'impact': 'high',
                'loss_percentage': round((1 - sunlight) * 100, 2),
                'description': f'Sunlight intensity at {sunlight*100:.1f}%'
            })
        
        return factors
    
    def train(self, X_train, y_train):
        """Train the model with custom data"""
        self.scaler.fit(X_train)
        X_train_scaled = self.scaler.transform(X_train)
        
        # Use RandomForest for demo model to match preferred model choice
        self.model = RandomForestRegressor(
            n_estimators=200,
            max_depth=10,
            random_state=42
        )
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
    
    def save_model(self, path):
        """Save trained model to disk"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained
        }
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, path):
        """Load trained model from disk"""
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.is_trained = model_data['is_trained']
    
    def get_feature_importance(self):
        """Get feature importance from the trained model"""
        if not self.is_trained or self.model is None:
            return None
        
        feature_names = ['sunlight_intensity', 'temperature', 'dust_level', 'panel_tilt', 'humidity']
        importances = self.model.feature_importances_
        
        return {
            name: round(importance, 4)
            for name, importance in zip(feature_names, importances)
        }
