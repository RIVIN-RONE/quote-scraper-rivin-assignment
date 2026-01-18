"""
Browser management module for Playwright browser lifecycle.
"""
import logging
from typing import Optional
from playwright.sync_api import Browser, Page, Playwright, sync_playwright
from config import Config
import nest_asyncio


# Allow nested event loops (for FastAPI + Playwright sync)
try:
    nest_asyncio.apply()
except:
    pass  # If nest_asyncio not available, continue anyway


logger = logging.getLogger(__name__)


class BrowserManager:
    """Manages browser lifecycle and page creation."""
    
    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
    
    def __enter__(self):
        """Context manager entry - initialize browser."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensure cleanup."""
        self.close()
        return False
    
    def start(self) -> Page:
        """
        Start the browser and create a new page.
        
        Returns:
            Page: Playwright page object
        """
        try:
            logger.info("Starting browser...")
            # Fix for Windows - use ProactorEventLoop for subprocess support
            import sys
            if sys.platform == "win32":
                import asyncio
                # Set ProactorEventLoopPolicy for Windows subprocess support
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            
            self.playwright = sync_playwright().start()
            logger.info("Playwright started")
            
            self.browser = self.playwright.chromium.launch(
                headless=Config.BROWSER_HEADLESS
            )
            logger.info("Browser launched")
            
            self.page = self.browser.new_page()
            logger.info("New page created")
            
            self.page.set_default_timeout(Config.PAGE_TIMEOUT)
            logger.info("Browser started successfully")
            return self.page
        except Exception as e:
            logger.error(f"Failed to start browser: {e}", exc_info=True)
            self.close()
            raise
    
    def get_page(self) -> Page:
        """
        Get the current page or create one if it doesn't exist.
        
        Returns:
            Page: Playwright page object
        """
        if not self.page:
            return self.start()
        return self.page
    
    def take_screenshot(self, filename: str) -> str:
        """
        Take a screenshot of the current page.
        
        Args:
            filename: Name of the screenshot file
            
        Returns:
            str: Path to the saved screenshot
        """
        if not self.page:
            raise RuntimeError("No page available for screenshot")
        
        screenshot_path = Config.SCREENSHOTS_DIR / filename
        self.page.screenshot(path=str(screenshot_path))
        logger.info(f"Screenshot saved to {screenshot_path}")
        return str(screenshot_path)
    
    def close(self) -> None:
        """Close browser and cleanup resources."""
        try:
            if self.page:
                self.page.close()
                logger.info("Page closed")
            
            if self.browser:
                self.browser.close()
                logger.info("Browser closed")
            
            if self.playwright:
                self.playwright.stop()
                logger.info("Playwright stopped")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
        finally:
            self.page = None
            self.browser = None
            self.playwright = None