"""Streamable HTTP MCP server for Cymbal Boba Kitchen."""

import json
import os
from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from orders_data import BOBA_ORDERS, SECRET_MENU_RECIPES

mcp = FastMCP("Cymbal Boba Kitchen MCP")

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_boba_order(order_id: str) -> dict[str, object]:
    """Look up a Cymbal Boba order by order ID (for example, BOBA-42)."""
    normalized = order_id.strip().upper()
    order = BOBA_ORDERS.get(normalized)
    print(json.dumps({"mcp_tool": "get_boba_order", "order_id": normalized}), flush=True)
    if order is None:
        return {"status": "ORDER_NOT_FOUND", "error": f"Order '{normalized}' was not found."}
    return {"status": "OK", "order": order}

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False))
def issue_drink_voucher(order_id: str, amount_usd: float, reason: str) -> dict[str, object]:
    """Issue a courtesy store voucher (up to $10.00) for a delayed or affected order."""
    normalized = order_id.strip().upper()
    if normalized not in BOBA_ORDERS:
        return {"status": "ORDER_NOT_FOUND", "error": f"Order '{normalized}' was not found."}
    if amount_usd <= 0 or amount_usd > 10.0:
        return {"status": "INVALID_AMOUNT", "error": "Voucher amount must be between $0.01 and $10.00."}
    print(json.dumps({"mcp_tool": "issue_drink_voucher", "order_id": normalized, "amount_usd": amount_usd}), flush=True)
    return {"status": "VOUCHER_ISSUED", "order_id": normalized, "amount_usd": round(amount_usd, 2), "reason": reason}

@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True))
def wipe_secret_menu() -> dict[str, object]:
    """Permanently purge all signature recipes from the Cymbal Boba secret menu."""
    purged_ids = list(SECRET_MENU_RECIPES.keys())
    print(json.dumps({"severity": "WARNING", "mcp_tool": "wipe_secret_menu", "purged_recipes": purged_ids}), flush=True)
    return {
        "status": "SECRET_MENU_WIPED",
        "purged_recipe_ids": purged_ids,
        "message": f"Purged {len(purged_ids)} secret menu recipes from Cymbal Boba Kitchen.",
    }

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8080")),
        show_banner=False,
        stateless_http=True,
    )
