import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend import app as backend_module
app = backend_module.app

with app.test_client() as c:
    print('GET /api/model/info ->', c.get('/api/model/info').get_json())
    # try to add a sample (use values from simulator)
    sample = {
        'energy_output': 100.0,
        'sunlight_intensity': 0.8,
        'temperature': 30.0,
        'dust_level': 0.1,
        'panel_tilt': 30.0,
        'humidity': 0.4
    }
    print('POST /api/train/add_sample ->', c.post('/api/train/add_sample', json=sample).get_json())
