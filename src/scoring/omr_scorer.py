"""
OMR scoring module for answer matching and score calculation.
Handles subject-wise scoring and result aggregation.
"""

import pandas as pd
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class OMRScorer:
    """OMR scoring and evaluation class."""
    
    def __init__(self):
        self.subjects = []
        self.answer_keys = {}
        self.questions_per_subject = 20
        self.options_per_question = 4
        
    def load_answer_key(self, answer_key_data: Dict) -> bool:
        """
        Load answer key from data.
        
        Args:
            answer_key_data: Dictionary containing answer keys for each subject
            
        Returns:
            Success status
        """
        try:
            self.answer_keys = answer_key_data
            self.subjects = list(answer_key_data.keys())
            
            logger.info(f"Answer key loaded for subjects: {self.subjects}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading answer key: {str(e)}")
            return False
    
    def load_answer_key_from_excel(self, excel_path: str) -> bool:
        """
        Load answer key from Excel file.
        
        Args:
            excel_path: Path to Excel file containing answer keys
            
        Returns:
            Success status
        """
        try:
            # Read Excel file
            df = pd.read_excel(excel_path, sheet_name=None)
            
            answer_keys = {}
            for sheet_name, sheet_data in df.items():
                if 'Set A' in sheet_name or 'Set B' in sheet_name:
                    # Extract subject and set information
                    parts = sheet_name.split()
                    if len(parts) >= 2:
                        subject = ' '.join(parts[:-1])  # Everything except last part (Set A/B)
                        set_name = parts[-1]
                        
                        # Convert to answer key format
                        answers = []
                        for col in sheet_data.columns:
                            if col.startswith('Q'):  # Question columns
                                answer = sheet_data[col].iloc[0] if not pd.isna(sheet_data[col].iloc[0]) else 'A'
                                answers.append(str(answer).upper())
                        
                        if answers:
                            answer_keys[f"{subject}_{set_name}"] = answers
            
            return self.load_answer_key(answer_keys)
            
        except Exception as e:
            logger.error(f"Error loading answer key from Excel: {str(e)}")
            return False
    
    def score_omr_sheet(self, detected_answers: Dict, exam_id: str = None) -> Dict:
        """
        Score an OMR sheet based on detected answers.
        
        Args:
            detected_answers: Dictionary with detected answers per subject
            exam_id: Optional exam ID for answer key selection
            
        Returns:
            Scoring results dictionary
        """
        try:
            results = {
                'subjects': {},
                'total_score': 0,
                'total_questions': 0,
                'correct_answers': 0,
                'incorrect_answers': 0,
                'unanswered': 0,
                'confidence_scores': {},
                'errors': []
            }
            
            total_score = 0
            total_questions = 0
            correct_answers = 0
            incorrect_answers = 0
            unanswered = 0
            
            for subject, answers in detected_answers.items():
                subject_result = self._score_subject(subject, answers, exam_id)
                results['subjects'][subject] = subject_result
                
                total_score += subject_result['score']
                total_questions += subject_result['total_questions']
                correct_answers += subject_result['correct']
                incorrect_answers += subject_result['incorrect']
                unanswered += subject_result['unanswered']
                
                if 'confidence' in subject_result:
                    results['confidence_scores'][subject] = subject_result['confidence']
            
            results['total_score'] = total_score
            results['total_questions'] = total_questions
            results['correct_answers'] = correct_answers
            results['incorrect_answers'] = incorrect_answers
            results['unanswered'] = unanswered
            
            # Calculate percentage
            if total_questions > 0:
                results['percentage'] = (total_score / total_questions) * 100
            else:
                results['percentage'] = 0
            
            logger.info(f"OMR sheet scored: {correct_answers}/{total_questions} correct ({results['percentage']:.1f}%)")
            return results
            
        except Exception as e:
            logger.error(f"Error scoring OMR sheet: {str(e)}")
            return {
                'error': str(e),
                'subjects': {},
                'total_score': 0,
                'percentage': 0
            }
    
    def _score_subject(self, subject: str, answers: List[str], exam_id: str = None) -> Dict:
        """
        Score a single subject.
        
        Args:
            subject: Subject name
            answers: List of detected answers
            exam_id: Optional exam ID for answer key selection
            
        Returns:
            Subject scoring results
        """
        try:
            # Get answer key for this subject
            answer_key = self._get_answer_key(subject, exam_id)
            
            if not answer_key:
                return {
                    'error': f'No answer key found for subject: {subject}',
                    'score': 0,
                    'total_questions': len(answers),
                    'correct': 0,
                    'incorrect': 0,
                    'unanswered': len(answers)
                }
            
            # Ensure we don't exceed the answer key length
            max_questions = min(len(answers), len(answer_key))
            answers = answers[:max_questions]
            answer_key = answer_key[:max_questions]
            
            correct = 0
            incorrect = 0
            unanswered = 0
            confidence_scores = []
            
            for i, (detected, correct_answer) in enumerate(zip(answers, answer_key)):
                if detected is None or detected == '':
                    unanswered += 1
                elif detected.upper() == correct_answer.upper():
                    correct += 1
                    confidence_scores.append(1.0)  # Perfect confidence for correct answers
                else:
                    incorrect += 1
                    confidence_scores.append(0.0)  # No confidence for incorrect answers
            
            score = correct
            total_questions = len(answers)
            
            # Calculate average confidence
            avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
            
            return {
                'score': score,
                'total_questions': total_questions,
                'correct': correct,
                'incorrect': incorrect,
                'unanswered': unanswered,
                'percentage': (score / total_questions * 100) if total_questions > 0 else 0,
                'confidence': avg_confidence,
                'answer_key': answer_key,
                'detected_answers': answers
            }
            
        except Exception as e:
            logger.error(f"Error scoring subject {subject}: {str(e)}")
            return {
                'error': str(e),
                'score': 0,
                'total_questions': len(answers) if answers else 0,
                'correct': 0,
                'incorrect': 0,
                'unanswered': len(answers) if answers else 0
            }
    
    def _get_answer_key(self, subject: str, exam_id: str = None) -> Optional[List[str]]:
        """
        Get answer key for a subject.
        
        Args:
            subject: Subject name
            exam_id: Optional exam ID for answer key selection
            
        Returns:
            Answer key list or None
        """
        # Try exact match first
        if subject in self.answer_keys:
            return self.answer_keys[subject]
        
        # Try partial match
        for key, value in self.answer_keys.items():
            if subject.lower() in key.lower() or key.lower() in subject.lower():
                return value
        
        # Try with exam_id prefix
        if exam_id:
            prefixed_subject = f"{exam_id}_{subject}"
            if prefixed_subject in self.answer_keys:
                return self.answer_keys[prefixed_subject]
        
        return None
    
    def parse_bubbles_to_answers(self, bubbles: List[Dict], 
                                questions_per_subject: int = 20,
                                options_per_question: int = 4) -> Dict[str, List[str]]:
        """
        Parse detected bubbles into answers by subject.
        
        Args:
            bubbles: List of classified bubbles
            questions_per_subject: Number of questions per subject
            options_per_question: Number of options per question
            
        Returns:
            Dictionary with answers per subject
        """
        try:
            # Group bubbles by questions
            questions = self._group_bubbles_by_questions(bubbles, options_per_question)
            
            # Parse answers by subject
            subjects = {}
            
            # If no subjects are defined, create default ones
            if not self.subjects:
                self.subjects = [f"Subject_{i+1}" for i in range(5)]  # Default 5 subjects
            
            for i, question_bubbles in enumerate(questions):
                # Determine subject based on question number
                subject_index = (i // questions_per_subject) % len(self.subjects)
                subject = self.subjects[subject_index]
                
                if subject not in subjects:
                    subjects[subject] = []
                
                # Find the filled bubble in this question
                filled_bubble = None
                for bubble in question_bubbles:
                    if bubble.get('is_filled', False):
                        filled_bubble = bubble
                        break
                
                if filled_bubble:
                    # Determine answer based on bubble position
                    answer = self._bubble_position_to_answer(filled_bubble, question_bubbles)
                    subjects[subject].append(answer)
                else:
                    subjects[subject].append('')  # No answer detected
            
            return subjects
            
        except Exception as e:
            logger.error(f"Error parsing bubbles to answers: {str(e)}")
            return {}
    
    def parse_bubbles_to_answers_with_subjects(self, bubbles: List[Dict], 
                                             subjects_data: List[Dict]) -> Dict[str, List[str]]:
        """
        Parse detected bubbles into answers using actual subject structure.
        
        Args:
            bubbles: List of classified bubbles
            subjects_data: List of subject dictionaries with name, start_q, end_q, questions
            
        Returns:
            Dictionary with answers per subject
        """
        try:
            # Group bubbles by questions
            questions = self._group_bubbles_by_questions(bubbles, self.options_per_question)
            
            # Parse answers by subject using actual subject structure
            subjects = {}
            
            # Initialize subjects with empty lists
            for subject_data in subjects_data:
                subject_name = subject_data['name']
                subjects[subject_name] = []
            
            # Process each question and assign to correct subject
            for i, question_bubbles in enumerate(questions):
                question_number = i + 1  # Questions are 1-indexed
                
                # Find which subject this question belongs to
                current_subject = None
                for subject_data in subjects_data:
                    if subject_data['start_q'] <= question_number <= subject_data['end_q']:
                        current_subject = subject_data['name']
                        break
                
                if current_subject:
                    # Find the filled bubble in this question
                    filled_bubble = None
                    for bubble in question_bubbles:
                        if bubble.get('is_filled', False):
                            filled_bubble = bubble
                            break
                    
                    if filled_bubble:
                        # Determine answer based on bubble position
                        answer = self._bubble_position_to_answer(filled_bubble, question_bubbles)
                        subjects[current_subject].append(answer)
                    else:
                        subjects[current_subject].append('')  # No answer detected
                else:
                    logger.warning(f"Question {question_number} doesn't belong to any subject")
            
            logger.info(f"Parsed answers for subjects: {list(subjects.keys())}")
            for subject, answers in subjects.items():
                logger.info(f"  {subject}: {len(answers)} answers")
            
            return subjects
            
        except Exception as e:
            logger.error(f"Error parsing bubbles to answers with subjects: {str(e)}")
            return {}
    
    def _group_bubbles_by_questions(self, bubbles: List[Dict], 
                                   options_per_question: int = 4) -> List[List[Dict]]:
        """Group bubbles by questions."""
        questions = []
        
        for i in range(0, len(bubbles), options_per_question):
            question_bubbles = bubbles[i:i+options_per_question]
            if len(question_bubbles) == options_per_question:
                questions.append(question_bubbles)
        
        return questions
    
    def _bubble_position_to_answer(self, filled_bubble: Dict, 
                                  question_bubbles: List[Dict]) -> str:
        """Convert bubble position to answer letter (A, B, C, D)."""
        try:
            # Sort bubbles by x-coordinate to get order
            sorted_bubbles = sorted(question_bubbles, key=lambda b: b['center'][0])
            
            # Find index of filled bubble
            for i, bubble in enumerate(sorted_bubbles):
                if bubble['index'] == filled_bubble['index']:
                    return chr(ord('A') + i)  # A, B, C, D
            
            return 'A'  # Default to A if not found
            
        except Exception as e:
            logger.error(f"Error converting bubble position to answer: {str(e)}")
            return 'A'
    
    def generate_report(self, scoring_results: Dict) -> str:
        """
        Generate a text report from scoring results.
        
        Args:
            scoring_results: Results from score_omr_sheet
            
        Returns:
            Formatted report string
        """
        try:
            report = []
            report.append("OMR EVALUATION REPORT")
            report.append("=" * 50)
            report.append("")
            
            # Overall summary
            report.append("OVERALL SUMMARY:")
            report.append(f"Total Score: {scoring_results['total_score']}/{scoring_results['total_questions']}")
            report.append(f"Percentage: {scoring_results.get('percentage', 0):.1f}%")
            report.append(f"Correct Answers: {scoring_results['correct_answers']}")
            report.append(f"Incorrect Answers: {scoring_results['incorrect_answers']}")
            report.append(f"Unanswered: {scoring_results['unanswered']}")
            report.append("")
            
            # Subject-wise breakdown
            report.append("SUBJECT-WISE BREAKDOWN:")
            report.append("-" * 30)
            
            for subject, result in scoring_results['subjects'].items():
                if 'error' not in result:
                    report.append(f"{subject}:")
                    report.append(f"  Score: {result['score']}/{result['total_questions']}")
                    report.append(f"  Percentage: {result.get('percentage', 0):.1f}%")
                    report.append(f"  Correct: {result['correct']}")
                    report.append(f"  Incorrect: {result['incorrect']}")
                    report.append(f"  Unanswered: {result['unanswered']}")
                    if 'confidence' in result:
                        report.append(f"  Confidence: {result['confidence']:.2f}")
                    report.append("")
            
            return "\n".join(report)
            
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
            return f"Error generating report: {str(e)}"
