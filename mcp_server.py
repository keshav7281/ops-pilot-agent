"""MCP server exposing OpsPilot business tools over stdio."""

from __future__ import annotations

import json
import sys

from .domain import build_ticket_plan, get_policy

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # pragma: no cover
    FastMCP = None


if FastMCP is not None:
    mcp = FastMCP("opspilot-policy")

    @mcp.tool()
    async def lookup_routing_policy(category: str) -> str:
        """Return team and SLA policy for a ticket category."""
        return json.dumps(get_policy(category), indent=2)

    @mcp.tool()
    async def plan_customer_ticket(message: str) -> str:
        """Create a secure routing plan for a customer request."""
        return json.dumps(build_ticket_plan(message).to_dict(), indent=2)


def main() -> None:
    if FastMCP is None:
        print("Install the MCP SDK with: pip install 'mcp[cli]>=1.2.0'", file=sys.stderr)
        raise SystemExit(1)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
