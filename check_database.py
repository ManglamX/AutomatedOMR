"""
Check the current database state.
"""

import os
import sys
from flask import Flask

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from utils.database import db, Exam, init_db

def check_database():
    """Check what's in the database."""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///omr_evaluation.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    init_db(app)
    
    with app.app_context():
        exams = Exam.query.all()
        print(f"Found {len(exams)} exams in database:")
        
        for exam in exams:
            print(f"\nExam ID: {exam.id}")
            print(f"Name: {exam.name}")
            print(f"Date: {exam.date}")
            print(f"Total Questions: {exam.total_questions}")
            print(f"Subjects: {[s['name'] for s in exam.subjects]}")
            
            # Show first few answers for each subject
            for subject_name, answers in exam.answer_key.items():
                print(f"  {subject_name}: {answers[:5]}... (total: {len(answers)})")

if __name__ == "__main__":
    check_database()
