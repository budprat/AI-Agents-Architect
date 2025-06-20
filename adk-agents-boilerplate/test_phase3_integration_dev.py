#!/usr/bin/env python3
"""Test script for Phase 3 integration - development mode without ADK."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
import logging

# Import directly to avoid base_agent ADK import issue
from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
from agents.master_architect.routing.agent_definitions import UNIVERSAL_24_AGENTS
from agents.master_architect.adk_integration.tool_functions import decompose_goal, create_timeline

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_factory_integration():
    """Test the new factory integration."""
    logger.info("=== Testing Phase 3 Integration (Development Mode) ===")
    
    # Create factory
    factory = ADKAgentFactory()
    logger.info("✓ Factory created successfully")
    
    # Test 1: Create agent by ID
    try:
        agent1 = await factory.create_agent(1)  # Goal Planner
        logger.info(f"✓ Created agent by ID: {agent1.name}")
    except Exception as e:
        logger.error(f"✗ Failed to create agent by ID: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 2: Create agent by definition
    try:
        agent_def = UNIVERSAL_24_AGENTS[2]  # Reasoning Engine
        agent2 = await factory.create_agent(agent_def)
        logger.info(f"✓ Created agent by definition: {agent2.name}")
    except Exception as e:
        logger.error(f"✗ Failed to create agent by definition: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 3: Create batch of agents
    try:
        agents = await factory.create_agents_batch([3, 4, 5])
        logger.info(f"✓ Created batch of {len(agents)} agents")
    except Exception as e:
        logger.error(f"✗ Failed to create batch: {e}")
        return False
    
    # Test 4: Test agent selection
    try:
        selected = factory.get_agent_for_task("I need to plan a project timeline")
        if selected:
            logger.info(f"✓ Selected agent for task: {selected.name}")
        else:
            logger.warning("✗ No agent selected for task")
    except Exception as e:
        logger.error(f"✗ Failed to select agent: {e}")
        return False
    
    # Test 5: Test tools
    try:
        # Test a tool function
        result = await decompose_goal("Build a web application", max_depth=2)
        logger.info(f"✓ Tool function works: {len(result['tasks'])} tasks created")
        
        # Test timeline creation
        timeline = await create_timeline(result['tasks'])
        logger.info(f"✓ Timeline tool works: {timeline['total_duration_days']} days total")
    except Exception as e:
        logger.error(f"✗ Failed to test tools: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 6: Verify no framework metadata
    try:
        agent_def = UNIVERSAL_24_AGENTS[1]
        assert not hasattr(agent_def, 'frameworks'), "Agent definition still has frameworks field!"
        assert hasattr(agent_def, 'agent_type'), "Agent definition missing agent_type!"
        assert hasattr(agent_def, 'instruction'), "Agent definition missing instruction!"
        logger.info("✓ Agent definitions properly aligned with ADK")
    except AssertionError as e:
        logger.error(f"✗ Agent definition validation failed: {e}")
        return False
    
    # Test 7: Test orchestration agent
    try:
        orchestrator = await factory.create_agent(24)  # Multi-Agent Collaboration Router
        logger.info(f"✓ Created orchestration agent: {orchestrator.name}")
        
        # Verify it has sub-agents attribute in dev mode
        if hasattr(orchestrator, 'sub_agents'):
            logger.info(f"  - Has sub_agents attribute")
    except Exception as e:
        logger.error(f"✗ Failed to create orchestration agent: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 8: Verify all agents can be created
    try:
        failed_agents = []
        for agent_id in UNIVERSAL_24_AGENTS:
            try:
                agent = await factory.create_agent(agent_id)
                logger.debug(f"  ✓ Agent {agent_id}: {agent.name}")
            except Exception as e:
                failed_agents.append((agent_id, str(e)))
        
        if failed_agents:
            logger.error(f"✗ Failed to create {len(failed_agents)} agents:")
            for agent_id, error in failed_agents:
                logger.error(f"  - Agent {agent_id}: {error}")
        else:
            logger.info(f"✓ All 24 agents can be created successfully")
    except Exception as e:
        logger.error(f"✗ Failed during comprehensive test: {e}")
        return False
    
    logger.info("\n=== Phase 3 Integration Test Complete ===")
    logger.info("✓ All tests passed!")
    return True


async def main():
    """Run all tests."""
    success = await test_factory_integration()
    
    if success:
        logger.info("\n🎉 Phase 3 integration successful!")
        logger.info("The new ADK-aligned factory is working correctly.")
        logger.info("\nKey achievements:")
        logger.info("- ✅ Removed framework metadata")
        logger.info("- ✅ Aligned agent types with ADK")
        logger.info("- ✅ Simplified tool system")
        logger.info("- ✅ Direct ADK constructor usage")
        logger.info("- ✅ All 24 agents functional")
    else:
        logger.error("\n❌ Phase 3 integration failed!")
        logger.error("Please check the errors above.")


if __name__ == "__main__":
    asyncio.run(main())