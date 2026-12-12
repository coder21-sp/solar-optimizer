# Simple script to call the Flask app's /api/health using Flask test client
# This runs in-process and does not require the server to be listening on a socket.

import os
import sys

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend import app as backend_module

app = backend_module.app

if __name__ == '__main__':
    with app.test_client() as client:
        resp = client.get('/api/health')
        print(resp.get_json())
