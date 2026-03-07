"""WCA API client implementation for the official WCA v0 API."""

import asyncio
import logging
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin, urlencode

import httpx
from pydantic import ValidationError

from .config import get_settings
from .models.base import APIError


logger = logging.getLogger(__name__)


class WCAAPIClient:
    """Async HTTP client for the official WCA v0 API."""
    
    def __init__(self, base_url: Optional[str] = None, timeout: float = 30.0):
        """Initialize the WCA API client.
        
        Args:
            base_url: Base URL for the WCA API. Defaults to settings.
            timeout: Request timeout in seconds.
        """
        settings = get_settings()
        self.base_url = base_url or settings.api_base_url
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None
        
    async def __aenter__(self):
        """Async context manager entry."""
        await self._ensure_client()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self._client:
            await self._client.aclose()
            self._client = None
            
    async def _ensure_client(self) -> None:
        """Ensure HTTP client is initialized."""
        if not self._client:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self.timeout),
                limits=httpx.Limits(max_keepalive_connections=10, max_connections=20),
                headers={
                    "User-Agent": "WCA-MCP-Server/2.0.0",
                    "Accept": "application/json",
                }
            )
    
    async def _make_request(
        self, 
        endpoint: str, 
        params: Optional[Dict[str, Any]] = None,
        retries: int = 3
    ) -> Any:
        """Make an HTTP request to the WCA API.
        
        Args:
            endpoint: API endpoint path (relative to base_url)
            params: Query parameters
            retries: Number of retry attempts
            
        Returns:
            JSON response data (dict or list)
            
        Raises:
            APIError: If the request fails after retries
        """
        await self._ensure_client()
        
        # Construct URL
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        if params:
            # Filter out None values
            params = {k: v for k, v in params.items() if v is not None}
        
        last_exception = None
        
        for attempt in range(retries + 1):
            try:
                logger.debug(f"Making request to {url} with params {params} (attempt {attempt + 1})")
                
                response = await self._client.get(url, params=params)
                response.raise_for_status()
                
                data = response.json()
                logger.debug(f"Request successful, received {len(str(data))} bytes")
                return data
                
            except httpx.HTTPStatusError as e:
                logger.warning(f"HTTP error {e.response.status_code} for {url}: {e}")
                if e.response.status_code == 404:
                    raise APIError(f"Resource not found: {endpoint}", status_code=404)
                elif e.response.status_code == 429:
                    # Rate limited - wait longer
                    wait_time = min(2 ** (attempt + 2), 30)
                    logger.warning(f"Rate limited, waiting {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue
                elif e.response.status_code >= 500 and attempt < retries:
                    await asyncio.sleep(2 ** attempt)
                    continue
                else:
                    raise APIError(f"HTTP {e.response.status_code}: {e}", status_code=e.response.status_code)
                    
            except (httpx.RequestError, httpx.TimeoutException) as e:
                logger.warning(f"Request error for {url}: {e}")
                last_exception = e
                if attempt < retries:
                    await asyncio.sleep(2 ** attempt)
                    continue
                    
            except Exception as e:
                logger.error(f"Unexpected error for {url}: {e}")
                raise APIError(f"Unexpected error: {e}")
        
        raise APIError(f"Request failed after {retries + 1} attempts: {last_exception}")

    # ─── Person Endpoints ────────────────────────────────────────────────

    async def get_person(self, wca_id: str) -> Dict[str, Any]:
        """Get a specific person by WCA ID.
        
        Official API: GET /api/v0/persons/{wca_id}
        
        Returns:
            Person data with keys: person, personal_records, medals, records, 
            competition_count, total_solves
        """
        return await self._make_request(f"persons/{wca_id}")

    async def get_person_competitions(self, wca_id: str) -> List[Dict[str, Any]]:
        """Get all competitions a person has attended.
        
        Official API: GET /api/v0/persons/{wca_id}/competitions
        
        Returns:
            List of competition objects
        """
        return await self._make_request(f"persons/{wca_id}/competitions")

    async def get_person_results(self, wca_id: str) -> Dict[str, Any]:
        """Get all results for a person.
        
        Official API: GET /api/v0/persons/{wca_id}/results
        
        Returns:
            Results data for the person
        """
        return await self._make_request(f"persons/{wca_id}/results")

    # ─── Competition Endpoints ───────────────────────────────────────────

    async def get_competition(self, competition_id: str) -> Dict[str, Any]:
        """Get a specific competition by ID.
        
        Official API: GET /api/v0/competitions/{competition_id}
        
        Returns:
            Competition data with fields like id, name, city, country_iso2,
            start_date, end_date, event_ids, etc.
        """
        return await self._make_request(f"competitions/{competition_id}")

    async def get_competitions(
        self,
        country_iso2: Optional[str] = None,
        start: Optional[str] = None,
        end: Optional[str] = None,
        page: int = 1,
        sort: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get competitions with optional filtering.
        
        Official API: GET /api/v0/competitions
        
        Args:
            country_iso2: Filter by country ISO2 code (e.g., "US")
            start: Start date filter (YYYY-MM-DD)
            end: End date filter (YYYY-MM-DD)
            page: Page number for pagination
            sort: Sort field (e.g., "start_date")
            
        Returns:
            List of competition objects
        """
        params = {
            "country_iso2": country_iso2,
            "start": start,
            "end": end,
            "page": str(page),
            "sort": sort,
        }
        return await self._make_request("competitions", params=params)

    async def search_competitions(self, query: str) -> List[Dict[str, Any]]:
        """Search for competitions by name.
        
        Official API: GET /api/v0/search/competitions?q=...
        
        Returns:
            List of matching competition objects
        """
        data = await self._make_request("search/competitions", params={"q": query})
        if isinstance(data, dict) and "result" in data:
            return data["result"]
        return data if isinstance(data, list) else []

    async def get_competition_results(self, competition_id: str) -> List[Dict[str, Any]]:
        """Get all results for a competition.
        
        Official API: GET /api/v0/competitions/{competition_id}/results
        
        Returns:
            List of result objects for the competition
        """
        return await self._make_request(f"competitions/{competition_id}/results")

    async def get_competition_event_results(
        self,
        competition_id: str,
        event_id: str
    ) -> List[Dict[str, Any]]:
        """Get results for a specific event in a competition.
        
        Uses the full results endpoint and filters client-side by event_id.
        
        Returns:
            List of result objects filtered to the given event
        """
        all_results = await self.get_competition_results(competition_id)
        if isinstance(all_results, list):
            return [r for r in all_results if r.get("event_id") == event_id]
        return []

    # ─── Records & Rankings ──────────────────────────────────────────────

    async def get_records(self) -> Dict[str, Any]:
        """Get current world records.
        
        Official API: GET /api/v0/records
        
        Returns:
            Dict with world_records, continental_records, national_records
            organized by event ID
        """
        return await self._make_request("records")

    # ─── Reference Data ──────────────────────────────────────────────────

    async def get_countries(self) -> List[Dict[str, Any]]:
        """Get all countries.
        
        Official API: GET /api/v0/countries
        
        Returns:
            List of country objects with id, name, continent_id, iso2
        """
        return await self._make_request("countries")

    # ─── Search ──────────────────────────────────────────────────────────

    async def search_users(self, query: str) -> List[Dict[str, Any]]:
        """Search for WCA users/competitors by name.
        
        Official API: GET /api/v0/search/users?q=...
        
        Returns:
            List of matching user objects with wca_id, name, etc.
        """
        data = await self._make_request("search/users", params={"q": query})
        if isinstance(data, dict) and "result" in data:
            return data["result"]
        return data if isinstance(data, list) else []
