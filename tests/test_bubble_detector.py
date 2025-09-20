"""
Tests for bubble detection module.
"""

import pytest
import numpy as np
import cv2
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from detection.bubble_detector import BubbleDetector

class TestBubbleDetector:
    """Test cases for BubbleDetector class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.detector = BubbleDetector()
        self.test_image = self.create_test_image()
    
    def create_test_image(self):
        """Create a test image with bubbles."""
        # Create binary image
        image = np.ones((400, 300), dtype=np.uint8) * 255
        
        # Add circles to simulate bubbles
        for i in range(5):
            for j in range(4):
                center = (80 + j * 40, 100 + i * 40)
                cv2.circle(image, center, 8, 0, -1)  # Filled circles
        
        return image
    
    def test_detect_bubbles(self):
        """Test bubble detection functionality."""
        bubbles = self.detector.detect_bubbles(self.test_image)
        
        assert isinstance(bubbles, list)
        assert len(bubbles) > 0
        
        # Check bubble properties
        for bubble in bubbles:
            assert 'index' in bubble
            assert 'center' in bubble
            assert 'bbox' in bubble
            assert 'area' in bubble
            assert 'circularity' in bubble
            assert 'aspect_ratio' in bubble
            assert 'is_filled' in bubble
    
    def test_analyze_contour_valid(self):
        """Test contour analysis with valid contour."""
        # Create a circular contour
        center = (100, 100)
        radius = 10
        contour = cv2.circle(np.zeros((200, 200), dtype=np.uint8), center, radius, 255, -1)
        contours, _ = cv2.findContours(contour, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            result = self.detector._analyze_contour(contours[0], 0)
            assert result is not None
            assert result['area'] > 0
            assert result['circularity'] > 0
            assert result['aspect_ratio'] > 0
    
    def test_analyze_contour_invalid(self):
        """Test contour analysis with invalid contour."""
        # Create a very small contour
        contour = np.array([[[1, 1]], [[1, 2]], [[2, 2]], [[2, 1]]], dtype=np.int32)
        result = self.detector._analyze_contour(contour, 0)
        assert result is None
    
    def test_sort_bubbles(self):
        """Test bubble sorting functionality."""
        bubbles = [
            {'center': (100, 200), 'index': 0},
            {'center': (50, 100), 'index': 1},
            {'center': (150, 100), 'index': 2},
            {'center': (200, 200), 'index': 3}
        ]
        
        sorted_bubbles = self.detector._sort_bubbles(bubbles)
        
        assert len(sorted_bubbles) == len(bubbles)
        # Check that bubbles are sorted by position
        for i in range(len(sorted_bubbles) - 1):
            current = sorted_bubbles[i]['center']
            next_bubble = sorted_bubbles[i + 1]['center']
            # Should be sorted by row first, then column
            assert (current[1] < next_bubble[1]) or \
                   (current[1] == next_bubble[1] and current[0] <= next_bubble[0])
    
    def test_detect_bubbles_in_region(self):
        """Test bubble detection in specific region."""
        region = (50, 50, 100, 100)
        bubbles = self.detector.detect_bubbles_in_region(self.test_image, region)
        
        assert isinstance(bubbles, list)
        
        # Check that all bubbles are within the region
        for bubble in bubbles:
            center = bubble['center']
            x, y, w, h = region
            assert x <= center[0] <= x + w
            assert y <= center[1] <= y + h
    
    def test_group_bubbles_by_questions(self):
        """Test grouping bubbles by questions."""
        # Create test bubbles
        bubbles = []
        for i in range(20):  # 5 questions * 4 options
            bubble = {
                'center': (50 + (i % 4) * 40, 100 + (i // 4) * 40),
                'index': i,
                'is_filled': i % 4 == 0  # First option of each question is filled
            }
            bubbles.append(bubble)
        
        questions = self.detector.group_bubbles_by_questions(bubbles, 4)
        
        assert len(questions) == 5  # 5 questions
        for question in questions:
            assert len(question) == 4  # 4 options per question
    
    def test_visualize_bubbles(self):
        """Test bubble visualization."""
        bubbles = [
            {'center': (100, 100), 'bbox': (90, 90, 20, 20), 'index': 0, 'is_filled': True},
            {'center': (200, 200), 'bbox': (190, 190, 20, 20), 'index': 1, 'is_filled': False}
        ]
        
        vis_image = self.detector.visualize_bubbles(self.test_image, bubbles)
        
        assert vis_image is not None
        assert vis_image.shape == self.test_image.shape
        assert vis_image.dtype == self.test_image.dtype
