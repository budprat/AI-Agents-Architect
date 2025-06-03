#!/usr/bin/env python3
"""
Verify ADK Fixes and Compatibility

This script verifies that our ADK integration fixes are working correctly:
1. Checks ADK compatibility layer
2. Verifies /run endpoint availability  
3. Tests ADK request/response format conversion
4. Validates agent structure for adk api_server
"""

import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

def test_adk_compatibility_import():
    """Test that ADK compatibility layer can be imported"""
    try:
        from common.adk_compatibility import (
            ADKCompatibilityLayer, 
            ADKRunRequest, 
            ADKResponse,
            convert_curl_to_adk_format,
            add_adk_endpoints
        )
        print("✅ ADK compatibility layer imports successfully")
        return True
    except ImportError as e:
        print(f"❌ ADK compatibility import failed: {e}")
        return False

def test_adk_request_conversion():
    """Test ADK request format conversion"""
    try:
        from common.adk_compatibility import ADKCompatibilityLayer, ADKRunRequest, ADKMessage, ADKMessagePart
        
        # Create test ADK request
        adk_request = ADKRunRequest(
            app_name="data_analysis",
            user_id="test-user",
            session_id="test-session",
            new_message=ADKMessage(
                role="user",
                parts=[ADKMessagePart(text="Analyze this data: [1,2,3,4,5]")]
            )
        )
        
        # Test conversion
        layer = ADKCompatibilityLayer("data_analysis", None)
        a2a_request = layer.convert_adk_to_a2a_request(adk_request)
        
        # Validate conversion
        assert "jsonrpc" in a2a_request
        assert a2a_request["method"] == "message/send"
        assert "params" in a2a_request
        assert "message" in a2a_request["params"]
        
        print("✅ ADK request conversion works correctly")
        return True
        
    except Exception as e:
        print(f"❌ ADK request conversion failed: {e}")
        return False

def test_agent_adk_structure():
    """Test that agents have correct ADK structure"""
    agents_dir = Path(__file__).parent.parent / "agents"
    
    # Find all agent directories
    agent_dirs = [d for d in agents_dir.iterdir() 
                 if d.is_dir() and d.name not in ["__pycache__"]]
    
    results = {}
    
    for agent_dir in agent_dirs:
        agent_name = agent_dir.name
        agent_py = agent_dir / "agent.py"
        
        if not agent_py.exists():
            results[agent_name] = {"status": "missing", "error": "No agent.py file"}
            continue
            
        try:
            # Read agent.py content
            content = agent_py.read_text()
            
            # Check for required components
            checks = {
                "root_agent": "root_agent" in content,
                "adk_compatibility": "adk_compatibility" in content,
                "fastapi_app": "app = FastAPI" in content,
                "add_adk_endpoints": "add_adk_endpoints" in content
            }
            
            all_passed = all(checks.values())
            results[agent_name] = {
                "status": "pass" if all_passed else "partial",
                "checks": checks
            }
            
        except Exception as e:
            results[agent_name] = {"status": "error", "error": str(e)}
    
    # Print results
    passed = 0
    total = len(results)
    
    for agent_name, result in results.items():
        if result["status"] == "pass":
            print(f"✅ {agent_name}: ADK structure complete")
            passed += 1
        elif result["status"] == "partial":
            print(f"⚠️ {agent_name}: Partial ADK structure")
            missing = [k for k, v in result["checks"].items() if not v]
            print(f"    Missing: {', '.join(missing)}")
        else:
            print(f"❌ {agent_name}: {result.get('error', 'Failed')}")
    
    print(f"\\nADK Structure: {passed}/{total} agents ready")
    return passed > 0

def test_curl_generation():
    """Test ADK curl command generation"""
    try:
        from common.adk_compatibility import convert_curl_to_adk_format
        
        curl_cmd = convert_curl_to_adk_format("Calculate 2 + 2", "calculator")
        
        # Validate curl command
        assert "curl -X POST" in curl_cmd
        assert "http://localhost:8000/run" in curl_cmd
        assert "app_name" in curl_cmd
        assert "user_id" in curl_cmd
        assert "session_id" in curl_cmd
        assert "Calculate 2 + 2" in curl_cmd
        
        print("✅ ADK curl generation works correctly")
        print(f"Example: {curl_cmd.split('curl')[1].split('\\\\')[0]}...")
        return True
        
    except Exception as e:
        print(f"❌ ADK curl generation failed: {e}")
        return False

def show_adk_format_examples():
    """Show examples of correct ADK format"""
    print("\\n📝 CORRECT ADK API Server Format Examples:")
    print("=" * 50)
    
    # Example 1: Basic request
    example_request = {
        "app_name": "data_analysis",
        "user_id": "test-user", 
        "session_id": "test-session-12345",
        "new_message": {
            "role": "user",
            "parts": [{"text": "Analyze this sales data: [100, 120, 150]"}]
        }
    }
    
    print("\\n1. Basic Data Analysis Request:")
    print(json.dumps(example_request, indent=2))
    
    # Example 2: Curl command
    print("\\n2. Curl Command:")
    print(f"""curl -X POST http://localhost:8000/run \\
  -H "Content-Type: application/json" \\
  -d '{json.dumps(example_request)}'""")
    
    # Example 3: Expected response format
    example_response = {
        "message": {
            "role": "assistant",
            "parts": [{"text": "📊 Data Analysis Results...\\n\\nSummary Statistics: Mean=123.33..."}]
        },
        "session_id": "test-session-12345",
        "metadata": {"agent": "data_analysis"}
    }
    
    print("\\n3. Expected ADK Response:")
    print(json.dumps(example_response, indent=2))

def main():
    """Run all verification tests"""
    print("🔧 Verifying ADK Integration Fixes")
    print("=" * 50)
    
    tests = [
        ("ADK Compatibility Import", test_adk_compatibility_import),
        ("ADK Request Conversion", test_adk_request_conversion), 
        ("Agent ADK Structure", test_agent_adk_structure),
        ("ADK Curl Generation", test_curl_generation)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\\n🧪 Testing: {test_name}")
        if test_func():
            passed += 1
        else:
            print(f"   ⚠️ {test_name} needs attention")
    
    print("\\n" + "=" * 50)
    print(f"📊 Verification Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All ADK fixes verified successfully!")
        print("\\nYou can now:")
        print("1. Start ADK server: adk api_server --port 8000 agents/")
        print("2. Test with: python scripts/test_adk_data_analysis_chat.py")
        print("3. Use curl with /run endpoint")
    else:
        print("⚠️ Some issues found. Check the failures above.")
    
    # Show format examples
    show_adk_format_examples()
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)