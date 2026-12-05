from mcp.server.fastmcp import FastMCP

mcp = FastMCP("orders")

ORDERS = {"A100": {"customer": "Ng", "total": 42.5, "status": "shipped"}, "A101": {"customer": "Okoro", "total": 99.0, "status": "pending"}}


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Look up one order by id."""
    return ORDERS[order_id]


@mcp.tool()
def list_orders(status: str | None = None) -> list[dict]:
    """List orders, optionally filtered by status (shipped or pending)."""
    return [dict(id=k, **v) for k, v in ORDERS.items() if status in (None, v["status"])]


if __name__ == "__main__":
    mcp.run()
