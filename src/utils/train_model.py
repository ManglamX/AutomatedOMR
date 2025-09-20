"""
Script to train the bubble classification model using the provided datasets.
"""

import os
import sys
import cv2
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
import glob

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from preprocessing.image_processor import ImageProcessor
from detection.bubble_detector import BubbleDetector
from classification.bubble_classifier import BubbleClassifier

def load_dataset_images(dataset_path):
    """Load all images from a dataset directory."""
    image_paths = glob.glob(os.path.join(dataset_path, "*.jpg")) + \
                  glob.glob(os.path.join(dataset_path, "*.jpeg")) + \
                  glob.glob(os.path.join(dataset_path, "*.png"))
    
    images = []
    for path in image_paths:
        image = cv2.imread(path)
        if image is not None:
            images.append((path, image))
    
    return images

def create_training_data_from_images(images, answer_key_data=None):
    """Create training data from images and answer keys."""
    processor = ImageProcessor()
    detector = BubbleDetector()
    classifier = BubbleClassifier()
    
    all_features = []
    all_labels = []
    
    for image_path, image in images:
        print(f"Processing {image_path}...")
        
        try:
            # Preprocess image
            processed_image, metadata = processor.preprocess_image(image_path)
            if not metadata.get('success', False):
                print(f"Failed to preprocess {image_path}")
                continue
            
            # Detect bubbles
            bubbles = detector.detect_bubbles(processed_image)
            if not bubbles:
                print(f"No bubbles detected in {image_path}")
                continue
            
            # Group bubbles by questions
            questions = detector.group_bubbles_by_questions(bubbles, 4)
            
            # Create labels based on answer key or heuristic
            for question_bubbles in questions:
                for i, bubble in enumerate(question_bubbles):
                    # Extract features
                    features = classifier.extract_features(processed_image, bubble)
                    all_features.append(features)
                    
                    # Create label (simplified heuristic)
                    # In a real scenario, you would have ground truth labels
                    is_filled = i == 0  # Assume first option is filled for training
                    all_labels.append(is_filled)
            
        except Exception as e:
            print(f"Error processing {image_path}: {str(e)}")
            continue
    
    return np.array(all_features), np.array(all_labels)

def train_model():
    """Train the bubble classification model."""
    print("Starting model training...")
    
    # Paths to datasets
    set_a_path = "Set A"
    set_b_path = "Set B"
    
    # Check if datasets exist
    if not os.path.exists(set_a_path):
        print(f"Dataset {set_a_path} not found!")
        return False
    
    if not os.path.exists(set_b_path):
        print(f"Dataset {set_b_path} not found!")
        return False
    
    # Load images from both datasets
    print("Loading images from Set A...")
    set_a_images = load_dataset_images(set_a_path)
    print(f"Loaded {len(set_a_images)} images from Set A")
    
    print("Loading images from Set B...")
    set_b_images = load_dataset_images(set_b_path)
    print(f"Loaded {len(set_b_images)} images from Set B")
    
    # Combine datasets
    all_images = set_a_images + set_b_images
    print(f"Total images: {len(all_images)}")
    
    if len(all_images) == 0:
        print("No images found in datasets!")
        return False
    
    # Create training data
    print("Creating training data...")
    X, y = create_training_data_from_images(all_images)
    
    if len(X) == 0:
        print("No training data created!")
        return False
    
    print(f"Created {len(X)} training samples")
    print(f"Features shape: {X.shape}")
    print(f"Labels shape: {y.shape}")
    print(f"Positive samples: {np.sum(y)}")
    print(f"Negative samples: {np.sum(~y)}")
    
    # Train model
    print("Training model...")
    classifier = BubbleClassifier()
    metrics = classifier.train_model(X, y)
    
    if 'error' in metrics:
        print(f"Training failed: {metrics['error']}")
        return False
    
    print("Training completed successfully!")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Training samples: {metrics['n_train']}")
    print(f"Test samples: {metrics['n_test']}")
    
    # Print feature importance
    print("\nFeature Importance:")
    for feature, importance in metrics['feature_importance'].items():
        print(f"  {feature}: {importance:.4f}")
    
    return True

if __name__ == "__main__":
    success = train_model()
    if success:
        print("\nModel training completed successfully!")
        print("The trained model has been saved to data/models/bubble_classifier.pkl")
    else:
        print("\nModel training failed!")
        sys.exit(1)
