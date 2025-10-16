#!/usr/bin/env python3
"""
Standalone MCP Calculator Server
Run this first, then run the client in another terminal.
"""

from mcp.server import FastMCP

def main():
    # Create MCP server
    mcp = FastMCP("Calculator Server")

    @mcp.tool(description="Add two numbers together")
    def add(x: float, y: float) -> float:
        return x + y

    @mcp.tool(description="Subtract one number from another")
    def subtract(x: float, y: float) -> float:
        return x - y

    @mcp.tool(description="Multiply two numbers together")
    def multiply(x: float, y: float) -> float:
        return x * y

    @mcp.tool(description="Divide one number by another")
    def divide(x: float, y: float) -> float:
        if y == 0:
            raise ValueError("Cannot divide by zero")
        return x / y

    @mcp.tool(description="Calculate variance of numbers")
    def variance(numbers: list[float]) -> float:
        if not numbers:
            raise ValueError("Cannot calculate variance of empty list")
        n = len(numbers)
        mean = sum(numbers) / n
        return sum((x - mean) ** 2 for x in numbers) / n

    print("Starting MCP Calculator Server on http://localhost:8000")
    mcp.run(transport="streamable-http")
    

if __name__ == "__main__":
    main()