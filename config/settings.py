import os
from dotenv import load_dotenv

load_dotenv()

# Browser Settings
CHROME_DRIVER_PATH = None  # Will use webdriver-manager
HEADLESS_MODE = False
IMPLICIT_WAIT = 10
PAGE_LOAD_TIMEOUT = 30

# Social Media Credentials (gunakan .env file untuk keamanan)
TWITTER_USERNAME = os.getenv('TWITTER_USERNAME', '')
TWITTER_PASSWORD = os.getenv('TWITTER_PASSWORD', '')

FACEBOOK_EMAIL = os.getenv('FACEBOOK_EMAIL', '')
FACEBOOK_PASSWORD = os.getenv('FACEBOOK_PASSWORD', '')

INSTAGRAM_USERNAME = os.getenv('INSTAGRAM_USERNAME', '')
INSTAGRAM_PASSWORD = os.getenv('INSTAGRAM_PASSWORD', '')

TIKTOK_USERNAME = os.getenv('TIKTOK_USERNAME', '')
TIKTOK_PASSWORD = os.getenv('TIKTOK_PASSWORD', '')

# Crawling Settings
MAX_SCROLL_ATTEMPTS = 5
SCROLL_PAUSE_TIME = 2
MAX_POSTS_PER_SESSION = 100

# Data Storage
DATA_RAW_PATH = 'data/raw/'
DATA_PROCESSED_PATH = 'data/processed/'
LOGS_PATH = 'logs/'

# Database Settings (optional)
USE_DATABASE = False
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
DATABASE_NAME = 'social_media_data'

# Analysis Settings
SENTIMENT_LANGUAGE = 'indonesian'  # atau 'english'
MIN_WORD_FREQUENCY = 5
TOP_WORDS_COUNT = 50