from mcp.server import FastMCP

mcp = FastMCP("Calculator Server")

@mcp.tool(description="Add two numbers together")
def add(x: int, y: int) -> int:
    """Add two numbers and return the result."""
    return x + y


if __name__ == "__main__":
    # Run the server
    # mcp.run()
    # Run the server with streaming
    mcp.run(transport="streamable-http")