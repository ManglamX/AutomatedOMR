"""
Database configuration and models for the OMR Evaluation System.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

db = SQLAlchemy()

class Exam(db.Model):
    """Exam information model."""
    __tablename__ = 'exams'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    subjects = db.Column(db.JSON, nullable=False)  # List of subjects
    answer_key = db.Column(db.JSON, nullable=False)  # Answer key for each subject
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    omr_sheets = db.relationship('OMRSheet', backref='exam', lazy=True)

class OMRSheet(db.Model):
    """OMR sheet processing model."""
    __tablename__ = 'omr_sheets'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    student_id = db.Column(db.String(50), nullable=False)
    student_name = db.Column(db.String(200), nullable=True)
    image_path = db.Column(db.String(500), nullable=False)
    processed_image_path = db.Column(db.String(500), nullable=True)
    
    # Processing status
    status = db.Column(db.String(50), default='uploaded')  # uploaded, processing, completed, error
    confidence_score = db.Column(db.Float, nullable=True)
    
    # Results
    detected_answers = db.Column(db.JSON, nullable=True)  # Detected answers per subject
    scores = db.Column(db.JSON, nullable=True)  # Scores per subject
    total_score = db.Column(db.Float, nullable=True)
    
    # Metadata
    processing_time = db.Column(db.Float, nullable=True)  # Processing time in seconds
    error_message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)

class ProcessingLog(db.Model):
    """Processing logs for audit trail."""
    __tablename__ = 'processing_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    omr_sheet_id = db.Column(db.Integer, db.ForeignKey('omr_sheets.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.JSON, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

def init_db(app):
    """Initialize database with Flask app."""
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")

def get_db_connection_string():
    """Get database connection string from environment variables."""
    db_url = os.getenv('DATABASE_URL', 'sqlite:///omr_evaluation.db')
    return db_url
