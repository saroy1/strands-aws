#!/usr/bin/env python3
"""
# Agentic Workflow: Research Assistant

This example demonstrates an agentic workflow using Strands agents with web research capabilities.

## Key Features
- Specialized agent roles working in sequence
- Direct passing of information between workflow stages
- Web research using http_request and retrieve tools
- Fact-checking and information synthesis

## How to Run
1. Navigate to the example directory
2. Run: python research_assistant.py
3. Enter queries or claims at the prompt

## Example Queries
- "Thomas Edison invented the light bulb"
- "Tuesday comes before Monday in the week"

## Workflow Process
1. Researcher Agent: Gathers web information using multiple tools
2. Analyst Agent: Verifies facts and synthesizes findings
3. Writer Agent: Creates final report
"""

import concurrent.futures
import datetime
from strands import Agent
from strands.models import BedrockModel
from strands_tools import http_request, memory


# Global session memory agent
session_memory = Agent(
    model=BedrockModel(model_id="us.amazon.nova-lite-v1:0", temperature=0.1),
    tools=[memory],
    system_prompt="You manage session memory for research workflows. Store and retrieve previous research sessions."
)

def view_previous_sessions(query=None):
    """View previous research sessions, optionally filtered by query."""
    try:
        if query:
            sessions = session_memory.tool.memory(
                action="retrieve",
                query=query,
                min_score=0.2
            )
            print(f"\nPrevious sessions related to '{query}':")
        else:
            sessions = session_memory.tool.memory(
                action="retrieve",
                query="research session",
                min_score=0.1
            )
            print("\nAll previous research sessions:")
        
        if sessions:
            for i, session in enumerate(sessions[:5], 1):  # Show top 5
                print(f"\n{i}. {session}")
        else:
            print("No previous sessions found.")
    except Exception as e:
        print(f"Error retrieving sessions: {e}")

def run_research_workflow(user_input):
    """
    Run a three-agent workflow for research and fact-checking with web sources.
    Shows progress logs during execution but presents only the final report to the user.
    
    Args:
        user_input: Research query or claim to verify
        
    Returns:
        str: The final report from the Writer Agent
    """
    
    print(f"\nProcessing: '{user_input}'")
    
    # Check for related previous sessions
    print("Checking previous research sessions...")
    try:
        previous_sessions = session_memory.tool.memory(
            action="retrieve",
            query=f"research about {user_input}",
            min_score=0.3
        )
        if previous_sessions:
            print(f"Found {len(previous_sessions)} related previous sessions")
        else:
            print("No related previous sessions found")
    except:
        previous_sessions = []
        print("No previous sessions available")
    
    # Step 1: Researcher Agent with concurrent multi-source gathering and memory context
    print("\nStep 1: Researcher Agent gathering information from multiple sources simultaneously...")
    
    # Add previous session context to research
    memory_context = ""
    if previous_sessions:
        memory_context = f"\nPrevious related research:\n{str(previous_sessions)[:500]}..."

    bedrock_model = BedrockModel(
        model_id="us.amazon.nova-lite-v1:0",
        temperature=0.1,
    )
    
    def create_researcher_agent(source_focus):
        return Agent(
            model=bedrock_model,
            system_prompt=(
                f"You are a specialized Researcher Agent focused on {source_focus}. "
                "1. Search for information using your available tools "
                "2. Focus on reliable, authoritative sources "
                "3. Keep findings concise (under 200 words) with source URLs"
            ),
            tools=[http_request]
        )
    
    # Create multiple researcher agents for different source types
    researchers = {
        "academic": create_researcher_agent("academic and scientific sources"),
        "news": create_researcher_agent("recent news and current information"),
        "reference": create_researcher_agent("encyclopedic and reference sources")
    }
    
    # Define research tasks for concurrent execution with memory context
    research_tasks = [
        ("academic", f"Find academic/scientific information about: {user_input}{memory_context}"),
        ("news", f"Find recent news or current information about: {user_input}{memory_context}"),
        ("reference", f"Find encyclopedic or reference information about: {user_input}{memory_context}")
    ]
    
    # Execute research tasks concurrently
    def research_source(task):
        source_type, query = task
        try:
            result = researchers[source_type](query)
            return f"[{source_type.upper()} SOURCE]\n{result}"
        except Exception as e:
            return f"[{source_type.upper()} SOURCE - ERROR]\nFailed to gather information: {str(e)}"
    
    print("Gathering from academic, news, and reference sources...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        research_results = list(executor.map(research_source, research_tasks))
    
    # Combine all research findings
    researcher_response = "\n\n".join(research_results)
    
    # Extract only the relevant content from the researcher response
    research_findings = str(researcher_response)
    
    print("Research complete")
    print("Passing research findings to Analyst Agent...\n")
    
    # Step 2: Analyst Agent to verify facts
    print("Step 2: Analyst Agent analyzing findings...")
    
    analyst_agent = Agent(
        model=bedrock_model,
        system_prompt=(
            "You are an Analyst Agent that verifies information. "
            "1. For factual claims: Rate accuracy from 1-5 and correct if needed "
            "2. For research queries: Identify 3-5 key insights "
            "3. Evaluate source reliability and keep analysis under 400 words"
        ),
        callback_handler=None
    )

    analyst_response = analyst_agent(
        f"Analyze these findings about '{user_input}':\n\n{research_findings}",
    )
    
    # Extract only the relevant content from the analyst response
    analysis = str(analyst_response)
    
    print("Analysis complete")
    print("Passing analysis to Writer Agent...\n")
    
    # Step 3: Writer Agent to create report
    print("Step 3: Writer Agent creating final report...")
    
    writer_agent = Agent(
        model=bedrock_model,
        system_prompt=(
            "You are a Writer Agent that creates clear reports. "
            "1. For fact-checks: State whether claims are true or false "
            "2. For research: Present key insights in a logical structure "
            "3. Keep reports under 500 words with brief source mentions"
        )
    )
    
    # Execute the Writer Agent with the analysis (output is shown to user)
    final_report = writer_agent(
        f"Create a report on '{user_input}' based on this analysis:\n\n{analysis}"
    )
    
    print("Report creation complete")
    
    # Store this research session in memory
    print("Storing session in memory...")
    session_data = {
        "timestamp": datetime.datetime.now().isoformat(),
        "query": user_input,
        "research_findings": research_findings[:1000],  # Truncate for storage
        "analysis": analysis[:1000],
        "final_report": str(final_report)[:1000]
    }
    
    try:
        session_memory.tool.memory(
            action="store",
            content=f"Research session: {user_input}. Findings: {str(session_data)}"
        )
        print("Session stored successfully")
    except Exception as e:
        print(f"Failed to store session: {e}")
    
    # Return the final report
    return final_report


if __name__ == "__main__":
    # Print welcome message
    print("\nAgentic Workflow: Research Assistant\n")
    print("This demo shows Strands agents in a workflow with web research.")
    print("Try research questions or fact-check claims.")
    print("\nExamples:")
    print("- \"What are quantum computers?\"")
    print("- \"Lemon cures cancer\"")
    print("- \"Tuesday comes before Monday in the week\"")
    print("\nMemory Commands:")
    print("- 'history' - View all previous sessions")
    print("- 'history <topic>' - View sessions about specific topic")
    
    # Interactive loop
    while True:
        try:
            user_input = input("\n> ")
            if user_input.lower() == "exit":
                print("\nGoodbye!")
                break
            elif user_input.lower().startswith("history"):
                # Handle memory commands
                parts = user_input.split(" ", 1)
                query = parts[1] if len(parts) > 1 else None
                view_previous_sessions(query)
                continue
            
            # Process the input through the workflow of agents
            final_report = run_research_workflow(user_input)
        except KeyboardInterrupt:
            print("\n\nExecution interrupted. Exiting...")
            break
        except Exception as e:
            print(f"\nAn error occurred: {str(e)}")
            print("Please try a different request.")
