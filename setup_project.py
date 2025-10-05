"""
Script untuk setup project Social Media Crawler
Jalankan script ini pertama kali setelah clone/download project
"""

import os
import sys

def create_directory_structure():
    """Buat struktur folder yang diperlukan"""
    directories = [
        'config',
        'crawlers',
        'analysis',
        'utils',
        'data',
        'data/raw',
        'data/processed',
        'logs'
    ]
    
    print("Creating directory structure...")
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"  ✓ {directory}/")
    print()

def create_init_files():
    """Buat file __init__.py di setiap package"""
    packages = {
        'config/__init__.py': '"""\nConfiguration package\n"""',
        'crawlers/__init__.py': '''"""
Crawlers package
"""
from .twitter_crawler import TwitterCrawler
from .facebook_crawler import FacebookCrawler
from .instagram_crawler import InstagramCrawler
from .tiktok_crawler import TikTokCrawler

__all__ = ['TwitterCrawler', 'FacebookCrawler', 'InstagramCrawler', 'TikTokCrawler']
''',
        'analysis/__init__.py': '''"""
Analysis package
"""
from .sentiment_analyzer import SentimentAnalyzer
from .word_frequency import WordFrequencyAnalyzer
from .trend_analyzer import TrendAnalyzer

__all__ = ['SentimentAnalyzer', 'WordFrequencyAnalyzer', 'TrendAnalyzer']
''',
        'utils/__init__.py': '"""\nUtilities package\n"""'
    }
    
    print("Creating __init__.py files...")
    for filepath, content in packages.items():
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  ✓ {filepath}")
    print()

def create_env_file():
    """Buat file .env dari template jika belum ada"""
    if os.path.exists('.env'):
        print(".env file already exists. Skipping...")
        return
    
    env_template = """# Social Media Credentials
# Isi dengan credentials Anda

# Twitter
TWITTER_USERNAME=your_twitter_username
TWITTER_PASSWORD=your_twitter_password

# Facebook
FACEBOOK_EMAIL=your_facebook_email@example.com
FACEBOOK_PASSWORD=your_facebook_password

# Instagram
INSTAGRAM_USERNAME=your_instagram_username
INSTAGRAM_PASSWORD=your_instagram_password

# TikTok (optional)
TIKTOK_USERNAME=your_tiktok_username
TIKTOK_PASSWORD=your_tiktok_password

# Database (optional)
MONGODB_URI=mongodb://localhost:27017/
"""
    
    print("Creating .env file...")
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(env_template)
    print("  ✓ .env file created")
    print("  ⚠️  PENTING: Edit file .env dan isi dengan credentials Anda!")
    print()

def create_gitignore():
    """Buat file .gitignore jika belum ada"""
    if os.path.exists('.gitignore'):
        print(".gitignore file already exists. Skipping...")
        return
    
    gitignore_content = """# Environment variables
.env

# Python
__pycache__/
*.py[cod]
*$py.class

# Virtual Environment
venv/
ENV/
env/

# Data files
data/raw/*.csv
data/processed/*.csv
*.png

# Logs
logs/*.log

# IDE
.vscode/
.idea/

# OS
.DS_Store
"""
    
    print("Creating .gitignore file...")
    with open('.gitignore', 'w', encoding='utf-8') as f:
        f.write(gitignore_content)
    print("  ✓ .gitignore file created")
    print()

def check_python_version():
    """Cek versi Python"""
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("  ⚠️  WARNING: Python 3.7+ is recommended")
    else:
        print("  ✓ Python version is compatible")
    print()

def main():
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║     SOCIAL MEDIA CRAWLER - PROJECT SETUP                ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Check Python version
    check_python_version()
    
    # Create directory structure
    create_directory_structure()
    
    # Create __init__.py files
    create_init_files()
    
    # Create .env file
    create_env_file()
    
    # Create .gitignore
    create_gitignore()
    
    print("=" * 60)
    print("Setup completed successfully! ✓")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Install dependencies:")
    print("   pip install -r requirements.txt")
    print()
    print("2. Edit .env file and add your credentials")
    print()
    print("3. Run the main program:")
    print("   python main.py")
    print()

if __name__ == "__main__":
    main()