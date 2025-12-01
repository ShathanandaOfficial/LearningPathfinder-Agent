# config.py
"""
Configuration file for the Health & Wellness Coach Agent
Contains API keys and configuration settings
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the agent system"""
    
    # Gemini API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "demo_mode")
    
    # Agent Configuration
    MODEL_NAME = "gemini-2.0-flash-exp"  # Using Gemini Flash for speed
    
    # Demo mode flag
    DEMO_MODE = GEMINI_API_KEY == "demo_mode"
    
    # Session Configuration
    SESSION_TIMEOUT = 3600  # 1 hour session timeout
    
    # File paths
    DATA_DIR = "data"
    MEMORY_FILE = os.path.join(DATA_DIR, "user_memory.json")
    
    # Health parameters
    DEFAULT_CALORIE_GOAL = 2000
    DEFAULT_WATER_GOAL = 8  # glasses per day
    DEFAULT_EXERCISE_GOAL = 30  # minutes per day

# Create data directory if it doesn't exist
if not os.path.exists(Config.DATA_DIR):
    os.makedirs(Config.DATA_DIR)


