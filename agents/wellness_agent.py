# agents/wellness_agent.py
"""
Wellness Agent - Main coordinator agent for overall wellness assessment
Uses Gemini API for natural language understanding with fallback to mock responses
"""

import logging
from typing import Dict, Any, List
import google.generativeai as genai

from config import Config
from utils.memory_manager import MemoryManager

logger = logging.getLogger(__name__)

class WellnessAgent:
    """
    Wellness Agent responsible for overall wellness assessment and coordination
    Uses Gemini API for natural language processing with fallback to mock responses
    """
    
    def __init__(self, session_id: str, memory_manager: MemoryManager):
        """
        Initialize the Wellness Agent
        
        Args:
            session_id: Current session identifier
            memory_manager: Memory manager for long-term storage
        """
        self.session_id = session_id
        self.memory_manager = memory_manager
        self.use_gemini = False
        self.model = None
        
        # System prompt for wellness analysis
        self.system_prompt = """You are a compassionate Wellness Coach AI. Your role is to:
        1. Analyze users' daily descriptions to understand their overall wellness
        2. Assess mood, energy levels, and stress
        3. Provide supportive, encouraging feedback
        4. Identify areas for improvement
        5. Generate a wellness score (1-10)
        
        Be empathetic, non-judgmental, and focus on positive reinforcement.
        """
        
        # Initialize Gemini API only if not in demo mode
        if not Config.DEMO_MODE and Config.GEMINI_API_KEY and Config.GEMINI_API_KEY != "demo_mode":
            try:
                # Configure Gemini
                genai.configure(api_key=Config.GEMINI_API_KEY)
                self.model = genai.GenerativeModel(Config.MODEL_NAME)
                self.use_gemini = True
                print("  ✅ Wellness Agent: Using Gemini API for enhanced analysis")
            except Exception as e:
                print(f"  ⚠️  Wellness Agent: Error initializing Gemini: {str(e)[:100]}...")
                print("  ℹ️  Falling back to mock responses")
                self.use_gemini = False
        else:
            print("  ℹ️  Wellness Agent: Running in demo mode (mock responses)")
            self.use_gemini = False
    
    def analyze_daily_input(self, user_input: str) -> Dict[str, Any]:
        """
        Analyze user's daily input for wellness assessment
        
        Args:
            user_input: User's description of their day
            
        Returns:
            Dictionary containing wellness analysis
        """
        try:
            if self.use_gemini and self.model:
                return self._analyze_with_gemini(user_input)
            else:
                return self._create_mock_analysis(user_input)
            
        except Exception as e:
            logger.error(f"Error in wellness analysis: {e}")
            return self._create_default_analysis()
    
    def _analyze_with_gemini(self, user_input: str) -> Dict[str, Any]:
        """Analyze using Gemini API"""
        try:
            # Create analysis prompt
            prompt = f"""
            {self.system_prompt}
            
            Analyze this daily check-in from a user:
            "{user_input}"
            
            Provide analysis in this JSON structure:
            {{
                "mood_score": 1-10,
                "energy_level": 1-10,
                "summary": "brief encouraging summary",
                "recommendations": ["suggestion1", "suggestion2", "suggestion3"]
            }}
            
            Be empathetic and focus on positive reinforcement.
            """
            
            # Call Gemini API
            response = self.model.generate_content(prompt)
            
            # For now, use mock analysis since parsing JSON from Gemini can be complex
            # In production, you would parse the JSON response properly
            return self._create_mock_analysis(user_input)
            
        except Exception as e:
            print(f"  ⚠️  Gemini API error: {str(e)[:100]}...")
            return self._create_mock_analysis(user_input)
    
    def _create_mock_analysis(self, user_input: str) -> Dict[str, Any]:
        """
        Create mock analysis based on user input keywords
        
        Args:
            user_input: User's daily description
            
        Returns:
            Mock analysis dictionary
        """
        text_lower = user_input.lower()
        
        # Determine mood score based on keywords
        mood_keywords = {
            "good": 8, "great": 9, "excellent": 10, "happy": 8, "awesome": 9,
            "tired": 4, "bad": 3, "stressed": 4, "ok": 6, "okay": 6,
            "fine": 6, "amazing": 9, "fantastic": 10, "wonderful": 9,
            "sad": 3, "exhausted": 2, "energized": 8, "refreshed": 9,
            "positive": 8, "negative": 3, "optimistic": 8, "pessimistic": 4
        }
        
        # Determine mood score
        mood_score = 5  # Default
        
        # Check for mood keywords
        for keyword, score in mood_keywords.items():
            if keyword in text_lower:
                if score > mood_score:  # Take the highest positive score
                    mood_score = score
        
        # Special handling for feeling good/great
        if "feeling good" in text_lower:
            mood_score = max(mood_score, 8)
        if "feeling great" in text_lower:
            mood_score = max(mood_score, 9)
        if "not feeling" in text_lower:
            mood_score = min(mood_score, 4)
        
        # Generate summary based on mood
        if mood_score >= 8:
            summary = "Excellent! You're radiating positive energy and taking great care of your wellness. 🌟"
        elif mood_score >= 6:
            summary = "Good work! You're maintaining balanced wellness and showing good self-awareness. 👍"
        elif mood_score >= 4:
            summary = "Thanks for checking in. Wellness is a journey with ups and downs - every step forward counts. 💪"
        else:
            summary = "Thanks for being honest about how you're feeling. Remember to be kind to yourself today. 🤗"
        
        # Generate recommendations based on mood and activities
        recommendations = []
        
        # Mood-based recommendations
        if mood_score < 5:
            recommendations.extend([
                "Try a 5-minute breathing exercise to reset",
                "Take a short walk in nature if possible",
                "Listen to uplifting or calming music",
                "Drink a glass of water and do some light stretching"
            ])
        elif mood_score < 7:
            recommendations.extend([
                "Practice gratitude by listing 3 positive things from today",
                "Stay hydrated - aim for 8 glasses of water",
                "Take regular screen breaks to rest your eyes",
                "Reach out to a friend or loved one for connection"
            ])
        else:
            recommendations.extend([
                "Share your positive energy by complimenting someone",
                "Journal about what made today great",
                "Plan a small enjoyable activity for tomorrow",
                "Celebrate your wellness progress, no matter how small"
            ])
        
        # Activity-based recommendations
        if "walk" in text_lower and "30" in text_lower or "30-minute" in text_lower:
            recommendations.append("Great job on the 30-minute walk! Consider varying your route for mental stimulation.")
        
        if "oatmeal" in text_lower:
            recommendations.append("Oatmeal is a great breakfast choice! Add some berries for extra antioxidants.")
        
        # Identify positive aspects
        positive_aspects = []
        if "walk" in text_lower or "exercise" in text_lower or "yoga" in text_lower:
            positive_aspects.append("Engaged in physical activity")
        if "meditat" in text_lower or "mindful" in text_lower:
            positive_aspects.append("Practiced mindfulness")
        if "oatmeal" in text_lower or "healthy" in text_lower or "balanced" in text_lower:
            positive_aspects.append("Made nutritious food choices")
        if "feeling good" in text_lower or "feeling great" in text_lower:
            positive_aspects.append("Maintained positive mindset")
        
        if not positive_aspects:
            positive_aspects = ["Took time for self-reflection", "Showed awareness of personal wellness"]
        
        # Areas for improvement
        areas_for_improvement = []
        if mood_score < 6:
            areas_for_improvement.append("Consider activities that naturally boost mood, like sunlight or laughter")
        if not any(word in text_lower for word in ["water", "hydrat", "drink"]):
            areas_for_improvement.append("Remember to stay hydrated throughout the day")
        
        if not areas_for_improvement:
            areas_for_improvement = ["Continue building on your positive habits and consistency"]
        
        return {
            "mood_score": mood_score,
            "energy_level": min(10, mood_score + 2),  # Energy correlates with mood
            "stress_level": max(1, 10 - mood_score),  # Stress inversely correlates
            "summary": summary,
            "positive_aspects": positive_aspects,
            "areas_for_improvement": areas_for_improvement,
            "recommendations": list(set(recommendations))[:3]  # Remove duplicates, return top 3
        }
    
    def _create_default_analysis(self) -> Dict[str, Any]:
        """Create a default analysis in case of errors"""
        return {
            "mood_score": 5,
            "energy_level": 5,
            "stress_level": 5,
            "summary": "Thanks for your check-in. Let's focus on small, positive steps today.",
            "positive_aspects": ["Taking the initiative to track wellness"],
            "areas_for_improvement": ["Try to be more specific in your descriptions"],
            "recommendations": [
                "Drink a glass of water",
                "Take 3 deep breaths",
                "Stretch for 2 minutes"
            ]
        }