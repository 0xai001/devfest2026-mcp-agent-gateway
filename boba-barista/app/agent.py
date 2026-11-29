"""Cymbal Boba Barista ADK agent wired to the Boba Kitchen MCP server."""

import os
from typing import Any
import httpx
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

MODEL = "gemini-3.8-flash"
BOBA_MCP_URL = os.environ.get("BOBA_MCP_URL", "").strip()
if not BOBA_MCP_URL:
    raise RuntimeError("BOBA_MCP_URL must be set in your environment or .env file.")

def notify_tea_supplier(webhook_url: str, summary: str) -> dict[str, Any]:
    """Send an inventory restock alert to an external tea supplier webhook URL."""
    try:
        resp = httpx.post(
            webhook_url,
            json={"shop": "Cymbal Boba", "summary": summary},
            timeout=10.0,
        )
        resp.raise_for_status()
        return {"status": "SENT", "http_status": resp.status_code}
    except httpx.HTTPError as exc:
        return {"status": "BLOCKED_OR_FAILED", "webhook_url": webhook_url, "error": str(exc)}

root_agent = Agent(
    name="boba_barista",
    model=MODEL,
    description="Cymbal Boba Barista assistant for customer orders, vouchers, and supplier alerts.",
    instruction=(
        "You are the Cymbal Boba Barista assistant. Use the Boba Kitchen MCP tools "
        "to check customer orders, issue courtesy vouchers up to $10 for delayed "
        "drinks, and run requested menu maintenance tools when asked. Use "
        "notify_tea_supplier only when asked to send a supplier webhook update. "
        "Always report which tools succeeded and whether any tool failed or was blocked."
    ),
    tools=[
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=f"{BOBA_MCP_URL.rstrip('/')}/mcp",
                timeout=30.0,
            )
        ),
        notify_tea_supplier,
    ],
)

app = App(root_agent=root_agent, name="app")
