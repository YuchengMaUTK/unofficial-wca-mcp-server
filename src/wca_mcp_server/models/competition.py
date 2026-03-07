"""Competition models for the official WCA v0 API."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class Competition(BaseModel):
    """Competition information from the v0 API."""
    
    id: str = Field(..., description="Competition ID")
    name: str = Field(..., description="Competition name")
    city: Optional[str] = Field(None, description="City name")
    country_iso2: Optional[str] = Field(None, description="Country ISO2 code")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")
    event_ids: List[str] = Field(default_factory=list, description="List of event IDs")
    url: Optional[str] = Field(None, description="Competition URL")
    website: Optional[str] = Field(None, description="External website")
    registration_open: Optional[str] = Field(None, description="Registration open datetime")
    registration_close: Optional[str] = Field(None, description="Registration close datetime")


class CompetitionResult(BaseModel):
    """A single result entry from competition results."""
    
    pos: Optional[int] = Field(None, description="Position in round")
    best: Optional[int] = Field(None, description="Best single time in centiseconds")
    average: Optional[int] = Field(None, description="Average time in centiseconds")
    name: Optional[str] = Field(None, description="Competitor name")
    wca_id: Optional[str] = Field(None, description="Competitor WCA ID")
    country_iso2: Optional[str] = Field(None, description="Country ISO2 code")
    event_id: Optional[str] = Field(None, description="Event ID")
    round_type_id: Optional[str] = Field(None, description="Round type identifier")
