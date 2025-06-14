"""Demo script for Master Architect Agent - Building a Startup Pitch Critic GPT."""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath('.'))

# Import directly to avoid circular imports
from agents.master_architect.architect_core import MasterArchitectAgent
from agents.master_architect.models import WorkflowStep


async def demo_master_architect():
    """Demonstrate building a Startup Pitch Critic GPT."""
    print("=" * 80)
    print("🚀 MASTER ARCHITECT DEMO - Building a Startup Pitch Critic GPT")
    print("=" * 80)
    
    # Create Master Architect instance
    architect = MasterArchitectAgent()
    session_id = "demo_startup_critic_001"
    
    print("\n📋 Available Capabilities:")
    capabilities = architect.get_capabilities()
    for i, cap in enumerate(capabilities[:4], 1):
        print(f"  {i}. {cap}")
    print(f"  ... and {len(capabilities) - 4} more\n")
    
    # Step 1: Project Initiation
    print("─" * 60)
    print("STEP 1: PROJECT INITIATION")
    print("─" * 60)
    
    response = await architect.process_request(
        """I want to build a Startup Pitch Critic GPT. 
        Domain: business analysis and venture capital
        Purpose: analyze business ideas, provide SWOT analysis, and give investment-readiness scores
        Target users: entrepreneurs and startup founders
        Output format: structured analysis reports
        Ethical guardrails: yes, avoid biased investment advice""",
        session_id
    )
    print(f"Response: {response.message[:300]}...\n")
    
    # Step 2: Domain Knowledge
    print("─" * 60)
    print("STEP 2: DOMAIN KNOWLEDGE")
    print("─" * 60)
    
    response = await architect.process_request(
        """Regulations: SEC investment guidelines, fair lending practices
        Knowledge bases: venture capital best practices, startup evaluation frameworks, 
        market analysis methodologies, SWOT analysis frameworks
        Edge cases: handle pre-revenue startups, international markets, regulatory differences""",
        session_id
    )
    print(f"Response: {response.message[:300]}...\n")
    
    # Step 3: Pipeline Design
    print("─" * 60)
    print("STEP 3: PIPELINE DESIGN")
    print("─" * 60)
    
    response = await architect.process_request(
        """Core tasks:
        1. Analyze business model and value proposition
        2. Conduct SWOT analysis (Strengths, Weaknesses, Opportunities, Threats)
        3. Evaluate market size and competition
        4. Assess team capabilities and experience
        5. Calculate investment readiness score
        6. Provide actionable feedback and recommendations
        
        Input: Business pitch description, market data, team info
        Decision rules: Use VC evaluation criteria, market validation signals
        Logic flow: Input validation → Business analysis → Market evaluation → 
                   Team assessment → SWOT generation → Scoring → Recommendations""",
        session_id
    )
    print(f"Response: {response.message[:300]}...\n")
    
    # Step 4: Ethical & Safety
    print("─" * 60)
    print("STEP 4: ETHICAL & SAFETY DESIGN")
    print("─" * 60)
    
    response = await architect.process_request(
        """1. Yes, detect and avoid bias
        2. Professional tone
        3. Yes, avoid legally risky advice
        4. Yes, flag unverified claims
        5. Safety boundaries: no guarantees of investment success, 
           disclaimer about professional advice, avoid discriminatory language""",
        session_id
    )
    print(f"Response: {response.message[:300]}...\n")
    
    # Step 5: Module Selection
    print("─" * 60)
    print("STEP 5: MODULE SELECTION")
    print("─" * 60)
    
    response = await architect.process_request(
        "2, 4, 6, 8",  # Bias detection, Dialogue manager, Legal analyzer, Financial simulator
        session_id
    )
    print(f"Response: {response.message[:300]}...\n")
    
    # Step 6: Output Format
    print("─" * 60)
    print("STEP 6: OUTPUT FORMAT")
    print("─" * 60)
    
    response = await architect.process_request(
        "5",  # Research summaries format
        session_id
    )
    print(f"Response: {response.message[:300]}...\n")
    
    # Step 7: Simulation
    print("─" * 60)
    print("STEP 7: SIMULATION")
    print("─" * 60)
    
    response = await architect.process_request(
        """Analyze this startup: TechVenture is a B2B SaaS platform that uses AI 
        to automate customer support. We have 10 pilot customers and $50K MRR. 
        Our team has 3 engineers and 1 business person. Seeking $2M seed round.""",
        session_id
    )
    print(f"Simulation Response:\n{response.message}\n")
    
    # Check progress
    print("─" * 60)
    print("CHECKING PROGRESS")
    print("─" * 60)
    
    response = await architect.process_request("status", session_id)
    print(response.message)
    
    # Step 8: Review before generation
    print("\n─" * 60)
    print("STEP 8: REVIEW DESIGN")
    print("─" * 60)
    
    response = await architect.process_request("review", session_id)
    print(response.message)
    
    print("\n" + "=" * 80)
    print("✅ DEMO COMPLETE - Startup Pitch Critic GPT Design Ready!")
    print("=" * 80)
    print("\nTo generate the actual agent code, you would type: 'generate'")
    print("The Master Architect would then create:")
    print("  - Complete agent implementation")
    print("  - Configuration files")
    print("  - Tests and documentation")
    print("  - Deployment instructions")


async def quick_test():
    """Quick test of basic functionality."""
    print("\n🧪 QUICK TEST - Basic Master Architect Functionality\n")
    
    architect = MasterArchitectAgent()
    
    # Test 1: Check modules
    print("Available Modules:")
    modules = architect.module_registry.list_all_modules()
    for module in modules[:5]:
        print(f"  - {module.name}: {module.description}")
    print(f"  ... and {len(modules) - 5} more modules\n")
    
    # Test 2: Simple interaction
    response = await architect.process_request(
        "I want to build a simple chatbot",
        "quick_test_001"
    )
    print(f"Test Response: {response.message[:200]}...")
    

if __name__ == "__main__":
    print("Select demo:")
    print("1. Full Startup Pitch Critic Demo")
    print("2. Quick Functionality Test")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        asyncio.run(demo_master_architect())
    else:
        asyncio.run(quick_test())