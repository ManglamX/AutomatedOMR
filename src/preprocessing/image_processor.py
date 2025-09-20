"""
Image preprocessing module for OMR sheet processing.
Handles cropping, skew correction, binarization, and noise removal.
"""

import cv2
import numpy as np
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Image preprocessing class for OMR sheets."""
    
    def __init__(self):
        self.target_width = 800
        self.target_height = 1000
        
    def preprocess_image(self, image_path: str) -> Tuple[np.ndarray, dict]:
        """
        Complete preprocessing pipeline for OMR sheet.
        
        Args:
            image_path: Path to the input image
            
        Returns:
            Tuple of (processed_image, metadata)
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image from {image_path}")
            
            metadata = {
                'original_shape': image.shape,
                'processing_steps': []
            }
            
            # Step 1: Resize image
            image = self._resize_image(image)
            metadata['processing_steps'].append('resize')
            
            # Step 2: Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            metadata['processing_steps'].append('grayscale')
            
            # Step 3: Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            metadata['processing_steps'].append('blur')
            
            # Step 4: Apply Otsu thresholding (better for OMR sheets)
            _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            metadata['processing_steps'].append('threshold')
            
            # Step 5: Morphological operations to clean up
            kernel = np.ones((2, 2), np.uint8)
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel)
            metadata['processing_steps'].append('morphology')
            
            # Step 6: Detect and correct skew
            corrected = self._correct_skew(cleaned)
            metadata['processing_steps'].append('skew_correction')
            
            # Step 7: Skip aggressive cropping for now
            cropped = corrected
            metadata['processing_steps'].append('cropping_skipped')
            
            metadata['final_shape'] = cropped.shape
            metadata['success'] = True
            
            return cropped, metadata
            
        except Exception as e:
            logger.error(f"Error preprocessing image {image_path}: {str(e)}")
            metadata['success'] = False
            metadata['error'] = str(e)
            return None, metadata
    
    def _resize_image(self, image: np.ndarray) -> np.ndarray:
        """Resize image to target dimensions while maintaining aspect ratio."""
        h, w = image.shape[:2]
        
        # Calculate scaling factor
        scale = min(self.target_width / w, self.target_height / h)
        
        if scale < 1:
            new_w = int(w * scale)
            new_h = int(h * scale)
            image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        return image
    
    def _correct_skew(self, image: np.ndarray) -> np.ndarray:
        """Detect and correct skew in the image."""
        # Find contours
        contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return image
        
        # Find the largest contour (likely the OMR sheet)
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Approximate the contour to get corners
        epsilon = 0.02 * cv2.arcLength(largest_contour, True)
        approx = cv2.approxPolyDP(largest_contour, epsilon, True)
        
        if len(approx) >= 4:
            # Get the four corners
            corners = approx.reshape(-1, 2)
            
            # Calculate the angle of rotation
            # Find the top edge
            top_left = corners[np.argmin(corners[:, 0] + corners[:, 1])]
            top_right = corners[np.argmax(corners[:, 0] - corners[:, 1])]
            
            # Calculate angle
            angle = np.arctan2(top_right[1] - top_left[1], top_right[0] - top_left[0])
            angle_degrees = np.degrees(angle)
            
            # Rotate if angle is significant
            if abs(angle_degrees) > 1:
                h, w = image.shape
                center = (w // 2, h // 2)
                rotation_matrix = cv2.getRotationMatrix2D(center, -angle_degrees, 1.0)
                image = cv2.warpAffine(image, rotation_matrix, (w, h), 
                                     flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        
        return image
    
    def _crop_omr_sheet(self, image: np.ndarray) -> np.ndarray:
        """Crop the image to focus on the OMR sheet area."""
        # Find contours
        contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return image
        
        # Find the largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Get bounding rectangle
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        # Add some padding
        padding = 20
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = min(image.shape[1] - x, w + 2 * padding)
        h = min(image.shape[0] - y, h + 2 * padding)
        
        return image[y:y+h, x:x+w]
    
    def enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """Enhance contrast using CLAHE (Contrast Limited Adaptive Histogram Equalization)."""
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(image)
    
    def remove_noise(self, image: np.ndarray) -> np.ndarray:
        """Remove noise using median filtering."""
        return cv2.medianBlur(image, 3)
    
    def save_processed_image(self, image: np.ndarray, output_path: str) -> bool:
        """Save processed image to file."""
        try:
            success = cv2.imwrite(output_path, image)
            if success:
                logger.info(f"Processed image saved to {output_path}")
            else:
                logger.error(f"Failed to save processed image to {output_path}")
            return success
        except Exception as e:
            logger.error(f"Error saving processed image: {str(e)}")
            return False
