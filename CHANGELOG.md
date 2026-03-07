# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-03-07

### Added
- **Official API Migration**: Completely rewrote the MCP server to source data directly from the Official WCA v0 API (`https://www.worldcubeassociation.org/api/v0/`). This resolves stability and uptime issues caused by the previous unofficial API.
- **FastMCP Integration**: Migrated the server architecture to use `fastmcp`, significantly improving speed, reliability, and modern MCP protocol compatibility.
- **UV Package Management**: Switched the project structure to use `uv` for lightning-fast Python dependency management.
- Re-implemented core API tools: `get_wca_countries`, `get_person_by_wca_id`, `search_persons`, `get_records`, `search_competitions`, `get_competition_by_id`, and `get_competition_results`.

### Removed
- Removed unstructured/unstable data points that were uniquely provided by the old third-party API but not officially supported by the WCA.
- Removed championship-specific scraping tools in favor of standardized competition searches.

## [0.1.0] - 2024-09-18

### Added
- Initial release of Unofficial WCA MCP Server
- Based on an unofficial 3rd-party WCA API dataset
- Basic tools for competition search, competitor profiles, and global rankings
- Configurable caching and logging
- Built using the standard MCP python SDK