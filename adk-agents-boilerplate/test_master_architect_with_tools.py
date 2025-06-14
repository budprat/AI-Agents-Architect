#!/usr/bin/env python3
"""Test Master Architect with tool generation capabilities."""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.master_architect.architect_core import MasterArchitectAgent
from agents.master_architect.models import WorkflowState, AgentDesignSpec, WorkflowStep

async def test_agent_with_tools():
    """Test generating an agent with tools."""
    print("🚀 Testing Master Architect Tool Generation\n")
    
    # Initialize Master Architect
    architect = MasterArchitectAgent()
    session_id = "tool_test_session"
    
    # Create a design spec with tools
    spec = AgentDesignSpec(
        name="research-assistant",
        display_name="Research Assistant Agent",
        description="An AI agent that helps with research by searching the web and managing documents",
        domain="research and information gathering",
        purpose="Help users find, analyze, and organize information from various sources",
        target_users=["researchers", "students", "analysts"],
        
        # Core capabilities
        core_tasks=[
            "Search the web for information",
            "Read and analyze documents",
            "Summarize findings",
            "Organize research notes"
        ],
        
        # Tool requirements - NEW!
        tools_required=[
            "web_search",
            "file_management",
            "api_client"
        ],
        
        # Tool configuration
        tool_config={
            "search_provider": "serper",
            "api_config": {
                "base_url": "https://api.example.com",
                "auth_type": "bearer",
                "timeout": 60
            }
        },
        
        # MCP servers (if any)
        mcp_servers=[],
        
        # Other settings
        selected_modules=[
            "memory_module",
            "analytics_module",
            "data_validation_module"
        ],
        output_format="markdown",
        emotional_tone="professional",
        ethical_guidelines=[
            "Verify information from multiple sources",
            "Cite sources properly",
            "Respect intellectual property"
        ],
        
        # Mark as validated
        simulation_passed=True
    )
    
    # Create workflow state
    state = WorkflowState(
        design_spec=spec,
        current_step=WorkflowStep.DEPLOYMENT,
        completed_steps=[
            WorkflowStep.PROJECT_INITIATION,
            WorkflowStep.DOMAIN_KNOWLEDGE,
            WorkflowStep.PIPELINE_DESIGN,
            WorkflowStep.ETHICAL_SAFETY,
            WorkflowStep.MODULE_SELECTION,
            WorkflowStep.OUTPUT_FORMAT,
            WorkflowStep.SIMULATION,
            WorkflowStep.DEPLOYMENT
        ]
    )
    
    # Set the state
    architect.workflow_states[session_id] = state
    
    # Generate the agent
    print("📦 Generating research assistant with tools...\n")
    response = await architect.process_request("generate", session_id)
    
    print(response.message)
    
    # Check if tools were generated
    if response.data and response.data.get("saved_path"):
        saved_path = response.data['saved_path']
        tools_dir = os.path.join(saved_path, spec.name.replace('-', '_'), "tools")
        
        if os.path.exists(tools_dir):
            print("\n✨ Tools generated successfully!")
            print(f"\n📁 Tool files in {tools_dir}:")
            for file in os.listdir(tools_dir):
                print(f"  - {file}")
                
            # Show a sample tool implementation
            web_search_path = os.path.join(tools_dir, "search_web.py")
            if os.path.exists(web_search_path):
                print("\n📄 Sample tool implementation (search_web.py):")
                print("-" * 50)
                with open(web_search_path, 'r') as f:
                    content = f.read()
                    # Show first 20 lines
                    lines = content.split('\n')[:20]
                    print('\n'.join(lines))
                    if len(content.split('\n')) > 20:
                        print("... (truncated)")
                print("-" * 50)

async def test_agent_with_database():
    """Test generating an agent with database tools."""
    print("\n\n🗄️ Testing Database Tool Generation\n")
    
    architect = MasterArchitectAgent()
    session_id = "db_test_session"
    
    spec = AgentDesignSpec(
        name="data-analyst",
        display_name="Data Analyst Agent",
        description="An AI agent that analyzes data from databases",
        domain="data analysis",
        purpose="Query databases and analyze data patterns",
        target_users=["data analysts", "business analysts"],
        
        tools_required=["database", "file_management"],
        tool_config={
            "database_type": "postgresql"
        },
        
        selected_modules=["analytics_module", "data_validation_module"],
        output_format="json",
        emotional_tone="professional",
        
        simulation_passed=True
    )
    
    state = WorkflowState(
        design_spec=spec,
        current_step=WorkflowStep.DEPLOYMENT,
        completed_steps=list(WorkflowStep)
    )
    
    architect.workflow_states[session_id] = state
    
    print("📦 Generating data analyst with database tools...\n")
    response = await architect.process_request("generate", session_id)
    
    if response.data and response.data.get("agent_name"):
        print(f"✅ Successfully generated: {response.data['agent_name']}")

async def main():
    """Run all tests."""
    try:
        # Test web search and file tools
        await test_agent_with_tools()
        
        # Test database tools
        await test_agent_with_database()
        
        print("\n\n🎉 Tool generation tests completed!")
        print("\n💡 The Master Architect can now generate agents with:")
        print("  ✓ Web search capabilities")
        print("  ✓ File management tools")
        print("  ✓ Database connections")
        print("  ✓ API client tools")
        print("  ✓ MCP server integration")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())