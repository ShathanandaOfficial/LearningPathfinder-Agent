# main.py
"""
Main entry point for the Health & Wellness Coach Agent
A multi-agent system that helps users maintain their health goals
"""

import json
import logging
import sys
from typing import Dict, Any
from datetime import datetime

from agents.wellness_agent import WellnessAgent
from agents.nutrition_agent import NutritionAgent
from agents.exercise_agent import ExerciseAgent
from utils.memory_manager import MemoryManager
from config import Config

# Setup logging
logging.basicConfig(
    level=logging.WARNING,  # Change to WARNING to reduce console output
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class HealthWellnessCoach:
    """
    Main orchestrator for the Health & Wellness Coach system
    Implements a multi-agent architecture with sequential workflow
    """
    
    def __init__(self, user_id: str = "default_user"):
        """
        Initialize the Health & Wellness Coach system
        
        Args:
            user_id: Unique identifier for the user session
        """
        self.user_id = user_id
        self.session_id = f"session_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize memory manager for long-term memory
        self.memory_manager = MemoryManager()
        
        # Initialize individual agents (multi-agent system)
        self.wellness_agent = WellnessAgent(
            session_id=self.session_id,
            memory_manager=self.memory_manager
        )
        
        self.nutrition_agent = NutritionAgent(
            session_id=self.session_id,
            memory_manager=self.memory_manager
        )
        
        self.exercise_agent = ExerciseAgent(
            session_id=self.session_id,
            memory_manager=self.memory_manager
        )
        
        print(f"✅ Initialized Health & Wellness Coach for user: {user_id}")
        print(f"📋 Session ID: {self.session_id}")
    
    def start_session(self) -> Dict[str, Any]:
        """
        Start a new wellness coaching session
        
        Returns:
            Dictionary containing session information
        """
        print(f"🚀 Starting new wellness session: {self.session_id}")
        
        # Load user's historical data from memory
        user_data = self.memory_manager.load_user_data(self.user_id)
        
        # If new user, initialize with default goals
        if not user_data:
            user_data = self._initialize_new_user()
            self.memory_manager.save_user_data(self.user_id, user_data)
            print(f"👤 Created new user profile: {self.user_id}")
        else:
            print(f"👤 Welcome back, {self.user_id}!")
        
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "user_data": user_data,
            "timestamp": datetime.now().isoformat()
        }
    
    def _initialize_new_user(self) -> Dict[str, Any]:
        """Initialize data structure for a new user"""
        return {
            "user_id": self.user_id,
            "created_at": datetime.now().isoformat(),
            "goals": {
                "calorie_goal": Config.DEFAULT_CALORIE_GOAL,
                "water_goal": Config.DEFAULT_WATER_GOAL,
                "exercise_goal": Config.DEFAULT_EXERCISE_GOAL,
                "weight_goal": None,
                "sleep_goal": 8  # hours per night
            },
            "daily_logs": {},
            "achievements": [],
            "preferences": {
                "dietary_restrictions": [],
                "favorite_foods": [],
                "exercise_preferences": []
            }
        }
    
    def process_daily_checkin(self, user_input: str) -> Dict[str, Any]:
        """
        Process a daily check-in from the user using sequential agents
        
        Args:
            user_input: User's description of their day, meals, exercise, etc.
            
        Returns:
            Comprehensive wellness report with recommendations
        """
        print(f"\n📝 Processing your daily check-in...")
        
        # Step 1: Wellness Agent analyzes overall state (Sequential Agent Flow)
        print("  🤖 Wellness Agent analyzing your mood and energy...")
        wellness_analysis = self.wellness_agent.analyze_daily_input(user_input)
        
        # Step 2: Nutrition Agent provides meal insights
        print("  🍎 Nutrition Agent analyzing your meals...")
        nutrition_insights = self.nutrition_agent.analyze_nutrition(user_input)
        
        # Step 3: Exercise Agent provides fitness insights
        print("  💪 Exercise Agent analyzing your activity...")
        exercise_insights = self.exercise_agent.analyze_exercise(user_input)
        
        # Step 4: Generate comprehensive report
        report = self._generate_wellness_report(
            wellness_analysis,
            nutrition_insights,
            exercise_insights
        )
        
        # Save to memory
        self._update_daily_log(report)
        
        print("✅ Analysis complete!")
        return report
    
    def _generate_wellness_report(self, wellness_data, nutrition_data, exercise_data):
        """Generate a comprehensive wellness report"""
        report = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "summary": wellness_data.get("summary", ""),
            "mood_score": wellness_data.get("mood_score", 5),
            "energy_level": wellness_data.get("energy_level", 5),
            "nutrition": {
                "calorie_estimate": nutrition_data.get("calorie_estimate", 0),
                "meal_quality": nutrition_data.get("meal_quality", "unknown"),
                "foods_identified": nutrition_data.get("foods_identified", []),
                "recommendations": nutrition_data.get("recommendations", [])
            },
            "exercise": {
                "exercises_identified": exercise_data.get("exercises_identified", []),
                "minutes_estimate": exercise_data.get("minutes_estimate", 0),
                "intensity": exercise_data.get("intensity", "moderate"),
                "calories_burned": exercise_data.get("calories_burned", 0),
                "recommendations": exercise_data.get("recommendations", [])
            },
            "overall_recommendations": self._combine_recommendations(
                wellness_data.get("recommendations", []),
                nutrition_data.get("recommendations", []),
                exercise_data.get("recommendations", [])
            ),
            "motivational_message": self._generate_motivational_message(
                wellness_data.get("mood_score", 5)
            )
        }
        
        return report
    
    def _combine_recommendations(self, wellness_recs, nutrition_recs, exercise_recs):
        """Combine recommendations from all agents"""
        all_recommendations = []
        
        # Add priority to recommendations
        if wellness_recs:
            all_recommendations.extend([{"type": "wellness", "text": rec} for rec in wellness_recs])
        if nutrition_recs:
            all_recommendations.extend([{"type": "nutrition", "text": rec} for rec in nutrition_recs])
        if exercise_recs:
            all_recommendations.extend([{"type": "exercise", "text": rec} for rec in exercise_recs])
        
        # Limit to top 5 recommendations
        return all_recommendations[:5]
    
    def _generate_motivational_message(self, mood_score: int) -> str:
        """Generate a motivational message based on mood score"""
        messages = {
            10: "Absolutely phenomenal! You're crushing it! 🌟🌟🌟",
            9: "Incredible work today! You're an inspiration! 🌟🌟",
            8: "Fantastic job! Your positive energy is contagious! 🌟",
            7: "Great work! You're making excellent progress! 👍",
            6: "Good job today! Every step forward counts! 👏",
            5: "You're doing well! Keep up the good work! 💪",
            4: "Hang in there! Tomorrow is a new opportunity! 🌈",
            3: "Remember to be kind to yourself. Progress takes time. 🤗",
            2: "It's okay to have tough days. You're stronger than you think. 💖",
            1: "Sending positive vibes your way. You've got this! 🌻"
        }
        
        # Get the closest message
        for score in sorted(messages.keys(), reverse=True):
            if mood_score >= score:
                return messages[score]
        return "Keep moving forward! 🚀"
    
    def _update_daily_log(self, report: Dict[str, Any]):
        """Update the daily log in memory"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        user_data = self.memory_manager.load_user_data(self.user_id)
        if not user_data:
            user_data = self._initialize_new_user()
        
        user_data["daily_logs"][today] = report
        
        # Check for achievements
        new_achievements = self._check_achievements(user_data, report)
        if new_achievements:
            report["achievements_unlocked"] = new_achievements
        
        self.memory_manager.save_user_data(self.user_id, user_data)
    
    def _check_achievements(self, user_data: Dict[str, Any], report: Dict[str, Any]):
        """Check and award achievements based on user progress"""
        achievements = user_data.get("achievements", [])
        today = datetime.now().strftime("%Y-%m-%d")
        new_achievements = []
        
        # Get existing achievement names
        existing_names = [a.get("name") for a in achievements]
        
        # Check for consistency achievement
        daily_logs = user_data.get("daily_logs", {})
        log_dates = sorted(daily_logs.keys())
        
        # Check for 3-day streak (consecutive days)
        streak_count = 1
        for i in range(1, min(3, len(log_dates))):
            prev_date = datetime.strptime(log_dates[-i], "%Y-%m-%d")
            curr_date = datetime.strptime(log_dates[-(i+1)], "%Y-%m-%d")
            if (prev_date - curr_date).days == 1:
                streak_count += 1
            else:
                break
        
        if streak_count >= 3 and "3_day_streak" not in existing_names:
            new_achievements.append({
                "name": "3_day_streak",
                "description": f"Logged wellness for {streak_count} consecutive days",
                "earned_date": today,
                "icon": "🔥"
            })
        
        # Check for exercise achievement (only award once per day)
        exercise_minutes = report.get("exercise", {}).get("minutes_estimate", 0)
        if exercise_minutes >= 30:
            # Check if we already awarded exercise achievement today
            today_exercise_achievements = [
                a for a in achievements 
                if a.get("name") == "daily_exercise" and a.get("earned_date") == today
            ]
            if not today_exercise_achievements:
                new_achievements.append({
                    "name": "daily_exercise",
                    "description": "Completed 30+ minutes of exercise",
                    "earned_date": today,
                    "icon": "💪"
                })
        
        # Check for healthy eating achievement (only once per day)
        meal_quality = report.get("nutrition", {}).get("meal_quality", "")
        if meal_quality == "good":
            today_eating_achievements = [
                a for a in achievements 
                if a.get("name") == "healthy_eating" and a.get("earned_date") == today
            ]
            if not today_eating_achievements:
                new_achievements.append({
                    "name": "healthy_eating",
                    "description": "Made healthy food choices",
                    "earned_date": today,
                    "icon": "🍎"
                })
        
        # Check for hydration achievement
        user_input_lower = ""  # We don't have the original input here
        # Instead, check if hydration is mentioned in recommendations
        recommendations = []
        for rec in report.get("overall_recommendations", []):
            recommendations.append(rec.get("text", "").lower())
        
        if any("water" in rec or "hydrat" in rec for rec in recommendations):
            today_hydration_achievements = [
                a for a in achievements 
                if a.get("name") == "hydration_champ" and a.get("earned_date") == today
            ]
            if not today_hydration_achievements:
                new_achievements.append({
                    "name": "hydration_champ",
                    "description": "Focused on staying hydrated",
                    "earned_date": today,
                    "icon": "💧"
                })
        
        # Add new achievements to user data
        if new_achievements:
            achievements.extend(new_achievements)
            user_data["achievements"] = achievements
        
        return new_achievements
    
    def get_wellness_trends(self):
        """Get wellness trends from memory"""
        trends = self.memory_manager.get_user_trends(self.user_id)
        return trends
    
    def get_achievements(self):
        """Get user achievements"""
        user_data = self.memory_manager.load_user_data(self.user_id)
        if user_data:
            return user_data.get("achievements", [])
        return []
    
    def display_report(self, report: Dict[str, Any]):
        """Display the wellness report in a formatted way"""
        print("\n" + "="*60)
        print("📊 WELLNESS REPORT")
        print("="*60)
        
        # Display mood and energy
        mood_score = report.get('mood_score', 5)
        mood_emoji = "😊" if mood_score >= 7 else "😐" if mood_score >= 5 else "😔"
        print(f"\n{mood_emoji} MOOD & ENERGY:")
        print(f"   Mood Score: {mood_score}/10")
        print(f"   Energy Level: {report.get('energy_level', 5)}/10")
        print(f"   Summary: {report.get('summary', '')}")
        
        # Display nutrition
        nutrition = report.get('nutrition', {})
        print(f"\n🍎 NUTRITION:")
        print(f"   Estimated Calories: {nutrition.get('calorie_estimate', 0)}")
        print(f"   Meal Quality: {nutrition.get('meal_quality', 'unknown').upper()}")
        if nutrition.get('foods_identified'):
            print(f"   Foods Identified: {', '.join(nutrition.get('foods_identified', []))}")
        
        # Display exercise
        exercise = report.get('exercise', {})
        print(f"\n💪 EXERCISE:")
        print(f"   Minutes Active: {exercise.get('minutes_estimate', 0)}")
        print(f"   Intensity: {exercise.get('intensity', 'moderate').upper()}")
        print(f"   Calories Burned: ~{exercise.get('calories_burned', 0)}")
        if exercise.get('exercises_identified'):
            ex_names = [ex.get('name', 'unknown') for ex in exercise.get('exercises_identified', [])]
            print(f"   Exercises: {', '.join(ex_names)}")
        
        # Display recommendations
        print(f"\n📋 PERSONALIZED RECOMMENDATIONS:")
        recommendations = report.get('overall_recommendations', [])
        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                emoji = "🧠" if rec['type'] == 'wellness' else "🍎" if rec['type'] == 'nutrition' else "💪"
                print(f"   {i}. {emoji} {rec['text']}")
        else:
            print("   No specific recommendations today. Keep up the good work!")
        
        # Display motivational message
        print(f"\n💌 {report.get('motivational_message', '')}")
        
        # Display new achievements
        if report.get('achievements_unlocked'):
            print(f"\n🏆 NEW ACHIEVEMENTS UNLOCKED!")
            for ach in report.get('achievements_unlocked', []):
                print(f"   {ach.get('icon', '🎉')} {ach.get('description')}")
        
        print("\n" + "="*60)
    
    def display_trends(self):
        """Display wellness trends"""
        trends = self.get_wellness_trends()
        
        print("\n" + "="*60)
        print("📈 WELLNESS TRENDS")
        print("="*60)
        
        if trends.get('message'):
            print(f"\n{trends['message']}")
        else:
            print(f"\n📊 Based on {trends.get('total_logs_analyzed', 0)} daily check-ins:")
            print(f"   Average Mood: {trends.get('average_mood', 0):.1f}/10")
            print(f"   Average Exercise: {trends.get('average_exercise_minutes', 0):.0f} min/day")
            print(f"   Mood Trend: {trends.get('mood_trend', 'stable').upper()}")
            print(f"   Consistency Score: {trends.get('consistency_score', 0)}%")
        
        print("\n" + "="*60)
    
    def display_achievements(self):
        """Display user achievements"""
        achievements = self.get_achievements()
        
        print("\n" + "="*60)
        print("🏆 YOUR ACHIEVEMENTS")
        print("="*60)
        
        if not achievements:
            print("\nNo achievements yet. Keep checking in daily to unlock achievements!")
        else:
            print(f"\nYou've unlocked {len(achievements)} achievement(s):")
            for i, ach in enumerate(reversed(achievements[-10:]), 1):  # Show last 10
                print(f"\n   {ach.get('icon', '🏅')} {ach.get('description')}")
                print(f"      Earned: {ach.get('earned_date', 'Recently')}")
        
        print("\n" + "="*60)
    
    def interactive_mode(self):
        """Run in interactive mode for user input"""
        print("\n" + "="*60)
        print("💬 INTERACTIVE WELLNESS CHECK-IN")
        print("="*60)
        
        print("\nWelcome to your personal Health & Wellness Coach!")
        print("I'm here to help you track your wellness journey.")
        
        while True:
            print("\n" + "-"*40)
            print("What would you like to do?")
            print("1. 📝 Daily check-in")
            print("2. 📈 View wellness trends")
            print("3. 🏆 View achievements")
            print("4. 🚪 Exit")
            print("-"*40)
            
            try:
                choice = input("\nEnter your choice (1-4): ").strip()
                
                if choice == '1':
                    print("\n" + "="*40)
                    print("DAILY CHECK-IN")
                    print("="*40)
                    print("\nTell me about your day:")
                    print("• What did you eat?")
                    print("• Did you exercise?")
                    print("• How are you feeling?")
                    print("• Anything else about your wellness?")
                    print("\nExample: 'I had oatmeal for breakfast, went for a 30-minute walk, feeling good'")
                    
                    user_input = input("\n📝 Your check-in: ").strip()
                    
                    if user_input.lower() in ['quit', 'exit', 'cancel']:
                        print("Returning to main menu...")
                        continue
                    elif not user_input:
                        print("Please enter something about your day!")
                        continue
                    
                    # Process the check-in
                    report = self.process_daily_checkin(user_input)
                    
                    # Display the report
                    self.display_report(report)
                    
                elif choice == '2':
                    self.display_trends()
                    
                elif choice == '3':
                    self.display_achievements()
                    
                elif choice == '4':
                    print("\n" + "="*40)
                    print("👋 THANK YOU FOR USING HEALTH & WELLNESS COACH!")
                    print("Keep up the great work on your wellness journey! 💪")
                    print("="*40)
                    break
                    
                else:
                    print("Please enter a number between 1 and 4.")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye! Stay well!")
                break
            except Exception as e:
                print(f"\n⚠️  An error occurred: {e}")
                print("Please try again.")

def main():
    """Main function to run the Health & Wellness Coach"""
    print("\n" + "="*60)
    print("🤖 HEALTH & WELLNESS COACH AGENT 🤖")
    print("="*60)
    print("A Multi-Agent System for Personalized Wellness Tracking")
    print()
    
    if Config.DEMO_MODE:
        print("⚠️  RUNNING IN DEMO MODE")
        print("   Using mock responses for wellness analysis")
        print("   To use Gemini API, update .env file with your API key")
        print()
    else:
        print("✅ Using Gemini API for enhanced analysis")
        print()
    
    # Initialize the coach
    try:
        coach = HealthWellnessCoach(user_id="user_001")
        
        # Start session
        session_info = coach.start_session()
        
        # Run in interactive mode
        coach.interactive_mode()
        
    except Exception as e:
        print(f"\n❌ Error initializing the coach: {e}")
        print("Please check your configuration and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()