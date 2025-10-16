#!/usr/bin/env python3
"""
Simple Calculator Agent without MCP

This example demonstrates basic calculator functionality using Strands Agent
without the complexity of MCP server/client setup.
"""

from strands import Agent
from strands.models import BedrockModel

def add(x: float, y: float) -> float:
    """Add two numbers."""
    return x + y

def subtract(x: float, y: float) -> float:
    """Subtract y from x."""
    return x - y

def multiply(x: float, y: float) -> float:
    """Multiply two numbers."""
    return x * y

def divide(x: float, y: float) -> float:
    """Divide x by y."""
    if y == 0:
        raise ValueError("Cannot divide by zero")
    return x / y

def power(base: float, exponent: float) -> float:
    """Raise base to the power of exponent."""
    return base ** exponent

def sqrt(x: float) -> float:
    """Calculate square root."""
    if x < 0:
        raise ValueError("Cannot calculate square root of negative number")
    return x ** 0.5

def variance(numbers: list[float]) -> float:
    """Calculate variance of a list of numbers."""
    if not numbers:
        raise ValueError("Cannot calculate variance of empty list")
    
    n = len(numbers)
    mean = sum(numbers) / n
    variance_sum = sum((x - mean) ** 2 for x in numbers)
    return variance_sum / n

def main():
    # Create calculator tools
    tools = [add, subtract, multiply, divide, power, sqrt, variance]
    
    # Create system prompt
    system_prompt = """
    You are a helpful calculator assistant. You have access to these mathematical functions:
    - add(x, y): Add two numbers
    - subtract(x, y): Subtract y from x  
    - multiply(x, y): Multiply two numbers
    - divide(x, y): Divide x by y
    - power(base, exponent): Raise base to power of exponent
    - sqrt(x): Calculate square root of x
    - variance(numbers): Calculate variance of a list of numbers
    
    Use these functions to perform calculations and explain your work.
    """
    
    # Create agent
    bedrock_model = BedrockModel(
        model_id="us.amazon.nova-lite-v1:0",
        temperature=0.3,
    )
    agent = Agent(model=bedrock_model, system_prompt=system_prompt, tools=tools)
    
    print("Simple Calculator Agent Ready! Type 'exit' to quit.\n")
    
    while True:
        user_input = input("Question: ")
        
        if user_input.lower() in ["exit", "quit"]:
            break
            
        print("\nThinking...\n")
        response = agent(user_input)
        print(f"Answer: {response}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")