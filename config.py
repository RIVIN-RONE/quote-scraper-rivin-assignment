"""
Configuration module for managing application settings and credentials.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class."""
    
    # Website credentials
    QUOTES_USERNAME: str = os.getenv("QUOTES_USERNAME", "")
    QUOTES_PASSWORD: str = os.getenv("QUOTES_PASSWORD", "")
    QUOTES_URL: str = os.getenv("QUOTES_URL", "https://quotes.toscrape.com")
    
    # File paths
    BASE_DIR: Path = Path(__file__).parent
    QUOTES_FILE: Path = BASE_DIR / "quotes.json"
    SCREENSHOTS_DIR: Path = BASE_DIR / "screenshots"
    
    # Scraping settings
    MAX_LOGIN_RETRIES: int = 3
    BROWSER_HEADLESS: bool = True
    PAGE_TIMEOUT: int = 30000  # milliseconds
    
    # FastAPI settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    @classmethod
    def validate(cls) -> None:
        """Validate that required configuration is present."""
        if not cls.QUOTES_USERNAME or not cls.QUOTES_PASSWORD:
            raise ValueError(
                "Missing credentials! Please set QUOTES_USERNAME and QUOTES_PASSWORD "
                "in your .env file or environment variables."
            )
        
        # Ensure screenshots directory exists
        cls.SCREENSHOTS_DIR.mkdir(exist_ok=True)


# Validate config on import
Config.validate()
