"""
Database initialization script for the OMR Evaluation System.
"""

import os
import sys
from datetime import datetime, date
import json

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from flask import Flask
from database import db, Exam, OMRSheet, ProcessingLog, init_db

def create_app():
    """Create Flask app for database initialization."""
    app = Flask(__name__)
    
    # Database configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///omr_evaluation.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    return app

def create_sample_data():
    """Create sample exam data for testing."""
    app = create_app()
    init_db(app)
    
    with app.app_context():
        # Create sample exam
        sample_exam = Exam(
            name="Sample OMR Exam - Set A",
            date=date.today(),
            total_questions=100,  # 5 subjects × 20 questions each
            subjects=[
                {"name": "Mathematics", "questions": 20, "start_q": 1, "end_q": 20},
                {"name": "Physics", "questions": 20, "start_q": 21, "end_q": 40},
                {"name": "Chemistry", "questions": 20, "start_q": 41, "end_q": 60},
                {"name": "Biology", "questions": 20, "start_q": 61, "end_q": 80},
                {"name": "English", "questions": 20, "start_q": 81, "end_q": 100}
            ],
            answer_key={
                "Mathematics": ["A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D"],
                "Physics": ["A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D"],
                "Chemistry": ["A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D"],
                "Biology": ["A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D"],
                "English": ["A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D", "A", "B", "C", "D"]
            }
        )
        
        db.session.add(sample_exam)
        db.session.commit()
        
        print("Sample exam data created successfully!")
        print(f"Exam ID: {sample_exam.id}")
        print(f"Exam Name: {sample_exam.name}")

if __name__ == "__main__":
    create_sample_data()
