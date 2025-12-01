# utils/memory_manager.py
"""
Memory Manager for long-term storage of user wellness data
Implements session state management and context compaction
"""

import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import os

from config import Config

logger = logging.getLogger(__name__)

class MemoryManager:
    """
    Manages long-term memory storage for user wellness data
    Implements context compaction to manage memory size
    """
    
    def __init__(self):
        """Initialize the Memory Manager"""
        self.memory_file = Config.MEMORY_FILE
        self._ensure_memory_file()
        
    def _ensure_memory_file(self):
        """Ensure the memory file exists with proper structure"""
        if not os.path.exists(self.memory_file):
            with open(self.memory_file, 'w') as f:
                json.dump({"users": {}}, f, indent=2)
            logger.info(f"Created new memory file: {self.memory_file}")
    
    def load_user_data(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Load user data from memory
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            User data dictionary or None if not found
        """
        try:
            with open(self.memory_file, 'r') as f:
                data = json.load(f)
            
            user_data = data.get("users", {}).get(user_id)
            
            if user_data:
                # Compact old logs (keep only last 30 days)
                user_data = self._compact_context(user_data)
                logger.info(f"Loaded data for user: {user_id}")
                return user_data
            else:
                logger.info(f"No existing data for user: {user_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error loading user data: {e}")
            return None
    
    def save_user_data(self, user_id: str, user_data: Dict[str, Any]):
        """
        Save user data to memory
        
        Args:
            user_id: Unique user identifier
            user_data: User data to save
        """
        try:
            with open(self.memory_file, 'r') as f:
                data = json.load(f)
            
            # Update user data
            if "users" not in data:
                data["users"] = {}
            
            data["users"][user_id] = user_data
            
            # Compact context before saving
            data["users"][user_id] = self._compact_context(user_data)
            
            # Save to file
            with open(self.memory_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Saved data for user: {user_id}")
            
        except Exception as e:
            logger.error(f"Error saving user data: {e}")
    
    def _compact_context(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compact context by removing old logs and summarizing trends
        
        Args:
            user_data: Original user data
            
        Returns:
            Compacted user data
        """
        if "daily_logs" not in user_data:
            return user_data
        
        daily_logs = user_data["daily_logs"]
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        # Keep only logs from last 30 days
        compacted_logs = {}
        for date_str, log in daily_logs.items():
            try:
                log_date = datetime.fromisoformat(date_str)
                if log_date >= thirty_days_ago:
                    compacted_logs[date_str] = log
            except (ValueError, TypeError):
                # Keep logs with invalid dates (shouldn't happen)
                compacted_logs[date_str] = log
        
        # Generate summary of older logs
        older_logs_count = len(daily_logs) - len(compacted_logs)
        if older_logs_count > 0:
            if "historical_summary" not in user_data:
                user_data["historical_summary"] = {}
            
            user_data["historical_summary"]["logs_archived"] = older_logs_count
            user_data["historical_summary"]["last_compacted"] = datetime.now().isoformat()
        
        user_data["daily_logs"] = compacted_logs
        
        # Limit achievements to most recent 20
        if "achievements" in user_data and len(user_data["achievements"]) > 20:
            user_data["achievements"] = user_data["achievements"][-20:]
        
        return user_data
    
    def get_user_trends(self, user_id: str) -> Dict[str, Any]:
        """
        Analyze trends from user's historical data
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            Dictionary containing wellness trends
        """
        user_data = self.load_user_data(user_id)
        if not user_data or "daily_logs" not in user_data:
            return {"message": "Insufficient data for trend analysis"}
        
        daily_logs = user_data["daily_logs"]
        
        if len(daily_logs) < 3:
            return {"message": "More data needed for meaningful trends"}
        
        # Calculate average mood
        mood_scores = []
        exercise_minutes = []
        
        for log in daily_logs.values():
            if isinstance(log, dict):
                mood_scores.append(log.get("mood_score", 5))
                
                exercise_data = log.get("exercise", {})
                if isinstance(exercise_data, dict):
                    exercise_minutes.append(exercise_data.get("minutes_estimate", 0))
        
        avg_mood = sum(mood_scores) / len(mood_scores) if mood_scores else 5
        avg_exercise = sum(exercise_minutes) / len(exercise_minutes) if exercise_minutes else 0
        
        # Determine trend direction
        recent_moods = mood_scores[-7:] if len(mood_scores) >= 7 else mood_scores
        if len(recent_moods) >= 2:
            mood_trend = "improving" if recent_moods[-1] > recent_moods[0] else "declining" if recent_moods[-1] < recent_moods[0] else "stable"
        else:
            mood_trend = "stable"
        
        return {
            "average_mood": round(avg_mood, 1),
            "average_exercise_minutes": round(avg_exercise, 1),
            "mood_trend": mood_trend,
            "total_logs_analyzed": len(daily_logs),
            "consistency_score": self._calculate_consistency(daily_logs)
        }
    
    def _calculate_consistency(self, daily_logs: Dict[str, Any]) -> int:
        """
        Calculate consistency score based on logging frequency
        
        Args:
            daily_logs: Dictionary of daily logs
            
        Returns:
            Consistency score (0-100)
        """
        if not daily_logs:
            return 0
        
        # Count logs from last 7 days
        recent_logs = 0
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            if date in daily_logs:
                recent_logs += 1
        
        return int((recent_logs / 7) * 100)