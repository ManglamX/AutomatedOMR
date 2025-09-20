"""
Bubble detection module for OMR sheets.
Uses contour filtering and Hough transforms to detect bubbles.
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class BubbleDetector:
    """Bubble detection class for OMR sheets."""
    
    def __init__(self):
        self.min_bubble_area = 50  # Minimum area for bubbles
        self.max_bubble_area = 2000  # Maximum area for bubbles
        self.min_circularity = 0.3  # Minimum circularity for bubbles
        self.min_aspect_ratio = 0.5  # Minimum aspect ratio for bubbles
        
    def detect_bubbles(self, image: np.ndarray) -> List[Dict]:
        """
        Detect all bubbles in the OMR sheet.
        
        Args:
            image: Preprocessed binary image
            
        Returns:
            List of bubble dictionaries with coordinates and properties
        """
        try:
            # Find contours
            contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            bubbles = []
            for i, contour in enumerate(contours):
                bubble_info = self._analyze_contour(contour, i)
                if bubble_info:
                    bubbles.append(bubble_info)
            
            # Sort bubbles by position (top to bottom, left to right)
            bubbles = self._sort_bubbles(bubbles)
            
            logger.info(f"Detected {len(bubbles)} bubbles")
            return bubbles
            
        except Exception as e:
            logger.error(f"Error detecting bubbles: {str(e)}")
            return []
    
    def _analyze_contour(self, contour: np.ndarray, index: int) -> Optional[Dict]:
        """Analyze a contour to determine if it's a bubble."""
        try:
            # Calculate area
            area = cv2.contourArea(contour)
            
            # Filter by area
            if area < self.min_bubble_area or area > self.max_bubble_area:
                return None
            
            # Calculate perimeter
            perimeter = cv2.arcLength(contour, True)
            
            # Calculate circularity
            if perimeter == 0:
                return None
            circularity = 4 * np.pi * area / (perimeter * perimeter)
            
            # Filter by circularity
            if circularity < self.min_circularity:
                return None
            
            # Get bounding rectangle
            x, y, w, h = cv2.boundingRect(contour)
            
            # Calculate aspect ratio
            aspect_ratio = min(w, h) / max(w, h)
            
            # Filter by aspect ratio
            if aspect_ratio < self.min_aspect_ratio:
                return None
            
            # Calculate center
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
            else:
                cx = x + w // 2
                cy = y + h // 2
            
            return {
                'index': index,
                'contour': contour,
                'center': (cx, cy),
                'bbox': (x, y, w, h),
                'area': area,
                'circularity': circularity,
                'aspect_ratio': aspect_ratio,
                'is_filled': False  # Will be determined by classification
            }
            
        except Exception as e:
            logger.error(f"Error analyzing contour {index}: {str(e)}")
            return None
    
    def _sort_bubbles(self, bubbles: List[Dict]) -> List[Dict]:
        """Sort bubbles by position (top to bottom, left to right)."""
        def sort_key(bubble):
            center = bubble['center']
            # Use a combination of y-coordinate (row) and x-coordinate (column)
            # Add some tolerance for y-coordinate to group by rows
            row_tolerance = 20
            row = center[1] // row_tolerance
            col = center[0]
            return (row, col)
        
        return sorted(bubbles, key=sort_key)
    
    def detect_bubbles_in_region(self, image: np.ndarray, region: Tuple[int, int, int, int]) -> List[Dict]:
        """
        Detect bubbles in a specific region of the image.
        
        Args:
            image: Binary image
            region: (x, y, width, height) of the region
            
        Returns:
            List of bubbles in the region
        """
        x, y, w, h = region
        roi = image[y:y+h, x:x+w]
        
        bubbles = self.detect_bubbles(roi)
        
        # Adjust coordinates to global image coordinates
        for bubble in bubbles:
            bubble['center'] = (bubble['center'][0] + x, bubble['center'][1] + y)
            bbox = bubble['bbox']
            bubble['bbox'] = (bbox[0] + x, bbox[1] + y, bbox[2], bbox[3])
        
        return bubbles
    
    def group_bubbles_by_questions(self, bubbles: List[Dict], questions_per_row: int = 4) -> List[List[Dict]]:
        """
        Group bubbles by questions (typically 4 options per question).
        
        Args:
            bubbles: List of detected bubbles
            questions_per_row: Number of questions per row
            
        Returns:
            List of question groups, each containing 4 bubbles
        """
        if not bubbles:
            return []
        
        # Group bubbles by rows first
        rows = {}
        for bubble in bubbles:
            y = bubble['center'][1]
            row_tolerance = 30
            row_key = y // row_tolerance
            
            if row_key not in rows:
                rows[row_key] = []
            rows[row_key].append(bubble)
        
        # Sort each row by x-coordinate
        for row_key in rows:
            rows[row_key].sort(key=lambda b: b['center'][0])
        
        # Group into questions
        questions = []
        for row_key in sorted(rows.keys()):
            row_bubbles = rows[row_key]
            
            # Group every 4 bubbles into a question
            for i in range(0, len(row_bubbles), questions_per_row):
                question_bubbles = row_bubbles[i:i+questions_per_row]
                if len(question_bubbles) == questions_per_row:
                    questions.append(question_bubbles)
        
        return questions
    
    def visualize_bubbles(self, image: np.ndarray, bubbles: List[Dict], 
                         show_filled: bool = True, show_unfilled: bool = True) -> np.ndarray:
        """
        Visualize detected bubbles on the image.
        
        Args:
            image: Original image
            bubbles: List of detected bubbles
            show_filled: Whether to show filled bubbles
            show_unfilled: Whether to show unfilled bubbles
            
        Returns:
            Image with bubble visualizations
        """
        vis_image = image.copy()
        
        for bubble in bubbles:
            center = bubble['center']
            bbox = bubble['bbox']
            is_filled = bubble.get('is_filled', False)
            
            # Choose color based on fill status
            if is_filled and show_filled:
                color = (0, 255, 0)  # Green for filled
            elif not is_filled and show_unfilled:
                color = (0, 0, 255)  # Red for unfilled
            else:
                continue
            
            # Draw circle at center
            cv2.circle(vis_image, center, 5, color, -1)
            
            # Draw bounding rectangle
            x, y, w, h = bbox
            cv2.rectangle(vis_image, (x, y), (x + w, y + h), color, 2)
            
            # Draw bubble index
            cv2.putText(vis_image, str(bubble['index']), 
                       (center[0] - 10, center[1] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        return vis_image
