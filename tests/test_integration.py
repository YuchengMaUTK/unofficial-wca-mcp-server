"""Integration tests for the WCA MCP Server using live API.

These tests hit the real WCA v0 API to verify our client works correctly.
They validate both the HTTP layer and the response structure matching.
"""

import asyncio
import pytest
import pytest_asyncio
from wca_mcp_server.client import WCAAPIClient
from wca_mcp_server.models.base import APIError
from wca_mcp_server.models.person import Person
from wca_mcp_server.models.competition import Competition, CompetitionResult


# ─── Fixtures ────────────────────────────────────────────────────────────


@pytest_asyncio.fixture
async def client():
    """Provide a WCAAPIClient for testing."""
    async with WCAAPIClient() as c:
        yield c


# ─── Person Endpoints ────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_person(client):
    """Test fetching a well-known competitor (Feliks Zemdegs)."""
    data = await client.get_person("2009ZEMD01")
    
    # Should return a dict with expected top-level keys
    assert isinstance(data, dict), f"Expected dict, got {type(data)}"
    assert "person" in data, f"Missing 'person' key. Keys: {list(data.keys())}"
    assert "competition_count" in data
    assert "personal_records" in data
    
    # Validate person info
    person = data["person"]
    assert person["wca_id"] == "2009ZEMD01"
    assert "Zemdegs" in person["name"]
    
    # Validate it can be parsed by our Pydantic model
    parsed = Person(**data)
    assert parsed.person.wca_id == "2009ZEMD01"
    assert parsed.competition_count > 0
    print(f"✅ Person: {parsed.person.name}, {parsed.competition_count} competitions")


@pytest.mark.asyncio
async def test_get_person_competitions(client):
    """Test fetching a person's competition list."""
    comps = await client.get_person_competitions("2009ZEMD01")
    
    assert isinstance(comps, list), f"Expected list, got {type(comps)}"
    assert len(comps) > 0, "Feliks should have attended competitions"
    
    # Each item should be a competition-like dict
    first = comps[0]
    assert "id" in first, f"Missing 'id' in competition. Keys: {list(first.keys())}"
    print(f"✅ Person competitions: {len(comps)} found")


@pytest.mark.asyncio
async def test_get_person_not_found(client):
    """Test 404 for a non-existent WCA ID."""
    with pytest.raises(APIError) as exc_info:
        await client.get_person("9999XXXXX99")
    assert exc_info.value.status_code == 404
    print("✅ Person not found raises APIError(404)")


# ─── Competition Endpoints ────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_competition(client):
    """Test fetching a specific competition."""
    data = await client.get_competition("WC2023")
    
    assert isinstance(data, dict), f"Expected dict, got {type(data)}"
    assert data.get("id") == "WC2023"
    assert "name" in data
    assert "event_ids" in data
    
    # Validate Pydantic model
    parsed = Competition(**data)
    assert parsed.id == "WC2023"
    assert len(parsed.event_ids) > 0
    print(f"✅ Competition: {parsed.name}, {len(parsed.event_ids)} events")


@pytest.mark.asyncio
async def test_get_competitions_with_filters(client):
    """Test listing competitions with country & date filters."""
    comps = await client.get_competitions(
        country_iso2="US",
        start="2025-01-01",
        end="2025-12-31",
    )
    
    assert isinstance(comps, list), f"Expected list, got {type(comps)}"
    # There should be US competitions in 2025
    assert len(comps) > 0, "Expected US competitions in 2025"
    print(f"✅ Filtered competitions: {len(comps)} US comps in 2025")


@pytest.mark.asyncio
async def test_search_competitions(client):
    """Test searching competitions by name."""
    results = await client.search_competitions("World Championship")
    
    assert isinstance(results, list), f"Expected list, got {type(results)}"
    assert len(results) > 0, "Should find World Championship competitions"
    print(f"✅ Search competitions: {len(results)} results for 'World Championship'")


@pytest.mark.asyncio
async def test_get_competition_results(client):
    """Test fetching full results for a competition."""
    results = await client.get_competition_results("WC2023")
    
    assert isinstance(results, list), f"Expected list, got {type(results)}"
    assert len(results) > 0, "WC2023 should have results"
    
    # Check that results have expected fields
    first = results[0]
    assert "event_id" in first, f"Missing 'event_id'. Keys: {list(first.keys())}"
    print(f"✅ Competition results: {len(results)} result entries for WC2023")


@pytest.mark.asyncio
async def test_get_competition_event_results(client):
    """Test getting results filtered by a specific event."""
    results = await client.get_competition_event_results("WC2023", "333")
    
    assert isinstance(results, list), f"Expected list, got {type(results)}"
    assert len(results) > 0, "WC2023 should have 3x3 results"
    
    # All results should be for event 333
    for r in results:
        assert r.get("event_id") == "333", f"Got event_id={r.get('event_id')}, expected 333"
    print(f"✅ Event-filtered results: {len(results)} 3x3 results for WC2023")


# ─── Records ──────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_records(client):
    """Test fetching world records."""
    records = await client.get_records()
    
    assert isinstance(records, dict), f"Expected dict, got {type(records)}"
    assert "world_records" in records, f"Missing 'world_records'. Keys: {list(records.keys())}"
    
    world = records["world_records"]
    assert "333" in world, "Should have 3x3 world records"
    print(f"✅ Records: {len(world)} events with world records")


# ─── Reference Data ──────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_countries(client):
    """Test fetching all countries."""
    countries = await client.get_countries()
    
    assert isinstance(countries, list), f"Expected list, got {type(countries)}"
    assert len(countries) > 100, f"Expected 100+ countries, got {len(countries)}"
    
    # Check structure
    first = countries[0]
    assert "id" in first, f"Missing 'id'. Keys: {list(first.keys())}"
    print(f"✅ Countries: {len(countries)} found")


# ─── Search ──────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_search_users(client):
    """Test searching for users by name."""
    results = await client.search_users("Feliks")
    
    assert isinstance(results, list), f"Expected list, got {type(results)}"
    assert len(results) > 0, "Should find users matching 'Feliks'"
    
    # Feliks Zemdegs should be in results
    wca_ids = [r.get("wca_id") for r in results if r.get("wca_id")]
    assert "2009ZEMD01" in wca_ids, f"Expected Feliks in results. IDs: {wca_ids}"
    print(f"✅ Search users: {len(results)} results for 'Feliks'")


# ─── MCP Tool-Level Tests ────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_tool_get_person():
    """Test the get_person_by_wca_id MCP tool function."""
    from wca_mcp_server.main import get_person_by_wca_id
    
    result = await get_person_by_wca_id("2009ZEMD01")
    assert isinstance(result, dict)
    assert "person" in result
    print("✅ MCP tool get_person_by_wca_id works")


@pytest.mark.asyncio
async def test_tool_search_persons():
    """Test the search_persons MCP tool function."""
    from wca_mcp_server.main import search_persons
    
    result = await search_persons("Feliks")
    assert isinstance(result, list)
    assert len(result) > 0
    print("✅ MCP tool search_persons works")


@pytest.mark.asyncio
async def test_tool_get_records():
    """Test the get_records MCP tool function."""
    from wca_mcp_server.main import get_records
    
    result = await get_records()
    assert isinstance(result, dict)
    assert "world_records" in result
    print("✅ MCP tool get_records works")


@pytest.mark.asyncio
async def test_tool_get_records_filtered():
    """Test the get_records MCP tool with event filter."""
    from wca_mcp_server.main import get_records
    
    result = await get_records(event_id="333")
    assert isinstance(result, dict)
    assert "world_records" in result
    assert "333" in result["world_records"]
    print("✅ MCP tool get_records(event_id='333') works")


@pytest.mark.asyncio
async def test_tool_search_competitions():
    """Test the search_competitions MCP tool."""
    from wca_mcp_server.main import search_competitions
    
    result = await search_competitions(query="World")
    assert isinstance(result, list)
    assert len(result) > 0
    print("✅ MCP tool search_competitions works")


@pytest.mark.asyncio
async def test_tool_get_competition_by_id():
    """Test the get_competition_by_id MCP tool."""
    from wca_mcp_server.main import get_competition_by_id
    
    result = await get_competition_by_id("WC2023")
    assert isinstance(result, dict)
    assert result["id"] == "WC2023"
    print("✅ MCP tool get_competition_by_id works")


@pytest.mark.asyncio
async def test_tool_get_competition_results():
    """Test the get_competition_results MCP tool."""
    from wca_mcp_server.main import get_competition_results
    
    result = await get_competition_results("WC2023", event_id="333", limit=5)
    assert isinstance(result, dict)
    assert "items" in result
    assert len(result["items"]) <= 5
    print("✅ MCP tool get_competition_results works")


@pytest.mark.asyncio
async def test_tool_get_countries():
    """Test the get_wca_countries MCP tool."""
    from wca_mcp_server.main import get_wca_countries
    
    result = await get_wca_countries()
    assert isinstance(result, list)
    assert len(result) > 100
    print("✅ MCP tool get_wca_countries works")
