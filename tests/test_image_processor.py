"""
Tests for image preprocessing module.
"""

import pytest
import numpy as np
import cv2
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from preprocessing.image_processor import ImageProcessor

class TestImageProcessor:
    """Test cases for ImageProcessor class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = ImageProcessor()
        self.test_image = self.create_test_image()
    
    def create_test_image(self):
        """Create a test image for processing."""
        # Create a simple test image
        image = np.ones((400, 300, 3), dtype=np.uint8) * 255
        
        # Add some shapes to simulate OMR sheet
        cv2.rectangle(image, (50, 50), (250, 350), (0, 0, 0), 2)
        
        # Add some circles to simulate bubbles
        for i in range(5):
            for j in range(4):
                center = (80 + j * 40, 100 + i * 40)
                cv2.circle(image, center, 8, (0, 0, 0), 2)
        
        return image
    
    def test_resize_image(self):
        """Test image resizing functionality."""
        resized = self.processor._resize_image(self.test_image)
        
        # Check that image was resized appropriately
        assert resized is not None
        assert resized.shape[0] <= self.processor.target_height
        assert resized.shape[1] <= self.processor.target_width
    
    def test_enhance_contrast(self):
        """Test contrast enhancement."""
        gray = cv2.cvtColor(self.test_image, cv2.COLOR_BGR2GRAY)
        enhanced = self.processor.enhance_contrast(gray)
        
        assert enhanced is not None
        assert enhanced.shape == gray.shape
        assert enhanced.dtype == gray.dtype
    
    def test_remove_noise(self):
        """Test noise removal."""
        gray = cv2.cvtColor(self.test_image, cv2.COLOR_BGR2GRAY)
        cleaned = self.processor.remove_noise(gray)
        
        assert cleaned is not None
        assert cleaned.shape == gray.shape
    
    def test_preprocess_image_success(self):
        """Test successful image preprocessing."""
        # Save test image temporarily
        test_path = "test_image.jpg"
        cv2.imwrite(test_path, self.test_image)
        
        try:
            processed, metadata = self.processor.preprocess_image(test_path)
            
            assert processed is not None
            assert metadata['success'] is True
            assert 'original_shape' in metadata
            assert 'final_shape' in metadata
            assert 'processing_steps' in metadata
            
        finally:
            # Clean up
            if os.path.exists(test_path):
                os.remove(test_path)
    
    def test_preprocess_image_invalid_path(self):
        """Test preprocessing with invalid image path."""
        processed, metadata = self.processor.preprocess_image("nonexistent.jpg")
        
        assert processed is None
        assert metadata['success'] is False
        assert 'error' in metadata
    
    def test_save_processed_image(self):
        """Test saving processed image."""
        output_path = "test_processed.jpg"
        
        try:
            success = self.processor.save_processed_image(self.test_image, output_path)
            assert success is True
            assert os.path.exists(output_path)
            
        finally:
            if os.path.exists(output_path):
                os.remove(output_path)
    
    def test_save_processed_image_invalid_path(self):
        """Test saving to invalid path."""
        invalid_path = "/invalid/path/test.jpg"
        success = self.processor.save_processed_image(self.test_image, invalid_path)
        assert success is False
