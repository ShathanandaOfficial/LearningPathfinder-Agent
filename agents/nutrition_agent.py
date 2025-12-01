# agents/nutrition_agent.py
"""
Nutrition Agent - Specialized agent for nutrition analysis and meal planning
"""

import logging
from typing import Dict, Any, List
import google.generativeai as genai

from config import Config
from utils.memory_manager import MemoryManager

logger = logging.getLogger(__name__)

class NutritionAgent:
    """
    Nutrition Agent responsible for analyzing dietary habits and providing recommendations
    """
    
    def __init__(self, session_id: str, memory_manager: MemoryManager):
        """
        Initialize the Nutrition Agent
        
        Args:
            session_id: Current session identifier
            memory_manager: Memory manager for long-term storage
        """
        self.session_id = session_id
        self.memory_manager = memory_manager
        
        # Configure Gemini API
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.MODEL_NAME)
        
        # Nutrition knowledge base
        self.food_calories = {
            "oatmeal": 150, "salad": 100, "chicken": 250, "veggies": 50,
            "burger": 500, "fries": 400, "pizza": 300, "rice": 200,
            "fruit": 80, "yogurt": 150, "smoothie": 200, "sandwich": 350
        }
        
        logger.info("Nutrition Agent initialized")
    
    def analyze_nutrition(self, user_input: str) -> Dict[str, Any]:
        """
        Analyze nutritional content from user input
        
        Args:
            user_input: User's description of meals and eating habits
            
        Returns:
            Dictionary containing nutrition analysis
        """
        try:
            # Estimate calories from food mentions
            calorie_estimate = self._estimate_calories(user_input)
            
            # Assess meal quality
            meal_quality = self._assess_meal_quality(user_input)
            
            # Generate recommendations
            recommendations = self._generate_nutrition_recommendations(
                calorie_estimate, 
                meal_quality
            )
            
            return {
                "calorie_estimate": calorie_estimate,
                "meal_quality": meal_quality,
                "foods_identified": self._identify_foods(user_input),
                "recommendations": recommendations,
                "hydration_reminder": self._check_hydration(user_input)
            }
            
        except Exception as e:
            logger.error(f"Error in nutrition analysis: {e}")
            return self._create_default_nutrition_analysis()
    
    def _estimate_calories(self, text: str) -> int:
        """Estimate calories based on mentioned foods"""
        text_lower = text.lower()
        total_calories = 0
        
        for food, calories in self.food_calories.items():
            if food in text_lower:
                total_calories += calories
        
        # If no specific foods found, estimate based on meal count
        if total_calories == 0:
            meal_count = self._count_meals(text)
            total_calories = meal_count * 500  # Average meal estimate
        
        return total_calories
    
    def _count_meals(self, text: str) -> int:
        """Count the number of meals mentioned"""
        meal_keywords = ["breakfast", "lunch", "dinner", "meal", "ate", "had"]
        count = 0
        for keyword in meal_keywords:
            if keyword in text.lower():
                count += 1
        return max(1, count // 2)  # Rough estimate
    
    def _assess_meal_quality(self, text: str) -> str:
        """Assess the quality of meals mentioned"""
        text_lower = text.lower()
        
        healthy_keywords = ["salad", "veggies", "fruit", "oatmeal", "yogurt", "balanced"]
        unhealthy_keywords = ["burger", "fries", "pizza", "fast food", "junk"]
        
        healthy_count = sum(1 for word in healthy_keywords if word in text_lower)
        unhealthy_count = sum(1 for word in unhealthy_keywords if word in text_lower)
        
        if healthy_count > unhealthy_count:
            return "good"
        elif healthy_count == unhealthy_count:
            return "average"
        else:
            return "needs improvement"
    
    def _identify_foods(self, text: str) -> List[str]:
        """Identify mentioned foods"""
        foods = []
        for food in self.food_calories.keys():
            if food in text.lower():
                foods.append(food)
        return foods
    
    def _generate_nutrition_recommendations(self, calories: int, quality: str) -> List[str]:
        """Generate nutrition recommendations"""
        recommendations = []
        
        if calories < 1200:
            recommendations.append("Consider adding a nutritious snack between meals")
        elif calories > 2500:
            recommendations.append("Try incorporating more vegetables to feel full with fewer calories")
        
        if quality == "needs improvement":
            recommendations.append("Add one serving of vegetables to your next meal")
            recommendations.append("Consider swapping one processed food for a whole food option")
        elif quality == "average":
            recommendations.append("Great job including variety! Try adding more colorful vegetables")
        
        # Always include these general recommendations
        recommendations.append("Aim for 8 glasses of water today")
        recommendations.append("Include a source of protein with each meal")
        
        return recommendations[:3]  # Return top 3 recommendations
    
    def _check_hydration(self, text: str) -> str:
        """Check if hydration is mentioned"""
        hydration_keywords = ["water", "hydrated", "drank", "glass", "fluids"]
        for keyword in hydration_keywords:
            if keyword in text.lower():
                return "Hydration mentioned - good job!"
        return "Remember to drink water throughout the day"
    
    def _create_default_nutrition_analysis(self) -> Dict[str, Any]:
        """Create default nutrition analysis"""
        return {
            "calorie_estimate": 1800,
            "meal_quality": "average",
            "foods_identified": [],
            "recommendations": [
                "Include vegetables in at least 2 meals",
                "Drink water with every meal",
                "Choose whole grains over refined grains"
            ],
            "hydration_reminder": "Aim for 8 glasses of water today"
        }