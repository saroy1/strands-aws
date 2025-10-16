#!/usr/bin/env python3
"""
MCP Calculator Client
Run mcp_server.py first, then run this client.
"""

import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*coroutine.*was never awaited.*")

from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp.mcp_client import MCPClient

def main():
    print("Connecting to MCP server...")
    
    def create_transport():
        return streamablehttp_client("http://localhost:8000/mcp/")
    
    mcp_client = MCPClient(create_transport)
    
    system_prompt = """
    You are a calculator assistant with access to mathematical tools.
    Use the available tools to perform calculations and explain your work.
    """
    
    try:
        with mcp_client:
            tools = mcp_client.list_tools_sync()
            print(f"Available tools: {[tool.tool_name for tool in tools]}")
            
            bedrock_model = BedrockModel(
                model_id="us.amazon.nova-lite-v1:0",
                temperature=0.3,
            )
            agent = Agent(model=bedrock_model, system_prompt=system_prompt, tools=tools)
            
            print("\nMCP Calculator Ready! Type 'exit' to quit.\n")
            
            while True:
                user_input = input("Question: ")
                
                if user_input.lower() in ["exit", "quit"]:
                    break
                    
                print("\nThinking...\n")
                response = agent(user_input)
                print(f"Answer: {response}\n")
                
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure mcp_server.py is running first!")

if __name__ == "__main__":
    main()