"""Base models and exceptions for the WCA MCP Server."""

from typing import Any, Dict, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field


T = TypeVar("T")


class APIError(Exception):
    """Custom exception for API errors."""
    
    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class RankInfo(BaseModel):
    """Ranking position information."""
    
    world_rank: int = Field(..., description="World ranking position")
    continent_rank: int = Field(..., description="Continental ranking position")
    country_rank: int = Field(..., description="National ranking position")
