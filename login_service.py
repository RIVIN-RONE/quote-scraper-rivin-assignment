"""
Authentication service for handling login operations.
"""
import logging
import time
from playwright.sync_api import Page
from config import Config


logger = logging.getLogger(__name__)


class LoginService:
    """Handles authentication logic with retry mechanism."""
    
    def __init__(self, page: Page):
        self.page = page
    
    def login(self, username: str, password: str, max_retries: int = None) -> bool:
        """
        Attempt to log in to the quotes website with retry logic.
        
        Args:
            username: Login username
            password: Login password
            max_retries: Maximum number of retry attempts (default from Config)
            
        Returns:
            bool: True if login successful, False otherwise
        """
        if max_retries is None:
            max_retries = Config.MAX_LOGIN_RETRIES
        
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Login attempt {attempt}/{max_retries}")
                
                # Navigate to login page
                self.page.goto(f"{Config.QUOTES_URL}/login")
                logger.info(f"Navigated to {Config.QUOTES_URL}/login")
                
                # Fill in credentials
                self.page.fill('input[name="username"]', username)
                self.page.fill('input[name="password"]', password)
                logger.info("Credentials filled")
                
                # Click login button
                self.page.click('input[type="submit"]')
                logger.info("Login button clicked")
                
                # Wait for navigation and verify login success
                self.page.wait_for_load_state("networkidle")
                
                # Check if login was successful by looking for logout button
                if self._is_logged_in():
                    logger.info("Login successful!")
                    return True
                else:
                    logger.warning(f"Login attempt {attempt} failed - not redirected to main page")
                    
            except Exception as e:
                logger.error(f"Login attempt {attempt} failed with error: {e}")
            
            # Wait before retrying (exponential backoff)
            if attempt < max_retries:
                wait_time = 2 ** attempt  # 2, 4, 8 seconds
                logger.info(f"Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
        
        logger.error(f"Login failed after {max_retries} attempts")
        return False
    
    def _is_logged_in(self) -> bool:
        """
        Check if currently logged in by verifying page elements.
        
        Returns:
            bool: True if logged in, False otherwise
        """
        try:
            # Check if we're on the main quotes page (has quotes)
            # The login redirects to / which shows quotes
            current_url = self.page.url
            
            # Check for logout link (appears only when logged in)
            logout_link = self.page.query_selector('a[href="/logout"]')
            
            # Check for quotes container (main content after login)
            quotes_exist = self.page.query_selector('.quote')
            
            is_logged_in = logout_link is not None or quotes_exist is not None
            logger.info(f"Login check - URL: {current_url}, Logged in: {is_logged_in}")
            
            return is_logged_in
        except Exception as e:
            logger.error(f"Error checking login status: {e}")
            return False
