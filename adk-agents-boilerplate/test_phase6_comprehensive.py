#!/usr/bin/env python3
"""Phase 6 - Comprehensive Testing and Validation.

This test suite validates the entire V2 implementation:
- All 24 agents creation
- Tool availability and execution
- Model configuration
- Sub-agent orchestration
- Error handling
- Performance metrics
"""

import asyncio
import logging
import time
from typing import Dict, List, Any, Tuple
import json

from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
from agents.master_architect.adk_integration.adk_imports import ADK_AVAILABLE
from agents.master_architect.adk_integration.tool_functions import list_available_tools
from agents.master_architect.adk_integration.model_configuration import (
    get_model_for_agent, get_usage_report, model_config
)
from agents.master_architect.routing.agent_definitions_v2 import (
    UNIVERSAL_24_AGENTS, AgentCategory, get_agents_by_category
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ComprehensiveTestSuite:
    """Comprehensive test suite for V2 implementation."""
    
    def __init__(self):
        self.factory = ADKAgentFactory()
        self.results = {
            "agent_creation": {},
            "tool_availability": {},
            "model_assignment": {},
            "sub_agent_creation": {},
            "performance_metrics": {},
            "errors": []
        }
        self.start_time = time.time()
    
    async def test_all_agents_creation(self) -> bool:
        """Test creation of all 24 universal agents."""
        print("\n" + "="*60)
        print("TESTING ALL 24 AGENTS CREATION")
        print("="*60)
        
        success_count = 0
        failed_agents = []
        
        for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
            try:
                start = time.time()
                agent = await self.factory.create_agent(agent_def)
                creation_time = time.time() - start
                
                # Verify agent was created
                if agent:
                    success_count += 1
                    self.results["agent_creation"][agent_def.name] = {
                        "status": "success",
                        "creation_time": creation_time,
                        "agent_type": agent_def.agent_type,
                        "model": str(getattr(agent, 'model', 'Unknown'))
                    }
                    print(f"✓ {agent_def.name} ({agent_def.agent_type}) - {creation_time:.2f}s")
                else:
                    raise ValueError("Agent creation returned None")
                    
            except Exception as e:
                failed_agents.append((agent_def.name, str(e)))
                self.results["agent_creation"][agent_def.name] = {
                    "status": "failed",
                    "error": str(e)
                }
                self.results["errors"].append({
                    "test": "agent_creation",
                    "agent": agent_def.name,
                    "error": str(e)
                })
                print(f"✗ {agent_def.name} - Failed: {e}")
        
        print(f"\nAgent Creation Summary:")
        print(f"  Success: {success_count}/24")
        print(f"  Failed: {len(failed_agents)}")
        
        if failed_agents:
            print(f"\nFailed Agents:")
            for name, error in failed_agents:
                print(f"  - {name}: {error}")
        
        return len(failed_agents) == 0
    
    async def test_tool_availability(self) -> bool:
        """Test that all required tools are available."""
        print("\n" + "="*60)
        print("TESTING TOOL AVAILABILITY")
        print("="*60)
        
        available_tools = set(list_available_tools())
        print(f"Total tools available: {len(available_tools)}")
        
        missing_tools_by_agent = {}
        all_missing_tools = set()
        
        for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
            required_tools = set(agent_def.tools)
            missing = required_tools - available_tools
            
            if missing:
                missing_tools_by_agent[agent_def.name] = list(missing)
                all_missing_tools.update(missing)
                
            self.results["tool_availability"][agent_def.name] = {
                "required": len(required_tools),
                "available": len(required_tools - missing),
                "missing": list(missing)
            }
        
        if missing_tools_by_agent:
            print(f"\n⚠️  Agents with missing tools:")
            for agent_name, missing in missing_tools_by_agent.items():
                print(f"  {agent_name}: {missing}")
            print(f"\nTotal unique missing tools: {len(all_missing_tools)}")
        else:
            print("✓ All required tools are available!")
        
        return len(all_missing_tools) == 0
    
    async def test_model_configuration(self) -> bool:
        """Test model configuration for different scenarios."""
        print("\n" + "="*60)
        print("TESTING MODEL CONFIGURATION")
        print("="*60)
        
        test_scenarios = [
            # (category, complexity, expected_characteristics)
            (AgentCategory.PLANNING, 0.9, {"speed": ["medium", "slow"], "context": "large"}),
            (AgentCategory.EXECUTION, 0.2, {"speed": ["very_fast", "fast"], "context": "any"}),
            (AgentCategory.REASONING, 0.8, {"speed": ["medium", "slow"], "context": "large"}),
            (AgentCategory.INTERFACE, 0.5, {"speed": ["fast", "medium"], "context": "any"}),
            (AgentCategory.MONITORING, 0.3, {"speed": ["very_fast", "fast"], "context": "any"}),
        ]
        
        all_passed = True
        
        for category, complexity, expected in test_scenarios:
            model = get_model_for_agent(f"Test {category.value} Agent", category.value, complexity)
            model_info = model_config.get_model_info(str(model))
            
            if model_info:
                speed = model_info.get("performance", {}).get("speed", "unknown")
                context = model_info.get("capabilities", {}).get("context_window", 0)
                
                speed_ok = speed in expected["speed"]
                context_ok = expected["context"] == "any" or (
                    expected["context"] == "large" and context > 100000
                )
                
                status = "✓" if speed_ok and context_ok else "✗"
                print(f"{status} {category.value} (complexity={complexity}): "
                      f"{model_info.get('name', 'Unknown')} - "
                      f"speed={speed}, context={context:,}")
                
                if not (speed_ok and context_ok):
                    all_passed = False
                    self.results["errors"].append({
                        "test": "model_configuration",
                        "category": category.value,
                        "error": f"Unexpected model characteristics"
                    })
            else:
                print(f"✗ {category.value}: No model info found for {model}")
                all_passed = False
        
        self.results["model_assignment"]["test_passed"] = all_passed
        return all_passed
    
    async def test_sub_agent_orchestration(self) -> bool:
        """Test agents with sub-agents (orchestration types)."""
        print("\n" + "="*60)
        print("TESTING SUB-AGENT ORCHESTRATION")
        print("="*60)
        
        orchestration_agents = [
            agent_def for agent_def in UNIVERSAL_24_AGENTS.values()
            if agent_def.sub_agents
        ]
        
        print(f"Found {len(orchestration_agents)} orchestration agents")
        
        all_passed = True
        
        for agent_def in orchestration_agents:
            try:
                # Create the orchestration agent
                agent = await self.factory.create_agent(agent_def)
                
                # Check if sub-agents were created
                sub_agents = getattr(agent, 'sub_agents', [])
                expected_count = len(agent_def.sub_agents)
                actual_count = len(sub_agents) if sub_agents else 0
                
                if actual_count == expected_count:
                    print(f"✓ {agent_def.name}: Created {actual_count} sub-agents")
                    self.results["sub_agent_creation"][agent_def.name] = {
                        "status": "success",
                        "expected": expected_count,
                        "actual": actual_count
                    }
                else:
                    print(f"✗ {agent_def.name}: Expected {expected_count} sub-agents, got {actual_count}")
                    all_passed = False
                    self.results["sub_agent_creation"][agent_def.name] = {
                        "status": "mismatch",
                        "expected": expected_count,
                        "actual": actual_count
                    }
                    
            except Exception as e:
                print(f"✗ {agent_def.name}: Failed - {e}")
                all_passed = False
                self.results["sub_agent_creation"][agent_def.name] = {
                    "status": "failed",
                    "error": str(e)
                }
                self.results["errors"].append({
                    "test": "sub_agent_orchestration",
                    "agent": agent_def.name,
                    "error": str(e)
                })
        
        return all_passed
    
    async def test_tool_execution(self) -> bool:
        """Test actual tool execution with sample agents."""
        print("\n" + "="*60)
        print("TESTING TOOL EXECUTION")
        print("="*60)
        
        # Test a few key tools
        test_tools = [
            ("decompose_goal", {"goal": "Build a web application", "max_depth": 2}),
            ("analyze_logic", {"statement": "If A then B. A is true. Therefore B.", "logic_type": "deductive"}),
            ("store_memory", {"key": "test_key", "value": {"data": "test_value"}}),
            ("evaluate_quality", {"content": "This is a test content", "criteria": ["accuracy", "clarity"]}),
        ]
        
        from agents.master_architect.adk_integration.tool_functions import get_tool_function
        
        all_passed = True
        
        for tool_name, params in test_tools:
            try:
                tool_func = get_tool_function(tool_name)
                if tool_func:
                    start = time.time()
                    result = await tool_func(**params)
                    execution_time = time.time() - start
                    
                    if result and isinstance(result, dict):
                        print(f"✓ {tool_name}: Executed in {execution_time:.3f}s")
                    else:
                        print(f"✗ {tool_name}: Invalid result type")
                        all_passed = False
                else:
                    print(f"✗ {tool_name}: Tool not found")
                    all_passed = False
                    
            except Exception as e:
                print(f"✗ {tool_name}: Execution failed - {e}")
                all_passed = False
                self.results["errors"].append({
                    "test": "tool_execution",
                    "tool": tool_name,
                    "error": str(e)
                })
        
        return all_passed
    
    async def test_performance_metrics(self) -> None:
        """Collect and analyze performance metrics."""
        print("\n" + "="*60)
        print("PERFORMANCE METRICS")
        print("="*60)
        
        # Agent creation times
        creation_times = [
            result["creation_time"] 
            for result in self.results["agent_creation"].values()
            if "creation_time" in result
        ]
        
        if creation_times:
            avg_creation = sum(creation_times) / len(creation_times)
            max_creation = max(creation_times)
            min_creation = min(creation_times)
            
            print(f"\nAgent Creation Performance:")
            print(f"  Average: {avg_creation:.3f}s")
            print(f"  Min: {min_creation:.3f}s")
            print(f"  Max: {max_creation:.3f}s")
            
            self.results["performance_metrics"]["agent_creation"] = {
                "average": avg_creation,
                "min": min_creation,
                "max": max_creation,
                "total_agents": len(creation_times)
            }
        
        # Model usage report
        usage_report = get_usage_report()
        if usage_report["usage_by_model"]:
            print(f"\nModel Usage Distribution:")
            for model, stats in usage_report["usage_by_model"].items():
                print(f"  {model}: {stats['total_calls']} calls")
        
        # Overall test execution time
        total_time = time.time() - self.start_time
        print(f"\nTotal Test Execution Time: {total_time:.2f}s")
        
        self.results["performance_metrics"]["total_execution_time"] = total_time
    
    async def run_all_tests(self) -> bool:
        """Run all tests and generate report."""
        print("\n" + "="*80)
        print("MASTER ARCHITECT V2 - COMPREHENSIVE TEST SUITE")
        print(f"ADK Available: {ADK_AVAILABLE}")
        print("="*80)
        
        test_results = {
            "agent_creation": await self.test_all_agents_creation(),
            "tool_availability": await self.test_tool_availability(),
            "model_configuration": await self.test_model_configuration(),
            "sub_agent_orchestration": await self.test_sub_agent_orchestration(),
            "tool_execution": await self.test_tool_execution(),
        }
        
        # Collect performance metrics
        await self.test_performance_metrics()
        
        # Generate summary
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        
        all_passed = all(test_results.values())
        passed_count = sum(1 for v in test_results.values() if v)
        
        for test_name, passed in test_results.items():
            status = "✓ PASSED" if passed else "✗ FAILED"
            print(f"{test_name.ljust(25)}: {status}")
        
        print(f"\nOverall: {passed_count}/{len(test_results)} tests passed")
        
        if self.results["errors"]:
            print(f"\nTotal Errors: {len(self.results['errors'])}")
        
        # Save detailed results
        with open("test_results_phase6.json", "w") as f:
            json.dump(self.results, f, indent=2)
        print(f"\nDetailed results saved to: test_results_phase6.json")
        
        return all_passed


async def main():
    """Run comprehensive test suite."""
    test_suite = ComprehensiveTestSuite()
    success = await test_suite.run_all_tests()
    
    if success:
        print("\n✅ ALL TESTS PASSED! V2 Implementation is ready.")
    else:
        print("\n❌ Some tests failed. Please review the results.")
    
    return success


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)