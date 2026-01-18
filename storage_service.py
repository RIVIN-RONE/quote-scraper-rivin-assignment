"""
Storage service for persisting quotes to JSON file.
"""
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
from models import Quote


logger = logging.getLogger(__name__)


class StorageService:
    """Handles persistence of quotes to JSON file."""
    
    def __init__(self, filepath: Path):
        self.filepath = filepath
        self._cached_at: Optional[str] = None
    
    def save_quotes(self, quotes: List[Quote]) -> None:
        """
        Save quotes to JSON file.
        
        Args:
            quotes: List of Quote objects to save
        """
        try:
            # Convert quotes to dictionaries
            quotes_data = [quote.model_dump() for quote in quotes]
            
            # Write to file with pretty formatting
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(quotes_data, f, indent=2, ensure_ascii=False)
            
            # Update cached timestamp
            self._cached_at = datetime.now(timezone.utc).isoformat()
            
            logger.info(f"Saved {len(quotes)} quotes to {self.filepath}")
        except Exception as e:
            logger.error(f"Failed to save quotes to file: {e}")
            raise
    
    def load_quotes(self) -> List[Quote]:
        """
        Load quotes from JSON file.
        
        Returns:
            List[Quote]: List of loaded quotes
            
        Raises:
            FileNotFoundError: If quotes file doesn't exist
        """
        try:
            if not self.filepath.exists():
                raise FileNotFoundError(f"Quotes file not found: {self.filepath}")
            
            with open(self.filepath, 'r', encoding='utf-8') as f:
                quotes_data = json.load(f)
            
            quotes = [Quote(**quote_dict) for quote_dict in quotes_data]
            
            # Set cached timestamp from file modification time
            if not self._cached_at:
                mtime = self.filepath.stat().st_mtime
                self._cached_at = datetime.fromtimestamp(mtime, tz=timezone.utc).isoformat()
            
            logger.info(f"Loaded {len(quotes)} quotes from {self.filepath}")
            return quotes
        except FileNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Failed to load quotes from file: {e}")
            raise
    
    def file_exists(self) -> bool:
        """
        Check if the quotes file exists.
        
        Returns:
            bool: True if file exists, False otherwise
        """
        return self.filepath.exists()
    
    def get_cached_at(self) -> Optional[str]:
        """
        Get the timestamp when quotes were cached.
        
        Returns:
            Optional[str]: ISO 8601 timestamp or None
        """
        return self._cached_at
    
    def set_cached_at(self, timestamp: str) -> None:
        """
        Set the cached timestamp.
        
        Args:
            timestamp: ISO 8601 timestamp string
        """
        self._cached_at = timestamp
