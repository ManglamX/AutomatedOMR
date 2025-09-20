"""
Flask API for the OMR Evaluation System.
Provides REST endpoints for image upload, processing, and results.
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
import time
import logging
from datetime import datetime
import json
# Environment variables are set in run_api.py

# Import our modules
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from utils.database import db, init_db, Exam, OMRSheet, ProcessingLog
from preprocessing.image_processor import ImageProcessor
from detection.bubble_detector import BubbleDetector
from classification.bubble_classifier import BubbleClassifier
from scoring.omr_scorer import OMRScorer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Create and configure Flask application."""
    app = Flask(__name__)
    
    # Configuration
    database_url = os.getenv('DATABASE_URL', 'sqlite:///omr_evaluation.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', './uploads')
    app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
        
        # Check if we have real exam data
        exam_count = Exam.query.count()
        print(f"Found {exam_count} exams in database")
        if exam_count == 0:
            print("No exams found! Please run load_real_data.py to load the real exam data.")
    
    # Initialize processors
    image_processor = ImageProcessor()
    bubble_detector = BubbleDetector()
    bubble_classifier = BubbleClassifier()
    omr_scorer = OMRScorer()
    
    # Create upload directory
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'processed'), exist_ok=True)
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint."""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0'
        })
    
    @app.route('/api/exams', methods=['GET'])
    def get_exams():
        """Get all exams."""
        try:
            exams = Exam.query.all()
            return jsonify([{
                'id': exam.id,
                'name': exam.name,
                'date': exam.date.isoformat(),
                'total_questions': exam.total_questions,
                'subjects': exam.subjects,
                'created_at': exam.created_at.isoformat()
            } for exam in exams])
        except Exception as e:
            logger.error(f"Error getting exams: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/exams/<int:exam_id>', methods=['GET'])
    def get_exam(exam_id):
        """Get specific exam details."""
        try:
            exam = Exam.query.get_or_404(exam_id)
            return jsonify({
                'id': exam.id,
                'name': exam.name,
                'date': exam.date.isoformat(),
                'total_questions': exam.total_questions,
                'subjects': exam.subjects,
                'created_at': exam.created_at.isoformat()
            })
        except Exception as e:
            logger.error(f"Error getting exam {exam_id}: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/upload', methods=['POST'])
    def upload_omr_sheet():
        """Upload and process OMR sheet."""
        try:
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            # Get form data
            exam_id = request.form.get('exam_id', type=int)
            student_id = request.form.get('student_id', '')
            student_name = request.form.get('student_name', '')
            
            if not exam_id:
                return jsonify({'error': 'Exam ID required'}), 400
            
            # Validate file type
            allowed_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
            file_extension = os.path.splitext(file.filename)[1].lower()
            
            if file_extension not in allowed_extensions:
                return jsonify({'error': f'Invalid file type. Allowed: {", ".join(allowed_extensions)}'}), 400
            
            # Validate file size (max 10MB)
            file.seek(0, 2)  # Seek to end
            file_size = file.tell()
            file.seek(0)  # Reset to beginning
            
            if file_size > 10 * 1024 * 1024:  # 10MB
                return jsonify({'error': 'File too large. Maximum size: 10MB'}), 400
            
            # Generate unique filename
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            # Save uploaded file
            file.save(file_path)
            
            # Create OMR sheet record
            omr_sheet = OMRSheet(
                exam_id=exam_id,
                student_id=student_id,
                student_name=student_name,
                image_path=file_path,
                status='uploaded'
            )
            db.session.add(omr_sheet)
            db.session.commit()
            
            # Process the image asynchronously (in a real app, use Celery or similar)
            process_omr_sheet(omr_sheet.id, file_path, exam_id)
            
            return jsonify({
                'message': 'OMR sheet uploaded successfully',
                'omr_sheet_id': omr_sheet.id,
                'status': 'processing'
            })
            
        except Exception as e:
            logger.error(f"Error uploading OMR sheet: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    def process_omr_sheet(omr_sheet_id, image_path, exam_id):
        """Process OMR sheet (image processing, detection, classification, scoring)."""
        try:
            omr_sheet = OMRSheet.query.get(omr_sheet_id)
            if not omr_sheet:
                return
            
            # Update status
            omr_sheet.status = 'processing'
            db.session.commit()
            
            start_time = time.time()
            
            # Step 1: Preprocess image
            processed_image, metadata = image_processor.preprocess_image(image_path)
            if not metadata.get('success', False):
                raise Exception(f"Image preprocessing failed: {metadata.get('error', 'Unknown error')}")
            
            # Save processed image
            processed_filename = f"processed_{uuid.uuid4()}.jpg"
            processed_path = os.path.join(app.config['UPLOAD_FOLDER'], 'processed', processed_filename)
            image_processor.save_processed_image(processed_image, processed_path)
            
            omr_sheet.processed_image_path = processed_path
            db.session.commit()
            
            # Step 2: Detect bubbles
            bubbles = bubble_detector.detect_bubbles(processed_image)
            if not bubbles:
                raise Exception("No bubbles detected in the image")
            
            # Step 3: Classify bubbles
            classified_bubbles = bubble_classifier.classify_bubbles(processed_image, bubbles)
            
            # Step 4: Load answer key first
            exam = Exam.query.get(exam_id)
            if exam and exam.answer_key:
                omr_scorer.load_answer_key(exam.answer_key)
            else:
                raise Exception('No answer key found for this exam')
            
            # Step 5: Parse answers
            # Use the actual subject structure from the exam
            subjects_data = exam.subjects if isinstance(exam.subjects, list) else json.loads(exam.subjects)
            detected_answers = omr_scorer.parse_bubbles_to_answers_with_subjects(classified_bubbles, subjects_data)
            
            # Step 6: Score the OMR sheet
            scoring_results = omr_scorer.score_omr_sheet(detected_answers, str(exam_id))
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Update OMR sheet with results
            omr_sheet.status = 'completed'
            omr_sheet.detected_answers = detected_answers
            omr_sheet.scores = scoring_results.get('subjects', {})
            omr_sheet.total_score = scoring_results.get('total_score', 0)
            omr_sheet.processing_time = processing_time
            omr_sheet.processed_at = datetime.utcnow()
            
            # Calculate confidence score
            confidence_scores = scoring_results.get('confidence_scores', {})
            if confidence_scores:
                omr_sheet.confidence_score = sum(confidence_scores.values()) / len(confidence_scores)
            
            db.session.commit()
            
            # Log processing
            log_entry = ProcessingLog(
                omr_sheet_id=omr_sheet_id,
                action='processing_completed',
                details={
                    'processing_time': processing_time,
                    'bubbles_detected': len(bubbles),
                    'confidence_score': omr_sheet.confidence_score,
                    'total_score': omr_sheet.total_score
                }
            )
            db.session.add(log_entry)
            db.session.commit()
            
            logger.info(f"OMR sheet {omr_sheet_id} processed successfully in {processing_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Error processing OMR sheet {omr_sheet_id}: {str(e)}")
            
            # Update status to error
            omr_sheet = OMRSheet.query.get(omr_sheet_id)
            if omr_sheet:
                omr_sheet.status = 'error'
                omr_sheet.error_message = str(e)
                db.session.commit()
            
            # Log error
            log_entry = ProcessingLog(
                omr_sheet_id=omr_sheet_id,
                action='processing_error',
                details={'error': str(e)}
            )
            db.session.add(log_entry)
            db.session.commit()
    
    @app.route('/api/omr-sheets/<int:omr_sheet_id>', methods=['GET'])
    def get_omr_sheet(omr_sheet_id):
        """Get OMR sheet results."""
        try:
            omr_sheet = OMRSheet.query.get_or_404(omr_sheet_id)
            
            return jsonify({
                'id': omr_sheet.id,
                'exam_id': omr_sheet.exam_id,
                'student_id': omr_sheet.student_id,
                'student_name': omr_sheet.student_name,
                'status': omr_sheet.status,
                'detected_answers': omr_sheet.detected_answers,
                'scores': omr_sheet.scores,
                'total_score': omr_sheet.total_score,
                'confidence_score': omr_sheet.confidence_score,
                'processing_time': omr_sheet.processing_time,
                'error_message': omr_sheet.error_message,
                'created_at': omr_sheet.created_at.isoformat(),
                'processed_at': omr_sheet.processed_at.isoformat() if omr_sheet.processed_at else None
            })
        except Exception as e:
            logger.error(f"Error getting OMR sheet {omr_sheet_id}: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/omr-sheets', methods=['GET'])
    def get_omr_sheets():
        """Get all OMR sheets with optional filtering."""
        try:
            exam_id = request.args.get('exam_id', type=int)
            status = request.args.get('status')
            page = request.args.get('page', 1, type=int)
            per_page = request.args.get('per_page', 10, type=int)
            
            query = OMRSheet.query
            
            if exam_id:
                query = query.filter(OMRSheet.exam_id == exam_id)
            if status:
                query = query.filter(OMRSheet.status == status)
            
            omr_sheets = query.paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return jsonify({
                'omr_sheets': [{
                    'id': sheet.id,
                    'exam_id': sheet.exam_id,
                    'student_id': sheet.student_id,
                    'student_name': sheet.student_name,
                    'status': sheet.status,
                    'total_score': sheet.total_score,
                    'confidence_score': sheet.confidence_score,
                    'created_at': sheet.created_at.isoformat()
                } for sheet in omr_sheets.items],
                'total': omr_sheets.total,
                'pages': omr_sheets.pages,
                'current_page': page
            })
        except Exception as e:
            logger.error(f"Error getting OMR sheets: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/omr-sheets/<int:omr_sheet_id>/image', methods=['GET'])
    def get_omr_sheet_image(omr_sheet_id):
        """Get OMR sheet image."""
        try:
            omr_sheet = OMRSheet.query.get_or_404(omr_sheet_id)
            
            image_type = request.args.get('type', 'original')  # original or processed
            if image_type == 'processed' and omr_sheet.processed_image_path:
                image_path = omr_sheet.processed_image_path
            else:
                image_path = omr_sheet.image_path
            
            if not os.path.exists(image_path):
                return jsonify({'error': 'Image file not found'}), 404
            
            return send_file(image_path, mimetype='image/jpeg')
            
        except Exception as e:
            logger.error(f"Error getting OMR sheet image {omr_sheet_id}: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/exams/<int:exam_id>/statistics', methods=['GET'])
    def get_exam_statistics(exam_id):
        """Get statistics for an exam."""
        try:
            exam = Exam.query.get_or_404(exam_id)
            omr_sheets = OMRSheet.query.filter_by(exam_id=exam_id).all()
            
            if not omr_sheets:
                return jsonify({
                    'exam_id': exam_id,
                    'total_sheets': 0,
                    'processed_sheets': 0,
                    'average_score': 0,
                    'statistics': {}
                })
            
            # Calculate statistics
            total_sheets = len(omr_sheets)
            processed_sheets = len([s for s in omr_sheets if s.status == 'completed'])
            scores = [s.total_score for s in omr_sheets if s.total_score is not None]
            
            statistics = {
                'exam_id': exam_id,
                'total_sheets': total_sheets,
                'processed_sheets': processed_sheets,
                'pending_sheets': total_sheets - processed_sheets,
                'average_score': sum(scores) / len(scores) if scores else 0,
                'max_score': max(scores) if scores else 0,
                'min_score': min(scores) if scores else 0,
                'completion_rate': (processed_sheets / total_sheets * 100) if total_sheets > 0 else 0
            }
            
            return jsonify(statistics)
            
        except Exception as e:
            logger.error(f"Error getting exam statistics {exam_id}: {str(e)}")
            return jsonify({'error': str(e)}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)
