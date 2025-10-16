from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp.mcp_client import MCPClient

def create_streamable_http_transport():
   return streamablehttp_client("http://localhost:8000/mcp/")


if __name__ == "__main__":
    streamable_http_mcp_client = MCPClient(create_streamable_http_transport)

    with streamable_http_mcp_client:
        tools = streamable_http_mcp_client.list_tools_sync()
        print(f" {tools}")

        result = streamable_http_mcp_client.call_tool_sync(
            tool_use_id="tool-123",
            name="add",
            arguments={"x": 125, "y": 375}
        )
        
        # Process the result
        print(f"Calculation result: {result['content'][0]['text']}")


    # Use the MCP server in a context manager
    with streamable_http_mcp_client:
        # Get the tools from the MCP server
        tools = streamable_http_mcp_client.list_tools_sync()
        
        # Create an agent with the MCP tools
        agent = Agent(tools=tools)

        model: BedrockModel = agent.model
        print(model.config)
        response = agent("What is 125 plus 375?")
        print(response)



    # Run the agent
