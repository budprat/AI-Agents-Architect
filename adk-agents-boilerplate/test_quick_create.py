#!/usr/bin/env python3
"""Test quick create functionality in Master Architect."""

import asyncio
from agents.master_architect.architect_core import MasterArchitectAgent


async def test_quick_create():
    """Test the quick create agent functionality."""
    architect = MasterArchitectAgent()
    session_id = "test_session_123"
    
    print("Testing Master Architect Quick Create Feature")
    print("=" * 60)
    print("\nThis feature allows natural language agent creation using 'quick: <description>'\n")
    
    # Test 1: Customer Service Agent
    print("1. Creating Customer Service Agent...")
    print("-" * 60)
    response = await architect.process_request(
        "quick: create a customer service chatbot that can answer product questions, handle complaints, and remember past conversations",
        session_id
    )
    print(response.message)
    print("\n")
    
    # Test 2: Data Analysis Agent
    print("2. Creating Data Analysis Agent...")
    print("-" * 60)
    session_id2 = "test_session_456"
    response = await architect.process_request(
        "quick: build a data analysis agent that can process CSV files, generate insights, and create visualizations",
        session_id2
    )
    print(response.message)
    print("\n")
    
    # Test 3: Medical Research Assistant
    print("3. Creating Medical Research Assistant...")
    print("-" * 60)
    session_id3 = "test_session_789"
    response = await architect.process_request(
        "quick: make a medical research assistant that can analyze symptoms, search medical literature, and provide evidence-based recommendations with proper disclaimers",
        session_id3
    )
    print(response.message)
    print("\n")
    
    # Show how to deploy one of the created agents
    print("4. Deploying the Customer Service Agent...")
    print("-" * 60)
    deploy_response = await architect.process_request("deploy", session_id)
    if deploy_response.status == "success":
        print("✅ Agent successfully generated and ready for deployment!")
    else:
        print(deploy_response.message)


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════╗
║          Master Architect Quick Create Demonstration         ║
╠══════════════════════════════════════════════════════════════╣
║  This demonstrates the new natural language agent creation   ║
║  feature that uses Requirements Mapping to automatically     ║
║  translate descriptions into technical specifications.       ║
╚══════════════════════════════════════════════════════════════╝
""")
    
    asyncio.run(test_quick_create())