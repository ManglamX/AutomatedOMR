"""
Main entry point for the OMR Evaluation API.
"""

import os
import sys
from flask import Flask

# Set environment variables directly
os.environ['DATABASE_URL'] = f'sqlite:///{os.path.abspath("omr_evaluation.db")}'
os.environ['API_HOST'] = '0.0.0.0'
os.environ['API_PORT'] = '5000'
os.environ['API_DEBUG'] = 'True'

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from api.app import create_app

if __name__ == '__main__':
    app = create_app()
    
    # Get configuration from environment
    host = os.getenv('API_HOST', '0.0.0.0')
    port = int(os.getenv('API_PORT', 5000))
    debug = os.getenv('API_DEBUG', 'True').lower() == 'true'
    
    print(f"Starting OMR Evaluation API on {host}:{port}")
    print(f"Debug mode: {debug}")
    
    app.run(host=host, port=port, debug=debug)
