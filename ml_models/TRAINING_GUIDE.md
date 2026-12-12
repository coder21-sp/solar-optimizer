# ML Model Training Guide

## Overview

The Solar Panel Efficiency Predictor uses a Gradient Boosting Regressor to predict energy output based on environmental conditions.

## Training Methods

### Method 1: Train on Real Collected Data (Recommended)

**Step 1: Collect Data**
Run the system for several days/weeks to collect real sensor data:
```powershell
cd C:\Users\Asus\projects\solar-panel-optimizer
python backend/app.py
```

The backend automatically stores sensor readings in `data/solar_data.db`.

**Step 2: Train the Model**
```powershell
python ml_models/train_model.py
```

This will:
- Load all sensor readings from the database
- Augment with synthetic data if needed (minimum 500 samples recommended)
- Train a Gradient Boosting model
- Show performance metrics (R², RMSE, MAE)
- Display feature importance
- Save the trained model to `ml_models/trained_model.pkl`

**Step 3: Use the Trained Model**

Update `backend/app.py` line 17:
```python
# Change from:
predictor = EfficiencyPredictor()

# To:
predictor = EfficiencyPredictor('./ml_models/trained_model.pkl')
```

### Method 2: Train on Your Own Dataset

If you have external data (CSV file), use this approach:

**Step 1: Prepare CSV file**
Create a CSV with these columns:
```csv
sunlight_intensity,temperature,dust_level,panel_tilt,humidity,energy_output
0.85,28.5,0.15,30.0,0.45,165.3
0.92,31.2,0.20,30.0,0.40,170.8
...
```

**Step 2: Create custom training script**
```python
import pandas as pd
from ml_models.train_model import ModelTrainer

# Load your data
df = pd.read_csv('your_data.csv')

# Initialize trainer
trainer = ModelTrainer()

# Prepare data
X, y = trainer.prepare_data(df)

# Train
trainer.train(X, y)

# Save
trainer.save_model('./ml_models/custom_model.pkl')
```

## Model Features

The model uses 5 input features:

1. **Sunlight Intensity** (0-1): Solar irradiance normalized
2. **Temperature** (°C): Panel surface temperature
3. **Dust Level** (0-1): Dust accumulation percentage
4. **Panel Tilt** (degrees): Panel angle from horizontal
5. **Humidity** (0-1): Relative humidity

**Target:** Energy output in Watts

## Performance Metrics

- **R² Score**: Measures how well the model explains variance (1.0 = perfect)
- **RMSE**: Root Mean Squared Error in Watts (lower is better)
- **MAE**: Mean Absolute Error in Watts (average prediction error)

**Good Performance:**
- R² > 0.85 on test set
- RMSE < 20W for 1kW panel
- MAE < 15W

## Feature Importance

After training, the script shows which features have the most impact:

```
Feature Importance:
  Sunlight    : 0.4523 ██████████████████████
  Dust        : 0.2145 ██████████
  Temperature : 0.1892 █████████
  Tilt        : 0.0876 ████
  Humidity    : 0.0564 ██
```

## Advanced Training Options

### Change Model Type

Edit `train_model.py` line 275:
```python
# Use Random Forest instead
results = trainer.train(X, y, model_type='random_forest')
```

### Hyperparameter Tuning

Edit the model initialization in `train_model.py`:
```python
self.model = GradientBoostingRegressor(
    n_estimators=300,      # More trees (default: 200)
    learning_rate=0.05,    # Slower learning (default: 0.1)
    max_depth=7,           # Deeper trees (default: 5)
    random_state=42
)
```

### Train with More Synthetic Data

```python
# Increase synthetic samples
df = trainer.load_data_from_database(min_samples=2000)
```

## Troubleshooting

**"Database not found"**
- Run `python backend/app.py` first to create the database

**"Only X samples available"**
- Let the system run longer to collect more data
- The script will auto-generate synthetic data to supplement

**Low R² score (<0.70)**
- Collect more real data
- Check sensor accuracy
- Try different model types (Random Forest)

**Model too large**
- Reduce `n_estimators` (e.g., 100 instead of 200)
- Reduce `max_depth` (e.g., 3 instead of 5)

## Retraining Schedule

**Recommended:**
- Initial training: After 1 week of data collection
- Retrain: Every 1-2 months to adapt to seasonal changes
- Emergency retrain: After hardware changes or sensor recalibration

## Model Versioning

Save different model versions:
```powershell
python ml_models/train_model.py
# Model saved to: ml_models/trained_model.pkl

# Rename to version it
mv ml_models/trained_model.pkl ml_models/model_v1.0_2025-10-22.pkl
```

## Integration with Real Sensors

Once you have real sensors connected, the model will automatically train on real data instead of synthetic data. The prediction accuracy will improve significantly with real-world measurements.

## Next Steps

1. Let the system collect data for at least 1 week
2. Run training script
3. Evaluate model performance
4. Deploy trained model
5. Monitor predictions vs actual output
6. Retrain periodically with new data
