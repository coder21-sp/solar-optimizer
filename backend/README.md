# Backend (Flask) — Run & Dev Guide

This document explains how to run the backend API located in `backend/app.py`.

What this service does

- Provides a Flask-based API exposing endpoints such as `/api/health`, `/api/sensor/current`, `/api/predict/efficiency`, `/api/maintenance/*`, and `/api/analytics/performance`.
- Uses an SQLite database at `data/solar_data.db` (created automatically on first run).
- Uses an ML predictor by default (`ml_models/efficiency_predictor.py`) but falls back to a lightweight, dependency-free predictor when NumPy / scikit-learn are not available (useful for quick dev runs on Windows).

Quick start (PowerShell)

Open PowerShell in the project root (where `backend/` is located) and run:

```powershell
# 1) Create and activate a venv (one-time)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) Install minimal web dependencies (we keep ML deps optional to avoid heavy builds)
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install Flask==3.0.0 flask-cors==4.0.0 python-dotenv==1.0.0

# 3) Start the API server
.venv\Scripts\python .\backend\app.py
```

- The server runs in development mode by default on http://localhost:5000.
- The SQLite DB will be created at `data/solar_data.db`.

Quick verification (from PowerShell)

```powershell
# Verify /api/health (after server started)
Invoke-RestMethod -Uri http://localhost:5000/api/health

# Or, run an in-process test (no server network required)
.venv\Scripts\python .\tools\check_health.py
```

Why you might see a fallback predictor

- Building NumPy / scikit-learn from source on some Windows systems (or on 32-bit Python) can fail because compiled wheels are not available or a suitable C toolchain is missing.
- To make local development easier, `backend/app.py` will try to import the real `EfficiencyPredictor`. If that import or initialization fails, the app will print a warning and use a lightweight `DummyPredictor` that does deterministic but simple predictions (no heavy dependencies required).

How to enable the full ML predictor (recommended for real predictions)

Option A — Install 64-bit CPython and pip wheels (simple):

1. Install 64-bit Python from https://www.python.org/downloads/windows (x86-64 installer).
2. Recreate the venv and install the full `requirements.txt`:

```powershell
# (after installing 64-bit Python and reopening PowerShell)
Remove-Item -Recurse -Force .venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r .\requirements.txt
```

Option B — Use Conda (easiest for binary packages):

```powershell
# Example using conda (recommended on Windows)
conda create -n solaropt python=3.11 -y
conda activate solaropt
conda install -c conda-forge numpy=1.26 scikit-learn=1.3 -y
pip install Flask==3.0.0 flask-cors==4.0.0 python-dotenv==1.0.0
python .\backend\app.py
```

- After installing the ML deps successfully, the real `EfficiencyPredictor` will be used automatically on app startup.

Running without the fallback (optional)

If you want to ensure the real predictor will always be used, remove or revert the fallback logic in `backend/app.py`. You should only do this after you have the ML packages installed and verified.

Notes & troubleshooting

- PowerShell Execution Policy: If activating the venv fails with an execution policy error, you can allow scripts for the current session:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```

- If you see errors while pip installing `numpy` or `scikit-learn`, try Option B (Conda) or install Microsoft Build Tools / an appropriate C compiler (not recommended unless you know what you need).

- Dev vs Production: The included Flask run is for development only. For production, run behind a WSGI server (Gunicorn, Waitress, or a proper containerized deployment).

Contact / next steps

- If you'd like, I can attempt to create a conda env and install the full ML stack for you here, or revert the fallback after you confirm you have NumPy and scikit-learn installed.
- I can also add a short `backend/.env.example` if you want configurable options (port, debug flag, DB path).
