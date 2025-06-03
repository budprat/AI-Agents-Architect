#!/usr/bin/env python3
"""
ADK Compatibility Test Script

Tests all agents for ADK api_server compatibility.
Validates agent structure, imports, and root_agent exposure.
"""

import os
import sys
import importlib
import asyncio
from pathlib import Path
from typing import Dict, Any, List

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.adk_config import validate_adk_environment


def test_agent_imports(agents_dir: Path) -> Dict[str, Any]:
    """Test that all agents can be imported and have root_agent"""
    results = {
        "total_agents": 0,
        "successful_imports": 0,
        "failed_imports": [],
        "missing_root_agent": [],
        "valid_agents": []
    }
    
    for agent_dir in agents_dir.iterdir():
        if agent_dir.is_dir() and agent_dir.name not in ["__pycache__"]:
            agent_name = agent_dir.name
            agent_py = agent_dir / "agent.py"
            
            if not agent_py.exists():
                continue
                
            results["total_agents"] += 1
            
            try:
                # Import the agent module
                spec = importlib.util.spec_from_file_location(
                    f"agents.{agent_name}.agent", 
                    agent_py
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Check for root_agent
                if hasattr(module, "root_agent"):
                    results["successful_imports"] += 1
                    results["valid_agents"].append(agent_name)
                    
                    # Test basic properties
                    root_agent = module.root_agent
                    print(f"✅ {agent_name}: {getattr(root_agent, 'name', 'Unknown')}")
                    
                else:
                    results["missing_root_agent"].append(agent_name)
                    print(f"❌ {agent_name}: Missing root_agent variable")
                    
            except Exception as e:
                results["failed_imports"].append((agent_name, str(e)))
                print(f"❌ {agent_name}: Import failed - {e}")
    
    return results


def test_adk_command_availability() -> bool:
    """Test if adk command is available"""
    try:
        import subprocess
        result = subprocess.run(["adk", "--help"], 
                              capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except:
        return False


def main():
    """Main test function"""
    print("🧪 ADK Compatibility Test Suite")
    print("=" * 50)
    
    # Test 1: Environment validation
    print("\n1️⃣  Testing environment configuration...")
    validation = validate_adk_environment()
    
    if validation["valid"]:
        print("✅ Environment configuration is valid")
        config = validation["config"]
    else:
        print("❌ Environment configuration has issues:")
        for error in validation["errors"]:
            print(f"   {error}")
        return False
    
    # Test 2: ADK command availability
    print("\n2️⃣  Testing ADK command availability...")
    if test_adk_command_availability():
        print("✅ ADK command is available")
    else:
        print("❌ ADK command not found in PATH")
        print("   Install with: pip install google-adk")
        return False
    
    # Test 3: Agent imports
    print("\n3️⃣  Testing agent imports and root_agent exposure...")
    agents_dir = Path(config.agents_directory)
    import_results = test_agent_imports(agents_dir)
    
    print(f"\n📊 Import Test Results:")
    print(f"   Total agents: {import_results['total_agents']}")
    print(f"   Successful: {import_results['successful_imports']}")
    print(f"   Failed: {len(import_results['failed_imports'])}")
    
    if import_results["failed_imports"]:
        print("\n❌ Failed imports:")
        for agent, error in import_results["failed_imports"]:
            print(f"   {agent}: {error}")
    
    if import_results["missing_root_agent"]:
        print("\n⚠️  Missing root_agent:")
        for agent in import_results["missing_root_agent"]:
            print(f"   {agent}")
    
    # Test 4: Configuration completeness
    print("\n4️⃣  Testing configuration completeness...")
    success_rate = import_results["successful_imports"] / max(import_results["total_agents"], 1)
    
    if success_rate >= 0.8:
        print(f"✅ High success rate: {success_rate:.1%}")
        print("\n🎉 ADK compatibility test PASSED!")
        print("\nYou can now run: python scripts/run_adk_api_server.py")
        return True
    else:
        print(f"❌ Low success rate: {success_rate:.1%}")
        print("\n🔧 Fix the issues above and run the test again")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
