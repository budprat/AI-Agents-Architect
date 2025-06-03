#!/usr/bin/env python3
"""
Data Analysis Agent Chat Test with ADK API Server

Interactive chat client to test the data analysis agent through ADK server.
"""

import asyncio
import json
import sys
from pathlib import Path

try:
    import httpx
except ImportError:
    print("❌ httpx not installed. Run: pip install httpx")
    sys.exit(1)


class DataAnalysisChatClient:
    """Chat client for data analysis agent via ADK server"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session_id = None
        
    async def send_message(self, message: str, data: dict = None) -> dict:
        """Send message to data analysis agent"""
        
        # Prepare message parts
        parts = [{"contentType": "text", "content": message}]
        
        # Add JSON data if provided
        if data:
            parts.append({
                "contentType": "json",
                "content": json.dumps(data)
            })
        
        # Prepare request
        request = {
            "jsonrpc": "2.0",
            "id": f"chat-{asyncio.get_event_loop().time()}",
            "method": "message/send",
            "params": {
                "message": {
                    "parts": parts
                },
                "agent": "data_analysis"
            }
        }
        
        # Add session if available
        if self.session_id:
            request["params"]["session_id"] = self.session_id
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/message/send",
                    json=request,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Extract session ID if available
                    if "result" in result and "task" in result["result"]:
                        task = result["result"]["task"]
                        if "session_id" in task.get("metadata", {}):
                            self.session_id = task["metadata"]["session_id"]
                    
                    return result
                else:
                    return {
                        "error": f"HTTP {response.status_code}: {response.text}"
                    }
                    
            except Exception as e:
                return {"error": f"Request failed: {str(e)}"}
    
    async def check_server_status(self) -> bool:
        """Check if ADK server is running"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}/health", timeout=5.0)
                return response.status_code == 200
        except:
            return False
    
    async def discover_agents(self) -> dict:
        """Discover available agents"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}/.well-known/agent.json", timeout=5.0)
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"error": f"Discovery failed: {response.status_code}"}
        except Exception as e:
            return {"error": f"Discovery error: {str(e)}"}


async def interactive_chat():
    """Interactive chat session"""
    client = DataAnalysisChatClient()
    
    print("🧪 Data Analysis Agent Chat Test")
    print("=" * 50)
    
    # Check server status
    print("Checking ADK server status...")
    if not await client.check_server_status():
        print("❌ ADK server not running!")
        print("Start it with: ./scripts/run_adk_api_server.sh")
        print("Or: adk api_server --port 8000 agents/")
        return
    
    print("✅ ADK server is running")
    
    # Discover agents
    print("Discovering agents...")
    discovery = await client.discover_agents()
    if "error" in discovery:
        print(f"⚠️ Agent discovery failed: {discovery['error']}")
    else:
        print(f"✅ Agents discovered: {discovery.get('name', 'Unknown')}")
    
    print("\n" + "=" * 50)
    print("🤖 Chat with Data Analysis Agent")
    print("Type 'quit' to exit, 'examples' for sample prompts")
    print("=" * 50)
    
    while True:
        try:
            # Get user input
            user_input = input("\n💬 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if user_input.lower() == 'examples':
                print_examples()
                continue
            
            if not user_input:
                continue
            
            # Send message
            print("🤔 Analyzing...")
            response = await client.send_message(user_input)
            
            # Display response
            if "error" in response:
                print(f"❌ Error: {response['error']}")
            elif "result" in response:
                result = response["result"]
                if "message" in result:
                    message = result["message"]
                    if "parts" in message:
                        for part in message["parts"]:
                            if part.get("contentType") == "text":
                                print(f"\n🤖 Data Analysis Agent:")
                                print(part["content"])
                else:
                    print(f"📊 Response: {json.dumps(result, indent=2)}")
            else:
                print(f"🔍 Raw response: {json.dumps(response, indent=2)}")
        
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def print_examples():
    """Print example prompts"""
    examples = [
        "Analyze this sales data: [100, 120, 150, 130, 160]",
        "Calculate statistics for: [10, 20, 30, 40, 50]",
        "Find trends in this data: [1, 4, 9, 16, 25, 36]",
        "Analyze correlation between two variables",
        "Identify outliers in dataset: [1, 2, 3, 100, 4, 5]",
        "Generate insights from quarterly revenue data",
        "Compare performance between two periods",
        "Create a statistical summary of customer data"
    ]
    
    print("\n📝 Example prompts:")
    for i, example in enumerate(examples, 1):
        print(f"   {i}. {example}")


async def automated_test():
    """Run automated test scenarios"""
    client = DataAnalysisChatClient()
    
    print("🧪 Automated Data Analysis Test Suite")
    print("=" * 50)
    
    # Check server
    if not await client.check_server_status():
        print("❌ ADK server not running!")
        return
    
    test_cases = [
        {
            "name": "Basic Statistics",
            "message": "Analyze this data: [10, 20, 30, 40, 50]",
            "expected_keywords": ["mean", "median", "standard"]
        },
        {
            "name": "Sales Data Analysis", 
            "message": "Calculate insights for sales data: [100, 120, 150, 130, 160, 140, 180]",
            "expected_keywords": ["analysis", "statistics", "trend"]
        },
        {
            "name": "JSON Data Processing",
            "message": "Analyze this quarterly data",
            "data": [
                {"quarter": "Q1", "revenue": 10000},
                {"quarter": "Q2", "revenue": 12000},
                {"quarter": "Q3", "revenue": 15000},
                {"quarter": "Q4", "revenue": 18000}
            ],
            "expected_keywords": ["quarterly", "revenue", "growth"]
        },
        {
            "name": "Trend Detection",
            "message": "Identify trends in this sequence: [1, 4, 9, 16, 25, 36]",
            "expected_keywords": ["trend", "pattern", "increasing"]
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n🧪 Test {i}: {test_case['name']}")
        print("-" * 30)
        
        # Send message
        response = await client.send_message(
            test_case["message"], 
            test_case.get("data")
        )
        
        # Analyze response
        if "error" in response:
            print(f"❌ Failed: {response['error']}")
            results.append({"test": test_case["name"], "status": "failed", "error": response["error"]})
        elif "result" in response and "message" in response["result"]:
            content = ""
            for part in response["result"]["message"].get("parts", []):
                if part.get("contentType") == "text":
                    content += part["content"]
            
            # Check for expected keywords
            keywords_found = []
            for keyword in test_case.get("expected_keywords", []):
                if keyword.lower() in content.lower():
                    keywords_found.append(keyword)
            
            success_rate = len(keywords_found) / max(len(test_case.get("expected_keywords", [])), 1)
            
            if success_rate >= 0.5:
                print(f"✅ Passed (keywords found: {', '.join(keywords_found)})")
                results.append({"test": test_case["name"], "status": "passed", "keywords": keywords_found})
            else:
                print(f"⚠️ Partial (keywords found: {', '.join(keywords_found)})")
                results.append({"test": test_case["name"], "status": "partial", "keywords": keywords_found})
            
            print(f"📝 Response excerpt: {content[:100]}...")
        else:
            print("❌ Invalid response format")
            results.append({"test": test_case["name"], "status": "invalid"})
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    
    passed = len([r for r in results if r["status"] == "passed"])
    total = len(results)
    
    print(f"Passed: {passed}/{total}")
    print(f"Success Rate: {passed/total:.1%}")
    
    if passed == total:
        print("🎉 All tests passed! Data analysis agent is working correctly.")
    else:
        print("⚠️ Some tests had issues. Check ADK server and agent configuration.")


async def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] == "--automated":
        await automated_test()
    else:
        await interactive_chat()


if __name__ == "__main__":
    asyncio.run(main())