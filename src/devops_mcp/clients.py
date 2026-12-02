"""Copy-paste setup snippets for MCP clients, so any AI client can use the server."""

from __future__ import annotations

import json

_JSON_SERVER = {"command": "devops-mcp"}

# name -> (where the snippet goes, snippet)
_CLIENTS: dict[str, tuple[str, str]] = {
    "claude-code": ("run in a terminal", "claude mcp add devops-mcp -- devops-mcp"),
    "claude-desktop": (
        "~/Library/Application Support/Claude/claude_desktop_config.json",
        json.dumps({"mcpServers": {"devops-mcp": _JSON_SERVER}}, indent=2),
    ),
    "cursor": (
        "~/.cursor/mcp.json",
        json.dumps({"mcpServers": {"devops-mcp": _JSON_SERVER}}, indent=2),
    ),
    "windsurf": (
        "~/.codeium/windsurf/mcp_config.json",
        json.dumps({"mcpServers": {"devops-mcp": _JSON_SERVER}}, indent=2),
    ),
    "vscode": (
        ".vscode/mcp.json (GitHub Copilot agent mode)",
        json.dumps(
            {"servers": {"devops-mcp": {"type": "stdio", "command": "devops-mcp"}}},
            indent=2,
        ),
    ),
    "gemini-cli": (
        "~/.gemini/settings.json",
        json.dumps({"mcpServers": {"devops-mcp": _JSON_SERVER}}, indent=2),
    ),
    "codex": (
        "~/.codex/config.toml (OpenAI Codex CLI)",
        '[mcp_servers.devops-mcp]\ncommand = "devops-mcp"',
    ),
    "zed": (
        "Zed settings.json",
        json.dumps(
            {"context_servers": {"devops-mcp": {"command": "devops-mcp"}}}, indent=2
        ),
    ),
    "http": (
        "any client that speaks MCP over HTTP (start the server first)",
        (
            "devops-mcp --transport streamable-http --port 8000\n"
            "# then point the client at http://127.0.0.1:8000/mcp"
        ),
    ),
}

CLIENT_NAMES = tuple(_CLIENTS)


def render(client: str) -> str:
    """Return the setup text for one client. Raises KeyError for an unknown name."""
    where, snippet = _CLIENTS[client]
    return f"# {client}: {where}\n{snippet}\n"
