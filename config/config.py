"""
Configuration settings for the OMR Evaluation System.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration class."""
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///omr_evaluation.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # File uploads
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', './uploads')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # Image processing
    TARGET_IMAGE_WIDTH = int(os.getenv('TARGET_IMAGE_WIDTH', 800))
    TARGET_IMAGE_HEIGHT = int(os.getenv('TARGET_IMAGE_HEIGHT', 1000))
    MIN_BUBBLE_AREA = int(os.getenv('MIN_BUBBLE_AREA', 50))
    MAX_BUBBLE_AREA = int(os.getenv('MAX_BUBBLE_AREA', 2000))
    MIN_CIRCULARITY = float(os.getenv('MIN_CIRCULARITY', 0.7))
    
    # Machine Learning
    MODEL_PATH = os.getenv('MODEL_PATH', './data/models/bubble_classifier.pkl')
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', 0.5))
    
    # API
    API_HOST = os.getenv('API_HOST', '0.0.0.0')
    API_PORT = int(os.getenv('API_PORT', 5000))
    API_DEBUG = os.getenv('API_DEBUG', 'True').lower() == 'true'
    
    # Dashboard
    DASHBOARD_PORT = int(os.getenv('DASHBOARD_PORT', 8501))
    API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:5000/api')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', './logs/omr_system.log')
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Performance
    MAX_WORKERS = int(os.getenv('MAX_WORKERS', 4))
    PROCESSING_TIMEOUT = int(os.getenv('PROCESSING_TIMEOUT', 300))  # 5 minutes

class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    API_DEBUG = True

class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    API_DEBUG = False

class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
