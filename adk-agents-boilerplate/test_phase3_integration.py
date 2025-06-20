#!/usr/bin/env python3
"""Test script for Phase 3 integration - verifying new ADK factory works."""

import asyncio
import logging
from agents.master_architect.adk_integration import ADKAgentFactory
from agents.master_architect.routing.agent_definitions import UNIVERSAL_24_AGENTS

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_factory_integration():
    """Test the new factory integration."""
    logger.info("=== Testing Phase 3 Integration ===")
    
    # Create factory
    factory = ADKAgentFactory()
    logger.info("✓ Factory created successfully")
    
    # Test 1: Create agent by ID
    try:
        agent1 = await factory.create_agent(1)  # Goal Planner
        logger.info(f"✓ Created agent by ID: {agent1.name}")
    except Exception as e:
        logger.error(f"✗ Failed to create agent by ID: {e}")
        return False
    
    # Test 2: Create agent by definition
    try:
        agent_def = UNIVERSAL_24_AGENTS[2]  # Reasoning Engine
        agent2 = await factory.create_agent(agent_def)
        logger.info(f"✓ Created agent by definition: {agent2.name}")
    except Exception as e:
        logger.error(f"✗ Failed to create agent by definition: {e}")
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
        from agents.master_architect.adk_integration.tool_functions import (
            decompose_goal, create_timeline
        )
        
        # Test a tool function
        result = await decompose_goal("Build a web application", max_depth=2)
        logger.info(f"✓ Tool function works: {len(result['tasks'])} tasks created")
    except Exception as e:
        logger.error(f"✗ Failed to test tools: {e}")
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
        
        # Verify it has sub-agents
        if hasattr(orchestrator, 'sub_agents') and orchestrator.sub_agents:
            logger.info(f"  - Has {len(orchestrator.sub_agents)} sub-agents")
    except Exception as e:
        logger.error(f"✗ Failed to create orchestration agent: {e}")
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
    else:
        logger.error("\n❌ Phase 3 integration failed!")
        logger.error("Please check the errors above.")


if __name__ == "__main__":
    asyncio.run(main())