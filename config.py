import os
from dotenv import load_dotenv

load_dotenv()

# API Keys

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

# App Settings
SUBREDDIT_NAME = "confessions"
MIN_STORY_LENGTH = 300
MAX_STORY_LENGTH = 1000

# Voice Settings
ELEVENLABS_VOICE_ID = "FGY2WhTYpPnrIDTdsKH5" 