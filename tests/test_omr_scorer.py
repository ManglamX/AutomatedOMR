"""
Tests for OMR scoring module.
"""

import pytest
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from scoring.omr_scorer import OMRScorer

class TestOMRScorer:
    """Test cases for OMRScorer class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.scorer = OMRScorer()
        self.sample_answer_key = {
            'Mathematics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Physics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Chemistry': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Biology': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'English': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D']
        }
    
    def test_load_answer_key(self):
        """Test loading answer key from data."""
        success = self.scorer.load_answer_key(self.sample_answer_key)
        
        assert success is True
        assert self.scorer.answer_keys == self.sample_answer_key
        assert self.scorer.subjects == list(self.sample_answer_key.keys())
    
    def test_load_answer_key_invalid(self):
        """Test loading invalid answer key."""
        invalid_key = "not a dictionary"
        success = self.scorer.load_answer_key(invalid_key)
        
        assert success is False
    
    def test_score_omr_sheet_perfect_score(self):
        """Test scoring with perfect answers."""
        self.scorer.load_answer_key(self.sample_answer_key)
        
        detected_answers = {
            'Mathematics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Physics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Chemistry': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Biology': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'English': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D']
        }
        
        results = self.scorer.score_omr_sheet(detected_answers)
        
        assert results['total_score'] == 100  # 5 subjects * 20 questions
        assert results['correct_answers'] == 100
        assert results['incorrect_answers'] == 0
        assert results['unanswered'] == 0
        assert results['percentage'] == 100.0
    
    def test_score_omr_sheet_partial_score(self):
        """Test scoring with partial answers."""
        self.scorer.load_answer_key(self.sample_answer_key)
        
        detected_answers = {
            'Mathematics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Physics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Chemistry': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Biology': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'English': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D']
        }
        
        # Make some answers wrong
        detected_answers['Mathematics'][0] = 'B'  # Wrong answer
        detected_answers['Physics'][0] = 'C'      # Wrong answer
        detected_answers['Chemistry'][0] = None   # Unanswered
        
        results = self.scorer.score_omr_sheet(detected_answers)
        
        assert results['total_score'] == 97  # 100 - 3 wrong/unanswered
        assert results['correct_answers'] == 97
        assert results['incorrect_answers'] == 2
        assert results['unanswered'] == 1
    
    def test_score_omr_sheet_no_answer_key(self):
        """Test scoring without answer key."""
        detected_answers = {
            'Mathematics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D']
        }
        
        results = self.scorer.score_omr_sheet(detected_answers)
        
        assert 'error' in results
        assert results['total_score'] == 0
    
    def test_parse_bubbles_to_answers(self):
        """Test parsing bubbles to answers."""
        # Create test bubbles
        bubbles = []
        for i in range(20):  # 5 questions * 4 options
            bubble = {
                'center': (50 + (i % 4) * 40, 100 + (i // 4) * 40),
                'index': i,
                'is_filled': i % 4 == 0  # First option of each question is filled
            }
            bubbles.append(bubble)
        
        # Set up subjects
        self.scorer.subjects = ['Mathematics', 'Physics', 'Chemistry', 'Biology', 'English']
        
        answers = self.scorer.parse_bubbles_to_answers(bubbles)
        
        assert len(answers) == 5  # 5 subjects
        for subject, subject_answers in answers.items():
            assert len(subject_answers) == 4  # 4 questions per subject
            assert all(answer == 'A' for answer in subject_answers)  # All should be 'A'
    
    def test_generate_report(self):
        """Test report generation."""
        self.scorer.load_answer_key(self.sample_answer_key)
        
        detected_answers = {
            'Mathematics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D'],
            'Physics': ['A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D', 'A', 'B', 'C', 'D']
        }
        
        results = self.scorer.score_omr_sheet(detected_answers)
        report = self.scorer.generate_report(results)
        
        assert isinstance(report, str)
        assert "OMR EVALUATION REPORT" in report
        assert "OVERALL SUMMARY:" in report
        assert "SUBJECT-WISE BREAKDOWN:" in report
        assert "Mathematics:" in report
        assert "Physics:" in report
    
    def test_bubble_position_to_answer(self):
        """Test converting bubble position to answer letter."""
        # Create test question bubbles
        question_bubbles = [
            {'center': (50, 100), 'index': 0, 'is_filled': False},
            {'center': (100, 100), 'index': 1, 'is_filled': True},   # B
            {'center': (150, 100), 'index': 2, 'is_filled': False},
            {'center': (200, 100), 'index': 3, 'is_filled': False}
        ]
        
        filled_bubble = question_bubbles[1]  # B option
        answer = self.scorer._bubble_position_to_answer(filled_bubble, question_bubbles)
        
        assert answer == 'B'
    
    def test_group_bubbles_by_questions(self):
        """Test grouping bubbles by questions."""
        bubbles = []
        for i in range(12):  # 3 questions * 4 options
            bubble = {
                'center': (50 + (i % 4) * 40, 100 + (i // 4) * 40),
                'index': i,
                'is_filled': i % 4 == 0
            }
            bubbles.append(bubble)
        
        questions = self.scorer._group_bubbles_by_questions(bubbles, 4)
        
        assert len(questions) == 3  # 3 questions
        for question in questions:
            assert len(question) == 4  # 4 options per question
