"""
Scraping service for extracting quotes from the website.
"""
import logging
from typing import List
from playwright.sync_api import Page
from models import Quote
from config import Config


logger = logging.getLogger(__name__)


class QuoteScraper:
    """Handles scraping logic for extracting quotes from pages."""
    
    def __init__(self, page: Page):
        self.page = page
    
    def scrape_first_page(self) -> List[Quote]:
        """
        Scrape all quotes from the first page.
        
        Returns:
            List[Quote]: List of scraped quotes
            
        Raises:
            Exception: If scraping fails
        """
        try:
            logger.info("Starting to scrape quotes from first page...")
            
            # Navigate to main page
            self.page.goto(Config.QUOTES_URL)
            self.page.wait_for_load_state("networkidle")
            
            # Find all quote elements
            quote_elements = self.page.query_selector_all('.quote')
            logger.info(f"Found {len(quote_elements)} quotes on the page")
            
            quotes = []
            for idx, element in enumerate(quote_elements, 1):
                try:
                    quote_data = self._extract_quote_data(element)
                    quotes.append(quote_data)
                    logger.debug(f"Extracted quote {idx}: {quote_data.author}")
                except Exception as e:
                    logger.error(f"Failed to extract quote {idx}: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(quotes)} quotes")
            return quotes
            
        except Exception as e:
            logger.error(f"Failed to scrape quotes: {e}")
            raise
    
    def _extract_quote_data(self, element) -> Quote:
        """
        Extract quote data from a quote element.
        
        Args:
            element: Playwright element locator for a quote
            
        Returns:
            Quote: Extracted quote data
        """
        # Extract quote text
        quote_text_element = element.query_selector('.text')
        quote_text = quote_text_element.inner_text() if quote_text_element else ""
        
        # Extract author
        author_element = element.query_selector('.author')
        author = author_element.inner_text() if author_element else "Unknown"
        
        # Extract tags
        tag_elements = element.query_selector_all('.tag')
        tags = [tag.inner_text() for tag in tag_elements]
        
        return Quote(
            quote=quote_text,
            author=author,
            tags=tags
        )
