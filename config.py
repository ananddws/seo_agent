import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # AI Studio Configuration
    AI_STUDIO_API_KEY = os.getenv("AI_STUDIO_API_KEY")
    AI_STUDIO_MODEL = os.getenv("AI_STUDIO_MODEL", "gemini-2.5-flash")
    
    # SEO Analysis Configuration
    MAX_RETRIES = 3
    REQUEST_TIMEOUT = 30
    
    # Excel Configuration
    EXCEL_FILENAME = "seo_analysis_report.xlsx"
    
    # Validation Configuration
    REQUIRED_SEO_FIELDS = [
        "technical_seo_analysis",
        "onpage_seo_analysis",
        "recommendations",
        "score"
    ]
    
    # Input Processing
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    SUPPORTED_EXTENSIONS = ['.html', '.htm', '.php', '.asp', '.aspx']
    
    @classmethod
    def validate_config(cls):
        """Validate required configuration"""
        if not cls.AI_STUDIO_API_KEY:
            raise ValueError("AI_STUDIO_API_KEY is required")
        return True
