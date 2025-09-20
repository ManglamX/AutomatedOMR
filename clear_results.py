"""
Clear previous OMR sheet results from the database.
"""

import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from flask import Flask
from utils.database import db, Exam, OMRSheet, ProcessingLog, init_db

def clear_previous_results():
    """Clear all previous OMR sheet results."""
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.abspath("omr_evaluation.db")}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    init_db(app)
    
    with app.app_context():
        # Count existing records
        omr_count = OMRSheet.query.count()
        log_count = ProcessingLog.query.count()
        exam_count = Exam.query.count()
        
        print(f"Current database state:")
        print(f"  Exams: {exam_count}")
        print(f"  OMR Sheets: {omr_count}")
        print(f"  Processing Logs: {log_count}")
        
        if omr_count == 0 and log_count == 0:
            print("No previous results to clear!")
            return
        
        # Ask for confirmation
        print(f"\nThis will delete:")
        print(f"  - {omr_count} OMR sheet results")
        print(f"  - {log_count} processing logs")
        print(f"  - Keep {exam_count} exam definitions")
        
        confirm = input("\nAre you sure you want to clear all results? (y/N): ").strip().lower()
        
        if confirm in ['y', 'yes']:
            # Delete OMR sheets
            OMRSheet.query.delete()
            print("✅ Deleted all OMR sheet results")
            
            # Delete processing logs
            ProcessingLog.query.delete()
            print("✅ Deleted all processing logs")
            
            # Commit changes
            db.session.commit()
            print("✅ Database cleared successfully!")
            
            # Verify
            new_omr_count = OMRSheet.query.count()
            new_log_count = ProcessingLog.query.count()
            print(f"\nNew database state:")
            print(f"  Exams: {Exam.query.count()}")
            print(f"  OMR Sheets: {new_omr_count}")
            print(f"  Processing Logs: {new_log_count}")
            
        else:
            print("❌ Operation cancelled")

if __name__ == "__main__":
    clear_previous_results()
