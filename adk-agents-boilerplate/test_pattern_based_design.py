#!/usr/bin/env python3
"""Test the new pattern-based design workflow in Master Architect."""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.master_architect.architect_core import MasterArchitectAgent
from agents.master_architect.models import WorkflowState, AgentDesignSpec

async def test_pattern_based_agent_creation():
    """Test creating an agent using the new pattern-based approach."""
    print("🚀 Testing Pattern-Based Agent Design with Master Architect\n")
    
    # Initialize Master Architect
    architect = MasterArchitectAgent()
    session_id = "test_pattern_session"
    
    # Simulate the pattern-based workflow
    print("1️⃣ Starting with pattern selection...\n")
    
    # First, let's see what patterns are available
    response = await architect.process_request("I want to create an agent using a pattern", session_id)
    print(f"Master Architect: {response.message}\n")
    
    # Select Research & Analysis pattern
    print("2️⃣ Selecting Research & Analysis pattern...\n")
    response = await architect.process_request("I want to use the Research & Analysis pattern", session_id)
    print(f"Master Architect: {response.message}\n")
    
    # Configure the agent based on the pattern
    print("3️⃣ Configuring agent details...\n")
    
    # Provide domain
    response = await architect.process_request("The domain is financial market analysis", session_id)
    print(f"Master Architect: {response.message}\n")
    
    # Provide purpose
    response = await architect.process_request("Analyze stock market trends and provide investment insights", session_id)
    print(f"Master Architect: {response.message}\n")
    
    # Continue through remaining steps (simulate quick completion)
    steps = [
        "Target users are individual investors and financial advisors",
        "Follow SEC regulations and financial advisory standards",
        "Analyze market data, identify trends, generate reports",
        "Use professional tone with clear disclaimers",
        "Add analytics_module, data_validation_module",
        "Use markdown format with charts when possible",
        "Yes, proceed with simulation",
        "deploy"
    ]
    
    for step_input in steps:
        response = await architect.process_request(step_input, session_id)
        if "Agent Generation Complete" in response.message:
            print("\n" + "="*60)
            print(response.message)
            print("="*60)
        else:
            print(f"Step completed: {step_input[:50]}...")
    
    # Verify the agent was saved
    if response.data and response.data.get("saved_path"):
        saved_path = response.data["saved_path"]
        print(f"\n✅ Agent successfully saved to: {saved_path}")
        
        # List the created files
        print("\n📁 Created files:")
        for root, dirs, files in os.walk(saved_path):
            level = root.replace(saved_path, '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files:
                print(f"{subindent}{file}")

async def test_workflow_agent_pattern():
    """Test creating a workflow orchestration agent."""
    print("\n\n🔄 Testing Workflow Orchestration Pattern\n")
    
    architect = MasterArchitectAgent()
    session_id = "test_workflow_session"
    
    # Create a data processing pipeline agent
    workflow_steps = [
        "I want to create a workflow orchestration agent",
        "Select the ETL Pipeline pattern",
        "The domain is data engineering",
        "Process CSV files, transform data, and load into database",
        "Data engineers and analysts",
        "GDPR compliance for data handling",
        "Extract from CSV, validate data, transform format, load to database",
        "Use professional tone",
        "Add data_validation_module, error_handling_module",
        "JSON format for status updates",
        "Yes, run simulation",
        "generate"
    ]
    
    for step in workflow_steps:
        response = await architect.process_request(step, session_id)
        if "Agent Generation Complete" in response.message:
            print(f"\n✅ Workflow agent created: {response.data.get('agent_name')}")
        else:
            print(f"Processing: {step[:40]}...")

async def main():
    """Run all tests."""
    try:
        # Test pattern-based design
        await test_pattern_based_agent_creation()
        
        # Test workflow orchestration pattern
        await test_workflow_agent_pattern()
        
        print("\n\n🎉 All tests completed successfully!")
        print("\n💡 Next steps:")
        print("1. Navigate to the created agent directories")
        print("2. Run 'poetry install' to install dependencies")
        print("3. Test with 'adk run .'")
        print("4. Deploy with 'python deployment/deploy.py --project YOUR_PROJECT --create'")
        
    except Exception as e:
        print(f"\n❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())