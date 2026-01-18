"""
Data models for quotes and API responses.
"""
from datetime import datetime
from typing import List
from pydantic import BaseModel, Field


class Quote(BaseModel):
    """Model for a single quote."""
    quote: str = Field(..., description="The quote text")
    author: str = Field(..., description="The author of the quote")
    tags: List[str] = Field(default_factory=list, description="Tags associated with the quote")


class QuoteWithTimestamp(Quote):
    """Quote model with cached timestamp for API responses."""
    cached_at: str = Field(..., description="ISO 8601 timestamp when quote was cached")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str = "ok"


class RefreshResponse(BaseModel):
    """Response model for refresh endpoint."""
    count: int = Field(..., description="Number of quotes scraped")
    source: str = Field(default="scraped", description="Source of the quotes")


class ErrorResponse(BaseModel):
    """Response model for error cases."""
    detail: str = Field(..., description="Error message")
