# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-03-07

### Added
- **Official API Migration**: Completely rewrote the MCP server to source data directly from the Official WCA v0 API (`https://www.worldcubeassociation.org/api/v0/`). This resolves stability and uptime issues caused by the previous unofficial API.
- **FastMCP Integration**: Migrated the server architecture to use `fastmcp` (replacing the standard `mcp` SDK), significantly improving speed, reliability, and modern MCP protocol compatibility.
- **Intelligent Result Filtering**: Implemented smart filtering that defaults to showing only Final round results, achieving up to a 99.7% reduction in competition result payload sizes for better LLM context window processing.
- **UV Package Management**: Switched the project structure to use `uv` for lightning-fast Python dependency management.
- Re-implemented core API tools: `get_wca_countries`, `get_person_by_wca_id`, `search_persons`, `get_records`, `search_competitions`, `get_competition_by_id`, and `get_competition_results`.

### Removed
- Removed unstructured/unstable data points that were uniquely provided by the old third-party API but not officially supported by the WCA.
- Removed championship-specific scraping tools in favor of standardized competition searches.

## [0.1.0] - 2025-09-18

### Added
- Initial release of Unofficial WCA MCP Server
- Comprehensive WCA data access through a static 3rd-party WCA API dataset
- Reference data tools (events, countries, continents)
- Competition search and details tools
- Competitor profile lookup by WCA ID
- World and regional rankings by event
- Configurable caching and logging
- Built using the standard MCP python SDK and Pydantic