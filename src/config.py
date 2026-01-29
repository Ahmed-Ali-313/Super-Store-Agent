"""
Configuration for SuperStore Agent.

Environment variables are loaded from .env file.
Supports both OpenAI and Gemini API configurations.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""
    
    # ==========================================================================
    # ACTIVE CONFIGURATION: GEMINI (Using OpenAI-compatible endpoint)
    # ==========================================================================
    # Get your API key from: https://aistudio.google.com/app/apikey
    
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    # ==========================================================================
    # ALTERNATIVE CONFIGURATION: OPENAI (Commented out)
    # ==========================================================================
    # To switch to OpenAI:
    # 1. Comment out the Gemini configuration above
    # 2. Uncomment the OpenAI configuration below
    # 3. Add OPENAI_API_KEY to your .env file
    # 4. Update src/agents/customer.py and src/agents/admin.py to use OPENAI config
    #
    # Get your API key from: https://platform.openai.com/api-keys
    # Popular models: gpt-4o, gpt-4o-mini, gpt-3.5-turbo
    #
    # OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    # OPENAI_BASE_URL = "https://api.openai.com/v1"
    # OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # ==========================================================================
    # Database Configuration
    # ==========================================================================
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "superstore_db")
    
    # ==========================================================================
    # JWT Configuration
    # ==========================================================================
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRE_HOURS = 24
    
    @property
    def DATABASE_URL(self) -> str:
        """Build MySQL connection URL."""
        return f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"


config = Config()