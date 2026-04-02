import re
from typing import Dict, Tuple, Optional
import numpy as np

class TextMoodDetector:
    """Detect mood from text input using keyword-based sentiment analysis"""
    
    def __init__(self):
        # Mood keywords with weights
        self.mood_keywords = {
            'happy': {
                'keywords': ['happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 
                           'fantastic', 'love', 'smile', 'laugh', 'cheerful', 'delighted',
                           'ecstatic', 'thrilled', 'blissful', 'content', 'pleased'],
                'weight': 1.0
            },
            'sad': {
                'keywords': ['sad', 'depressed', 'down', 'unhappy', 'miserable', 'lonely',
                           'crying', 'tears', 'gloomy', 'melancholy', 'sorrow', 'grief',
                           'disappointed', 'upset', 'hurt', 'broken'],
                'weight': 1.0
            },
            'angry': {
                'keywords': ['angry', 'mad', 'furious', 'annoyed', 'irritated', 'frustrated',
                          'rage', 'hate', 'disgusted', 'outraged', 'livid', 'enraged'],
                'weight': 1.0
            },
            'anxious': {
                'keywords': ['anxious', 'worried', 'nervous', 'stressed', 'tense', 'panic',
                           'fear', 'afraid', 'scared', 'overwhelmed', 'pressure', 'uneasy'],
                'weight': 1.0
            },
            'calm': {
                'keywords': ['calm', 'peaceful', 'relaxed', 'serene', 'tranquil', 'zen',
                           'chill', 'cool', 'composed', 'balanced', 'centered', 'mellow'],
                'weight': 1.0
            },
            'energetic': {
                'keywords': ['energetic', 'pumped', 'motivated', 'active', 'dynamic', 'vibrant',
                           'lively', 'enthusiastic', 'passionate', 'fired', 'ready', 'powerful'],
                'weight': 1.0
            },
            'tired': {
                'keywords': ['tired', 'exhausted', 'drained', 'sleepy', 'weary', 'fatigued',
                           'worn', 'spent', 'lethargic', 'drowsy', 'beat', 'zoned'],
                'weight': 1.0
            }
        }
    
    def detect_mood(self, text: str) -> Tuple[str, float, Dict[str, float]]:
        """
        Detect mood from text
        Returns: (primary_mood, confidence, all_scores)
        """
        if not text or len(text.strip()) == 0:
            return 'neutral', 0.0, {}
        
        text_lower = text.lower()
        scores = {}
        
        # Count keyword matches for each mood
        for mood, data in self.mood_keywords.items():
            score = 0
            for keyword in data['keywords']:
                # Count occurrences
                count = len(re.findall(r'\b' + re.escape(keyword) + r'\b', text_lower))
                score += count * data['weight']
            scores[mood] = score
        
        # Normalize scores
        total_score = sum(scores.values())
        if total_score > 0:
            scores = {mood: score / total_score for mood, score in scores.items()}
        else:
            return 'neutral', 0.0, scores
        
        # Find primary mood
        primary_mood = max(scores, key=scores.get)
        confidence = scores[primary_mood]
        
        return primary_mood, confidence, scores


class FacialMoodDetector:
    """Detect mood from facial expressions using MediaPipe"""
    
    def __init__(self):
        try:
            import mediapipe as mp
            self.mp_face = mp.solutions.face_mesh
            self.mp_drawing = mp.solutions.drawing_utils
            self.face_mesh = self.mp_face.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.available = True
        except ImportError:
            self.available = False
            self.face_mesh = None
    
    def detect_from_image(self, image) -> Optional[Tuple[str, float]]:
        """
        Detect mood from facial expression in image
        Returns: (mood, confidence) or None if not available
        """
        if not self.available:
            return None
        
        try:
            import cv2
            import numpy as np
            
            # Convert to RGB if needed
            if isinstance(image, np.ndarray):
                if len(image.shape) == 3 and image.shape[2] == 3:
                    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                else:
                    rgb_image = image
            else:
                rgb_image = np.array(image)
            
            results = self.face_mesh.process(rgb_image)
            
            if results.multi_face_landmarks:
                # Simple heuristic: analyze key facial points
                # This is a simplified version - real implementation would use ML
                face_landmarks = results.multi_face_landmarks[0]
                
                # Get key points (simplified)
                # In a real implementation, you'd analyze mouth curvature, eye shape, etc.
                # For now, return a neutral detection
                return 'neutral', 0.5
            else:
                return None
        except Exception as e:
            print(f"Error in facial detection: {e}")
            return None


class MoodAnalyzer:
    """Main mood analyzer combining multiple detection methods"""
    
    def __init__(self):
        self.text_detector = TextMoodDetector()
        self.facial_detector = FacialMoodDetector()
    
    def analyze_text(self, text: str) -> Dict:
        """Analyze mood from text"""
        mood, confidence, scores = self.text_detector.detect_mood(text)
        return {
            'primary_mood': mood,
            'confidence': confidence,
            'all_scores': scores,
            'method': 'text'
        }
    
    def analyze_facial(self, image) -> Optional[Dict]:
        """Analyze mood from facial expression"""
        result = self.facial_detector.detect_from_image(image)
        if result:
            mood, confidence = result
            return {
                'primary_mood': mood,
                'confidence': confidence,
                'method': 'facial'
            }
        return None
    
    def combine_analyses(self, text_analysis: Optional[Dict], 
                        facial_analysis: Optional[Dict]) -> Dict:
        """Combine multiple mood analyses"""
        if text_analysis and facial_analysis:
            # Weighted combination
            text_weight = 0.6
            facial_weight = 0.4
            
            # Simple combination (in real implementation, use more sophisticated merging)
            if text_analysis['primary_mood'] == facial_analysis['primary_mood']:
                combined_confidence = (text_analysis['confidence'] * text_weight + 
                                     facial_analysis['confidence'] * facial_weight)
                return {
                    'primary_mood': text_analysis['primary_mood'],
                    'confidence': combined_confidence,
                    'method': 'combined',
                    'text_analysis': text_analysis,
                    'facial_analysis': facial_analysis
                }
            else:
                # Use text as primary if they differ
                return text_analysis
        elif text_analysis:
            return text_analysis
        elif facial_analysis:
            return facial_analysis
        else:
            return {
                'primary_mood': 'neutral',
                'confidence': 0.0,
                'method': 'none'
            }



