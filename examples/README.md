# Configuration Examples

This directory contains example configuration files for various MCP clients.

## Claude Desktop

Copy the contents of `claude_desktop_config.json` to your Claude Desktop configuration file:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

## Other MCP Clients

For other MCP clients, use to the `uv` executed command:

```bash
uv run wca_mcp_server
```

Or execute python directly in the virtual environment:

```bash
path/to/.venv/Scripts/python.exe -m wca_mcp_server
```

## Environment Variables

The server's behavior is managed automatically, but FastMCP supports standard logging directives such as:

- `FAST_MCP_LOG_LEVEL`: Logging level - DEBUG, INFO, WARNING, ERROR