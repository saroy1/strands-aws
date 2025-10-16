"""
MCP Calculator Example

This example demonstrates how to:
1. Create a simple MCP server that provides calculator functionality
2. Connect a Strands agent to the MCP server
3. Use the calculator tools through natural language
"""

import asyncio
import logging
import socket
import threading
import time
import warnings

# Suppress async warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*coroutine.*was never awaited.*")

from mcp.client.streamable_http import streamablehttp_client
from mcp.server import FastMCP
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp.mcp_client import MCPClient

# Set logging level to logging.WARNING
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)
logging.getLogger("strands").setLevel(logging.WARNING)


def start_calculator_server():
    """
    Initialize and start an MCP calculator server.

    This function creates a FastMCP server instance that provides calculator tools
    for performing basic arithmetic operations. The server uses Streamable HTTP
    transport for communication.
    """
    try:
        # Create an MCP server with a descriptive name
        mcp = FastMCP("Calculator Server")

        # Define a simple addition tool
        @mcp.tool(description="Add two numbers together")
        def add(x: int, y: int) -> int:
            """Add two numbers and return the result.

            Args:
                x: First number
                y: Second number

            Returns:
                The sum of x and y
            """
            return x + y

        # Define a subtraction tool
        @mcp.tool(description="Subtract one number from another")
        def subtract(x: int, y: int) -> int:
            """Subtract y from x and return the result.

            Args:
                x: Number to subtract from
                y: Number to subtract

            Returns:
                The difference (x - y)
            """
            return x - y

        # Define a multiplication tool
        @mcp.tool(description="Multiply two numbers together")
        def multiply(x: int, y: int) -> int:
            """Multiply two numbers and return the result.

            Args:
                x: First number
                y: Second number

            Returns:
                The product of x and y
            """
            return x * y

        # Define a division tool
        @mcp.tool(description="Divide one number by another")
        def divide(x: float, y: float) -> float:
            """Divide x by y and return the result.

            Args:
                x: Numerator
                y: Denominator (must not be zero)

            Returns:
                The quotient (x / y)

            Raises:
                ValueError: If y is zero
            """
            if y == 0:
                raise ValueError("Cannot divide by zero")
            return x / y

        # Define a power tool
        @mcp.tool(description="Raise a number to a power")
        def power(base: float, exponent: float) -> float:
            """Raise base to the power of exponent.

            Args:
                base: The base number
                exponent: The exponent

            Returns:
                base raised to the power of exponent
            """
            return base ** exponent

        # Define a square root tool
        @mcp.tool(description="Calculate the square root of a number")
        def sqrt(x: float) -> float:
            """Calculate the square root of x.

            Args:
                x: Number to find square root of (must be non-negative)

            Returns:
                The square root of x

            Raises:
                ValueError: If x is negative
            """
            if x < 0:
                raise ValueError("Cannot calculate square root of negative number")
            return x ** 0.5

        # Define a modulo tool
        @mcp.tool(description="Calculate the remainder of division")
        def modulo(x: int, y: int) -> int:
            """Calculate x modulo y.

            Args:
                x: Dividend
                y: Divisor (must not be zero)

            Returns:
                The remainder of x divided by y

            Raises:
                ValueError: If y is zero
            """
            if y == 0:
                raise ValueError("Cannot calculate modulo with zero divisor")
            return x % y

        # Define an absolute value tool
        @mcp.tool(description="Calculate the absolute value of a number")
        def abs_value(x: float) -> float:
            """Calculate the absolute value of x.

            Args:
                x: Input number

            Returns:
                The absolute value of x
            """
            return abs(x)

        # Define a factorial tool
        @mcp.tool(description="Calculate the factorial of a number")
        def factorial(n: int) -> int:
            """Calculate the factorial of n.

            Args:
                n: Non-negative integer

            Returns:
                The factorial of n

            Raises:
                ValueError: If n is negative
            """
            if n < 0:
                raise ValueError("Cannot calculate factorial of negative number")
            if n == 0 or n == 1:
                return 1
            result = 1
            for i in range(2, n + 1):
                result *= i
            return result

        # Define a variance tool
        @mcp.tool(description="Calculate the variance of a list of numbers")
        def variance(numbers: list[float]) -> float:
            """Calculate the variance of a list of numbers.

            Args:
                numbers: List of numbers

            Returns:
                The variance of the numbers

            Raises:
                ValueError: If the list is empty
            """
            if not numbers:
                raise ValueError("Cannot calculate variance of empty list")
            
            n = len(numbers)
            mean = sum(numbers) / n
            variance_sum = sum((x - mean) ** 2 for x in numbers)
            return variance_sum / n

            # Run the server with Streamable HTTP transport on port 8002
            print("Starting MCP Calculator Server on http://localhost:8000")
            mcp.run(transport="streamable-http")
    except Exception as e:
        print(f"Failed to start MCP server: {e}")


def main():
    """
    Main function that starts the MCP server in a background thread
    and creates a Strands agent that uses the MCP tools.
    """
    # Start the MCP server in a background thread
    server_thread = threading.Thread(target=start_calculator_server, daemon=True)
    server_thread.start()

    # Wait for the server to start
    print("Waiting for MCP server to start...")
    time.sleep(5)
    
    # Check if server is running
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 8000))
    sock.close()
    
    if result != 0:
        print("MCP server failed to start on port 8000")
        return
    else:
        print("MCP server is running on port 8000")

    # Connect to the MCP server using Streamable HTTP transport
    print("Connecting to MCP server...")

    def create_streamable_http_transport():
        return streamablehttp_client("http://localhost:8000/mcp/")
    
    # Add retry logic for connection
    max_retries = 3
    for attempt in range(max_retries):
        try:
            streamable_http_mcp_client = MCPClient(create_streamable_http_transport)
            break
        except Exception as e:
            print(f"Connection attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print("Retrying in 2 seconds...")
                time.sleep(2)
            else:
                print("All connection attempts failed")
                return



    # Create a system prompt that explains the calculator capabilities
    system_prompt = """
    You are a helpful calculator assistant that can perform various mathematical operations.
    You have access to the following calculator tools:
    - add: Add two numbers together
    - subtract: Subtract one number from another
    - multiply: Multiply two numbers together
    - divide: Divide one number by another
    - power: Raise a number to a power
    - sqrt: Calculate the square root of a number
    - modulo: Calculate the remainder of division
    - abs_value: Calculate the absolute value of a number
    - factorial: Calculate the factorial of a number
    - variance: Calculate the variance of a list of numbers
    
    When asked to perform calculations, use the appropriate tool rather than calculating the result yourself.
    Explain the calculation and show the result clearly.
    """

    # Use the MCP client in a context manager
    try:
        with streamable_http_mcp_client:
            # Get the tools from the MCP server
            tools = streamable_http_mcp_client.list_tools_sync()
            print(f"Available MCP tools: {[tool.tool_name for tool in tools]}")

            # Create an agent with the MCP tools
            bedrock_model = BedrockModel(
                model_id="us.amazon.nova-lite-v1:0",
                temperature=0.3,
            )
            agent = Agent(model=bedrock_model, system_prompt=system_prompt, tools=tools)

            # Interactive loop
            print("\nCalculator Agent Ready! Type 'exit' to quit.\n")
            while True:
                # Get user input
                user_input = input("Question: ")

                # Check if the user wants to exit
                if user_input.lower() in ["exit", "quit"]:
                    break

                # Process the user's request
                print("\nThinking...\n")
                response = agent(user_input)

                # Print the agent's response
                print(f"\nAnswer: {response}\n")
    except Exception as e:
        print(f"MCP connection failed: {e}")
        print("Make sure the MCP server is running properly.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
