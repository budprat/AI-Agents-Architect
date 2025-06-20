#!/usr/bin/env python3
"""Debug model configuration issue."""

import asyncio
import traceback
from agents.master_architect.adk_integration.model_configuration import ModelConfiguration


async def debug_model_config():
    """Debug the model configuration issue."""
    print("=== Debugging Model Configuration ===\n")
    
    try:
        config = ModelConfiguration()
        print("✅ ModelConfiguration created successfully")
        
        # Test 1: Model selection
        test_cases = [
            ("DataAnalyst", "analytical", 0.7),
            ("CodeWriter", "technical", 0.5),
            ("Researcher", "research", 0.8),
        ]
        
        for agent_name, category, complexity in test_cases:
            try:
                model = config.get_model_for_agent(agent_name, category, complexity)
                print(f"✅ Model for {agent_name}: {config.get_model_info(model).get('name', str(model))}")
            except Exception as e:
                print(f"❌ Error getting model for {agent_name}: {e}")
                traceback.print_exc()
        
        # Test 2: Usage report
        try:
            report = config.get_usage_report()
            print(f"\n✅ Usage report retrieved: {report}")
            assert "models" in report
            print(f"✅ 'models' key found in report")
        except Exception as e:
            print(f"❌ Error getting usage report: {e}")
            traceback.print_exc()
            
    except Exception as e:
        print(f"❌ Failed to create ModelConfiguration: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(debug_model_config())