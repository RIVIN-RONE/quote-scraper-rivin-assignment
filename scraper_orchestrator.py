"""
Orchestrator for coordinating the entire scraping workflow.
"""
import logging
from datetime import datetime, timezone
from typing import List
from browser_manager import BrowserManager
from login_service import LoginService
from quote_scraper import QuoteScraper
from storage_service import StorageService
from models import Quote
from config import Config


logger = logging.getLogger(__name__)


class ScraperOrchestrator:
    """
    Orchestrates the complete scraping workflow:
    browser management, login, scraping, and storage.
    """
    
    def __init__(self, storage_service: StorageService):
        self.storage_service = storage_service
    
    def run_scrape(self) -> List[Quote]:
        """
        Execute the complete scraping workflow with error handling.
        
        Returns:
            List[Quote]: List of scraped quotes
            
        Raises:
            Exception: If scraping fails after all retry attempts
        """
        browser_manager = BrowserManager()
        
        try:
            # Use context manager to ensure browser cleanup
            with browser_manager:
                page = browser_manager.get_page()
                
                # Step 1: Login
                login_service = LoginService(page)
                login_successful = login_service.login(
                    username=Config.QUOTES_USERNAME,
                    password=Config.QUOTES_PASSWORD
                )
                
                if not login_successful:
                    # Take screenshot on login failure
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    browser_manager.take_screenshot(f"login_failed_{timestamp}.png")
                    raise Exception("Login failed after all retry attempts")
                
                # Step 2: Scrape quotes
                scraper = QuoteScraper(page)
                quotes = scraper.scrape_first_page()
                
                if not quotes:
                    logger.warning("No quotes were scraped")
                
                # Step 3: Save to storage
                self.storage_service.save_quotes(quotes)
                
                # Update cached timestamp
                cached_at = datetime.now(timezone.utc).isoformat()
                self.storage_service.set_cached_at(cached_at)
                
                logger.info(f"Scraping completed successfully: {len(quotes)} quotes")
                return quotes
                
        except Exception as e:
            logger.error(f"Scraping failed: {e}")
            
            # Attempt to take error screenshot
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                browser_manager.take_screenshot(f"error_{timestamp}.png")
            except Exception as screenshot_error:
                logger.error(f"Failed to take error screenshot: {screenshot_error}")
            
            raise
