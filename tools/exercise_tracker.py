# tools/exercise_tracker.py
"""
Exercise Tracker Tool - Custom tool for tracking and suggesting exercises
"""

import logging
from typing import List, Dict, Any
import random

logger = logging.getLogger(__name__)

class ExerciseTrackerTool:
    """
    Custom tool for exercise tracking and workout suggestions
    Implements a tool that can be used by agents
    """
    
    def __init__(self):
        """Initialize the Exercise Tracker Tool"""
        self.exercise_library = self._initialize_exercise_library()
        logger.info("Exercise Tracker Tool initialized")
    
    def _initialize_exercise_library(self) -> Dict[str, List[Dict]]:
        """Initialize the exercise library"""
        return {
            "cardio": [
                {"name": "Brisk Walking", "duration": 30, "intensity": "light", "calories": 150},
                {"name": "Jogging", "duration": 30, "intensity": "moderate", "calories": 300},
                {"name": "Cycling", "duration": 30, "intensity": "moderate", "calories": 250},
                {"name": "Jump Rope", "duration": 15, "intensity": "vigorous", "calories": 200}
            ],
            "strength": [
                {"name": "Bodyweight Squats", "duration": 10, "intensity": "moderate", "reps": 15},
                {"name": "Push-ups", "duration": 10, "intensity": "moderate", "reps": 10},
                {"name": "Plank", "duration": 5, "intensity": "moderate", "hold_time": "60 seconds"},
                {"name": "Lunges", "duration": 10, "intensity": "moderate", "reps": 12}
            ],
            "flexibility": [
                {"name": "Sun Salutations", "duration": 10, "intensity": "light"},
                {"name": "Full Body Stretch", "duration": 15, "intensity": "light"},
                {"name": "Neck and Shoulder Relief", "duration": 5, "intensity": "light"}
            ],
            "mindfulness": [
                {"name": "Guided Meditation", "duration": 10, "intensity": "light"},
                {"name": "Deep Breathing", "duration": 5, "intensity": "light"},
                {"name": "Body Scan", "duration": 15, "intensity": "light"}
            ]
        }
    
    def generate_workout_plan(self, 
                             available_time: int = 30,
                             focus_areas: List[str] = None) -> Dict[str, Any]:
        """
        Generate a workout plan based on available time
        
        Args:
            available_time: Minutes available for workout
            focus_areas: List of focus areas (cardio, strength, flexibility, mindfulness)
            
        Returns:
            Dictionary containing the workout plan
        """
        if focus_areas is None:
            focus_areas = ["cardio", "strength"]
        
        workout_plan = []
        time_used = 0
        
        # Distribute time across focus areas
        time_per_area = available_time // len(focus_areas)
        
        for area in focus_areas:
            if area in self.exercise_library and time_used < available_time:
                exercises = self.exercise_library[area]
                
                # Select exercises that fit in the time
                for exercise in exercises:
                    if time_used + exercise["duration"] <= available_time:
                        workout_plan.append({
                            **exercise,
                            "category": area
                        })
                        time_used += exercise["duration"]
        
        # If we have extra time, add more exercises
        if time_used < available_time:
            remaining_time = available_time - time_used
            # Add a quick exercise that fits
            for area in focus_areas:
                if area in self.exercise_library:
                    for exercise in self.exercise_library[area]:
                        if exercise["duration"] <= remaining_time:
                            workout_plan.append({
                                **exercise,
                                "category": area
                            })
                            time_used += exercise["duration"]
                            remaining_time = available_time - time_used
                            break
        
        total_calories = sum(ex.get("calories", 0) for ex in workout_plan)
        
        return {
            "workout_plan": workout_plan,
            "total_time": time_used,
            "total_calories": total_calories,
            "focus_areas": focus_areas,
            "intensity_level": self._calculate_intensity_level(workout_plan)
        }
    
    def _calculate_intensity_level(self, workout_plan: List[Dict]) -> str:
        """Calculate overall intensity level of the workout"""
        if not workout_plan:
            return "light"
        
        intensities = [ex.get("intensity", "light") for ex in workout_plan]
        
        intensity_scores = {
            "light": 1,
            "moderate": 2,
            "vigorous": 3
        }
        
        avg_score = sum(intensity_scores.get(i, 1) for i in intensities) / len(intensities)
        
        if avg_score >= 2.5:
            return "vigorous"
        elif avg_score >= 1.5:
            return "moderate"
        else:
            return "light"
    
    def suggest_exercise_variety(self, 
                                previous_exercises: List[str] = None,
                                preferences: List[str] = None) -> List[Dict[str, Any]]:
        """
        Suggest new exercises to add variety
        
        Args:
            previous_exercises: List of previously done exercises
            preferences: List of preferred exercise types
            
        Returns:
            List of suggested exercises
        """
        if previous_exercises is None:
            previous_exercises = []
        if preferences is None:
            preferences = []
        
        suggestions = []
        
        # Convert to lowercase for comparison
        previous_lower = [ex.lower() for ex in previous_exercises]
        
        for category, exercises in self.exercise_library.items():
            for exercise in exercises:
                exercise_name_lower = exercise["name"].lower()
                
                # Skip if already done recently
                if any(prev in exercise_name_lower for prev in previous_lower):
                    continue
                
                # Score based on preferences
                score = 0
                if category in preferences:
                    score += 2
                if any(pref.lower() in exercise_name_lower for pref in preferences):
                    score += 1
                
                suggestions.append({
                    **exercise,
                    "category": category,
                    "variety_score": score
                })
        
        # Sort by variety score and return top suggestions
        suggestions.sort(key=lambda x: x["variety_score"], reverse=True)
        
        return suggestions[:5]