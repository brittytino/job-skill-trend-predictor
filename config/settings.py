"""
Application Settings and Configuration
"""

import os
from pathlib import Path

# Project Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
MODELS_DIR = DATA_DIR / 'models'

# Data Collection Settings
MAX_JOBS_PER_PORTAL = 500
REQUEST_TIMEOUT = 30
REQUEST_DELAY = 2  # seconds between requests

# Data Processing
MIN_SKILL_FREQUENCY = 5
TIME_WINDOW_YEARS = 5

# Model Settings
TEST_SIZE = 0.2
RANDOM_STATE = 42
FORECAST_YEARS = 3
MODEL_NAME = 'skill_trend_model.pkl'
SCALER_NAME = 'feature_scaler.pkl'

# Skill Categories
SKILL_CATEGORIES = {
    'programming': ['python', 'java', 'javascript', 'typescript', 'rust', 'go', 'c++', 'c#', 'php', 'ruby'],
    'web_development': ['react', 'vue', 'angular', 'node.js', 'django', 'flask', 'html', 'css', 'next.js'],
    'data_science': ['machine learning', 'deep learning', 'data analysis', 'sql', 'tableau', 'power bi', 'tensorflow', 'pytorch'],
    'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins'],
    'mobile': ['android', 'ios', 'flutter', 'react native', 'swift', 'kotlin'],
    'soft_skills': ['communication', 'leadership', 'problem solving', 'teamwork', 'project management']
}

# UI Settings
APP_TITLE = "Skill Trend Predictor"
PAGE_ICON = "📊"
LAYOUT = "wide"

# Sample Data Settings (for demo/testing)
GENERATE_SAMPLE_DATA = True
SAMPLE_DATA_POINTS = 1000
