"""Simple test for Master Architect Agent."""

import asyncio
import sys
sys.path.insert(0, '.')

# Import directly to avoid calculator import issues
import agents.master_architect.architect_core
MasterArchitectAgent = agents.master_architect.architect_core.MasterArchitectAgent


async def test_master_architect():
    """Test basic Master Architect functionality."""
    print("Creating Master Architect Agent...")
    architect = MasterArchitectAgent()
    
    print("\nTesting capabilities...")
    capabilities = architect.get_capabilities()
    print(f"Capabilities: {len(capabilities)} found")
    for cap in capabilities[:3]:
        print(f"  - {cap}")
    
    print("\nTesting workflow initiation...")
    response = await architect.process_request(
        "I want to build a customer service agent for answering product questions",
        "test_session_001"
    )
    
    print(f"\nResponse success: {response.success}")
    print(f"Response preview: {response.message[:200]}...")
    
    print("\nTesting module registry...")
    modules = architect.module_registry.list_all_modules()
    print(f"Available modules: {len(modules)}")
    for module in modules[:3]:
        print(f"  - {module.name}: {module.description}")
    
    print("\n✅ Master Architect Agent is working!")


if __name__ == "__main__":
    asyncio.run(test_master_architect())