# agents/exercise_agent.py
"""
Exercise Agent - Specialized agent for exercise analysis and fitness recommendations
"""

import logging
from typing import Dict, Any, List
import google.generativeai as genai

from config import Config
from utils.memory_manager import MemoryManager

logger = logging.getLogger(__name__)

class ExerciseAgent:
    """
    Exercise Agent responsible for analyzing physical activity and providing fitness recommendations
    """
    
    def __init__(self, session_id: str, memory_manager: MemoryManager):
        """
        Initialize the Exercise Agent
        
        Args:
            session_id: Current session identifier
            memory_manager: Memory manager for long-term storage
        """
        self.session_id = session_id
        self.memory_manager = memory_manager
        
        # Configure Gemini API
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.MODEL_NAME)
        
        # Exercise database
        self.exercise_intensity = {
            "yoga": {"minutes_per_unit": 30, "intensity": "moderate", "calories_per_hour": 240},
            "walk": {"minutes_per_unit": 45, "intensity": "light", "calories_per_hour": 200},
            "run": {"minutes_per_unit": 30, "intensity": "vigorous", "calories_per_hour": 600},
            "gym": {"minutes_per_unit": 60, "intensity": "moderate", "calories_per_hour": 400},
            "meditation": {"minutes_per_unit": 20, "intensity": "light", "calories_per_hour": 100},
            "stretch": {"minutes_per_unit": 15, "intensity": "light", "calories_per_hour": 120}
        }
        
        logger.info("Exercise Agent initialized")
    
    def analyze_exercise(self, user_input: str) -> Dict[str, Any]:
        """
        Analyze exercise and physical activity from user input
        
        Args:
            user_input: User's description of physical activities
            
        Returns:
            Dictionary containing exercise analysis
        """
        try:
            # Extract exercise information
            exercises = self._extract_exercises(user_input)
            
            # Calculate total minutes
            total_minutes = self._calculate_total_minutes(exercises)
            
            # Determine overall intensity
            overall_intensity = self._determine_intensity(exercises)
            
            # Generate recommendations
            recommendations = self._generate_exercise_recommendations(
                total_minutes, 
                overall_intensity
            )
            
            return {
                "exercises_identified": exercises,
                "minutes_estimate": total_minutes,
                "intensity": overall_intensity,
                "calories_burned": self._estimate_calories(exercises),
                "recommendations": recommendations,
                "recovery_advice": self._provide_recovery_advice(overall_intensity)
            }
            
        except Exception as e:
            logger.error(f"Error in exercise analysis: {e}")
            return self._create_default_exercise_analysis()
    
    def _extract_exercises(self, text: str) -> List[Dict[str, Any]]:
        """Extract exercise information from text"""
        text_lower = text.lower()
        exercises = []
        
        for exercise, data in self.exercise_intensity.items():
            if exercise in text_lower:
                # Try to extract duration
                duration = data["minutes_per_unit"]  # Default duration
                
                # Look for numbers near exercise words (simple extraction)
                words = text_lower.split()
                for i, word in enumerate(words):
                    if exercise in word:
                        # Check for numbers before or after the exercise word
                        if i > 0 and words[i-1].isdigit():
                            duration = int(words[i-1])
                        elif i < len(words)-1 and words[i+1].isdigit():
                            duration = int(words[i+1])
                
                exercises.append({
                    "name": exercise,
                    "duration_minutes": duration,
                    "intensity": data["intensity"]
                })
        
        return exercises
    
    def _calculate_total_minutes(self, exercises: List[Dict]) -> int:
        """Calculate total exercise minutes"""
        return sum(exercise["duration_minutes"] for exercise in exercises)
    
    def _determine_intensity(self, exercises: List[Dict]) -> str:
        """Determine overall exercise intensity"""
        if not exercises:
            return "sedentary"
        
        intensities = [ex["intensity"] for ex in exercises]
        
        if "vigorous" in intensities:
            return "vigorous"
        elif "moderate" in intensities:
            return "moderate"
        else:
            return "light"
    
    def _estimate_calories(self, exercises: List[Dict]) -> int:
        """Estimate calories burned"""
        total_calories = 0
        for exercise in exercises:
            exercise_name = exercise["name"]
            if exercise_name in self.exercise_intensity:
                calories_per_hour = self.exercise_intensity[exercise_name]["calories_per_hour"]
                calories = (exercise["duration_minutes"] / 60) * calories_per_hour
                total_calories += int(calories)
        return total_calories
    
    def _generate_exercise_recommendations(self, total_minutes: int, intensity: str) -> List[str]:
        """Generate exercise recommendations based on activity level"""
        recommendations = []
        
        # Daily exercise goal is 30 minutes
        if total_minutes == 0:
            recommendations = [
                "Start with a 10-minute walk today",
                "Try a 5-minute stretching routine",
                "Set a reminder to move every hour"
            ]
        elif total_minutes < 30:
            recommendations = [
                f"Great start! Add {30-total_minutes} more minutes of activity",
                "Consider breaking activity into 10-minute chunks",
                "Try adding some light strength exercises"
            ]
        elif total_minutes >= 30:
            recommendations = [
                "Excellent! You met the daily exercise goal",
                "Consider varying your activities to work different muscle groups",
                "Remember to include rest days for recovery"
            ]
        
        # Add intensity-specific recommendations
        if intensity == "vigorous":
            recommendations.append("Make sure to include proper warm-up and cool-down")
        elif intensity == "sedentary":
            recommendations.append("Try standing up and moving for 5 minutes every hour")
        
        return recommendations[:3]
    
    def _provide_recovery_advice(self, intensity: str) -> str:
        """Provide recovery advice based on intensity"""
        advice = {
            "sedentary": "Light stretching can help improve circulation",
            "light": "Good job staying active! Stay hydrated",
            "moderate": "Consider foam rolling for muscle recovery",
            "vigorous": "Ensure adequate rest and nutrition for recovery"
        }
        return advice.get(intensity, "Listen to your body and rest as needed")
    
    def _create_default_exercise_analysis(self) -> Dict[str, Any]:
        """Create default exercise analysis"""
        return {
            "exercises_identified": [],
            "minutes_estimate": 0,
            "intensity": "sedentary",
            "calories_burned": 0,
            "recommendations": [
                "Take a 10-minute walk today",
                "Try stretching for 5 minutes",
                "Set a movement reminder"
            ],
            "recovery_advice": "Stay active with light movement throughout the day"
        }