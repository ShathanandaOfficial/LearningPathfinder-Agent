# tools/meal_planner.py
"""
Meal Planner Tool - Custom tool for generating meal plans based on dietary preferences
"""

import logging
from typing import List, Dict, Any
import random

logger = logging.getLogger(__name__)

class MealPlannerTool:
    """
    Custom tool for meal planning and recipe suggestions
    Implements a tool that can be used by agents
    """
    
    def __init__(self):
        """Initialize the Meal Planner Tool"""
        self.meal_database = self._initialize_meal_database()
        logger.info("Meal Planner Tool initialized")
    
    def _initialize_meal_database(self) -> Dict[str, List[Dict]]:
        """Initialize the meal database with sample meals"""
        return {
            "breakfast": [
                {"name": "Oatmeal with Berries", "calories": 300, "prep_time": 10},
                {"name": "Greek Yogurt Parfait", "calories": 250, "prep_time": 5},
                {"name": "Avocado Toast", "calories": 350, "prep_time": 10},
                {"name": "Smoothie Bowl", "calories": 280, "prep_time": 15}
            ],
            "lunch": [
                {"name": "Quinoa Salad", "calories": 400, "prep_time": 20},
                {"name": "Grilled Chicken Wrap", "calories": 450, "prep_time": 15},
                {"name": "Vegetable Soup", "calories": 300, "prep_time": 25},
                {"name": "Rice Bowl", "calories": 500, "prep_time": 20}
            ],
            "dinner": [
                {"name": "Salmon with Vegetables", "calories": 500, "prep_time": 30},
                {"name": "Stir-fry Tofu", "calories": 450, "prep_time": 25},
                {"name": "Pasta Primavera", "calories": 550, "prep_time": 30},
                {"name": "Lentil Curry", "calories": 400, "prep_time": 35}
            ],
            "snack": [
                {"name": "Apple with Nut Butter", "calories": 200, "prep_time": 5},
                {"name": "Mixed Nuts", "calories": 150, "prep_time": 2},
                {"name": "Vegetable Sticks with Hummus", "calories": 180, "prep_time": 10},
                {"name": "Protein Shake", "calories": 220, "prep_time": 5}
            ]
        }
    
    def generate_daily_meal_plan(self, calorie_target: int = 2000) -> Dict[str, Any]:
        """
        Generate a daily meal plan
        
        Args:
            calorie_target: Daily calorie target
            
        Returns:
            Dictionary containing the meal plan
        """
        try:
            meal_plan = {}
            total_calories = 0
            
            for meal_type in ["breakfast", "lunch", "dinner", "snack"]:
                if meal_type in self.meal_database:
                    # Select random meal from category
                    meal = random.choice(self.meal_database[meal_type])
                    meal_plan[meal_type] = meal
                    total_calories += meal["calories"]
            
            # Adjust to meet calorie target (simple adjustment)
            calorie_difference = calorie_target - total_calories
            if calorie_difference != 0:
                # Adjust snack portion
                if "snack" in meal_plan:
                    adjustment = meal_plan["snack"]["calories"] + calorie_difference
                    meal_plan["snack"]["calories"] = max(100, adjustment)
                    total_calories = sum(m["calories"] for m in meal_plan.values())
            
            return {
                "meal_plan": meal_plan,
                "total_calories": total_calories,
                "calorie_target": calorie_target,
                "difference": total_calories - calorie_target
            }
            
        except Exception as e:
            logger.error(f"Error generating meal plan: {e}")
            return {"error": "Failed to generate meal plan"}
    
    def suggest_meals_based_on_preferences(self, 
                                          dietary_restrictions: List[str] = None,
                                          favorite_foods: List[str] = None) -> List[Dict[str, Any]]:
        """
        Suggest meals based on dietary preferences
        
        Args:
            dietary_restrictions: List of dietary restrictions
            favorite_foods: List of favorite foods
            
        Returns:
            List of suggested meals
        """
        if dietary_restrictions is None:
            dietary_restrictions = []
        if favorite_foods is None:
            favorite_foods = []
        
        # Filter meals based on restrictions (simplified)
        suggestions = []
        
        for meal_type, meals in self.meal_database.items():
            for meal in meals:
                # Simple keyword-based filtering (in production, use proper filtering)
                meal_name_lower = meal["name"].lower()
                
                # Check against restrictions (simplified)
                skip = False
                for restriction in dietary_restrictions:
                    if restriction.lower() in ["vegan"] and "chicken" in meal_name_lower:
                        skip = True
                    elif restriction.lower() in ["vegetarian"] and "salmon" in meal_name_lower:
                        skip = True
                
                if not skip:
                    # Score based on favorite foods
                    score = 0
                    for food in favorite_foods:
                        if food.lower() in meal_name_lower:
                            score += 1
                    
                    suggestions.append({
                        **meal,
                        "type": meal_type,
                        "preference_score": score
                    })
        
        # Sort by preference score
        suggestions.sort(key=lambda x: x["preference_score"], reverse=True)
        
        return suggestions[:5]  # Return top 5 suggestions