"""
Main entry point for the OMR Evaluation Dashboard.
"""

import os
import sys
import subprocess
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

if __name__ == '__main__':
    # Get configuration from environment
    port = int(os.getenv('DASHBOARD_PORT', 8501))
    api_url = os.getenv('API_BASE_URL', 'http://localhost:5000/api')
    
    print(f"Starting OMR Evaluation Dashboard on port {port}")
    print(f"API URL: {api_url}")
    
    # Set environment variable for the dashboard
    os.environ['API_BASE_URL'] = api_url
    
    # Run Streamlit dashboard
    subprocess.run([
        'streamlit', 'run', 
        'src/dashboard/dashboard.py',
        '--server.port', str(port),
        '--server.address', '0.0.0.0'
    ])
