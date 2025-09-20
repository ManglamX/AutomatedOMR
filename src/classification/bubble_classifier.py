"""
Bubble classification module for OMR sheets.
Uses machine learning to classify bubbles as filled or unfilled.
"""

import cv2
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class BubbleClassifier:
    """Machine learning classifier for bubble fill detection."""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or "data/models/bubble_classifier.pkl"
        self.model = None
        self.feature_names = [
            'area', 'perimeter', 'circularity', 'aspect_ratio',
            'mean_intensity', 'std_intensity', 'min_intensity', 'max_intensity',
            'filled_pixel_ratio', 'edge_density'
        ]
        
    def extract_features(self, image: np.ndarray, bubble: Dict) -> np.ndarray:
        """
        Extract features from a bubble region for classification.
        
        Args:
            image: Binary image
            bubble: Bubble dictionary with contour and bbox
            
        Returns:
            Feature vector
        """
        try:
            x, y, w, h = bubble['bbox']
            roi = image[y:y+h, x:x+w]
            
            if roi.size == 0:
                return np.zeros(len(self.feature_names))
            
            # Basic geometric features
            area = bubble['area']
            perimeter = cv2.arcLength(bubble['contour'], True)
            circularity = bubble['circularity']
            aspect_ratio = bubble['aspect_ratio']
            
            # Intensity features
            mean_intensity = np.mean(roi)
            std_intensity = np.std(roi)
            min_intensity = np.min(roi)
            max_intensity = np.max(roi)
            
            # Filled pixel ratio (assuming 0 = black/filled, 255 = white/unfilled)
            filled_pixels = np.sum(roi == 0)
            total_pixels = roi.size
            filled_pixel_ratio = filled_pixels / total_pixels if total_pixels > 0 else 0
            
            # Edge density
            edges = cv2.Canny(roi, 50, 150)
            edge_density = np.sum(edges > 0) / total_pixels if total_pixels > 0 else 0
            
            features = np.array([
                area, perimeter, circularity, aspect_ratio,
                mean_intensity, std_intensity, min_intensity, max_intensity,
                filled_pixel_ratio, edge_density
            ])
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            return np.zeros(len(self.feature_names))
    
    def create_training_data(self, images: List[np.ndarray], 
                           bubbles_list: List[List[Dict]], 
                           labels_list: List[List[bool]]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create training data from images and labeled bubbles.
        
        Args:
            images: List of binary images
            bubbles_list: List of bubble lists for each image
            labels_list: List of label lists (True for filled, False for unfilled)
            
        Returns:
            Tuple of (features, labels)
        """
        features = []
        labels = []
        
        for image, bubbles, labels_img in zip(images, bubbles_list, labels_list):
            for bubble, label in zip(bubbles, labels_img):
                feature_vector = self.extract_features(image, bubble)
                features.append(feature_vector)
                labels.append(label)
        
        return np.array(features), np.array(labels)
    
    def train_model(self, X: np.ndarray, y: np.ndarray, 
                   test_size: float = 0.2, random_state: int = 42) -> Dict:
        """
        Train the bubble classification model.
        
        Args:
            X: Feature matrix
            y: Label vector
            test_size: Proportion of data for testing
            random_state: Random seed
            
        Returns:
            Training metrics dictionary
        """
        try:
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=random_state, stratify=y
            )
            
            # Train model
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=random_state,
                class_weight='balanced'
            )
            
            self.model.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Get feature importance
            feature_importance = dict(zip(self.feature_names, self.model.feature_importances_))
            
            metrics = {
                'accuracy': accuracy,
                'classification_report': classification_report(y_test, y_pred, output_dict=True),
                'feature_importance': feature_importance,
                'n_samples': len(X),
                'n_train': len(X_train),
                'n_test': len(X_test)
            }
            
            # Save model
            self.save_model()
            
            logger.info(f"Model trained with accuracy: {accuracy:.4f}")
            return metrics
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            return {'error': str(e)}
    
    def predict_bubble_fill(self, image: np.ndarray, bubble: Dict) -> Tuple[bool, float]:
        """
        Predict if a bubble is filled.
        
        Args:
            image: Binary image
            bubble: Bubble dictionary
            
        Returns:
            Tuple of (is_filled, confidence)
        """
        # Try to load and use the trained model
        if self.model is None:
            self.load_model()
        
        if self.model is not None:
            try:
                features = self.extract_features(image, bubble)
                features = features.reshape(1, -1)
                
                # Get prediction and probability
                prediction = self.model.predict(features)[0]
                probabilities = self.model.predict_proba(features)[0]
                confidence = max(probabilities)
                
                return bool(prediction), confidence
                
            except Exception as e:
                logger.error(f"Error using ML model: {str(e)}")
                # Fallback to heuristic
                return self._heuristic_classification(image, bubble)
        else:
            # Fallback to heuristic classification
            return self._heuristic_classification(image, bubble)
    
    def _heuristic_classification(self, image: np.ndarray, bubble: Dict) -> Tuple[bool, float]:
        """
        Heuristic classification based on filled pixel ratio.
        
        Args:
            image: Binary image
            bubble: Bubble dictionary
            
        Returns:
            Tuple of (is_filled, confidence)
        """
        try:
            x, y, w, h = bubble['bbox']
            roi = image[y:y+h, x:x+w]
            
            if roi.size == 0:
                return False, 0.5
            
            # Calculate filled pixel ratio
            filled_pixels = np.sum(roi == 0)  # Assuming 0 = black/filled
            total_pixels = roi.size
            filled_ratio = filled_pixels / total_pixels
            
            # Also check for dark pixels (not just black)
            dark_pixels = np.sum(roi < 50)  # Pixels darker than 50
            dark_ratio = dark_pixels / total_pixels
            
            # Use the higher of the two ratios
            effective_ratio = max(filled_ratio, dark_ratio)
            
            # Threshold for classification (more conservative)
            threshold = 0.4
            is_filled = effective_ratio > threshold
            
            # Calculate confidence based on distance from threshold
            confidence = abs(filled_ratio - threshold) / threshold + 0.5
            confidence = min(confidence, 1.0)
            
            return is_filled, confidence
            
        except Exception as e:
            logger.error(f"Error in heuristic classification: {str(e)}")
            return False, 0.5
    
    def classify_bubbles(self, image: np.ndarray, bubbles: List[Dict]) -> List[Dict]:
        """
        Classify all bubbles in a list.
        
        Args:
            image: Binary image
            bubbles: List of bubble dictionaries
            
        Returns:
            List of bubbles with classification results
        """
        classified_bubbles = []
        
        for bubble in bubbles:
            is_filled, confidence = self.predict_bubble_fill(image, bubble)
            
            classified_bubble = bubble.copy()
            classified_bubble['is_filled'] = is_filled
            classified_bubble['confidence'] = confidence
            
            classified_bubbles.append(classified_bubble)
        
        return classified_bubbles
    
    def save_model(self) -> bool:
        """Save the trained model to file."""
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            joblib.dump(self.model, self.model_path)
            logger.info(f"Model saved to {self.model_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            return False
    
    def load_model(self) -> bool:
        """Load the trained model from file."""
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                logger.info(f"Model loaded from {self.model_path}")
                return True
            else:
                logger.warning(f"Model file not found: {self.model_path}")
                return False
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
    
    def evaluate_model(self, X: np.ndarray, y: np.ndarray) -> Dict:
        """
        Evaluate the model on test data.
        
        Args:
            X: Feature matrix
            y: Label vector
            
        Returns:
            Evaluation metrics
        """
        if self.model is None:
            return {'error': 'No model loaded'}
        
        try:
            y_pred = self.model.predict(X)
            accuracy = accuracy_score(y, y_pred)
            
            return {
                'accuracy': accuracy,
                'classification_report': classification_report(y, y_pred, output_dict=True)
            }
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")
            return {'error': str(e)}
