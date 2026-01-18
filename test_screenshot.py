"""
Test script to verify screenshot functionality works.
This script intentionally causes an error to generate a screenshot.
"""
import sys
from datetime import datetime
from browser_manager import BrowserManager
from config import Config

def test_screenshot():
    """Force an error to test screenshot feature."""
    print("🧪 Testing screenshot feature...")
    print("This will intentionally cause an error to generate a screenshot.\n")
    
    browser_manager = BrowserManager()
    
    try:
        # Don't use context manager so we can control the screenshot timing
        page = browser_manager.start()
        
        # Navigate to a page that doesn't exist to force an error
        print("Attempting to navigate to non-existent page...")
        page.goto("https://quotes.toscrape.com/this-page-does-not-exist-404")
        page.wait_for_load_state("networkidle")
        
        # Try to find an element that doesn't exist
        print("Looking for non-existent element...")
        element = page.wait_for_selector('.this-class-does-not-exist', timeout=5000)
        
    except Exception as e:
        print(f"\n✅ Error occurred as expected: {type(e).__name__}")
        
        # Take screenshot BEFORE closing browser
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_path = browser_manager.take_screenshot(f"test_error_{timestamp}.png")
        
        print(f"\n📸 Screenshot saved to: {screenshot_path}")
        print(f"\n✅ Screenshot feature is working!")
        print(f"\nTo view it, run:")
        print(f"   start {screenshot_path}")
        
        return True
    
    finally:
        # Clean up browser
        browser_manager.close()
    
    print("\n❌ No error occurred - this shouldn't happen!")
    return False

if __name__ == "__main__":
    success = test_screenshot()
    sys.exit(0 if success else 1)