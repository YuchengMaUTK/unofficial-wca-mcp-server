"""Person and competitor models for the official WCA v0 API."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class PersonalRecord(BaseModel):
    """A single/average record for a specific event."""
    
    id: int = Field(..., description="Record ID")
    person_id: str = Field(..., alias="person_id", description="WCA ID")
    event_id: str = Field(..., description="Event identifier")
    best: int = Field(..., description="Best time/score in centiseconds")
    world_rank: int = Field(..., description="World ranking position")
    continent_rank: int = Field(..., description="Continental ranking position")
    country_rank: int = Field(..., description="National ranking position")


class EventPersonalRecords(BaseModel):
    """Personal records for a specific event (single and average)."""
    
    single: Optional[PersonalRecord] = Field(None, description="Single solve record")
    average: Optional[PersonalRecord] = Field(None, description="Average solve record")


class MedalCount(BaseModel):
    """Medal count information."""
    
    gold: int = Field(0, description="Number of gold medals")
    silver: int = Field(0, description="Number of silver medals") 
    bronze: int = Field(0, description="Number of bronze medals")
    total: int = Field(0, description="Total number of medals")


class RecordCounts(BaseModel):
    """Record counts by type."""
    
    national: int = Field(0, description="National Records")
    continental: int = Field(0, description="Continental Records")
    world: int = Field(0, description="World Records")
    total: int = Field(0, description="Total Records")


class PersonInfo(BaseModel):
    """Core person identity information from the v0 API."""
    
    name: str = Field(..., description="Full name")
    gender: Optional[str] = Field(None, description="Gender")
    url: Optional[str] = Field(None, description="WCA profile URL")
    wca_id: str = Field(..., description="WCA ID")
    country_iso2: Optional[str] = Field(None, description="Country ISO2 code")


class Person(BaseModel):
    """Full WCA person response from the v0 API.
    
    This maps to the structure returned by GET /api/v0/persons/{wca_id}
    """
    
    person: PersonInfo = Field(..., description="Core identity information")
    competition_count: int = Field(0, description="Total competitions attended")
    total_solves: int = Field(0, description="Total number of solves")
    personal_records: Dict[str, EventPersonalRecords] = Field(
        default_factory=dict,
        description="Personal records organized by event ID"
    )
    medals: MedalCount = Field(default_factory=MedalCount, description="Medal counts")
    records: RecordCounts = Field(default_factory=RecordCounts, description="Record counts")
