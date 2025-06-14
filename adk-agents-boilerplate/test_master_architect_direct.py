#!/usr/bin/env python3
"""Direct test of Master Architect with manual workflow progression."""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.master_architect.architect_core import MasterArchitectAgent
from agents.master_architect.models import WorkflowState, AgentDesignSpec, WorkflowStep

async def test_direct_agent_generation():
    """Test generating an agent by directly populating the design spec."""
    print("🚀 Direct Test of Master Architect Agent Generation\n")
    
    # Initialize Master Architect
    architect = MasterArchitectAgent()
    session_id = "direct_test_session"
    
    # Create a complete design spec directly
    spec = AgentDesignSpec(
        name="market-analyst",
        display_name="Market Analyst Agent", 
        description="An AI agent specialized in financial market analysis",
        domain="financial market analysis",
        purpose="Analyze stock market trends and provide investment insights",
        target_users=["individual investors", "financial advisors"],
        
        # Domain Knowledge
        regulations=["SEC regulations", "Financial advisory standards"],
        standards=["FINRA guidelines", "Investment Company Act"],
        knowledge_bases=["Market data APIs", "Financial news sources"],
        edge_cases=["Market volatility", "After-hours trading"],
        
        # Pipeline Design  
        core_tasks=[
            "Analyze market data",
            "Identify trends and patterns",
            "Generate investment reports",
            "Risk assessment"
        ],
        input_types=["stock symbols", "market data", "time ranges"],
        logic_flow="Input validation → Data retrieval → Analysis → Report generation",
        
        # Ethical & Safety
        ethical_guidelines=[
            "Always include risk disclaimers",
            "No guaranteed return promises",
            "Transparent about limitations"
        ],
        bias_detection=True,
        emotional_tone="professional",
        
        # Modules
        selected_modules=[
            "analytics_module",
            "data_validation_module", 
            "memory_module",
            "web_research_module"
        ],
        
        # Output
        output_format="markdown",
        
        # Pattern-based fields
        agent_type="LlmAgent",
        base_pattern="research_analysis",
        tools_required=["web_search", "data_analysis"],
        
        # Validation
        simulation_passed=True
    )
    
    # Create workflow state with completed steps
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
    
    # Now trigger generation
    print("📦 Generating agent package...\n")
    response = await architect.process_request("generate", session_id)
    
    print(response.message)
    
    if response.success and response.data.get("saved_path"):
        print(f"\n✨ Success! Agent saved to: {response.data['saved_path']}")
        
        # Verify files were created
        saved_path = response.data['saved_path']
        if os.path.exists(saved_path):
            print("\n📁 Verifying created files:")
            for item in os.listdir(saved_path):
                item_path = os.path.join(saved_path, item)
                if os.path.isdir(item_path):
                    print(f"  📂 {item}/")
                    for subitem in os.listdir(item_path):
                        print(f"    📄 {subitem}")
                else:
                    print(f"  📄 {item}")

async def main():
    """Run the test."""
    try:
        await test_direct_agent_generation()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())