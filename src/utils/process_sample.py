"""
Script to process sample OMR sheets and demonstrate the system.
"""

import os
import sys
import cv2
import json
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from preprocessing.image_processor import ImageProcessor
from detection.bubble_detector import BubbleDetector
from classification.bubble_classifier import BubbleClassifier
from scoring.omr_scorer import OMRScorer

def process_sample_image(image_path, output_dir="output"):
    """Process a sample OMR image and save results."""
    print(f"Processing {image_path}...")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize processors
    processor = ImageProcessor()
    detector = BubbleDetector()
    classifier = BubbleClassifier()
    scorer = OMRScorer()
    
    # Load sample answer key
    sample_answer_key = {
        'Mathematics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
        'Physics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
        'Chemistry': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
        'Biology': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
        'English': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D']
    }
    
    try:
        # Step 1: Preprocess image
        print("1. Preprocessing image...")
        processed_image, metadata = processor.preprocess_image(image_path)
        
        if not metadata.get('success', False):
            print(f"Preprocessing failed: {metadata.get('error', 'Unknown error')}")
            return False
        
        # Save processed image
        processed_path = os.path.join(output_dir, "processed_" + os.path.basename(image_path))
        processor.save_processed_image(processed_image, processed_path)
        print(f"Processed image saved to: {processed_path}")
        
        # Step 2: Detect bubbles
        print("2. Detecting bubbles...")
        bubbles = detector.detect_bubbles(processed_image)
        print(f"Detected {len(bubbles)} bubbles")
        
        if not bubbles:
            print("No bubbles detected!")
            return False
        
        # Step 3: Classify bubbles
        print("3. Classifying bubbles...")
        classified_bubbles = classifier.classify_bubbles(processed_image, bubbles)
        
        filled_count = sum(1 for bubble in classified_bubbles if bubble.get('is_filled', False))
        print(f"Classified {filled_count} bubbles as filled")
        
        # Step 4: Parse answers
        print("4. Parsing answers...")
        scorer.load_answer_key(sample_answer_key)
        detected_answers = scorer.parse_bubbles_to_answers(classified_bubbles)
        
        print("Detected answers:")
        for subject, answers in detected_answers.items():
            print(f"  {subject}: {answers[:10]}...")  # Show first 10 answers
        
        # Step 5: Score the sheet
        print("5. Scoring OMR sheet...")
        scoring_results = scorer.score_omr_sheet(detected_answers)
        
        print(f"Total Score: {scoring_results['total_score']}/{scoring_results['total_questions']}")
        print(f"Percentage: {scoring_results.get('percentage', 0):.1f}%")
        print(f"Correct: {scoring_results['correct_answers']}")
        print(f"Incorrect: {scoring_results['incorrect_answers']}")
        print(f"Unanswered: {scoring_results['unanswered']}")
        
        # Step 6: Generate report
        print("6. Generating report...")
        report = scorer.generate_report(scoring_results)
        
        # Save results
        results = {
            'image_path': image_path,
            'processed_image_path': processed_path,
            'bubbles_detected': len(bubbles),
            'bubbles_filled': filled_count,
            'detected_answers': detected_answers,
            'scoring_results': scoring_results,
            'report': report,
            'processing_timestamp': datetime.now().isoformat()
        }
        
        results_path = os.path.join(output_dir, "results_" + os.path.splitext(os.path.basename(image_path))[0] + ".json")
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"Results saved to: {results_path}")
        
        # Step 7: Visualize results
        print("7. Creating visualization...")
        vis_image = detector.visualize_bubbles(processed_image, classified_bubbles)
        vis_path = os.path.join(output_dir, "visualization_" + os.path.basename(image_path))
        cv2.imwrite(vis_path, vis_image)
        print(f"Visualization saved to: {vis_path}")
        
        return True
        
    except Exception as e:
        print(f"Error processing {image_path}: {str(e)}")
        return False

def main():
    """Main function to process sample images."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Process sample OMR images')
    parser.add_argument('--image', '-i', help='Path to OMR image file')
    parser.add_argument('--dataset', '-d', help='Process all images in dataset directory')
    parser.add_argument('--output', '-o', default='output', help='Output directory')
    
    args = parser.parse_args()
    
    if args.image:
        # Process single image
        if os.path.exists(args.image):
            success = process_sample_image(args.image, args.output)
            if success:
                print("Processing completed successfully!")
            else:
                print("Processing failed!")
        else:
            print(f"Image file not found: {args.image}")
    
    elif args.dataset:
        # Process all images in dataset
        if os.path.exists(args.dataset):
            import glob
            image_files = glob.glob(os.path.join(args.dataset, "*.jpg")) + \
                         glob.glob(os.path.join(args.dataset, "*.jpeg")) + \
                         glob.glob(os.path.join(args.dataset, "*.png"))
            
            if not image_files:
                print(f"No image files found in {args.dataset}")
                return
            
            print(f"Found {len(image_files)} images to process")
            
            success_count = 0
            for image_file in image_files:
                print(f"\n{'='*50}")
                success = process_sample_image(image_file, args.output)
                if success:
                    success_count += 1
            
            print(f"\n{'='*50}")
            print(f"Processing completed: {success_count}/{len(image_files)} images processed successfully")
        else:
            print(f"Dataset directory not found: {args.dataset}")
    
    else:
        print("Please specify either --image or --dataset")
        parser.print_help()

if __name__ == "__main__":
    main()
