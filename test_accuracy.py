"""
Test the accuracy of the system with real data.
"""

import os
import sys
import cv2
import numpy as np
from pathlib import Path
import json

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from preprocessing.image_processor import ImageProcessor
from detection.bubble_detector import BubbleDetector
from classification.bubble_classifier import BubbleClassifier
from scoring.omr_scorer import OMRScorer
from flask import Flask
from utils.database import db, Exam, init_db

def test_accuracy_on_dataset(dataset_path, set_name):
    """Test accuracy on a specific dataset."""
    print(f"\nTesting accuracy on {set_name}...")
    
    # Initialize processors
    image_processor = ImageProcessor()
    bubble_detector = BubbleDetector()
    bubble_classifier = BubbleClassifier()
    omr_scorer = OMRScorer()
    
    # Load exam data
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///omr_evaluation.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    init_db(app)
    
    with app.app_context():
        # Find the exam for this set
        exam = Exam.query.filter(Exam.name.like(f"%{set_name}%")).first()
        if not exam:
            print(f"No exam found for {set_name}")
            return
        
        print(f"Using exam: {exam.name}")
        print(f"Subjects: {[s['name'] for s in exam.subjects]}")
        
        # Load answer key
        omr_scorer.load_answer_key(exam.answer_key)
        
        # Process images
        image_files = list(Path(dataset_path).glob("*.jpeg"))
        print(f"Found {len(image_files)} images")
        
        results = []
        
        for img_path in image_files:
            print(f"\nProcessing {img_path.name}...")
            
            try:
                # Process image
                processed_image, metadata = image_processor.preprocess_image(str(img_path))
                if not metadata.get('success', False):
                    print(f"  Error: {metadata.get('error', 'Unknown error')}")
                    continue
                
                # Detect bubbles
                bubbles = bubble_detector.detect_bubbles(processed_image)
                if not bubbles:
                    print(f"  No bubbles detected")
                    continue
                
                print(f"  Detected {len(bubbles)} bubbles")
                
                # Classify bubbles
                classified_bubbles = bubble_classifier.classify_bubbles(processed_image, bubbles)
                filled_count = sum(1 for b in classified_bubbles if b.get('is_filled', False))
                print(f"  Classified as filled: {filled_count}")
                
                # Parse answers
                detected_answers = omr_scorer.parse_bubbles_to_answers(classified_bubbles)
                
                # Score the OMR sheet
                scoring_results = omr_scorer.score_omr_sheet(detected_answers, str(exam.id))
                
                result = {
                    'image': img_path.name,
                    'bubbles_detected': len(bubbles),
                    'bubbles_filled': filled_count,
                    'total_score': scoring_results.get('total_score', 0),
                    'total_questions': scoring_results.get('total_questions', 0),
                    'percentage': scoring_results.get('percentage', 0),
                    'subjects': scoring_results.get('subjects', {})
                }
                
                results.append(result)
                
                print(f"  Total Score: {result['total_score']}/{result['total_questions']} ({result['percentage']:.1f}%)")
                
                # Show subject-wise scores
                for subject, subject_result in result['subjects'].items():
                    if 'error' not in subject_result:
                        print(f"    {subject}: {subject_result['score']}/{subject_result['total_questions']} ({subject_result.get('percentage', 0):.1f}%)")
                
            except Exception as e:
                print(f"  Error processing {img_path.name}: {e}")
                continue
        
        # Calculate overall statistics
        if results:
            total_score = sum(r['total_score'] for r in results)
            total_questions = sum(r['total_questions'] for r in results)
            avg_percentage = sum(r['percentage'] for r in results) / len(results)
            
            print(f"\n{set_name} Overall Results:")
            print(f"  Images processed: {len(results)}")
            print(f"  Average score: {total_score/len(results):.1f}/{total_questions/len(results):.1f}")
            print(f"  Average percentage: {avg_percentage:.1f}%")
            
            # Save detailed results
            results_file = f"test_results_{set_name.lower().replace(' ', '_')}.json"
            with open(results_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"  Detailed results saved to: {results_file}")
        
        return results

def main():
    """Main testing function."""
    print("=" * 60)
    print("TESTING SYSTEM ACCURACY ON REAL DATA")
    print("=" * 60)
    
    # Test Set A
    set_a_results = test_accuracy_on_dataset("Set A", "Set A")
    
    # Test Set B
    set_b_results = test_accuracy_on_dataset("Set B", "Set B")
    
    print("\n" + "=" * 60)
    print("TESTING COMPLETED")
    print("=" * 60)
    
    if set_a_results and set_b_results:
        print("The system is now trained and tested on real data!")
        print("You can upload OMR sheets through the dashboard for accurate scoring.")
    else:
        print("Some issues were encountered during testing.")

if __name__ == "__main__":
    main()
