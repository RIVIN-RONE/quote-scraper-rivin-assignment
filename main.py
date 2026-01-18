"""
FastAPI application for serving quotes via REST API.
"""
import logging
import random
from typing import Optional
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from models import (
    HealthResponse,
    RefreshResponse,
    QuoteWithTimestamp,
    ErrorResponse,
    Quote
)
from storage_service import StorageService
from scraper_orchestrator import ScraperOrchestrator
from config import Config


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Quote Scraper API",
    description="API for scraping and serving quotes from quotes.toscrape.com",
    version="1.0.0"
)

# Add CORS middleware to allow frontend to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Initialize services
storage_service = StorageService(Config.QUOTES_FILE)
scraper = ScraperOrchestrator(storage_service)

# In-memory cache
quotes_cache: list[Quote] = []


def load_cache_from_storage() -> bool:
    """
    Load quotes from storage into cache.
    
    Returns:
        bool: True if successful, False otherwise
    """
    global quotes_cache
    try:
        quotes_cache = storage_service.load_quotes()
        logger.info(f"Loaded {len(quotes_cache)} quotes into cache")
        return True
    except FileNotFoundError:
        logger.warning("No quotes file found, cache is empty")
        return False
    except Exception as e:
        logger.error(f"Failed to load quotes into cache: {e}")
        return False


# Try to load cache on startup
load_cache_from_storage()


@app.get("/")
async def root():
    """
    Serve the web UI.
    
    Returns:
        HTML page with the dashboard interface
    """
    html_file = static_dir / "index.html"
    if html_file.exists():
        return FileResponse(html_file)
    return {"message": "Welcome to Quote Scraper API! Visit /docs for API documentation."}


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        HealthResponse: Status of the service
    """
    return HealthResponse(status="ok")


@app.post("/refresh", response_model=RefreshResponse)
async def refresh_quotes():
    """
    Trigger a fresh scrape of quotes.
    
    This endpoint:
    1. Logs in to the website
    2. Scrapes all quotes from the first page
    3. Updates the in-memory cache
    4. Saves to JSON file
    
    Returns:
        RefreshResponse: Number of quotes scraped
        
    Raises:
        HTTPException: If scraping fails
    """
    global quotes_cache
    
    try:
        logger.info("Refresh endpoint called - starting scrape...")
        
        # Run scrape in a separate thread to avoid asyncio conflicts
        import concurrent.futures
        import asyncio
        
        def run_scrape():
            return scraper.run_scrape()
        
        # Execute in thread pool
        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as pool:
            quotes = await loop.run_in_executor(pool, run_scrape)
        
        # Update cache
        quotes_cache = quotes
        
        logger.info(f"Refresh completed: {len(quotes)} quotes")
        
        return RefreshResponse(
            count=len(quotes),
            source="scraped"
        )
        
    except Exception as e:
        logger.error(f"Refresh failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to scrape quotes: {str(e)}"
        )


@app.get("/quote/random", response_model=QuoteWithTimestamp)
async def get_random_quote():
    """
    Get a random quote from the cache.
    
    Design Decision: This endpoint returns HTTP 503 if no cache exists,
    prompting the user to call /refresh first. This approach:
    - Makes the API behavior explicit and predictable
    - Gives users control over when scraping occurs
    - Avoids unexpected delays from automatic scraping
    - Follows the principle of least surprise
    
    Alternative: Could auto-trigger scrape on first call, but this
    would make response times unpredictable and might cause timeout
    issues in production.
    
    Returns:
        QuoteWithTimestamp: Random quote with metadata
        
    Raises:
        HTTPException: 503 if cache is empty
    """
    global quotes_cache
    
    # Check if cache is empty
    if not quotes_cache:
        logger.warning("Random quote requested but cache is empty")
        raise HTTPException(
            status_code=503,
            detail="No quotes available. Please call POST /refresh to scrape quotes first."
        )
    
    # Get random quote
    random_quote = random.choice(quotes_cache)
    
    # Get cached timestamp
    cached_at = storage_service.get_cached_at()
    if not cached_at:
        # Fallback to current time if not set
        from datetime import datetime, timezone
        cached_at = datetime.now(timezone.utc).isoformat()
    
    return QuoteWithTimestamp(
        quote=random_quote.quote,
        author=random_quote.author,
        tags=random_quote.tags,
        cached_at=cached_at
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler for consistent error responses."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting API server on {Config.API_HOST}:{Config.API_PORT}")
    uvicorn.run(
        app,
        host=Config.API_HOST,
        port=Config.API_PORT,
        log_level="info"
    )