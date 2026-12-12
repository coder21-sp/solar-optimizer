"""
Training script for solar panel efficiency prediction model
Trains on real collected data from the SQLite database
"""

import sqlite3
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import pickle
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from ml_models.efficiency_predictor import EfficiencyPredictor

class ModelTrainer:
    def __init__(self, db_path='./data/solar_data.db'):
        self.db_path = db_path
        self.model = None
        self.scaler = StandardScaler()
        
    def load_data_from_database(self, min_samples=100):
        """Load training data from SQLite database"""
        print(f"Loading data from {self.db_path}...")
        
        conn = sqlite3.connect(self.db_path)
        
        # Load sensor readings
        query = """
            SELECT 
                sunlight_intensity,
                temperature,
                dust_level,
                panel_tilt,
                humidity,
                energy_output
            FROM sensor_readings
            WHERE energy_output IS NOT NULL
            ORDER BY timestamp DESC
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        print(f"Loaded {len(df)} samples from database")
        
        if len(df) < min_samples:
            print(f"⚠️  Warning: Only {len(df)} samples available. Minimum {min_samples} recommended.")
            print("Augmenting with synthetic data...")
            df = self._augment_with_synthetic_data(df, target_samples=min_samples)
        
        return df
    
    def _augment_with_synthetic_data(self, real_data, target_samples=1000):
        """Generate synthetic data to supplement real data"""
        n_synthetic = target_samples - len(real_data)
        
        if n_synthetic <= 0:
            return real_data
        
        print(f"Generating {n_synthetic} synthetic samples...")
        
        np.random.seed(42)
        
        # Generate synthetic features
        synthetic_X = np.random.rand(n_synthetic, 5)
        synthetic_X[:, 0] = synthetic_X[:, 0]  # sunlight: 0-1
        synthetic_X[:, 1] = synthetic_X[:, 1] * 30 + 20  # temp: 20-50°C
        synthetic_X[:, 2] = synthetic_X[:, 2]  # dust: 0-1
        synthetic_X[:, 3] = synthetic_X[:, 3] * 60  # tilt: 0-60°
        synthetic_X[:, 4] = synthetic_X[:, 4]  # humidity: 0-1
        
        # Calculate synthetic targets using physics-based model
        synthetic_y = self._calculate_theoretical_efficiency(synthetic_X)
        
        # Create DataFrame
        synthetic_df = pd.DataFrame(synthetic_X, columns=[
            'sunlight_intensity', 'temperature', 'dust_level', 
            'panel_tilt', 'humidity'
        ])
        synthetic_df['energy_output'] = synthetic_y
        
        # Combine real and synthetic data
        combined = pd.concat([real_data, synthetic_df], ignore_index=True)
        print(f"Total samples: {len(combined)} (Real: {len(real_data)}, Synthetic: {n_synthetic})")
        
        return combined
    
    def _calculate_theoretical_efficiency(self, X):
        """Calculate theoretical efficiency based on physics"""
        panel_capacity = 1000  # Watts
        base_efficiency = 0.20  # 20%
        
        efficiencies = []
        for row in X:
            sunlight, temp, dust, tilt, humidity = row
            
            eff = base_efficiency
            
            # Sunlight effect
            eff *= sunlight
            
            # Temperature effect (-0.5% per °C above 25°C)
            if temp > 25:
                temp_loss = (temp - 25) * 0.005
                eff *= (1 - temp_loss)
            
            # Dust effect (up to 30% loss)
            dust_loss = dust * 0.30
            eff *= (1 - dust_loss)
            
            # Tilt effect (optimal at 30°)
            tilt_efficiency = 1 - abs(tilt - 30) * 0.01
            eff *= max(tilt_efficiency, 0.7)
            
            # Humidity effect (up to 5% loss)
            humidity_loss = humidity * 0.05
            eff *= (1 - humidity_loss)
            
            # Add noise
            eff += np.random.normal(0, 0.01)
            
            # Convert to watts
            output = max(0, min(eff, base_efficiency)) * panel_capacity
            efficiencies.append(output)
        
        return np.array(efficiencies)
    
    def prepare_data(self, df):
        """Prepare features and target for training"""
        # Features
        X = df[['sunlight_intensity', 'temperature', 'dust_level', 
                'panel_tilt', 'humidity']].values
        
        # Target (convert energy output to efficiency)
        y = df['energy_output'].values
        
        return X, y
    
    def train(self, X, y, test_size=0.2, model_type='random_forest'):
        """Train the model"""
        print("\n" + "="*60)
        print("TRAINING SOLAR PANEL EFFICIENCY PREDICTION MODEL")
        print("="*60)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        print(f"\nTraining samples: {len(X_train)}")
        print(f"Test samples: {len(X_test)}")
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        print(f"\nTraining {model_type} model...")
        
        if model_type == 'gradient_boosting':
            self.model = GradientBoostingRegressor(
                n_estimators=200,
                learning_rate=0.1,
                max_depth=5,
                random_state=42,
                verbose=0
            )
        elif model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                random_state=42,
                verbose=0
            )
        else:
            raise ValueError(f"Unknown model type: {model_type}")
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred_train = self.model.predict(X_train_scaled)
        y_pred_test = self.model.predict(X_test_scaled)
        
        print("\n" + "-"*60)
        print("MODEL PERFORMANCE")
        print("-"*60)
        
        print("\nTraining Set:")
        print(f"  R² Score: {r2_score(y_train, y_pred_train):.4f}")
        print(f"  RMSE: {np.sqrt(mean_squared_error(y_train, y_pred_train)):.2f} W")
        print(f"  MAE: {mean_absolute_error(y_train, y_pred_train):.2f} W")
        
        print("\nTest Set:")
        print(f"  R² Score: {r2_score(y_test, y_pred_test):.4f}")
        print(f"  RMSE: {np.sqrt(mean_squared_error(y_test, y_pred_test)):.2f} W")
        print(f"  MAE: {mean_absolute_error(y_test, y_pred_test):.2f} W")
        
        # Feature importance
        if hasattr(self.model, 'feature_importances_'):
            print("\nFeature Importance:")
            features = ['Sunlight', 'Temperature', 'Dust', 'Tilt', 'Humidity']
            importances = self.model.feature_importances_
            for feat, imp in sorted(zip(features, importances), 
                                   key=lambda x: x[1], reverse=True):
                print(f"  {feat:12s}: {imp:.4f} {'█' * int(imp * 50)}")
        
        print("\n" + "="*60)
        
        return {
            'train_r2': r2_score(y_train, y_pred_train),
            'test_r2': r2_score(y_test, y_pred_test),
            'train_rmse': np.sqrt(mean_squared_error(y_train, y_pred_train)),
            'test_rmse': np.sqrt(mean_squared_error(y_test, y_pred_test)),
        }
    
    def save_model(self, path='./ml_models/trained_model.pkl'):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': True
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"\n✅ Model saved to: {path}")
        print(f"   File size: {os.path.getsize(path) / 1024:.2f} KB")
    
    def load_model(self, path='./ml_models/trained_model.pkl'):
        """Load trained model from disk"""
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        
        print(f"✅ Model loaded from: {path}")


def main():
    """Main training pipeline"""
    print("🌞 Solar Panel Efficiency Model Training")
    print("="*60)
    
    # Initialize trainer
    db_path = './data/solar_data.db'
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        print("Run the backend server first to collect data: python backend/app.py")
        return
    
    trainer = ModelTrainer(db_path)
    
    # Load data
    df = trainer.load_data_from_database(min_samples=500)
    
    if df.empty:
        print("❌ No data available for training")
        return
    
    # Prepare data
    X, y = trainer.prepare_data(df)
    
    # Train model
        # Default to random_forest for this project (robust and fast)
    results = trainer.train(X, y, model_type='random_forest')
    
    # Save model
    trainer.save_model('./ml_models/trained_model.pkl')
    
    print("\n" + "="*60)
    print("✅ TRAINING COMPLETE!")
    print("="*60)
    print("\nTo use the trained model, update backend/app.py:")
    print("  predictor = EfficiencyPredictor('./ml_models/trained_model.pkl')")
    print("\n")


if __name__ == '__main__':
    main()
