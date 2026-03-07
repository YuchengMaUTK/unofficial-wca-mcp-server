"""Main MCP server implementation for the WCA MCP Server.

Migrated to use the official WCA v0 API at:
https://www.worldcubeassociation.org/api/v0/
"""

import logging
from typing import List, Dict, Any, Optional
from fastmcp import FastMCP
from .config import get_settings
from .client import WCAAPIClient
from .models.base import APIError


def setup_logging(level: str = "INFO") -> None:
    """Set up logging configuration."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


# Initialize settings and logging
settings = get_settings()
setup_logging(settings.log_level)

# Create the FastMCP server instance
mcp = FastMCP("WCA MCP Server")


# ═══════════════════════════════════════════════════════════════════════
# Reference Data Tools
# ═══════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_wca_countries() -> List[Dict[str, Any]]:
    """Get all WCA countries.
    
    Returns a list of all countries recognized by the World Cube Association
    including country names, continent IDs, and ISO2 codes.
    
    Returns:
        List of WCA countries with names, continent_id, and iso2 codes
    """
    try:
        async with WCAAPIClient() as client:
            return await client.get_countries()
    except APIError as e:
        raise Exception(f"Failed to fetch WCA countries: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error fetching WCA countries: {e}")


# ═══════════════════════════════════════════════════════════════════════
# Person / Competitor Tools
# ═══════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_person_by_wca_id(
    wca_id: str,
    include_competition_list: bool = False,
) -> Dict[str, Any]:
    """Get detailed information about a specific WCA competitor by their WCA ID.
    
    Returns information about a speedcuber including their personal records,
    medals, and record counts.
    
    Args:
        wca_id: The WCA ID of the competitor (e.g., "2023GENG02")
        include_competition_list: If True, also fetches the list of competitions attended
        
    Returns:
        Person data with personal_records, medals, records, competition_count
    """
    try:
        async with WCAAPIClient() as client:
            person_data = await client.get_person(wca_id)
            
            if include_competition_list:
                competitions = await client.get_person_competitions(wca_id)
                person_data["competitions"] = competitions
            
            return person_data
    except APIError as e:
        raise Exception(f"Error getting person {wca_id}: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error getting person {wca_id}: {e}")


@mcp.tool()
async def search_persons(query: str) -> List[Dict[str, Any]]:
    """Search for WCA competitors by name.
    
    Searches the WCA database for competitors matching the given query string.
    Returns a list of matching users with their WCA IDs.
    
    Args:
        query: Name or partial name to search for (e.g., "Feliks" or "Geng")
        
    Returns:
        List of matching competitors with wca_id, name, and other details
    """
    try:
        async with WCAAPIClient() as client:
            return await client.search_users(query)
    except APIError as e:
        raise Exception(f"Error searching for persons: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error searching persons: {e}")


# ═══════════════════════════════════════════════════════════════════════
# Records & Rankings Tools
# ═══════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_records(event_id: Optional[str] = None) -> Dict[str, Any]:
    """Get current world records for WCA events.
    
    Returns the current world records, optionally filtered to a specific event.
    The records include both single and average records with holder information.
    
    Args:
        event_id: Optional event ID to filter (e.g., "333" for 3x3x3). 
                  If None, returns records for all events.
        
    Returns:
        Dict with world_records (and optionally continental/national records)
        organized by event ID
    """
    try:
        async with WCAAPIClient() as client:
            records = await client.get_records()
            
            if event_id and isinstance(records, dict):
                # Filter to specific event across all record types
                filtered = {}
                for record_type in ["world_records", "continental_records", "national_records"]:
                    if record_type in records:
                        type_data = records[record_type]
                        if event_id in type_data:
                            filtered[record_type] = {event_id: type_data[event_id]}
                return filtered if filtered else {"error": f"No records found for event '{event_id}'"}
            
            return records
    except APIError as e:
        raise Exception(f"Failed to get records: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error getting records: {e}")


# ═══════════════════════════════════════════════════════════════════════
# Competition Tools
# ═══════════════════════════════════════════════════════════════════════

@mcp.tool()
async def search_competitions(
    query: Optional[str] = None,
    country_iso2: Optional[str] = None,
    start: Optional[str] = None,
    end: Optional[str] = None,
    page: int = 1,
) -> List[Dict[str, Any]]:
    """Search for WCA competitions with flexible filtering.
    
    Can search by name, filter by country, or filter by date range.
    At least one filter should be provided.
    
    Args:
        query: Search query for competition name (e.g., "World Championship")
        country_iso2: Country ISO2 code to filter by (e.g., "US", "CN")
        start: Start date filter in YYYY-MM-DD format
        end: End date filter in YYYY-MM-DD format
        page: Page number for pagination
        
    Returns:
        List of matching competition objects
    """
    try:
        async with WCAAPIClient() as client:
            if query:
                return await client.search_competitions(query)
            else:
                return await client.get_competitions(
                    country_iso2=country_iso2,
                    start=start,
                    end=end,
                    page=page,
                )
    except APIError as e:
        raise Exception(f"Error searching competitions: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error searching competitions: {e}")


@mcp.tool()
async def get_competition_by_id(competition_id: str) -> Dict[str, Any]:
    """Get detailed information about a specific competition by its ID.
    
    Returns comprehensive competition metadata including dates, location,
    events, delegates, and organizers.
    
    Args:
        competition_id: The WCA competition ID (e.g., "WC2025")
        
    Returns:
        Full competition details
    """
    try:
        async with WCAAPIClient() as client:
            return await client.get_competition(competition_id)
    except APIError as e:
        raise Exception(f"Error getting competition {competition_id}: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error getting competition {competition_id}: {e}")


@mcp.tool()
async def get_competition_results(
    competition_id: str,
    event_id: Optional[str] = None,
    limit: Optional[int] = None,
) -> Dict[str, Any]:
    """Get results for a WCA competition, optionally filtered by event.
    
    Returns all results for a competition, or results for a specific event
    within the competition.
    
    Args:
        competition_id: The WCA competition ID (e.g., "WC2025")
        event_id: Optional event ID to filter by (e.g., "333")
        limit: Optional maximum number of results to return
        
    Returns:
        Dict with total count and list of result items
    """
    try:
        async with WCAAPIClient() as client:
            if event_id:
                results = await client.get_competition_event_results(competition_id, event_id)
            else:
                results = await client.get_competition_results(competition_id)
            
            if isinstance(results, list):
                total = len(results)
                if limit:
                    results = results[:limit]
                return {"total": total, "items": results}
            
            return results
    except APIError as e:
        raise Exception(f"Error getting results for {competition_id}: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error getting results for {competition_id}: {e}")
