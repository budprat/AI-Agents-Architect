#!/usr/bin/env python3
"""
Correct ADK API Server Data Analysis Chat Test

This script tests the data analysis agent using the CORRECT ADK API server format:
- Uses /run endpoint (not /message/send)
- Uses app_name, user_id, session_id format (not JSON-RPC 2.0)
- Compatible with actual `adk api_server` command

Based on research from adk-made-simple repository.
"""

import asyncio
import json
import time
import sys
from pathlib import Path
from typing import Dict, Any, Optional

try:
    import httpx
except ImportError:
    print("❌ httpx not installed. Run: pip install httpx")
    sys.exit(1)

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))


class ADKDataAnalysisChatClient:
    """Chat client for data analysis agent via CORRECT ADK API server format"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.app_name = "data_analysis"
        self.user_id = "test-user"
        self.session_id = f"test-session-{int(time.time())}"
        
    async def send_adk_message(self, message: str) -> Dict[str, Any]:
        """
        Send message using CORRECT ADK API server format.
        
        This is the format that `adk api_server` actually expects!
        """
        # Correct ADK API server request format
        adk_request = {
            "app_name": self.app_name,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "new_message": {
                "role": "user",
                "parts": [{"text": message}]
            }
        }
        
        async with httpx.AsyncClient() as client:
            try:
                # Use /run endpoint (ADK standard)
                response = await client.post(
                    f"{self.base_url}/run",
                    json=adk_request,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    return {
                        "error": f"HTTP {response.status_code}: {response.text}"
                    }
                    
            except Exception as e:
                return {"error": f"Request failed: {str(e)}"}
    
    async def check_adk_server_status(self) -> bool:
        """Check if ADK server is running"""
        try:
            async with httpx.AsyncClient() as client:
                # Try health endpoint first
                response = await client.get(f"{self.base_url}/health", timeout=5.0)
                if response.status_code == 200:
                    return True
                
                # Try root endpoint as fallback
                response = await client.get(f"{self.base_url}/", timeout=5.0)
                return response.status_code == 200
        except:
            return False
    
    async def test_adk_endpoints(self) -> Dict[str, Any]:
        """Test available ADK endpoints"""
        endpoints = {
            "/": "Root endpoint",
            "/health": "Health check", 
            "/run": "ADK run endpoint",
            "/run_sse": "ADK streaming endpoint"
        }
        
        results = {}
        
        async with httpx.AsyncClient() as client:
            for endpoint, description in endpoints.items():
                try:
                    if endpoint in ["/run", "/run_sse"]:
                        # Test with sample request for run endpoints
                        test_request = {
                            "app_name": self.app_name,
                            "user_id": self.user_id,
                            "session_id": self.session_id,
                            "new_message": {
                                "role": "user",
                                "parts": [{"text": "test"}]
                            }
                        }
                        response = await client.post(
                            f"{self.base_url}{endpoint}",
                            json=test_request,
                            timeout=10.0
                        )
                    else:
                        response = await client.get(
                            f"{self.base_url}{endpoint}",
                            timeout=10.0
                        )
                    
                    results[endpoint] = {
                        "status": response.status_code,
                        "available": response.status_code < 400,
                        "description": description
                    }
                except Exception as e:
                    results[endpoint] = {
                        "status": "error",
                        "available": False,
                        "error": str(e),
                        "description": description
                    }
        
        return results


async def interactive_adk_chat():
    """Interactive chat session using CORRECT ADK format"""
    client = ADKDataAnalysisChatClient()
    
    print("🧪 Data Analysis Agent - CORRECT ADK API Server Test")
    print("=" * 60)
    print("Using PROPER ADK format: /run endpoint with app_name structure")
    print("=" * 60)
    
    # Check server status
    print("Checking ADK server status...")
    if not await client.check_adk_server_status():
        print("❌ ADK server not running!")
        print("Start it with:")
        print("  adk api_server --port 8000 agents/")
        print("  OR: ./scripts/run_adk_api_server.sh")
        return
    
    print("✅ ADK server is running")
    
    # Test endpoints
    print("\\nTesting ADK endpoints...")
    endpoint_results = await client.test_adk_endpoints()
    
    for endpoint, result in endpoint_results.items():
        status_symbol = "✅" if result["available"] else "❌"
        print(f"  {status_symbol} {endpoint} - {result['description']}")
        if "error" in result:
            print(f"      Error: {result['error']}")
    
    print("\\n" + "=" * 60)
    print("🤖 Chat with Data Analysis Agent (ADK Format)")
    print("Type 'quit' to exit, 'examples' for sample prompts")
    print(f"Session: {client.session_id}")
    print("=" * 60)
    
    while True:
        try:
            # Get user input
            user_input = input("\\n💬 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if user_input.lower() == 'examples':
                print_adk_examples()
                continue
            
            if not user_input:
                continue
            
            # Send message using CORRECT ADK format
            print("🤔 Analyzing (using ADK /run endpoint)...")
            response = await client.send_adk_message(user_input)
            
            # Display response
            if "error" in response:
                print(f"❌ Error: {response['error']}")
            elif "message" in response:
                # ADK response format
                message = response["message"]
                if "parts" in message:
                    print(f"\\n🤖 Data Analysis Agent (ADK Response):")
                    for part in message["parts"]:
                        if "text" in part:
                            print(part["text"])
                else:
                    print(f"📊 Response: {message}")
            else:
                print(f"🔍 Raw response: {json.dumps(response, indent=2)}")
        
        except KeyboardInterrupt:
            print("\\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def print_adk_examples():
    """Print example prompts for ADK testing"""
    examples = [
        ("Basic Statistics", "Analyze this sales data: [100, 120, 150, 130, 160]"),
        ("Trend Analysis", "Find trends in this data: [1, 4, 9, 16, 25, 36]"),
        ("Correlation", "Calculate correlation between marketing spend and sales"),
        ("Outlier Detection", "Identify outliers in: [1, 2, 3, 100, 4, 5]"),
        ("Quarterly Analysis", "Analyze quarterly revenue growth"),
        ("Statistical Summary", "Generate statistical insights from customer data"),
        ("Performance Comparison", "Compare Q1 vs Q2 performance"),
        ("Predictive Insights", "Generate predictive model from historical data")
    ]
    
    print("\\n📝 Example ADK prompts:")
    for i, (category, example) in enumerate(examples, 1):
        print(f"   {i}. {category}: {example}")


async def automated_adk_test():
    """Run automated test scenarios using CORRECT ADK format"""
    client = ADKDataAnalysisChatClient()
    
    print("🧪 Automated ADK Data Analysis Test Suite")
    print("=" * 50)
    print("Using CORRECT ADK API server format!")
    print("=" * 50)
    
    # Check server
    if not await client.check_adk_server_status():
        print("❌ ADK server not running!")
        print("Start with: adk api_server --port 8000 agents/")
        return
    
    print("✅ ADK server is running")
    
    # Test endpoints first
    print("\\nTesting ADK endpoints...")
    endpoint_results = await client.test_adk_endpoints()
    
    run_available = endpoint_results.get("/run", {}).get("available", False)
    if not run_available:
        print("❌ /run endpoint not available! This is required for ADK compatibility.")
        return
    
    print("✅ /run endpoint is available")
    
    # ADK test cases
    test_cases = [
        {
            "name": "Basic Data Analysis",
            "message": "Analyze this data: [10, 20, 30, 40, 50]",
            "expected_keywords": ["analysis", "mean", "statistics"]
        },
        {
            "name": "Sales Data Processing", 
            "message": "Calculate insights for sales: [100, 120, 150, 130, 160, 140, 180]",
            "expected_keywords": ["sales", "insights", "trend"]
        },
        {
            "name": "Trend Detection",
            "message": "Identify patterns in: [1, 4, 9, 16, 25, 36]",
            "expected_keywords": ["pattern", "trend", "sequence"]
        },
        {
            "name": "Statistical Summary",
            "message": "Generate statistics for quarterly data",
            "expected_keywords": ["statistics", "quarterly", "summary"]
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\\n🧪 ADK Test {i}: {test_case['name']}")
        print("-" * 40)
        
        # Send message using ADK format
        start_time = time.time()
        response = await client.send_adk_message(test_case["message"])
        duration = time.time() - start_time
        
        # Analyze response
        if "error" in response:
            print(f"❌ Failed: {response['error']}")
            results.append({
                "test": test_case["name"], 
                "status": "failed", 
                "error": response["error"],
                "duration": duration
            })
        elif "message" in response and "parts" in response["message"]:
            # Extract text from ADK response format
            content = ""
            for part in response["message"]["parts"]:
                if "text" in part:
                    content += part["text"]
            
            # Check for expected keywords
            keywords_found = []
            for keyword in test_case.get("expected_keywords", []):
                if keyword.lower() in content.lower():
                    keywords_found.append(keyword)
            
            success_rate = len(keywords_found) / max(len(test_case.get("expected_keywords", [])), 1)
            
            if success_rate >= 0.4:  # Lower threshold for initial testing
                print(f"✅ Passed ({success_rate:.1%} keywords found: {', '.join(keywords_found)})")
                results.append({
                    "test": test_case["name"], 
                    "status": "passed", 
                    "keywords": keywords_found,
                    "duration": duration
                })
            else:
                print(f"⚠️ Partial ({success_rate:.1%} keywords found: {', '.join(keywords_found)})")
                results.append({
                    "test": test_case["name"], 
                    "status": "partial", 
                    "keywords": keywords_found,
                    "duration": duration
                })
            
            print(f"📝 Response: {content[:150]}...")
            print(f"⏱️ Duration: {duration:.2f}s")
        else:
            print("❌ Invalid response format")
            results.append({
                "test": test_case["name"], 
                "status": "invalid",
                "duration": duration
            })
    
    # Summary
    print("\\n" + "=" * 50)
    print("📊 ADK Test Summary")
    print("=" * 50)
    
    passed = len([r for r in results if r["status"] == "passed"])
    total = len(results)
    avg_duration = sum(r.get("duration", 0) for r in results) / max(total, 1)
    
    print(f"Passed: {passed}/{total}")
    print(f"Success Rate: {passed/total:.1%}")
    print(f"Average Response Time: {avg_duration:.2f}s")
    
    if passed == total:
        print("🎉 All ADK tests passed! Data analysis agent works with ADK format.")
    elif passed > 0:
        print("⚠️ Some tests passed. Agent is working but may need refinement.")
    else:
        print("❌ No tests passed. Check agent configuration and ADK compatibility.")
    
    return results


def generate_adk_curl_examples():
    """Generate curl examples using CORRECT ADK format"""
    examples = [
        {
            "name": "Basic Analysis",
            "message": "Analyze this data: [1, 2, 3, 4, 5]"
        },
        {
            "name": "Sales Data",
            "message": "Calculate sales insights: [100, 120, 150]"
        }
    ]
    
    print("\\n🔧 ADK Curl Examples (CORRECT format):")
    print("=" * 50)
    
    for example in examples:
        timestamp = int(time.time())
        adk_request = {
            "app_name": "data_analysis",
            "user_id": "test-user",
            "session_id": f"test-session-{timestamp}",
            "new_message": {
                "role": "user",
                "parts": [{"text": example["message"]}]
            }
        }
        
        print(f"\\n# {example['name']}")
        print(f"curl -X POST http://localhost:8000/run \\\\")
        print(f"  -H 'Content-Type: application/json' \\\\")
        print(f"  -d '{json.dumps(adk_request)}'")


async def main():
    """Main function"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--automated":
            await automated_adk_test()
        elif sys.argv[1] == "--curl":
            generate_adk_curl_examples()
        else:
            print("Usage: python test_adk_data_analysis_chat.py [--automated|--curl]")
    else:
        await interactive_adk_chat()


if __name__ == "__main__":
    asyncio.run(main())